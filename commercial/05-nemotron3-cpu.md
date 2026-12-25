# 05 Nemotron-3-Diarization CPU / GGUF 路线（商用纯说话人分离选型）

> 核查日期：2026-12-25。对象：cat哥的 Serverless 约 1–2 核 x86、无 GPU、中文为主、商用硬门槛。
> 证据分级：**【官方】**= NVIDIA 模型卡 / NeMo-Speech.cpp 官方文档；**【第三方】**= 社区运行时作者或独立实测（注明是谁测的）；**【推断】**= 本路基于上述证据的外推，非实测。查不到的明说查不到。
> RTF 约定：RTF = 处理耗时 / 音频时长（越小越快）；RTFx = 实时倍数 = 1/RTF。每个速度数字都标硬件与来源。

## 结论先行

1. **这条路线是真的，不是传闻。**【官方】NVIDIA 官方仓库 `nvidia/Nemotron-3-Diarization` 里就带一个官方 GGUF：`Nemotron-3-Diarization.q8_0.gguf`，107,012,128 字节（约 107MB），配套官方 C++ 运行时 NeMo-Speech.cpp（Apache-2.0），模型卡第一条用法就是 `nemo-speech diarize meeting.wav`。模型卡硬件表只列 NVIDIA GPU 是模板话术，与它自己推荐的本地 CPU 运行时自相矛盾——CPU 路径是官方支持的，只是官方没给 CPU 速度数字。
2. **商用门槛过。**【官方】权重 OpenMDW-1.1，模型卡明写 "ready for commercial or non-commercial use"，无营收门槛、输出无限制；再分发需带许可证与版权声明。运行时 NeMo-Speech.cpp 为 Apache-2.0。这是本批候选里许可最干净的一档。
3. **"M2 Pro CPU 59 倍实时"属实但不可直接搬到 Serverless。**【第三方】该数字出自 Glimpse-Dictation 的 transcribe.cpp 移植卡：Apple M2 Pro、offline（30.4s lookahead）模式、10 分钟会议、Q8_0，CPU 59x（RTF≈0.017）。但**线程数未披露**，M2 Pro 是 10–12 核桌面级 SoC，且用的是社区运行时而非官方运行时。它证明"模型在 CPU 上很便宜"，不证明"1–2 核 x86 能跑 59x"。
4. **1–2 核 x86 落地大概率成立，但没有一条直接实测。**最接近的证据是【第三方】ONNX int8 导出在 i9-13900HX 上**单线程 RTF 0.026（38x）**、4 线程 0.011；以及【第三方】官方运行时在 6 核 i5-8500（2018）上整机 RTF 0.051（19.6x）。【推断】现代 Serverless 1–2 vCPU、offline 预设下 RTF 约 0.03–0.10（10–33x）是合理预期区间，但 vCPU 是共享/限速的、ggml 线程池行为未测，**必须自己在目标实例上实测后才能承诺**。低延迟流式预设（1.04s）计算量约为 offline 的 10–20 倍，1–2 核上很可能贴近或跌破实时——纯离线批处理用 offline 预设，没必要为流式付这个税。
5. **中文有实测、且不弱，但"CPU GGUF 中文 DER"这一格是空的。**【官方】AliMeeting（普通话）offline DER 近场 6.40% / 远场 10.47%（强制对齐标签、collar 0、含重叠）；【第三方】Baseten 测 AISHELL-4 低延迟档 9.8%，Scicom 测原版模型 AISHELL-4 10.97% / AliMeeting 10.49% / MagicData-RAMC 21.13%，Audio2SRT 中文 6 人播客手标 DER 22.2%（miss 占大头）。这些都不是 GGUF/CPU 口径；但 Q8 量化在 AMI 上与官方参考只差 0.01–0.02 个百分点（多家独立复现），【推断】中文 DER 不会因换 CPU/Q8 而系统性变差，风险在数据域（远场、多人、电话）不在量化。
6. **判定：值得进短名单做真机验证（spike），优先级高。**理由：官方 GGUF + 官方 Apache 运行时 + OpenMDW 商用干净 + 107MB 体积适合 Serverless 镜像 + 纯说话人输出（无文本税）+ 中文训练数据明确含 AISHELL-4/AliMeeting。未决项只有一个但很关键：**1–2 核 x86 上的真实 RTF 与内存**，以及长音频（1–2 小时）内存是否平坦。这两项一天 spike 可答。

