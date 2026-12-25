# 04 Nemotron-3-Diarization 官方核查

> 分区：商用纯说话人分离选型第 04 路。只核官方原文，不跑模型、不下权重。
> 证据分级：**A**=NVIDIA 官方模型卡 / 官方论文（arXiv 作者版）/ OpenMDW 官方许可原文 / NVIDIA 官方运行时仓库文档；**B**=第三方转述、转换仓、社区实测；**C**=本文推断。全部 URL 于 **2026-12-25** 访问。
> 前置二手附注（`research/15-sortformer-compare.md` 附注【B】）的数字——DIHARD III 全集 12.73%、CALLHOME-part2 9.10%、AMI SDM 11.14%、OpenMDW-1.1——**经官方卡逐项核对全部属实**，且口径与附注所写一致（见 §2.3）。本文件以官方原文替换二手来源。

## 结论先行

1. **商用硬门槛：过。**【A】官方卡明示 “This model is ready for commercial or non-commercial use.”，权重许可 OpenMDW-1.1 原文是宽松许可：免费、无限制使用（含商用、再分发、修改），唯一义务是再分发时保留许可副本与版权/来源通知；输出无任何限制；无收入上限、无用户数上限、无领域限制。两个注意点：专利+版权诉讼的防御性终止条款，以及 “AS IS” + 使用者自负第三方权利清理责任（原文见 §2.4）。
2. **它是 Sortformer 的正统后继，不是新物种。**【A】Streaming Sortformer 范式（到达序定槽 + AOSC 说话人缓存 + FIFO），4 人扩到 **8 人硬槽位**，骨干由 FastConformer+Transformer 简化为纯 31 层 Transformer，参数 117M→约 99–100M，输出分辨率 80ms→10ms。NeMo 里仍用 `SortformerEncLabelModel` 类加载。
3. **中文有真实训练与评测，不是英文模型硬套。**【A】真实训练含 AISHELL-4（普通话 Train）、AliMeeting（普通话 Train，强制对齐标注）；模拟混合含 AliMeeting 耳机轨 6,745 小时。中文评测只有 AliMeeting Test（20 条、2–4 人）：Near DER 6.40%、Far 10.47%（离线 30.4s 档，collar=0、计重叠、强制对齐参考）。**无 AISHELL-4 评测、无中文电话/中文多人（>4 人）评测**——cat哥中文为主场景的外推风险在此。
4. **DER 数字口径干净但有三重限定，不可与别家表直接相减。**【A】全部计重叠；collar 仅 CALLHOME-part2 为 0.25s、其余 0s；AMI / AliMeeting / NOTSOFAR-1 用**强制对齐参考**而非原始段级标注，官方自己警告换参考即换协议、不可直接比。且训练集含这些语料的 train/dev split（同分布、非同条目），属 in-domain 评测。
5. **对 cat哥 Serverless 1–2 核无 GPU：官方口径是 GPU 模型，CPU 路径存在但官方无数字。**【A】模型卡硬件表只列 NVIDIA GPU（Ampere/Ada/Hopper/Blackwell）、OS 只列 Linux、运行时 NeMo Framework v3.0；速度表只有 Blackwell RTX PRO 5000 + BF16 的 RTFx。官方另有 NeMo-Speech.cpp 原生 C++ 运行时（卡上推荐，`nemo-speech diarize`），其仓库文档确认有 Linux CPU 预编译包、无需 GPU 工具链——但**官方未公布任何 CPU RTF/内存数字**，1–2 核能否实时、并发几路，必须自测，不能引用 GPU 的 1340× RTFx 外推。
6. **人数上限是硬结构上限。**【A】输出张量 `[T, 8]`，第 9 人无槽位可去。官方 DIHARD III 5–9 人子集（含超限的 9 人录音）离线 DER 仍高达 27.58%，远差于 1–4 人的 9.13%。超 8 人场景官方无任何兜底方案（无聚类回退、无分窗链接），需自研或排除。

