# 10 WeSpeaker 完整自组管线（商用纯说话人分离选型）

- 日期：2026-12-25
- 约束：Serverless 约 1–2 核、无 GPU、中文为主、商用硬门槛、内网不出网
- 证据分级：**A**=官方仓库/数据集原文；**B**=官方模型卡或可核镜像/文件清单；**C**=第三方转述/聚合（只作线索，不单独支撑商用判定）
- 本路未跑模型、未下载权重；所有 DER/EER 均为官方或第三方已公布数字，口径逐项标注

## 结论先行

**判定：WeSpeaker 管线本身可商用拼装，但「中文商用」在 WeSpeaker 自家权重里无解；它只能以英文 VoxCeleb 权重 + Silero-VAD + 谱聚类的形态过商用门，中文效果未经官方验证。若要中文强，必须借 3D-Speaker 的 CAM++/ERes2Net 中文权重——那时 WeSpeaker 只剩聚类/VAD 脚手架，不如直接用 3D-Speaker 管线。**

四条硬结论：

1. **代码干净，权重分化**：WeSpeaker 代码 Apache-2.0（A）；但官方明说预训练权重「跟随其训练数据集许可」（A）。于是同一管线换个权重，商用结论翻转：VoxCeleb 线 CC BY-4.0 可商用（需署名）、CNCeleb 线禁商用、VoxBlink2 线 CC BY-NC-SA 4.0 禁商用。选型时不能只说「用 WeSpeaker」，必须锁死具体权重文件。
2. **中文默认路径是雷**：`wespeaker.load_model('chinese')` / `--language chinese` 默认下载 CNCeleb ResNet34_LM（A），而 CN-Celeb 数据集原文「No commerical usage is permitted」（A，原文拼写如此）。中文为主的商用场景若按官方默认走，直接踩线。
3. **多语言替代也是雷**：看似最适合中文/跨语言的 SimAM-ResNet34/100（VoxBlink2 预训练，含 VoxCeleb2 微调版）因 VoxBlink2 为 CC BY-NC-SA 4.0 而禁商用（A/B）；W2V-BERT2-MFA 含 VoxBlink2 成分，同理不可用。WeSpeaker 自家清单里没有「中文训练 + 可商用」的权重。
4. **管线形态适合 Serverless，但要自己瘦身**：Silero-VAD（MIT，约 2MB）+ ResNet34-LM ONNX（26.5MB）+ 谱聚类，体积小、无说话人数硬上限、纯离线可跑；但官方 Python 包拖 PyTorch 全家桶，1–2 核 Serverless 应走 ONNX Runtime 自组（fbank 前端 + 聚类自己接），且无重叠语音处理、短轮次（<1.5s 窗）天然吃亏。官方 DER 只在英文 VoxConverse 上公布（系统 VAD + UMAP/HDBSCAN：dev 5.4% / test 7.3%，口径见下），**中文 DER 官方查不到**。

与 3D-Speaker 对比的一句话：**零件商用干净程度 3D-Speaker 胜（中文权重有 Apache-2.0 声明路径）、中文强度 3D-Speaker 胜（有 AISHELL-4/AliMeeting 中文 DER），WeSpeaker 胜在英文 Vox 权重许可原文最可核（CC BY-4.0 链条完整）与管线极简。中文商用主线不应选 WeSpeaker 自家权重。**

## 证据

### 1. 项目构成：embedding 模型清单 / 聚类 / VAD 拼装方式

WeSpeaker 定位是 speaker embedding 学习工具包，diarization 是其应用之一（A）：

> "WeSpeaker mainly focuses on speaker embedding learning, with application to the speaker verification task."
> — https://github.com/wenet-e2e/wespeaker （2026-12-25 查）

官方预训练清单（`docs/pretrained.md`，A）按训练集分四组，每组给 `.pt` checkpoint 与 `.onnx` runtime 两种格式：

