# 11 SpeechBrain 及其他开源拼装方案（纯说话人分离扫尾）

> 日期：2026-12-25。约束：cat哥，Serverless 约 1–2 核、无 GPU、中文为主、商用硬门槛。
> 范围：只看纯分离拼装（VAD/分割 + embedding + 聚类）；ASR+diarization 一体模型不在本路（14 路），WhisperX/whisper-diarization 只拆其分离部分判定。
> 证据分级：**A**=官方仓库/模型卡/LICENSE 原文；**B**=论文/第三方复现/再分发清单；**C**=竞品博客、目录站、项目自报 benchmark（有利益相关或口径未公开，只作线索）。
> 本路未跑模型、未下权重；所有 DER/EER 均为文献口径，跨口径不可直接比。

## 结论先行

**本路没有任何一个「拿来即用」的整套方案值得进短名单与 3D-Speaker / Nemotron-3 / pyannote 并列。** 值得留的只有两个**组件级**候选，且都要自己拼装、自己测中文 DER：

1. **WeSpeaker（中文 embedding 组件）——条件保留。** Apache-2.0、ONNX 约 25 MB 级、有 `load_model('chinese')` 与 CNCeleb recipe，是本路唯一中文导向的 embedding 来源；但它本质是 embedding 工具包，分离管线（VAD+滑窗+聚类）要自建，且预训练权重许可「随数据集」一说未在官方原文核实（见未核实项），商用前必须逐权重核。
2. **ReDimNet / ReDimNet2（小体积 embedding 组件）——观察保留。** MIT、1–15M 参数档位齐全、有含 CN-Celeb 的多语权重线索，体积/算力最贴 1–2 核 Serverless；但同样只有 embedding、无分离管线、无中文 DER，权重许可原文（代码 MIT ≠ 权重 MIT）未核实。

其余全部出局，理由一句话版：

- **SpeechBrain ECAPA-TDNN+谱聚类 recipe：出局（作整套方案），embedding 可作备选组件。** 许可干净（代码+权重均 Apache-2.0，A 级），但它是研究 recipe 不是预训练管线，旗舰 DER 是 oracle VAD + 0.25s collar + 忽略重叠的口径，与全自动 DER 差一个数量级；权重只在 VoxCeleb（英文为主）训练，模型卡自标 `language: en`，中文零官方数据。拼装成本与中文风险都高于直接用 3D-Speaker/pyannote。
- **Resemblyzer：出局。** Apache-2.0 但只有 256 维 GE2E d-vector、无分离管线、2023 年后无维护、英文向、精度代际落后 ECAPA/CAM++ 一代以上。
- **simple_diarizer：出局（许可一票否决）。** 代码 GPL-3.0，商用闭源服务直接踩 copyleft；且本质是 SpeechBrain+Silero 的薄封装，2024 年后基本停更。它的拼装思路可以借鉴，代码不能抄。
- **WhisperX 分离部分：不独立成候选。** 它没有自己的分离模型，分离就是 pyannote（当前默认 community-1，CC-BY-4.0 且 HF gated）；WhisperX 代码 BSD-2 干净、维护活跃，但纯分离场景下等于绕一圈用 pyannote，还拖着 Whisper/对齐的依赖与 torch 版本钉。判定归 pyannote 路，本路不重复计。
- **whisper-diarization 分离部分：出局。** 分离靠 NeMo MarbleNet+TitaNet（旧 NeMo 管线），重依赖、GPU 向、重叠不支持，纯分离无增量价值。
- **diart：出局（除非要流式）。** MIT 代码，但底层仍是 pyannote 分割+embedding，增量聚类为在线低延迟设计，离线纯分离精度不如离线管线；维护状态证据冲突（见下）。
- **VBx / SpectralCluster / Kaldi x-vector+PLDA：出局作整套，VBx 聚类算法可作组件参考。** 都是聚类/后端组件或上一代 recipe，无中文预训练整套管线；VBx 本身 Apache-2.0 且已被 pyannote community-1 吸收，自建时可借算法。
- **LinTO-diarization：出局（许可）。** AGPL-3.0，网络服务场景 copyleft 触发最强，商用硬门槛下直接排除；其引擎也是 pyannote/simple_diarizer 的再封装，无自有模型。
- **notch-up/diarize（新项目）：暂不进短名单，列观察。** Apache-2.0、CPU/ONNX 拼装（Silero+WeSpeaker ResNet34-LM+谱聚类）形态很贴 Serverless，但 2026-02 才建仓、24 commits、自报 VoxConverse DER ~4.8% 与 pyannote 同集 ~11.2% 差距大到必须怀疑口径（collar/加权/调参集），无中文数据。它的价值是证明「WeSpeaker ONNX 拼装」路线可行，不是直接采用。

