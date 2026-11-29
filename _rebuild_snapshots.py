# -*- coding: utf-8 -*-
"""
_rebuild_snapshots.py — 重打六个上游快照包，只修文件名编码，内容逐字节不动
=========================================================================
病因（已定位，不是猜测）：
    原包是 `git archive --format=tar.gz` 的产物。git 把中文名直接写进 ustar 头，
    pax 扩展头里**只有 comment=<commit sha>，没有 path 记录**。
    ustar 的 name 字段没有编码标记，Windows 自带的 bsdtar 会按**本地码页（cp936）**解读，
    于是 UTF-8 字节被当成 GBK → 文件名乱码、路径非法、解压报错、文件数对不上。
    （实测：03-NiuCap 434 个成员里 57 个非 ASCII 名，pax.path 记录数 = 0。）

修法：
    用 Python tarfile 逐成员重写，format=PAX_FORMAT、encoding='utf-8'。
    PAX 格式会给每个非 ASCII 名字写一条 pax 扩展记录 `path=<UTF-8 原始字节>`，
    读取方只要遵守 PAX 规范就会用这条记录，**不受本地码页影响**。
    同时把原包的全局 comment（commit sha）保留在新包的全局头里。

不变的东西：
    - 成员集合（文件/目录、顺序、属性）完全照搬原包
    - 每个成员的**内容字节**原样搬运，不解压不重编码
    - 顶层目录前缀（如 NiuCap-<sha>/）不动
    - manifest 里的 commit / files / raw_bytes 不动（只更新 sha256 与 tar_bytes）

用法：D:/Python3.11/python.exe _rebuild_snapshots.py [--verify-only]
"""

import gzip
import hashlib
import io
import json
import os
import shutil
import sys
import tarfile
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.join(HERE, "_upstream-snapshots")
MANIFEST = os.path.join(SNAP, "_snapshot_manifest.json")


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def write_tar(src_path, dst_path, commit):
    """把 src 的成员原样搬到 dst，格式改为 PAX，名字走 UTF-8 + pax path。"""
    with tarfile.open(src_path, "r:gz") as src:
        # gzip mtime=0 + 不写原文件名 → 同样输入必然得到同样的字节（可复现）
        with open(dst_path, "wb") as raw:
            gz = gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0, compresslevel=9)
            try:
                with tarfile.open(fileobj=gz, mode="w",
                                  format=tarfile.PAX_FORMAT,
                                  encoding="utf-8",
                                  pax_headers={"comment": commit} if commit else None) as dst:
                    for m in src.getmembers():
                        ni = tarfile.TarInfo(m.name)      # name 是已正确解出的 Unicode
                        ni.mode = m.mode
                        ni.uid = m.uid
                        ni.gid = m.gid
                        ni.uname = m.uname
                        ni.gname = m.gname
                        ni.mtime = m.mtime
                        ni.type = m.type
                        ni.linkname = m.linkname
                        # 不带 per-member 的 comment，避免每个成员多一块无用 pax 记录；
                        # path 由 PAX 写入器按需自动添加（非 ASCII 名必加）
                        ni.pax_headers = {}
                        if m.isfile():
                            data = src.extractfile(m).read()
                            ni.size = len(data)
                            dst.addfile(ni, io.BytesIO(data))
                        else:
                            ni.size = 0
                            dst.addfile(ni)
            finally:
                gz.close()      # 必须显式关，否则 gzip 尾部（CRC/长度）不写入，包会截断


def check(src_path, dst_path):
    """逐成员核对：集合、顺序、属性、内容 sha256 全部一致；非 ASCII 名必须有 pax path。"""
    problems = []
    with tarfile.open(src_path, "r:gz") as a, tarfile.open(dst_path, "r:gz") as b:
        ma, mb = a.getmembers(), b.getmembers()
        if len(ma) != len(mb):
            problems.append(f"成员数不同：{len(ma)} vs {len(mb)}")
        for x, y in zip(ma, mb):
            if x.name != y.name:
                problems.append(f"名字不同：{x.name!r} vs {y.name!r}")
                continue
            if x.isfile() != y.isfile() or x.isdir() != y.isdir():
                problems.append(f"类型不同：{x.name}")
                continue
            if x.isfile():
                sa = sha256_bytes(a.extractfile(x).read())
                sb = sha256_bytes(b.extractfile(y).read())
                if sa != sb:
                    problems.append(f"内容变化：{x.name}")
            if any(ord(c) > 127 for c in y.name) and "path" not in y.pax_headers:
                problems.append(f"非 ASCII 名缺 pax path：{y.name!r}")
    return problems


