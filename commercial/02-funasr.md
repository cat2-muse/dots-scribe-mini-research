# 02 FunASR 说话人分离集成（商用纯说话人分离选型）

> 核查日期：2026-12-25。证据分级：【官方】= FunASR / 3D-Speaker 仓库、官方文档、官方模型卡；【论文】= 同行评审/arXiv 论文；【第三方】= 博客、榜单、镜像站，仅作旁证，不作选型依据。查不到的明确写「查不到」，不推测填充。所有 URL 均为 2026-12-25 当日检索/打开所见。

## 结论先行

1. **FunASR 的「说话人分离」不是一个独立的纯分离产品，而是 ASR 管线上的句级标注后处理。** 官方管线 = FSMN-VAD 切段 → ASR（Paraformer / SenseVoiceSmall 等）转写 →（可选 CT-Punc 标点断句）→ CAM++ 提声纹向量 → 谱聚类（或 UMAP+HDBSCAN）→ 给每句/VAD 段打一个匿名 `spk` 编号。官方文档明说：只设 `spk_model` 不加 VAD 时不产生分离结果；`model`（ASR）是必填项。**cat哥 若只要纯说话人时间轴（不要文本），FunASR 开箱形态不对口**——要么白跑一遍 ASR，要么自己拆出 VAD+CAM++ 组件拼管线（组件本身可拆，见下），要么直接用 3D-Speaker 本体的 `infer_diarization.py`。
2. **WebSocket「流式」是真流式 ASR，不是真流式分离。** 官方实时部署页（FunASR 1.4.30，2026-12-23 验证）的模型清单是 Paraformer-online / FSMN-VAD / CT-Transformer 标点 / Fun-ASR-Nano realtime，**没有 CAM++**；2pass 是「在线草稿 + 离线 ASR 修正」。说话人聚类在架构上是全录音离线后处理（要等全部 embedding 才能谱聚类定人数、定标签），不存在增量、标签稳定的流式分离。个别版本说明里「Streaming WebSocket service with VAD + Speaker Diarization」的说法与官方实时页清单不一致，按后者为准，流式说话人标签**未核实、不可当真流式分离卖**。
3. **许可对纯分离组件是干净的，但全管线要逐模型核。** FunASR 代码 MIT；CAM++ 权重（`iic/speech_campplus_sv_zh-cn_16k-common`）与 FSMN-VAD 权重模型卡标 Apache-2.0，可商用；3D-Speaker 仓库 Apache-2.0。但 ASR 权重（SenseVoiceSmall、Paraformer 等）走单独的 FunASR Model License Agreement v1.1（须署名+保留模型名，原文无「禁止商用」字样，但第 3 节「仅供参考和学习」措辞曾引发商用边界争议，官方 issue 澄清未最终落槌——见证据节）。**只用 VAD+CAM+++聚类做纯分离，避开 ASR 权重，许可面最干净。**
4. **精度宣称必须降格看：FunASR 管线本身查不到官方 DER。** 常被引用的 AISHELL-4 DER 10.30%、AliMeeting 19.73% 是 **3D-Speaker 分离 recipe** 的数字（其管线含可选重叠检测等模块，与 FunASR 句级标注管线不是同一系统），官方表格未标 collar；第三方论文以相同数字标注「计重叠、无 collar」复现。把 10.30% 安到 FunASR 的 `spk_model="cam++"` 句级标注上是口径错误。中文会议场景量级可参考（AISHELL-4 约 10%、AliMeeting 约 20%），但这不是顶级数字，AliMeeting/AMI 上明显弱于 DiariZen 等新系统（官方表自陈）。
5. **塞 1–2 核 Serverless：模型本体极小，运行时是负担。** CAM++ 7.2M 参数、权重约 29MB，FSMN-VAD 0.4M 参数、约 1–2MB；但官方路径是 PyTorch + torchaudio + funasr + scipy/sklearn（长音频还要 umap/hdbscan），镜像与冷启被 torch 主导（量级推断见证据节，非实测）。若走 ONNX 自拼（FSMN-VAD 有官方 ONNX 量化版约 0.5MB，CAM++ 有第三方 ONNX 导出），可把运行时压到 onnxruntime 量级，更适合 1–2 核冷启；但聚类与对齐逻辑要自己维护。内网不出网可行：官方支持本地模型目录 + `disable_update=True`，但别名/缓存仍可能触发 hub 请求，必须用完整本地快照并断网验证。
6. **一句话判定：作为「中文 ASR 顺带出说话人标签」它便宜好用；作为「商用纯说话人分离」它不是成品，是零件。** 零件质量（CAM++ 声纹）是同价位能打的，中文数据训练是加分项；但纯时间轴输出、重叠语音、短句、人数估计、长录音聚类成本这几处硬伤都要自己补。禁止把「便宜/集成方便」说成「分离精度顶级」。