| 训练集 | 语言标注 | 架构 | 备注 |
|---|---|---|---|
| VoxCeleb | EN | ResNet34 / 152 / 221 / 293（多为 _LM）、CAM++ / CAM++_LM、ECAPA512 / 1024（±_LM，另有 ECAPA512_DINO）、Gemini_DFResnet114_LM、ReDimNet2B6_LM（仅 HF、仅 .pt） | 清单主体 |
| CNCeleb | CN | ResNet34 / ResNet34_LM | 唯一中文组 |
| VoxBlink2 | Multilingual | SimAMResNet34 / SimAMResNet100 | 纯 VoxBlink2 预训练 |
| VoxBlink2 预训练 + VoxCeleb2 微调 | Multilingual | SimAMResNet34 / SimAMResNet100 | 微调不洗掉预训练许可（见 §2） |
| VoxCeleb | EN | W2V-BERT2.0 / _LM（仅 .pt） | SSL 前端 |
| VoxCeleb + VoxBlink2 | EN | W2V-BERT2.0-MFA / -LM（仅 .pt） | 含 VoxBlink2 成分 |

来源：https://github.com/wenet-e2e/wespeaker/blob/master/docs/pretrained.md （2026-12-25 查，A）

注：`_LM` = large-margin 微调，官方称对 >3s 长音频更好（同上，A）——反过来说短窗 embedding 不是 LM 的主场，与 diarization 的 1.5s 窗存在张力（推断，标注为本路判断）。

**管线拼装（官方 recipe 与 CLI 两条路）**：

- **CLI/Python 包路**：`wespeaker --task diarization --audio_file audio.wav` 或 `model.diarize('audio.wav')`（A，https://github.com/wenet-e2e/wespeaker/blob/master/docs/python_package.md ，2026-12-25 查）。默认模型按语言选：english=ResNet221_LM（VoxCeleb）、chinese=ResNet34_LM（CnCeleb）（同上，A）。另有三个非默认开关：`--campplus`（damo `campplus_cn_common_200k`）、`--eres2net`（damo `res2net_cn_common_200k`，原文如此）、`--vblinkp/--vblinkf`（VoxBlink2 SimAM-ResNet34 预训练/微调版）（同上，A）。即官方 CLI 已经内置「借 3D-Speaker 中文权重」的入口——这是 §3 的关键。
- **VoxConverse recipe 路（v1/v2）**：v2 把 fbank 提取、embedding 提取、聚类拆成不同 stage，官方推荐新人跑 v2；2024-08-20 更新：Silero-VAD v5.1 替代 v3.1、新增 UMAP 降维 + HDBSCAN 聚类（A，https://github.com/wenet-e2e/wespeaker/tree/master/examples/voxconverse ，2026-12-25 查）。
- **管线五步**（C 级聚合转述，与 A 级 recipe 结构一致）：VAD（oracle SAD 或 Silero-VAD 系统 SAD）→ fbank → 语音段切重叠子窗（默认窗 1.5s、步进 0.75s、最小段长 0.255s、子窗 CMN）→ 每窗一个 embedding → 聚类（谱聚类，或 UMAP+HDBSCAN）→ 相邻同人段合并、输出 RTTM（https://deepwiki.com/wenet-e2e/wespeaker/3.3-model-architecture ，2026-12-25 查，C；参数默认值未在 A 级原文逐项复核，见未核实项）。
- **聚类形态**：谱聚类基于 embedding 余弦相似矩阵，人数未知时由特征值间隔估计（C，第三方论文对 wespeaker 1.2.0 的描述：https://ar5iv.labs.arxiv.org/html/2502.12714 ，2026-12-25 查）；UMAP+HDBSCAN 为 2024 年新增选项。两者都是「每窗单标签」的硬聚类，**管线内没有重叠语音检测/分离模块**——重叠段只能被判给一个人，这是结构性上限（本路判断，基于上述 A/C 结构描述）。
- **VAD 零件**：Silero-VAD，MIT 许可，JIT 模型约 2MB，支持 8k/16k（B，https://pypi.org/project/silero-vad/5.1.2/ ，2026-12-25 查；原文 "Published under permissive license (MIT) Silero VAD has zero strings attached"）。VAD 这一件商用干净、体积可忽略。

### 2. 各权重许可原文逐个判定

总规则（A，官方 `docs/pretrained.md` Model License 节）：

