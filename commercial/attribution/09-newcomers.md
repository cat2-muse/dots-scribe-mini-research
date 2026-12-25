# 09 新秀扫漏：2025–2026 新发布纯说话人分离模型 + 社区转换件许可继承

> 路线：署名即可商用深研第 09 路。cat哥愿意页脚署名；背景 `commercial/01-18` 已覆盖主流候选，本路只扫漏，不重做选型。
> 纯桌面核查，未跑模型、未下权重。全部 URL 于 **2026-12-25** 访问/检索。
> 证据分级：**A**=官方仓库/模型卡/许可原文；**B**=第三方转换仓/实测/转述（注明）；**C**=检索未见（查不到，不等于不存在）。
> 代码许可与权重许可**分开**；DER 一律标口径，口径不同不排名；查不到写查不到。
> 本文是工程层面的原文直读，**不是法务意见**。

---

## 0. 结论先行

1. **2025–2026 没有出现新的、许可干净、中文证据齐全的纯分离权重家族**能改写 01–18 的排名。真新秀只有三类：(a) 旧权重的新管线/新运行时（Senko、speakrs、FinDIT dia、FluidAudio、SpeakerKit——权重还是 pyannote community-1 / segmentation-3.0 / CAM++ / WeSpeaker）；(b) 非纯分离的邻近模型（Trelis 分离轨、Granite SA-ASR、Gemma4 微调、ReDimNet2+ 声纹）；(c) 许可出局的新秀（DiariZen v2/MLC 仍 CC BY-NC、Reverb 非商用、LS-EEND 许可不明）。
2. **对 cat哥唯一有增量价值的新件**：Senko（2025-09，MIT 代码 + CAM++ 中英 embedding，AISHELL-4 DER 13.3% 自报、口径未声明）和 speakrs/FinDIT 的 Rust ONNX community-1 等价管线（VoxConverse dev DER 约 7.0–7.1%，collar 口径查不到）。两者都是「新瓶旧酒」：许可义务 = 上游权重义务，页脚署名按 attribution/01、02、05、06 路履行即可，不产生新义务、也不消除旧义务。
3. **转换不洗许可**：ONNX/GGUF/CoreML/量化/镜像只是复制或改编，转换者只能给自己的脚本与图改动授权，无权把上游 NC 改成 Apache、把 CC BY 改成 MIT、把 NVIDIA 协议改成 CC BY。依据原文见 §3。社区转换件分三档：可放心用（继承标注完整）、可用但须纠正标注（42ailab、FinDIT 的 WeSpeaker 件、DimQ1）、洗白陷阱（DiariZen/Reverb/LS-EEND/Sortformer v1 的任何「Apache/MIT」标记者、Modelers.cn 的 `other` 件）。
4. **中文证据**：新秀里中文最实的是 Senko（embedding 中英训练 + AISHELL-4 自报 DER）与 Trelis（普通话在 9 语内、内部集 WER，非 DER）；ReDimNet2+ 训练含 CN-Celeb/KeSpeech/3D-Speaker 但无中文 EER/DER 公布；其余新秀中文 DER 全部查不到。

---

## 1. 真新秀逐个核（2025–2026，CC BY / Apache / MIT）

### 1.1 Senko（narcotic-sh，2025-09-02 建仓）——新管线，旧权重，中文最实

