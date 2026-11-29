# -*- coding: utf-8 -*-
"""
_calib_rules.py — 验证「共振硬门槛 → 分档计分」的改法是否真的更好
====================================================================
背景：IC 0.04、所有分组 t<2，说明紫柱/GS 不够格当「必须满足」的与门。
改法有两条候选，必须先用数据比一比，否则只是换个形式：
  ① 提高紫柱门槛（>0 → ≥30），缩窄门宽；
  ② 用「紫柱抬升」（active 相对 5 日前的变化）替代「紫柱存在」，
     因为「存在」在 48% 的时间都成立，本来没信息量。

本脚本对比旧组合与几种新组合的：占比 / 5日超额 / Newey-West t / 扣成本净额。

用法：D:/Python3.11/python.exe _calib_rules.py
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
COST = 0.12   # 双边成本 %：佣金万2.5×2 + 印花税千0.5 + 滑点2bp


def collect():
    rows = []
    for code, name in SAMPLES:
        df = di._load_ohlcv(code, START, END, source="auto")
        if df.empty or len(df) < 80:
            continue
        C = df["close"].values
        fwd = pd.Series(C).pct_change(HOLD).shift(-HOLD).values
        ex = fwd - np.nanmean(fwd)
        a = pd.Series(di._active_series(df))
        rows.append(pd.DataFrame({
            "name": name, "active": a.values,
            "chg5": (a - a.shift(5)).values,          # 紫柱抬升：5 日变化
            "gs": di._gs_frame(df)["signal"].values,
            "ex": ex}))
    # dropna 口径与 _sig_test.py 严格一致（["ex","active"]）。
    # 两个脚本曾各自用 ["ex"] 与 ["ex","active"]，导致样本量 2736 vs 2724 并存，
    # 同一张结论表里 48.6% 与 48.4% 混排却看不出差别来自口径而非数据变化。
    return pd.concat(rows, ignore_index=True).dropna(subset=["ex", "active"])


def nw_t(x, lag=HOLD - 1):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < 30:
        return np.nan, n
    m, e = x.mean(), None
    e = x - m
    var = (e @ e) / n
    for L in range(1, lag + 1):
        var += 2 * (1 - L / (lag + 1)) * ((e[L:] @ e[:-L]) / n)
    se = np.sqrt(var / n)
    return (m / se if se > 0 else np.nan), n


def row(label, mask, q):
    n = int(mask.sum())
    if n < 30:
        print(f"  {label:26s} n={n:4d}  样本过少，跳过")
        return
    v = q.ex[mask]
    t, _ = nw_t(v)
    gross = 100 * v.mean()
    net = gross - COST
    print(f"  {label:26s} 占 {100*mask.mean():5.1f}%  n={n:4d}  "
          f"超额 {gross:+5.2f}%  t={t:+5.2f}  净 {net:+5.2f}%  "
          f"{'★显著' if abs(t) >= 2 else ''}")


def main():
    q = collect()
    print(f"样本 {len(q)} 段 | 持有 {HOLD} 日 | 成本 {COST}%\n")

    print("【旧规则：三共振里的两项】")
    row("G 且 紫柱>0（旧与门）", (q.gs == "G") & (q.active > 0), q)
    row("G 单独", q.gs == "G", q)
    row("紫柱>0 单独", q.active > 0, q)

    print("\n【候选①：把紫柱门槛提到 ≥30 / ≥68】")
    row("G 且 紫柱≥30", (q.gs == "G") & (q.active >= 30), q)
    row("G 且 紫柱≥68", (q.gs == "G") & (q.active >= 68), q)
    row("紫柱≥30 单独", q.active >= 30, q)

    print("\n【候选②：用「紫柱抬升」替代「紫柱存在」】")
    # chg5 需要 5 日历史，每只票最初 5 行不可得。这一组的样本基数与上表不同，
    # 必须单独标注，否则「占比」会拿两套分母混算。
    q5 = q[q.chg5.notna()].copy()
    print(f"  （以下比较仅限 chg5 可得的 {len(q5)} 段；全样本 {len(q)} 段，"
          f"差额 {len(q) - len(q5)} 段是各票前 5 行）")
    row("紫柱≥30 且 5日抬升", (q5.active >= 30) & (q5.chg5 > 0), q5)
    row("G 且 紫柱≥30 且 抬升", (q5.gs == "G") & (q5.active >= 30) & (q5.chg5 > 0), q5)
    row("G 且 抬升（不看水平）", (q5.gs == "G") & (q5.chg5 > 0), q5)
    row("紫柱>0 且 抬升", (q5.active > 0) & (q5.chg5 > 0), q5)

    print("\n【抬升幅度分档（单纯看 chg5，忽略水平）】")
    for lo, hi in [(-1e9, 0), (0, 10), (10, 30), (30, 1e9)]:
        m = (q5.chg5 > lo) & (q5.chg5 <= hi)
        lab = f"chg5 ∈ ({lo:g}, {hi:g}]" if lo > -1e8 else "chg5 ≤ 0"
        row(lab, m, q5)

    print("\n【负向：S 信号（唯一 t 绝对值最大的）】")
    row("GS=S", q.gs == "S", q)
    row("GS=S 且 紫柱走弱(chg5<0)", (q5.gs == "S") & (q5.chg5 < 0), q5)
    row("GS=空", q.gs == "", q)

    print("\n【最终采用的计分方案：GS + 紫柱 部分，权重 15/0/−30 与 15/8/3】")
    gs_pts = q.gs.map({"G": 15, "": 0, "S": -30})
    pur_pts = np.select(
        [q.active >= 68, q.active >= 30, q.active > 0],
        [15, 8, 3], default=0)          # 与 scoring-rubric 第一节一致
    combo = gs_pts + pur_pts
    q2 = q.assign(combo=combo)
    print("  （仅 GS+紫柱 两项，上限 30；资金项不在可回测范围）")
    for lo, hi in [(25, 1e9), (15, 25), (5, 15), (-1e9, 5)]:
        m = (q2.combo >= lo) & (q2.combo < hi)
        lab = f"得分 ∈ [{lo:g}, {hi:g})" if lo > -1e8 else "得分 < 5（含 S 拖累）"
        row(lab, m, q2)


if __name__ == "__main__":
    main()