> "The pretrained model in WeNet follows the license of it's corresponding dataset. For example, the pretrained model on VoxCeleb follows `Creative Commons Attribution 4.0 International License.`, since it is used as license of the VoxCeleb dataset"
> — https://github.com/wenet-e2e/wespeaker/blob/master/docs/pretrained.md （2026-12-25 查）

即：**权重许可 = 训练集许可**，逐组判：

#### 2.1 VoxCeleb 线（ResNet34/152/221/293、CAM++、ECAPA、Gemini、ReDimNet2、W2V-BERT2.0 纯 Vox 版）——✅ 可商用（CC BY-4.0，须署名）

- 官方模型卡标注 `license: cc-by-4.0`，ResNet34_LM 训练于 VoxCeleb2 dev、5994 说话人（B，https://huggingface.co/Wespeaker/wespeaker-voxceleb-resnet34-LM/blob/main/README.md ，2026-12-25 查）。
- pyannote 包装版模型卡引 WeSpeaker 原话并指向 VoxCeleb 数据集页（B，https://huggingface.co/pyannote/wespeaker-voxceleb-resnet34-LM/blob/main/README.md ，2026-12-25 查）。
- 数据集页原文（A/B）：

  > "The VoxCeleb dataset is available to download for research purposes under a Creative Commons Attribution 4.0 International License. The copyright remains with the original owners of the video."
  > — https://mm.kaist.ac.kr/datasets/voxceleb （2026-12-25 查）

- 判定：与 03 路结论一致，CC BY-4.0 本身允许商用、须署名。残余风险如实记录：数据集页同时写了 "for research purposes" 且原始视频版权归原主——CC BY 授予的是数据集汇编/标注层面的权利，权重作为训练产物沿用 CC BY 是 WeSpeaker 与 pyannote 双方的公开主张（B），但这条链不是法院判例。商用落地动作：产品文档/关于页做 CC BY 署名（WeSpeaker + VoxCeleb），保留许可文本。此为本路风险提示，非法律意见。

#### 2.2 CNCeleb 线（ResNet34 / ResNet34_LM，中文默认）——❌ 禁商用

- CN-Celeb 数据集页 License 节原文（A）：

  > "All the resources contained in the database are free for research institutes and individuals."
  > "**No commerical usage is permitted**."
  > — http://www.cslt.org/mediawiki/index.php?title=CN-Celeb&direction=next&oldid=34234 （2026-12-25 查；"commerical" 为原文拼写）

- 按官方总规则，CNCeleb 权重跟随此许可 → 禁商用。与 03 路结论一致。
- 注意混淆源：个别第三方聚合页把 CN-Celeb 标为 "Attribution-ShareAlike 4.0 International"（C，如 https://www.speechhome.com/share/datasets/1531512784792195072 ，2026-12-25 查），与清华 CSLT 官方页冲突。商用硬门槛下以官方页为准、按禁商用处理；聚合页标注不可作为放行依据。

#### 2.3 VoxBlink2 线（SimAMResNet34/100 纯预训练版与 VoxCeleb2 微调版）——❌ 禁商用

- VoxBlink2 数据集许可原文（B，数据集官方脚本仓镜像）：

  > "The dataset is licensed under the **CC BY-NC-SA 4.0** license. This means that you can share and adapt the dataset for non-commercial purposes as long as you provide appropriate attribution and distribute your contributions under the same license."
  > — https://huggingface.co/datasets/adollahamini1998/ScriptsForVoxBlink2 （2026-12-25 查）

- NC = 非商业。微调版（VoxBlink2 预训练 + VoxCeleb2 微调）权重含 NC 数据训练成分，按官方总规则仍跟随 VoxBlink2 许可；第三方适配者亦如此标注（C，https://huggingface.co/hencohen83/wespeaker-samresnet100-voxblink2-qnn-sm8750 ，2026-12-25 查："VoxBlink2 is CC BY-NC-SA 4.0, so this build is too"）。
- 判定：纯版与微调版均禁商用。这组恰是跨语言/多语言能力最强的（VoxBlink2 论文口径：VB2 预训练 + VC2 微调使 VoxCeleb1-O EER 相对 VC2 基线降 43.4%，C，https://arxiv.org/pdf/2407.11510 ，2026-12-25 查）——**最强的不能用**，是本管线的核心尴尬。