- 形态【A】：纯分离管线（VAD → fbank → CAM++ embedding → 谱聚类/UMAP+HDBSCAN），是 3D-Speaker 分离管线的优化改版；VAD 换成 pyannote segmentation-3.0 或 Silero VAD；Linux 走 PyTorch，Mac 走 CoreML（CAM++ CoreML 自研转换，segmentation-3.0 转换件取自 FluidAudio）。https://github.com/narcotic-sh/senko
- 许可【A/B】：代码 MIT（仓库 License 字段 + LICENSE 文件，另有 THIRD_PARTY_LICENSES 文件）；权重不在 Senko 名下——CAM++ 为 3D-Speaker/ModelScope 的 Apache-2.0 件（见 attribution/05、06 路），segmentation-3.0 为 MIT（© CNRS），Silero VAD 为 MIT。**代码 MIT 不覆盖权重**，商用义务 = CAM++ 的 Apache-2.0 附文 + segmentation/Silero 的 MIT 声明保留。
- 体积【B】：PyPI wheel/sdist 约 81.0 MB（0.2.0，2026-10-09，含打包模型资产）。https://pypi.org/project/senko/0.2.0/
- 中文证据【A】：README 明示 embedding 在英+普通话混合上训练、「likely work best on English and Mandarin Chinese」；自报 DER：VoxConverse 13.5%、**AISHELL-4 13.3%**、AMI-IHM 26.5%——**collar/overlap/人数先验口径 README 未声明**，明细在 evaluation 目录，本路未逐项核，禁止与 community-1 的无 collar 全自动数字（AISHELL-4 11.7%，06 路）直接排名。
- 硬伤【A】：**不支持重叠说话人输出**（README FAQ 明示当前输出无 overlapping segments，segmentation-3.0 只当 VAD 用，重叠支持是 planned feature）；CPU 速度只有 Ryzen 9 9950X 全核 1 小时/42 秒，1–2 核 Serverless 数字查不到。
- 判定：**可商用（署名+附文按上游）**，是 01–18 之外唯一值得进候选池的新管线；但重叠缺失 + DER 口径未声明，定位是 sherpa/3D-Speaker 路线的工程平替，不是精度升级。

### 1.2 speakrs（avencera，2026-03-07 建仓）+ 42ailab ONNX 包——community-1 的 Rust/ONNX 等价实现

- 形态【A/B】：Rust 实现 pyannote community-1 式全管线（segmentation + powerset 解码 + embedding + PLDA + VBx），原生 CPU/CUDA/CoreML/ONNX Runtime，无 Python；模型首用时从 HF 下载。https://docs.rs/speakrs/latest/speakrs/
- 许可【A/B】：代码 Apache-2.0。权重是混合件：segmentation-3.0 MIT、WeSpeaker ResNet34-LM 经 pyannote 包装为 CC BY 4.0、PLDA/VBx 参数源自 community-1 为 CC BY 4.0——此拆分以 avanevis 镜像仓的逐件声明为准【B】https://huggingface.co/avanevis/speakrs-models 。**42ailab 的 ONNX 包把 PLDA 六件标成「speakrs pipeline · Apache-2.0」、WeSpeaker 件标 Apache-2.0，与上游 CC BY 冲突，属标注错误（见 §4.2）**；其卡面同时写「Each file is governed by its original license」，自相矛盾时以原始许可为准。https://huggingface.co/42ailab/Speaker-Diarization-Models （ModelScope 同名镜像：https://modelscope.cn/models/42ailab/Speaker-Diarization-Models ）
- 体积【B】：segmentation ONNX 约 6 MB + WeSpeaker ONNX 约 25–26 MB + PLDA 小文件，合计约 32 MB 量级（以 FinDIT 同源件清单为据，见 1.3）。
- 中文证据【B】：42ailab 自验仅「中文双人 5 分钟真实录音正确分出 2 人」一例，无中文 DER；DER 数字引 speakrs 的 VoxConverse dev 约 7.0–7.1%（CoreML），**collar 口径查不到**，且 42ailab 自认该数字非 pyannote 官方、非自测。纯 CPU 约 1.9× 实时、内存约 1.2 GB（M3 Max 上自测【B】）——对 1–2 核 Serverless 不友好，须自测。
- 判定：**权重可商用（CC BY 署名 + MIT/Apache 附文）**，价值在无 Python 运行时；但下载 42ailab 包时**不要照抄它的许可表**，PLDA 与 WeSpeaker 件按 CC BY 4.0 署名。

### 1.3 FinDIT dia / diarization crate + dia-models（2026）——逐件许可表最规范的转换包

