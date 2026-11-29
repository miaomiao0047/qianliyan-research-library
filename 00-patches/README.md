# 原版缺陷清单与修复记录

> **原则：本资料库不修改原版任何一行代码。**
> 202 个原版文件保持与原仓库逐字节一致（复核方法见根 README「与原版的一致性」）。
> 缺陷在这里**登记 + 给出修法**，修复实际落地在**我们的生产实现**
> [qianliyan-factor-loader](https://github.com/miaomiao0047/qianliyan-factor-loader)。
>
> 理由：资料库的用途是「原版对照」。若在原文件上改，就再也无法回答「原版长什么样、我们改了什么」。
> 补丁集中放这一处，两边都不丢。

检查时间：2026-11-29。检查方式：Python 3.11 `py_compile` 全量编译 + 人工核对关键函数。

---

## 一、原版确实存在的缺陷（4 处）

### D1 · WindAdapter：`print` 语句是 Python 2 语法

| 项 | 内容 |
|---|---|
| 位置 | `04-WindAdapter/example/factor_loader.py:8` |
| 现象 | `SyntaxError: Missing parentheses in call to 'print'` |
| 原因 | `print factor_load(...)` 为 Py2 写法，Py3 无法解析，**整个文件不可导入** |
| 影响我们 | 无。我们没有 WindPy，示例文件从未运行 |
| 修法 | `print(x)` |

```diff
- print factor_load('2014-01-01', '2014-01-10', 'close', sec_id='ashare', is_index=True, freq='D', save_file='close.pkl')
+ print(factor_load('2014-01-01', '2014-01-10', 'close', sec_id='ashare', is_index=True, freq='D', save_file='close.pkl'))
```

### D2 · WindAdapter：长整型字面量 `L` 后缀

| 项 | 内容 |
|---|---|
| 位置 | `04-WindAdapter/WindAdapter/tests/test_windpy.py:132` |
| 现象 | `SyntaxError: invalid decimal literal`（`673660L`） |
| 原因 | Py2 的 `long` 后缀，Py3 已移除 |
| 影响我们 | 无（测试文件依赖 WindPy） |
| 修法 | 去掉 `L` 后缀 |

```diff
- [673660L, 433800L, 119900L, 146700L]],
+ [673660, 433800, 119900, 146700]],
```

### D3 · WindAdapter：`params.iteritems()`

| 项 | 内容 |
|---|---|
| 位置 | `04-WindAdapter/WindAdapter/factor_loader.py:42`（`_merge_query_params`） |
| 现象 | `AttributeError: 'dict' object has no attribute 'iteritems'` |
| 原因 | Py2 的 dict 迭代方法，Py3 改为 `items()`。**这是语法能过、一跑就崩**的隐性缺陷 |
| 影响我们 | 直接影响。这正是我们「不能复用原版、只能迁移架构」的核心原因之一 |
| 修法 | `params.items()` |

```diff
- for key, value in params.iteritems():
+ for key, value in params.items():
```

> 补充：该文件还依赖 `xutils / toolz / argcheck / logbook / decouple`，本机全无；即便修掉 `iteritems()` 也跑不起来。
> 所以我们的做法不是打补丁，而是**重写**（`scripts/factor_loader.py`，数据源换腾讯，只保留因子字典 + 统一入口 + 双格式输出的架构）。

### D4 · MyTT：RSI / WR / KDJ / CCI 无除零防护（本项目修复）

| 项 | 内容 |
|---|---|
| 位置 | MyTT 的 `RSI`、`WR`、`KDJ`、`CCI`（本资料库 `13-MyTT/MyTT.py`） |
| 现象 | 分母为 0 时产生 `inf` / `NaN`，且**没有任何告警或降级** |
| 触发场景 | 一字板连板、长期停牌复牌、超低流动性个股——**窗口内价格完全不动**，此时 `HHV(HIGH,N) - LLV(LOW,N) == 0` |
| 严重性 | **实测：完全横盘的 60 根 K 线，原式的 RSI 与 WR 得到 60/60 全 NaN**。于是「活跃度 = RSI − WR」整条变 NaN，紫柱/强势/大牛三档全部失效（NaN 参与比较恒为 False），**该标的静默地从选股池里消失**，且只在特定标的上出现，极难排查 |
| 影响我们 | 直接继承。我们复刻紫柱用的正是 RSI(3) − WR(3) |
| 修法 | 分母为 0 时返回**中性值 50**，使活跃度 = 50 − 50 = 0 |

修复代码（`qianliyan-factor-loader/scripts/mytt_lite.py`）：

```python
def WR(CLOSE, HIGH, LOW, N=10):
    hh = np.asarray(HHV(HIGH, N), float)
    rng = hh - np.asarray(LLV(LOW, N), float)
    with np.errstate(divide="ignore", invalid="ignore"):
        val = (hh - np.asarray(CLOSE, float)) / rng * 100
    return pd.Series(np.where(rng == 0, 50.0, val), index=...)
```

**为什么取 50 而不是 0**：若 WR 取 0，则活跃度 = 50 − 0 = 50，会被判成「强势线以上」，等于把一字板误报成机构活跃——比丢信号更糟。取 50 后活跃度归 0，语义正确（价格不动 = 无活跃度 = 不出紫柱）。

**验证结果**（2026-11-29）：

| 样本 | 原版 | 修复后 |
|---|---|---|
| 正常 200 根随机行情 | — | 与修复前**偏差 0.00e+00**（完全不改正常结果） |
| 完全横盘 60 根 | RSI **60/60 NaN**、WR **60/60 NaN** | 仅头部预热 NaN（RSI 3 个、WR 2 个），稳态活跃度**恒为 0**，无 `inf` |

> 说明：头部少量 NaN 是 `REF(CLOSE,1)` 与 SMA 预热的固有结果，正常样本同样存在，不是缺陷。

---

## 二、非代码缺陷（许可证层面，非「错误代码」但必须记）

| 项目 | 问题 | 我们的处理 |
|---|---|---|
| MyTT | README badge 标 **GPL**，但仓库**无 LICENSE 文本**；此前被误记为 MIT | 已改 `mytt_lite.py` 头部与技能文档，明确「GPL 衍生，不得标 MIT」 |
| pdwind | 仓库**无 LICENSE 文件** | 文档标注「未附 LICENSE」，不作为可再分发素材 |
| stock-picker | README 声称 MIT 并链接 `LICENSE`，但**该文件不存在** | 文档标注「声称 MIT、文本缺失」，再分发需谨慎 |

---

## 三、缺陷与修复一览

| 编号 | 项目 | 缺陷 | 性质 | 是否影响我们 | 修复落点 |
|---|---|---|---|---|---|
| D1 | WindAdapter | `print` 语句 | 语法错误（Py3 不可导入） | 否 | 未修复（原版保留） |
| D2 | WindAdapter | `673660L` | 语法错误（Py3 不可导入） | 否 | 未修复（原版保留） |
| D3 | WindAdapter | `params.iteritems()` | 运行时错误 | 是 | 重写实现，不再调用原版 |
| D4 | MyTT | RSI/WR/KDJ/CCI 除零 | 静默失效（NaN） | **是** | ✅ 已修 `mytt_lite.py` 并回归验证 |

D1/D2 不修，因为它们所在的文件（示例、测试）在我们链路里根本不会被导入；D3 因依赖缺失无法靠打补丁救活，只能重写；D4 是唯一真正影响生产的缺陷，已修复。

---

## 四、如果你想自己复核

```bash
# 1) 确认原版文件未被改动（202/202 逐字节一致）
D:/Python3.11/python.exe _build_docs.py     # 仅重生成说明，不动原版

# 2) 复验 D4 修复
cd C:/Users/50592/.workbuddy/skills/qianliyan-factor-loader/scripts
D:/Python3.11/python.exe -c "import mytt_lite as M, pandas as pd; \
f=pd.Series([10.0]*60); print((M.RSI(f,3)-M.WR(f,f,f,3)).tail())"
# 预期输出全为 0.0，无 NaN / inf
```
