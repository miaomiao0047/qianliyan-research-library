# 千离眼资料库 · qianliyan-research-library

> **2026-11-29 全网检索资料的归档仓库。**
> 目的只有一个：把「决策先锋复刻」这件事里用到的所有外部资料留痕可查——出处、原文要点、原始公式、许可证、采用与否，全部落纸。
> 不做二次解读，不改写原文结论；凡我们自己的推断，一律标注「本项目判断」。

- GitHub：https://github.com/miaomiao0047/qianliyan-research-library
- Gitee：https://gitee.com/miaomiao0047/qianliyan-research-library
- 版本：**V1.2**（2026-11-29）
- 配套技能：[qianliyan-factor-loader](https://github.com/miaomiao0047/qianliyan-factor-loader)、[qianliyan-decision-pioneer](https://github.com/miaomiao0047/qianliyan-decision-pioneer)

---

## 📌 V1.2 新增：一次「用数据推翻自己」的决策留痕

审计发现 GS / 紫柱的区分度远弱于原文档口径，于是补做三项此前缺失的检验（`_sig_test.py`、`_calib_rules.py`），
结论直接导致决策先锋 V1.3 把「三共振硬门槛」改成加权计分：

| 结论 | 数据 |
|---|---|
| 正向信号无一跨过 |t\|=2 门槛 | 强势≥30 t=+0.51、大牛≥68 t=+1.02、GS=G t=+1.09（正向最强 +1.25） |
| 旧与门是纯损失 | 「G 且 紫柱>0」净 +0.17% < 「只看 G」净 +0.19%，却缩掉 74% 样本 |
| 紫柱「刚翻红」倒亏手续费 | 紫柱>0 净 **−0.03%**；≥30 净 +0.01%；≥68 净 +0.35% → 故分档 15/8/3 |
| 唯一显著的是负向组合 | `S + 紫柱走弱` 占 16.1%，5 日超额 **−0.68%，t=−2.04** → 新增强制 C 档规则 |
| 我自己的方案被自己否掉 | 「紫柱抬升」替代「紫柱存在」实测反向（抬升 10~30 档 −0.45%，t=−1.39），记入「已否决」 |

详见 [`_AUDIT-2026-11-29.md`](_AUDIT-2026-11-29.md) 第七节。

---

## 📋 V1.1 新增：拿全量原版做的一次审计

2026-11-29 用本仓库的**全量上游快照**（`_upstream-snapshots/`，815 文件 / 34MB）把两个技能逐条回源核了一遍：

- **[`_AUDIT-2026-11-29.md`](_AUDIT-2026-11-29.md)** —— 审计报告正文：遗漏 51 个函数、错误 7 项（S1~S7）、
  优化 4 项的逐项留证与复核数据表。
- [`_audit_mytt.py`](_audit_mytt.py) —— 逐函数保真比对脚本（原版 71 函数 vs 我们的实现，离线可跑）。
- [`_calib_purple.py`](_calib_purple.py) —— 紫柱阈值 / GS 区分度复校准脚本（需联网）。
- [`_selfcheck_indicators.py`](_selfcheck_indicators.py) —— **脱离模块的手算自检**：用纯 pandas 复算
  RSI(3)/WR(3)/活跃度并与模块逐位对照（偏差 0.00e+00 才算过），再做横盘加固检验。
  改完指标代码一律先跑这个。
- [`_sig_test.py`](_sig_test.py) —— **显著性检验**：Newey-West t（lag=4 修正 5 日持有的样本重叠）、
  IC、扣交易成本净额。回答了「这点超额是不是噪声」。
- [`_calib_rules.py`](_calib_rules.py) —— **规则对比**：旧「三共振与门」vs 各种新组合的占比/超额/t/净额，
  是决策先锋 V1.3 把共振降权的直接依据（含被否决的「紫柱抬升」方案）。
- [`_rebuild_snapshots.py`](_rebuild_snapshots.py) —— **快照包重打**：用 `tarfile` + `PAX_FORMAT` + UTF-8
  逐成员重写六个 tar.gz，只修中文名编码，内容逐字节照搬；写完自动逐成员核对再替换。
- [`_verify_byte_identical.py`](_verify_byte_identical.py) —— **原版一致性复核**：A 组比对代码目录 202 个原版文件、
  B 组比对快照包全部 815 个文件成员，均用 git blob sha 对 GitHub 原仓库，输出 A/B 两组全等结果。

一句话结论：**MyTT 从 20/71 补齐到 71/71（逐函数偏差 0.000e+00）；7 处错误已全部修正；
其中 3 处是真 bug（SMA 口径错、腾讯日 K 静默截断少 7 个月、评分细则 10 处抄错），
不是「文风问题」。**

---

## ⚠️ 本次归档纠正了 5 处此前的记录错误

归档不是搬运，逐项回查时发现原记录有错，一并列出，供后续引用时以本仓库为准：

| # | 此前的说法 | 实际核对结果 | 影响 |
|---|---|---|---|
| 1 | MyTT 许可证为 **MIT** | 仓库 README 的 badge 指向 **GPL**，且仓库**没有 LICENSE 文件**（GitHub 自动识别为 None） | `mytt_lite.py` 头部原写「MIT」属**许可证表述错误**，应视为 GPL 衍生 |
| 2 | 紫柱来源站是 **goodgupiao** | 域名实为 **goodguchi.com（好股网）**；`goodgupiao` 是该站下载包的**解压密码/品牌名** | 出处引用需改写 |
| 3 | **gspt.com** 给了「GS 三指标共振公式」 | gspt.com 给的是 **MAX(6形态)×1.2 的机构活跃度公式**（另一套算法）；三指标共振 `G10G+KDG+MACDG=3` 实际出自 **70822「GS趋势策略」** | 归属错置，已拆分到 07 / 09 |
| 4 | 紫柱三档阈值为 **0 / 30 / 68**（同花顺口径） | 原作只有 **0（紫柱）** 与 **68** 两条线；**30 是我们回测校准自定的** | 对外不得称「同花顺的三条线」 |
| 5 | 多源之一 **7gpzb** | 未检索到该域名；最接近为 **gpzb.top**，疑为误加前导数字，**无法确证** | 该条证据降级为「待确认」 |

其中 #1 是许可证性质问题、#3 是事实归属问题，两者都已回写进技能文件。

---

## 目录

### 一、代码类（可直接运行/审计）

| 编号 | 项目 | 仓库 | 许可证 | 我们借了什么 |
|---|---|---|---|---|
| [01](01-qstock/) | qstock | `tkfy920/qstock`（1953★） | MIT | RPS 相对强度、同花顺资金流口径、问财选股 |
| [02](02-stock-picker/) | stock-picker | `cbzhang86/stock-picker`（74★） | README 称 MIT（**无 LICENSE 文件**） | 打板情绪复合分、追高惩罚、动态门槛、技术评分六维 |
| [03](03-NiuCap/) | NiuCap | `jangviktor-web/NiuCap`（38★） | MIT | 情绪周期六阶段、连板梯队、龙虎榜后验 |
| [04](04-WindAdapter/) | WindAdapter | `iLampard/WindAdapter`（35★） | MIT | 因子字典 + 统一入口 + 双格式输出（架构全盘迁移） |
| [05](05-pdwind/) | pdwind | `fuchen/pdwind` | **无 LICENSE 文件** | wsd/wss 结构 → MultiIndex、异常转 WindError |
| [13](13-MyTT/) | MyTT | `mpquant/MyTT`（2896★） | **GPL**（README 标注，无 LICENSE 文本） | 麦语言函数 **全量 71 个** → `mytt_lite.py`（另加 4 个 `*_safe` 加固版） |

> 代码类只下载**源码/文档/配置**，跳过数据、图片、二进制与 `archive/` 归档目录。
> **V1.1 起另有 `_upstream-snapshots/`：6 个仓库的 tar.gz 全量快照**（815 文件 / 解压 34.14MB，
> 含 commit sha 与 sha256），审计以它为准，不以选择性下载的 202 文件为准。
> 逐文件清单见各目录 `_download_manifest.json` 与 `_upstream-snapshots/_snapshot_manifest.json`。

### 快照包重打说明（2026-11-29，V1.2）

**六个 tar.gz 已全部重打，只修文件名编码，内容逐字节没动。**

- **病因**：原包是 `git archive --format=tar.gz` 产物。git 把中文名直接写进 ustar 头，
  pax 扩展头里**只有 `comment=<commit sha>`、没有 `path` 记录**。ustar 的 name 字段没有编码标记，
  Windows 自带 bsdtar 会按**本地码页（cp936）**解读 → UTF-8 字节被当 GBK，
  文件名乱码（形如「可移…性分析」中间夹一段被拆开的字节）、路径非法、解压报错、文件数对不上。
  （实测旧包：03-NiuCap 434 个成员里 57 个非 ASCII 名、**pax.path 记录数 = 0**。）
- **修法**：用 Python `tarfile` 逐成员重写，`format=PAX_FORMAT` + `encoding='utf-8'`。
  PAX 会给每个非 ASCII 名写一条 `path=<UTF-8 原始字节>` 扩展记录，读取方遵守 PAX 规范即不受码页影响。
  原包的全局 `comment`（commit sha）原样保留在新包的全局头里。
- **没动的东西**：成员集合与顺序、每个成员的属性、**每个成员的内容字节**、顶层目录前缀（`<Repo>-<sha>/`）、
  manifest 的 `commit` / `files` / `raw_bytes`（只更新了 `sha256` 与 `tar_bytes`）。
- **怎么证明内容没动**：`_verify_byte_identical.py` 的 B 组把**六个包的全部 815 个文件成员**
  逐个算 git blob sha 与 GitHub 原仓库比对，**815/815 全等**；A 组的 202 个代码目录原版文件同样 **202/202 全等**。
- **复跑**：`D:/Python3.11/python.exe _rebuild_snapshots.py`（重打 + 逐成员复核 + 更新 manifest）、
  `D:/Python3.11/python.exe _verify_byte_identical.py`（全量逐字节复核）。

| 包 | 成员（文件+目录） | 解压文件数 | 与清单 `files` | 解压报错 |
|---|---|---|---|---|
| 01-qstock.tar.gz | 97（85+12） | 85 | ✅ 85 | 0 |
| 02-stock-picker.tar.gz | 298（278+20） | 278 | ✅ 278 | 0 |
| 03-NiuCap.tar.gz | 434（414+20） | **414** | ✅ 414 | **0** |
| 04-WindAdapter.tar.gz | 30（25+5） | 25 | ✅ 25 | 0 |
| 05-pdwind.tar.gz | 5（3+2） | 3 | ✅ 3 | 0 |
| 13-MyTT.tar.gz | 13（10+3） | 10 | ✅ 10 | 0 |

> 旧包在 Windows 下解 03-NiuCap 会报 38 行错、414 个只出来 377 个；新包 414 个全出、零报错。

**每个代码目录里有两类文件，别混：**

| 文件名 | 是谁的 | 说明 |
|---|---|---|
| `README.md`、`LICENSE`、`*.py` 等 | **原版原样** | 与原仓库**逐字节一致**，未改一字 |
| `_ARCHIVE-NOTES.md` | 我们写的 | 出处、许可证、下载范围、借鉴点、版权提示 |
| `_download_manifest.json` | 我们写的 | 逐文件清单（路径 + 字节数 + 跳过统计） |

> 初版归档时曾犯一个错：把我们的说明写成了 `README.md`，**覆盖掉 5 个原版 README**（01/02/03/04/13）。已从原仓库重新拉回并逐字节校验，我们的说明改名为 `_ARCHIVE-NOTES.md`。`05-pdwind` 原仓库本就没有 README，故该目录只有 `_ARCHIVE-NOTES.md`。

### 二、网页类（紫柱 / GS 口径取证）

| 编号 | 资料 | 出处 | 结论 |
|---|---|---|---|
| [06](06-ths-jigou-123/) | 同花顺指标平台「机构123」 | poi.10jqka.com.cn/indexid/75220 | ✅ **紫柱一手公式，最终采用** `RSI(3)−WR(3)` |
| [07](07-gspt-jigou-tanceqi/) | gspt.com「AI·机构探测器 V1.3」 | gspt.com/gs/4541 | 📖 另一套算法（MAX×1.2，1.56/3/6），留档备查 |
| [08](08-goodguchi-rsi2/) | 好股网「机构活跃度AI副图」 | goodguchi.com/.../64987.html | ❌ **否决**：`RSI(2)−WR(2)/10` 量纲错误，紫柱占比 83~91% |
| [09](09-70822/) | 分析家公式网（3 条） | 70822.com | ✅ ① 交叉验证紫柱 / ⚠️ ③ GS 三指标投票（回测无区分度） |
| [10](10-gpzb-top/) | gpzb.top（原记 7gpzb） | gpzb.top | ❓ 未定位到紫柱专文，证据不足 |
| [11](11-juejin/) | 掘金《浅析决策先锋、东财主力监控指标》 | juejin.cn/post/7587715742051303434 | 📖 原理参考（主力/散户线、暗盘 APZJ、活跃度 JGHY） |
| [12](12-csdn/) | CSDN 同题文章 | blog.csdn.net/qq_42842786/article/details/156297617 | 📖 原理参考（补连续性统计与局限说明） |

### 三、官方口径补充（本轮新增检索）

| 目录 | 内容 | 价值 |
|---|---|---|
| [00-official-ths/decision-pioneer](00-official-ths/decision-pioneer/) | 同花顺官方决策先锋产品页 | **G/S 的官方定义原文**：G=趋势启动、S=趋势可能结束；三指标共振上涨概率 73.13%（官方历史回测口径） |
| [00-official-ths/jigou-tanceqi](00-official-ths/jigou-tanceqi/) | 同花顺官方机构探测器产品页 | **紫/红/绿柱官方语义**：紫=极强、红=较强、绿=较弱 |
| [00-official-ths/poi-variants](00-official-ths/poi-variants/) | 指标平台同源/变体 4 条 | 79329、118551 交叉验证；47763（资金分档）与 241894（**有未来函数**）是两个「同名不同物」的坑 |

### 四、原版缺陷与修复记录

| 目录 | 内容 |
|---|---|
| [00-patches](00-patches/) | **原版 4 处缺陷的登记与修法**：WindAdapter 3 处 Py2 遗留（`print` 语句、`673660L`、`params.iteritems()`）+ MyTT 的 RSI/WR 除零缺陷。后者在完全横盘的标的上会让整条活跃度变 NaN、紫柱永久失效（实测 60/60 全 NaN），**已在我们生产实现中修复并回归验证** |

> **本仓库不改原版任何一行代码**——202 个原版文件与原仓库逐字节一致。缺陷只登记、不就地改，修复落在 [qianliyan-factor-loader](https://github.com/miaomiao0047/qianliyan-factor-loader)。这样「原版长什么样」和「我们改了什么」两件事都不会丢。

---

## 怎么用这个仓库

1. **要复刻紫柱** → 读 `06`，公式在 `source-formula.txt`，阈值的来历看 README 的「采用结论」。
2. **要复刻 GS** → 先读 `00-official-ths/decision-pioneer` 搞清官方只给了语义；再看 `09` 的三指标投票与 `07` 的另一套活跃度，注意后者不是 GS。
3. **要判断某个网传公式靠不靠谱** → 拿 `06`（一手）与 `08`（错误版）对比，重点看周期数与是否除 10。
4. **要查我们借了哪些量化方法** → 看 `01`/`02`/`03` 的 README「本项目的借鉴点」。

---

## 与原版的一致性（可自行复核）

归档的首要原则是**不改原版**。2026-11-29 逐文件比对结果：

| 项目 | 原版代码文件 | 逐字节一致 | 差异 |
|---|---|---|---|
| 01-qstock | 13 | 13 | 0 |
| 02-stock-picker | 80 | 80 | 0 |
| 03-NiuCap | 80 | 80 | 0 |
| 04-WindAdapter | 21 | 21 | 0 |
| 05-pdwind | 2 | 2 | 0 |
| 13-MyTT | 6 | 6 | 0 |
| **合计** | **202** | **202** | **0** |

复核方式：对每个文件算 git blob sha（`sha1("blob <字节数>\0" + 内容)`），与 `GET /repos/{repo}/git/trees/{branch}?recursive=1` 返回的 `sha` 比对，202/202 全等。
**这不是口头结论，可自行复跑**：`D:/Python3.11/python.exe _verify_byte_identical.py`，
它同时会把六个快照包里的**全部 815 个文件成员**逐个比对（815/815 全等），
输出 A、B 两组结果。`_ARCHIVE-NOTES.md` / `_download_manifest.json` 是本项目自己写的说明，
上游没有对应路径，脚本默认排除，不计入差异。

**唯一的例外（Gitee 侧）**：Gitee 的 contents API **拒收 0 字节文件**，且它**没有 blob 接口**（`/git/blobs` 返回 404），所以 7 个空的 `__init__.py` 在 Gitee 上只能是 1 字节（补一个换行）：

`02-stock-picker/{core,feedback,reports,scripts,strategies}/__init__.py`、`03-NiuCap/server/__init__.py`、`04-WindAdapter/WindAdapter/tests/__init__.py`

- **本地**：0 字节（原样）✅
- **GitHub**：0 字节（原样）✅
- **Gitee**：1 字节（换行）⚠️ 平台限制，非篡改

Python 语义上无差异（空包标记仍是空包标记），但严格说这 7 个文件在 Gitee 侧与原版差 1 字节，故在此明示。

---

## 版权与免责

- **代码类**：版权归原作者，按各仓库许可证使用。`02-stock-picker`、`05-pdwind` 仓库未附 LICENSE、`13-MyTT` 为 GPL 但无 LICENSE 文本——**这三项请勿再分发**，本仓库仅作本地研究留存。
- **网页类**：仅保存**出处、要点摘述与最小必要公式引用**，用于技术研究与口径核对，**不转载原文全文、不复制图片**。公式与文字版权归原作者/原平台所有。
- **官方页面**：仅摘述要点并保留链接。
- 本仓库所有内容**不构成投资建议**。同花顺决策先锋、机构探测器、紫柱、GS 均为其商业产品命名，本仓库与同花顺无关联，所有复刻均为「效果对齐」的民间实现，非官方算法。

---

## 仓库结构

```
qianliyan-research-library/
├── README.md                # 本文件：总索引 + 5 处纠错 + 一致性声明
├── SOURCES.md               # 逐项出处 / 许可 / 抓取日期 / 可否再分发
├── 00-official-ths/         # 同花顺官方页面口径（3 项）
├── 00-patches/              # 原版缺陷登记与修法（4 处）
├── 01-qstock/ … 13-MyTT/    # 按原表编号的资料目录
│   ├── README.md 等         # ← 原版原样，逐字节一致
│   └── _ARCHIVE-NOTES.md    # ← 我们写的归档说明
└── _download_repos.py / _build_docs.py   # 归档脚本，可复现
```