#### 2.4 混合/SSL 线（W2V-BERT2.0-MFA、ECAPA512_DINO 等）——❌/⚠️ 不放行

- W2V-BERT2.0-MFA 训练集标注为 "VoxCeleb + VoxBlink2"（A，pretrained.md），含 NC 成分 → 禁商用。
- W2V-BERT2.0（纯 VoxCeleb 标注）与 ECAPA512_DINO（自监督）的权重许可：官方清单未逐个标注，SSL 前端本身的预训练数据许可本路**查不到**原文 → 按硬门槛不放行，列入未核实项。且这两者仅 .pt、无 ONNX，Serverless 部署形态也不友好。

#### 2.5 代码与 VAD/聚类零件——✅ 可商用

- WeSpeaker 代码 Apache-2.0（A，仓库页 License 字段，https://github.com/wenet-e2e/wespeaker ，2026-12-25 查）。
- Silero-VAD MIT（B，见 §1）。
- 谱聚类走 scikit-learn（BSD）、UMAP/HDBSCAN 各自开源许可——本路未逐个核原文，属常规宽松许可零件，落地前按依赖清单复核即可（标注未核实，不影响主判定）。

### 3. 中文模型可用性：禁商用中文权重之外有无替代

在 WeSpeaker 自家清单内：**没有**。中文标注只有 CNCeleb 一组（禁商用），多语言组 VoxBlink2 禁商用，剩下可商用的全是 EN 标注的 VoxCeleb 线。

三条替代路径，逐条判：

1. **英文 Vox 权重直接跑中文**（商用干净，效果未证）：speaker embedding 有一定跨语言泛化，但官方未公布任何中文 diarization DER 或中文 SV EER 对照（本路查不到）。第三方有明确警告口径：WeSpeaker 英文默认 embedding 在非英文语音上少检说话人、建议非英文换 3D-Speaker 多语言 embedding（C，https://www.visioforge.com/help/docs/dotnet/general/ai/speaker-diarization/ ，2026-12-25 查）。中文为主场景用英文权重 = 拿未测效果赌生产，必须自测中文 DER 才能放行（本路未跑模型，此为待办而非结论）。
2. **借 3D-Speaker 中文权重（官方 CLI 已内置入口）**：`--campplus` / `--eres2net` 指向 damo 的 `speech_campplus_sv_zh-cn_16k-common` / `speech_eres2net_sv_zh-cn_16k-common`（A，python_package.md）。这是 20 万说话人级中文训练的 CAM++/ERes2Net（模型名 `cn_common_200k`，A）。许可面：3D-Speaker 仓库声明 Apache-2.0（见 §6），但这两个具体权重在 ModelScope 的许可字段本路未能打开原文页核实（页面抓取失败），第三方镜像对同名模型标注不一（有 "other"、有 Apache-2.0，均为 C）。**判定：中文效果路径成立，许可原文待补核（见未核实项）；且一旦走这条路，embedding 零件已是 3D-Speaker 的，WeSpeaker 只剩 VAD+聚类——与直接用 3D-Speaker 管线的差别只剩聚类实现。**
3. **自训/微调**：用自有中文数据在 Vox 权重上微调，或从头训——许可干净，但那是训练工程（数据、算力、评估全自担），超出「选型拼装」范围，仅记录为长期选项。注意：拿 CNCeleb/VoxBlink2 权重做初始化再微调，NC/禁商用成分是否被洗掉无公开依据，硬门槛下不采信。

### 4. 官方 diarization recipe 与 DER 数字口径

官方只在 **VoxConverse（英文、YouTube 野外场景）** 上公布 DER，无中文集数字。两代口径分开列，禁止混引：

**新口径（v2 recipe，Silero-VAD v5.1，2024-08 更新后）**（C 级转述自官方 `examples/voxconverse/v2/README.md`，本路未能直开该 README 原文，数字经 DeepWiki 聚合页转引，https://deepwiki.com/wenet-e2e/wespeaker/3.3-model-architecture ，2026-12-25 查）：

