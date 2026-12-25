# 08 WeSpeaker / SpeechBrain 零件：署名即可商用逐件核

- 日期：2026-12-25
- 前提：cat哥愿意页脚署名；中文为主、纯说话人分离（diarization）、商用、内网/Serverless 约 1–2 核、无 GPU
- 范围：只核 WeSpeaker、SpeechBrain 两家的代码与权重零件，及与 MIT segmentation + 聚类拼装纯分离管线的合法性与价值；不跑模型、不下载权重
- 复核对象：`commercial/10-wespeaker.md`、`commercial/11-speechbrain-others.md`（均 2026-12-25）。本路与前两路冲突处以本路为准，并注明纠正
- 证据分级：**A**=官方仓库/模型卡/数据集页/许可原文；**B**=官方模型卡镜像、再分发清单、论文；**C**=第三方转述/聚合（只作线索）
- 重要声明：以下为工程选型层面的许可核查，不是法律意见。VoxCeleb 训练权重一节的残余风险需法务口径确认时单独复核

## 结论先行

**判定：两家都有「署名即可商用」的零件，但可用的全是非中文（VoxCeleb 英文）embedding；中文权重在 WeSpeaker 是禁商用、在 SpeechBrain 根本不存在。拼装管线合法性成立，中文价值只够作备选/对照/英文线，不够作中文主线。**

五条硬结论：

1. **WeSpeaker：代码 Apache-2.0，权重跟训练集走。** VoxCeleb 线（ResNet34/152/221/293、CAM++、ECAPA512/1024、Gemini-DFResNet 等）为 CC BY-4.0，署名即可商用——这正是 cat哥愿意页脚署名能解锁的那一类。CNCeleb 中文线禁商用、VoxBlink2 多语言线 CC BY-NC-SA 4.0 禁商用，署名救不了（NC 是禁止商用本身，不是署名条件）。
2. **SpeechBrain：代码与三件 VoxCeleb embedding 权重（ECAPA-TDNN、x-vector、ResNet）模型卡均标 Apache-2.0**，署名义务比 CC BY 还轻（再分发时给许可副本、保留声明；纯 SaaS 内部使用连这都不触发，页脚署名属自愿加分）。但它没有中文权重、没有现成分离管线，ECAPA 是英文 embedding 备选，不是中文方案。
3. **两家共同的残余风险在 VoxCeleb 数据层**：数据集页原文同时写 CC BY-4.0、「for research purposes」、原始视频版权归原主。WeSpeaker 的 CC BY 放行依赖其官方主张链；SpeechBrain 的 Apache-2.0 模型卡未解释训练数据权利如何转成 Apache 授权。两条链都不是判例，署名只能满足许可条件，不能消除数据层权利瑕疵——这是本路最重要的风险提示。
4. **拼装合法性：成立。** MIT segmentation（pyannote/segmentation-3.0，MIT，训练集含 AISHELL/AliMeeting，中文分割面反而比 embedding 强）或 Silero-VAD（MIT）+ 上述任一 embedding + 聚类（scikit-learn 谱聚类 BSD-3-Clause / VBx Apache-2.0 / 自写 AHC）——四件许可互不冲突，无 copyleft、无 NC、无 SA 传染。注意 simple_diarizer（GPL-3.0）、LinTO（AGPL-3.0）的代码不能抄进拼装（11 路已核）。
5. **价值判定：备选级。** 合法 ≠ 中文好用。可商用 embedding 全是英文训练，中文 DER 两家官方均查不到；WeSpeaker 官方 VoxConverse（英文）系统口径 DER dev 5.4%/test 7.3%，SpeechBrain 旗舰 DER 是 oracle VAD 口径不可比。中文主线仍应看有中文可商用权重的方案（其他路）；本路零件的定位是英文线、对照基线、以及 segmentation 这一件可单独借用的 MIT 零件。

与前两路的关系：10 路结论（WeSpeaker 中文无解、英文线 CC BY 可商用）本路复核后维持；11 路「WeSpeaker 中文 embedding 条件保留」**作废**——11 路当时未核到权重许可原文，10 路与本路已核到 CNCeleb 禁商用原文，中文权重从「条件保留」降为「出局」。11 路「SpeechBrain 整套出局、embedding 备选」维持。

---

## 1. 署名义务分级：页脚署名到底满足什么

先把四种许可的署名义务分清，否则页脚文案会写错位。以下均为许可原文（A），2026-12-25 查。

### 1.1 CC BY-4.0（WeSpeaker VoxCeleb 权重）——署名是硬条件

许可摘要原文：

> "Attribution — You must give appropriate credit, provide a link to the license, and indicate if changes were made. You may do so in any reasonable manner, but not in any way that suggests the licensor endorses you or your use."
> — CC BY-4.0 Deed，https://creativecommons.org/licenses/by/4.0/ （该 URL 见于多处上游引用，如 https://huggingface.co/cstr/wespeaker-resnet34-lm-GGUF/blob/main/README.md ，2026-12-25 查）

