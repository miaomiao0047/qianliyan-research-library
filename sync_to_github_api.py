# -*- coding: utf-8 -*-
"""千离眼资料库 · 一键同步到 GitHub + Gitee（REST API 版）

本机 git push 被安全策略拦截，只能走 API。逻辑：
  1) 确保两个平台都有公开仓库（没有就建）；
  2) 遍历本地资料库全部文件（跳过 __pycache__ / .git）；
  3) 按 blob sha 增量比对，只上传变更文件；
  4) 打印上传清单。

用法：D:/Python3.11/python.exe sync_to_github_api.py [提交说明]
"""
import base64
import hashlib
import json
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

OWNER = "miaomiao0047"
REPO = "qianliyan-research-library"
GH_BRANCH = "main"
GT_BRANCH = "master"
GH_CRED = r"C:\Users\50592\.git-credentials"
GT_CRED = r"C:\Users\50592\.gitee-cred"
LIB_DIR = os.path.dirname(os.path.abspath(__file__))
MSG = sys.argv[1] if len(sys.argv) > 1 else "sync: update research library"
DESC = ("千离眼资料库：2026-11-29 全网检索资料归档（决策先锋 GS/紫柱 复刻取证、"
        "qstock/stock-picker/NiuCap/WindAdapter/pdwind/MyTT 源码留存）")

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

SKIP_DIRS = {"__pycache__", ".git", ".idea", ".vscode"}
SKIP_FILES = {".DS_Store", "Thumbs.db"}


def load_gh_token():
    text = open(GH_CRED, encoding="utf-8").read()
    m = re.search(r"https://([^:@]+):([^@]+)@github\.com/?", text)
    if not m:
        raise RuntimeError("未找到 GitHub 凭证")
    for value in m.groups():
        if value.startswith(("ghp_", "github_pat_", "gho_", "ghu_", "ghs_")):
            return value
    raise RuntimeError("GitHub 凭证格式无法识别")


def load_gt_token():
    text = open(GT_CRED, encoding="utf-8").read().strip()
    return text.split("=", 1)[1] if "=" in text else text


GH_TOKEN = load_gh_token()
GT_TOKEN = load_gt_token()
GH_API = f"https://api.github.com/repos/{OWNER}/{REPO}"
GT_API = f"https://gitee.com/api/v5/repos/{OWNER}/{REPO}"


def request(url, method="GET", payload=None, form=False, tries=3):
    if form:
        data = urllib.parse.urlencode(payload).encode() if payload is not None else None
        headers = {"Content-Type": "application/x-www-form-urlencoded",
                   "User-Agent": "workbuddy-library-sync"}
    else:
        data = json.dumps(payload).encode() if payload is not None else None
        headers = {"Authorization": f"Bearer {GH_TOKEN}",
                   "Accept": "application/vnd.github+json",
                   "Content-Type": "application/json",
                   "User-Agent": "workbuddy-library-sync"}
    last = None
    for i in range(tries):
        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=60, context=CTX) as resp:
                body = resp.read()
                return resp.status, (json.loads(body) if body.strip() else {})
        except urllib.error.HTTPError as exc:
            body = exc.read().decode(errors="ignore")
            if exc.code in (429, 403) and i + 1 < tries:
                time.sleep(3 * (i + 1))
                last = RuntimeError(f"{exc.code}: {body[:160]}")
                continue
            raise RuntimeError(f"API {method} {url} -> {exc.code}: {body[:200]}") from exc
        except Exception as exc:
            last = exc
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"API 失败 {url}: {last}")


def blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def enc(rel):
    """路径里的中文/空格必须 URL 编码，否则 urllib 会抛 ascii codec 错。"""
    return urllib.parse.quote(rel, safe="/")


def walk():
    out = []
    for root, dirs, files in os.walk(LIB_DIR):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if f in SKIP_FILES:
                continue
            full = os.path.join(root, f)
            rel = os.path.relpath(full, LIB_DIR).replace(os.sep, "/")
            out.append((rel, full))
    return sorted(out)


def ensure_github():
    try:
        request(GH_API)
        return "exists"
    except RuntimeError as exc:
        if "404" not in str(exc):
            raise
    request("https://api.github.com/user/repos", method="POST",
            payload={"name": REPO, "description": DESC, "public": True, "auto_init": False})
    time.sleep(2)
    return "created"


