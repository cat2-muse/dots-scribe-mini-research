# 06 pyannote community-1：商用纯说话人分离深挖

> 分区：`pyannote/speaker-diarization-community-1`（pyannote.audio 4.x）。场景：cat哥，中文为主、Serverless 约 1–2 核、无 GPU、商用硬门槛、内网不出网。
> 检索日期：2026-12-25。未运行模型、未下载权重。口径复用 `research/14-sherpa-pyannote-compare.md`，不重做 sherpa 全对比；本文只深挖 community-1 本体。
> 证据分级：**A**=官方模型卡/官方仓库/许可原文；**B**=第三方一手实测或文件清单（硬件/方法写明）；**C**=二手转述/方法不全，仅旁证、不作判定依据；**推断**=本路逻辑推导，未实测。所有 DER 标口径，**禁止跨口径排名**（尤其不得与带 collar 的系统直接比大小）。

## 结论先行

1. **商用许可过硬门槛，但不是零义务。** 权重 CC-BY-4.0【A】：可商用、可改、可再分发，唯一实质条件是署名（appropriate credit + 许可链接 + 标明改动 + 不得暗示背书）；代码 pyannote.audio 为 MIT【A】。无 NC、无 SA、无字段限制。gated 只是下载门（填公司/大学 + 用途、同意偶发营销邮件），不是许可限制——但它意味着权重不能在 CI/Serverless 构建时匿名拉取，必须人工接受一次、预下载后随镜像/内网分发。
2. **DER 官方表是最严口径，中文会议数字要这样读：AISHELL-4 11.7%、AliMeeting（channel 1）20.3%、RAMC 20.8%**【A】，口径=全自动（不给人数）、无 forgiveness collar、重叠语音全计（不跳过）。这组数不能与任何 collar=0.25s 的 DER（如 dots.scribe-mini 6.26%）排座次；它能合法比较的对象只有同表同口径的 legacy 3.1 与 precision-2。相对 3.1，community-1 在 12 个基准中 10 个更好、1 个持平（VoxConverse 11.2=11.2）、1 个更差（REPERE 8.9 vs 7.9）【A】。
3. **相对 3.1 的核心变化是聚类换代：凝聚聚类（AHC）→ VBx**（Bayesian HMM + PLDA 先验），外加 exclusive 输出与离线打包【A】。这正是它相对 sherpa 凝聚聚类的理论优势所在：VBx 用时序转移先验 + 说话人分布先验做后验推断、人数靠模型证据剪枝，而不是靠一个全局距离阈值一刀切。官方同口径表（AliMeeting 24.5→20.3、AMI-SDM 22.7→19.9）是目前最强的实证，但不是严格消融（调参差异未公开），且**没有**与 sherpa 同 embedding 同音频的公开对照——优势方向可信、幅度对 sherpa 未知。
4. **塞进 1–2 核无 GPU Serverless 的真实代价不在权重（约 33MB），在 PyTorch 运行时与 CPU RTF。** 权重本体约 32.8MB【B，第三方文件清单】；但官方形态是 Python+PyTorch+torchcodec+ffmpeg，CPU-only torch wheel 约 210MB 下载、展开约 0.9GB【B】，误装默认 CUDA 版则约 3GB 下载/5GB 落盘【B】。CPU RTF 官方不公布；第三方一手数：MacBook Air M3 CPU RTF 0.52（含导入/加载、180s 单样本、平均占 3.43 核、RSS 3.79GiB）【B】。按核时折算到 1.5 核，墙钟 RTF 量级约 1.2（推断、长音频摊薄加载后会更好）；即 1 小时会议在 1–2 核上大概率要跑约 0.9–1.5 小时量级、内存按 4GB 档预留。这与 sherpa 分离 RTF 约 0.08–0.16（4 vCPU 第三方实测，见 research/14）不是一个成本档——**community-1 原生 PyTorch 形态不适合做 cat哥 Serverless 的默认分离引擎，适合做离线精度参照系；若要用它的精度，正确形态是 ONNX 化两神经组件 + 自研/移植 VBx（PLDA 参数仅约 0.27MB），把 PyTorch 扔掉。**
5. **内网完全离线可行，官方明文支持**【A】：git-lfs clone 整个 pipeline 仓库到本地目录，`Pipeline.from_pretrained(本地路径)` 无网运行（4.0 起内部模型与 pipeline 同仓打包）。两个出网点须主动关：① HF 下载只在预置阶段发生；② pyannote.audio 遥测（默认行为须核实，官方提供 `PYANNOTE_METRICS_ENABLED=0` 关闭【A】）——内网部署必须显式关，并建议断网冒烟验证。
6. **人数先验齐全**：`num_speakers` 精确给数、`min_speakers`/`max_speakers` 给界，不给则全自动估计【A】。官方称人数估计与分配较 3.1 显著改进【A】，但未公布独立的人数准确率表（查不到）。

