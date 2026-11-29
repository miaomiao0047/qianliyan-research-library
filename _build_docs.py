# -*- coding: utf-8 -*-
"""生成资料库各编号目录的 README.md 与原始公式留档。

抓取日期统一 2026-11-29。网页类只存「出处 + 要点 + 原始公式引用」，不转载全文。
"""
import json
import os

LIB = os.path.dirname(os.path.abspath(__file__))
DATE = "2026-11-29"

# ---------------------------------------------------------------- 网页类资料
WEB = [
    dict(
        d="06-ths-jigou-123",
        num="06", title="同花顺指标平台「机构123」——紫柱一手公式",
        platform="同花顺指标平台（官方 UGC 指标库）",
        url="https://poi.10jqka.com.cn/store/formula/detail/indexid/75220",
        stars="安装 1608 次 · 新鲜度 2019/12/15 · 上传者 张* · v.1",
        points=[
            "指标说明原文：AI机构活跃度。适用于沪深A股，可使用周期：日线、周线、月线（该指标源于金融大师PC端，现已增加到手机端）。",
            "指标中有 3 条划分线：大牛线——表明短期有多支一线强势机构参与操作，有成为大牛实力。",
            "紫柱的视觉来源就是公式里的 `STICKLINE(活跃度>0,...),COLORFF00FF`：COLORFF00FF 是洋红/紫红色，因此「活跃度>0」的柱子显示为紫色 → 市场俗称「紫柱」。",
            "核心只有两个量：3 周期的中国式 RSI（SMA 平滑）与 3 周期的 WR，两者相减。",
        ],
        formula=r"""LC:=REF(CLOSE,1);
RSI5:=(SMA(MAX(CLOSE-LC,0),3,1))/(SMA(ABS(CLOSE-LC),3,1))*100;
WR10:=100*(HHV(HIGH,3)-CLOSE)/(HHV(HIGH,3)-LLV(LOW,3));
活跃度:RSI5-WR10,LINETHICK0,COLORFFFF00;
STICKLINE(活跃度>0,0,活跃度,3,1),COLORFF00FF;
STICKLINE(活跃度>68 AND 活跃度<78,0,活跃度,2,0),COLOR00FFFF;
SC:100*(CLOSE-MA(CLOSE,20)),LINETHICK2,colorred;
MAO:EMA(SC,6),LINETHICK1,colorgreen;
80,POINTDOT,COLOR00FF00;
-100,POINTDOT,COLORFFFF00;""",
        formula_note="抓取文本中第二行 STICKLINE 的比较符被截断（显示为「活跃度78」），此处按同源版本 indexid/79329、118551 补齐为 `活跃度<78`。",
        usage=[
            "**这是本技能紫柱的最终口径**：`decision_indicators.purple_bar()` 的 `活跃度 = RSI(3) − WR(3)` 完全照此实现。",
            "阈值口径必须分清：原作只给了 **0（紫柱）** 和 **68（另画一档青色柱）** 两条线；"
            "我们脚本里的 **30（强势线）是回测自己校准出来的**，不是原作给的——不要对外说成「同花顺的三条线」。",
            "回测校准结果：0 / 30 / 68 三档在 2025-01~2026-11、6 只样本、1902 个交易日上的占比为 48% / 33.5% / 12%，逐级递减。",
        ],
        verdict="✅ 采用（一手来源，作为紫柱正式口径）",
    ),
    dict(
        d="07-gspt-jigou-tanceqi",
        num="07", title="公式平台网 gspt.com「AI·机构探测器 机构活跃度V1.3」",
        platform="公式平台网（gspt.com）",
        url="http://www.gspt.com/gs/4541",
        stars="作者自述：和同花顺正版收费指标一致",
        points=[
            "这是**另一套**机构活跃度算法：不做 RSI−WR，而是取 6 个 K 线形态量（上影线、下影线+涨幅、阳线高度+下影线、阳线高度+上影线、下影线、上影线、高开）的最大值，再 ×1.2 放大灵敏度。",
            "三档阈值：生命线 1.56、强势线 3、大牛线 6。思路与「机构123」完全不同（一个是形态极值，一个是摆动指标差）。",
            "⚠️ 更正说明：项目早期日志把「GS 三指标共振公式」记为出自 gspt.com，**这是错的**。gspt.com 给的是本页的 MAX×1.2 活跃度公式；三指标共振实际来自 70822 的「GS趋势策略」（见 09）。",
        ],
        formula=r"""下影值:=IF(C=O,C,O);
上影线:=(H-上影值)/上影值*100;
涨幅:=(C-REF(C,1))/REF(C,1)*100;
涨幅7日=(C-REF(C,7))/REF(C,7)*100;
高开:=(O-REF(C,1))/REF(C,1)*100;
阳线高度:=(C-O)/O*100;
机构活跃度:MAX(MAX(MAX(MAX(MAX(MAX(上影线+下影线,涨幅),阳线高度+下影线),
            阳线高度+上影线),下影线),上影线),高开)*1.2,coloryellow,NODRAW;
STICKLINE(机构活跃度>=3,0,机构活跃度,9,0),colormagenta;
生命线:1.56,DOTLINE,colorgreen;
强势线:3,colorred;
大牛线:6,DOTLINE,colormagenta;""",
        formula_note="原页公式含大量换行与注释，此处保留计算主干，STICKLINE 配色分支做了归一化排版，逻辑未改。",
        usage=[
            "**未采用为紫柱主口径**。两套算法都自称复刻同花顺，但产出分布不同；我们选了「机构123」因为它是同花顺自家指标平台上的公开源码，一手性更强。",
            "本页价值在于交叉验证：它证明「大牛线」是三档阈值体系里最高的一档，与我们 68 那档语义一致。",
            "留档备查：若将来想换口径，本公式是现成备选（需重新回测校准分布）。",
        ],
        verdict="📖 留档备查（未采用为主口径）",
    ),
    dict(
        d="08-goodguchi-rsi2",
        num="08", title="好股网 goodguchi.com「同花顺机构活跃度AI副图指标」——错误版本",
        platform="好股网（goodguchi.com，站内解压密码 goodgupiao）",
        url="https://goodguchi.com/gupiaogongshi/64987.html",
        stars="更新时间 2022-07-27 · 公式 4.00 KB · 授权方式：指标源码",
        points=[
            "⚠️ **出处更正**：项目早期日志记作「goodgupiao」，实际域名是 **goodguchi.com**；`goodgupiao` 是站内下载包的解压密码/品牌名，不是域名。",
            "⚠️ **这是错误版本**：周期取 2 而不是 3，并且多了一步 `活跃度1:=RSI5-WR10/10`（除以 10）。",
            "除以 10 之后 WR 项被压缩到 0~10，而 RSI 项仍是 0~100，两者量纲不匹配，指标均值被抬到约 45，导致「活跃度>0」几乎天天成立。",
            "配套阈值 1.56 / 3 也正是被压缩后的量纲，与「机构123」的 0 / 68 不可混用。",
        ],
        formula=r"""LC:=REF(CLOSE,1);
RSI5:=(SMA(MAX(CLOSE-LC,0),2,1))/(SMA(ABS(CLOSE-LC),2,1))*100;
WR10:=100*(HHV(HIGH,2)-CLOSE)/(HHV(HIGH,2)-LLV(LOW,2));
活跃度1:=RSI5-WR10/10;      // ← 问题所在：WR 被除以 10
a:=活跃度1/10;
...
生命线 1.56 / 强势线 3""",
        formula_note="原页公式较长且含大量分支，此处只摘录造成口径错误的关键两行与阈值，其余部分见原文链接。",
        usage=[
            "**否决，未采用**。这是项目里唯一一次「指标做废」的教训：按此版本回测，紫柱占比高达 83~91%，等于天天触发，毫无区分度。",
            "正是发现这个问题后，才回头找到「机构123」的 RSI(3)−WR(3) 原始口径并改用。",
            "已在 `references/datasource-map.md` 明确写下这条禁忌：`RSI2-WR2/10 有误，除 10 导致均值 45`。",
        ],
        verdict="❌ 否决（量纲错误，紫柱占比 83~91%）",
    ),
    dict(
        d="09-70822",
        num="09", title="分析家公式网 70822.com（机构活跃程度 / 机构活跃WS / GS趋势策略）",
        platform="分析家公式网（70822.com）",
        url="http://www.70822.com/soft/sort013/sort036/down-164094.html",
        stars="三条相关记录，其中第三条是 GS 三指标共振的真正出处",
        points=[
            "① 机构活跃程度（id=145763，2020-03-08）：与「机构123」**同源**，同为 `RSI(3)−WR(3)`、同为 68 那条线，可作交叉验证。",
            "② 机构活跃WS（down-161724，2024-01-25）：同源公式的改画法版本，另附资金流/涨停统计，主干一致。",
            "③ **GS趋势策略（down-164094）**：这才是「GS 三指标共振」的出处——用 10 日均线、KDJ、MACD 三个条件各投一票，三票全中记 G，票数递减记 S。",
        ],
        formula=r"""/* ③ GS趋势策略（三指标投票）核心 */
G1:=G10G+KDG+MACDG=3;         // 三票全中 -> G
S1:=G10G+KDG+MACDG=2;         // 两票 -> S 档
S2:=G10G+KDG+MACDG=1;
S3:=G10G+KDG+MACDG=0;         // 零票 -> 最弱 S

/* ① 机构活跃程度 —— 与「机构123」同源 */
LC:=REF(CLOSE,1);
RSI5:=(SMA(MAX(CLOSE-LC,0),3,1))/(SMA(ABS(CLOSE-LC),3,1))*100;
WR10:=100*(HHV(HIGH,3)-CLOSE)/(HHV(HIGH,3)-LLV(LOW,3));
活跃度:RSI5-WR10,LINETHICK0,COLORFFFF00;
STICKLINE(活跃度>0,0,活跃度,6,1),COLORFF00FF;
STICKLINE(活跃度>68 AND 活跃度<78,0,活跃度,6,0),COLOR00FFFF;""",
        formula_note="①②③ 分属三个页面：③=http://www.70822.com/soft/sort013/sort036/down-164094.html；②=http://www.70822.com/soft/sort013/sort036/down-161724.html；①=http://www.70822.com/soft/downcopy.asp?id=145763",
        usage=[
            "**① 用于交叉验证紫柱**：三个独立页面给出同一套 RSI(3)−WR(3)，说明这是该指标的主流写法。",
            "**③ 被实现为 `gs_signal(mode='vote')`**：即三指标投票版。",
            "回测结论：投票版 G 后 5 日超额 +0.55%、S 后 +0.69%，**G−S 差 −0.14%，无区分度**，因此降级为「仅供状态描述」，主用 MA20 方向法。",
        ],
        verdict="✅ ① 交叉验证采用 / ⚠️ ③ 实现但回测无区分度",
    ),
    dict(
        d="10-gpzb-top",
        num="10", title="股票指标大全 gpzb.top（原记录「7gpzb」，待确认）",
        platform="股票指标大全（gpzb.top）",
        url="https://www.gpzb.top/",
        stars="通用指标公式站，非紫柱专文",
        points=[
            "⚠️ **不确定项**：本次按「7gpzb」重搜，**未找到该域名**。检索到最接近的是 gpzb.top（股票指标大全），疑为先前记录时误加了前导数字，**但无法确证**。",
            "该站是综合型指标公式站（通达信/同花顺/大智慧公式合集），本次未在其中定位到紫柱/机构活跃度专文。",
            "因此本目录只记录「站名与访问入口」，不虚构内容。若你手上有原链接，我按原链接补录。",
        ],
        formula=None,
        formula_note="",
        usage=[
            "**未采用**。先前把它列为「紫柱多源之一」的证据强度不足——现在能确证的多源是 06（一手）、09①②（同源）、08（错误版本）。",
        ],
        verdict="❓ 证据不足，仅记录入口",
    ),
    dict(
        d="11-juejin",
        num="11", title="掘金《浅析同花顺决策先锋、东方财富主力监控指标设计思路》",
        platform="稀土掘金（juejin.cn）",
        url="https://juejin.cn/post/7587715742051303434",
        stars="目前公开资料里对决策先锋拆解最系统的一篇",
        points=[
            "拆了三块：主力/散户线、暗盘资金（APZJ）、机构活跃度（JGHY）。",
            "**机构活跃度 JGHY**：作者明确指出是「波动强度探测器」——取 6 个与资金活动相关的技术指标（影线、涨幅、高开等）用 MAX 取最大，再 ×1.2 放大灵敏度；阈值 生命线 1.56 / 强势线 3 / 大牛线 6。与 07（gspt）同源思路。",
            "**暗盘资金 APZJ**：核心假设是「默认 K 线波动由大资金引发」（举例 50 万以上视为主力），按 K 线形态把成交量分摊为买量/卖量，再由成交额估资金流入流出；作者称有简版（类 dddx）和需 L2 函数的精细版。",
            "**主力/散户线**：`(收盘价 − MA_n) / MA_n × 调节因子` 再取 EMA，两线交叉代表主导权转移。",
            "作者明确写了「复刻效果和 ths 决策先锋一致，但实现方式不同，不涉及侵权问题」——这句话本身也说明：民间复刻都是「效果对齐」，不是官方算法。",
        ],
        formula=r"""/* 主力/散户线（文中伪代码，非完整源码） */
主力:(CLOSE-MA(CLOSE,x))/MA(CLOSE,x)*[调节因子1] 的 [数字] 日 EMA * [调节因子2]
散户:(CLOSE-MA(CLOSE,y))/MA(CLOSE,y)*[调节因子1] 的 [数字] 日 EMA * [调节因子2]

/* 机构活跃度 JGHY（文中描述，非完整源码） */
机构活跃度 = MAX(6 个形态指标) * 1.2
阈值：生命线 1.56 / 强势线 3 / 大牛线 6

/* 暗盘资金 APZJ（文中伪代码） */
一日资金流入 : 成交额(元) * 买量 / [调节因子]
一日资金流出 : 成交额(元) * 卖量 / [调节因子]
净额        : 一日资金流入 + 一日资金流出""",
        formula_note="原文给的是伪代码，调节因子与周期数字被作者隐去（[调节因子] 为占位）。此处照录，便于看清「哪些是公开的、哪些被省略」。",
        usage=[
            "**原理参考，未采用其代码**。",
            "它对「机构活跃度」有两种民间路线的说明，帮我们判定了 07 与 06 是两套不同算法，避免把 MAX×1.2 误当成紫柱主口径。",
            "它给的暗盘资金思路（按 K 线形态拆分买卖量）与我们采用的「大宗交易代理」是**两条不同路径**：它需要 L2，我们用公开大宗数据，口径更粗但可落地。",
        ],
        verdict="📖 原理参考（未采用代码）",
    ),
    dict(
        d="12-csdn",
        num="12", title="CSDN 同题文章《浅析同花顺决策先锋、东方财富主力监控指标设计思路》",
        platform="CSDN（blog.csdn.net）",
        url="https://blog.csdn.net/qq_42842786/article/details/156297617",
        stars="与 11 同作者同题，内容略异",
        points=[
            "与 11 高度重合：同样拆主力/散户线、暗盘资金 APZJ、机构活跃度 JGHY，同样给出 MAX×1.2 与 1.56/3/6。",
            "差异：本篇暗盘段落措辞改为「参考 ths 决策先锋的效果，效果类似」，并**补充了更多实现细节**——用 COUNT 统计强势天数、连强天数、5 日均值，用于判断活跃度的持续性。",
            "本篇还点出了该指标的局限：只反映波动性，妖股暴涨暴跌也可能触发高分，需结合成交量与位置过滤。",
        ],
        formula=r"""/* 与 11 相同部分不再重复，仅列本篇新增的持续性统计 */
强势天数 : COUNT(机构活跃度>=强势线, N)
连强天数 : 连续满足条件的周期数
五均     : MA(机构活跃度, 5)""",
        formula_note="本篇同样以伪代码/描述为主，未给完整可运行源码。镜像地址：http://www.chinadongda.com/j?qq_42842786/article/details/156297617",
        usage=[
            "**原理参考，未采用代码**。",
            "「连强天数 / 五均」的思路未并入紫柱实现，但与我们 `latest_state()` 输出「当日状态 + 是否抬升」的设计方向一致。",
        ],
        verdict="📖 原理参考（未采用代码）",
    ),
]