## 证据

### 1. 官方 GGUF 文件清单与量化档

【官方】`nvidia/Nemotron-3-Diarization`（2026-09-23 发布，约 100M 参数，31 层 RoPE Transformer 编码器，8 说话人，10ms 输出分辨率，AOSC 说话人缓存）：

| 文件 | 说明 |
|---|---|
| `Nemotron-3-Diarization.q8_0.gguf` | **官方唯一预量化 GGUF**，107,012,128 字节，SHA-256 `08456d9e22cd…`（镜像站与官方 commit `52a4326`/`f667ed7` 对照一致） |
| `Nemotron-3-Diarization.nemo` | NeMo checkpoint（约 199MB） |
| `model.safetensors` | fp32 权重，约 397MB（Transformers 用） |

- 【官方】官方转换器 `convert_model.py --outtype` 支持 `f32`（默认）/ `f16` / `q8_0`，量化只作用于线性层与逐点卷积权重。所以官方**只发 Q8_0 一档**，没有官方 BF16/Q4/Q6 文件；想要别的档自己转。
- 【第三方】社区各运行时自带互不兼容的 GGUF 布局（同名不同物，**不能混用**）：
  - handy-computer / transcribe.cpp：BF16 199MB、F16 201MB、Q8_0 109MB；K-quants 已被作者撤下（理由：比 Q8_0 扰动更多会议且 CPU 更慢）。
  - Glimpse-Dictation / transcribe.cpp：Q8_0 106MB、F16 199MB、F32 397MB。
  - sakasegawa / speech.cpp（≥0.9.0）：Q8_0 106.2MB、F16 199.0MB、F32 397.1MB，卡上明说 llama.cpp 等通用 GGUF 读取器跑不了。
  - audio-cpp：BF16 189.51MiB、Q8_0/mixed 101.73MiB。
  - 另有 lrq3000 的 q2_k–q8_0 全梯子（crispasr 用）、ArifiLabs 的 llama-voice.cpp Q8_0 102.1MiB 等长尾移植。
- 【推断】对 Serverless 而言只认**官方 Q8_0 + 官方运行时**这一对组合，供应链最短；社区档位（尤其 Q4 以下）无精度背书，不值得为省几十 MB 冒 DER 风险。107MB 对镜像体积和冷启动都友好。

来源：https://huggingface.co/nvidia/Nemotron-3-Diarization ；https://huggingface.co/nvidia/Nemotron-3-Diarization/tree/main ；https://github.com/nvidia/nemo-speech.cpp/blob/HEAD/docs/asr/models.md ；https://huggingface.co/handy-computer/Nemotron-3-Diarization-gguf ；https://huggingface.co/Glimpse-Dictation/Nemotron-3-Diarization-gguf ；https://huggingface.co/sakasegawa/Nemotron-3-Diarization-GGUF （均查于 2026-12-25）

### 2. 可用运行时：成熟度与维护状态

