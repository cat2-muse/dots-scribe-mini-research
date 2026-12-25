# 14 sherpa / pyannote 纯说话人管线 vs dots.scribe-mini

> 范围：cat哥只测纯说话人分离（diarization），不比 ASR。本路只比三条纯分离路线：① sherpa-onnx 离线分离（pyannote segmentation + 说话人 embedding + 聚类）；② pyannote.audio 本体管线（以现行 `speaker-diarization-community-1` 为主、legacy `speaker-diarization-3.1` 为辅）；③ dots.scribe-mini 事后丢 text 只取段落。cat哥生产已用 sherpa、自研 SenseVoice ASR，问题是「分离模块补位选谁」，不是换 ASR。
> 检索日期：2026-12-25。未运行任何模型、未下载权重。
> 证据分级：**A**=官方模型卡/官方仓库/官方文档原文；**B**=第三方一手实测或一手源码核查（方法与硬件写明）；**C**=二手转述/聚合站，仅作旁证或明确不采信；**推断**=本路逻辑推导，未经实测。

## 结论先行

1. **DER 不可直接排座次，这是本路最重要的结论。** mini 官方 DER 6.26% 是 ±250ms collar + 六 split 用 final600（单说话人跨度内停顿按 600ms 归一化）口径【A】；pyannote 官方 DER 是无 collar、重叠全计的「最不宽容」口径，community-1 在 AISHELL-4 11.7%、AliMeeting 20.3%、AMI-IHM 17.0%【A】；sherpa-onnx 官方**根本没发布过 DER 基准**（只有示例音频与 API），任何 sherpa DER 数字都来自第三方小样本【A 缺位 + B】。把 6.26 和 11.7–20.3 并排读成「mini 碾压 pyannote」是口径错误：collar 与 final600 抹掉的正是会议音频里最密集的边界/停顿误差，降幅无法从公开数据换算。
2. **体积与成本结构不在一个量级。** sherpa 分离 = segmentation ONNX 5.99MB（int8 1.54MB）+ embedding 28.3–39.6MB，合计约 34–46MB【A/B】；pyannote 本体两神经组件同量级（segmentation 约 5.6MB + WeSpeaker embedding 约 25MB，第三方 ONNX 导出实测文件大小【B】），但要背 Python+PyTorch 运行时；mini BF16 权重 4.70GB、约 2.35B 参数【A】，且纯分离也要付全部文本生成成本（无纯说话人开关，见 07 路）。对 cat哥的 Serverless 生产，前两者的冷启动/内存/单价与 mini 不是同一种补位。
3. **RTF 量级：sherpa 有第三方 CPU 实测，pyannote 本体只有官方 GPU 数字，mini 本路无可比数字。** sherpa（pyannote-3.0 + TitaNet-S，4 vCPU Xeon 2.1GHz，合成音频）10.4 分钟文件 62.4s、RTF≈0.10，换 embedding 后约 0.08–0.16【B，合成音频、非本沙箱】；pyannote 官方只给 H100 上 1 小时音频 37s（RTF≈0.010，本路换算）【A】，x86 CPU RTF 未找到可信一手数字，不编。mini 的纯分离 RTF 等于其全量 SA-ASR RTF（文本 token 占大头），归实测路，本路不给数。
4. **重叠处理三方都能输出重叠段，但机制与上限不同。** sherpa/pyannote 靠 powerset 分割：10s 窗内最多 3 个局部说话人、每帧最多 2 人同时说话，3 人同帧无类可表【A】；输出层 sherpa 能吐时间重叠的 segment（第三方源码核查【B】），pyannote 常规输出含重叠、另有 exclusive（每时刻一人）模式【A】。mini 靠生成重叠话轮，官方持续重叠召回 SOR@0.6s 六 split 81.42%、NOTSOFAR-1 93.02%【A】，但 SOR 是自创 recall-only 指标，无 precision/假重叠率，与 powerset 的帧级重叠判定不可直比；3 人以上同时说话 mini 上限官方未声明。
5. **补位判定（推断，待本地同口径实测推翻）：默认补位选 sherpa 分离，不选 mini；pyannote 本体只作精度参照系。** 理由：cat哥生产栈已是 sherpa，sherpa 分离同运行时、同 ONNX 部署形态、CPU 便宜、embedding 可复用做跨录音声纹、聚类阈值/人数可调可控；mini 的潜在优势只有重叠召回与「语义级话轮归属」，但要用 4.7GB 生成模型 + 文本解码成本 + label 漂移/截断失效模式去换，且其 DER 优势在同口径下尚未被证明存在。pyannote community-1 的 VBx 聚类大概率优于 sherpa 的凝聚聚类（同 segmentation、不同 embedding/聚类），但 Python/PyTorch + gated 权重进 Serverless 的工程成本最高，适合离线跑参照分、不适合直接上生产。