- 形态【A】：Rust crate 内嵌 segmentation-3.0 ONNX（约 6 MB）与 PLDA 权重，WeSpeaker ResNet34-LM ONNX（约 25.5 MB）外置下载；目标 community-1 等价。https://huggingface.co/FinDIT-Studio/dia-models ；https://docs.rs/diarization/latest/diarization/
- 许可【A】：代码 MIT OR Apache-2.0；权重逐件：segmentation MIT、PLDA 全部 CC-BY-4.0（附 BUT Speech@FIT 署名句）、WeSpeaker 件标 Apache-2.0 并注明源头是 WeSpeaker 项目 + `onnx-community/wespeaker_resnet34_lm` 导出。卡面明示「this is a redistribution, not new model training」「The licenses below MUST be preserved」。
- 争议点【推断】：WeSpeaker 原项目权重 Apache-2.0 与 pyannote 包装件 `pyannote/wespeaker-voxceleb-resnet34-LM` 的 CC BY 4.0 是**同一权重、两个分发渠道、两套声明**。FinDIT 声称源头走 onnx-community 导出而非 pyannote 仓，若属实则 Apache 标注可成立；但本路无法核到 onnx-community 那件的原始出处链，**从严按 CC BY 署名履行**（署名成本为零，见 §4.2）。
- 中文/DER：中文证据查不到；DER 仅提及三人 fixture 上 PLDA 符号问题曾致 38% DER 偏差（工程事故记录，非基准）。
- 判定：**可商用**，是社区转换包里许可工程做得最好的样本之一；中文与精度证据缺位，不单独构成选型理由。

### 1.4 FluidAudio（FluidInference，2025–2026）与 Argmax SpeakerKit——Apple CoreML 转换链

- FluidAudio【A】：Swift SDK，代码 Apache-2.0；分离含 community-1 离线管线、LS-EEND 流式、Sortformer、Nemotron-3 四档，权重全部为上游转换件。https://github.com/FluidInference/FluidAudio
- 其 community-1 CoreML 仓的 NOTICE 是转换件合规范本【A】：逐件列明 CC-BY-4.0 覆盖范围、PLDA 源自 BUT Speech@FIT 且权利人明示 CC-BY-4.0 含商用、legacy 件（segmentation-3.0 MIT / wespeaker CC BY 4.0）分开声明、要求署名 pyannote+WeSpeaker+BUT+Fluid 并注明 CoreML 修改。https://huggingface.co/FluidInference/speaker-diarization-coreml/blob/main/NOTICE.md
- 陷阱【A，09 路已实证】：FluidAudio 的 Sortformer **v2.1** CoreML 转换仓曾误标 CC BY 4.0，实际随上游 NVIDIA Open Model License；LS-EEND 件的「MIT」说法源于第三方转述，上游西湖大学仓库无 LICENSE 原文（13 路），**FluidAudio 打包不改变这两件的许可状态**。
- SpeakerKit（Argmax）【A/B】：Swift 框架 MIT，模型为 community-1 CoreML 约 33 MB，卡面明示「The models SpeakerKit is built on have CC BY 4 license」；Pro 档 Sortformer v2.1 为付费 SDK + NVIDIA 协议。https://huggingface.co/argmaxinc/speakerkit-coreml
- 中文/DER：两家均无中文 DER 公布【C】；精度继承 community-1（06 路口径）。
- 判定：**Apple 平台可商用（CC BY 署名）**；与 cat哥的 x86 Serverless 无关，仅作转换合规样本与许可误标警示。

### 1.5 ReDimNet2+（lab260，2026-09）——声纹 embedding 新秀，不是分离器

