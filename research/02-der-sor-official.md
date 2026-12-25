# 02 DER/SOR 官方口径逐项（纯说话人视角）

> 范围：只看说话人分离/归属（diarization）相关官方数字——DER@0.25s、SOR@0.6s、ovF1、tcp@5s 对说话人的含义、mini vs 30B、collar/final600 评分口径。cpWER/cpCER 只一笔带过。
> 核查日期：2026-12-25。未运行任何推理，未下载权重。

## 结论先行

1. **mini 的纯说话人官方成绩与 30B 基本打平（六 split），但盲测集明显更差。** 六个双语 split 宏平均 DER@0.25s：mini **6.26%** vs 30B **6.28%**（差 0.02pp，可视为持平）；CHiME-8 NOTSOFAR-1（160 场盲测单通道）：mini **6.26%** vs 30B **5.43%**（mini 差 +0.83pp）。注意 mini 两个集 DER 恰好同为 6.26%，是官方表原样如此，不是笔误转抄（两处独立表格一致）。
2. **重叠召回 SOR@0.6s 方向不一致：六 split mini 输、NOTSOFAR mini 赢。** 六 split：mini 81.42% vs 30B 84.57%（-3.15pp）；NOTSOFAR-1：mini 93.02% vs 30B 91.90%（+1.12pp）。但 SOR 是官方自创的**纯召回**指标（只奖不罚），必须配 ovF1 看：六 split ovF1 mini 77.10% 反而高于 30B 的 76.00%。即 mini 在六 split 上「持续重叠事件漏检更多、但帧级重叠判定更准（少虚报）」。
3. **mini 逐 split 的 DER/SOR 官方未公开（查不到）。** 官方只给六 split 宏平均 + NOTSOFAR 总数；逐 split 明细只有 30B 在技术报告 Table 2 里有（见下表）。所以 mini 在 AMI（英文）上到底多差、中文两个集多好，官方口径下无法拆——这是复现/选型时最大的信息缺口。
4. **DER 数字带两个「宽容」条件，和 collar=0 的系统不可直接比：** ±250ms collar（每个参考边界两侧各 250ms 不计分）+ 重叠语音计入；六 split 还用了官方自建的 `final600` 参考归一化。不过官方附录证明 final600 对 dots.scribe 本身是**不利**的（30B 原始标注 DER 6.01% → final600 后 6.28%，+0.27pp），不是给自己刷分；真正危险的是阈值选得更小（如 200ms）会让排名翻转，600ms 的理由是必须 >2×collar=500ms。
5. **所有 mini 数字都是 vLLM BF16 + XGrammar + AntiRep 口径**（GPU、受约束解码+抗重复），官方明说本地 Transformers 结果可能不同；speech.cpp GGUF（CPU）更不在此口径内。纯说话人实测若走 GGUF，DER/SOR 须重新测，不能拿 6.26%/81.42% 当预期值直接对表。

## 证据与数字

### 证据分级

| 级别 | 来源 | 日期 | 说明 |
|---|---|---|---|
| A（官方一手） | GitHub README `studio-dots-ai/dots.scribe` https://github.com/studio-dots-ai/dots.scribe | mini 发布 2026-12-23，核查 2026-12-25 | mini/30B 总表、DER 评分说明、vLLM 口径 |
| A（官方一手） | HF 模型卡 `dots-studio/dots.scribe-mini` https://huggingface.co/dots-studio/dots.scribe-mini | 2026-12-23/24 更新，核查 2026-12-25 | 与 README 一致，另有 ovF1 77.10%、对比口径说明 |
| A-（官方论文，仅 30B） | 技术报告 arXiv:2612.37240 https://arxiv.org/html/2612.37240 | 2026-12-22 提交 | 逐 split 明细、指标定义、final600 附录；**不含 mini**（mini 晚一天发布） |
| B（第三方转述） | VibeLeaderboard 等 | 2026-12-23 | 只作交叉核对，不作数字依据 |

### 总表：mini vs 30B（官方，A 级）

六 split = AMI（EN）+ AliMeeting（ZH）+ AISHELL-4（ZH）各 Short（≤60s）/Long（~10min），共 2,359 条（Short 2,163 条/31.5h，Long 196 场/32.0h；每条 1–7 位说话人）。NOTSOFAR-1 = 160 场盲测单通道、3–7 人。mini 成绩为 vLLM BF16 + XGrammar + AntiRep；30B 为原 head-to-head 评测。

| 评测集 | 模型 | DER@0.25s ↓ | SOR@0.6s ↑ | ovF1 ↑ | tcp@5s ↓ |
|---|---|---:|---:|---:|---:|
| 六双语 split（宏平均） | dots.scribe-mini | **6.26%** | 81.42% | **77.10%** | 15.23% |
| 六双语 split（宏平均） | dots.scribe 30B | 6.28% | **84.57%** | 76.00% | **14.62%** |
| NOTSOFAR-1（盲测） | dots.scribe-mini | 6.26% | **93.02%** | 未公开 | 25.56% |
| NOTSOFAR-1（盲测） | dots.scribe 30B | **5.43%** | 91.90% | 85.19% | **23.25%** |