## 证据

### 1. DER 官方表与口径【A】

官方模型卡原文口径：*"fully automatic processing, no forgiveness collar, nor skipping overlapping speech"*，表注 last updated 2025-09。来源：https://huggingface.co/pyannote/speaker-diarization-community-1/blob/main/README.md （2026-12-25 抓取）。

| 基准（DER %，越低越好） | legacy 3.1 | community-1 | precision-2（付费） |
|---|---:|---:|---:|
| AISHELL-4（中文会议） | 12.2 | **11.7** | 11.4 |
| AliMeeting channel 1（中文会议） | 24.5 | **20.3** | 15.2 |
| RAMC（中文对话） | 22.2 | **20.8** | 10.5 |
| AMI IHM（头戴麦） | 18.8 | **17.0** | 12.9 |
| AMI SDM（单远场麦） | 22.7 | **19.9** | 15.6 |
| CALLHOME part 2（电话） | 28.5 | **26.7** | 16.6 |
| DIHARD 3 full | 21.4 | **20.2** | 14.7 |
| VoxConverse v0.3 | 11.2 | 11.2 | 8.5 |
| MSDWild | 25.4 | **22.8** | 17.3 |
| REPERE phase2 | **7.9** | 8.9 | 7.4 |
| AVA-AVD（电影） | 49.7 | **44.6** | 37.1 |
| Ego4D dev（第一人称） | 51.2 | **46.8** | 39.0 |

读数纪律：

- **中文三集**（AISHELL-4/AliMeeting/RAMC）是 cat哥最相关行：11.7 / 20.3 / 20.8。差距主要来自录音条件（近讲 vs 远场单通道 vs 自由对话），不是语言本身；segmentation 语言无关、embedding 为 WeSpeaker ResNet34-LM（VoxCeleb 训练）【A，模型卡引用 Wang2023】。
- 无 collar + 计重叠 = 边界误差与重叠段全额计入。任何带 0.25s collar 的数字与此表差一个不可换算的口径量，**不许排名**（复用 research/14 判定）。
- precision-2 同表存在说明 community-1 是官方有意保留的「社区档」：RAMC 20.8 vs 10.5、CALLHOME 26.7 vs 16.6，付费档在难集上约少三分之一到一半错误【A】。选 community-1 要接受这个天花板是产品分层、不是调参能补的。
- 官方未公布 DER 分解（miss/FA/confusion）于 community-1 表（3.0 时代卡有分解，community-1 卡没有）——查不到，不编。

### 2. 许可：CC-BY-4.0 原文 + gated 条件【A】

**权重许可**：模型卡 front-matter `license: cc-by-4.0`【A，同上 URL】。CC BY 4.0 官方 deed 原文要点（https://creativecommons.org/licenses/by/4.0/deed.en ，2026-12-25 抓取）：

- Share / Adapt：*"copy and redistribute… remix, transform, and build upon the material for any purpose, even commercially"*；
- Attribution：*"You must give appropriate credit, provide a link to the license, and indicate if changes were made… not in any way that suggests the licensor endorses you or your use"*；
- No additional restrictions：不得施加法律/技术措施限制他人行使许可权利。

落到 cat哥商用产品，署名实操（推断，非法务意见）：在产品「开源许可/致谢」页或 API 文档中保留一条即可，例如：

> Speaker diarization powered by pyannote/speaker-diarization-community-1 © pyannote team, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). [如 ONNX 化/改阈值：Modified: converted to ONNX / clustering reimplemented.]