| 运行时 | 性质 | 状态证据 | 对 Serverless 的意义 |
|---|---|---|---|
| **NeMo-Speech.cpp**（NVIDIA 官方，Apache-2.0，ggml 底座） | 官方 | 【官方】仓库 2026-07-15 创建；有预编译 Linux x86_64 CPU 包（glibc ≥2.31）、nightly 每日构建、发布已到 v0.3.x 线（2026-12 抓取）；源码构建需 CMake≥3.26、Ninja、C++17、SentencePiece 开发包；有 C ABI（`nemo_speech_diar_create` 等）、CLI、HTTP/WebSocket 服务。【第三方】2026-09-24 实测：当时官方安装脚本给的 v0.1.0（2026-08-19）**加载不了本模型**（`pre_ln transformer variant is not supported`），须从 main 源码自编译，支持是在模型发布次日才进 main 的 | 首选。预编译包免编译，但**必须钉死版本并验证该版本确实支持 v3**——发布节奏曾落后 main；"API may evolve" 是官方原话，早期项目通病 |
| **Transformers**（HF 原生 `nemotron3_diarization`） | 官方背书的社区实现 | 【官方】模型卡给出 offline + streaming 完整代码，但安装指令是 `pip install git+https://github.com/huggingface/transformers`（装 main 分支）；【第三方】ONNX 作者测 PyTorch 参考在 i9-13900HX 8 线程 RTF 0.054 | 能跑 CPU，但 PyTorch 依赖体积/冷启动/内存对 1–2 核 Serverless 是重负；适合做精度对照基准，不适合做生产运行时 |
| **NeMo Speech（Python）** | 官方 | 【官方】训练/微调/评测路径，硬件表只列 NVIDIA GPU、Linux；【第三方】评价其依赖重、CPU 无承诺 | 只当 DER 复现与微调工具，生产不用 |
| **transcribe.cpp**（handy-computer，社区） | 社区，活跃 | 【第三方】2026-12-06 在 commit `fd75f6e` 对 NeMo 参考完成数值验证并公布 AMI DER；有 C API 与 Python/Rust/Swift/TS 绑定；Glimpse 桌面应用在用其说话人标签 | 维护质量在社区移植里属上乘（公布协议、撤下不合格量化档）；但单团队项目、GGUF 布局私有，作为官方运行时的备胎/对照可以，主线押官方 |
| **speech.cpp**（sakasegawa，社区） | 社区 | 【第三方】≥0.9.0 支持本模型，有 CLI/C API/服务，公布 AMI DER 与多设备速度；布局私有 | 同上，备胎 |
| **ONNX 导出**（joosthel，社区） | 社区，单人 | 【第三方】numpy+onnxruntime+soundfile，无 PyTorch；仅 offline 模式；公布完整的精度/速度/内存曲线与导出脚本 | 若生产栈是 Python 且不想引入 C++ 二进制，这是最省事的；但单人维护、内存随音频时长线性涨（见硬伤） |

来源：https://github.com/NVIDIA/NeMo-Speech.cpp ；https://github.com/nvidia/nemo-speech.cpp/blob/HEAD/docs/install.md ；https://github.com/nvidia/nemo-speech.cpp/blob/HEAD/docs/build.md ；https://huggingface.co/docs/transformers/model_doc/nemotron3_diarization ；https://blog.mushroom.cv/blog/nemotron-3-diarization-8-speaker-streaming-mac-test/ ；https://huggingface.co/joosthel/Nemotron-3-Diarization-ONNX （均查于 2026-12-25）

### 3. CPU RTF 证据逐条核

先说官方口径：【官方】模型卡速度表只有 GPU——RTX PRO 5000 Blackwell、BF16、batch1：offline 30.4s 档 1340x（eager）/4385x（compile），1.04s 档 38x/164x，0.32s 档 12.5x/54x。**官方 CPU RTF：查不到，官方没公布。**注意预设间计算量差一个量级以上，这是后面所有 CPU 数字必须标预设的原因。