一句话判定【C】：**许可与中文覆盖是真加分，8 人补齐了 Sortformer 的最大硬伤；但它本质仍是「GPU 口径发布、CPU 靠官方 C++ 运行时自测」的 100M 判别式模型——进候选名单靠前，最终去留取决于 1–2 核 CPU 实测 RTF 与中文自有集 DER，这两项官方都不给。**

---

## 证据

### 2.1 身份与架构【A】

- 官方仓：`nvidia/Nemotron-3-Diarization`，发布日期 **2026-09-23**（卡上 Release Date）。https://huggingface.co/nvidia/Nemotron-3-Diarization （2026-12-25 访问，页面抓取于 2026-12-23）
- 论文：Medennikov et al., *Nemotron 3 Diarization: Advancing the Accuracy–Efficiency Frontier in Streaming Speaker Diarization*, arXiv:2611.12246（2026-11-09 提交）。https://arxiv.org/abs/2611.12246 ；HTML 全文 https://arxiv.org/html/2611.12246v1 （2026-12-25 访问）
- 定位：open-weight 说话人分离，“who spoke when”，流式+离线同一 checkpoint，最多 8 人；输出通道按说话人首次到达顺序排列（Sortformer 的到达序定槽，解决置换问题）。
- 架构（卡 + 论文一致）：
  - 31 层纯 Transformer 编码器 + RoPE（前代为 17 层 FastConformer + 18 层 Transformer）；
  - 输入 16kHz 单声道，10ms Mel 特征，8 倍特征堆叠下采样 → 编码器帧率 80ms；
  - 编码器之上 Conv1D（论文称 learned 1D subpixel convolution，宽 3 卷积映射到 8H 通道重排）上采样回 **10ms 输出分辨率**，可配置为 10ms 整数倍（30/80/240ms 等）；
  - 流式靠 AOSC（Arrival-Order Speaker Cache，容量 188→264 帧，静音嵌入改为可学习）+ FIFO 队列；
  - 新增两个训练损失：activity loss（静音/单人/重叠三分类辅助头）+ phantom loss（抑制空槽位幻影说话人，治人数多报）。
- 参数量：**官方卡写 100M（1.0×10⁸），论文写 99M（117M→99M）**【A，两处口径】；HF 列表页的 99.2M 为第三方转述【B】，与论文 99M 量级一致。引用时建议写「约 99–100M（卡 100M / 论文 99M）」。
- 输入：16kHz 单声道 `.wav/.flac/.opus/.mp3`；分块推理下**时长不限**。输出：`[T, 8]` 浮点张量，逐帧逐人活动概率 ∈[0,1]，后处理成 `speaker/start/end` 段表。无声纹 embedding 出口、无身份识别（只是匿名编号）。

### 2.2 与 Sortformer 的关系【A】

- 血统：Sortformer（到达序监督 ATS + 置换不变损失 PIL）→ Streaming Sortformer（+AOSC/FIFO 流式化，4 人）→ Nemotron-3-Diarization（8 人）。论文摘要原话：addresses the original model's four-speaker limitation by extending support to eight speakers。
- 官方基线就是前代 `nvidia/diar_streaming_sortformer_4spk-v2.1`，卡上每张 DER 表都与它同表对照；NeMo 加载类仍是 `SortformerEncLabelModel`，流式参数（`spkcache_len/fifo_len/chunk_len/chunk_right_context/spkcache_update_period`，单位 80ms 帧）与前代同名。
- 变化清单（论文）：骨干纯 Transformer 化、AOSC 188→264 帧、10ms 上采样头、activity+phantom 损失、block-causal tail 训练（单 checkpoint 兼容多延迟档）、NEST SSL 预训练初始化（900k 小时 Granary-v2 子集预训练的 Transformer）。训练显存降 2.8 倍、训练快 2.2 倍、推理吞吐最高 6.4 倍（均为与 FastConformer 版同条件对照，GPU 口径）。

