# MyTT · 修正版说明

> **本目录是副本，原版目录 `13-MyTT` 未被改动。**
> 修正内容仅针对下面列出的缺陷，其余代码逐字节同原版。

| 编号 | 文件 | 原始写法 | 修正为 |
|---|---|---|---|
| D4-RSI | `MyTT.py` | `def RSI(CLOSE, N=24):                           # RSI指标,和通达信小数点2位相同` | `def RSI(CLOSE, N=24):                           # RSI指标,和通达信小数点2位相同` |
| D4-WR | `MyTT.py` | `def WR(CLOSE, HIGH, LOW, N=10, N1=6):            #W&R 威廉指标` | `def WR(CLOSE, HIGH, LOW, N=10, N1=6):            #W&R 威廉指标` |
| D4-KDJ | `MyTT.py` | `def KDJ(CLOSE,HIGH,LOW, N=9,M1=3,M2=3):           # KDJ指标` | `def KDJ(CLOSE,HIGH,LOW, N=9,M1=3,M2=3):           # KDJ指标` |
| D4-CCI | `MyTT.py` | `def CCI(CLOSE,HIGH,LOW,N=14):  ` | `def CCI(CLOSE,HIGH,LOW,N=14):  ` |

## 为什么另存而不改原版

资料库要能回答两个问题：**原版长什么样**、**我们改了什么**。
若就地修改，第一个问题就永久失去答案。故原版保持原样（逐字节一致），
修正版独立成目录，两边都可核对。

## 缺陷详情

详见 `00-patches/README.md`（D1~D4 的现象、触发场景、严重性、验证数据）。

`MyTT_plus.py` 只含 HHV/LLV/DSMA/SUMBARSFAST/SAR 等辅助函数，无 RSI/WR/KDJ/CCI，故无需修正；`MyTT_python2.py` 是 Python 2 专用版本，保持原样。
生产实现中的等价修正见 `qianliyan-factor-loader/scripts/mytt_lite.py`。