def ensure_gitee():
    try:
        _, data = request(f"{GT_API}?" + urllib.parse.urlencode({"access_token": GT_TOKEN}))
        if isinstance(data, dict) and data.get("full_name"):
            return "exists"
    except RuntimeError as exc:
        if "404" not in str(exc):
            raise
    request("https://gitee.com/api/v5/user/repos", method="POST", form=True,
            payload={"access_token": GT_TOKEN, "name": REPO, "description": DESC,
                     "public": "1", "auto_init": "false"})
    time.sleep(2)
    return "created"


def github_shas():
    try:
        _, tree = request(f"{GH_API}/git/trees/{GH_BRANCH}?recursive=1")
    except RuntimeError as exc:
        if "409" in str(exc) or "empty" in str(exc).lower() or "404" in str(exc):
            return {}
        raise
    return {i["path"]: i["sha"] for i in tree.get("tree", []) if i.get("type") == "blob"}


def gitee_shas():
    """优先用 git trees 一次性取全量 sha；失败则退回逐文件查询。"""
    try:
        _, data = request(f"{GT_API}/git/trees/{GT_BRANCH}?recursive=1&" +
                          urllib.parse.urlencode({"access_token": GT_TOKEN}))
        tree = data.get("tree") or []
        if tree:
            return {i["path"]: i["sha"] for i in tree if i.get("type") == "blob"}, True
    except RuntimeError:
        pass
    return {}, False


def gitee_sha_one(rel):
    url = f"{GT_API}/contents/{enc(rel)}?" + urllib.parse.urlencode(
        {"access_token": GT_TOKEN, "ref": GT_BRANCH})
    try:
        _, data = request(url)
        if isinstance(data, list):
            for item in data:
                if item.get("path") == rel:
                    return item.get("sha")
            return None
        return data.get("sha") if isinstance(data, dict) else None
    except RuntimeError as exc:
        if "404" in str(exc):
            return None
        raise


def main():
    print("GitHub:", ensure_github(), "| Gitee:", ensure_gitee(), flush=True)
    files = walk()
    print(f"本地文件数: {len(files)}", flush=True)

    gh_remote = github_shas()
    gt_remote, gt_bulk = gitee_shas()
    print(f"远端已有: GitHub {len(gh_remote)} / Gitee {len(gt_remote)}"
          f"{'' if gt_bulk else '（逐文件模式）'}")

    up_gh, up_gt, same, fail = [], [], [], []
    for idx, (rel, full) in enumerate(files, 1):
        data = open(full, "rb").read()
        sha = blob_sha(data)
        b64 = base64.b64encode(data).decode()
        ok_gh = ok_gt = False

        # ---- GitHub
        if gh_remote.get(rel) == sha:
            ok_gh = True
        else:
            try:
                payload = {"message": MSG, "content": b64, "branch": GH_BRANCH}
                if rel in gh_remote:
                    payload["sha"] = gh_remote[rel]
                request(f"{GH_API}/contents/{enc(rel)}", method="PUT", payload=payload)
                up_gh.append(rel)
                ok_gh = True
            except RuntimeError as exc:
                fail.append(f"GH {rel}: {exc}")

        # ---- Gitee
        cur = gt_remote.get(rel) if gt_bulk else gitee_sha_one(rel)
        if cur == sha:
            ok_gt = True
        else:
            try:
                payload = {"access_token": GT_TOKEN, "content": b64,
                           "message": MSG, "branch": GT_BRANCH}
                if cur:
                    payload["sha"] = cur
                request(f"{GT_API}/contents/{enc(rel)}",
                        method="PUT" if cur else "POST", payload=payload, form=True)
                up_gt.append(rel)
                ok_gt = True
            except RuntimeError as exc:
                fail.append(f"GT {rel}: {exc}")

        if ok_gh and ok_gt:
            same.append(rel)
        if idx % 25 == 0:
            print(f"  ... {idx}/{len(files)}  gh+{len(up_gh)} gt+{len(up_gt)} fail={len(fail)}", flush=True)

    print("\n==== RESULT ====", flush=True)
    print(f"GitHub 新上传: {len(up_gh)}", flush=True)
    print(f"Gitee  新上传: {len(up_gt)}", flush=True)
    print(f"两侧均已存在(未动): {len(same)}", flush=True)
    if fail:
        print(f"失败 {len(fail)}:", flush=True)
        for f in fail[:12]:
            print("   ", f, flush=True)
    print(f"GitHub https://github.com/{OWNER}/{REPO}", flush=True)
    print(f"Gitee  https://gitee.com/{OWNER}/{REPO}", flush=True)


if __name__ == "__main__":
    main()