## 证据

### 1. 管线构成与 ASR 联动标注方式【官方】

- 官方 README 的 CPU 示例：`AutoModel(model="iic/SenseVoiceSmall", vad_model="fsmn-vad", spk_model="cam++", device="cpu")`，输出 `result[0]["sentence_info"]`，每段含 `start/end`（ms）、`sentence`、`spk`。官方原话要点：CAM++ 提取 `spk_embedding` 向量，AutoModel 对向量聚类并给 VAD 段分配说话人编号；编号只在单条录音内有效，不是已知人物身份。SenseVoiceSmall 本体不输出说话人，分离来自外挂的 FSMN-VAD + CAM++。来源：https://github.com/modelscope/FunASR （2026-12-25 打开，main 分支）。
- 官方 SDK 文档（funasr.com）细节：
  - `spk_mode` 默认 `"punc_segment"`（按标点句段分配），可选 `"vad_segment"`；标点/时间戳缺失时可能回退到 vad_segment。
  - 通用说话人聚类只在 VAD 路径里跑；**只设 `spk_model` 不做分离**；`model` 必填。
  - CAM++ 在每个语音区域内用 **1.5 秒窗、0.75 秒步长**提 embedding。
  - 聚类后端按 embedding 数切换：2–19 个 → 自动模式下直接判 1 人（给了 `preset_spk_num=2` 才 K-means 分 2 类）；20–2047 个 → 谱聚类估人数；≥2048 个 → UMAP+HDBSCAN。`max_num_spks` 默认上限 15，`preset_spk_num`（已知人数）优先。
  - **每句只给一个 `spk`**，按总重叠时长归属；一句话跨两个人时只标一个。VAD 边界是语音区域边界，不等于说话人切换点。
  - 来源：https://www.funasr.com/en/docs/python-api.html （2026-12-25 打开）。
- 参数量【官方】：fsmn-vad 0.4M、cam++ 7.2M（README Model Zoo 表）。CAM++ embedding 维度 192、16kHz【官方模型卡，HF 镜像】https://huggingface.co/funasr/campplus/blob/main/README.md ；FSMN-VAD 支持流式+离线两种模式【官方模型卡】https://huggingface.co/funasr/fsmn-vad/blob/main/README.md 。
- 推论（标注为推论）：1 小时录音按 0.75 秒步长约产生数千个 embedding（语音占比高时 >2048），会落入 UMAP+HDBSCAN 路径；谱聚类路径的亲和矩阵是 N×N，N 在千量级时内存/耗时不可忽略。长录音的聚类成本与稳定性官方无基准，属未核实项。

### 2. WebSocket 流式真伪【官方】

- 官方实时部署页：online / 2pass WebSocket 用于麦克风、会议字幕；模型清单 = Paraformer-online / FSMN-VAD / CT-Transformer 标点 / Fun-ASR-Nano realtime，**无 CAM++**；「online drafts plus offline correction」指 ASR 两遍。首次下载「offline and streaming ASR, VAD, punctuation and speaker models」需预留数 GB——说明 speaker 模型可能随包下载，但实时契约里没有说话人标签的输出定义。来源：https://www.funasr.com/en/deploy/realtime.html （页面标注 FunASR 1.4.30、Verified 2026-12-23；2026-12-25 打开）。
- 流式 SDK 示例【官方】只有 Paraformer-zh-streaming 逐 chunk 出文本（600ms chunk、cache 会话状态），无说话人字段。来源同 README 与 SDK 文档 Streaming Cache Lifecycle 节。
- 【第三方】个别 PyPI 版本说明（1.3.x）写过「Streaming WebSocket service with VAD + Speaker Diarization」，与官方实时页不一致；且架构上谱聚类需全量 embedding 才能定人数与标签，即便某版本在句末补打标签，也只能是「离线聚类后回填」或「逐句最近质心」的近似，标签可能随录音推进漂移/重排。**判定：真流式的是 ASR+VAD；分离是离线后处理。** 若产品要实时说话人标签，需自研在线聚类（质心维护+新说话人判定），FunASR 不提供现成件。