## 逐项判定表

| 项目 | 许可（代码/权重） | 体积/算力 | 中文 | 维护 | 判定 |
|---|---|---|---|---|---|
| SpeechBrain ECAPA+谱聚类 | Apache-2.0 / Apache-2.0（A） | ECAPA 20.8M 参数，fp32 约 83MB（推算），第三方 ONNX fp16 42.3MB（B）；另需自备 VAD | 差：VoxCeleb 训练，模型卡 `language: en`，无中文 DER（A） | 活跃：v1.1.2（2026-10，B）；但分离 recipe 本身多年未变 | 整套出局；embedding 备选 |
| WeSpeaker | Apache-2.0 / 逐权重待核（A/B 冲突，见下） | ResNet34-LM ONNX 约 25.5MiB（B 再分发清单） | 本路最好：`chinese` 模型、CNCeleb recipe（A/B） | 新闻停在 2024-09（B），此后状态查不到 | **条件保留（组件）** |
| ReDimNet/2 | MIT（代码，A）/ 权重待核 | 1–15M 参数、0.5–20 GMACs 多档（A） | 有 vox2+voxblink2+cn-celeb 权重线索（A），无中文 DER | 活跃：ReDimNet2 2026-07 发布（A） | **观察保留（组件）** |
| Resemblyzer | Apache-2.0 / 随包权重同仓（A/B） | 官方体积查不到；256 维 LSTM d-vector | 无中文数据，英文向（C） | 停滞：最后 push 2023-10-12（C） | 出局 |
| simple_diarizer | **GPL-3.0**（A）/ 权重为 SpeechBrain+Silero | 薄封装，体积≈SpeechBrain ECAPA+xvec | 继承 SpeechBrain，无中文 | 停滞：最后 push 2024-05-02（C） | 出局（许可） |
| WhisperX（分离部分） | BSD-2（代码，A）/ pyannote community-1 CC-BY-4.0+gated | 无自有分离权重；全栈含 Whisper+对齐，很重 | 继承 pyannote | 活跃（A，2026 仍更新） | 不独立计，归 pyannote 路 |
| whisper-diarization（分离部分） | BSD-2（代码，A/B）/ NeMo 权重另计 | Demucs+NeMo 全栈，GPU 向 | 继承 NeMo 英文向 | 活跃至 2026-02（C） | 出局 |
| diart | MIT（代码，A）/ pyannote 权重另计 | 继承 pyannote，体积查不到官方数 | 继承 pyannote | 证据冲突（C 对 C） | 出局（流式才考虑） |
| VBx | Apache-2.0（A，README 原文） | 纯聚类代码+PLDA 参数，小 | 无（CALLHOME/AMI/DIHARD recipe） | 老 recipe，近期状态查不到 | 算法参考，不成候选 |
| Kaldi x-vector+PLDA+AHC | Apache-2.0（B） | x-vector 约 33MB（B），但 Kaldi 运行时重 | 无中文预训练整套 | 上一代生态 | 出局 |
| LinTO-diarization | **AGPL-3.0**（A） | 封装 pyannote/simple_diarizer | 继承上游 | 有更新（A 仓库页） | 出局（许可） |
| notch-up/diarize | Apache-2.0（A）/ 组件 MIT+Apache | ONNX CPU，自报 RTF 0.12（C 自报） | 无中文数据 | 新仓 2026-02，24 commits（A） | 观察，不进短名单 |

## 逐项依据

### 1. SpeechBrain ECAPA-TDNN + 聚类 recipe

- **许可（A）**：工具包 Apache-2.0，README 原文称可免费再分发、含商用，不得去除许可头；HF 模型卡 `speechbrain/spkrec-ecapa-voxceleb` 元数据 `license: apache-2.0`。这是本路许可最干净的一项，代码与权重同为 Apache-2.0，无 gated、无 copyleft。
  - https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb/blob/main/README.md （2026-12-25 查）
  - https://pypi.org/project/speechbrain/0.5.7/ （许可段原文，2026-12-25 查）