法律文本 Section 3(a)(1) 细化为：分享（Share）时须保留许可方随附的创作者标识、版权声明、许可声明、免责声明、原作 URI（合理可行范围内）；标明是否修改；标明本作以 CC BY-4.0 许可并附许可文本或 URI（B，原文转引 https://plus.empa.ch/smar-conferences-data/SMAR_2019_Proceedings/Inhalt/by-4-0.pdf ，2026-12-25 查）。

对 cat哥场景的落点：

- **页脚署名 + 链接到许可 + 标明改动（如 ONNX 转换/量化）= 满足 CC BY 的署名条件**，商用本身被许可明文允许（"for any purpose, even commercially" 为 CC 4.0 套件通用表述）。
- 触发点是「Share」：对外提供服务输出、再分发权重/客户端都应按触发处理；纯内网自用不分享，义务不触发，但 cat哥愿意署名，统一署名成本最低。
- 不能暗示 WeSpeaker/VoxCeleb 背书产品（页脚文案避开「官方合作」「推荐」字样）。
- 若再分发权重文件本身（客户端打包、镜像），页脚不够：随包附 CC BY-4.0 许可文本与 NOTICE，见 §6。

### 1.2 Apache-2.0（WeSpeaker/SpeechBrain 代码、SpeechBrain 权重、VBx）——再分发才触发

原文 Section 4（A，https://opensource.org/license/Apache-2.0 ，2026-12-25 查）：再分发须 (a) 给接收者一份许可副本；(b) 修改文件带显著改动声明；(c) 保留源码中的版权/专利/商标/署名声明；(d) 原作含 NOTICE 文件时，衍生分发须在 NOTICE/文档/显示界面之一复现其署名声明。

落点：**纯 SaaS/内网运行不分发代码或权重时，Apache 不要求页脚署名**；页脚写了是自愿致谢。一旦打包客户端/SDK/镜像分发，义务在随包许可与声明保留，页脚可作为 (d) 的「display」落点之一，但不能替代随包许可副本。

### 1.3 MIT（pyannote segmentation-3.0、Silero-VAD）——保留声明即可

原文唯一条件（A，https://opensource.org/license/mit ，2026-12-25 查）：

> "The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software."

落点：分发副本/重要部分时随附版权行 + 许可全文；页脚一行致谢 + 致谢页放全文是最稳妥的满足方式。SaaS 不分发时不触发。

### 1.4 BSD-3-Clause（scikit-learn 谱聚类）

scikit-learn 谱聚类源码头标注 `SPDX-License-Identifier: BSD-3-Clause`（A，https://raw.githubusercontent.com/scikit-learn/scikit-learn/main/sklearn/cluster/_spectral.py ，2026-12-25 查）。义务与 MIT 同级：再分发保留版权声明、条件清单与免责声明，且不得用项目名背书。页脚/致谢页处理同 MIT。

### 1.5 署名救不了的三类

- **NC（非商业）**：VoxBlink2 的 CC BY-NC-SA 4.0——商用本身被禁，署名再全也不行。
- **数据集自定义禁商用**：CN-Celeb「No commerical usage is permitted」——同上。
- **GPL/AGPL 代码**：simple_diarizer（GPL-3.0）、LinTO（AGPL-3.0）——义务是源码公开，署名不替代（11 路已核，本路不展开）。

---

## 2. WeSpeaker 逐件核

### 2.1 代码——✅ Apache-2.0

仓库许可标注 Apache-2.0，README badge 同（A/B，https://raw.githubusercontent.com/Aurora1818/wespeaker/master/README.md 为镜像转引，官方仓 https://github.com/wenet-e2e/wespeaker ，2026-12-25 查）。署名义务按 §1.2。

### 2.2 权重总规则——跟训练集许可走（关键原文）

> "The pretrained model in WeNet follows the license of it's corresponding dataset. For example, the pretrained model on VoxCeleb follows `Creative Commons Attribution 4.0 International License.`, since it is used as license of the VoxCeleb dataset"
> — 官方 `docs/pretrained.md`，https://github.com/wenet-e2e/wespeaker/blob/master/docs/pretrained.md （10 路 A 级核到原文，2026-12-25 查；本路经 DeepWiki 转引复核一致：https://deepwiki.com/wenet-e2e/wespeaker/4.2-pretrained-models ，2026-12-25 查）

推论：**不能说「用 WeSpeaker 所以可商用」，必须锁死具体权重文件**。同一管线换权重，结论翻转。以下逐组判。

### 2.3 VoxCeleb 线（非中文）——✅ CC BY-4.0，署名即可商用

成员（10 路清单，A）：ResNet34/152/221/293（多为 _LM 大间隔微调版）、CAM++ / CAM++_LM、ECAPA512 / ECAPA1024（±_LM）、Gemini_DFResnet114_LM、ReDimNet2B6_LM（仅 HF、仅 .pt）。

逐件证据：

