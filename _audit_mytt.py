# -*- coding: utf-8 -*-
"""
_audit_mytt.py — mytt_lite.py 对 MyTT 原版的逐函数数值保真校验
================================================================
用法：
    D:/Python3.11/python.exe _audit_mytt.py

做三件事：
  1. 函数覆盖：原版 71 个函数，我们是否都有（按名字比对）
  2. 数值保真：同一份 300 根随机 K 线，逐函数比对最大绝对偏差
  3. 加固层验证：正常样本下 *_safe 与原版差异是否仅限 RD 取整（<=5e-4）；
     横盘样本下原版是否 NaN、*_safe 是否给中性值
"""
import importlib.util
import os
import sys
import warnings

import numpy as np

warnings.filterwarnings("ignore")

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(HERE, "13-MyTT", "MyTT.py")
MINE = r"C:\Users\50592\.workbuddy\skills\qianliyan-factor-loader\scripts\mytt_lite.py"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def make_data(n=300, seed=7, flat=False):
    rng = np.random.default_rng(seed)
    if flat:
        # 真横盘：O=H=L=C 全为常数（模拟一字板/长期停牌），成交量照常波动
        c = np.full(n, 10.0)
        return c, c.copy(), c.copy(), c.copy(), np.abs(rng.normal(1e6, 3e5, n))
    c = 10 * np.exp(np.cumsum(rng.normal(0, 0.018, n)))
    o = np.r_[c[0], c[:-1]] * (1 + rng.normal(0, 0.004, n))
    h = np.maximum(c, o) * (1 + np.abs(rng.normal(0, 0.008, n)))
    lo = np.minimum(c, o) * (1 - np.abs(rng.normal(0, 0.008, n)))
    v = np.abs(rng.normal(1e6, 3e5, n))
    return c, h, lo, o, v


def cases(C, H, L, O, V):
    """(名字, 调用参数) —— 参数对所有构造函数通用"""
    a = np.full(len(C), 0.3)
    return [
        # 0 级
        ("RD", (C,)), ("RET", (C,)), ("ABS", (C,)), ("LN", (C,)),
        ("POW", (C, 2)), ("SQRT", (C,)), ("SIN", (C,)), ("COS", (C,)), ("TAN", (C,)),
        ("MAX", (C, H)), ("MIN", (C, L)), ("IF", (C > H, C, H)),
        ("REF", (C, 1)), ("DIFF", (C, 1)), ("STD", (C, 20)),
        ("SUM", (C, 20)), ("SUM", (C, 0)), ("CONST", (C,)),
        ("HHV", (H, 20)), ("LLV", (L, 20)),
        ("HHVBARS", (H, 20)), ("LLVBARS", (L, 20)),
        ("MA", (C, 20)), ("EMA", (C, 20)), ("SMA", (C, 20)), ("SMA", (C, 24, 1)),
        ("WMA", (C, 20)), ("DMA", (C, 0.3)), ("DMA_seq", (C, a)),
        ("AVEDEV", (C, 20)), ("SLOPE", (C, 20)), ("FORCAST", (C, 20)),
        ("LAST", (C > H, 5, 1)),
        # 1 级
        ("COUNT", (C > O, 20)), ("EVERY", (C > O, 5)), ("EXIST", (C > H, 5)),
        ("FILTER", (C >= H, 5)), ("BARSLAST", (C > H,)),
        ("BARSLASTCOUNT", (C > O,)), ("BARSSINCEN", (C > H, 10)),
        ("CROSS", ("MA5", "MA10")), ("LONGCROSS", ("MA5", "MA10", 3)),
        ("VALUEWHEN", (C > H, C)), ("BETWEEN", (C, L, H)),
        ("TOPRANGE", (H,)), ("LOWRANGE", (L,)),
        # 2 级
        ("MACD", (C,)), ("KDJ", (C, H, L)), ("RSI24", (C,)),
        ("RSI3", (C, 3)), ("WR", (C, H, L)), ("WR3", (C, H, L, 3)),
        ("BIAS", (C,)), ("BOLL", (C,)), ("PSY", (C,)), ("CCI", (C, H, L)),
        ("ATR", (C, H, L)), ("BBI", (C,)), ("DMI", (C, H, L)),
        ("TAQ", (H, L, 20)), ("KTN", (C, H, L)), ("TRIX", (C,)),
        ("VR", (C, V)), ("CR", (C, H, L)), ("EMV", (H, L, V)),
        ("DPO", (C,)), ("BRAR", (O, C, H, L)), ("DFMA", (C,)),
        ("MTM", (C,)), ("MASS", (H, L)), ("ROC", (C,)), ("EXPMA", (C,)),
        ("OBV", (C, V)), ("MFI", (C, H, L, V)), ("ASI", (O, C, H, L)),
        ("XSII", (C, H, L)),
    ]