### 2.3 DER 表逐项（官方卡原文转录）【A】

**口径总则（卡上 Metrics 节原文要点）**：DER = FA + Miss + Conf；**全部评测计入重叠语音**；collar：DIHARD III / AliMeeting / AMI / NOTSOFAR-1 为 **0s**，CALLHOME-part2 为 **0.25s**；AMI、AliMeeting、NOTSOFAR-1 参考标注为**强制对齐（forced alignment）**版 RTTM，DIHARD III 与 CALLHOME-part2 为原始标注；官方警告：换参考标注 = 换协议，数字不可直接比。延迟档为**输入缓冲延迟** = (CHUNK_LEN + RIGHT_CONTEXT) × 80ms，**不含计算时间**。结果由 NeMo 脚本 `e2e_diarize_speech.py` 产出。评测集共 901 条条件化录音。

推荐延迟档（卡上配置表）：30.4s（离线档）/ 1.04s / 0.64s / 0.32s（最低推荐）；技术上可低至 80ms 缓冲，官方不推荐且**未公布 80ms 档 DER**（论文称精度进一步退化、为可比性省略）。

以下为 Nemotron-3-Diarization 本体数字（DER %，越低越好；括号内为前代 Sortformer-v2.1 同档全集 DER，供对照）：

| 数据集（语言/人数/条数/参考） | collar | 30.4s 离线 | 1.04s | 0.64s | 0.32s |
|---|---|---|---|---|---|
| DIHARD III Eval 全集（多语/1–9 人/259/原始） | 0s | **12.73**（19.09） | 13.18（19.60） | 13.28（—） | 13.55（19.85） |
| └ 1–4 人子集（219 条） | 0s | 9.13（13.98） | 9.47 | 9.44 | 9.69 |
| └ 5–9 人子集（40 条，含超 8 人上限者） | 0s | 27.58（40.21） | 28.65 | 29.16 | 29.49 |
| CALLHOME-Part2 全集（多语电话/2–6 人/250/原始） | 0.25s | **9.10**（10.32） | 10.29（11.31） | 10.66（—） | 11.32（12.67） |
| └ 按人数 2/3/4/5/6 人（30.4s 档） | 0.25s | 5.98 / 9.26 / 11.03 / 15.82 / 15.80 | — | — | — |
| AliMeeting Test Near（普通话/2–4 人/20/强制对齐） | 0s | **6.40**（11.57） | 6.59（12.47） | 6.74（—） | 7.19（13.68） |
| AliMeeting Test Far（普通话/2–4 人/20/强制对齐） | 0s | **10.47**（13.69） | 10.80（15.58） | 11.03（—） | 11.60（16.85） |
| AMI Test MHM（英文/3–4 人/16/强制对齐） | 0s | **9.25**（15.81） | 9.48（16.36） | 9.62（—） | 10.05（17.77） |
| AMI Test SDM（英文/3–4 人/16/强制对齐） | 0s | **11.14**（21.42） | 12.80（21.73） | 13.06（—） | 12.95（23.89） |
| NOTSOFAR-1 Eval MHM 全集（英文/3–7 人/160/强制对齐） | 0s | **6.77**（21.77） | 7.70（22.12） | 7.99（—） | 8.65（23.37） |
| └ 3–4 人 / 5–7 人（30.4s 档） | 0s | 5.25 / 7.86 | — | — | — |
| NOTSOFAR-1 Eval SC 全集（英文单通道/3–7 人/160/强制对齐） | 0s | **11.00**（30.49） | 12.77（31.81） | 13.35（—） | 14.53（32.95） |
| └ 3–4 人 / 5–7 人（30.4s 档） | 0s | 7.94 / 13.21 | — | — | — |

注：前代基线无 0.64s 档，故括号内为空。论文 Table 1 与卡上数字一致（论文只报 30.4/1.04/0.32 三档）。