| 零件 | 许可证据 | 强度数据（数据集口径） |
|---|---|---|
| ResNet34_LM | 官方 HF 卡 `license: cc-by-4.0`，训练于 VoxCeleb2 dev、5994 说话人（B，https://huggingface.co/pyannote/wespeaker-voxceleb-resnet34-LM/blob/main/README.md 包装卡引官方原话，2026-12-25 查） | VoxCeleb1-O EER 0.867%（base）→ LM+AS-Norm 0.723%（B，官方模型卡，10 路） |
| ResNet293_LM | 官方 HF 卡 `license: cc-by-4.0`、`language: en`，VoxCeleb2 Dev 训练（B，https://huggingface.co/Wespeaker/wespeaker-voxceleb-resnet293-LM/blob/main/README.md ，2026-12-25 查） | VoxCeleb1-O-clean EER 0.595%（base 口径，同卡） |
| CAM++（VoxCeleb） | 按总规则 CC BY-4.0；第三方 NOTICE 实例同此标注（C，https://github.com/CapSoftware/Cap/blob/main/apps/desktop-gpui/licenses/wespeaker-campplus/NOTICE.txt ，2026-12-25 查） | VoxCeleb EER：base 0.803% → LM 0.707% → AS-Norm+LM 0.659%（C 转引官方 recipe，https://deepwiki.com/wenet-e2e/wespeaker/4.2-pretrained-models ，2026-12-25 查） |
| ECAPA512/1024（±_LM） | 按总规则 CC BY-4.0；再分发清单标 cc-by-4.0、192 维（C，https://pypi.org/project/speakeronnx/0.0.2a3/ ，2026-12-25 查） | ECAPA-TDNN-1024 VoxCeleb EER：base 0.856% → LM 0.798% → AS-Norm+LM 0.728%（C，同上 DeepWiki 转引） |
| ResNet152/221_LM、Gemini_DFResnet114_LM | 按总规则 CC BY-4.0；逐件模型卡本路未逐一打开，属总规则推定 | 查不到逐件 EER 原文（本路未核，不编） |
| ReDimNet2B6_LM | 按总规则推定 CC BY-4.0，但仅 .pt 无 ONNX，部署形态差 | 查不到 |

署名义务：CC BY-4.0 全套（§1.1）。注意常见误标：多个下游把这批权重写成 Apache-2.0（那是代码许可），已有下游专门纠正此误（C，https://huggingface.co/cstr/wespeaker-resnet34-lm-GGUF/blob/main/README.md ，2026-12-25 查）。cat哥的页脚/致谢页必须写 CC BY-4.0，不能跟着误标写 Apache。

体积（10 路 B 级）：ResNet34_LM ONNX 26.5MB、CAM++ 约 29.3MB，1–2 核 Serverless 友好；152/221/293 档 79–114MB 无必要。

**残余风险（数据层）**：VoxCeleb 数据集页原文（A，https://mm.kaist.ac.kr/datasets/voxceleb ，2026-12-25 查）：

> "The VoxCeleb dataset is available to download for research purposes under a Creative Commons Attribution 4.0 International License. The copyright remains with the original owners of the video."

即 CC BY 授予的是数据集汇编/标注层权利，原始视频版权在原主，且有 "for research purposes" 表述。权重沿用 CC BY 是 WeSpeaker 与 pyannote 的公开主张（B），无判例背书。署名满足的是 CC BY 条件，不消除这一层。风险等级本路判为「行业普遍采用、主张链完整、但非零」；若法务口径要求零风险，这批权重与 SpeechBrain 权重一起出局（见 §3.3）。

### 2.4 CNCeleb 线（中文）——❌ 禁商用，署名无效

成员：ResNet34 / ResNet34_LM（CN 标注），且是官方 CLI/Python 包的中文默认：`load_model('chinese')` 默认下载此权重（A，10 路核 `docs/python_package.md`）。

CN-Celeb 数据集页原文（A，http://www.cslt.org/mediawiki/index.php?title=CN-Celeb&direction=next&oldid=34234 ，10 路 2026-12-25 查；本路搜索未再直达该页，沿用 10 路 A 级记录）：

> "All the resources contained in the database are free for research institutes and individuals."
> "**No commerical usage is permitted**."（原文拼写如此）

按总规则权重跟随此许可 → 禁商用。混淆源警告：个别聚合页把 CN-Celeb 标为 CC BY-SA 4.0（C，如 FlagEval 页 https://flageval.baai.ac.cn/docs/en/audio/Speaker-Recognition/Speaker-Recognition.html 标 "Attribution-ShareAlike 4.0 International"，2026-12-25 查），与清华 CSLT 官方页冲突，商用硬门槛下以官方页为准。**配置层必须封死中文默认下载路径**，否则「先跑 demo」就会把禁商用权重带进生产。

其强度数字（仅说明中文任务量级，不可部署）：CNCeleb ResNet34 EER 7.134%（base）→ LM+AS-Norm 6.492%（C 转引，10 路）。