- 形态【A】：ReDimNet2-B6 骨干的说话人验证/embedding 模型，12.3M 参数，192 维输出；七语料多域训练（VoxBlink2/VoxCeleb2/3D-Speaker/CN-Celeb+CN-Celeb2/TidyVoice/KeSpeech，63,934 说话人约 8,675 小时），主打编解码/噪声/混响鲁棒。权重 https://huggingface.co/lab260/redimnet2-plus ，论文 arXiv:2609.37014（2026-09-29）。
- 许可【B】：权重 Apache-2.0（多家转换仓一致转述上游卡面；上游卡原文许可节本路经转换仓核到，未直达原卡全文，记 B 级）；骨干 ReDimNet2 代码 MIT。训练数据各有条款（CN-Celeb 等），转换仓已提示「Training data has its own terms; check them for your use」——数据权利链问题与 attribution/03 路同类，署名治不了。
- 体积【B】：ONNX FP32 49 MB、GGUF F32 54.3 MB、社区 int8 ONNX 约 23.9 MB。
- 中文证据【A/B】：训练含中文语料（CN-Celeb 多体裁中文网络语音、KeSpeech 普通话及子方言、3D-Speaker 方言变化），但公布指标只有 VoxCeleb1 EER（随机 4 秒窗、余弦打分：O 0.351%/E 0.523%/H 1.055%，作者自报口径）；**中文 EER 与任何 DER 查不到**。
- 判定：**可商用（Apache 附文）**，是 CAM++/WeSpeaker embedding 的潜在平替候选；无中文指标、无分离管线证据，进生产前须自测中文聚类效果。注意 DimQ1 的 int8 转换件 HF 元数据标 MIT、卡面自注上游 Apache——**以 Apache 为准**（§4.2）。

### 1.6 Trelis Speaker Separation 1（2026-12-14）——分离轨，不是说话人日志

- 形态【A】：48 kHz 多说话人**音轨分离**（输出每人一条干净音轨），不是时间轴日志；管线依赖 Nemotron-3-Diarization 做零提示分离条件，编码器基于 facebook/w2v-bert-2.0，解码器为 VoxCPM2 AudioVAE V2。https://huggingface.co/Trelis/speaker-separation-1
- 许可【A】：自有权重 Apache-2.0；w2v-bert-2.0 MIT、VoxCPM2 Apache-2.0；卡面把 Nemotron-3 写成「NVIDIA Open Model License」，**实际为 OpenMDW-1.1**（04 路已核），属卡面小误标，不影响其自有权重，但照抄会写错页脚。
- 体积：原仓 safetensors 体积卡面查不到【C】；社区 LiteRT 转换件分离器 int8 约 957 MB + 分离日志件 398 MB【B】，量级远超纯分离件。
- 中文证据【A】：9 语含普通话；内部留出集普通话 studio WER 7.3%（分离后转写口径，非 DER），全部基准为 Trelis 内部集、零提示条件，无公开 DER。
- 判定：许可干净但**不对题**（cat哥要纯分离时间轴）；且 CPU 证据为旧 Xeon 上 12.4 秒音频约 37–38 秒（LiteRT 转换件【B】），Serverless 不可行。仅登记，不推荐。

### 1.7 Granite Speech 4.1 2B Plus（IBM，2026-04-28 发布、2026-10 更新）——SA-ASR，非纯分离

- 形态【A】：2B 语音 LLM，prompt 触发 speaker-attributed ASR（`[Speaker N]:` 标签）+ 词级时间戳；语言 en/fr/de/es/pt，**无中文**。https://github.com/ibm-granite/granite-speech-models
- 许可【A】：权重 Apache-2.0（卡面「License: Apache 2.0」）。
- 体积【B】：GGUF BF16 4.23 GB / Q8_0 2.35 GB / Q4_K_M 约 1.49 GB（社区转换仓）。
- 指标【A/B】：2026-10 更新版 WDER 4.10%、cpWER 28.48%（IBM 自报，数据集与分段口径卡面摘要查不到；旧版卡面注 WDER 为 2–5 分钟片段平均）。中文证据：无（语言表不含中文）。
- 判定：许可干净、形态不对题（文本税同 dots/MOSS，14 路逻辑适用）+ 无中文，**排除**。其 GGUF 转换仓「Inherited from the base model: Apache-2.0」是正确继承标注样本。

### 1.8 Gemma4 分离微调（vasanth009 等，2026-12）与 DiarizationLM-Gemma-4-E4B-v1（Google，2026-10）

