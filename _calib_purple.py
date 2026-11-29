# -*- coding: utf-8 -*-
"""
_calib_purple.py — 紫柱阈值 / GS 区分度 复校准（SMA 修正 + 取数截断修正后）
=============================================================================
背景（2026-11-29 审计）：
  1. mytt_lite 的 SMA 曾是自造实现（rolling 初值 + 循环递推），与通达信/原版
     MyTT（ewm alpha=M/N）不符，RSI 最大偏 3.511、活跃度单日最大偏 7.85。
  2. 腾讯日 K 单次上限 320 根且静默截断：请求 2025-01-01 起实际只给 2025-08 起。
     所以「2025-01~2026-11」这个区间**必须走东财**，否则样本被砍掉 7 个月。
  两条都修完之后重跑本脚本，文档里的占比与超额数字以本脚本输出为准。

口径：2025-01-01~2026-11-28，6 只样本（茅台/长电/华工/宁德/平安银行/中国平安），
      东财前复权日 K，5 日持有，超额 = 个股 5 日收益 − 该票全样本 5 日均值。

用法：D:/Python3.11/python.exe _calib_purple.py
"""
import sys
import warnings

import numpy as np
import pandas as pd

sys.path.insert(0, r"C:\Users\50592\.workbuddy\skills\qianliyan-factor-loader\scripts")
warnings.filterwarnings("ignore")

import decision_indicators as di          # noqa: E402
import mytt_lite as mt                    # noqa: E402

SAMPLES = [
    ("600519.SH", "贵州茅台"), ("600900.SH", "长江电力"), ("000988.SZ", "华工科技"),
    ("300750.SZ", "宁德时代"), ("000001.SZ", "平安银行"), ("601318.SH", "中国平安"),
]
START, END, HOLD = "2025-01-01", "2026-11-28", 5


def fwd_excess(close, hold=HOLD):
    r = pd.Series(close).pct_change(hold).shift(-hold).values
    return r - np.nanmean(r)


def collect(source="auto", s=START, e=END):
    """按给定数据源收集 6 只样本的活跃度/GS/前瞻超额"""
    rows, meta = [], []
    for code, name in SAMPLES:
        df = di._load_ohlcv(code, s, e, source=source)
        if df.empty or len(df) < 60:
            continue
        C = df["close"].values
        ex = fwd_excess(C)
        a = di._active_series(df)
        gs = di._gs_frame(df)["signal"].values
        m = np.isfinite(ex) & np.isfinite(a)
        rows.append(pd.DataFrame({"name": name, "a": a[m], "ex": ex[m], "gs": gs[m]}))
        meta.append((name, len(df), df.attrs.get("source"),
                     df.attrs.get("actual_start"), df.attrs.get("truncated")))
    return pd.concat(rows, ignore_index=True), meta


def describe(q, tag=""):
    print(f"\n--- {tag}：{len(q)} 个交易日 ---")
    out = []
    for lab, mask in [("紫>0", q.a > 0), ("强≥30", q.a >= 30), ("牛≥68", q.a >= 68)]:
        v = q.ex[mask].dropna()
        out.append(f"{lab} {100*mask.mean():5.1f}%(n={len(v):3d},{100*v.mean():+5.2f}%)")
    print("  占比与前瞻超额：" + "  ".join(out))
    mg, ms = q.gs == "G", q.gs == "S"
    mb = q.gs == ""
    print(f"  GS：G {100*q.ex[mg].mean():+5.2f}%  S {100*q.ex[ms].mean():+5.2f}%"
          f"  空 {100*q.ex[mb].mean():+5.2f}%  |  G-S {100*(q.ex[mg].mean()-q.ex[ms].mean()):+5.2f}%")


def main():
    print(f"样本 {len(SAMPLES)} 只 | 区间 {START}~{END} | 持有 {HOLD} 日")

    q, meta = collect("auto")
    print("\n【取数覆盖核对】")
    for name, n, src, start, trunc in meta:
        flag = "截断!" if trunc else "OK"
        print(f"  {name:6s} {n:4d} 根  源={src:9s} 实际起={start}  {flag}")

    describe(q, "全区间（东财，覆盖完整）")

    print("\n【旧实现对照：错误 SMA 会把结论改多少】")
    def old_sma(S, N, M=1):
        S = np.asarray(S, float)
        K = pd.Series(S).rolling(N).mean().values.copy()
        for i in range(N + 1, len(S)):
            K[i] = (M * S[i] + (N - M) * K[i - 1]) / N
        return K

    def old_rsi(C, N=3):
        C = np.asarray(C, float)
        D = C - mt.REF(C, 1)
        return old_sma(mt.MAX(D, 0), N) / old_sma(mt.ABS(D), N) * 100

    def old_wr(C, H, L, N=3):
        hh = np.asarray(mt.HHV(H, N), float)
        rng = hh - np.asarray(mt.LLV(L, N), float)
        return (hh - np.asarray(C, float)) / rng * 100

    diffs = []
    for code, name in SAMPLES:
        df = di._load_ohlcv(code, START, END, source="auto")
        if df.empty:
            continue
        C, H, L = df["close"].values, df["high"].values, df["low"].values
        a_new, a_old = di._active_series(df), old_rsi(C) - old_wr(C, H, L)
        d = np.abs(a_new - a_old)
        d = d[np.isfinite(d)]
        diffs.append(d)
        print(f"  {name:6s} 活跃度新旧偏差 最大 {d.max():5.2f} 中位 {np.median(d):5.2f}"
              f" 均值 {d.mean():5.2f}")
    alld = np.concatenate(diffs)
    print(f"  合计：最大 {alld.max():.2f} 中位 {np.median(alld):.2f} 均值 {alld.mean():.2f}")

    print("\n【稳健性：换数据源 / 换子区间】")
    for src in ("auto", "tencent"):
        for lab, s, e in [("全区间", START, END),
                          ("2025", "2025-01-01", "2025-12-31"),
                          ("2026", "2026-01-01", END)]:
            try:
                qq, mm = collect(src, s, e)
            except Exception as ex:
                print(f"  {src:8s} {lab:5s} 取数失败 {ex}")
                continue
            starts = {m[3] for m in mm}
            print(f"  {src:8s} {lab:5s} 实际起={min(starts)} n={len(qq):4d}", end="  ")
            out = []
            for t in (0, 30, 68):
                v = qq.ex[(qq.a > t) if t == 0 else (qq.a >= t)].dropna()
                out.append(f"≥{t:2d} {100*v.mean():+5.2f}%")
            mg, ms = qq.gs == "G", qq.gs == "S"
            print("  ".join(out) + f"  | G-S {100*(qq.ex[mg].mean()-qq.ex[ms].mean()):+5.2f}%")

    print("\n【阈值敏感性】")
    for t_red, t_bull in [(20, 50), (25, 60), (30, 68), (35, 75)]:
        print(f"  强势>={t_red:2d} {100*(q.a >= t_red).mean():5.1f}%   "
              f"大牛>={t_bull:2d} {100*(q.a >= t_bull).mean():5.1f}%")


if __name__ == "__main__":
    main()