（cpWER/cpCER 一笔带过：六 split mini 14.88%、30B 约 14.30–14.31%（论文 14.30 与模型卡对比段 14.31 有 0.01 舍入差）；NOTSOFAR mini 24.67%、30B 22.50%。）

读法（纯说话人）：

- DER 六 split 持平、盲测输 0.83pp——mini 的说话人归属在「自建 split」上不输 30B，在未见过的房间/说话人（NOTSOFAR 官方盲集）上差距才显现，后者更接近真实泛化。
- SOR 与 DER 方向相反不矛盾：SOR 只数「≥0.6s 的参考重叠事件被预测重叠覆盖 ≥50%」的比例，多报重叠不扣分；DER 里多报（FA）和错归属（Conf）都扣分。mini 在 NOTSOFAR 上 SOR 更高但 DER 更差，说明它更敢报重叠、但边界/归属更粗。
- ovF1（帧级重叠 F1，精确率与召回率调和）六 split mini 77.10% > 30B 76.00%，与 SOR 排序相反，进一步说明 mini 不是全面更差，而是重叠判定偏保守精准、漏持续事件。NOTSOFAR 的 mini ovF1 官方未给，无法判断那边是否靠虚报换召回——**未核实项**。

### 六个 split 逐项：只有 30B 有，mini 查不到

下表为 30B 技术报告 Table 2 原值（A- 级），列出是为看清各集难度结构；**mini 对应格子官方未公开，禁止用 30B 结构推 mini**。

| Split | 条数 | DER@0.25s ↓ | SOR@0.6s ↑ | ovF1 ↑ |
|---|---:|---:|---:|---:|
| AMI Short（EN） | 602 | 9.54% | 80.18% | 73.95% |
| AMI Long（EN） | 56 | 9.07% | 82.00% | 74.34% |
| AliMeeting Short（ZH） | 737 | 5.50% | 89.03% | 85.70% |
| AliMeeting Long（ZH） | 60 | 4.58% | 89.09% | 84.67% |
| AISHELL-4 Short（ZH） | 824 | 4.54% | 83.97% | 68.58% |
| AISHELL-4 Long（ZH） | 80 | 4.44% | 83.13% | 68.76% |
| 宏平均（6 split 简单平均） | 2,359 | 6.28% | 84.57% | 76.00% |

要点：

- **AMI（英文）DER 约 9.1–9.5%，是中文两集（4.4–5.5%）的近两倍**；宏平均 6.26%/6.28% 被中文集拉低。只测中文会议时预期应锚中文集量级，只测英文则锚 AMI——但 mini 逐集未知，只能锚宏平均并标注不确定性。
- Long（~10min）DER 全面优于 Short（宏 6.03% vs 6.53%），官方归因于长上下文利于说话人判别；即切短片段测 DER 会系统性偏悲观。
- 宏平均是 6 个 split 的**简单平均**（非按时长/条数加权）：Short 三集 DER 均值 6.53、Long 6.03，再平均得 6.28，与官方一致（本路复算核对）。Long 只有 196 场却占一半权重，宏平均对长会议表现敏感。

### 评分口径对 DER 的影响（逐项）

| 口径项 | 官方做法 | 对 DER 的影响/可比性 |
|---|---|---|
| Collar | ±250ms（参考边界两侧各 250ms 不计分），两评测集一致 | 边界误差 ≤250ms 免费。**与 collar=0 口径（如 DIHARD/pyannote 社区数）不可直接比**，同系统 collar=0 的 DER 必然更高；官方未公布 collar=0 数（查不到） |
| 重叠语音 | 计入评分（overlap included） | 比「忽略重叠」口径更严、更真实；漏报第二说话人直接计 Miss |
| 聚合方式 | split 内 corpus-pooled（Miss+FA+Conf 时长求和再除以参考语音总时长），split 间简单宏平均 | 见上：Long 权重被放大 |
| 评分工具 | MeetEval v0.4.3，全时长 UEM（论文 §3.2）；split 与对齐标注发布于 Open-Bench `dots_scribe_eval_short_long`，评分脚本随代码发布 | 可复现性较好：拿到预测 JSON 即可同口径复算 DER/SOR |
| `final600`（仅六 split） | 用 FireRedVAD 只在**单说话人跨度内部**切开 >600ms 停顿，带文本边界校验防切掉弱尾音；共修 1,180 处、约 18.4min；重叠区间、波形、转写文本不动。NOTSOFAR 用未修改的官方参考 | 见下段量化 |
| 推理口径（mini） | vLLM BF16 + XGrammar（JSON 结构约束）+ AntiRep（抗重复），TM2S 2s 时间锚 | 约束解码保证段结构合法、抗重复防长输出退化；Transformers/GGUF 路径官方明说结果可能不同，DER 差异量级未公布 |