- **形态**：分离不是预训练管线，而是 `recipes/AMI/Diarization` 实验脚本：ECAPA-TDNN（192 维 embedding）或 x-vector 提特征 + 谱聚类（另有 AHC/k-means/PLDA 后端），支持 oracle 或估计说话人数。VAD 不在管线内，生产用需自备（Silero/pyannote 分割等），重叠语音单标签、无 powerset 式重叠建模。此形态描述有竞品博客（C，pyannote 官方博客，有利益相关）与 recipe 结构互证，结构事实可信、优劣结论打折。
  - https://www.pyannote.ai/blog/pyannote-vs.-speechbrain-for-speaker-diarization （C，2026-12-25 查）
- **DER 口径（关键）**：流传的 AMI DER 2.13%（lapel-mix，旧 README）/ 3.01%（eval，后版 README）/ recipe 表格 1.78–4.03% 等数字，均为 **oracle 语音/非语音标签 + 0.25s collar + 忽略重叠** 口径，只测聚类质量；pyannote community-1 同集全自动、无 collar、含重叠为 17.0%（IHM）/19.9%（SDM）。两者不可同表比较，SpeechBrain 数字不能用来推断生产 DER。真实全自动中文 DER：**查不到任何官方数据**。
- **中文（A）**：权重训练于 VoxCeleb1+2，模型卡 `language: en`、`datasets: voxceleb`，并明示「不保证在其他数据集上的性能」。第三方 ONNX 导出卡亦注 VoxCeleb 以英文访谈为主（B）。中文老年对话 SeniorTalk 论文中，VoxCeleb 预训练 ECAPA 需在域内微调后才报分离结果（B），反证零样本中文不可靠。结论：中文为主场景下，这是本路 embedding 里中文证据最弱的主流选项。
  - https://arxiv.org/html/2503.16578 （B，2026-12-25 查）
- **体积/算力**：20.8M 参数（B，多篇论文一致）、192 维；fp32 权重约 83MB 为参数量推算，非官方数；第三方 fp16 ONNX 42.3MB、q8 约 23MB（B）。1–2 核上滑窗提 embedding（典型 3s 窗/1.5s 步）算力不轻，官方无 CPU RTF 数据，查不到。
- **维护（B）**：工具包活跃，v1.0.3（2025-04）→ v1.1.2（2026-10-14）多版发布；但活跃点在 ASR/TTS/SSL 等方向，AMI 分离 recipe 与 ECAPA 权重（2021 年 release）多年未更新。工具包活着 ≠ 分离管线在进化。
- **判定**：整套出局。若自建拼装且需要一个许可零风险的英文 embedding 备选/对照基线，它合格；中文生产 embedding 不应首选它。

### 2. WeSpeaker（条件保留）

- **许可**：仓库 Apache-2.0（A/B，README badge 与再分发清单一致）；ResNet34-LM 权重在多个再分发仓标 Apache-2.0（B）。**但**有第三方综述称其文档注明「预训练模型许可随关联数据集」（B，未在本路核到官方原文），与 Apache-2.0 标注存在张力。商用前必须对选定的具体权重（尤其 `chinese`/CNCeleb 权重）核官方 `docs/pretrained.md` 原文——这是保留而非直接推荐的原因。
  - https://raw.githubusercontent.com/Aurora1818/wespeaker/master/README.md （B 镜像，2026-12-25 查）
  - https://huggingface.co/FinDIT-Studio/dia-models （B 再分发许可清单，2026-12-25 查）
- **中文（A/B）**：官方用法 `wespeaker.load_model('chinese')` + `model.diarize()`，有 CNCeleb recipe（ResNet34 CNCeleb EER 约 6.49% LM+AS-Norm 口径，B）；VoxConverse 分离 recipe 2024-08 更新为 UMAP+HDBSCAN 聚类。注意 EER 是验证指标不是 DER，中文会议 DER 官方数查不到。
- **体积**：ResNet34-LM ONNX 约 25.5MiB（B），256 维，ONNX Runtime 可跑，贴 Serverless；且它就是 pyannote community-1 的 embedding 上游，工程成熟度有背书。
- **维护**：官方新闻停在 2024-09-03（B）；2025–2026 维护状态本路查不到确证，按「低活跃、靠存量权重」对待。
- **判定**：本路唯一值得进「自建拼装」短名单的组件——前提是先核清中文权重许可原文，并自测中文 DER。它与 3D-Speaker 的关系是同类 embedding 竞争（3D-Speaker 中文数据规模更大），不是整套管线竞争。