- 形态【B】：前者是社区把 google/gemma-4-E2B/E4B-it 微调成单遍 ASR+分离的生成式模型（2.3B/4.5B 有效参数）；后者是 ASR+分离结果的文本后处理器（修正轮次边界），**两者都不是纯分离器**，且体积 GB 级、CPU 证据查不到。
- 许可【A/B】：Gemma 4 全系已转 plain Apache-2.0（卡面 `license: apache-2.0`，旧 Gemma Terms 附录不含 Gemma 4），故微调件标 Apache-2.0 在许可链上成立——这与 Gemma 3 及以前的自定义条款形成对照，**按 checkpoint 逐个看、不能按家族猜**。https://huggingface.co/vasanth009/gemma4-e4b-diar-v26-halo-candidate
- 中文/DER：中文证据查不到；DER 仅微调者自报的合成/会议集数字，口径不可复核【B】。
- 判定：许可无雷、形态与体量出局，仅登记。

### 1.9 许可出局的新秀（扫漏确认，勿因「新」而误入）

| 模型 | 发布 | 代码 | 权重许可原文 | 中文证据 | 判定 |
|---|---|---|---|---|---|
| DiariZen v2 / MLC（BUT Speech@FIT） | 2025 | MIT | **CC BY-NC 4.0**，卡面明示因训练集含 research-only/非商用集「the released weights cannot be used commercially」https://huggingface.co/BUT-FIT/diarizen-wavlm-large-s80-md/blob/main/README.md | 强：AISHELL-4 9.8%、AliMeeting 12.5%（collar=0，13 路） | **禁商用**；其 CoreML 转换件正确保留 NC（§4.1），任何标 Apache/MIT 的 DiariZen 件都是洗白 |
| Reverb diarization v1/v2（Rev） | 2024-10（论文 2025-02） | Apache-2.0，仓库明示「license applies only to the code not the models」https://github.com/revdotcom/reverb | **非商用**：「These models are accessible under a non-commercial license」https://www.rev.com/blog/introducing-reverb-open-source-asr-diarization | 无（英文 26k 小时训练，WDER 口径） | **禁商用**；sherpa 货架同名件已在 attribution/05 登记 |
| LS-EEND（西湖大学）+ FluidAudio/aoiandroid 转换件 | 2024 论文，2025–26 转换件 | 上游无 LICENSE 原文（13 路） | 不明 + LDC 数据传导 | 无 | **许可不明即出局**；转换件标 MIT 是转述，不能作依据 |

### 1.10 假新秀排除表（有分离字样、无可商用纯分离权重）

- **Voxtral Transcribe 2 / Voxtral 3（Mistral，2026-02 / 2026-10）**：带 diarization 的 Mini Transcribe V2 仅 API；开源权重件 Realtime 明示与 diarization 不兼容【B】。中文在 13 语表内但拿不到权重，排除。
- **FireRedASR2S（小红书，2026-02）**：ASR+VAD+LID+标点四模块，**无说话人分离模块**【A】，排除。
- **Cohere Transcribe / Transcribe 2（2026）**：Apache-2.0 但无 speaker labels，卡面建议外挂分离模型【B】，排除。
- **ModelScope/Modelers.cn 新上架件**：2026-09 上架的 Alibaba-NLP CAM++ 分离/声纹件卡面许可为 `other`/未声明、无基准无代码【B】——是旧 3D-Speaker 件的 Ascend 生态搬运，**许可字段不可作商用依据**，要用回 ModelScope 原卡（attribution/05、06 路）。本路在 ModelScope 未检索到 2025–2026 新发布的、许可干净的中文纯分离权重【C】。

---

## 2. 新秀总表（与 01–18 排名的关系）

