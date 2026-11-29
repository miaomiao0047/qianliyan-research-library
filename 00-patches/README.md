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

修复代码（`qianliyan-factor-loader/scripts/mytt_lite.py` 第 B 段「加固层」）。
**2026-11-29 重构后：原版 71 个函数一字不改地放在第 A 段，加固版单独成 `*_safe`，物理隔离**——
这样「原版保真」与「我们改了什么」随时可验，也不会再出现「改加固顺手改坏原版」的事：

```python
def WR_safe(CLOSE, HIGH, LOW, N=10, N1=6):     # 返回 (WR, WR1)，与原版返回个数一致
    def _wr(n):
        hh = np.asarray(HHV(H, n), float)
        ll = np.asarray(LLV(L, n), float)
        rng = hh - ll
        with np.errstate(divide="ignore", invalid="ignore"):
            v = (hh - C) / rng * 100
        return np.where(rng == 0, NEUTRAL_WR, v)   # 只在分母为 0 处替换
    return _wr(N), _wr(N1)
```

> ⚠️ 替换条件只能是「分母 == 0」，**绝不能**写成「结果非有限就替换」。序列开头因历史不足产生的
> NaN 不是缺陷（前 N−1 根本来就算不出），把它也换成中性值会改变 EMA 的种子，整条序列跟着偏移
> ——实测 KDJ 会偏 8.4，比原版 bug 更有害。NaN==0 恒为 False，所以 `np.where(den == 0, ...)`
> 天然只命中真正的除零位。

**为什么取 50 而不是 0**：若 WR 取 0，则活跃度 = 50 − 0 = 50，会被判成「强势线以上」，等于把一字板误报成机构活跃——比丢信号更糟。取 50 后活跃度归 0，语义正确（价格不动 = 无活跃度 = 不出紫柱）。

**验证结果**（2026-11-29 复跑，`_audit_mytt.py`）：

| 样本 | 原版 | 修复后（`*_safe`） |
|---|---|---|
| 300 根随机行情：71 个函数逐函数比对 | — | **76/76 项偏差 0.000e+00**（原版函数完全一致） |
| 正常样本：`*_safe` vs 原版 | — | 最大偏差 ≤4.999e-04（仅 RD 取整级），**NaN 位置完全相同** |
| 完全横盘 60 根（O=H=L=C） | RSI/WR/KDJ/CCI **60/60 全 NaN** | NaN 只剩头部预热（RSI 1、WR 2、KDJ 8、CCI 13），稳态**恒为中性值**，无 `inf` |

> 说明：头部少量 NaN 是 `REF(CLOSE,1)` 与窗口预热的固有结果，正常样本同样存在，不是缺陷。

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

## 四、本项目自身引入又修掉的缺陷（非上游问题）

上游没有问题、是我们自己抄错/写错的，单独记在
**[`../_AUDIT-2026-11-29.md`](../_AUDIT-2026-11-29.md)**，共 7 项（S1~S7），摘要：

| 编号 | 问题 | 性质 |
|---|---|---|
| S1 | `mytt_lite.SMA` 用自造 rolling 初值 + 循环递推，与通达信 `ewm(alpha=M/N)` 不符 | 口径错误，活跃度单日最大偏 9.96 |
| S2 | `mytt_lite.WR` 缺 `N1=6` 参数、只返回单值 | 与上游函数签名不符 |
| S3 | `mytt_lite.MACD` 未做 `RD` 取整 | 与上游不一致（≤5e-4） |
| S4 | MyTT 只移植 20/71 个函数 | 遗漏 51 个 |
| S5 | 腾讯日 K 静默截断（320 根上限），长区间回测被砍 7 个月 | 真 bug，会带偏结论 |
| S6 | GS 的「G−S 差 +1.34%」是在截断样本上得出的乐观读数 | 数字失真 |
| S7 | `scoring-rubric.md` 第七节 10 处与上游源码不符（六阶段阈值、RPS 公式、技术评分四子维度等） | 转述错误 |

**教训**：「加固」与「保真」必须物理隔离。旧版把除零保护直接写进 `RSI/WR`，
同时又把 `SMA` 私自换成自造实现——因为「看起来只是加了个保护」，这个偏差活了很久，
直到拿全量原版逐函数比对才暴露。

---

## 五、如果你想自己复核

```bash
# 1) 确认原版文件未被改动（202/202 逐字节一致）
D:/Python3.11/python.exe _build_docs.py     # 仅重生成说明，不动原版

# 2) 逐函数保真比对（71 个原版函数 + 4 个加固版，全自动）
D:/Python3.11/python.exe _audit_mytt.py
# 预期：原版有、我们缺 0 个；一致 76 | 不一致 0 | 不可比 0

# 3) 复验 D4 修复（横盘 60 根应恒为中性值 0，无 NaN / inf）
cd C:/Users/50592/.workbuddy/skills/qianliyan-factor-loader/scripts
D:/Python3.11/python.exe -c "import mytt_lite as M, numpy as np; \
f=np.full(60,10.0); a=M.RSI_safe(f,3)-M.WR_safe(f,f,f,3)[0]; print(a[-5:])"
# 预期：[0. 0. 0. 0. 0.]

# 4) 复核紫柱阈值与 GS 区分度（需联网）
D:/Python3.11/python.exe C:/Users/50592/WorkBuddy/2026-11-01-08-22-01/qianliyan-research-library/_calib_purple.py
```