### 3. 与 3D-Speaker 本体的关系【官方】

- 同源同权重：CAM++ 出自 3D-Speaker（阿里通义/达摩），FunASR 的 `cam++` 别名指向同一权重 `iic/speech_campplus_sv_zh-cn_16k-common`（20 万标注说话人训练）。3D-Speaker README 亦以该 model_id 为 CAM++ 预训练权重。来源：https://github.com/modelscope/3D-Speaker （2026-12-25 打开）。
- 实现是两套：3D-Speaker 本体（speakerlab）有独立的分离 recipe——模块含可选重叠检测（overlap detection，`--include_overlap`，需 HF token，即引入 pyannote 系组件）、VAD、语音切分、embedding、聚类，入口 `speakerlab/bin/infer_diarization.py --wav ... --out_dir ...`，输出分离时间轴（纯分离形态）。FunASR 侧是把 CAM++ 网络重写进 `funasr/models/campplus/`（含自己的 `ClusterBackend`：谱聚类 / UMAP+HDBSCAN / 余弦合并），服务于 ASR 句级标注。**即：声纹模型同一套，分离管线两套，FunASR 这套更薄（无重叠检测、无独立时间轴输出契约）。**
- 3D-Speaker 还提供 ERes2Net/ERes2NetV2 等更强声纹模型（官方表 EER 优于 CAM++）与 ONNX Runtime 推理脚本（2024.4 发布）；FunASR 管线默认只接 cam++。纯分离若走自拼，ERes2NetV2 是同生态升级项，但其权重许可需单独核模型卡（本路未核，见未核实项）。

### 4. 精度宣称与口径【官方/论文/第三方分开】

- 【官方】3D-Speaker README 的 DER 表（2026-12-25 打开 https://github.com/modelscope/3D-Speaker ）：AISHELL-4 **10.30%**、AliMeeting **19.73%**、AMI_SDM 21.76%、VoxConverse 11.75%、内部 Meeting-CN_ZH-1 18.91%、ZH-2 12.78%。同表对照：pyannote.audio 在 AISHELL-4 12.2% / AliMeeting 24.4%，DiariZen_WavLM 在 AliMeeting 17.6% / AMI 15.4%（即 3D-Speaker 在 AliMeeting、AMI 上不是最优，官方自陈）。**该表未标注 collar、未标注是否计重叠、未标注 VAD 是系统 VAD 还是 oracle、未标注人数是否已知**——口径不全，引用时必须带此保留。
- 【论文/第三方】一篇结构熵分离论文以完全相同的数字（AISHELL-4 10.30、AMI 21.76、VoxConverse 11.75）列 3D-Speaker，并标注其表为「considering overlaps and without tolerance collar」（计重叠、无 collar），且给出分解（AISHELL-4 FA 3.63 / Miss 3.53 / Conf 3.14）。这提示官方数字大概率是无 collar、计重叠口径，但这是第三方复述，不是官方声明。来源：https://linklings.s3.amazonaws.com/organizations/WCCI/wcci2026/submissions/stype114/U1gmw-ijcnn_pap4347s2.pdf （2026-12-25 检索）。
- 【论文】3D-Speaker-Toolkit 论文（ICASSP 2025，arXiv:2403.19971）：纯音频基线 DER 谱聚类 9.37%、VBx 10.31%（数据集为其多模态评测设置，摘要未在此处标明与上表同一口径），加视觉/文本多模态降至 9.01%。**多模态数字与纯音频产品无关，禁止引用 9.01% 卖纯分离。** 来源：https://arxiv.org/html/2403.19971 （2026-12-25 检索）。
- 【论文】CAM++ 本体（Interspeech 2023，arXiv:2303.00332）：7.18M 参数，VoxCeleb1-O EER 0.73%、CN-Celeb EER 6.78%（论文训练设置）；单线程 CPU RTF **0.013**、FLOPs 1.72G（CPU 型号与音频长度口径论文表注未完全给出，且这是单条 embedding 提取的 RTF，不是整条分离管线 RTF）。3D-Speaker 官方表里 CAM++ EER 为 VoxCeleb1-O 0.65% / CNCeleb 6.78% / 3D-Speaker 数据集 7.75%（20 万说话人权重）。来源：https://arxiv.org/pdf/2303.00332 （2026-12-25 检索）。
- 【第三方，不采信】某 2026 分离榜单称「FunASR（CAM++ + FSMN-VAD + 谱聚类）AISHELL-4 DER 13.3%、WebSocket 流式、Apache-2.0」——13.3% 无出处与口径、流式与许可表述均与官方不符（见上），整行弃用。来源（仅备查）：https://deepforgehub.com/speaker-diarization-models-report-2026/ 。
- **FunASR 句级标注管线本身的 DER：查不到官方数字。** 官方 README/SDK 文档无 DER、无 RTF 的分离专项基准（Benchmark 节明确说历史报告不是生产容量保证、离线吞吐≠流式延迟）。句级单标签归属必然在句内切换、重叠段丢信息，其 DER 只会比 3D-Speaker 时间轴 recipe 差，差多少未核实。

