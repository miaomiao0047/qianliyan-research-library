# WindAdapter · 修正版说明

> **本目录是副本，原版目录 `04-WindAdapter` 未被改动。**
> 修正内容仅针对下面列出的缺陷，其余代码逐字节同原版。

| 编号 | 文件 | 原始写法 | 修正为 |
|---|---|---|---|
| D1 | `example/factor_loader.py` | `print factor_load('2014-01-01', '2014-01-10', 'close', sec_id='ashare', is_index=True, freq='D', save_file='close.pkl')` | `print(factor_load('2014-01-01', '2014-01-10', 'close', sec_id='ashare', is_index=True, freq='D', save_file='close.pkl'))` |
| D2 | `WindAdapter/tests/test_windpy.py` | `4 处数字字面量带 L 后缀` | `去掉 L 后缀` |
| D3 | `WindAdapter/factor_loader.py` | `for key, value in params.iteritems():` | `for key, value in params.items():` |

## 为什么另存而不改原版

资料库要能回答两个问题：**原版长什么样**、**我们改了什么**。
若就地修改，第一个问题就永久失去答案。故原版保持原样（逐字节一致），
修正版独立成目录，两边都可核对。

## 缺陷详情

详见 `00-patches/README.md`（D1~D4 的现象、触发场景、严重性、验证数据）。

修正后本目录可被 Python 3.11 正常导入/编译；但因缺少 `WindPy` 与 `xutils/toolz/argcheck/logbook/decouple` 依赖，仍需安装 Wind 终端才能实际取数。
换句话说：**这些修正让代码「能读、能导入」，但不能让它「能跑」——数据源才是根本障碍。**