**人数计数（卡上 SCA/MAE，30.4s 档）**【A】：DIHARD III SCA 81.47% / MAE 0.2664；CALLHOME SCA 91.60% / MAE 0.0840；AliMeeting Near SCA 90% / Far 100%（各 20 条，小样本）；AMI MHM/SCA 87.50%（**差于前代 93.75%**，MAE 0.1250 vs 0.0625——全表少数倒退项）；NOTSOFAR-1 MHM SCA 93.75%、SC 78.12%。延迟降到 0.32s 时 SCA 普遍掉 3–24 个百分点（如 NOTSOFAR-1 SC 78.12→55.00），流式档人数计数明显变差。

**读表纪律**【C】：
- 30.4s→0.32s 缓冲收紧，DER 涨 0.79–3.53 个百分点（论文口径）；cat哥离线批处理可用 30.4s 档拿最好数字，流式低延迟要付这笔税。
- NOTSOFAR-1 上对前代的巨幅领先（SC 11.00 vs 30.49）主因是前代 4 槽装不下 5–7 人，不是同人数精度碾压；与 dots.scribe-mini 的 NOTSOFAR-1 6.26%@collar0.25s（原始参考）**不可比**——本模型 11.00% 是 collar=0 + 强制对齐参考，协议完全不同。
- 论文自称 DIHARD III 与 CALLHOME 达 SOTA；AMI/AliMeeting/NOTSOFAR-1 因参考标注不同**不正式宣称 SOTA**（论文原话），这点官方算克制。

### 2.4 OpenMDW-1.1 许可原文核查【A】

卡上 License 节原文：*Use of this model is governed by the OpenMDW License Agreement, version 1.1.* 许可全文以 OpenMDW 官方站为准：https://openmdw.ai/license/1-1/ （2026-12-25 访问）。逐条引原文：

- **授权范围**：*“Subject to your compliance with this agreement, permission is hereby granted, free of charge, to deal in the Model Materials without restriction, including under all copyright, patent, database, and trade secret rights included or embodied therein.”*——免费、无限制处置，含版权/专利/数据库/商业秘密权利。Model Materials 定义含模型（架构+参数）及随附数据、文档、软件。**商用、修改、再分发、SaaS 部署均在此授权内，无收入/用户/领域门槛。**
- **再分发义务（唯一）**：*“If you distribute any portion of the Model Materials, you shall retain in your distribution (1) a copy of this agreement, and (2) all copyright notices and other notices of origin included in the Model Materials that are applicable to your distribution.”*——再分发时保留许可副本 + 版权与来源通知。无 copyleft、无源码公开义务、无署名展示形式要求（保留通知即可，不要求在产品 UI 致谢——此为对原文的直读【C】）。
- **输出限制：无**。*“This agreement does not impose any restrictions or obligations with respect to any use, modification, or sharing of any outputs generated by using the Model Materials.”*——分离结果（段表/概率）可任意使用、商用、转售。
- **防御性终止**：*“If you file, maintain, or voluntarily participate in a lawsuit against any person or entity asserting that the Model Materials directly or indirectly infringe any patent or copyright, then all rights and grants made to you hereunder are terminated, unless that lawsuit was in response to a corresponding lawsuit first brought against you.”*——主动起诉主张该模型侵专利/版权则授权终止（被诉反击除外）。注意 1.1 版把终止范围从 1.0 的仅专利扩到专利+版权【B：Linux Foundation 发布说明转述，https://www.linuxfoundation.org/press/linux-foundation-releases-openmdw-1-1-nvidia-adopts-openmdw-for-cosmos-isaac-gr00t-ising-and-nemotron-ai-model-families ，2026-12-25 检索】。
- **无担保 + 自负清理**：*“THE MODEL MATERIALS ARE PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND…”*；且 *“YOU ARE SOLELY RESPONSIBLE FOR (1) CLEARING RIGHTS OF OTHER PERSONS THAT MAY APPLY TO THE MODEL MATERIALS…”*——第三方权利（例如训练数据中 David AI 授权数据的权利链）由使用者自行清理，NVIDIA 不兜底。
- 背景【B】：OpenMDW 由 Linux Foundation + PyTorch Foundation 推出，1.1 版 2026-05-28 发布，NVIDIA 宣布 Cosmos/Isaac GR00T/Ising/Nemotron 家族采用；OSI 审批 2026-08 提交、截至 2026-09 报道未决——**不是 OSI 批准许可**，但条款本身是宽松许可形态，商用判定不依赖 OSI 戳。