## 对照表

### 总表

| 维度 | sherpa-onnx 离线分离 | pyannote.audio 本体（community-1 / 3.1） | dots.scribe-mini（丢 text） |
|---|---|---|---|
| 形态 | 纯分离管线：segmentation→embedding→凝聚聚类，只出 start/end/speaker【A】 | 纯分离管线：segmentation→WeSpeaker embedding→VBx 聚类，只出说话人段【A】 | SA-ASR 一体生成 speaker/start/end/text，无纯说话人开关，事后丢 text【A】 |
| DER（官方） | **无官方 DER**【A 缺位】 | 无 collar、含重叠、全自动：AISHELL-4 11.7 / AliMeeting 20.3 / AMI-IHM 17.0 / AMI-SDM 19.9 / VoxConverse 11.2（community-1，2025-09 更新）【A】 | DER@0.25s collar、含重叠：六双语 split（AMI/AliMeeting/AISHELL-4，2,359 clips，final600）6.26；NOTSOFAR-1（160 session，未修改参考）6.26，vLLM BF16+XGrammar+AntiRep【A】 |
| DER 可比性 | 与另两者**不可比**（无官方数；第三方合成小样本见下） | 与 mini **不可直比**（collar 0 vs 0.25s、final600 有无、split 选取与平均方式不同） | 同左；6.26 不能读作「比 pyannote 好一倍」 |
| 重叠处理 | powerset 帧级：窗内≤3 人、帧内≤2 人同说；输出可重叠 segment【A+B】 | 同 powerset 上限；常规输出含重叠 + exclusive 单人模式【A】 | 生成重叠话轮；SOR@0.6s 81.42%（六 split）/ 93.02%（NOTSOFAR-1）【A】，无 precision 侧数字 |
| 人数上限 | 无全局硬上限（聚类决定）；可给 `num_clusters` 或阈值自动定数；局部 3 人/10s 窗是硬约束【A】 | 无全局硬上限；可给 `num_speakers`/`min_speakers`/`max_speakers`；局部约束同左【A】 | mini 专属上限官方未单独声明；30B 口径主力 2–8 人、合成训练覆盖 2–12 人、12+ 外推且精度下降【A，30B 口径】 |
| 体积 | seg 5.99MB（int8 1.54MB）+ embedding 28.3MB（CAM++）~39.6MB（ERes2Net base），合计约 34–46MB【A/B】 | 神经组件约 31MB 量级（第三方 ONNX 导出：seg 5.6MB + embedding 25MB）【B】+ PyTorch 运行时（GB 级依赖，推断） | BF16 4.70GB、约 2.35B 参数【A】；GGUF 量化档更小但段落质量变化未核实 |
| RTF 量级 | 第三方实测 RTF≈0.08–0.16（4 vCPU、合成音频、随 embedding 变）【B】 | 官方 H100：37s/小时音频，RTF≈0.010（本路换算）【A】；CPU RTF 无可信一手数 | 无纯分离 RTF 概念，全量生成成本归实测路；官方 DER 为 vLLM GPU 口径【A】 |
| 许可 | sherpa-onnx 代码 Apache-2.0；segmentation-3.0 MIT；CAM++/ERes2Net（3D-Speaker）Apache-2.0【A】；WeSpeaker 权重 CC-BY-4.0 需署名【A，见 13 路】 | 代码 MIT；community-1 权重 CC-BY-4.0（商用可、需署名、HF gated）；legacy 3.1 权重 MIT（gated）【A】 | 代码与权重 Apache-2.0【A，见 13 路】 |
| 跨录音身份 | embedding 可直接复用做声纹注册/比对（管线副产物）【推断，基于 embedding 本质】 | 同左（WeSpeaker embedding 可导出）；community-1 本体不含 voiceprinting（官方功能表为付费版专属）【A】 | 不识别具体的人，label 仅录音内有效，无 embedding 输出【A】 |
| 失效模式 | 相似声线合并、阈值敏感（自动定数易过拆/过并）、短话轮 embedding 不稳【B】 | 同类聚类失效；远场/电影/第一人称音频 DER 44–47% 量级【A】 | 文本复读/截断连带丢段、长会议 label 漂移、20 分钟分段建议【A】 |