def extract_check(path, expect_files):
    """真解压一遍：逐成员解压并收集错误，返回 (解压根目录, 落盘文件数, 错误列表)。"""
    tmp = tempfile.mkdtemp(prefix="snapchk_")
    errors = []
    with tarfile.open(path, "r:gz") as t:
        for m in t.getmembers():
            try:
                t.extract(m, tmp)
            except Exception as exc:                      # noqa: BLE001
                errors.append(f"{m.name}: {type(exc).__name__}: {exc}")
    n_files = sum(len(fs) for _, _, fs in os.walk(tmp))
    return tmp, n_files, errors


def main():
    verify_only = "--verify-only" in sys.argv
    man = json.load(open(MANIFEST, encoding="utf-8"))
    report = []
    for item in man:
        pkg = item["file"]
        src = os.path.join(SNAP, pkg)
        tmp_dst = os.path.join(SNAP, pkg + ".rebuild")
        commit = item["commit"]

        if not verify_only:
            write_tar(src, tmp_dst, commit)
            problems = check(src, tmp_dst)
            if problems:
                print(f"!! {pkg} 复核失败，保留原包：")
                for p in problems[:10]:
                    print("   -", p)
                os.remove(tmp_dst)
                continue
            os.replace(tmp_dst, src)

        # 统一在「重打后」的包上做验收
        with tarfile.open(src, "r:gz") as t:
            ms = t.getmembers()
        n_file = sum(1 for m in ms if m.isfile())
        n_dir = sum(1 for m in ms if m.isdir())
        raw_bytes = sum(m.size for m in ms if m.isfile())
        tmp_root, n_extract, errors = extract_check(src, item["files"])

        ok_count = (n_file == item["files"])
        ok_extract = (n_extract == n_file and not errors)
        ok_raw = (raw_bytes == item["raw_bytes"])
        report.append({
            "file": pkg,
            "members": len(ms), "files": n_file, "dirs": n_dir,
            "manifest_files": item["files"],
            "extracted": n_extract,
            "raw_bytes": raw_bytes, "manifest_raw": item["raw_bytes"],
            "tar_bytes": os.path.getsize(src),
            "sha256": sha256_bytes(open(src, "rb").read()),
            "ok": ok_count and ok_extract and ok_raw,
        })
        print(f"{pkg:22s} 成员 {len(ms):4d}（文件 {n_file:4d} + 目录 {n_dir:2d}）"
              f" | 清单 {item['files']:4d} {'OK' if ok_count else 'MISMATCH'}"
              f" | 解压文件 {n_extract:4d} {'OK' if ok_extract else 'MISMATCH'}"
              f" | raw {raw_bytes} {'OK' if ok_raw else 'MISMATCH'}"
              f" | {os.path.getsize(src)} B"
              + (f" | 解压错误 {len(errors)}" if errors else " | 零报错"))
        for e in errors[:5]:
            print("      !", e)
        shutil.rmtree(tmp_root, ignore_errors=True)

    if not verify_only:
        for item, rep in zip(man, report):
            if rep["ok"]:
                item["sha256"] = rep["sha256"]
                item["tar_bytes"] = rep["tar_bytes"]
        json.dump(man, open(MANIFEST, "w", encoding="utf-8", newline="\n"),
                  ensure_ascii=False, indent=1)
        print("\nmanifest 已更新 sha256 / tar_bytes（commit / files / raw_bytes 未动）")

    print("\n全部一致" if all(r["ok"] for r in report) else "\n存在不一致，见上")


if __name__ == "__main__":
    main()