| 系统 | Dev DER | Test DER | 口径 |
|---|---|---|---|
| Oracle SAD + 谱聚类 | 4.4% | 4.9% | 真值语音段，不可部署，仅上限参考 |
| Oracle SAD + UMAP/HDBSCAN | 3.6% | 3.5% | 同上 |
| Silero-VAD v5.1 + 谱聚类 | 6.3% | 8.8% | 系统 VAD，可部署口径 |
| Silero-VAD v5.1 + UMAP/HDBSCAN | 5.4% | 7.3% | 系统 VAD，可部署口径 |

- 分解（dev，系统 VAD+UMAP）：MISS 3.4 / FA 0.6 / SC 1.4（同上，C）。MISS 占大头 → VAD 漏检与短段丢失是主要误差源，聚类改进（谱→UMAP）主要压 SC（2.3→1.4 dev）。
- **collar 与重叠计分口径：查不到**。转引页未注明 collar（如 0s/0.25s）与 overlap 是否计分；VoxConverse 挑战赛传统口径为 0.25s collar（C，https://ar5iv.labs.arxiv.org/html/2010.11718 ，2026-12-25 查，BUT 系统论文），但不能据此断言 WeSpeaker recipe 采用同一口径。跨系统比 DER 前必须先补核此项。
- embedding 权重：v1 recipe 用 ResNet34 预训练模型（论文口径，C，https://audiocc.sjtu.edu.cn/uploads/papers/wespeaker-a-research-and-production-oriented-speaker-embedding-learning-toolkit.pdf ，2026-12-25 查）；v2 具体权重版本转引页未注明，查不到。

**旧口径（2023 论文）**：VoxConverse dev，系统 SAD DER 7.1%、oracle SAD 4.2%（C，论文摘要转述 https://lacuna.tiptreesystems.com/work/wespeaker-a-research-and-production-oriented-speaker ，2026-12-25 查）。与新口径差来自 VAD 版本（v3.1→v5.1）与聚类（谱→UMAP/HDBSCAN），引用时须注明代际。

**SV 侧数字（非 DER，仅说明 embedding 强度）**：ResNet34 VoxCeleb1-O EER 0.867%（base）→ LM+AS-Norm 0.723%（B，官方模型卡，见 §2.1）；CNCeleb ResNet34 EER 7.134%（base）→ LM+AS-Norm 6.492%（C 转述官方 recipe，https://deepwiki.com/wenet-e2e/wespeaker/4.2-pretrained-models ，2026-12-25 查）——注意这是禁商用中文权重的数字，只说明中文任务难度量级，不可作为可部署方案的预期。

**中文 DER：官方查不到。** AISHELL-4 / AliMeeting / 中文会议集上 WeSpeaker 管线的任何官方数字，本路均未检索到。

### 5. 部署依赖与体积（Serverless 1–2 核视角）

**体积（可商用配置）**：

| 零件 | 体积 | 证据 |
|---|---|---|
| Silero-VAD | 约 2MB | B，PyPI 页 |
| ResNet34 / ResNet34_LM ONNX（Vox） | 26.5MB | B，https://huggingface.co/csukuangfj/speaker-embedding-models/tree/main （2026-12-25 查，sherpa-onnx 作者镜像文件清单） |
| CAM++ / CAM++_LM ONNX（Vox） | 29.3MB | B，同上 |
| ResNet152_LM / 221_LM / 293_LM ONNX | 79.2 / 95 / 114MB | B，同上；1–2 核场景无必要上大模型 |
| （对照）CNCeleb ResNet34_LM ONNX | 26.5MB | B，同上；禁商用，仅体积对照 |
| （对照）VoxBlink2 SimAMResNet34 ONNX | 约 101MB（fp16 约 50.5MB） | B/C，https://huggingface.co/wide-video/wespeaker-v1.0.0/tree/main （2026-12-25 查）；禁商用 |

可商用最小配置总权重约 29MB（VAD 2MB + ResNet34-LM 26.5MB），内网预置、冷启动友好。

**依赖两条路**：