| # | 谁测的 / 运行时 | 硬件 | 音频与预设 | 结果 | 可信度 |
|---|---|---|---|---|---|
| 1 | Glimpse-Dictation（transcribe.cpp 作者） | Apple M2 Pro，CPU，**线程数未披露** | 10 分钟会议，offline，Q8_0 | **59x**（RTF≈0.017）；F16 48x；Metal 339x | 中：作者自测、协议简略，但同卡 AMI DER 协议完整；只能证明量级 |
| 2 | mushroom.cv 独立博客（2026-09-24）/ 官方 NeMo-Speech.cpp main 自编译 | M4 Mac mini 16GB，线程数未披露 | 97.6s 样本重复拼至 585.6s，含模型加载，官方 Q8_0 GGUF | CPU 默认流式 69.1s → **8.5x**；CPU `v3-offline` 6.6s → **88x**；Metal offline 189x | 中高：独立第三方、方法交代清楚（含踩坑过程）；重复拼接音频对缓存友好，速度可能偏乐观 |
| 3 | Kensaku Kuboya 独立博客（2026-09-29）/ 官方 NeMo-Speech.cpp CPU | **Ryzen 7 5800X（8 核）** 与 **Core i5-8500（6 核，2018）**，Windows | 193s 日语双人对话，`v3-offline`，3 次均值含启动与加载 | 5800X：7.6s，**RTF 0.039（25.6x）**；i5-8500：9.9s，**RTF 0.051（19.6x）**；峰值内存约 170MB；同机三跑 RTTM 字节一致 | **高**：目前最好的 x86 证据。缺憾：整机多核、未限线程，无法直接读出 1–2 核数字 |
| 4 | joosthel（ONNX 导出作者）/ onnxruntime int8 | **i9-13900HX（24 核/32 线程）** Linux，限线程 | AMI ES2004a 17.5 分钟，offline，不含加载 | int8：**1 线程 RTF 0.026（38x）**，4 线程 0.011，8 线程 0.008；fp32 1 线程 0.049；PyTorch 参考 8 线程 0.054 | **高**（限线程方法学最干净），但三点保留：ONNX≠GGUF 运行时、i9 单核性能远高于 Serverless vCPU、17.5 分钟单文件 |
| 5 | sakasegawa（speech.cpp 作者） | Apple M5 CPU，线程数未披露 | 98s 录音，Q8_0 | offline **51x**；low_latency **2.4x** | 中：作者自测；价值在量化"流式预设贵约 20 倍" |
| 6 | Audio2SRT（产品方）/ 运行时未披露 | 20 线程 CPU（型号未披露） | 中文 6 人播客，默认设置 | 20 分钟窗 41s → **29x**；全长 168 分钟 312s、内存 7.2GB；low-latency 配置 750s 且多出一个说话人 | 低-中：运行时与硬件都不明，7.2GB 内存暗示是 PyTorch/Transformers 路径；只作中文效果旁证 |
| 7 | Arm 官方 LiteRT/ExecuTorch int8 导出 | M4 Pro / Vivo X300 Pro，1–2 线程 | 97.6s 样本，不含加载，5 预热+30 次 | M4 Pro 1 线程约 117x、2 线程约 161x；手机 1 线程约 63x | 高（方法学最严），但 ARM+LiteRT 与 x86 GGUF 不是一回事，只证明模型本身算力需求低 |
| 8 | ArifiLabs（llama-voice.cpp 作者） | **硬件与音频均未披露** | 未披露 | 声称 CPU 139.9x | **不采信**：无硬件、无音频、无协议的营销数字，剔除 |

【推断】1–2 核 x86 Serverless 外推：以 #4 单线程 38x（i9）为上限锚、#3 老 i5 整机 19.6x 为下限锚，Serverless vCPU 单核性能通常弱于 i9、且可能被限速，offline 预设 RTF 0.03–0.10（10–33x）是诚实区间；1 小时音频约 2–6 分钟处理时间，对离线批处理足够。low_latency（1.04s）预设按 #2/#5 的 10–20 倍代价折算，RTF 可能 0.3–1.0+，**1–2 核上不要承诺流式**。以上全部是推断，无一条 1–2 vCPU GGUF 直接实测——这是本路线最大的证据缺口。

来源：https://huggingface.co/Glimpse-Dictation/Nemotron-3-Diarization-gguf ；https://blog.mushroom.cv/blog/nemotron-3-diarization-8-speaker-streaming-mac-test/ ；https://kuboya.dev/articles/nemotron-3-diarization-on-windows-cpu/ ；https://huggingface.co/joosthel/Nemotron-3-Diarization-ONNX ；https://huggingface.co/sakasegawa/Nemotron-3-Diarization-GGUF ；https://audio2srt.app/en/research/speaker-diarization-test-chinese-podcast ；https://huggingface.co/Arm/nemotron-3-diarization-litert-int8 ；https://huggingface.co/ArifiLabs/Nemotron-3-Diarization-GGUF （均查于 2026-12-25）