| 新秀 | 纯分离 | 代码 / 权重许可 | 体积 | 中文证据 | DER（口径） | 对排名影响 |
|---|---|---|---|---|---|---|
| Senko | 是（无重叠输出） | MIT / Apache+MIT 混合 | wheel 约 81 MB | 中英训练 + AISHELL-4 自报 | 13.3% AISHELL-4（口径未声明） | 候选池新增工程平替 |
| speakrs / 42ailab 包 | 是 | Apache / MIT+CC BY 混合 | 约 32 MB | 双人一例，无 DER | 约 7.1% VoxConverse dev（collar 查不到） | 无 Python 路线可选 |
| FinDIT dia | 是 | MIT∨Apache / MIT+Apache+CC BY | 约 32 MB | 查不到 | 查不到 | 同上，许可表最规范 |
| FluidAudio / SpeakerKit | 是（Apple） | Apache·MIT / CC BY 为主 | 约 33 MB | 查不到 | 继承 community-1 | 与 Serverless 无关 |
| ReDimNet2+ | 否（embedding） | MIT 骨干 / Apache 权重 | 49 MB FP32 ONNX | 训练含中文，无中文指标 | 无（EER 口径） | embedding 平替待自测 |
| Trelis Separation 1 | 否（分离轨） | Apache / Apache+MIT+OpenMDW | GB 级 | 普通话内部 WER 7.3% | 无 DER | 不对题 |
| Granite 4.1 2B Plus | 否（SA-ASR） | — / Apache | Q8 GGUF 2.35 GB | 无中文 | WDER 4.10%（口径查不到） | 不对题 |
| Gemma4 微调 / DiarizationLM | 否（生成/后处理） | — / Apache | GB 级 | 查不到 | 自报不可复核 | 不对题 |
| DiariZen v2 / Reverb / LS-EEND | 是 | MIT·Apache·不明 / **NC·NC·不明** | — | DiariZen 强、余无 | 见 13 路 | 禁商用/出局 |

---

## 3. 转换不洗许可：依据原文

### 3.1 转换在许可文本里是什么

- **CC BY / BY-NC 4.0**：§1(a) 定义 Adapted Material 为基于 Licensed Material「translated, altered, arranged, transformed, or otherwise modified」的材料——格式转换、量化、图改写落入此定义【推断】；§2(a)(1) 授权是「non-sublicensable」且每个接收者直接从原许可方获得授权（§2(a)(5)(A)），转换者无权转授或改授；§2(a)(5)(B) 明文禁止对下游施加额外或不同条款限制其行使原许可权利；§3(a) 要求 Share 时保留署名五要素并**注明修改**。CC BY-NC 另在 §2(a)(1) 把授权限定为「for NonCommercial purposes only」——转换件标 Apache 不能把 NC 件变成可商用。原文：https://creativecommons.org/licenses/by/4.0/legalcode.en （2026-12-25 访问；BY-NC 条款结构同构，NC 限定见 §2(a)(1)）。
- **Apache-2.0**：§4 允许再分发 Work 或 Derivative Works，但条件是 (a) 给接收者一份本许可、(b) 修改文件带显著变更声明、(c) 保留版权/专利/商标/署名通知、(d) 保留 NOTICE 内容；末段允许给**自己的修改**加不同条款，「provided Your use, reproduction, and distribution of the Work otherwise complies with the conditions stated in this License」——即只能叠加、不能剥除上游条件。原文：https://opensource.org/license/Apache-2.0 （2026-12-25 访问）。
- **MIT**：授权以「copyright notice and this permission notice shall be included in all copies or substantial portions」为条件，转换件删声明即违约（attribution/01 §5）。
- **OpenMDW-1.1 / NVIDIA Open Model License**：分发 Model Materials/Model 时须保留协议副本与来源通知（attribution/01 §7、§8）；转换仓把 v2.1 标 CC BY 不改变协议适用。
- 边界说明【推断】：权重本身的版权可保护性各法域无定论，但 gated 下载条件、模型卡条款与上述许可文本构成的分发条件链在工程实践中按「随权重走」处理；DiariZen 官方因训练数据传导主动给权重定 NC、Rev 明示代码许可不覆盖模型，都是权利人按此口径行事的实证。本路从严：**许可看源头 checkpoint，不看转换仓元数据**。

### 3.2 元数据为什么不可信（量化证据）

2026-10 的 HF 全站审计【B】：242,170 个模型继承受限条款，其中 48,975 个卡面却标 apache-2.0/MIT 等宽松许可，30 天下载量 588 万次；54% 源于工具模板默认写 `license: apache-2.0`。结论：HF `license:` 字段是上传者自填声明，不是权利证明；`base_model` 谱系 + 上游卡原文才是核查对象。

---

## 4. 社区转换件三档清单