- **官方 Python 包路（重）**：`pip install git+https://github.com/wenet-e2e/wespeaker.git`，开发/部署安装要求 PyTorch ≥2.0（README 示例 torch 2.7.1 + torchaudio + sox + requirements.txt + torchnet）（A，https://github.com/wenet-e2e/wespeaker ，2026-12-25 查）。PyTorch CPU 包体积数百 MB 级、冷启动与内存对 1–2 核 Serverless 不友好；且默认按语言自动下载权重——内网不出网必须预置并改默认（尤其 chinese 默认是禁商用权重，配置错误即合规事故）。
- **ONNX 自组路（推荐）**：官方提供 ONNX runtime 模型与 `infer_onnx.py` 示例，明说可适配到 diarization（A，pretrained.md）。自组件：ONNX Runtime + 80 维 fbank 前端（自写或借 sherpa-onnx 前端）+ Silero-VAD ONNX + 谱聚类（scikit-learn）或 UMAP/HDBSCAN。注意 UMAP/HDBSCAN 依赖链（numba 等）较重且有随机性/版本敏感问题，Serverless 瘦身时谱聚类更稳，代价是 dev DER 6.3% vs 5.4%（§4 口径）。本路未实测 RTF：ResNet34 为 6.63M 参数、官方模型卡标注 4.55G FLOPs（B，口径为单次 embedding 前向、输入长度未注明）；1.5s 窗 0.75s 步进意味着每秒音频约 1.33 次前向，1–2 核 CPU 的实际 RTF **必须实测**，本路不编数字。
- **流式**：管线是离线聚类（需全段 embedding 后聚类估人数），无流式 diarization 形态；长音频需分块，跨块说话人对齐要自研。人数无硬上限（聚类估计），但人数估计误差直接进 SC。

### 6. 与 3D-Speaker 管线对比

同为「VAD + embedding + 聚类」零件拼装，逐项比：

| 维度 | WeSpeaker | 3D-Speaker |
|---|---|---|
| 代码许可 | Apache-2.0（A） | Apache-2.0（A/B，仓库声明 "3D-Speaker is released under the Apache License 2.0"，https://github.com/modelscope/3D-Speaker ，2026-12-25 查） |
| 权重许可结构 | 跟随训练集：Vox 线 CC BY-4.0 可商用、CNCeleb/VoxBlink2 禁商用（A 原文规则） | 权重经 ModelScope 分发；CAM++ zh_en advanced 有第三方核到 ModelScope API 许可字段为 "Apache License 2.0"（C，https://huggingface.co/En3a/meeting-copilot-diar-campplus ，2026-12-25 查）；但部分镜像标 "other"，逐权重原文仍需补核（见未核实项） |
| 中文权重 | 自家中文权重禁商用；可商用全是英文训练 | 中文/中英双语权重为其主力（CAM++ zh-cn / zh_en、ERes2Net zh-cn，20 万说话人级训练） |
| VAD 零件 | Silero-VAD（MIT，约 2MB） | FSMN-VAD 等自家零件（FunASR 生态）；另有可选重叠检测模块（A，仓库 overview：diarization recipe 含 overlap detection[optional]、VAD、segmentation、embedding、clustering） |
| 聚类 | 谱聚类 / UMAP+HDBSCAN | 谱聚类为主（recipe 口径） |
| 官方 DER（中文） | 查不到 | AISHELL-4 10.30%、AliMeeting 19.73%、Meeting-CN_ZH-1 18.91%（B/C，仓库 README 表格转引 https://cnb.cool/OpenB8/3D-Speaker/-/git/raw/main/README.md ，2026-12-25 查；collar/overlap 口径该表未注明，查不到） |
| 官方 DER（英文 VoxConverse） | dev 5.4% / test 7.3%（系统 VAD+UMAP，C 转引，collar 未注明） | VoxConverse 11.75%（同上 README 表，口径未注明）——两数口径不明，**不可直接判高下**，仅记录 |
| 部署形态 | ONNX 权重齐全（Vox 线），自组瘦身路径清晰 | 权重以 ModelScope .pt 为主，ONNX 需经 sherpa-onnx 导出件（CAM++ zh_en advanced ONNX 约 28.3MB，B/C）；官方推理依赖 modelscope 包 |
| 生态 | WeNet 社区，SV 工具包定位 | 阿里 DAMO/Tongyi，FunASR 生态，中文生产部署案例多 |

**判定**：