### 5. 许可原文【官方】

- FunASR 代码：MIT。README License 节原文要点：「FunASR toolkit source code in this repository: MIT License. Pretrained model weights are licensed separately. Check the license shown on each model card; when a model card links to the FunASR Model Open Source License Agreement, those terms apply.」来源：https://github.com/modelscope/FunASR 。
- CAM++ 权重：ModelScope 模型卡标 **Apache License 2.0**，仓库体积 28.86MB（2025-03-10 更新）；HF 官方镜像卡 `license: apache-2.0`。来源：https://www.modelscope.ai/models/iic/speech_campplus_sv_zh-cn_16k-common/file/view/master/requirements.txt （检索摘要含许可与体积，2026-12-25）；https://huggingface.co/funasr/campplus/blob/main/README.md 。注意【第三方】有评测指出该 ModelScope 仓库内无独立 LICENSE 文件、许可仅在元数据——商用留档时应保存模型卡快照+Apache-2.0 全文，并保留出处声明。
- FSMN-VAD 权重：HF 官方卡 `license: apache-2.0`（https://huggingface.co/funasr/fsmn-vad/blob/main/README.md ）；官方 ONNX 量化版 `iic/speech_fsmn_vad_zh-cn-16k-common-onnx` 亦标 Apache-2.0，`model_quant.onnx` 506,744 字节【第三方镜像核对的官方文件清单】https://huggingface.co/neavo/FSMN-VAD-ONNX 。
- 3D-Speaker 代码与权重：仓库 LICENSE 为 Apache-2.0，README 原文「3D-Speaker is released under the Apache License 2.0」。来源：https://github.com/modelscope/3D-Speaker 。
- ASR 权重（若全管线使用）：FunASR Model Open Source License Agreement **v1.1**（2024-11-20 修订）原文关键条：2.1「You are free to use, copy, modify, and share [FunASR Software] under the terms of this agreement.」；2.2 必须注明出处与作者信息、保留相关模型名称；第 3 节「[FunASR Software] is provided for reference and learning purposes only…」；4.2 禁止无端诋毁，违反视为自动放弃全部许可；第 6 节协议可修订、继续使用即接受；适用法律写的是占位符「[Country/Region]」。**全文无「禁止商用/非商业」字样**，但也不是标准开源许可。来源：https://github.com/modelscope/FunASR/blob/main/MODEL_LICENSE （2026-12-25 打开全文）。
  - 商用边界争议【官方 issue】：SenseVoice 仓库 issue #334 专门问第 3 节是否限制商用；维护者回复称第 3 节是免责声明、商用允许（须署名），但 issue 状态更新（2026-09-22）明说该回复「不是许可方的最终确认」，仍在等许可方/核心维护者确认。来源：https://github.com/QwenAudio/SenseVoice/issues/334 （2026-12-25 检索）。**结论：纯分离组件（Apache-2.0）无此风险；一旦捆 ASR 权重商用，法务风险等级高于 Apache/MIT，需 cat哥 自行拍板或只用分离组件。**

### 6. 部署体积/依赖与 1–2 核 Serverless 量级

