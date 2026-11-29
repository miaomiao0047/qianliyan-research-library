# -*- coding: utf-8 -*-
"""
_verify_byte_identical.py — 全库「原版逐字节一致」复核
======================================================
方法（与 README「与原版的一致性」一节完全一致，可自行复跑）：
    对每个本地文件算 git blob sha = sha1("blob <字节数>\\0" + 内容)，
    与 `GET /repos/{repo}/git/trees/{commit}?recursive=1` 返回的同路径 blob `sha` 比对。

为什么用 git blob sha 而不是普通 sha256：
    GitHub 返回的就是 git blob sha，本地能算出同一个值才能证明「字节完全没动」；
    比 sha256 少一次下载，且与 GitHub 侧口径同一。

跑法：D:/Python3.11/python.exe _verify_byte_identical.py
"""

import hashlib
import json
import os
import re
import ssl
import sys
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.join(HERE, "_upstream-snapshots")
MANIFEST = os.path.join(SNAP, "_snapshot_manifest.json")
CRED = r"C:\Users\50592\.git-credentials"

# 这些是本项目自己加的归档说明，上游没有对应路径，不参与「原版一致性」比对。
# 早前没有排除它们时，复核会报 12 个「本地有 / GitHub 无」，看着像被篡改，其实是误报。
OUR_OWN = {"_ARCHIVE-NOTES.md", "_download_manifest.json"}

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
SKIP_DIRS = {"__pycache__", ".git"}


def load_token():
    text = open(CRED, encoding="utf-8").read()
    m = re.search(r"https://([^:@]+):([^@]+)@github\.com/?", text)
    for g in m.groups():
        if g.startswith(("ghp_", "github_pat_", "gho_", "ghu_", "ghs_")):
            return g
    raise RuntimeError("未找到 GitHub 令牌")


TOKEN = load_token()


def git_blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def remote_tree(repo, commit):
    url = f"https://api.github.com/repos/{repo}/git/trees/{commit}?recursive=1"
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {TOKEN}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "workbuddy-library-verify",
    })
    data = json.load(urllib.request.urlopen(req, timeout=60, context=CTX))
    if data.get("truncated"):
        raise RuntimeError(f"{repo} 的 tree 被截断，结果不完整")
    return {it["path"]: it["sha"] for it in data["tree"] if it["type"] == "blob"}


def local_files(root):
    out = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if fn.endswith(".pyc") or fn in (".DS_Store", "Thumbs.db"):
                continue
            full = os.path.join(dp, fn)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            out.append((rel, full))
    return sorted(out)


def main():
    man = json.load(open(MANIFEST, encoding="utf-8"))
    total = match = 0
    diffs = []
    ours = []
    trees = {}
    print("【A】代码目录 vs GitHub 原仓库（README 的 202 口径）")
    for item in man:
        d, repo, commit = item["dir"], item["repo"], item["commit"]
        tree = remote_tree(repo, commit)
        trees[d] = (repo, commit, tree)
        files = local_files(os.path.join(HERE, d))
        n_ok = n_orig = 0
        for rel, full in files:
            if rel in OUR_OWN:
                ours.append((d, rel))
                continue
            n_orig += 1
            sha = git_blob_sha(open(full, "rb").read())
            if tree.get(rel) == sha:
                n_ok += 1
            else:
                diffs.append((d, rel, "GitHub 无此路径" if rel not in tree else "内容不同"))
        total += n_orig
        match += n_ok
        print(f"  {d:16s} 原版文件 {n_orig:4d} / 逐字节一致 {n_ok:4d}"
              + ("" if n_ok == n_orig else f"  ⚠️ 差 {n_orig-n_ok}"))
    print(f"  合计 {match}/{total} 逐字节一致"
          f"（另有 {len(ours)} 个本项目新增的归档说明，不参与比对）")

    print("\n【B】六个 tar.gz 的全部成员 vs GitHub 原仓库（比 A 更强的证据）")
    import tarfile
    snap_ok = snap_total = 0
    for item in man:
        d, repo, commit, pkg = item["dir"], item["repo"], item["commit"], item["file"]
        _, _, tree = trees[d]
        path = os.path.join(SNAP, pkg)
        n = ok = 0
        with tarfile.open(path, "r:gz") as t:
            for m in t.getmembers():
                if not m.isfile():
                    continue
                rel = m.name.split("/", 1)[1]      # 去掉 <Repo>-<sha>/ 前缀
                n += 1
                if git_blob_sha(t.extractfile(m).read()) == tree.get(rel):
                    ok += 1
                else:
                    diffs.append((pkg, rel, "内容不同或上游无此路径"))
        snap_total += n
        snap_ok += ok
        print(f"  {pkg:22s} 成员文件 {n:4d} / 逐字节一致 {ok:4d}"
              + ("" if ok == n else f"  ⚠️ 差 {n-ok}"))
    print(f"  合计 {snap_ok}/{snap_total} 逐字节一致")

    if diffs:
        print("\n差异清单（前 20）：")
        for x in diffs[:20]:
            print("  ", x)
    ok_all = (total == match) and (snap_total == snap_ok)
    print("\n" + ("通过：原版零改动（A、B 两组均全等）" if ok_all else "失败：存在内容差异"))
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