注意三点：① 只要分发/公开提供含权重的制品（镜像、私有化交付包），署名义务明确触发；纯 SaaS 内部使用是否触发 CC 的 Share 定义有解释空间，稳妥做法是照样署名，成本为零。② 代码层 pyannote.audio 为 MIT【A】https://github.com/pyannote/pyannote-audio （2026-12-25 抓取，仓库 License: MIT），保留版权声明即可。③ 组件级许可与整包一致方向：segmentation-3.0 为 MIT、WeSpeaker 权重 CC-BY-4.0、PLDA 参数随 community-1 为 CC-BY-4.0【B，第三方组件清单】https://huggingface.co/FinDIT-Studio/dia-models （2026-12-25 抓取）；整包按 CC-BY-4.0 署名可覆盖。

**gated 下载条件**【A，模型卡 front-matter 原文】：`extra_gated_prompt` 明说 *"This pipeline is released under the CC-BY-4.0 license and will always remain freely accessible. By providing your details, you agree that we may email you occasionally with important news about pyannote models, invitations to try premium pipelines, and information about specific services…"*；`extra_gated_fields` 只有两项：

- `Company/university`（文本，必填）；
- `Use case`（单选：meeting / conversation / ccaas / voice agents / dubbing / training / other）。

外加 HF 账号本身（姓名/邮箱由 HF 记录）与 access token（模型卡 Setup 第 2–3 步：Accept user conditions + Create access token）。判定：这是**营销留资门，不是使用限制**——无 NC 条款、无用途禁区、无审计/分成。工程摩擦仅在于：构建流水线不能匿名拉权重，须由一个真实账号接受一次后把权重制品纳入自己的制品库（CC-BY-4.0 允许再分发，署名随行）。切勿用第三方未授权镜像绕门后又丢署名——许可允许分发，但署名与来源链要保留。

### 3. VBx vs sherpa 凝聚聚类：机制与证据

**机制差异**：

- sherpa：`FastClusteringConfig(num_clusters, threshold=0.5)`【A】https://k2-fsa.github.io/sherpa/onnx/speaker-diarization/models.html （2026-12-25 抓取）——给人数则绕过阈值，不给则距离阈值定数（阈值越大人数越少）。本质是 embedding 两两距离的凝聚合并，无时序模型、无说话人分布先验；research/14 引第三方实测显示默认阈值自动定数很脆（12 次中 10 次过拆）【B】。
- community-1 VBx：Bayesian HMM 聚类，状态=说话人、转移概率建模话轮持续性（Ploop），观测为 PLDA 空间中的 embedding 序列（eigenvoice 先验），变分推断求后验，人数由后验占用剪枝决定【A，模型卡引用 Landini2022；论文 https://arxiv.org/html/2012.14952v1 ，2026-12-25 抓取】。官方 4.0.0 changelog 明说 *"relies on VBx clustering instead of agglomerative hierarchical clustering"*，并称 speaker counting 与 assignment 显著改进【A】https://Github.Com/pyannote/pyannote-audio/blob/develop/CHANGELOG.md （2026-12-25 抓取）。

**优势证据分层**：

1. 【A】官方同口径表 3.1→community-1：AliMeeting −4.2、AMI-SDM −2.8、CALLHOME −1.8、AMI-IHM −1.8、DIHARD3 −1.2、AISHELL-4 −0.5；REPERE +1.0 逆行。两代 pipeline 的 segmentation/embedding 同源（PyanNet powerset + WeSpeaker ResNet34），主要变量是聚类换代 + 调参——这是 VBx 收益最接近消融的公开证据，但官方未声明「仅换聚类、其余冻结」，严格消融查不到。
2. 【A/B】VBx 原论文在 CALLHOME/AMI/DIHARD-II 上优于其对比基线（含 AHC 初始化基线），且 AHC 在该框架里只作 VBx 初始化【论文原文，同上 arXiv】。注意其 embedding/前端与 community-1 不同，数字不可移植，只支持方向。
3. 【缺位】community-1 vs sherpa（同 segmentation、不同 embedding/聚类）的同音频同口径对照：公开渠道查不到。sherpa 可换中文向 CAM++/ERes2Net embedding，部分抵消 VBx 优势也未可知。**不得**用官方表减 sherpa 第三方合成小样本来「算」差距。