### DER 细节与口径差异（逐条）

**pyannote（A 级，官方模型卡，2025-09 更新）**：全自动（不给人数）、无 forgiveness collar、不跳过重叠语音。community-1 vs legacy 3.1：AISHELL-4 11.7/12.2、AliMeeting（channel 1）20.3/24.5、AMI-IHM 17.0/18.8、AMI-SDM 19.9/22.7、VoxConverse v0.3 11.2/11.2、DIHARD 3 20.2/21.4、CALLHOME part2 26.7/28.5、REPERE 8.9/7.9。来源：https://huggingface.co/pyannote/speaker-diarization-community-1/blob/main/README.md （2026-12-25 抓取，表注 last updated 2025-09）。注意 AliMeeting/AMI 这类真实会议在严格口径下就是 17–20% 量级，这不是 pyannote「差」，是口径严 + 任务难。

**mini（A 级，官方模型卡/GitHub，2026-12-23/24）**：DER@0.25s、含重叠；六 split 用 final600 归一化停顿，NOTSOFAR-1 用未修改官方参考；六 split 为 AMI/AliMeeting/AISHELL-4 的短+长会议共 2,359 clips 的平均（权重方式官方未细说），不是各数据集官方 eval 全集。来源：https://huggingface.co/dots-studio/dots.scribe-mini ；https://github.com/studio-dots-ai/dots.scribe （2026-12-25 检索）。

**为什么不可直比（推断 + 口径事实）**：
- collar 0.25s 抹掉每个参考边界 ±250ms 内的误差，会议话轮密集时这部分可占 DER 的可观份额；pyannote 侧 collar=0 全计。公开数据里没有同一系统在同一集上 collar 0↔0.25s 的对照，无法换算。
- final600 把单说话人跨度内 ≤600ms 停顿归一化，直接消掉一类 miss/FA；pyannote 侧无此处理。mini 官方自己承认停顿标注约定可翻转排名（见 03 路），口径选择带立场。
- 测试集不同：mini 是自选 split/clips 平均，pyannote 是各数据集标准 eval；同名 AMI/AliMeeting/AISHELL-4 不等于同音频、同通道、同子集。
- 训练域不同：pyannote segmentation-3.0 训练集含 AISHELL、AliMeeting、AMI 等的训练部分【A】https://huggingface.co/pyannote/segmentation-3.0/blob/main/README.md ；mini 训练数据构成未公开，是否含这些集的 train 不可知。两者都不是「零样本跨域」的可比状态。