**final600 量化（30B，论文附录 A，同一批预测只换参考标注）：**

- 原始标注宏 DER 6.01% → final600 后 6.28%（**+0.27pp，对 dots.scribe 不利**，主因边界 FA 1.24%→1.66%）；同期 Nemotron-3.5 反而 -0.28pp。官方以此主张归一化不是给自己刷分，排名在两种参考下不变（30B 两种口径均第一，5/6 split 第一）。
- 但阈值本身是敏感旋钮：AMI Short 上只改单说话人停顿切分阈值（原始→200ms），Nemotron 的 DER 从 24.05% 变到 14.12%、排名第五变第一。600ms 的硬理由：collar 两侧合计 500ms，阈值 <500ms 时相邻段 collar 在静音段重叠、整段停顿被屏蔽且分母缩水；600ms 是严格大于 2×collar 的最紧选择。
- 对纯说话人实测的含义：自己测 DER 时必须声明参考标注停顿约定 + collar，否则数字和官方 6.26% 没法对表；用原始语料标注测，预期比 final600 口径略低（30B 差 -0.27pp，mini 差多少未知）。

**SOR@0.6s 定义与盲区：** 参考重叠事件（连续 ≥0.6s；六 split 语料共 6,239 个事件、NOTSOFAR 9,482 个）中，预测重叠覆盖其时长 ≥50% 的比例。盲区：① <0.6s 的短插话/附和（backchannel）不计，官方在 OOD 集改用 SOR@0s，mini 无此数；② 纯召回，多报重叠不罚，必须配 ovF1；③ 不看重叠里是谁，归属错了 SOR 照样得分（归属由 DER 的 Conf 管）。

### tcp@5s 对说话人的含义

tcp@5s（time-constrained cpWER/cpCER）：先按说话人做最优置换匹配（cp 的归属惩罚），再加时间约束——预测词只有落在参考词区间 ±5s 内才可匹配，超时即计错。它把「说错内容、归错人、时间戳漂移」三件事捆在一个数里。

- mini 六 split tcp 15.23% vs cp 14.88%，差 **+0.35pp**；30B 差约 +0.32pp。差值小说明绝大多数词的时间戳落在参考 ±5s 内、长会议时间漂移受控（TM2S 锚点的作用）。
- 但 ±5s 对纯说话人用途非常宽容：段边界偏 1–2s、短轮次整体错位都可能不被 tcp 抓住。**tcp 好 ≠ 边界准**；边界精度要看 DER（collar 250ms）及其 Miss/FA/Conf 分解。mini 的 DER 分解官方未公布（30B 附录有，mini 查不到）。

## 与五问的关系（按新范围：只测纯说话人）

- **准确率（说话人版）**：官方口径下 mini DER 6.26%（六 split 宏平均，final600+collar250）、盲测 6.26%（原始参考+collar250），SOR 81.42%/93.02%。这是「ASR+说话人一体生成」顺带产出的分离质量，不是独立 diarization 头的成绩；与 sherpa/pyannote 纯分离管线对比时须统一 collar 与参考约定再比。
- **是否纯说话人**：本路证据侧面印证不是——DER/SOR 都是从带文本的 JSON 段（speaker/start/end/text）派生评分的，官方没有任何「关文本只出说话人」的评测口径。
- 其余三问（RTF/语言数/混合语言）不在本路范围；仅提醒：官方 DER/SOR 只覆盖普通话+英语会议，混合语言场景的说话人质量官方无数字。

## 未核实项

1. mini 逐 split（AMI/AliMeeting/AISHELL-4 × Short/Long）DER/SOR/ovF1：官方 README、HF 卡、技术报告均未见，**查不到**；不排除只存在于对比图图片中（本路未做图片 OCR 核验）。
2. mini 的 DER 分解（Miss/FA/Conf）、NOTSOFAR ovF1、精确说话人数准确率（30B NOTSOFAR 为 83.12%）：均未公开。仅有 31–40min 长会议 12 场中 11 场人数对（HF 卡，非 benchmark 口径）。
3. collar=0、原始标注（非 final600）下的 mini DER：未公布，无法与 collar=0 社区数字对表。
4. Transformers CPU FP32 / speech.cpp GGUF（Q8_0/F16）路径的 DER/SOR 与 vLLM BF16 口径的偏差量级：官方只说「可能不同」，无数字。
5. SOR@0s（短重叠/附和召回）的 mini 数字：未公布；<0.6s 插话的漏检率未知。
6. 官方数字均为自评（无第三方独立复现报告，截至 2026-12-25）；评分脚本与 split 已发布，具备复现条件，但本路未运行验证。