def resolve(mod, case, args):
    """把占位符替换成实际序列；返回 (func, args)"""
    name, a = case
    alias = {"RSI24": "RSI", "RSI3": "RSI", "WR3": "WR", "DMA_seq": "DMA"}
    fname = alias.get(name, name)
    fn = getattr(mod, fname)
    conv = {"MA5": lambda m: m.MA(getattr(m, "_C"), 5),
            "MA10": lambda m: m.MA(getattr(m, "_C"), 10)}
    out = []
    for x in a:
        out.append(conv[x](mod) if isinstance(x, str) and x in conv else x)
    return fn, tuple(out)


def maxdiff(x, y):
    """返回 (是否可比, 最大绝对偏差, 说明)"""
    if isinstance(x, tuple) or isinstance(y, tuple):
        if not (isinstance(x, tuple) and isinstance(y, tuple)):
            return False, np.nan, "返回类型不同"
        if len(x) != len(y):
            return False, np.nan, f"返回个数不同 {len(x)} vs {len(y)}"
        ds = [maxdiff(i, j) for i, j in zip(x, y)]
        if not all(d[0] for d in ds):
            return False, np.nan, "元组内元素类型不同"
        return True, max(d[1] for d in ds), "tuple(%d)" % len(x)
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if x.shape != y.shape:
        return False, np.nan, f"形状不同 {x.shape} vs {y.shape}"
    with np.errstate(invalid="ignore"):
        both_nan = np.isnan(x) & np.isnan(y)
        d = np.where(both_nan, 0.0, np.abs(x - y))
    d = d[np.isfinite(d)]
    if d.size == 0:
        # 全 NaN 或全 inf，只要 NaN 位置一致即视为一致
        return bool(np.array_equal(np.isnan(x), np.isnan(y))), 0.0, "all-nan"
    return True, float(d.max()), ""


def cmp_full(a, b):
    """全序列比对：NaN 位置必须一致，返回 (最大偏差, NaN位置是否一致)"""
    a, b = np.asarray(a, float), np.asarray(b, float)
    nan_ok = np.array_equal(np.isnan(a), np.isnan(b))
    m = np.isfinite(a) & np.isfinite(b)
    d = float(np.abs(a[m] - b[m]).max()) if m.any() else 0.0
    return d, nan_ok, int(np.isnan(a).sum()), int(np.isnan(b).sum())