### 3. ReDimNet / ReDimNet2（观察保留）

- **许可**：代码 MIT（A，GitHub 仓库标注）；权重许可原文未核到，第三方导出多标 MIT、个别标 CC-BY-4.0/Apache 混杂（B/C），不可直接采信，须核上游 release。
  - https://github.com/idrnd/redimnet/ （A，2026-12-25 查）
- **体积/算力（A）**：b0–b6 共 1–15M 参数、0.5–20 GMACs，192 维；小档位是本路最贴 1–2 核的 embedding。ReDimNet2（Interspeech 2026）2026-07-01 发布，维护活跃。
- **中文**：有 vox2+voxblink2+cn-celeb 联合训练权重线索（A，README 提及 cn-celeb 权重加载）；中文 DER/EER 官方数本路查不到。
- **判定**：观察保留。若 Serverless 成本敏感且愿意自测，它的小档位值得与 WeSpeaker/3D-Speaker embedding 做同台中文 DER 对比；现在证据不足以进正式短名单。

### 4. Resemblyzer

- Apache-2.0（A/B，仓库 LICENSE 标注）、256 维 GE2E LSTM d-vector、CPU/GPU 可跑、自报 GTX1080 约 1000x 实时（官方 README，GPU 口径对本约束无参考价值）。无 VAD、无聚类管线，demo 式分离需自拼；最后 push 2023-10-12（C 目录站），英文向（C），无中文/无 DER 官方数据，官方模型体积查不到。
  - https://github.com/n5ro/Resemblyzer （fork 页，许可标注 A/B，2026-12-25 查）；原仓 resemble-ai/Resemblyzer
- **判定**：出局。精度代际与维护双落后，没有任何维度赢过 WeSpeaker/ECAPA。

### 5. simple_diarizer

- **GPL-3.0（A，GitHub 仓库许可标注）**——商用闭源/Serverless 服务分发场景 copyleft 风险直接触发硬门槛。形态为 Silero VAD + SpeechBrain xvec/ecapa + 谱聚类/AHC 的薄封装（A，README），`num_speakers` 需传入；最后 push 2024-05-02（C），其 LinTO fork 亦停在 2024-03（B）。
  - http://github.com:443/cvqluu/simple_diarizer （A，2026-12-25 查）
- **判定**：出局（许可一票否决）。拼装思路（Silero+ECAPA+SC）本身可独立实现，不需要也不应引入其代码。

### 6. WhisperX 分离部分

- 代码 BSD-2-Clause（A），维护活跃；但分离明确写为「speaker diarization from pyannote-audio」，当前需 HF token 并接受 `speaker-diarization-community-1` 协议（A，README 原文）。即分离能力、许可（CC-BY-4.0）、gated、中文表现全部等于 pyannote 本体，WhisperX 只多一层词级对齐与 speaker 赋值——那是 ASR 侧价值，纯分离用不上，还引入 torch 版本钉与 Whisper 依赖。
  - https://github.com/m-bain/whisperX （A，2026-12-25 查）
- **判定**：不作为独立候选；其分离判定完全并入 pyannote 路。

### 7. whisper-diarization 分离部分

- 代码 BSD-2（A/B）；分离栈为 Demucs 人声分离 + NeMo MarbleNet VAD/分割 + TitaNet embedding + 标点重对齐（A/B，README），重叠语音明确未处理，默认 `medium.en`、GPU 向（并行版需 ≥10GB VRAM）。纯分离场景下 Demucs+NeMo 全栈对 1–2 核 Serverless 不友好，且分离本体是旧 NeMo 管线，已在 NeMo 路覆盖。
  - https://whipscribe.com/tools/whisper-diarization （C，2026-12-25 查）
- **判定**：出局。

### 8. diart

- MIT 代码（A，LICENSE 原文含 Université Paris-Saclay/CNRS 版权），流式/在线分离：pyannote 分割+embedding + 增量聚类，延迟 0.5–5s 可调。离线纯分离场景下，在线增量聚类天然劣于离线全局聚类，且权重仍是 pyannote gated 体系。维护证据冲突：有目录站称 v0.9.2（2025-02）后无提交（C），另有称最后 push 2026-06-19（C），本路无法确证，按未核实处理。
  - https://pypi.org/project/diart/0.3.0/ （A，LICENSE 原文，2026-12-25 查）