判定【C】：对 cat哥「商用硬门槛 + 内网不出网」——许可层**无障碍**：可内网部署、可收费服务、可改可分发，义务仅保留许可与通知文件；输出段表完全自有。残余风险只有 AS-IS 条款下的第三方权利自负（所有宽松许可通病，非本模型独有）。

### 2.5 官方运行环境【A】

- **NeMo 路径（卡上主推的训练/推理路径）**：Runtime Engine = **NeMo Framework v3.0**；安装需 Python 3.12+、Cython、近期 PyTorch，`uv pip install 'nemo-toolkit[asr]'`，系统包 libsndfile1/ffmpeg。加载示例默认 `map_location='cuda'`。**OS：卡上 Preferred/Supported 只列 Linux。**
- **硬件表（卡上原文）**：明示 “designed and/or optimized to run on NVIDIA GPU-accelerated systems”，逐列 Ampere（RTX 3050–3090 Ti、A100/A30/A40/A10 等）、Ada Lovelace（RTX 4050–4090、L4/L40S 等）、Hopper（H100/H200/GH200）、Blackwell（RTX 5050–5090、RTX PRO 5000、B200/B300 等）。**卡上无 CPU、无 AMD/Intel GPU、无 macOS/Windows 条目。**
- **官方速度数字**：RTFx（音频时长/处理时长），硬件 **NVIDIA Blackwell RTX PRO 5000**，精度 BF16，PyTorch ± torch.compile：30.4s 档 batch1 1340×（eager）/4385×（compiled）、batch32 12196×/15113×；1.04s 档 batch1 38×/164×；0.32s 档 batch1 12.5×/54×。**无任何 CPU 速度/内存数字。**
- **NeMo-Speech.cpp 路径（卡上推荐的本地运行方式）**：卡上原文称其为 lightweight native C++ runtime，`nemo-speech diarize meeting.wav` 直接出分离结果，亦可 `transcribe --diarize --json`。其官方仓库安装文档（https://github.com/nvidia/nemo-speech.cpp/blob/HEAD/docs/install.md ，2026-12-25 访问）确认：Linux/macOS/Windows 均有预编译包，**Linux CPU 预编译包无需 GPU 工具链**（glibc ≥2.31），后端可选 cpu/cuda/vulkan/metal；安装器默认联网下载、模型首次使用自动拉取——**内网部署须预缓存模型与二进制，官方文档确认已有本地路径/缓存模型可离线工作**。
- **Transformers 路径**：卡上称原生支持（`AutoModelForAudioFrameClassification`），需从源码装 transformers（`pip install git+https://github.com/huggingface/transformers`）——版本未钉死，生产慎用【C】。

对 Serverless 1–2 核的含义【C】：三条官方路径里只有 NeMo-Speech.cpp CPU 版与 cat哥算力形态匹配，且它绕开 PyTorch/NeMo 重依赖；但官方对该路径的 CPU 吞吐、内存、并发、数值一致性（GGUF 量化后 DER 漂移）**一个数字都没给**。社区二手实测称桌面 CPU RTF 约 0.04–0.05【B，未核、单录音、6–8 核桌面机，不可迁移到 1–2 核 Serverless】。此项必须自测，是本模型选型的最大未知数。

### 2.6 人数上限与超限行为【A + C】

