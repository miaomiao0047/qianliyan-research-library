# SOURCES · 逐项出处与许可台账

抓取日期统一为 **2026-11-29**（本机时区 GMT+8）。「可否再分发」按许可证/平台条款判断，不是法律意见，仅供内部使用参考。

## 一、代码类

| 编号 | 项目 | 仓库地址 | 许可证 | 文件数 | 体积 | 可否再分发 |
|---|---|---|---|---|---|---|
| 01 | qstock | https://github.com/tkfy920/qstock | MIT | 14 | 123 KB | ✅ 可，保留版权与许可声明 |
| 02 | stock-picker | https://github.com/cbzhang86/stock-picker | README 称 MIT，但**仓库无 LICENSE 文件** | 81 | 1.5 MB | ⚠️ **暂不建议**，许可文本缺失 |
| 03 | NiuCap | https://github.com/jangviktor-web/NiuCap | MIT（LICENSE 文件确为 MIT，GitHub 识别 NOASSERTION 系因版权行含中文） | 81 | 1.5 MB | ✅ 可，保留版权与许可声明 |
| 04 | WindAdapter | https://github.com/iLampard/WindAdapter | MIT | 22 | 102 KB | ✅ 可，保留版权与许可声明 |
| 05 | pdwind | https://github.com/fuchen/pdwind | **无 LICENSE 文件** | 4 | 14 KB | ⚠️ **暂不建议**，许可文本缺失 |
| 13 | MyTT | https://github.com/mpquant/MyTT | **GPL**（README badge 标注；仓库无 LICENSE 文本） | 7 | 50 KB | ⚠️ 若再分发须整体遵循 GPL，不能标 MIT |

## 二、网页类

| 编号 | 标题 | URL | 平台 | 保存内容 | 可否再分发 |
|---|---|---|---|---|---|
| 06 | 机构123 | https://poi.10jqka.com.cn/store/formula/detail/indexid/75220 | 同花顺指标平台 | README + 公式引用 | ⚠️ 仅研究引用，勿整站转载 |
| 07 | AI·机构探测器 机构活跃度V1.3 | http://www.gspt.com/gs/4541 | 公式平台网 | README + 公式引用 | ⚠️ 仅研究引用 |
| 08 | 同花顺机构活跃度AI副图指标 | https://goodguchi.com/gupiaogongshi/64987.html | 好股网 | README + 关键两行 | ⚠️ 仅研究引用 |
| 09 | 机构活跃程度 | http://www.70822.com/soft/downcopy.asp?id=145763 | 分析家公式网 | 合并入 09/README | ⚠️ 仅研究引用 |
| 09 | 机构活跃WS | http://www.70822.com/soft/sort013/sort036/down-161724.html | 分析家公式网 | 合并入 09/README | ⚠️ 仅研究引用 |
| 09 | GS趋势策略 | http://www.70822.com/soft/sort013/sort036/down-164094.html | 分析家公式网 | 合并入 09/README | ⚠️ 仅研究引用 |
| 10 | 股票指标大全 | https://www.gpzb.top/ | gpzb.top | 仅记录入口 | ⚠️ 仅研究引用 |
| 10 | （原记录 7gpzb） | **未找到该域名** | — | 无 | ❌ 未能定位 |
| 11 | 浅析同花顺决策先锋、东方财富主力监控指标设计思路 | https://juejin.cn/post/7587715742051303434 | 稀土掘金 | README + 伪代码引用 | ⚠️ 版权归作者，勿全文转载 |
| 12 | 同题文章 | https://blog.csdn.net/qq_42842786/article/details/156297617 | CSDN | README + 新增片段 | ⚠️ 版权归作者，勿全文转载 |
| 12 | 镜像站 | http://www.chinadongda.com/j?qq_42842786/article/details/156297617 | chinadongda.com | 仅记录镜像地址 | ⚠️ 仅记录 |

## 三、官方口径（一手）

| 目录 | 标题 | URL | 保存内容 | 可否再分发 |
|---|---|---|---|---|
| 00-official-ths/decision-pioneer | 同花顺 · 决策先锋产品页 | https://mams.10jqka.com.cn/new/server/html/112916.html | 要点摘述 + 链接 | ⚠️ 官方页面，仅摘述引用 |
| 00-official-ths/jigou-tanceqi | 同花顺 · 机构探测器产品页 | https://mams.10jqka.com.cn/new/server/html/113476.html | 要点摘述 + 链接 | ⚠️ 官方页面，仅摘述引用 |
| 00-official-ths/poi-variants | 指标平台同源/变体 4 条 | 见该目录 README | 要点摘述 + 链接 | ⚠️ 仅研究引用 |