- 【官方】安装路径：Python ≥3.8，先装 PyTorch + torchaudio，再 `pip install funasr`；实时服务另需 scipy、websockets。来源：https://github.com/modelscope/FunASR 及 https://www.funasr.com/en/deploy/realtime.html 。（注：较新版本说明称 torchaudio 已非硬依赖、可选 kaldi-native-fbank，但 torch 本体仍在。）
- 【官方】权重体积：CAM++ 约 28.86MB（ModelScope 仓库），FSMN-VAD 0.4M 参数（PyTorch 版文件约 1.6MB【第三方】、ONNX 量化版 0.51MB【官方文件清单经第三方镜像】）。若带 ASR：SenseVoiceSmall 234M 参数 / Paraformer-zh 220M 参数，权重数百 MB 量级，官方实时页提示整套首次下载预留数 GB。
- 【量级推断，非实测】1–2 核 Serverless 冷启与内存：
  - 官方 PyTorch 路径（哪怕只跑 VAD+CAM++）：镜像被 torch CPU 轮子主导（数百 MB 至 GB 级，取决于 CUDA 依赖是否剔除），进程 RSS 常见 0.8–2GB 量级，冷启（拉镜像+import torch+加载权重）秒级到数十秒。**这组数字本路未实测，官方亦无 Serverless 冷启基准，属推断，选型时必须自测。**
  - 自拼 ONNX 路径（FSMN-VAD 官方 ONNX + CAM++ 第三方 ONNX 导出 + numpy/scipy 聚类）：运行时可压到 onnxruntime 量级（百 MB 内），权重合计约 30MB，冷启与内存都友好得多；代价是 fbank 前端、滑窗、聚类、后处理全自维护，且 CAM++ ONNX 导出的数值一致性要自验（第三方 CoreML 转换曾出现长音频 embedding 漂移的教训【第三方】https://huggingface.co/FluidInference/campplus-coreml/blob/main/README.md ）。
  - 计算量：CAM++ 单线程 RTF 0.013【论文，口径见上】意味着 embedding 提取本身在 1 核上也远快于实时；真正的成本与风险在长录音的聚类（谱聚类特征分解 / UMAP+HDBSCAN）与 ASR（若带）。纯分离、已知人数（preset）时整条管线 RTF 应远低于 1，但**无官方整管线 RTF，此为推断**。
  - 线程注意：AutoModel `ncpu` 默认 4 且设进程级 torch 线程；聚类走 scipy/BLAS 亦会多线程。1–2 核实例必须显式限线程，否则过订阅拖慢（【第三方】内网部署博客报告过 CAM++ 自动估人数+线程过订阅导致 CPU 飙升、显式传人数后恢复，https://blog.csdn.net/qq_31429225/article/details/164431448 ，仅作运维旁证）。
- ONNX 官方支持面【官方】：`funasr-onnx` 是独立包，覆盖 Paraformer（离线/流式）、SenseVoice、FSMN-VAD（离线/在线）、标点等；**其文档未见 CAM++/说话人分离的官方 ONNX 封装**。3D-Speaker 本体有 ONNX Runtime 脚本（声纹推理）。即纯分离 ONNX 化 = 官方 VAD ONNX + 3D-Speaker/第三方 CAM++ ONNX + 自写聚类。来源：https://pypi.org/project/funasr-onnx/0.4.12/ （2026-12-25 检索）。

### 7. 内网不出网可行性【官方】

- 官方离线指引：AutoModel 接受完整本地模型目录；可重复/断网运行的做法是在联网机预下载确切快照（含 VAD/标点/说话人每个组件）、记录 model ID/revision/许可/校验和、把别名全部换成本地目录、输入换本地文件；`disable_update=True` 只跳过 FunASR 版本检查，**不是离线开关**；缓存别名仍可能触发 hub 请求（新版有 `FUNASR_MODELSCOPE_LOCAL_ONLY=1` 环境变量只用本地 ModelScope 缓存）；`trust_remote_code` 默认关、开启可能装模型自带 requirements。最后必须在实际断网环境验证。来源：https://www.funasr.com/en/docs/installation.html 与 https://www.funasr.com/en/docs/python-api.html （Reproducibility and Offline Use 节，2026-12-25 打开/检索）。
- 判定：内网部署可行且有官方路径，但「pip install 后填别名自动下载」的默认形态是出网的；商用交付要把权重快照+依赖轮子一起打包、锁版本、断网冒烟。音频不出网本身无障碍（全本地推理，无云 API 依赖）。