- 上限 **8 人**，结构性：输出固定 8 通道，AOSC 缓存按 8 人设计，训练模拟混合 1–8 人。官方无「已知人数先验」输入、无人数上下限参数。
- 超限（≥9 人）官方行为：**卡与论文均未描述**（查不到）。可确证的只有 DIHARD III 5–9 人子集 DER 27.58%（30.4s 档），该子集含 9 人录音、已超上限【A】；论文未来工作称将继续扩人数上限【A】。
- 推断【C】：第 9 人起无槽位，只能被合并进他人通道或漏检，DER 以 confusion/miss 形式平滑恶化而非报错——与前代 4 人超限时同形态（5–9 人 40.21%）。长会议中「全程累计 >8 个不同说话人、但任一时段 ≤8 人」是否靠 AOSC 淘汰旧身份复用槽位、复用后 label 是否漂移，官方未说明，须自测。

### 2.7 训练数据语言构成【A】

卡上训练集表原文要点：真实对话约 **10,000 小时** + 模拟多说话人混合 **82,611 小时**（1–8 人，FastMSS 模拟；单人源音频约 28,000 小时）。论文口径：约 5,000 小时人工标注 + 5,000 小时伪标注真实录音 + 约 82,600 小时模拟。

真实对话构成（语言标注为卡上原文）：

| 数据集 | 语言 | 备注 |
|---|---|---|
| Fisher English | 英文 | Train Part 1+2 |
| AMI | 英文 | Train+Dev，强制对齐 |
| ICSI | 英文 | 全量 |
| VoxConverse v0.3 | 多语 | Dev+Test（注意：含 test split 入训练） |
| **AISHELL-4** | **普通话** | Train |
| DIHARD III | 多语 | Development |
| CALLHOME Part 1 | 多语 | 2000 NIST SRE |
| **AliMeeting** | **普通话** | Train，强制对齐 |
| DiPCo | 英文 | Development |
| NOTSOFAR-1 | 英文 | Train+Dev，强制对齐 |
| DISPLACE 2024 | 英/印地/卡纳达/泰卢固/孟加拉 | Dev+Eval |
| DISPLACE-M 2026 | 印地/卡纳达 | Dev 1/2/3 |
| David AI [D2] | 英文 | 授权数据，3–4 人 1,000 小时 |
| YODAS-v2 | 多语 | 伪标注 5,000 小时子集（9 个 Sortformer 集成 + DOVER-Lap 打标） |

模拟混合源：LibriSpeech 6,694h / AMI 6,743h / **AliMeeting 6,745h（普通话）** / Fisher 6,755h / David AI 英文 36,458h / David AI 多语 19,216h（21 语言）。卡上 Properties 汇总语言：英文、普通话、印地、卡纳达、泰卢固、孟加拉及多语源中其他语言。

中文判定【C】：普通话是明确的一等训练语言（真实 AISHELL-4+AliMeeting + 模拟 6,745h），且有 AliMeeting 中文评测背书（Near 6.40%/Far 10.47%@collar0，强制对齐参考）；但中文评测仅 20+20 条、2–4 人会议，无中文电话、中文 >4 人、方言评测。VoxConverse 的 test split 入训练意味着该集不可再作干净评测（官方评测表也确实没报它）。

---

## 硬伤（对 cat哥场景）