### 2.5 VoxBlink2 线（多语言，含中文成分）——❌ CC BY-NC-SA 4.0 禁商用

成员：SimAMResNet34/100 纯预训练版 + VoxCeleb2 微调版。数据集许可原文（B，https://huggingface.co/datasets/adollahamini1998/ScriptsForVoxBlink2 ，2026-12-25 查）：

> "The dataset is licensed under the **CC BY-NC-SA 4.0** license. This means that you can share and adapt the dataset for non-commercial purposes as long as you provide appropriate attribution and distribute your contributions under the same license."

微调版含 NC 预训练成分，按总规则仍禁商用，下游适配者亦如此标注（C，https://huggingface.co/hencohen83/wespeaker-samresnet100-voxblink2-qnn-sm8750 ，2026-12-25 查）。这是跨语言能力最强的一组（VoxBlink2 含中文等多语言说话人），恰好不能用——「最强的不能用」是 WeSpeaker 路线的核心尴尬，署名救不了 NC。

### 2.6 混合/SSL 线——❌/⚠️ 不放行

- W2V-BERT2.0-MFA：训练集标注 VoxCeleb + VoxBlink2，含 NC 成分 → 禁商用（A 清单，10 路）。
- W2V-BERT2.0（纯 Vox 标注）、ECAPA512_DINO（自监督）：SSL 前端预训练数据许可原文**查不到**（10 路、本路均未核到）→ 硬门槛不放行。且仅 .pt、无 ONNX。

### 2.7 借道入口（官方 CLI 内置）——非 WeSpeaker 零件，另路判定

`--campplus` / `--eres2net` 指向 DAMO 的 `speech_campplus_sv_zh-cn_16k-common` / `speech_eres2net_sv_zh-cn_16k-common`（A，10 路）。这是 3D-Speaker 中文权重，许可归 06 路判定，本路不重复放行；只提醒：走这条路时 WeSpeaker 只剩脚手架，价值判定见 §5。

---

## 3. SpeechBrain 逐件核

### 3.1 代码——✅ Apache-2.0

官方仓库与文档原文（A，https://github.com/speechbrain/speechbrain ，2026-12-25 查）：

> "SpeechBrain is released under the Apache License, version 2.0… You are free to redistribute SpeechBrain for both free and commercial purposes, with the condition of retaining license headers."

署名义务按 §1.2（保留许可头、再分发给许可副本）。

### 3.2 三件 VoxCeleb embedding 权重——✅ 模型卡 Apache-2.0

| 零件 | 许可原文（模型卡元数据） | 训练数据 | 强度（数据集口径） |
|---|---|---|---|
| `speechbrain/spkrec-ecapa-voxceleb`（ECAPA-TDNN，192 维） | `license: apache-2.0`、`language: en`、`datasets: voxceleb`（A，https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb/blob/main/README.md ，2026-12-25 查） | VoxCeleb1+2 训练集（同卡原文 "It is trained on Voxceleb 1+ Voxceleb2 training data."） | VoxCeleb1-test（Cleaned）EER：模型卡不同版本出现 0.80% 与 0.69% 两数（05-03-21 release，A，同上及 https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb/raw/main/README.md ，2026-12-25 查）；两数口径差异卡内未说明，引用时须注明版本，不可混引 |
| `speechbrain/spkrec-xvect-voxceleb`（TDNN x-vector） | `license: apache-2.0`、`datasets: voxceleb`（A，https://huggingface.co/speechbrain/spkrec-xvect-voxceleb/blob/main/README.md ，2026-12-25 查） | VoxCeleb1+2 | VoxCeleb1-test（Cleaned）EER 3.2%（05-03-21，A，同卡）——代际明显落后，只作基线 |
| `speechbrain/spkrec-resnet-voxceleb`（ResNet TDNN） | `license: apache-2.0`、`datasets: voxceleb`（A，https://huggingface.co/speechbrain/spkrec-resnet-voxceleb/blob/main/README.md ，2026-12-25 查） | VoxCeleb1+2 | 逐件 EER 原文本路搜索未取到，查不到（不编） |

三件共同点：模型卡均声明对其他数据集性能不作保证（"The SpeechBrain team does not provide any warranty on the performance achieved by this model when used on other datasets."，A）。中文 DER/EER 官方**查不到**；ECAPA 卡自标 `language: en`。

署名义务：Apache-2.0（§1.2）。模型卡另给出引用方式（ECAPA-TDNN 原论文 + SpeechBrain 论文 BibTeX，A）——这是学术引用请求，不是 Apache 的法律条件；页脚署名时写项目名 + 链接即可满足 cat哥的自愿署名，致谢页可附引用。

体积：ECAPA 20.8M 参数、fp32 约 83MB 为参数量推算（11 路 B 级），第三方 fp16 ONNX 约 42.3MB（B）；官方无 ONNX 发布、无 CPU RTF 数据，查不到。比 WeSpeaker ResNet34_LM（26.5MB ONNX 现成）部署形态差一截。