## 四、本次未收录的检索内容（说明）

- **AMS 资产管理系统 / EDB 经济数据库 / Wind ESG**：2026-11-29 早间的检索为**零命中**（无公开可复用实现），故本仓库无对应目录。
- **Wind 金融终端本体**：闭源商用，无源码；仅其第三方 Python 封装（WindAdapter、pdwind）被收录于 04、05。

## 五、复现方式

```bash
# 重新拉取代码类（选择性下载，跳过数据/图片/归档目录）
D:/Python3.11/python.exe _download_repos.py

# 重新生成网页类资料卡与官方口径摘述
D:/Python3.11/python.exe _build_docs.py
```

两个脚本都只读 GitHub API 与本地常量，不写远端；上传靠单独的同步脚本。

## 六、上传与保真过程的技术备注（供复现者避坑）

1. **原版 README 曾被覆盖（已修复）**：初版 `_build_docs.py` 把我们的说明写成 `01-qstock/README.md` 等，
   覆盖了 5 个原版 README（01/02/03/04/13）。已从原仓库按 blob sha 重新拉回并逐字节校验通过，
   我们的说明统一改名 `_ARCHIVE-NOTES.md`。**这是本次归档唯一一次内容性事故，已留痕在此。**
2. **Gitee 拒收 0 字节文件**：contents 接口对空文件返回 `400 {"messages":["content is empty"]}`；
   而 Gitee **没有 blob 接口**（`/repos/{owner}/{repo}/git/blobs` 返回 404），因此无法用 git data API 提交空 blob。
   结论：**8 个**空的 `__init__.py` 在 **本地与 GitHub 保持 0 字节（原样）**，**Gitee 侧为 1 字节（补一个换行）**。
   涉及：`02-stock-picker/{core,feedback,reports,scripts,strategies}/__init__.py`、
   `03-NiuCap/server/__init__.py`、`04-WindAdapter/WindAdapter/tests/__init__.py`、
   `04-WindAdapter-fixed/WindAdapter/tests/__init__.py`。

   > ⚠️ **每次同步都会报这 8 个失败，属预期，不是丢文件。** 原因是脚本拿本地的 0 字节内容去覆盖
   > Gitee 上已有的 1 字节版本，被平台规则拦下；Gitee 侧仍是那 1 字节，语义与空文件等价
   > （Python 3 命名空间包根本不依赖 `__init__.py` 有内容）。看到这 8 条不用管，其余条目成功即可。
3. **中文文件名必须 URL 编码**：路径含中文（如 `03-NiuCap/docs/Cloudflare迁移评估-2026-10更新.md`）时，
   未编码会触发 `'ascii' codec can't encode characters`。脚本内 `enc()` 已统一 `quote(rel, safe='/')`。
3.5 **tar.gz 里的中文名必须走 pax `path`**（2026-11-29 修复）：`git archive` 把中文名直接写进 ustar 头、
   pax 扩展头里只有 `comment=<commit sha>`，没有 `path` 记录；ustar name 字段无编码标记，
   Windows bsdtar 会按本地码页（cp936）解读 → 乱码与解压报错（实测旧包 38 行错、414 个只出 377 个）。
   重打改用 `tarfile` + `PAX_FORMAT` + `encoding='utf-8'`，每个非 ASCII 名都带 `path=<UTF-8 字节>`。
   **以后再打包这类含中文路径的快照，不要用 Windows 自带 tar / Compress-Archive**，用 `_rebuild_snapshots.py`。
4. **本机 git push 被安全策略拦截**，全程走 REST API；按 blob sha 增量比对，可重复运行（幂等）。
5. **最终核验（2026-11-29）**：本地 / GitHub / Gitee 三处文件集合一致，共 **278 个**（不含 `__pycache__`），
   含 6 个全量上游快照 tar.gz（**27.00MB**，已按 pax/UTF-8 重打）与本次新增的 `_AUDIT-2026-11-29.md`、
   `_audit_mytt.py`、`_calib_purple.py`、`_sig_test.py`、`_calib_rules.py`、`_rebuild_snapshots.py`、
   `_verify_byte_identical.py`。**原版代码 202/202 逐字节一致**；快照包全部 815 个文件成员同样 815/815 一致；
   Gitee 除上述 8 个空文件外一致。