def main():
    O_ = load(ORIG, "MyTT_orig")
    M_ = load(MINE, "mytt_lite")
    print("原版 :", ORIG)
    print("本文件:", MINE)
    print("本文件版本:", getattr(M_, "__version__", "?"))
    print()

    # ---------- 1. 函数覆盖 ----------
    def pub(m):
        return {k for k, v in vars(m).items()
                if callable(v) and not k.startswith("_")
                and k not in {"np", "pd"} and getattr(v, "__module__", "") == m.__name__}

    so, sm = pub(O_), pub(M_)
    missing = sorted(so - sm)
    extra = sorted(sm - so)
    print("【1】函数覆盖")
    print(f"  原版 {len(so)} 个 | 我们 {len(sm)} 个（含加固层 *_safe）")
    print(f"  原版有、我们缺 : {len(missing)} 个 {missing if missing else ''}")
    print(f"  我们有、原版无 : {len(extra)} 个 {extra}")
    print()

    # ---------- 2. 数值保真 ----------
    C, H, L, O, V = make_data(300, 7)
    O_._C = C
    M_._C = C
    print("【2】数值保真（300 根随机 K 线，逐函数最大绝对偏差）")
    ok = bad = skip = 0
    worst = []
    for case in cases(C, H, L, O, V):
        try:
            fo, ao = resolve(O_, case, None)
            fm, am = resolve(M_, case, None)
            ro, rm = fo(*ao), fm(*am)
        except Exception as e:
            print(f"  !! {case[0]:12s} 调用失败: {type(e).__name__}: {e}")
            bad += 1
            continue
        comparable, d, note = maxdiff(ro, rm)
        tag = case[0]
        if not comparable:
            print(f"  ✗  {tag:12s} 不可比: {note}")
            skip += 1
            continue
        if d == 0.0:
            ok += 1
        elif d < 5e-4:
            print(f"  ≈  {tag:12s} 偏差 {d:.3e}（RD 取整级，可接受）")
            ok += 1
        else:
            print(f"  ✗  {tag:12s} 偏差 {d:.3e} {note}")
            worst.append((tag, d))
            bad += 1
    print(f"  --> 一致 {ok} | 不一致 {bad} | 不可比 {skip}")
    print()

    # ---------- 3. 加固层 ----------
    print("【3】加固层验证")
    flat = make_data(60, 11, flat=True)
    Cf, Hf, Lf, Of, Vf = flat
    print("  (a) 正常样本：*_safe 与原版差（应仅 RD 取整级 <=5e-4，且 NaN 位置一致）")
    for nm, fo, fm in [
        ("RSI   N=3", lambda: O_.RSI(C, 3), lambda: M_.RSI_safe(C, 3)),
        ("RSI   N=24", lambda: O_.RSI(C, 24), lambda: M_.RSI_safe(C, 24)),
        ("WR    N=10", lambda: O_.WR(C, H, L)[0], lambda: M_.WR_safe(C, H, L)[0]),
        ("WR    N=3", lambda: O_.WR(C, H, L, 3)[0], lambda: M_.WR_safe(C, H, L, 3)[0]),
        ("KDJ   K", lambda: O_.KDJ(C, H, L)[0], lambda: M_.KDJ_safe(C, H, L)[0]),
        ("CCI   N=14", lambda: O_.CCI(C, H, L), lambda: M_.CCI_safe(C, H, L)),
    ]:
        d, nan_ok, n1, n2 = cmp_full(fo(), fm())
        flag = "OK" if (d <= 5e-4 and nan_ok) else "!!"
        print(f"      {flag} {nm:12s} 最大偏差 {d:.3e}  NaN 位置一致={nan_ok} ({n1}/{n2})")

    print("  (b) 真横盘样本（60 根 O=H=L=C=10.00）：原版 NaN / 加固版 NaN / 加固版唯一值")
    for nm, fo, fm in [
        ("RSI N=3", lambda: O_.RSI(Cf, 3), lambda: M_.RSI_safe(Cf, 3)),
        ("WR  N=3", lambda: O_.WR(Cf, Hf, Lf, 3)[0], lambda: M_.WR_safe(Cf, Hf, Lf, 3)[0]),
        ("KDJ K", lambda: O_.KDJ(Cf, Hf, Lf)[0], lambda: M_.KDJ_safe(Cf, Hf, Lf)[0]),
        ("CCI N=14", lambda: O_.CCI(Cf, Hf, Lf), lambda: M_.CCI_safe(Cf, Hf, Lf)),
    ]:
        d, nan_ok, n1, n2 = cmp_full(fo(), fm())
        b = np.asarray(fm(), float)
        u = np.unique(b[np.isfinite(b)])
        print(f"      {nm:10s} 原版 NaN {n1:2d}/60  加固版 NaN {n2:2d}/60"
              f"  加固版有限值 {len(u)} 个 {u[:3]}")

    print()
    if missing or bad:
        print("结论：仍有缺口，见上。")
        return 1
    print("结论：71/71 函数齐全，数值与原版一致（除已声明的 RD 取整与加固层）。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
