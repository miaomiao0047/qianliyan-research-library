# -*- coding: utf-8 -*-
"""生成「修正版另存」目录：04-WindAdapter-fixed / 13-MyTT-fixed

原则：原版目录一个字都不动，修正版是独立副本（-fixed 后缀），
每个副本里放 _FIXES.md 记录改了哪几行、为什么改。
"""
import os
import re
import shutil

LIB = os.path.dirname(os.path.abspath(__file__))


def copy_tree(src, dst):
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns(
        "__pycache__", "*.pyc", "_download_manifest.json", "_ARCHIVE-NOTES.md"))


# ---------------------------------------------------------------- WindAdapter
def fix_windadapter():
    src = os.path.join(LIB, "04-WindAdapter")
    dst = os.path.join(LIB, "04-WindAdapter-fixed")
    copy_tree(src, dst)
    changes = []

    # D1: print 语句 -> print()
    p = os.path.join(dst, "example", "factor_loader.py")
    s = open(p, encoding="utf-8").read()
    m = re.search(r"^print (.+)$", s, re.M)
    if m:
        s = s.replace(m.group(0), f"print({m.group(1)})")
        open(p, "w", encoding="utf-8", newline="\n").write(s)
        changes.append(("D1", "example/factor_loader.py", m.group(0).strip(),
                        f"print({m.group(1)})".strip()))

    # D2: 长整型 L 后缀 -> 去掉
    p = os.path.join(dst, "WindAdapter", "tests", "test_windpy.py")
    s = open(p, encoding="utf-8").read()
    n = len(re.findall(r"(?<![\w.])(\d+)L\b", s))
    s2 = re.sub(r"(?<![\w.])(\d+)L\b", r"\1", s)
    if n:
        open(p, "w", encoding="utf-8", newline="\n").write(s2)
        changes.append(("D2", "WindAdapter/tests/test_windpy.py",
                        f"{n} 处数字字面量带 L 后缀", "去掉 L 后缀"))

    # D3: iteritems -> items
    p = os.path.join(dst, "WindAdapter", "factor_loader.py")
    s = open(p, encoding="utf-8").read()
    if "params.iteritems()" in s:
        s = s.replace("params.iteritems()", "params.items()")
        open(p, "w", encoding="utf-8", newline="\n").write(s)
        changes.append(("D3", "WindAdapter/factor_loader.py",
                        "for key, value in params.iteritems():",
                        "for key, value in params.items():"))
    return dst, changes


# ---------------------------------------------------------------- MyTT
RSI_OLD = """def RSI(CLOSE, N=24):                           # RSI指标,和通达信小数点2位相同
    DIF = CLOSE-REF(CLOSE,1) 
    return RD(SMA(MAX(DIF,0), N) / SMA(ABS(DIF), N) * 100)  """

RSI_NEW = """def RSI(CLOSE, N=24):                           # RSI指标,和通达信小数点2位相同
    DIF = CLOSE-REF(CLOSE,1) 
    _dn = SMA(ABS(DIF), N)                       # [FIX-D4] 分母单列，便于判零
    with np.errstate(divide='ignore', invalid='ignore'):
        _v = SMA(MAX(DIF,0), N) / _dn * 100
    return RD(np.where(np.asarray(_dn)==0, 50.0, _v))   # 价格完全不动时取中性 50"""

WR_OLD = """def WR(CLOSE, HIGH, LOW, N=10, N1=6):            #W&R 威廉指标
    WR = (HHV(HIGH, N) - CLOSE) / (HHV(HIGH, N) - LLV(LOW, N)) * 100
    WR1 = (HHV(HIGH, N1) - CLOSE) / (HHV(HIGH, N1) - LLV(LOW, N1)) * 100
    return RD(WR), RD(WR1)"""

WR_NEW = """def WR(CLOSE, HIGH, LOW, N=10, N1=6):            #W&R 威廉指标
    _h,  _l  = HHV(HIGH, N),  LLV(LOW, N)        # [FIX-D4] 分母单列，便于判零
    _h1, _l1 = HHV(HIGH, N1), LLV(LOW, N1)
    _r,  _r1 = _h - _l, _h1 - _l1
    with np.errstate(divide='ignore', invalid='ignore'):
        WR  = (_h  - CLOSE) / _r  * 100
        WR1 = (_h1 - CLOSE) / _r1 * 100
    return (RD(np.where(np.asarray(_r)==0,  50.0, WR)),    # 价格完全不动时取中性 50
            RD(np.where(np.asarray(_r1)==0, 50.0, WR1)))"""