### 3.3 SpeechBrain 权重的残余风险——与 WeSpeaker 同源、表述不同

SpeechBrain 模型卡把 VoxCeleb 训练的权重直接标 Apache-2.0，未说明训练数据（CC BY-4.0 + 原始视频版权保留 + "for research purposes"，见 §2.3 数据集页原文）与 Apache 授权之间的权利链。两种读法：

- 宽松读法：权重是 SpeechBrain 自己的作品，以 Apache 授权，cat哥按 Apache 用即可，数据层风险在上游。
- 严格读法：上游无权把含第三方权利成分的产物以 Apache 全量授权，下游仍暴露于数据层主张。

本路不裁决法理，只标注：**SpeechBrain 的署名义务更轻，但权利链透明度反而不如 WeSpeaker**（WeSpeaker 至少明说权重跟数据集许可、把 CC BY 条件摆在台面）。若法务对 VoxCeleb 数据层取严格口径，两家权重同出局；取行业通行口径，两家都可用，WeSpeaker 的署名动作更明确、SpeechBrain 的更省事。

### 3.4 SpeechBrain 的分离 recipe——代码可用，数字不可用

`recipes/AMI/Diarization` 为研究脚本（ECAPA/x-vector + 谱聚类，另有 AHC/k-means/PLDA 后端），代码 Apache-2.0 可借鉴/复用；但其流传 DER（AMI 1.78–4.03% 等）为 **oracle 语音标签 + 0.25s collar + 忽略重叠**口径（11 路核），只测聚类质量，与全自动 DER 差一个数量级，**禁止拿来估生产效果**。VAD 不在管线内，重叠单标签。全自动 DER（任何语言）官方查不到。

### 3.5 SpeechBrain 有无中文零件——没有

本路与 11 路均未检索到 SpeechBrain 官方中文说话人权重；其说话人模型线即上述三件 VoxCeleb 英文权重。中文边界在 SpeechBrain 不是「禁商用」，是「不存在」——想用中文只能自训（代码 Apache 允许自训，数据与算力自担，超出选型拼装范围）。

---

## 4. 中文权重禁商用边界汇总

| 权重 | 中文相关性 | 许可 | 署名能否解锁商用 |
|---|---|---|---|
| WeSpeaker CNCeleb ResNet34/LM | 中文训练、官方中文默认 | CN-Celeb 自定义：禁商用（A 原文 §2.4） | ❌ 不能 |
| WeSpeaker VoxBlink2 SimAM34/100（纯版+微调版） | 多语言含中文、最强 | CC BY-NC-SA 4.0（B 原文 §2.5） | ❌ 不能（NC+SA 双重） |
| WeSpeaker W2V-BERT2.0-MFA | 含 VoxBlink2 | 含 NC 成分 | ❌ 不能 |
| WeSpeaker VoxCeleb 全线 | 英文训练 | CC BY-4.0 | ✅ 能（署名+许可链接+标改动） |
| SpeechBrain ECAPA/xvect/ResNet | 英文训练，卡标 en | Apache-2.0（模型卡） | ✅ 能（再分发保留声明；页脚自愿） |
| SpeechBrain 中文权重 | — | 不存在 | — |

边界动作清单（落地硬约束）：

1. 生产配置锁死权重文件名+哈希，封死 `load_model('chinese')`、`--language chinese`、`--vblinkp/--vblinkf` 等默认/开关路径进生产。
2. 内网预置权重，禁止运行时自动下载（自动下载既违反内网不出网，又可能拉错权重）。
3. 微调洗白不采信：以 CNCeleb/VoxBlink2 权重初始化再用自有数据微调，禁商用成分是否消除无公开依据，硬门槛下按仍禁处理。以 VoxCeleb CC BY 权重为初始化用自有中文数据微调，产物按 CC BY 署名条件走（改动须标明），这条是合法的中文增强路径，但属训练工程。
4. 聚合站/镜像的许可标注（如 CN-Celeb 标 CC BY-SA、WeSpeaker 权重标 Apache）一律不作放行依据，只认官方原文。

---

## 5. 拼装纯分离管线：合法性与价值

### 5.1 目标形态

```
音频 → [MIT segmentation 或 VAD] → 切窗 → [embedding] → [聚类] → 合并/后处理 → 说话人时间段
```

逐件许可与署名义务：