### 8. 商用案例

- 【官方】查不到 FunASR/3D-Speaker 说话人分离的具名商用客户名单或案例页（README 只有 Community/Use-case showcase 链接，未核实到具名企业分离部署）。
- 【第三方】有内网会议转写+说话人区分的生产部署博客（GPU 服务器、FastAPI 封装、CAM++ 标注）与内网听写工作台复盘，证明「有人在内网真用」，但均为个人/团队自述、无企业具名、无精度数据，不能当商用背书。来源：https://blog.csdn.net/qq_31429225/article/details/164431448 ；https://vksight.com/archives/copernicus-asr-compliance-workbench.html （2026-12-25 检索）。

## 硬伤

1. **纯分离不对口**：官方形态必须带 ASR 模型、输出句级单标签；只要时间轴就得白跑 ASR（成本、许可、冷启全被 ASR 主导）或自拆组件。`return_spk_res=False` 也不省 embedding 计算【官方文档】。
2. **无重叠语音处理**：每句一个 `spk`、VAD 段单归属；重叠段必然错标/漏标。3D-Speaker 本体的重叠检测是可选外挂且依赖 HF token 的第三方组件，FunASR 管线没有。
3. **短录音/短句人数估计脆弱**：embedding <20 个时自动模式直接判 1 人【官方文档】；短句 embedding 质量差、句级归属抖动是已知现象（第三方部署需自加平滑）。电话双人、短指令场景必须传 `preset_spk_num` 才稳。
4. **标签无跨录音稳定性、无声纹注册出口的产品化封装**：`spk` 是录音内匿名编号；要做已知说话人识别得自己拿 `spk_embedding_center`（可选输出）比对，阈值自定。
5. **长录音聚类路径切换**：≥2048 个 embedding 切 UMAP+HDBSCAN，引入额外重依赖与不确定性（历史上出现过 UMAP 版本兼容 bug 导致长录音 CPU 分离崩溃，官方 PR 记录在案）；谱聚类段的计算/内存随 N 增长。1 小时级录音在 1–2 核上的耗时官方无数据。
6. **精度口径不透明**：FunASR 管线无官方 DER；3D-Speaker DER 表不标 collar/重叠/VAD 口径；AliMeeting 19.73%、AMI 21.76% 说明远场会议/重叠多场景就是 20% 量级，别拿 AISHELL-4 的 10.30% 代表所有中文场景。
7. **运行时重**：PyTorch 依赖与 Serverless 冷启/内存的矛盾是主要工程成本；ONNX 自拼能解，但脱离官方封装、数值与聚类逻辑自担。
8. **许可分层易踩坑**：代码 MIT ≠ 权重 MIT；第三方榜单把 FunASR 写成 Apache-2.0 是错的。纯分离组件 Apache-2.0 干净，捆 ASR 权重即进入 Model License v1.1 的灰区（署名义务+「仅供参考和学习」措辞+可修订条款+商用确认未落槌）。

## 未核实项

- FunASR 句级标注管线在任何公开集上的 DER（官方查不到；第三方 13.3% 无口径，已弃用）。
- 3D-Speaker DER 表的正式口径：collar、重叠计分、VAD 来源、人数已知/估计、所用声纹模型（CAM++ 还是 ERes2NetV2）——官方表未标，第三方复述为无 collar 计重叠，未获官方确认。
- 1–2 核 Serverless 上的冷启时间、RSS 内存、整管线 RTF（纯分离与带 ASR 两种形态）——本路未跑模型，文中为量级推断，需实测。
- WebSocket 服务在当前版本是否在任何模式下回传说话人字段（官方实时页清单无 CAM++，版本说明有相反说法）——需查对应版本源码/协议文档定谳。
- ERes2NetV2 等升级声纹权重的模型卡许可与体积（同生态但未逐一核）。
- CAM++ ONNX 第三方导出的数值一致性与长音频稳定性（未验）。
- 官方具名商用案例（查不到）。
- `preset_spk_num` 已知人数时 FunASR 管线的 DER 改善幅度（无官方数据；第三方经验为传人数更稳、更快）。