KDJ_OLD = """def KDJ(CLOSE,HIGH,LOW, N=9,M1=3,M2=3):           # KDJ指标
    RSV = (CLOSE - LLV(LOW, N)) / (HHV(HIGH, N) - LLV(LOW, N)) * 100
    K = EMA(RSV, (M1*2-1));    D = EMA(K,(M2*2-1));        J=K*3-D*2
    return K, D, J"""

KDJ_NEW = """def KDJ(CLOSE,HIGH,LOW, N=9,M1=3,M2=3):           # KDJ指标
    _rng = HHV(HIGH, N) - LLV(LOW, N)            # [FIX-D4] 分母单列，便于判零
    with np.errstate(divide='ignore', invalid='ignore'):
        RSV = (CLOSE - LLV(LOW, N)) / _rng * 100
    RSV = np.where(np.asarray(_rng)==0, 50.0, RSV)   # 价格完全不动时取中性 50
    K = EMA(RSV, (M1*2-1));    D = EMA(K,(M2*2-1));        J=K*3-D*2
    return K, D, J"""

CCI_OLD = """def CCI(CLOSE,HIGH,LOW,N=14):  
    TP=(HIGH+LOW+CLOSE)/3
    return (TP-MA(TP,N))/(0.015*AVEDEV(TP,N))"""

CCI_NEW = """def CCI(CLOSE,HIGH,LOW,N=14):  
    TP=(HIGH+LOW+CLOSE)/3
    _md = AVEDEV(TP,N)                           # [FIX-D4] 分母单列，便于判零
    with np.errstate(divide='ignore', invalid='ignore'):
        _v = (TP-MA(TP,N))/(0.015*_md)
    return np.where(np.asarray(_md)==0, 0.0, _v)  # 完全无波动时 CCI 取 0"""


def fix_mytt():
    src = os.path.join(LIB, "13-MyTT")
    dst = os.path.join(LIB, "13-MyTT-fixed")
    copy_tree(src, dst)
    changes = []
    p = os.path.join(dst, "MyTT.py")
    s = open(p, encoding="utf-8").read()
    for tag, old, new in [("RSI", RSI_OLD, RSI_NEW), ("WR", WR_OLD, WR_NEW),
                          ("KDJ", KDJ_OLD, KDJ_NEW), ("CCI", CCI_OLD, CCI_NEW)]:
        if old in s:
            s = s.replace(old, new)
            changes.append((f"D4-{tag}", "MyTT.py", old.splitlines()[0], new.splitlines()[0]))
        else:
            print(f"  ! 未匹配到 {tag}，原文可能已变，跳过")
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    return dst, changes


FIXES_DOC = """# {title} · 修正版说明

> **本目录是副本，原版目录 `{orig}` 未被改动。**
> 修正内容仅针对下面列出的缺陷，其余代码逐字节同原版。

| 编号 | 文件 | 原始写法 | 修正为 |
|---|---|---|---|
{rows}

## 为什么另存而不改原版

资料库要能回答两个问题：**原版长什么样**、**我们改了什么**。
若就地修改，第一个问题就永久失去答案。故原版保持原样（逐字节一致），
修正版独立成目录，两边都可核对。

## 缺陷详情

详见 `00-patches/README.md`（D1~D4 的现象、触发场景、严重性、验证数据）。

{note}
"""


def write_doc(dst, title, orig, changes, note):
    rows = "\n".join(f"| {c[0]} | `{c[1]}` | `{c[2]}` | `{c[3]}` |" for c in changes)
    open(os.path.join(dst, "_FIXES.md"), "w", encoding="utf-8", newline="\n").write(
        FIXES_DOC.format(title=title, orig=orig, rows=rows, note=note))


if __name__ == "__main__":
    d, ch = fix_windadapter()
    print(f"04-WindAdapter-fixed: {len(ch)} 处修正")
    for c in ch:
        print("   ", c[0], c[1])
    write_doc(d, "WindAdapter", "04-WindAdapter", ch,
              "修正后本目录可被 Python 3.11 正常导入/编译；但因缺少 `WindPy` 与 "
              "`xutils/toolz/argcheck/logbook/decouple` 依赖，仍需安装 Wind 终端才能实际取数。\n"
              "换句话说：**这些修正让代码「能读、能导入」，但不能让它「能跑」——数据源才是根本障碍。**")

    d, ch = fix_mytt()
    print(f"13-MyTT-fixed: {len(ch)} 处修正")
    for c in ch:
        print("   ", c[0], c[1])
    write_doc(d, "MyTT", "13-MyTT", ch,
              "`MyTT_plus.py` 只含 HHV/LLV/DSMA/SUMBARSFAST/SAR 等辅助函数，无 RSI/WR/KDJ/CCI，故无需修正；"
              "`MyTT_python2.py` 是 Python 2 专用版本，保持原样。\n"
              "生产实现中的等价修正见 `qianliyan-factor-loader/scripts/mytt_lite.py`。")