| 工位 | 候选零件 | 许可（原文） | 署名义务 |
|---|---|---|---|
| 分割（segmentation） | pyannote/segmentation-3.0 | MIT，模型卡 `license: mit`，原文 "Though this model uses MIT license and will always remain open-source…"（A，https://huggingface.co/pyannote/segmentation-3.0/blob/main/README.md ，2026-12-25 查）；版权行 Copyright (c) 2023 CNRS（B，https://huggingface.co/FluidInference/speaker-diarization-coreml/blob/main/NOTICE.md 转引，2026-12-25 查） | 分发时随附版权行+MIT 全文（§1.3）；HF 官方仓 gated 需接受使用条件才能下载（A，同卡），但许可本身是 MIT——下载渠道条件与许可义务分开，内网预置后不再触发 |
| VAD（分割的轻量替代） | Silero-VAD | MIT，原文 "Published under permissive license (MIT) Silero VAD has zero strings attached"（A/B，https://github.com/snakers4/silero-vad ，2026-12-25 查）；版权行 Copyright (c) 2020-present Silero Team | 同 MIT |
| embedding | WeSpeaker VoxCeleb 线（CC BY-4.0）或 SpeechBrain ECAPA（Apache-2.0） | 见 §2.3 / §3.2 | CC BY 全套 / Apache 保留声明 |
| 聚类 | scikit-learn 谱聚类（BSD-3-Clause，A §1.4）；或 VBx（Apache-2.0，README 原文 "Licensed under the Apache License, Version 2.0"，A，https://github.com/BUTSpeechFIT/VBx ，2026-12-25 查）；或自写 AHC/谱聚类 | 均宽松许可 | 保留声明；VBx 另注意其 PLDA 参数若取自 pyannote community-1 分发件则为 CC BY-4.0（C，https://huggingface.co/grikdotnet/Pyannote-Community-1-PLDA-VBx ，2026-12-25 查），与 VBx 代码 Apache 分开——用 PLDA 参数就要加 CC BY 署名，自己训 PLDA 则无此义务 |

**合法性判定：成立。** 四工位许可（MIT + CC BY/Apache + BSD/Apache）组合无冲突：无 copyleft 传染、无 NC、无 SA 要求自有代码开源。CC BY 只要求署名，不要求衍生作品同许可；Apache/MIT/BSD 均允许闭源商用。唯一注意：拼装中若抄入 simple_diarizer（GPL-3.0）或 LinTO（AGPL-3.0）的代码，合法性即被污染——拼装思路可借，代码自写或用上述宽松件。

### 5.2 价值判定：分割件强、embedding 件弱、整管线备选

**分割件是这条拼装线最有价值的一件**：pyannote/segmentation-3.0 训练集含 AISHELL、AliMeeting（及 AMI、AVA-AVD、DIHARD、Ego4D、MSDWild、REPERE、VoxConverse，A，模型卡原文 §5.1），即中文会议的语音活动/重叠/说话人变换检测有中文训练成分，且 powerset 输出（7 类含双人重叠类，A，同卡）天然处理重叠——这正是 WeSpeaker/SpeechBrain 自家管线缺的（VAD+单标签窗聚类，重叠必错一人）。MIT 许可使它可单独借入任何管线，包括与中文 embedding 主线搭配。

**embedding 件是短板**：可商用的全是英文 VoxCeleb 训练。强度证据只有英文口径：

- WeSpeaker 管线 VoxConverse（英文 YouTube 野外）系统口径：Silero-VAD v5.1 + UMAP/HDBSCAN，dev DER 5.4% / test 7.3%（C 转引官方 v2 recipe，collar/overlap 计分查不到，10 路）；谱聚类版 dev 6.3% / test 8.8%（同口径）。
- SpeechBrain 无全自动 DER 可引（oracle 口径，§3.4）；ECAPA 只有 VoxCeleb1-test EER 0.69%/0.80%（版本两数，§3.2）。
- 中文 DER：两家官方均**查不到**。第三方警告英文默认 embedding 在非英文语音上少检说话人（C，10 路引 visioforge 文档）。

**整管线判定**：

- 英文/多语言野外场景：WeSpeaker ResNet34_LM（或 CAM++）+ segmentation-3.0 + 谱聚类/VBx 是合法、体积小（embedding ONNX 约 26.5MB + 分割件数 MB 级）、无人数硬上限的可用拼装，值得作英文线或兜底线。
- 中文为主场景：embedding 英文训练是未测风险，未经自建中文标注集实测 DER 不得作主线放行；其合理定位是 (a) 对照基线、(b) 分割件单独借用、(c) 以 CC BY 权重为初始化自有中文数据微调的合法起点（训练工程，另行决策）。
- SpeechBrain ECAPA 在拼装中的增量价值低于 WeSpeaker 线：同为英文 embedding，WeSpeaker 有 ONNX 现成、体积更小、EER 同级（VoxCeleb1-O 0.723% LM+AS-Norm vs ECAPA VoxCeleb1-test 0.69%/0.80%，口径不完全一致不可细比）；SpeechBrain 的优势只有 Apache 署名更轻。若已决定页脚署名，CC BY 与 Apache 的义务差对 cat哥近乎为零，选 WeSpeaker 线更划算。ECAPA 保留为许可口径最保守时的备选（模型卡 Apache 明示）。

### 5.3 工程量（拼装本身）