### 4. 中文 DER：有实测（但非 CPU/GGUF 口径）

训练侧【官方】：真实会话约 10,000 小时 + FastMSS 模拟混合 82,611 小时；中文明确在内——AISHELL-4 train、AliMeeting train（真实会话与模拟混合各一份，AliMeeting 模拟混合 6,745 小时）。所以它不是"英文模型碰运气跑中文"，普通话是训练分布内语言；但也意味着 AliMeeting/AISHELL-4 测试集与训练集同分布，数字偏乐观，真实中文会议大概率更差。

| 来源 | 数据 | 协议 | DER |
|---|---|---|---|
| 【官方】NVIDIA 模型卡 | AliMeeting Test Near（普通话，20 场，2–4 人） | 强制对齐标签，collar 0，含重叠，offline 30.4s | **6.40%**（1.04s 档 6.59%） |
| 【官方】NVIDIA 模型卡 | AliMeeting Test Far（远场） | 同上 | **10.47%**（1.04s 档 10.80%） |
| 【第三方】Baseten（NVIDIA 推理合作方） | AISHELL-4 | 含重叠、无 collar，low 档 | **9.8%**（前代 v2.1 为 27.2%） |
| 【第三方】Scicom-intl（微调方测原版） | AISHELL-4 test / AliMeeting test / MagicData-RAMC test（电话双人） | collar 0；AISHELL-4 用原始段标签、AliMeeting 用强制对齐、RAMC 用转写行 | **10.97% / 10.49% / 21.13%** |
| 【第三方】Soniqo（Apple Silicon MLX/CoreML int8） | CALLHOME 普通话切片 12 文件 | collar 0.25s，含重叠 | MLX **10.00%** / CoreML **9.68%** |
| 【第三方】Audio2SRT | 中文 6 人播客，手标 20 分钟窗 | 自有手标，句内停顿计 miss | **22.2%**（miss 15.3% + confusion 6.9%；6/6 人数对，33 处换人对 30 处） |
| 【第三方】mushroom.cv | macOS 系统 TTS 合成 5 人普通话 77.6s | 自测 | 全程只认出 1 人——**合成音色在说话人嵌入空间挤成一团，此测法无效**，作者自己也如此声明；仅提示"AI 配音类素材需自测" |

结论：**中文 DER 有多家实测，会议类约 6–11%、电话类约 21%、播客手标 22%（口径最严）**；但**没有任何一家公布"CPU + GGUF Q8 在中文集上的 DER"**——查不到，明说。鉴于下节 Q8 与参考的 DER 差在 0.01–0.02 个百分点量级，【推断】中文场景的误差来源是数据域（远场/电话/多人重叠/短插话被吸收），不是 CPU 或量化。cat哥若上生产，必须用自己的中文音频（尤其真实录音条件）跑一遍 DER 再定阈值与后处理。

来源：https://huggingface.co/nvidia/Nemotron-3-Diarization ；https://www.baseten.co/blog/nvidia-nemotron-3-diarization/ ；https://huggingface.co/Scicom-intl/Who-Spoke-When-Over-the-Phone-Nemotron-3-Diarization ；https://soniqo.audio/benchmarks/diarization ；https://audio2srt.app/en/research/speaker-diarization-test-chinese-podcast （均查于 2026-12-25）

### 5. 与官方 GPU 结果的精度一致性

【官方】参考值：AMI Test MHM offline DER 9.25%（NeMo 脚本、强制对齐标签、collar 0、含重叠）。多家第三方在同协议下复现 CPU/Q8：