- **判定**：出局；仅当需求变为实时流式分离时重估。

### 9. VBx / SpectralCluster / Kaldi 经典拼装

- VBx：Apache-2.0（A，README 原文「Licensed under the Apache License, Version 2.0」），AHC 初始化 + 变分贝叶斯 HMM 聚类，CALLHOME/AMI/DIHARD II recipe；已被 pyannote community-1 吸收为聚类后端。自建拼装时可借算法/代码，本身不是候选管线（无 VAD/分割、无中文权重、PLDA 需配对训练）。
  - https://github.com/BUTSpeechFIT/VBx （A，2026-12-25 查）
- SpectralCluster（wq2012）：谱聚类组件，simple_diarizer 的聚类即源于此；许可原文本路未核到，不单独判定，算法思想与 SpeechBrain SC 同类。
- Kaldi x-vector+PLDA+AHC：Apache-2.0、x-vector 约 33MB（B，第三方实测博客），CPU 可跑，但 Kaldi 运行时重、无中文预训练整套、精度代际落后。
  - https://inboxpraveen.github.io/blogs/blog-5.html （B，2026-12-25 查）
- **判定**：均出局作整套；VBx 保留为聚类组件参考。

### 10. LinTO-diarization / notch-up/diarize

- LinTO：AGPL-3.0（A），引擎为 pyannote / Nemotron / simple_diarizer 三选一封装，无自有模型。商用网络服务下 AGPL 触发源码公开义务，硬门槛出局。
  - https://github.com/linto-ai/linto-diarization/ （A，2026-12-25 查）
- notch-up/diarize：Apache-2.0（A），Silero VAD（MIT）+ WeSpeaker ResNet34-LM ONNX（Apache-2.0）+ GMM-BIC 估人数 + 谱聚类，CPU-only、自报 RTF 0.12；但建仓 2026-02-28、24 commits、130 stars（A），自报 VoxConverse dev 加权 DER ~4.8% 对 pyannote ~11.2%（C 自报，口径未公开到可复核程度，AMI 小样本自报 14.96% 且人数估计明显塌缩）。无中文数据。
  - http://github.com:443/notch-up/diarize （A/C，2026-12-25 查）
- **判定**：LinTO 出局（许可）；diarize 观察——形态对路、证据太薄，且其核心组件就是 WeSpeaker，自建可复刻，不必引入新仓风险。

## 未核实项（查不到 / 冲突，禁止当结论用）

1. **WeSpeaker 中文/CNCeleb 预训练权重许可原文**：Apache-2.0 标注（B）与「随数据集」说法（B）冲突，未核到官方 `docs/pretrained.md` 原文。商用采用前必须逐权重核，这是本路最重要的待核项。
2. **ReDimNet/ReDimNet2 权重许可原文**：代码 MIT（A）已核，权重只见第三方混杂标注，未核上游 release 原文。
3. **SpeechBrain 分离全自动 DER（任何语言）与中文 DER**：官方只有 oracle 口径数字；全自动/中文均查不到。
4. **各拼装方案在 1–2 核 Serverless 的真实 RTF/内存**：官方均无此口径数据（Resemblyzer 只有 GPU 数，diarize 的 RTF 0.12 为自报且硬件未明），本路未跑模型，全部待实测路验证。
5. **Resemblyzer 官方模型体积、diart 官方体积与当前维护状态**：体积查不到；diart 维护证据 C 对 C 冲突（2025-02 停更 vs 2026-06 push）。
6. **notch-up/diarize 的 DER 口径**：collar、重叠处理、调参集与测试集是否分离均未公开到可复核，4.8% 不可采信为选型依据。
7. **SpectralCluster（wq2012）许可原文**：未核到；如需用其代码须先核。
8. **SpeechBrain ECAPA 权重训练数据 VoxCeleb 的数据许可对商用权重的影响**：模型卡标 Apache-2.0（A），但 VoxCeleb 数据本身的商用条款与权重再分发的法理关系，本路未做法律核查；同类问题适用于所有 VoxCeleb 训练的 embedding（WeSpeaker/ReDimNet 亦然），建议法务口径统一确认。