天级：前端 fbank 对齐（与权重训练前端不一致 embedding 直接废，需与官方 infer 示例对拍）、切窗策略（WeSpeaker recipe 默认 1.5s 窗/0.75s 步进为 C 级转述，10 路标注未 A 级复核）、聚类人数估计调参、长音频分块跨块对齐、与 ASR 时间戳对齐。周级：中文 DER 自测与阈值标定——这是放行前置条件，不是可选项。官方 Python 包（PyTorch 全家桶+自动下载）不进生产，走 ONNX 自组。

---

## 6. 页脚文案要点

原则：页脚一行短署名（满足 CC BY 的「appropriate credit + 许可链接」在页面场景的合理方式）+ 致谢/开源许可页全文（满足 MIT/BSD/Apache 的声明保留与 CC BY 的改动标明）。只写页脚不写致谢页，在再分发场景不够；只写致谢页不写页脚，CC BY 的显著性打折。cat哥愿意页脚署名，两层都做成本最低。

### 6.1 页脚短文案（按实际选件三选一，勿全堆）

方案 A（WeSpeaker embedding + pyannote 分割，推荐拼装）：

> 说话人分离基于 WeSpeaker ResNet34-LM（VoxCeleb 训练，CC BY 4.0）与 pyannote segmentation-3.0（MIT）。详见[开源许可]。

英文并行版（若产品有英文界面）：

> Speaker diarization uses WeSpeaker ResNet34-LM (trained on VoxCeleb, CC BY 4.0) and pyannote segmentation-3.0 (MIT). See [Open Source Licenses].

方案 B（SpeechBrain ECAPA + Silero-VAD）：

> 说话人分离基于 SpeechBrain ECAPA-TDNN 与 Silero VAD。详见[开源许可]。

（Apache/MIT 不强制页脚，此为自愿致谢；写了就写准项目名。）

方案 C（仅借分割件、embedding 为他路中文权重）：页脚只署名实际用件，embedding 的署名按其所属路文案合并，避免署名未用之件或漏署已用之件。

### 6.2 致谢/开源许可页必备要素（逐件）

每件一行要素齐全：**作品名 + 作者/项目 + 来源链接 + 许可名 + 许可链接 + 改动标明**。模板：

> **WeSpeaker ResNet34-LM** — WeSpeaker 项目（WeNet 社区），https://github.com/wenet-e2e/wespeaker ；权重训练于 VoxCeleb 数据集，依 WeSpeaker 官方声明随数据集许可，以 Creative Commons Attribution 4.0 International（CC BY 4.0，https://creativecommons.org/licenses/by/4.0/）许可。改动：转换为 ONNX 格式部署，权重数值未修改（若量化/微调，如实改写此句）。VoxCeleb 数据集版权归原始视频权利人，见 https://mm.kaist.ac.kr/datasets/voxceleb 。
>
> **pyannote segmentation-3.0** — Copyright (c) 2023 CNRS，https://huggingface.co/pyannote/segmentation-3.0 ，MIT License（附全文）。改动：无 / ONNX 转换（如实填写）。
>
> **Silero VAD** — Copyright (c) 2020-present Silero Team，https://github.com/snakers4/silero-vad ，MIT License（附全文）。
>
> **SpeechBrain ECAPA-TDNN**（若用）— SpeechBrain 团队，https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb ，Apache License 2.0（附全文或链接随包许可）。改动：无 / ONNX 转换。
>
> **scikit-learn / VBx**（按实际聚类件）— BSD-3-Clause / Apache-2.0，保留版权声明与许可全文。

### 6.3 文案红线

1. 不暗示背书：禁用「WeSpeaker 官方推荐/合作/认证」类表述（CC BY 明文禁止暗示 licensor 背书）。
2. 许可名写准：WeSpeaker 权重是 CC BY 4.0 不是 Apache-2.0；SpeechBrain 权重是 Apache-2.0；分割件是 MIT。写错许可名等于署名不合格。
3. 改动如实标：ONNX 转换、量化、微调、前端改动逐项写；未改动写「未修改」。CC BY 要求标明是否修改，Apache 要求修改文件带声明——一句「改动：…」同时满足。
4. 再分发时随包附许可全文：客户端/SDK/镜像内放 LICENSES/NOTICE 文件，页脚与致谢页不能替代随包文本（Apache §4(a)、MIT 条件、CC BY 许可文本/URI 要求）。
5. 署名对象跟随实际部署权重：换权重（如 ResNet34_LM→CAM++、WeSpeaker→ECAPA）必须同步改页脚与致谢页，署名与部署不一致是合规事故。
6. 保留上游随附声明：上游包内若有 NOTICE/版权行，原样保留，不删改。

---

## 7. 硬伤与未核实项

### 硬伤