**sherpa（无 A 级 DER；B 级第三方小样本，仅示量级与失效模式）**：PLoMUS 2026-11-20 实测（sherpa-onnx 2.0.2、4 vCPU、Piper TTS 合成英文、给人数、DER@0.25s collar）：pyannote-3.0 seg + TitaNet-S/CAM++/ERes2Net 在「声线差异大」clip DER 0.0%、「同音高双人」17.9%、「三人+噪声+重叠插话」25.4%。来源：https://creator-blog.plomus.com/2026/11/podcast-transcript-speaker-labels.html （2026-11-20 测试，2026-12-25 抓取）。合成 TTS 音频与真实会议不可比，这组数只能说明：① sherpa 管线在干净双人场景可以很准；② 相似声线合并是主失效（该实测中换 embedding 救不回来、错在 segmentation 层）；③ 给人数也不保证出够人数（24 次给人数运行中 9 次少出）。**不得**把 0.0/17.9/25.4 与 mini 6.26 或 pyannote 11.7–20.3 排座次。

另有聚合站给 pyannote 3.1 编造的 DER（如 AMI 5.8%、CALLHOME 6.2%）与官方卡直接冲突【C，不采信】，引用 pyannote 数字只认官方卡。

### 重叠处理细节

- **powerset 上限（A）**：segmentation-3.0 输入 10s/16kHz 单声道，输出 7 类 powerset（静音、1/2/3 号单人、12/13/23 两人同说），即窗内最多 3 个局部说话人、每帧最多 2 人同时。3 人同帧、或 10s 内出现第 4 个说话人，模型无类可表，只能错分。sherpa 与 pyannote 本体共用这一上限（sherpa 用的是同一 segmentation 的 ONNX 导出）。
- **sherpa 输出层（B）**：第三方 2026-07-10 对 vendored sherpa-onnx 源码核查称，powerset 逐帧解码保留双人对、重叠帧只从 embedding 提取中剔除（卫生处理、非压平）、最终按说话人独立发 segment，C API 能吐时间重叠段。来源：https://github.com/sxates/nixon/blob/HEAD/docs/decisions/ADR-0011-diarization-embedding-upgrade.md 。即「sherpa 把重叠压成单人」是误解，压平通常发生在与 ASR 文本对齐的产品层——cat哥自研 ASR 对齐层要注意别自己把重叠段丢掉。
- **pyannote 输出层（A）**：常规 `speaker_diarization` 含重叠；community-1 新增 `exclusive_speaker_diarization`（每时刻至多一人），官方定位是方便与转写时间戳对齐——纯分离用途应取常规输出，exclusive 会主动丢重叠信息。
- **mini（A）**：重叠 = 两条时间相交的话轮 segment，官方 SOR@0.6s（≥600ms 重叠事件、≥50% 覆盖计召回）六 split 81.42%、NOTSOFAR-1 93.02%。无 ov precision/F1、无假重叠率，无法判断是「真会拆重叠」还是「激进报重叠」；且话轮级粒度对 <600ms 的短插话重叠不敏感，SOR 口径本身只测持续重叠。与 powerset 帧级判定（约 17ms 帧移）不是同一把尺。

### 人数上限与定数方式

- sherpa：`num_clusters>0` 时按给定人数聚类、忽略阈值；否则阈值定数（默认 0.5，阈值越大人数越少）【A，官方 CLI/API 文档经搜索与第三方引用核对】。第三方实测显示默认阈值 0.5 在 12 次运行中 10 次过拆（3 人出到 8 人），0.5/0.7/0.9 三档仅 10/36 次定数正确【B，同上 PLoMUS】——自动定数是 sherpa 管线最脆的一环，生产上能给人数先验就给、不能给就需按场景标定阈值。
- pyannote：`num_speakers` 精确给数或 `min/max_speakers` 给界【A，官方卡】；VBx 聚类自带人数估计，官方宣称 community-1 人数估计较 3.1 改进【A】，但无独立人数准确率表。
- mini：人数由生成决定（`speaker_count` 字段），长音频实验管线有 `--num-speakers/--min/max-speakers` 约束（见 07 路）；31–40 分钟 12 场中人数与参考一致 11 场【A】。人数错了无法像聚类管线那样事后调阈值重跑，只能改 prompt/约束重生成。