# ---------------------------------------------------------------- 官方口径补充
OFFICIAL = [
    dict(
        d="00-official-ths/decision-pioneer",
        title="同花顺官方「决策先锋」产品页——G/S 官方定义",
        url="https://mams.10jqka.com.cn/new/server/html/112916.html",
        points=[
            "**GS 策略官方定义（一手）**：G信号=趋势启动；G区间=上涨趋势良好；S信号=趋势可能结束；S区间=警惕下跌风险。",
            "**机构活跃度三线**：大牛线=极其活跃；强势线=较为活跃；生命线=不活跃。",
            "**三指标共振战法**：G信号 + 暗盘资金流入 + 大牛线上，三者同时共振才算进攻时刻。",
            "官方给的统计：截至 2026 年 8 月，过去一年内出现三指标共振向好的个股，上涨概率 73.13%（官方注明为历史回测，不构成未来收益预期）。",
            "官方同时承认「暗盘资金」是算法还原「大单拆小单」的结果——这解释了为什么民间拿不到原版。",
        ],
        note="这是「GS 只有定义、没有公式」的直接证据：官方页面只描述语义与回测统计，未公开任何计算式。",
    ),
    dict(
        d="00-official-ths/jigou-tanceqi",
        title="同花顺官方「机构探测器」产品页——紫柱/红柱/绿柱官方口径",
        url="https://mams.10jqka.com.cn/new/server/html/113476.html",
        points=[
            "官方配色语义：**紫柱=活跃度极强；红柱=活跃度较强；绿柱=活跃度较弱**。",
            "用法表述：紫柱启动代表机构活跃度异动；紫柱与红柱持续代表机构持续运作、股价走出上涨波段。",
            "页面展示了全市场活跃度统计（大牛线/强势线/生命线/绝命线四档个股数量与占比），说明三档阈值在官方产品里是**全市场分层**工具，不只是单票信号。",
        ],
        note="这条印证了 06 的公式配色：`COLORFF00FF` 紫红 → 紫柱 = 活跃度最强档。",
    ),
    dict(
        d="00-official-ths/poi-variants",
        title="同花顺指标平台同源/变体指标（交叉验证用）",
        url="https://poi.10jqka.com.cn/store/formula/detail/indexid/79329",
        points=[
            "indexid/**79329**「机构活跃度2」（2020-03-06）：与 06 逐字同源，可作交叉验证。",
            "indexid/**118551**「机构活跃公式」（2021-04-25，v.3）：同为 RSI(3)−WR(3) 同源版本。",
            "indexid/**47763**「机构活跃度」（2017-04-13，安装 21945 次）：**另一个完全不同的指标**——按 1/5/10/20/30 日成交额占比分「主力/大户/中户/散筹」，与紫柱无关，别混。",
            "indexid/**241894**「GS趋势决策点」（2023-03-07）：另一种 G/S 画法，用 `EMA(SLOPE(CLOSE,N)*20+CLOSE,M)` 与 `EMA(CLOSE,Q)` 的差值定红绿，并自称「有未来函数」。→ 有未来函数的版本不可用于回测。",
        ],
        note="47763 与 241894 都是「同名不同物」的坑：前者是资金分档，后者有未来函数。",
    ),
]

