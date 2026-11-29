# -*- coding: utf-8 -*-
"""从 GitHub API 选择性下载 6 个开源项目到资料库（跳过数据/图片/notebook）。

原则：
1. 只取源码、文档、许可证、配置文件 —— 便于审计与引用，不搬二进制与数据集；
2. 单文件 >300KB 跳过，单仓库 >80 个文件或 >4MB 截断；
3. 原目录结构保留，LICENSE / README 必带；
4. 逐仓库写 _download_manifest.json 记录已下载文件、字节数、跳过原因。
"""
import json
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.request

LIB = r"C:\Users\50592\WorkBuddy\2026-11-01-08-22-01\qianliyan-research-library"
CRED = r"C:\Users\50592\.git-credentials"
CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

MAX_FILE = 300 * 1024
MAX_FILES = 80
MAX_TOTAL = 4 * 1024 * 1024

KEEP_EXT = {".py", ".md", ".txt", ".toml", ".cfg", ".ini", ".yaml", ".yml", ".sh",
            ".bat", ".json", ".rst", ".ipynb", ".csv"}
# ipynb/csv 默认不收（体积大、非源码），仅当小文件时才考虑
KEEP_NAME = re.compile(r"^(licen[cs]e|readme|requirements|setup|pyproject|"
                       r"changelog|contributing|notice|authors)", re.I)
SKIP_DIR = re.compile(r"(^|/)(\.git|\.github|data|dataset|datasets|images?|img|"
                      r"pics?|static|assets|docs?/img|node_modules|__pycache__|"
                      r"\.idea|\.vscode|backup|log|logs|output|results?|"
                      r"archive|archives|tmp|_tmp|legacy|old|deprecated|"
                      r"\.pytest_cache|venv|\.venv)/", re.I)
SKIP_EXT = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".svg", ".webp",
            ".zip", ".tar", ".gz", ".rar", ".7z", ".pkl", ".h5", ".pt", ".pth",
            ".onnx", ".db", ".sqlite", ".exe", ".dll", ".so", ".pdf", ".doc",
            ".docx", ".xlsx", ".xls", ".mp4", ".mp3", ".woff", ".ttf"}

REPOS = [
    ("01-qstock",      "tkfy920/qstock",       "master"),
    ("02-stock-picker", "cbzhang86/stock-picker", "main"),
    ("03-NiuCap",      "jangviktor-web/NiuCap", "master"),
    ("04-WindAdapter", "iLampard/WindAdapter",  "master"),
    ("05-pdwind",      "fuchen/pdwind",         "master"),
    ("13-MyTT",        "mpquant/MyTT",          "main"),
]


def load_token():
    for line in open(CRED, encoding="utf-8"):
        m = re.search(r"https://([^:@]+):([^@]+)@github\.com", line)
        if m:
            for v in m.groups():
                if v.startswith(("ghp_", "github_pat_", "gho_", "ghu_", "ghs_")):
                    return v
    raise RuntimeError("未找到 GitHub PAT")


TOKEN = load_token()


def api(url, tries=4):
    last = None
    for i in range(tries):
        req = urllib.request.Request(url, headers={
            "Authorization": f"Bearer {TOKEN}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "workbuddy-library",
        })
        try:
            with urllib.request.urlopen(req, timeout=60, context=CTX) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as exc:
            if exc.code in (403, 429):
                wait = 3 * (i + 1)
                print(f"    [rate-limit {exc.code}] sleep {wait}s")
                time.sleep(wait)
                last = exc
                continue
            raise
        except Exception as exc:      # 网络抖动
            last = exc
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"API 失败 {url}: {last}")


def want(path, size):
    if SKIP_DIR.search(path):
        return False, "skip-dir"
    ext = os.path.splitext(path)[1].lower()
    base = os.path.basename(path)
    if ext in SKIP_EXT:
        return False, "skip-ext"
    if ext in (".ipynb", ".csv") or ext not in KEEP_EXT:
        if not KEEP_NAME.match(base):
            return False, "skip-type"
    if size is not None and size > MAX_FILE:
        return False, "too-large"
    return True, ""


def main():
    only = set(sys.argv[1:])
    summary = []
    for d, repo, branch in REPOS:
        if only and d not in only and repo not in only:
            continue
        print(f"\n>>> {repo} ({branch})")
        meta = api(f"https://api.github.com/repos/{repo}")
        lic = (meta.get("license") or {}).get("spdx_id")
        tree = api(f"https://api.github.com/repos/{repo}/git/trees/{branch}?recursive=1")
        blobs = [t for t in tree.get("tree", []) if t.get("type") == "blob"]

        picked, skipped = [], {}
        for b in blobs:
            ok, why = want(b["path"], b.get("size"))
            if ok:
                picked.append(b)
            else:
                skipped[why] = skipped.get(why, 0) + 1
        # 浅层优先 + 根目录 README/LICENSE 最先，避免归档目录吃掉配额
        def rank(b):
            p = b["path"]
            depth = p.count("/")
            base = os.path.basename(p).lower()
            pri = 0 if base.startswith(("readme", "license", "licence")) else 1
            return (pri, depth, p)
        picked.sort(key=rank)
        picked = picked[:MAX_FILES]

        outdir = os.path.join(LIB, d)
        os.makedirs(outdir, exist_ok=True)
        manifest, total, done = [], 0, 0
        for b in picked:
            if total >= MAX_TOTAL:
                skipped["hit-total-cap"] = skipped.get("hit-total-cap", 0) + 1
                continue
            try:
                blob = api(f"https://api.github.com/repos/{repo}/git/blobs/{b['sha']}")
            except Exception as exc:
                print(f"    ! {b['path']}: {exc}")
                continue
            import base64
            raw = base64.b64decode(blob["content"])
            dst = os.path.join(outdir, b["path"].replace("/", os.sep))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst, "wb") as fh:
                fh.write(raw)
            total += len(raw)
            done += 1
            manifest.append({"path": b["path"], "bytes": len(raw)})

        with open(os.path.join(outdir, "_download_manifest.json"), "w", encoding="utf-8") as fh:
            json.dump({"repo": repo, "branch": branch, "license": lic,
                       "files": done, "bytes": total,
                       "skipped": skipped, "downloaded": manifest},
                      fh, ensure_ascii=False, indent=1)
        print(f"    files={done} bytes={total/1024:.1f}KB lic={lic} skipped={skipped}")
        summary.append((d, repo, done, total, lic))

    print("\n==== SUMMARY ====")
    for d, repo, n, b, lic in summary:
        print(f"{d:16s} {repo:28s} {n:3d} files {b/1024:8.1f}KB  {lic}")


if __name__ == "__main__":
    main()