推断：VBx 优势最可能体现在①不给人数时的定数稳定性、②相似声线/短话轮的分配（时序先验抑制抖动）、③长会议 label 一致性；给准人数时差距收窄（sherpa 绕过阈值、VBx 仍有后验优势但小）。这三条均待本地同口径实测验证。

### 4. RTF：GPU 官方数、CPU 第三方数

- **GPU【A】**：官方 README 速度表（自托管，NVIDIA H100 80GB HBM3）：AMI-IHM（~1h 文件）31s/音频小时 → RTF≈0.0086；DIHARD3（~5min 文件）37s/音频小时 → RTF≈0.0103（本路换算）。来源 https://github.com/pyannote/pyannote-audio （2026-12-25 抓取）。对 cat哥无 GPU 场景仅作量级锚：神经部分本身不重，重的是 CPU 上无加速的滑窗推理。
- **CPU 官方数：查不到。** 模型卡只说 pipelines 默认跑 CPU、可 `.to(cuda)`【A】，不公布 CPU RTF。
- **CPU 第三方一手【B】**：MacBook Air M3（16GB）community-1，180s clip，CPU 单次运行：93s、RTF 0.52、平均 CPU 343%、RSS 3.79GiB；同 clip MPS RTF 0.12。含导入与模型加载、单样本、作者明示非受控基线。来源 https://dev.to/ekateglazkova/speaker-diarization-on-a-macbook-air-m3-44x-faster-on-the-gpu-25x-for-the-whole-pipeline-1lhp （2026-12-25 抓取）。
- **CPU 第三方旁证【C，硬件/方法不全，不作判定】**：HN 帖称 pyannote community-1 CPU RTF 0.86（VoxConverse、硬件未明）https://news.ycombinator.com/item?id=47233487 ；某 ONNX 移植仓称 73.15s 音频参考 pipeline CPU 跑 76.2s（RTF≈1.04，CPU 未明）http://github.com:443/jcolozzi/pyannote-onnx-ext-comm-1 。两者只支持「x86/桌面 CPU RTF 在 0.5–1.0+ 量级」这一粗判断。
- **折算到 Serverless 1–2 核（推断）**：M3 数含加载且占 3.43 核，核时 ≈0.52×3.43≈1.78 核·时/音频时。假设完美并行缩放：2 核墙钟 RTF≈0.89、1.5 核≈1.19、1 核≈1.78。长音频摊薄加载、但滑窗 segmentation（10s 窗/1s 步进，10 倍重叠计算）与逐段 embedding 是主体，不随长度摊薄；x86 Serverless 单核性能与 M3 P 核的差未知。结论量级：**1–2 核上约实时到慢于实时（RTF 约 0.9–1.8）**，与 sherpa 分离（RTF 约 0.08–0.16，research/14）差约一个数量级。精确数必须在目标 Serverless 规格串行实测，本文不编。

### 5. 部署体积 / 冷启 / 内存（Serverless 真实代价）

| 项 | 量级 | 证据 |
|---|---|---|
| 权重本体 | 约 32.8MB（segmentation 5.9MB + embedding 26.6MB + PLDA/xvec_transform 各约 0.13MB） | 【B】第三方文件清单 https://savrn.com/models/speaker-diarization-community-1 （2026-12-25 抓取）；官方 gated 未下载核对，组件尺寸与多家 ONNX/CoreML 导出互洽 |
| PyTorch CPU-only | wheel 约 209.5MB 下载，venv 展开约 0.9GB | 【B】https://wipzy.app/blog/pytorch-install-size ；https://lifehacker.dev/hacks/cpu-only-pytorch-wheel-index/ （均 2026-12-25 抓取） |
| PyTorch 默认（误装 CUDA 版） | 约 3.0GB 下载、约 5.3GB 落盘 | 【B】同上 lifehacker 实测 |
| 其余依赖 | pyannote.audio 本体 + torchcodec + 系统 ffmpeg【A】；pytorch-lightning 等训练依赖是否随推理安装查不到确切清单 | 【A】官方 README 安装步骤；依赖树未核 |
| 运行时内存 | M3 CPU RSS 3.79GiB（180s clip）【B】；GPU 侧有 v4 VRAM 约 9.5GB 的回归报告【C】 | Serverless 内存档建议按 ≥4GB 预留（推断）；长音频 embedding/聚类矩阵随段数增长，峰值未核 |
| 冷启 | **查不到可信数字**（官方与第三方均未公布 import+load 时间） | 推断：torch import + 两模型加载 + torchcodec/ffmpeg 初始化，量级为秒到十余秒，远大于 sherpa ONNX 冷启；须实测，不编数 |