### 体积、RTF、许可细节

- **体积（A/B）**：sherpa segmentation ONNX `model.onnx` 5.99MB、`model.int8.onnx` 1.54MB【A 级文件清单】https://huggingface.co/csukuangfj/sherpa-onnx-pyannote-segmentation-3-0/tree/main ；embedding：CAM++ zh-en advanced 28.3MB、ERes2Net base zh-cn 39.6MB、ERes2NetV2 71.4MB【B，文件清单转述】。中文场景默认组合约 34MB（CAM++）~46MB（ERes2Net base）。pyannote 本体权重同量级（第三方 ONNX 导出 seg 5.6MB + embedding 25MB【B】https://huggingface.co/FredrikKarlssonSpeech/pyannote-speaker-diarization-onnx ），但官方形态是 PyTorch 管线，运行时依赖远大于权重本身。mini BF16 4.70GB【A】，约为 sherpa 组合的 100 倍量级。
- **RTF（B/A）**：sherpa 第三方实测（4 vCPU Intel Xeon 2.1GHz、合成音频、segmentation 窗移默认档）：~2 分钟 clip 中位耗时 TitaNet-S 10.5s / CAM++ 12.9s / WeSpeaker 15.5s / ERes2Net base 19.6s，峰值内存约 200–390MB；10.4 分钟文件 TitaNet-S 62.4s、RTF≈0.10【B，PLoMUS 2026-11-20】。换算 RTF 约 0.08–0.16（本路按 clip 时长约 125s 估算，标注为派生值）。真实会议（话轮更密、embedding 提取更多）与本沙箱 1.5 核上限下 RTF 会更高，量级判断是「CPU 上远快于实时、Serverless 可行」，精确数须本地串行实测。pyannote 官方仅 H100 37s/小时【A】https://huggingface.co/pyannote （2026-11-28 抓取）；CPU RTF 本路未找到方法可信的一手数字，聚合站的「0.5× 实时」等说法无方法细节【C，不采信】。
- **许可（A）**：sherpa-onnx Apache-2.0；segmentation-3.0 MIT（HF gated 需接受条件，但 sherpa release 直接分发 ONNX tar 包，工程上绕开 gated 下载、许可义务仍是 MIT 署名）；3D-Speaker CAM++/ERes2Net Apache-2.0【A】https://github.com/modelscope/3D-Speaker ；WeSpeaker voxceleb 权重 CC-BY-4.0（商用可、须署名，见 13 路）；Reverb diarization v1 为非商用许可，**生产禁用**【B，PLoMUS 许可表】。pyannote 代码 MIT、community-1 权重 CC-BY-4.0 gated、3.1 权重 MIT gated【A】。mini Apache-2.0【A】。三条路线商用均无 NC 雷，差异只在署名义务与 gated 下载的工程摩擦。

### 与 cat哥现有栈的补位关系（推断）

- cat哥生产 = sherpa（ASR/TTS 等）+ 自研 SenseVoice 引擎，分离是缺口。sherpa 分离与现有栈同运行时、同部署形态（ONNX、CPU、Serverless 友好），且 embedding 选中文向 CAM++/ERes2Net 与普通话会议匹配；segmentation 本身语言无关。补位成本 = 加约 34–46MB 模型 + 一次阈值/人数标定。
- mini 补位等于在生产里再养一个 2.35B 生成模型：Serverless 内存/冷启动/单价全跳档，且与自研 ASR 功能重叠（文本白生成），只为段落付费。唯一可能值这个价的场景是「重叠密集会议且重叠归属直接决定产品价值」，而这恰是官方数字口径最不可比、必须本地验证的一点。
- pyannote 本体补位的主要价值是 VBx 聚类 + 官方严格口径基准作参照系；真上生产要么接受 Python/PyTorch 服务形态，要么把 community-1 两神经组件 ONNX 化后自研 VBx——后者等于在 sherpa 形态里复刻 pyannote，工程量与收益需单独评估，本路不展开。