### 4.1 可放心用（继承标注完整，照其 NOTICE 署名即可）

| 转换件 | 上游 → 标注 | 规范之处 |
|---|---|---|
| FredrikKarlssonSpeech/pyannote-speaker-diarization-onnx | community-1 → CC-BY-4.0「inherited from the base model」https://huggingface.co/FredrikKarlssonSpeech/pyannote-speaker-diarization-onnx | 一句话说清继承 |
| OpenVoiceOS-Model-Exports/sortformer-onnx | Sortformer v2 → CC-BY-4.0「the same licence as the source model. This repo changes only the file format」https://huggingface.co/OpenVoiceOS-Model-Exports/sortformer-onnx | 钉上游 revision + 一致性校验 |
| handy-computer Sortformer v2.1 GGUF | v2.1 → NVIDIA Open Model License「Inherited from the base model」+ 仓内 LICENSE/NOTICE https://huggingface.co/handy-computer/diar_streaming_sortformer_4spk-v2.1-gguf/blob/main/README.md | 与误标 CC BY 的件形成对照 |
| ghostwriter-app/moss-transcribe-diarize-gguf | MOSS → Apache-2.0「Inherited from the base model」https://huggingface.co/ghostwriter-app/moss-transcribe-diarize-gguf | 钉上游 commit |
| trishtan/nemotron-3-diarization-onnx | Nemotron-3 → OpenMDW-1.1，仓内 LICENSE 全文 + NOTICE，驱动代码 Apache 单独声明 https://huggingface.co/trishtan/nemotron-3-diarization-onnx | 代码/权重分开标 |
| sakasegawa Nemotron-3 GGUF（speech.cpp） | Nemotron-3 → OpenMDW-1.1，附 LICENSE.OpenMDW-1.1 与源文件 SHA https://huggingface.co/sakasegawa/Nemotron-3-Diarization-GGUF | 来源链可复核 |
| chrissmartin/redimnet2-plus-onnx | ReDimNet2+ → Apache-2.0「distributed under the same licence」，并提示训练数据条款 https://huggingface.co/chrissmartin/redimnet2-plus-onnx | 数值一致性 + 数据 caveat |
| FluidInference community-1 CoreML NOTICE | community-1 → CC-BY-4.0 逐件范围 + legacy 件分开 https://huggingface.co/FluidInference/speaker-diarization-coreml/blob/main/NOTICE.md | 混合许可仓范本 |
| aufklarer/Pyannote-Community-1-CoreML | community-1 → cc-by-4.0，钉上游 revision https://huggingface.co/aufklarer/Pyannote-Community-1-CoreML/blob/main/README.md | — |
| nikioth DiariZen CoreML | DiariZen v2 → **CC BY-NC 4.0 保留**，gated + 明示禁商用 https://huggingface.co/nikioth/diarizen-wavlm-large-s80-md-v2-coreml | NC 件的正确转换样本（仍不可商用） |
| no1s-aip-hf/speaker-diarization-onnx | segmentation-3.0 MIT + CAM++ Apache 逐件标源 https://huggingface.co/no1s-aip-hf/speaker-diarization-onnx | 镜像件逐件声明 |
| En3a CAM++ ONNX | ModelScope CAM++ → Apache-2.0，钉上游 commit + 权重 SHA256 + 导出工具链 https://huggingface.co/En3a/meeting-copilot-diar-campplus | 出处链最完整 |

### 4.2 可用但须纠正标注（权重本身干净，卡面写错/写漏）