| 复现方 | 路径 | AMI DER | 与参考差 |
|---|---|---|---|
| handy-computer（transcribe.cpp） | CPU 解码，Q8_0，2026-12-06 | 9.22%（BF16/F16 9.21%）；同协议自测 NeMo 参考 9.21% | +0.01 个百分点 |
| Glimpse-Dictation（transcribe.cpp） | Q8_0 offline | 9.23%；Transformers fp32 参考 9.22%；12s 片段逐级数值差 ≤2e-4，概率差 ≤6e-6；9 小时 AMI 上与参考的 10ms 判决不一致率 0.03% | +0.01 |
| sakasegawa（speech.cpp） | Q8_0 offline（M5 GPU 测 DER） | 9.23%；F32/F16 9.22%；NeMo 同文件 CPU 9.21% | +0.02 |
| joosthel（ONNX） | int8 | 9.248%；PyTorch 参考 9.226%，逐场差 −0.14～+0.28 | +0.022 |

一致性证据强：**Q8 量化 + CPU 解码对 DER 的影响在噪声级**。两个保留：(1) audio-cpp 作者警告其 Q8_0 布局"非精确等价、可能改变说话人边界与人数"，mudler 的 parakeet.cpp 版 Q8 段数少约 6%——说明**量化配方/布局做错是会掉精度的**，这正是只用官方 GGUF 的理由；(2) 超过 8 人时，speaker cache 压缩的 top-k 平局会被量化噪声翻转，int8 与 fp32 轨迹可大幅分叉（ONNX 作者在 13/14 人文件上测得 DER(int8,fp32) 3.7%/12.0%，但对真值不更差）——8 人硬上限是架构的，不是量化的。

来源：同上各运行时卡（查于 2026-12-25）。

### 6. 1–2 核 x86 Serverless 落地 DIY 工程量清单

【推断】以下为工程估算，非实测工时。前提：用官方 Q8_0 GGUF + NeMo-Speech.cpp，只做离线批处理（offline 预设），不做流式。

**必做（spike，约 0.5–2 天）**
1. 钉版本：选定 NeMo-Speech.cpp release（或 nightly commit）+ 官方 GGUF 的 SHA-256，验证该版本能加载 v3 模型（2026-09 的 v0.1.0 翻车史在前）；预编译 Linux x86_64 CPU 包 vs 源码自编译二选一，自编译需处理 SentencePiece 依赖、最好只编 diar 组件瘦身。
2. 目标实例实测：限 1 核 / 2 核（cgroup quota 而非只设线程数）、真实中文长音频（≥30 分钟）、offline 预设，测 RTF、峰值 RSS、冷启动（107MB 模型进镜像 vs 运行时下载）；确认 ggml 线程池在 quota 下不超订自旋。
3. 指令集分发：确认预编译包在目标 CPU（AVX2 基线？AVX-512/VNNI 运行时分发？）上不非法指令——Serverless 宿主 CPU 型号不可控，这项必须实测，查不到官方的分发策略说明。
4. 输入管线：任意格式 → 16kHz 单声道解码/重采样；长音频分块喂入策略（官方 chunked 推理不限时长，但整文件 mel/logits 是否全量驻留内存取决于调用方式，ONNX 路径实测内存随时长线性涨约 8MB/分钟，C++ 路径查不到长音频内存曲线）。

**生产硬化（约 1–2 周量级，视现有管线而定）**
5. 后处理：onset/offset 阈值、min-duration-on/off、短段合并、重叠段如何映射到 ASR 词级时间戳（重叠区文本本身是混的，需产品策略：标记低置信或双标）。
6. 8 人上限兜底：超 8 人会议的降级策略（接受错标 / 切分 / 换管线）；人数误报（AMI SCA 官方 87.5% offline）对产品的影响评估。
7. 并发与队列：1–2 核实例单请求串行，多请求靠 Serverless 横向扩；设超时与音频时长上限；模型常驻内存避免每请求重载。
8. 中文验收集：用 cat哥自己的真实中文音频（会议/电话/播客按业务配比）标一小批，测 DER（collar 0 与 0.25 双口径）+ 人数准确率，与现管线 A/B；阈值调参只在这批上做。
9. 合规打包：镜像内带 OpenMDW-1.1 许可证文本与版权声明、Apache-2.0 NOTICE；权重再分发条款核对。
10. 回归守门：钉死的运行时+权重组合做金标音频回归，升级运行时前重跑 DER/RTF（早期项目 API 与数值都可能漂移）。