## 与纯说话人七问的关系

1. **能否纯分离（关文本只出说话人）**：sherpa 与 pyannote 本体天生纯分离，只出段落；mini 不能关文本，只能全量生成后丢 text（07 路结论）。本路补一句：纯分离管线还能顺带产出 embedding，mini 连这个副产物都没有。
2. **DER 口径**：三方口径互不可比（见上），这是选型前必须先统一的尺。本地对测建议统一报 collar=0 与 collar=0.25s 两档、关 final600、同一批音频、给人数与不给人数各一轮。
3. **沙箱 RTF**：sherpa 第三方 4 vCPU RTF≈0.08–0.16【B】，本沙箱约 1.5 核持续上限下量级仍应远快于实时（推断，须实测）；pyannote 本体 CPU RTF 无可信数；mini 全量生成 RTF 归实测路。三者在本沙箱的公平 RTF 只能串行实测得出，本路不编。
4. **小测质量（本地小样本能否验证）**：能验定性行为（重叠拆不拆、人数对不对、相似声线合不合并），验不出 DER 量级差。sherpa 第三方合成小样本的教训是：干净双人 DER 0% 与同音高双人 17.9% 可以是同一套管线【B】，小样本选得太干净会严重高估。
5. **纯分离竞品**：本路即竞品分区。结论：sherpa 是默认补位、pyannote community-1 是精度参照、mini 是待验证的重叠特长生。另注意 sherpa 与 pyannote 共用 segmentation，差距只在 embedding 选择与聚类（凝聚 vs VBx），理论上 sherpa 换强 embedding + 调阈值可缩小与 community-1 的差，但差多少无公开同口径数据（推断）。
6. **语言敏感性**：segmentation 语言无关【A/B】；embedding 需匹配语言（中文选 CAM++/ERes2Net zh 向，英文 WeSpeaker/TitaNet 向，混说场景未核实）；mini 段落质量数字只来自普通话+英语会议。纯分离管线换语言只需换 embedding，mini 换语言等于换模型能力边界。
7. **适配判定**：值得本地同口径三方对测（sherpa vs community-1 vs mini 丢 text），不宜凭官方表选型。对测清单：同音频、collar 0/0.25 双报、DER 分解（miss/FA/confusion）、重叠 precision+recall、人数准确率、给/不给人数、RTF 串行测、长音频（20–40 分钟）label 稳定性。

## 未核实项

1. sherpa 分离在标准会议集（AMI/AliMeeting/AISHELL-4）上的 DER：官方未发布，第三方同口径数字未找到；sherpa 与 community-1 的真实 DER 差未知。
2. pyannote.audio 本体在 x86 CPU（尤其 1.5–2 核 Serverless 档）上的 RTF 与内存：无方法可信的一手数字，未实测。
3. mini 在 collar=0、无 final600 口径下的 DER，及其与 pyannote 同音频同口径的差：官方未公布，无法换算。
4. mini 重叠 precision/假重叠率、3 人以上同时说话的表现、mini 专属人数上限：官方未声明。
5. sherpa 分离在中文真实会议（非合成）上的阈值标定与自动定数准确率；CAM++ vs ERes2Net vs WeSpeaker 在中文会议聚类上的优劣：无公开同口径对照。
6. WeSpeaker/TitaNet 等 embedding 权重在 sherpa release 分发形态下的确切许可文本（CC-BY-4.0 vs Apache-2.0 说法不一）：上线前须逐文件核对，本文只标风险不下结论。
7. community-1 权重文件官方确切体积（gated，未下载核对；本文体积为第三方 ONNX 导出实测，非官方原文件）。
8. 本路所有 RTF/DER 均为官方自报或第三方实测，未经本沙箱复现；本地对测归实测路。