判定：镜像体积约 1.0–1.5GB（CPU torch 路线、含 Python slim + ffmpeg + 权重，推断）对 Serverless 意味着拉取/冷启/存储全跳档，且 4GB 内存档与约实时 RTF 叠加后单价远高于 sherpa 分离。**这不是权重的问题，是运行时选型的问题**——同一组权重 ONNX 化后约 31MB（seg 5.6MB + embedding 25MB【B】https://huggingface.co/FredrikKarlssonSpeech/pyannote-speaker-diarization-onnx ，2026-12-25 抓取，注：该导出不含 VBx 聚类、embedding 前端 fbank 需自理），加 PLDA 参数约 0.27MB 自研 VBx，即可回到 sherpa 同形态部署；工程量在 VBx 移植与数值对齐，不在模型。

### 6. 与 3.1 的差异【A】

| 维度 | 3.1（legacy） | community-1 |
|---|---|---|
| 权重许可 | MIT（gated，填 Company/university + Website）【A/B】https://huggingface.co/fatymatariq/speaker-diarization-3.1/blob/main/README.md | CC-BY-4.0（gated，填 Company/university + Use case） |
| 聚类 | 凝聚聚类 AHC | VBx（Bayesian HMM + PLDA） |
| 输出 | 常规 diarization（含重叠） | 常规 + `exclusive_speaker_diarization`（每时刻至多一人，便于对齐转写时间戳） |
| 离线 | 内部模型分仓，离线需分别缓存 | pipeline 与内部模型同仓，git-lfs clone 一份即离线 |
| 依赖 | pyannote.audio ≥3.1，纯 PyTorch（3.1 起去 onnxruntime） | pyannote.audio 4.x，音频 I/O 改 torchcodec+ffmpeg（去 sox/soundfile），`use_auth_token` 改 `token`，Python ≥3.10（4.1 起 ≥3.11【C】） |
| DER（同口径） | 见上表 legacy 列 | 10/12 更好、1 平、1 差（REPERE） |

注：3.1 的 MIT 比 CC-BY-4.0 署名义务更轻，但 DER 与定数能力全面落后；除非署名不可接受（无理由），新部署无选 3.1 的理由。exclusive 输出对纯分离是减法（丢重叠），cat哥对齐自研 ASR 时可用作词级归属、但重叠段信息应从常规输出保留（复用 research/14 判定）。

### 7. 人数先验参数【A】

模型卡原文：`pipeline("audio.wav", num_speakers=2)` 精确给数；`pipeline("audio.wav", min_speakers=2, max_speakers=5)` 给界；都不给则全自动（官方 DER 表即全自动口径）。无全局人数硬上限声明（局部约束仍在：powerset 10s 窗内 ≤3 个局部说话人、每帧 ≤2 人同说，复用 research/14）。给数/给界对 DER 的提升幅度官方未公布——查不到；生产建议（推断）：会议场景能拿到参会人数先验就给 `min/max` 界（容错优于精确值给错），给错精确人数的代价未核实、须本地测。

### 8. 内网离线部署【A】

官方 Offline use 章节（模型卡原文）：git-lfs clone `https://hf.co/pyannote/speaker-diarization-community-1` 到本地目录（提示密码时用 HF access token，卡上写 write 权限），随后 `Pipeline.from_pretrained('/path/to/directory/...')`，注释明言 *"works without internet connection"*。4.0 changelog 亦称 pipelines 可与内部模型同仓存储、streamlining fully offline use【A】。

内网落地清单（推断 + A 级依据）：