CODE = [
    ("01-qstock", "qstock", "tkfy920/qstock", "MIT",
     "RPS 相对强度、同花顺资金流口径、问财选股、回测与绘图模块",
     "借鉴 RPS 相对强度作为 G 信号代理（写入 scoring-rubric 第七节）"),
    ("02-stock-picker", "stock-picker", "cbzhang86/stock-picker", "README 声称 MIT（仓库未附 LICENSE 文件）",
     "打板情绪复合分、追高惩罚、动态门槛、技术评分六维、策略与回测脚本",
     "借鉴 4 项量化增强（写入 scoring-rubric 第七节）"),
    ("03-NiuCap", "NiuCap", "jangviktor-web/NiuCap", "MIT（LICENSE 文件为 MIT，GitHub 自动识别为 NOASSERTION 系因版权行含中文）",
     "情绪周期六阶段、连板梯队、龙虎榜后验、ETF 网格、服务端",
     "借鉴情绪周期六阶段与龙虎榜后验（D+1/2/5/10）"),
    ("04-WindAdapter", "WindAdapter", "iLampard/WindAdapter", "MIT",
     "因子字典 data_dict.csv、factor_load 统一入口、MultiIndex/PivotTable 双输出",
     "架构全盘迁移为 qianliyan-factor-loader（数据源换成腾讯）"),
    ("05-pdwind", "pdwind", "fuchen/pdwind", "仓库无 LICENSE 文件",
     "w.wsd/w.wss/w.wsi 返回结构 → MultiIndex、异常转 WindError",
     "接口设计与异常规范被 factor_loader 吸收"),
    ("13-MyTT", "MyTT", "mpquant/MyTT", "README 标注 GPL（仓库无 LICENSE 文本）",
     "通达信/同花顺麦语言公式的 Python 移植：RSI/WR/EMA/中国式SMA/MACD/KDJ/CCI/HHV/LLV",
     "精简为 scripts/mytt_lite.py 供 decision_indicators 使用"),
]