1. **中文 embedding 在两家均无可商用解**：WeSpeaker 中文/多语言权重禁商用（署名无效），SpeechBrain 无中文权重。中文主线不能建在这两家 embedding 上。
2. **VoxCeleb 数据层残余风险**：CC BY + "for research purposes" + 原始视频版权保留（A 原文）；两家权重放行均依赖上游主张链，无判例。署名不消除此层。
3. **中文 DER 零官方证据**：可商用配置（英文 embedding 跑中文）效果未证，须自测；WeSpeaker DER 仅英文 VoxConverse 且 collar 口径查不到，SpeechBrain DER 为 oracle 口径不可用。
4. **中文默认即违规**：WeSpeaker `load_model('chinese')` 默认禁商用权重，配置层不封死即事故。
5. **重叠处理靠外借**：两家自家管线无重叠建模；拼装线靠 pyannote segmentation-3.0 的 powerset 输出补齐，聚类/后处理须配合重叠段设计（双标签段如何进 embedding 聚类是自研项）。
6. **部署形态**：官方包重（PyTorch+自动下载），须 ONNX 自组；SpeechBrain 无官方 ONNX，转换与对拍自担。

### 未核实项（查不到，禁止当结论用）

- WeSpeaker ResNet152/221_LM、Gemini_DFResnet114_LM、ReDimNet2B6_LM 逐件模型卡许可字段与 EER 原文：本路未逐一打开，按总规则推定 CC BY-4.0，落地选件时补核该件模型卡。
- W2V-BERT2.0（纯 Vox）、ECAPA512_DINO 的 SSL 前端预训练数据许可：查不到，未放行。
- SpeechBrain ResNet 权重 EER 原文：查不到。
- SpeechBrain ECAPA 模型卡 EER 0.69% 与 0.80% 两数的版本/口径差异：卡内未说明，查不到解释。
- WeSpeaker VoxConverse v2 DER 的 collar、overlap 计分、所用 embedding 版本：查不到（10 路同）。
- pyannote segmentation-3.0 官方仓 gated 使用条件的具体条款文本：本路只核到模型卡「需接受 user conditions」与 MIT 许可并存，条件全文未打开；下载前须读并留档，确认与 MIT 无额外商用限制冲突。
- VBx 自带 PLDA/x-vector 参数的许可：代码 Apache 已核，参数文件许可本路未逐件核；若用 community-1 分发的 PLDA 参数则为 CC BY-4.0（C 级），落地前补核参数来源。
- 1–2 核 CPU 上各 embedding 的真实 RTF/内存：未实测（本路不跑模型），官方无此口径数据。
- 英文 embedding 在中文会议的 DER/EER：无官方数字，查不到，须自测。

## 来源清单（均 2026-12-25 查）

- 许可原文：https://opensource.org/license/Apache-2.0 ；https://opensource.org/license/mit ；CC BY-4.0 法律文本转引 https://plus.empa.ch/smar-conferences-data/SMAR_2019_Proceedings/Inhalt/by-4-0.pdf ；scikit-learn 谱聚类 SPDX 头 https://raw.githubusercontent.com/scikit-learn/scikit-learn/main/sklearn/cluster/_spectral.py
- WeSpeaker：https://github.com/wenet-e2e/wespeaker ；https://github.com/wenet-e2e/wespeaker/blob/master/docs/pretrained.md ；https://huggingface.co/pyannote/wespeaker-voxceleb-resnet34-LM/blob/main/README.md ；https://huggingface.co/Wespeaker/wespeaker-voxceleb-resnet293-LM/blob/main/README.md ；https://deepwiki.com/wenet-e2e/wespeaker/4.2-pretrained-models （C 转引）；https://huggingface.co/cstr/wespeaker-resnet34-lm-GGUF/blob/main/README.md （C，下游纠误）；https://pypi.org/project/speakeronnx/0.0.2a3/ （C 再分发清单）
- 数据集：https://mm.kaist.ac.kr/datasets/voxceleb ；http://www.cslt.org/mediawiki/index.php?title=CN-Celeb&direction=next&oldid=34234 （10 路 A 级记录）；https://huggingface.co/datasets/adollahamini1998/ScriptsForVoxBlink2 ；https://flageval.baai.ac.cn/docs/en/audio/Speaker-Recognition/Speaker-Recognition.html （C，冲突标注示例）
- SpeechBrain：https://github.com/speechbrain/speechbrain ；https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb/blob/main/README.md ；https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb/raw/main/README.md ；https://huggingface.co/speechbrain/spkrec-xvect-voxceleb/blob/main/README.md ；https://huggingface.co/speechbrain/spkrec-resnet-voxceleb/blob/main/README.md
- 拼装零件：https://huggingface.co/pyannote/segmentation-3.0/blob/main/README.md ；https://github.com/snakers4/silero-vad ；https://github.com/BUTSpeechFIT/VBx ；https://huggingface.co/FluidInference/speaker-diarization-coreml/blob/main/NOTICE.md （B，版权行转引）；https://huggingface.co/grikdotnet/Pyannote-Community-1-PLDA-VBx （C，PLDA 参数许可线索）
- 复核底稿：`commercial/10-wespeaker.md`、`commercial/11-speechbrain-others.md`（2026-12-25）