**明确不做**：流式低延迟预设（1–2 核算力不够且纯离线场景不需要）、Q4 以下量化（无精度背书）、Transformers/PyTorch 生产路径（体积与冷启动不划算）、自研内核（官方 ggml 已够快，瓶颈不在此）。

## 硬伤

1. **没有 1–2 核 x86 的直接实测。**所有 CPU 数字要么多核整机、要么 Apple Silicon、要么 ONNX/i9 单线程。59x 与 88x 都是 M 系列多核数字，搬到 Serverless vCPU 必须打折，打多少没人测过。这是本路线从"看起来很好"到"敢承诺 SLA"之间唯一的大缺口。
2. **官方 CPU 支持的成熟度信号矛盾。**模型卡硬件表只列 GPU、OS 只列 Linux；官方运行时在模型发布时最新 release 还加载不了它，支持次日才进 main。之后发布已推进到 v0.3.x 线且有 nightly，但"钉哪个版本、该版本数值是否与模型卡一致"需要自己验证，官方未公布 CPU 侧 DER/RTF 背书。
3. **流式预设在小核上基本不可用。**low_latency 计算量是 offline 的 10–20 倍（官方 GPU 表与两家社区 CPU 测一致）；若业务后来要实时说话人标签，1–2 核方案要推倒重估。
4. **8 人硬上限 + 人数误报。**超 8 人必错标；AMI 上人数准确率官方 87.5%（offline），流式更低。大型圆桌/多人播客场景需兜底。
5. **中文数字的分布偏差。**官方 AliMeeting 6.40%/10.47% 是同分布测试集 + 强制对齐标签口径；电话中文（RAMC）21.13%、真实播客手标 22.2% 才是更保守的预期锚。短插话（<1s）被邻段吸收是多家共同观察到的错误模式。
6. **长音频内存未证。**官方运行时在 193s 音频上约 170MB 很漂亮，但 1–2 小时音频的内存曲线查不到；ONNX 路径与 Audio2SRT 的 7.2GB 都提示"整文件驻留"实现会爆 Serverless 内存档位，调用方式必须选流式喂入并实测。
7. **社区 GGUF 生态碎片化。**至少五种互不兼容的 GGUF 布局在流通，同名文件下错运行时就跑不了；供应链上只认官方文件哈希，别从镜像站随手拉。
8. **合成音色盲区。**系统 TTS 多音色被认成 1 人的实测存在；若业务含 AI 配音/有声书类素材，必须单独验收。

## 未核实项

- 1 核 / 2 核 x86（限 quota）下官方 GGUF + NeMo-Speech.cpp 的 RTF、RSS、冷启动——**查不到任何公开实测**，需自测。
- 官方预编译 CPU 包的指令集基线与运行时分发策略（AVX2/AVX-512/VNNI）——查不到明确说明。
- NeMo-Speech.cpp 当前最新 release 的确切版本号与发布日期、以及该版本对本模型的数值验证结论——只核到 v0.3.x 线与 nightly 机制，未逐版核。
- CPU + GGUF Q8 在中文集（AliMeeting/AISHELL-4/自有数据）上的 DER——查不到；现有中文 DER 均为 GPU/PyTorch/Apple 路径。
- 1–2 小时长音频在官方 C++ 路径下的内存曲线与 label 稳定性——查不到。
- transcribe.cpp / speech.cpp 的确切开源许可证与维护者背景——二手来源称 transcribe.cpp 为 MIT，未打开其 LICENSE 原文核实；若要采用需先核。
- OpenMDW-1.1 的完整条款细节（专利终止、再分发要求）——只核了模型卡与二手摘要，商用前应读原文：https://openmdw.ai/license/1-1/ 。
- 本路未跑模型、未下载权重；全部结论来自公开文档与第三方实测的交叉核对。