def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def build_web():
    for r in WEB:
        body = [f"# {r['num']} {r['title']}", ""]
        body += ["| 项 | 内容 |", "|---|---|",
                 f"| 出处 | {r['platform']} |",
                 f"| 链接 | <{r['url']}> |",
                 f"| 元信息 | {r['stars']} |",
                 f"| 抓取日期 | {DATE} |", ""]
        body += ["## 原文要点", ""]
        body += [f"- {p}" for p in r["points"]]
        body += ["", "## 原始公式 / 代码（必要引用）", ""]
        if r["formula"]:
            body += ["```text", r["formula"], "```", ""]
            if r["formula_note"]:
                body += [f"> {r['formula_note']}", ""]
        else:
            body += ["（该项无可引用公式）", ""]
            if r["formula_note"]:
                body += [f"> {r['formula_note']}", ""]
        body += ["## 本项目的使用方式", ""]
        body += [f"- {u}" for u in r["usage"]]
        body += ["", "## 采用结论", "", f"**{r['verdict']}**", "",
                 "## 版权与引用说明", "",
                 "本目录仅保存**出处信息、要点摘述与必要的最小公式引用**，用于技术研究与口径核对，"
                 "**不转载原文全文**。公式与文字版权归原作者/原平台所有；如需完整内容请访问上述链接。",
                 ""]
        w(os.path.join(LIB, r["d"], "README.md"), "\n".join(body))
        if r["formula"]:
            w(os.path.join(LIB, r["d"], "source-formula.txt"),
              f"# 来源: {r['url']}\n# 抓取: {DATE}\n# 说明: {r['formula_note'] or '原文照录'}\n\n{r['formula']}\n")