- **42ailab/Speaker-Diarization-Models**：PLDA 六件标 Apache-2.0 应为 **CC BY 4.0**（源自 community-1/BUT）；WeSpeaker 件标 Apache-2.0 与 pyannote 包装渠道的 CC BY 4.0 冲突。处置：按 CC BY 署名 pyannote/WeSpeaker/BUT 并注明 ONNX 转换，商用无碍；照抄其许可表进页脚则署名对象错误。
- **FinDIT dia-models 的 WeSpeaker 件**：标 Apache-2.0 且给出 onnx-community 出处链，可能成立但本路未闭环核实；从严补 CC BY 式署名（成本为零）。
- **DimQ1/redimnet2-plus-onnx**：HF 元数据标 MIT，卡面自注上游权重 Apache-2.0。处置：按 Apache-2.0 附文，MIT 标签只可能覆盖转换者自己的脚本。https://huggingface.co/DimQ1/redimnet2-plus-onnx
- **Trelis 卡面**把 Nemotron-3 许可写成 NVIDIA Open Model License，应为 OpenMDW-1.1（见 1.6）。
- **FluidAudio Sortformer v2.1 CoreML 误标 CC BY**（09 路实证）：按 NVIDIA Open Model License 处置，勿因 FluidAudio 代码 Apache 而连带误判权重。

### 4.3 洗白陷阱（标宽松许可但上游受限，一律按上游处置）

1. **DiariZen 的任何 Apache/MIT 标记者**：上游权重 CC BY-NC 4.0 明文禁商用，转换/量化/剪枝不改变。
2. **Reverb 分离件**：代码 Apache、权重非商用；出现在 sherpa 同货架、ONNX 包里都仍禁商用（attribution/05）。
3. **Sortformer v1 件**：上游 CC BY-NC 4.0；v2 是 CC BY 4.0、v2.1 是 NVIDIA 协议——三版三许可，转换仓互相抄错已多例（09 路），**只认 checkpoint 全名 + 上游卡**。
4. **LS-EEND 标 MIT 者**：上游无许可原文，转述不构成授权。
5. **WeSpeaker 中文权重 / 3D-Speaker 货架 NC 件**：与干净件同目录同接口，选错件即踩雷（attribution/05 §4）。
6. **Modelers.cn 等搬运站 `license: other` 件**：无条款文本即无授权依据，回原站核。
7. **工具模板默认 Apache 件**：§3.2 的 48,975 个误标模型证明，`license: apache-2.0` + 无 base_model 谱系 + 无 LICENSE 文件者，一律先按未授权处理。

### 4.4 cat哥用转换件的放行检查单（五步）

1. 认 checkpoint 全名与上游仓，读上游卡许可节原文（不读转换仓元数据）。
2. 代码与权重分开：转换脚本/运行时许可 ≠ 权重许可。
3. 混合包逐件拆（segmentation / embedding / PLDA 常是三套许可）。
4. 页脚署名按**上游**权利人写，注明「已转换为 ONNX/GGUF」等修改（CC BY §3(a)(1)(B)、Apache §4(b)）。
5. 分发形态触发附文时（私有化包/镜像/App），许可全文随包走，页脚只作补充（attribution/01）。

---

## 5. 未核实项（查不到清单）

1. Senko evaluation 目录的 DER 口径明细（collar/overlap/人数先验）与 1–2 核 CPU 速度——README 未声明，本路未逐项核。
2. speakrs VoxConverse dev DER 约 7.0% 的 collar 口径与评测脚本版本；42ailab 包内 PLDA 文件与 community-1 原件的逐字节对应关系。
3. FinDIT WeSpeaker 件的 onnx-community 出处链是否真绕开 pyannote 包装渠道（决定 Apache vs CC BY）。
4. ReDimNet2+ 上游卡许可节原文直达核对（本路经转换仓 B 级核到 Apache-2.0）；其中文 EER/DER 公布值。
5. Trelis 原仓 safetensors 总体积与 CPU RTF 官方数字。
6. Granite 4.1 2B Plus 更新版 WDER/cpWER 的数据集与分段口径。
7. ModelScope 站内 2025–2026 是否有未被检索到的新中文纯分离权重（本路检索未见，记 C 级）。

## 6. 一句话给汇总

新秀扫漏结论：**没有新权重家族改写排名**；Senko 与 speakrs/FinDIT 的 Rust/ONNX community-1 管线是仅有的工程增量，许可义务全部继承上游、页脚署名照旧履行；转换件放心用的前提是继承标注完整（§4.1），42ailab/DimQ1 类须纠正标注后用，DiariZen/Reverb/Sortformer v1/LS-EEND 的宽松标记者是洗白陷阱——**转换不洗许可，认源头不认元数据**。