1. 预置阶段（有网机）：接受 gated 条件 → clone 仓库（含 LFS 权重）→ 校验文件（约 33MB）→ 随镜像/制品库进内网，附 CC-BY-4.0 署名文件。
2. 运行阶段：本地路径加载，不传 token、不查 HF；设 `PYANNOTE_METRICS_ENABLED=0` 关遥测【A，官方 README Telemetry 章节：遥测记录 pipeline 来源、文件时长、num/min/max_speakers，官方称不记录身份信息】。**遥测默认开/关状态官方 README 未明说**（只说 unset 时读 config 默认值）——内网必须显式关并断网冒烟（抓包/防火墙日志验证零出网），不能假设默认关。
3. 依赖预置：pip 依赖（torch CPU 版、torchcodec 等）与 ffmpeg 须在构建期固化进镜像；运行时 pip install 即出网，禁止。
4. 若走 ONNX+自研 VBx 路线，离线与署名逻辑不变，且连遥测面一并消失（推断）。

## 硬伤

1. **CPU 成本与 Serverless 定位冲突（最硬）**：原生形态 RTF 约实时量级（1–2 核推断 0.9–1.8）、RSS 约 3.8GiB、镜像约 GB 级。cat哥生产已是 sherpa+自研引擎的轻量形态，为分离模块单独养一个 PyTorch 服务，冷启、内存档、单价、运维面全跳档；精度收益（VBx）又未与 sherpa 同口径量化，性价比账算不过来——除非 ONNX 化。
2. **官方不公布 CPU RTF 与冷启/内存**：所有 CPU 数字来自第三方单样本或方法不全的帖子，x86 Serverless 规格下无可信数。选型若依赖精确 RTF，必须自测，不能引本文折算值作承诺。
3. **中文远场会议 DER 仍在 20% 量级**（AliMeeting 20.3、RAMC 20.8，无 collar 口径）：这不是缺陷是任务难度，但意味着「上了 community-1 会议分离就准了」不成立；付费 precision-2 同口径 15.2/10.5 说明官方把大幅改进留在了付费档，社区档天花板明确。
4. **gated + 遥测的合规摩擦**：权重获取需真实账号留资（公司名+用途+营销邮件同意），且库带遥测通道。内网/商用交付时须走预置+关遥测+断网验证流程；若客户审计问权重来源链，须能出示接受记录与 CC-BY-4.0 署名。
5. **局部上限未变**：10s 窗 ≤3 人、帧内 ≤2 人同说（powerset），3 人同帧/窗内第 4 人无类可表（复用 research/14）。重叠密集多人会议的上限与 sherpa 相同，VBx 救不了 segmentation 层丢失。
6. **版本漂移**：4.0→4.1 已抬 Python 下限、换音频后端；权重与库版本耦合（pipeline config 依赖 pyannote.audio 内部类），长期内网部署须锁版本+锁权重 revision，并自备回归集，升级即重验 DER/RTF。
7. **REPERE 逆行与分解缺位**：个别域（法语广播）较 3.1 变差，说明 VBx 调参有域偏好；官方不给 miss/FA/confusion 分解与人数准确率，失效归因只能自测。

## 未核实项

1. x86 CPU（尤其 1–2 核 Serverless 规格）上 community-1 原生形态的 RTF、冷启时间、长音频（1–3h）峰值内存：无可信一手数，未实测（本文折算为推断）。
2. community-1 vs sherpa 分离（CAM++/ERes2Net embedding、给/不给人数）同音频同口径（collar 0 与 0.25 双报）DER 差：公开对照查不到。
3. VBx 严格消融（同 segmentation/embedding/调参、仅换聚类）的 DER 增益：官方未公布。
4. 给 `num_speakers`/`min/max` 先验的 DER 增益与给错人数的代价；自动定数准确率：官方未公布。
5. 官方权重文件确切体积与文件清单（gated，未下载）；本文约 32.8MB 为第三方清单【B】，与多家导出互洽但非官方核对。
6. pyannote.audio 4.x 推理依赖树确切清单（pytorch-lightning 等是否必装）与最小镜像体积：未逐项核。
7. 遥测默认开关状态：官方 README 未明说 unset 时的 config 默认值；内网部署须实测验证。
8. community-1 训练数据构成（是否含 AISHELL/AliMeeting/RAMC 训练集）：模型卡未公布，中文三集数字的域内/域外属性不可判。
9. ONNX 化 + 自研 VBx 与官方 pipeline 的数值对齐程度及 DER 损失：第三方导出存在【B】，但完整 VBx 移植的对齐报告未核。
10. CC-BY-4.0 署名在纯 SaaS（不分发权重）场景的触发边界：本文为工程稳妥做法，非法律意见；商用上线前建议法务过目。