def build_official():
    for r in OFFICIAL:
        body = [f"# {r['title']}", "",
                "| 项 | 内容 |", "|---|---|",
                f"| 链接 | <{r['url']}> |",
                f"| 属性 | 同花顺官方页面（一手口径） |",
                f"| 抓取日期 | {DATE} |", "",
                "## 官方原文要点", ""]
        body += [f"- {p}" for p in r["points"]]
        body += ["", "## 备注", "", r["note"], "",
                 "## 版权与引用说明", "",
                 "本目录仅摘述官方页面要点并保留链接，不转载全文、不复制图片。", ""]
        w(os.path.join(LIB, r["d"], "README.md"), "\n".join(body))


def build_code():
    for d, name, repo, lic, what, usage in CODE:
        mp = os.path.join(LIB, d, "_download_manifest.json")
        info = {}
        if os.path.exists(mp):
            info = json.load(open(mp, encoding="utf-8"))
        body = [f"# {name}", "",
                "| 项 | 内容 |", "|---|---|",
                f"| 仓库 | <https://github.com/{repo}> |",
                f"| 许可证 | {lic} |",
                f"| 抓取日期 | {DATE} |",
                f"| 已下载 | {info.get('files', 0)} 个文件 · {info.get('bytes', 0)/1024:.1f} KB |",
                f"| 跳过统计 | `{info.get('skipped', {})}` |", "",
                "## 项目内容", "", what, "",
                "## 本项目的借鉴点", "", usage, "",
                "## 下载范围说明", "",
                "为控制仓库体积、保证可审计，**只下载源码 / 文档 / 配置文件**，"
                "已跳过：数据文件（csv/xlsx/pkl/h5）、图片、二进制、模型权重、`archive/` 等归档目录、"
                "`node_modules`/`__pycache__`。因此本目录**不等于原仓库完整快照**，需要完整代码请访问上方仓库地址。",
                "",
                f"逐文件清单见 `_download_manifest.json`（含每个文件的路径与字节数）。", "",
                "## 版权说明", "",
                f"代码版权归原作者所有，按原仓库许可证（{lic}）使用。"
                "本仓库仅作技术研究留存，未做商业使用；若许可证缺失或不明，"
                "**请勿再分发**，仅作本地研究引用。", ""]
        w(os.path.join(LIB, d, "_ARCHIVE-NOTES.md"), "\n".join(body))


if __name__ == "__main__":
    build_web()
    build_official()
    build_code()
    print("docs built")
    for r in WEB:
        print(" ", r["d"])
    for r in OFFICIAL:
        print(" ", r["d"])
