# MyTT

| 项 | 内容 |
|---|---|
| 仓库 | <https://github.com/mpquant/MyTT> |
| 许可证 | README 标注 GPL（仓库无 LICENSE 文本） |
| 抓取日期 | 2026-11-29 |
| 已下载 | 6 个文件 · 46.2 KB |
| 跳过统计 | `{'skip-type': 1, 'skip-dir': 3}` |

## 项目内容

通达信/同花顺麦语言公式的 Python 移植：RSI/WR/EMA/中国式SMA/MACD/KDJ/CCI/HHV/LLV

## 本项目的借鉴点

**V1.1 起改为「全量移植」而非「精简子集」**：`scripts/mytt_lite.py` 现包含原版全部 **71 个函数**
（0 级核心 30 个 + 1 级应用 13 个 + 2 级指标 28 个），逐函数与原版数值比对偏差 **0.000e+00**；
另加 4 个 `*_safe` 加固版（RSI/WR/KDJ/CCI 除零保护），与保真层物理隔离。

原版 `MyTT.py`（V3.3，287 行，15142 字节，
sha256 `48f9cd456f961055b013cd72a573597a13bc99ae1a4fcd84bc3076a717e6a9a3`）
在本目录内**逐字节未改**，供随时对照。审计过程与结论见 `../_AUDIT-2026-11-30.md`，
比对脚本 `../_audit_mytt.py`，缺陷登记 `../00-patches/README.md`（D4）。

## 下载范围说明

为控制仓库体积、保证可审计，**只下载源码 / 文档 / 配置文件**，已跳过：数据文件（csv/xlsx/pkl/h5）、图片、二进制、模型权重、`archive/` 等归档目录、`node_modules`/`__pycache__`。因此本目录**不等于原仓库完整快照**（完整快照见 `../_upstream-snapshots/13-MyTT.tar.gz`），需要完整代码请访问上方仓库地址。

逐文件清单见 `_download_manifest.json`（含每个文件的路径与字节数）。

## 版权说明

代码版权归原作者所有，按原仓库许可证（README 标注 GPL（仓库无 LICENSE 文本））使用。本仓库仅作技术研究留存，未做商业使用；若许可证缺失或不明，**请勿再分发**，仅作本地研究引用。