1. **CPU 性能官方零数字，Serverless 适配性未证。**【A】卡上硬件/速度全是 GPU 口径；1–2 核无 GPU 下 RTF、内存、冷启动、并发路数全靠自测。100M 参数 + 80ms 编码帧率在量级上不吓人【C】，但 AOSC 流式逐块推理的 Python 开销（NeMo 路径）与 C++ 路径的量化精度漂移都可能吃掉余量——选型不能凭量级推断过关。
2. **8 人硬顶，超限无兜底。**【A+C】>8 人合并/漏检，官方无聚类回退；5–9 人 DER 27.58% 说明多人段本就是弱区。cat哥若有大会议/多方通话场景，需外加分窗+声纹链接自研层，或明确排除。
3. **中文证据薄。**【A】中文评测只有 AliMeeting 40 条（Near/Far 各 20）、2–4 人；AISHELL-4 只训不测。中文远场 Far 10.47% 已明显差于 Near 6.40%，真实中文会议（混响、串话、方言）外推无官方锚点。
4. **DER 不可跨家比。**【A】强制对齐参考 + collar 0 + in-domain 训练（评测语料的 train/dev 在训练集内）三重限定下，AliMeeting 6.40%、NOTSOFAR-1 SC 11.00% 等数字只能与同协议系统比；拿它和 mini 的 6.26%@0.25s 原始参考、或 pyannote 的原始参考数字直接相减，都是口径错误。
5. **流式档精度与人数计数同步退化。**【A】0.32s 档 DER 比离线档涨 0.8–3.5pp，SCA 掉幅更大（NOTSOFAR-1 SC 78→55%）。若 cat哥要低延迟流式，付的税比 DER 表表面更重。
6. **部署链路的联网默认行为。**【A】NeMo-Speech.cpp 安装器与模型自动拉取、HF `from_pretrained` 需 token（卡上注释）——内网不出网部署必须预置权重与二进制并关自动下载，属工程活而非许可障碍，但要算进接入成本。
7. **许可 AS-IS + 自负清理。**【A】训练含 David AI 授权数据、VoxConverse test 等，权利链 NVIDIA 不担保；商用前法务需知悉此条（宽松许可通病，但 OpenMDW 原文写得比 MIT 更直白）。

## 未核实项（查不到，不编）

- **CPU RTF / 内存 / 并发**：官方卡与论文均无；NeMo-Speech.cpp 仓库文档亦未给本模型 CPU 基准。社区数字均为【B】，未采信。
- **≥9 人及长会议累计 >8 人的具体行为**（槽位淘汰/复用/label 漂移）：官方未描述。
- **80ms 缓冲档 DER**：官方明说省略，未公布。
- **权重文件清单与体积**（.nemo / safetensors / GGUF 各档大小、量化 DER 漂移）：本路未下载、未核 HF 文件页；第三方称 safetensors 约 397MB、Q8 GGUF 约 106–107MB【B】，待实测路核。
- **NeMo-Speech.cpp 本身的许可**：卡上未写；第三方称 Apache-2.0【B】，接入前须读仓库 LICENSE 原文。
- **Transformers 路径的版本要求与数值一致性**：卡上只给源码安装命令，无版本号。
- **VoiceArena Diarization-Bench 14.72% DER 第一名**：仅见第三方博客转述【B】，官方卡/论文未载，口径不明，不进证据表。
- **中文方言、中文电话、儿童/老人声等细分表现**：官方无数据。
- **与 ASR 联动的 tcpWER 数字**（论文 Table 4，AMI/NOTSOFAR-1）：属下游 ASR 指标，非纯说话人分区口径，本路未展开；如需引用见论文原文。

## 来源清单（全部 2026-12-25 访问）

- 【A】官方模型卡：https://huggingface.co/nvidia/Nemotron-3-Diarization
- 【A】官方论文：https://arxiv.org/abs/2611.12246 ；全文 https://arxiv.org/html/2611.12246v1
- 【A】OpenMDW-1.1 许可原文：https://openmdw.ai/license/1-1/
- 【A】NeMo-Speech.cpp 官方安装文档：https://github.com/nvidia/nemo-speech.cpp/blob/HEAD/docs/install.md
- 【B】Linux Foundation OpenMDW-1.1 发布说明：https://www.linuxfoundation.org/press/linux-foundation-releases-openmdw-1-1-nvidia-adopts-openmdw-for-cosmos-isaac-gr00t-ising-and-nemotron-ai-model-families
- 前置二手附注：`~/workspace/dots-scribe-mini-research/research/15-sortformer-compare.md`（其 Nemotron 附注数字已由本路官方核对确认）