- **零件商用干净程度**：分开看——英文零件 WeSpeaker 更干净（CC BY-4.0 链条有官方原文 + 模型卡双证）；中文零件 3D-Speaker 更干净（有 Apache-2.0 声明路径，WeSpeaker 中文零件直接禁商用）。cat哥 场景中文为主 → **3D-Speaker 胜**，但其每个具体权重的 ModelScope 许可字段原文仍须逐个补核后才能算「硬门槛过关」，不能只凭仓库级 Apache 声明放行全部权重。
- **中文强度**：3D-Speaker 胜且差距是结构性的——它有中文训练权重 + 中文会议 DER 公布值，WeSpeaker 两者皆无。WeSpeaker 官方 CLI 内置 `--campplus/--eres2net` 借道入口，本身就说明其管线在中文场景需要外援。
- **WeSpeaker 的保留价值**：(1) 英文/多语言野外场景的 Vox 权重 + UMAP/HDBSCAN 聚类组合，官方 DER 口径相对完整；(2) 作为聚类/VAD 脚手架与 3D-Speaker embedding 混搭（但此时与 3D-Speaker 自家管线的增量价值需实测证明）；(3) ONNX 权重现成、体积小，Serverless 瘦身工程量低于从 .pt 导出。

### 7. 自组工程量

以「ONNX 自组、内网、1–2 核」为目标形态估算（本路判断，非实测）：

| 工作项 | 内容 | 量级 |
|---|---|---|
| 权重锁定与合规 | 锁死 Vox ResNet34_LM（或 CAM++_LM）ONNX 文件与哈希，CC BY 署名入产品文档；禁止默认 chinese 下载路径进生产配置 | 小，但必须做成配置硬约束 |
| 前端 | 16k 重采样、80 维 fbank + CMN，与权重训练前端对齐（对齐错位 embedding 直接废） | 中，需与官方 infer_onnx 对拍验证 |
| VAD 接入 | Silero-VAD ONNX、阈值/最小段长调参（中文会议场景重调） | 小–中 |
| 切窗与 embedding 批处理 | 1.5s/0.75s 窗、批推理、短段策略（<窗长段的 padding/丢弃直接影响 MISS） | 中 |
| 聚类 | 谱聚类人数估计调参；或 UMAP+HDBSCAN（依赖瘦身 + 随机种子固定） | 中；人数估计是 DER 大头变量 |
| 后处理 | 相邻合并、最小说话人时长过滤、与 ASR 时间戳对齐、长音频分块跨块对齐 | 中–大（长会场景） |
| 中文验证 | 自建中文会议标注集测 DER（collar/overlap 口径自定并固定），对比英文权重 vs 借道 CAM++ 中文权重 | 大，且是放行前置条件 |
| 重叠语音 | 管线无此模块；若业务重叠率高，需另加 OSD/分离零件或接受 DER 上限 | 视业务，可能为大 |

一句话：**拼装本身是天级工程，中文效果验证与调参是周级工程**；且验证结果若不过线，退路就是换 3D-Speaker 中文 embedding——届时 WeSpeaker 自组的前端/聚类代码大半可复用，沉没成本有限。

## 硬伤

1. **中文默认即违规**：`load_model('chinese')` 默认 CNCeleb 权重（A）+ CN-Celeb「No commerical usage is permitted」（A）。任何「先按官方 demo 跑起来再说」的路径都会把禁商用权重带进商用系统，必须在配置层封死。
2. **最强多语言权重禁商用**：VoxBlink2 SimAM 系列（跨语言能力最强、官方主推）CC BY-NC-SA 4.0（B 原文），微调版同样不可用。选型文档/博客若只写「WeSpeaker SimAM 效果好」而不标许可，是典型雷区。
3. **中文 DER 零官方证据**：可商用配置（英文权重跑中文）效果未证，第三方有少检警告（C）。中文为主 + 商用硬门槛下，未经自测不得放行。
4. **无重叠处理**：VAD + 单标签窗聚类结构决定重叠段必错一人；中文会议重叠率若高，DER 上限被结构锁死（3D-Speaker 至少有可选 overlap 模块，A）。
5. **DER 口径不完整**：官方 v2 数字 collar/overlap 计分查不到、具体 embedding 权重版本查不到，且本路数字为 C 级转引（未能直开 v2 README 原文）。与 3D-Speaker/pyannote 的 DER 横向比较目前不成立。
6. **官方包部署重**：PyTorch 全家桶 + 自动下载权重，与内网不出网、Serverless 冷启动双冲突；必须走 ONNX 自组，官方 CLI 只能作参考实现。
7. **Vox 线许可残余风险**：数据集页 "for research purposes" + 原始视频版权保留（A/B 原文），CC BY 放行依赖 WeSpeaker/pyannote 的公开主张链。已按 03 路结论判可商用，但署名与许可文本保留是硬动作；若法务口径更严，此项需单独复核。
8. **短轮次吃亏**：1.5s 窗 + LM 权重偏好 >3s（A），中文会议常见短插话（<1s）的 embedding 质量与归属是已知弱点，MISS 分解（3.4%，dev 口径）亦指向此。

