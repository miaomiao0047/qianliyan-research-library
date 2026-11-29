# -*- coding: utf-8 -*-
"""
_selfcheck_indicators.py — 决策先锋指标的自检（不依赖 mytt_lite 的手算对照）
============================================================================
为什么需要它：2026-11-30 审计时出现过一次「同一天同一只票，活跃度一会儿 69.35、
一会儿 34.5」的怪现象，事后无法复现。这类数字必须能独立验真——否则改了半天
不知道改对了没有。

本脚本用**完全独立的手算**（只用 pandas 的 ewm/rolling，不 import mytt_lite）
复算 RSI(3) / WR(3) / 活跃度，与模块输出逐位对照；再验一遍「价格完全不动」时
是否既不 NaN 也不出紫柱。

用法：
    D:/Python3.11/python.exe _selfcheck_indicators.py            # 默认茅台
    D:/Python3.11/python.exe _selfcheck_indicators.py 600900.SH  # 指定标的
"""
import sys
import warnings

import numpy as np
import pandas as pd

sys.path.insert(0, r"C:\Users\50592\.workbuddy\skills\qianliyan-factor-loader\scripts")
warnings.filterwarnings("ignore")

import decision_indicators as di   # noqa: E402
import mytt_lite as M              # noqa: E402

TOL = 1e-6


def hand_rsi(C, N=3):
    """通达信中国式 SMA 的独立实现：alpha = M/N，ewm(adjust=False)"""
    dif = pd.Series(C).diff()
    up = dif.clip(lower=0).ewm(alpha=1 / N, adjust=False).mean()
    dn = dif.abs().ewm(alpha=1 / N, adjust=False).mean()
    return (up / dn * 100).values


def hand_wr(C, H, L, N=3):
    hh = pd.Series(H).rolling(N).max()
    ll = pd.Series(L).rolling(N).min()
    return ((hh - pd.Series(C)) / (hh - ll) * 100).values


def check_one(code):
    df = di._load_ohlcv(code, "2025-07-17", "2026-11-30", source="eastmoney")
    if df.empty:
        print(f"  !! {code} 取数为空")
        return False
    C, H, L = df.close.values, df.high.values, df.low.values

    r_hand, r_mod = hand_rsi(C), np.asarray(M.RSI_safe(C, 3), float)
    w_hand, w_mod = hand_wr(C, H, L), np.asarray(M.WR_safe(C, H, L, 3)[0], float)
    a_hand = r_hand - w_hand
    a_mod = np.asarray(di._active_series(df), float)

    ok = True
    for name, a, b in [("RSI(3)", r_hand, r_mod), ("WR(3)", w_hand, w_mod),
                       ("活跃度", a_hand, a_mod)]:
        m = np.isfinite(a) & np.isfinite(b)
        d = float(np.abs(a[m] - b[m]).max()) if m.any() else 0.0
        nan_same = np.array_equal(np.isnan(a), np.isnan(b))
        flag = "OK" if (d <= TOL and nan_same) else "!!"
        ok &= (d <= TOL and nan_same)
        print(f"  {flag} {name:6s} 最大偏差 {d:.2e}  NaN位置一致={nan_same}")

    last = df.index[-1].date()
    print(f"  → {code} {last} 收盘 {df.close.iloc[-1]:.2f}  "
          f"RSI {r_mod[-1]:.2f}  WR {w_mod[-1]:.2f}  活跃度 {a_mod[-1]:.2f}  "
          f"紫柱={a_mod[-1] > 0} 强势={a_mod[-1] >= 30} 大牛={a_mod[-1] >= 68}")
    return ok


def check_flat():
    """价格完全不动：原版全 NaN，加固版应给中性值 → 活跃度恒 0"""
    f = np.full(80, 10.0)
    a = np.asarray(M.RSI_safe(f, 3) - M.WR_safe(f, f, f, 3)[0], float)
    tail = a[20:]
    ok = (not np.isnan(tail).any()) and (not np.isinf(a).any()) and np.allclose(tail, 0.0)
    raw_nan = int(np.isnan(np.asarray(M.RSI(f, 3), float)).sum())
    print(f"  {'OK' if ok else '!!'} 横盘 80 根：原版 RSI NaN {raw_nan}/80，"
          f"加固版稳态活跃度 {np.unique(np.round(tail, 6))}，无 NaN/inf")
    return ok


def main():
    code = sys.argv[1] if len(sys.argv) > 1 else "600519.SH"
    print(f"【手算对照】{code}")
    ok1 = check_one(code)
    print("【横盘加固】")
    ok2 = check_flat()
    print("\n结论：" + ("全部通过" if (ok1 and ok2) else "存在不一致，需排查"))
    return 0 if (ok1 and ok2) else 1


if __name__ == "__main__":
    sys.exit(main())
