# -*- coding: utf-8 -*-
"""
_sig_test.py — 紫柱 / GS 的统计显著性检验（给「要不要降权」提供依据）
======================================================================
之前只算了分档均值差（+0.09/+0.13/+0.47%、G−S +0.82%），但没回答两个要害：
  1. 这点差距是不是噪声？→ 需要 t 统计量。且 5 日持有导致样本**高度重叠**
     （相邻两天的收益窗口重叠 4/5），普通 t 检验会严重高估显著性，
     必须用 Newey-West 调整（lag=4）。
  2. 指标与未来收益有没有**单调关系**？→ 需要 IC（秩相关）。
     分组均值差可能被极端值带偏，IC 更能反映"分数越高、未来越好"是否成立。

判定门槛（业界常用，非绝对）：
  |IC| < 0.03 基本无预测力；0.03~0.05 很弱；0.05~0.10 可用；>0.10 较强
  |t| < 2 不显著

用法：D:/Python3.11/python.exe _sig_test.py
"""
import sys
import warnings

import numpy as np
import pandas as pd

sys.path.insert(0, r"C:\Users\50592\.workbuddy\skills\qianliyan-factor-loader\scripts")
warnings.filterwarnings("ignore")

import decision_indicators as di   # noqa: E402

SAMPLES = [("600519.SH", "贵州茅台"), ("600900.SH", "长江电力"), ("000988.SZ", "华工科技"),
           ("300750.SZ", "宁德时代"), ("000001.SZ", "平安银行"), ("601318.SH", "中国平安")]
START, END, HOLD = "2025-01-01", "2026-11-28", 5


def collect():
    rows = []
    for code, name in SAMPLES:
        df = di._load_ohlcv(code, START, END, source="auto")
        if df.empty or len(df) < 80:
            continue
        C = df["close"].values
        fwd = pd.Series(C).pct_change(HOLD).shift(-HOLD).values
        ex = fwd - np.nanmean(fwd)          # 减该票自身均值，去掉个股漂移
        rows.append(pd.DataFrame({
            "name": name, "active": di._active_series(df),
            "gs": di._gs_frame(df)["signal"].values, "ex": ex}))
    # dropna 口径必须与 _calib_rules.py 完全一致，否则两份文档会报出两个样本量
    # （曾出现 2736 与 2724 并存，48.6%/48.4% 同表混排，读者无法判断哪份可信）。
    # 统一为 ["ex", "active"]：收益与指标都必须可得，缺一不可比。
    return pd.concat(rows, ignore_index=True).dropna(subset=["ex", "active"])


def nw_t(x, lag=HOLD - 1):
    """Newey-West 调整的 t 统计量（处理重叠样本的自相关）"""
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < 30:
        return np.nan, np.nan, n
    m = x.mean()
    e = x - m
    g0 = (e @ e) / n
    var = g0
    for L in range(1, lag + 1):
        gl = (e[L:] @ e[:-L]) / n
        var += 2 * (1 - L / (lag + 1)) * gl
    se = np.sqrt(var / n)
    return m / se if se > 0 else np.nan, se, n


def ic_spearman(score, ret):
    """秩相关 IC：指标值与未来收益的单调关系"""
    s, r = pd.Series(score), pd.Series(ret)
    m = s.notna() & r.notna()
    return s[m].rank().corr(r[m].rank())


def main():
    q = collect()
    print(f"样本 {len(q)} 个交易日段（6 只票合并）| 持有 {HOLD} 日 | 超额=减个股自身均值\n")

    # ---------- 1. IC ----------
    print("【1】IC（秩相关，指标值 vs 未来5日超额）")
    for col, nm in [("active", "紫柱活跃度"), ]:
        ic = ic_spearman(q[col], q["ex"])
        # IC 的标准误近似 1/sqrt(n_eff)，n_eff 按不重叠折算
        st, se, n = nw_t(q[col].rank().values * np.sign(q["ex"].rank().values - 0.5), 0)
        print(f"  {nm:10s} IC = {ic:+.4f}"
              f"   （|IC|<0.03 视为基本无预测力）")
    gs_num = q["gs"].map({"G": 1, "": 0, "S": -1})
    ic_gs = ic_spearman(gs_num, q["ex"])
    print(f"  {'GS 信号':10s} IC = {ic_gs:+.4f}   （G=+1 / 空=0 / S=−1 编码）")

    # ---------- 2. 分组均值差的 Newey-West t ----------
    print("\n【2】分组均值差（Newey-West t，lag=4 修正重叠）")
    groups = [("紫柱>0", q.active > 0), ("强势≥30", q.active >= 30), ("大牛≥68", q.active >= 68),
              ("GS=G", q.gs == "G"), ("GS=S", q.gs == "S"), ("GS=空", q.gs == "")]
    for nm, mask in groups:
        v = q.ex[mask]
        t, se, n = nw_t(v)
        star = "显著" if (np.isfinite(t) and abs(t) >= 2) else "不显著"
        print(f"  {nm:9s} n={n:4d}  均值 {100*v.mean():+6.2f}%  t={t:+5.2f}  {star}"
              f"  {'←占全部 %.1f%%' % (100*mask.mean())}")

    print("\n  组间差：")
    for nm, m1, m2 in [("紫柱≥68 减 紫柱≤0", q.active >= 68, q.active <= 0),
                       ("G 减 S", q.gs == "G", q.gs == "S")]:
        a, b = q.ex[m1], q.ex[m2]
        diff = a.mean() - b.mean()
        # 差值序列的 NW-t：按日对齐更严谨，这里用独立近似下限/上限
        t1, _, n1 = nw_t(a)
        t2, _, n2 = nw_t(b)
        se = np.sqrt((a.std(ddof=1) ** 2 / max(n1 / HOLD, 1)) + (b.std(ddof=1) ** 2 / max(n2 / HOLD, 1)))
        t = diff / se if se > 0 else np.nan
        print(f"    {nm:20s} 差 {100*diff:+5.2f}%  t≈{t:+5.2f}  "
              f"{'显著' if abs(t) >= 2 else '不显著'}（有效样本按 n/5 折算）")

    # ---------- 3. 扣成本后的净效应 ----------
    print("\n【3】扣交易成本后的净效应（A股双边约 0.12%：佣金 0.025%×2 + 印花税 0.05% + 滑点 0.02%）")
    COST = 0.12
    for nm, mask in [("紫柱>0", q.active > 0), ("强势≥30", q.active >= 30),
                     ("大牛≥68", q.active >= 68), ("GS=G", q.gs == "G")]:
        gross = 100 * q.ex[mask].mean()
        net = gross - COST
        verdict = "净收益为正" if net > 0 else "扣成本后为负"
        print(f"  {nm:9s} 毛 {gross:+5.2f}%  −成本 {COST:.2f}%  = 净 {net:+5.2f}%   {verdict}")

    # ---------- 4. 信号点亮率（做硬门槛的资格） ----------
    print("\n【4】信号点亮率（做「准入硬门槛」的合格性）")
    for nm, mask in [("紫柱>0", q.active > 0), ("强势≥30", q.active >= 30),
                     ("GS=G", q.gs == "G"), ("G 且 紫柱>0", (q.gs == "G") & (q.active > 0))]:
        r = 100 * mask.mean()
        note = "接近掷硬币，无筛选力" if r > 45 else ("可用作粗筛" if r > 15 else "过窄，会大量漏杀")
        print(f"  {nm:14s} {r:5.1f}%   {note}")


if __name__ == "__main__":
    main()