## 未核实项

- VoxConverse v2 recipe README 原文未直开：DER 表为 DeepWiki 转引（C），collar、overlap 计分、所用 embedding 权重版本、人数估计参数均**查不到**，需补开官方原文复核。
- 子窗参数默认值（1.5s/0.75s/0.255s/CMN）为 C 级转述，未在 A 级代码原文逐项复核。
- W2V-BERT2.0（纯 Vox 标注）、ECAPA512_DINO 的权重及 SSL 前端预训练数据许可原文**查不到**，未放行。
- damo `speech_campplus_sv_zh-cn_16k-common` / `speech_eres2net_sv_zh-cn_16k-common` 在 ModelScope 的许可字段原文未能打开核实（页面抓取失败）；第三方标注冲突（Apache-2.0 vs other），借道路径放行前必须补核。
- 3D-Speaker 官方 DER 表的 collar/overlap 口径**查不到**；其 VoxConverse 11.75% 与 WeSpeaker 5.4%/7.3% 不可比。
- scikit-learn / UMAP / HDBSCAN 等聚类依赖的许可原文未逐个核（常规宽松许可，落地依赖清单时复核）。
- 1–2 核 CPU 上 ResNet34-LM ONNX 的实际 RTF、内存、冷启动：未实测（本路不跑模型），FLOPs 数字口径（输入长度）官方未注明。
- 英文 Vox 权重在中文会议上的 DER/EER：无官方数字，查不到，须自测。

## 来源清单（均 2026-12-25 查）

- A：https://github.com/wenet-e2e/wespeaker ；https://github.com/wenet-e2e/wespeaker/blob/master/docs/pretrained.md ；https://github.com/wenet-e2e/wespeaker/blob/master/docs/python_package.md ；https://github.com/wenet-e2e/wespeaker/tree/master/examples/voxconverse
- A：http://www.cslt.org/mediawiki/index.php?title=CN-Celeb&direction=next&oldid=34234 ；https://mm.kaist.ac.kr/datasets/voxceleb
- B：https://huggingface.co/Wespeaker/wespeaker-voxceleb-resnet34-LM/blob/main/README.md ；https://huggingface.co/pyannote/wespeaker-voxceleb-resnet34-LM/blob/main/README.md ；https://huggingface.co/datasets/adollahamini1998/ScriptsForVoxBlink2 ；https://huggingface.co/csukuangfj/speaker-embedding-models/tree/main ；https://pypi.org/project/silero-vad/5.1.2/
- B/C：https://github.com/modelscope/3D-Speaker ；https://cnb.cool/OpenB8/3D-Speaker/-/git/raw/main/README.md
- C：https://deepwiki.com/wenet-e2e/wespeaker/3.3-model-architecture ；https://deepwiki.com/wenet-e2e/wespeaker/4.2-pretrained-models ；https://ar5iv.labs.arxiv.org/html/2502.12714 ；https://arxiv.org/pdf/2407.11510 ；https://www.visioforge.com/help/docs/dotnet/general/ai/speaker-diarization/ ；https://huggingface.co/En3a/meeting-copilot-diar-campplus ；https://huggingface.co/hencohen83/wespeaker-samresnet100-voxblink2-qnn-sm8750
