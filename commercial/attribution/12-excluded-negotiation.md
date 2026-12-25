# 12 排除清单与谈判路径：页脚署名也救不了的说话人分离模型

> 路线：「署名即可商用」深研第 12 路。问题：cat哥愿意在收费网站页脚/固定页面署名，哪些模型这样也救不了？若要买商用授权，找谁谈、谈什么、谈不下来怎么办？
> 范围：纯桌面核查，未跑模型、未下权重、不碰 sensevoice-c99。复核并引用 `commercial/01–18` 已有避雷结论（尤其 08 Falcon、09 Sortformer、10 WeSpeaker、11 SpeechBrain 等、12 NeMo MSDD、13 EEND、REPORT 避雷清单），新增核查 reverb-diarization、DiariZen 权利链与各家公开谈判渠道。
> 全部 URL 于 **2026-12-25** 访问/检索。代码许可与权重许可**分开**判。价格只写公开可核的，查不到明写查不到，不编。本文是工程层面的许可原文直读，**不是法务意见**；真正签约前须法务过合同原文。

---

## 0. 一句话结论

**页脚署名只能满足「署名义务」，不能把「非商用/未授权/专有/ copyleft 源码公开义务」变成商用授权。** 以下各家出局原因分五类，署名对前四类毫无作用，第五类（SpeechBrain）则根本不是许可问题：

| 类别 | 为什么署名救不了 | 代表 |
|---|---|---|
| **A. NC 明文禁商用** | CC BY-NC 的 BY（署名）与 NC（非商用）是并列条件，满足 BY 不豁免 NC；付费 Serverless 正是 NC 定义排除的用途 | DiariZen 权重、Sortformer v1、WeSpeaker CNCeleb/VoxBlink2 线、reverb-diarization（Rev 自有 Non-Production 许可） |
| **B. 无授权/许可不明** | 没有 LICENSE = 默认保留所有权利；署名不是授权，权利人没给的权利写多少致谢都不产生 | LS-EEND/FS-EEND 权重、EEND-EDA/GLA/TA/M2F/NTT（多为无公开权重）、NeMo MSDD 本体（只有 NGC 条款、无商用明说） |
| **C. 专有付费** | 免费层只给非商用/试用，商用权本身就是商品，须付费+签约；署名不在对价里 | Picovoice Falcon |
| **D. Copyleft** | GPL/AGPL 允许商用，但对价是（网络）分发时公开对应源码，不是署名；页脚一行字不履行源码义务 | simple_diarizer（GPL-3.0）、LinTO-diarization（AGPL-3.0） |
| **E. 技术出局、许可干净** | 署名/附文能满足许可，但救不了精度口径与中文证据；买授权也买不到不存在的产品 | SpeechBrain 整套（Apache-2.0，oracle 口径、英文训练） |

**谈判价值排序（先说结论）**：真正值得花谈判成本的只有两家——**Picovoice Falcon**（有公开价锚、产品现成，谈的是离线校验与配额）和 **Rev Reverb**（有公开联系邮箱与自托管价锚，谈的是纯分离拆分与中文）。**LS-EEND** 值得发一封索权邮件（成本低、形态最适配 Serverless），但数据传导大概率谈不干净。**DiariZen / WeSpeaker 中文线 / Sortformer v1 / NeMo MSDD** 谈判的本质是请权利人替训练数据权利链兜底，且同生态都有免费可商用的后继/替代（Nemotron-3、Sortformer v2、CAM++、pyannote community-1），**不值得谈，直接换**。EEND 其余各家无权重可买，谈的是定制开发而非授权。SpeechBrain 无需谈。GPL/AGPL 两家是薄封装，自研重写比买豁免便宜。

---

## 1. 通用原理：署名在许可里到底是什么

以 CC BY-NC 4.0 原文为例（https://creativecommons.org/licenses/by-nc/4.0/legalcode.en ，2026-12-25 访问；09 路已逐条核）：

- §2(a)(1) 授权范围本身就限定为 *“for NonCommercial purposes only”*；
- §1(i) 定义 *“NonCommercial means not primarily intended for or directed towards commercial advantage or monetary compensation”*——cat哥的付费服务正落在此定义内；
- §3(a) 的署名是 Share 时的**附加条件**，不是购买商用权的对价。

即：**署名是「用了要致谢」，不是「致谢了就能用」。** 对 NC 许可，页脚写得再规范，也只是把侵权行为署了名。同理：

- **CC BY-NC-SA 4.0**（VoxBlink2 线）：NC 之外还有 SA——Share 改编物须同许可分发，署名同样救不了（https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.en ，2026-12-25 访问）。
- **无许可文件**：著作权默认保留所有权利（all rights reserved），公开可下载 ≠ 授权使用，更 ≠ 商用授权。
- **GPL-3.0/AGPL-3.0**：商用本身不禁，但分发（AGPL 另加网络交互，§13）触发对应源码公开义务；保留版权声明（近似署名）只是其中一小条，不能替代源码交付。
- **专有许可**（Falcon、Rev）：权利范围以合同为准，公开条款没给的（商用、离线、转供）只能靠签约取得。

还有一层所有 NC/未授权家共同的坑：**训练数据权利链**。权重作者能卖的只有自己那部分权利；若权重因训练集（LDC 语料、YouTube 视频、名人音频、research-only 数据集）被定为 NC，单找权重作者签约、对方若不能就数据传导给出书面保证与赔偿（indemnity），买到的仍是半张纸。谈判要点里必须单列此项（见 §4）。

---

## 2. 逐家：署名救不了的原文原因 + 谈判路径 + 替代

### 2.1 DiariZen（BUT Speech@FIT）——权重 CC BY-NC 4.0，数据传导型 NC

**代码/权重分开**：

- 代码 MIT（模型卡原文 *“Source code: MIT”*）——可商用，保留声明即可，署名在这里有效。
- 权重 CC BY-NC 4.0（base/large s80/v2/mlc 各档一致），模型卡原文三行：*“Model weights: CC BY-NC 4.0 (non-commercial). Rationale: some training datasets are research-only or non-commercial, so the released weights cannot be used commercially.”* 且加载提示 *“please ensure non-commercial usage”*。
  - https://huggingface.co/BUT-FIT/diarizen-wavlm-large-s80-md/blob/main/README.md （2026-12-25 查，13 路同核）
  - https://huggingface.co/BUT-FIT/diarizen-wavlm-large-s80-md-v2 （2026-12-25 查）

**为什么署名救不了**：NC 是授权范围限定（§1），且官方已自认 NC 源于训练集 research-only/非商用——这不是作者随手选的许可，而是数据权利链传导的结果。中文 DER 再强（13 路：AISHELL-4 9.8%、AliMeeting 12.5%、RAMC 11.0%，collar=0）也进不了收费链路；量化/ONNX/CoreML 转换、微调衍生权重同受 NC 约束，转换仓亦如此标注。

**找谁谈**：权利方为布尔诺理工大学（Brno University of Technology）FIT 学院 BUT Speech@FIT 团队。公开渠道：团队主页 https://speech.fit.vut.cz/ （2026-12-25 查）；公开文献中出现过的团队邮箱 speech@fit.vutbr.cz（旧论文署名页，是否现行有效查不到，发送前须在主页复核）。**查不到** DiariZen 专设的商用授权邮箱、价目或双许可（dual licensing）说明。

**谈判要点（若执意谈）**：①对方能否就训练集传导给出书面商用保证——这是生死项，高校团队通常无权替 AMI/AISHELL-4/AliMeeting/NOTSOFAR-1/MSDWild/DIHARD3/RAMC/VoxConverse 等各数据集权利方放行，大概率只能谈「用干净数据重训一版」的研究合作，而非现成权重授权；②若走重训合作，须写清数据清单与各自许可、交付权重的所有权/独占性、SaaS 与分发（镜像/私有化交付）范围、地域与期限、费用构成（研究经费/里程碑/版税）；③价格量级：**公开信息查不到**，不编。

**谈不下来替代**（默认路径）：精度标尺继续用 DiariZen 离线对照（非商用研究用途在 NC 内）；生产用 Nemotron-3（OpenMDW-1.1）或 pyannote community-1（CC-BY-4.0，署名即合规）+ 自组 VBx；或借其 MIT 代码与 recipe、用商用干净数据自训（自研项目，非选型）。

**判定：不谈。** 谈判标的（现成权重商用权）权利人自己大概率给不出，替代品现成且免费。

### 2.2 Sortformer v1（NVIDIA）——CC BY-NC 4.0，但同厂后继免费可商用

**代码/权重分开**：NeMo 框架代码 Apache-2.0（12 路核）；v1 权重 `nvidia/diar_sortformer_4spk-v1` 卡 YAML `license: cc-by-nc-4.0`，卡尾原文 *“License to use this model is covered by the CC-BY-NC-4.0.”*（09 路终核）
- https://huggingface.co/nvidia/diar_sortformer_4spk-v1/blob/main/README.md （2026-12-25 查）

**为什么署名救不了**：同 §1，NC 限定授权范围；且 v1 另有离线时长受显存限、无中文评测等技术短板（09 路），即便授权免费也不该选。

**找谁谈**：权利方 NVIDIA Corporation。公开渠道只有 NVIDIA 企业销售/开发者门户一类通用入口（模型卡指向 developer.nvidia.com）；**查不到**针对 v1 单模型的商用授权邮箱、价目或双许可计划。NVIDIA 软件许可总览显示企业产品经渠道伙伴订阅销售（https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-licensing-overview-and-faq ，2026-12-25 查），那是 AI Enterprise 订阅体系，不是给旧 NC 权重开商用口的通道。

**谈判要点**：无要点——**不要谈**。同一厂商已免费放行更强的后继：v2 为 CC-BY-4.0（署名即合规，中文弱）、v2.1 为 NVIDIA Open Model License（可商用、带撤销/单方更新条款）、Nemotron-3 为 OpenMDW-1.1、8 人、中文 AliMeeting 近 6.40%/远 10.47%（09/04 路）。为被官方公告标注「已被后继替代」的 v1 付谈判成本，买到的还是 4 人硬顶的旧模型。

**替代**：Nemotron-3 主线；法务只认 CC 标准许可且 ≤4 人时 Sortformer v2（页脚署名+固定页五要素，见 01 路）。

### 2.3 WeSpeaker 中文线（CNCeleb / VoxBlink2）——代码干净，中文权重全雷

**代码/权重分开**（10 路逐权重终核）：

- 代码 Apache-2.0（https://github.com/wenet-e2e/wespeaker ，2026-12-25 查）；Silero-VAD 零件 MIT。这一层署名/附文有效。
- 官方总规则（`docs/pretrained.md` 原文）：*“The pretrained model in WeNet follows the license of it's corresponding dataset.”* 于是：
  - **CNCeleb 线**（ResNet34/34_LM，`load_model('chinese')` 默认）：CN-Celeb 数据集页原文 *“All the resources contained in the database are free for research institutes and individuals.”* / *“**No commerical usage is permitted**.”*（原文拼写如此）http://www.cslt.org/mediawiki/index.php?title=CN-Celeb&direction=next&oldid=34234 （2026-12-25 查，10 路）
  - **VoxBlink2 线**（SimAM-ResNet34/100 纯预训练版、VoxCeleb2 微调版、W2V-BERT2.0-MFA 混合版）：数据集 CC BY-NC-SA 4.0，原文 *“you can share and adapt the dataset for non-commercial purposes as long as you provide appropriate attribution and distribute your contributions under the same license”*；且只发布标注（YouTube 链接/时间戳/标签），音频权利由使用者自负。https://huggingface.co/datasets/adollahamini1998/ScriptsForVoxBlink2 （2026-12-25 查）
  - 对照：VoxCeleb 线 CC BY-4.0 可商用（署名合规），但英文训练、中文 DER 官方查不到（10 路）。

**为什么署名救不了**：CNCeleb 是数据集条款明文禁商用，VoxBlink2 是 NC+SA 双条件；WeSpeaker 作者自己已声明权重跟随数据集许可，即作者无权单方把中文权重改成可商用。微调/蒸馏洗不掉 NC 成分（无公开依据支持洗白，10 路同判）。个别聚合站把 CN-Celeb 标成 CC BY-SA 与清华官方页冲突，不可作放行依据。

**找谁谈**：要谈的对象不是 WeSpeaker（wenet-e2e），而是数据集权利方，且两条线各谈一家、都涉及第三方原始权利：

- CN-Celeb：清华大学 CSLT（Center for Speech and Language Technologies）。OpenSLR 数据集页公开联系人：Dong Wang（wangdong99@mails.tsinghua.edu.cn）、Lantian Li（lilt@cslt.org）等，地址 ROOM 1-303, BLDG FIT, CSLT, Tsinghua University。https://www.openslr.org/82/ （2026-12-25 查）**查不到**商用授权价目/流程；且语料为名人公开媒体音频，CSLT 能否就原始音视频权利给商用保证，须当面问清——大概率给不出完整保证。
- VoxBlink2：作者团队（武汉大学/昆山杜克大学等），数据集页公开邮箱 yuke.lin@dukekunshan.edu.cn、ming.li369@dukekunshan.edu.cn（原用途为视频权利方联系，见上 HF 页）。**查不到**商用授权渠道；其发布物仅为标注，YouTube 原始视频权利不在作者手里，商用保证结构性缺失。

**谈判要点（若执意谈）**：①授权标的究竟是数据集、已训权重还是两者——买数据集商用权≠已训权重自动洗白，须书面覆盖权重及其衍生（量化/微调）；②原始权利（名人肖像/声音、YouTube 频道）保证与赔偿由谁承担；③SaaS 推理、分发权重、私有化交付三档范围分别报价；④期限/地域/独占性。价格量级：**公开信息查不到**。

**替代**（默认路径）：中文 embedding 借 3D-Speaker CAM++ zh-en advanced（Apache 声明路径，01/03 路，逐权重原文落地前复核）或 sherpa 现有 CAM++；WeSpeaker 只留代码脚手架（谱聚类/VAD 拼装）或英文 Vox 权重作对照。**判定：不谈**——为 embedding 零件去谈两家数据集权利链，成本远超换零件。

### 2.4 NeMo MSDD 级联管线（NVIDIA）——不是 NC，是「未证明可商用」

**代码/权重分开**（12 路逐卡终核）：

- NeMo 框架代码 Apache-2.0；`titanet_large` CC-BY-4.0（HF 卡）/NeMo 许可（NGC 卡），可商用须署名；新版 VAD `Frame_VAD_Multilingual_MarbleNet_v2.0` 明说 *“ready for commercial use”* + NVIDIA Open Model License。
- **瓶颈件** `diar_msdd_telephonic`（内含一份 TitaNet-L 打包、不可拆）与旧版 `vad_multilingual_marblenet`：模型卡只有一句 *“License to use this model is covered by the NGC TERMS OF USE unless another License/Terms Of Use/EULA is clearly specified.”*，整卡无任何商用授权语句。https://catalog.ngc.nvidia.com/orgs/nvidia/nemo/models/diar_msdd_telephonic/- （2026-12-25 查）
- NGC 条款现行全文一手页面为 JS 空壳、未能核实；2019 版第三方镜像显示执行环境限定带 NVIDIA GPU 的机器、且 *“you may not provision NGC as part of a product or service to third parties”*（12 路，旁证等级）。网上「MSDD 是 CC-BY-NC」的说法经 12 路溯源为与 Sortformer v1 张冠李戴，二手表格不可采信。

**为什么署名救不了**：这里缺的不是署名义务履行，而是**商用授权本身不存在于公开文本**。署名不能创设授权；且若 NGC 条款实质如镜像所示，无 GPU Serverless 执行+对外提供服务双双越界，页脚致谢与之无关。硬门槛下未证明可商用 = 不可商用。

**找谁谈**：NVIDIA（同 §2.2，企业销售/开发者门户通用渠道）。**查不到** MSDD 单模型授权邮箱/价目。谈判标的只能是请 NVIDIA 书面澄清/补发商用授权（或确认现行 NGC 条款允许无 GPU 商用服务）。

**谈判要点（若执意谈）**：①书面确认三件事：无 NVIDIA GPU 环境执行、作为付费服务的一部分对外提供、权重随镜像/私有化包分发，是否均在授权内；②确认文件形式（补充许可函/新版模型卡），口头答复不算；③价格：**查不到**，且大厂为已退役管线（已被 Sortformer→Nemotron-3 取代）单独发函的意愿存疑，周期不可控。

**替代**：直接上 Nemotron-3（同厂、OpenMDW-1.1、官方 GGUF CPU 路径、沙箱实测 RTF 长音频 1 核 0.19/2 核 0.13，REPORT/17 路）。**判定：不谈**——为旧级联背许可不确定性，没有任何收益项。

### 2.5 EEND 家族——分三型：无权重 / NC 权重 / 许可不明

13 路结论：全员出局。按谈判可行性拆：

**(a) 无公开权重型：EEND-EDA（Hitachi）、EEND-GLA（Hitachi/JHU）、EEND-TA/M2F（Fano Labs）、NTT EEND-VC、ESPnet/BUT 复现 recipe。**

- 许可现状：Hitachi 仓只有 Kaldi+Chainer 训练 recipe（要求 NVIDIA CUDA GPU，老栈），部分源文件头注 MIT，仓库级 LICENSE 未核到，无预训练权重下载（https://raw.githubusercontent.com/hitachi-speech/EEND/master/README.md ，2026-12-25 查，13 路）；Fano/NTT 只有论文，官方权重/代码发布**查不到**。
- 署名救不了的原因：没有可授权的标的物——不存在「买个授权就能跑」的权重。署名给论文作者不产生模型。
- 谈判路径：这不是授权谈判，是**定制开发/技术合作采购**。权利方即各机构（Hitachi、Fano Labs、NTT）；Fano Labs 官网为 https://www.fano.ai/ （第三方目录转述，2026-12-25 查，发送前复核），Hitachi/NTT 的 EEND 商用授权公开邮箱**查不到**。谈判要点完全不同：交付物定义（权重+推理代码+中文 DER 验收线）、训练数据合规保证、知识产权归属/独占、里程碑与维护。价格量级：**查不到**，且量级必然是项目制而非许可费。
- 替代：不谈。中文精度诉求由 Nemotron-3/pyannote community-1 覆盖；EEND 论文只作算法参考。

**(b) NC 权重型：DiariZen**——已单列 §2.1，不重复。

**(c) 许可不明型：LS-EEND / FS-EEND（西湖大学）——全家族唯一值得发索权邮件者。**

- 许可现状：GitHub 仓 Audio-WestlakeU/FS-EEND 根目录无 LICENSE、README 无许可章节（13 路 2026-12-25 核）；「MIT」说法仅见第三方 CoreML 转换仓转述（https://huggingface.co/aoiandroid/ls-eend-coreml ，2026-12-25 查），非上游原文，不可作商用依据。权重经 README 链 Google Drive 分发（simu_1-8spk 及 CALLHOME/DIHARD II/III/AMI 微调变体）。
- 数据传导：预训练模拟混合源自 Switchboard-2/Cellular、NIST SRE 2004–2008 等 LDC 语料，微调再叠 CALLHOME/DIHARD（LDC）或 AMI（CC BY 4.0）；LDC 商用需 for-profit 授权，非会员仅非商用研究（13 路）。AMI 变体也洗不掉预训练传导。
- 署名救不了的原因：无许可 = 保留所有权利；且即便作者补发 MIT 代码授权，权重的数据传导仍需单独书面澄清。
- 找谁谈：作者团队——通讯作者 Xiaofei Li（李晓飞），西湖大学工学院，论文公开邮箱 lixiaofei@westlake.edu.cn；第一作者 Di Liang，liangdi@westlake.edu.cn（https://arxiv.org/html/2410.06670v2 ，2026-12-25 查）。这是公开学术邮箱，索权邮件属正常学术/商务询问。
- 谈判要点（一封邮件问清五件事）：①代码与权重各自的许可（能否补 LICENSE 并书面确认商用）；②权重商用范围：SaaS 推理、权重分发（镜像/私有化）、量化/转换衍生是否覆盖；③LDC 数据传导立场：作者是否认为权重可商用、能否给出书面保证——若不能，是否有用干净数据重训的可能与合作方式；④费用形式（免费授权/一次性/版税/研究合作）：**公开价查不到**，由对方报价；⑤中文适配：8 kHz 前端、中文 DER 零证据（13 路），授权到手也须自测中文后才谈上线——邮件里不必承诺采购量。
- 替代/止损：邮件成本低、等待成本高，**并行推进不阻塞主线**：主线 Nemotron-3 照常；LS-EEND 拿到书面授权+中文自测过线（单线程 RTF 0.028、流式、≤8 人是其真实卖点）再考虑作流式补位。谈不下来无损失。

### 2.6 SpeechBrain 整套——许可干净，署名能救许可、救不了产品

**先纠正归类**：SpeechBrain 不是 NC/未授权家。代码与 ECAPA-TDNN 权重均 Apache-2.0：HF 模型卡 `speechbrain/spkrec-ecapa-voxceleb` 元数据 `license: apache-2.0`、`language: en`、训练于 VoxCeleb1+2（https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb/blob/main/README.md ，2026-12-25 查，11 路同核）。Apache-2.0 商用允许，分发时随包附许可副本+保留声明即可（01 路 §4），页脚署名是额外保险。

**为什么仍在排除清单**：出局原因是技术形态，不是许可——分离只是 AMI recipe（ECAPA/x-vector + 谱聚类），旗舰 DER 为 oracle VAD + 0.25s collar + 忽略重叠口径，与全自动 DER 差一个数量级；权重英文训练、中文零官方数据；VAD 需自备、重叠单标签（11 路）。**署名救不了 oracle 口径和中文空白；买授权更无从谈起**——没有需要买的权利，也没有对方能卖的「中文整套管线」产品。向 SpeechBrain 团队（Concordia 等高校开源项目）谈商用授权，公开渠道与价目**查不到**，且无必要。

**替代/正确用法**：embedding 可作许可零风险的英文对照基线；中文生产 embedding 用 CAM++ 系；整套管线用 Nemotron-3 / pyannote 组件自组 / sherpa 兜底。**判定：无需谈判，排除理由与署名无关，勿误判为许可雷。**

### 2.7 Picovoice Falcon——专有付费，署名不在对价内，谈判即采购

**代码/权重分开**：GitHub 仓 Apache-2.0 只是 SDK 绑定/demo 代码；引擎二进制与模型为专有许可，靠 AccessKey 授权（08 路）。免费层严格非商用（Falcon 250 分钟/月，第三方转述口径）；商用须年费计划。

**为什么署名救不了**：商用权、分钟配额、转供同意都是合同标的。条款限制 *“sublicensing, renting, leasing, transferring to third parties, or allowing third parties to use the Services on your behalf without Picovoice's written consent”*（08 路引官方 Terms beta 镜像）；AccessKey 校验须联网连 Picovoice license servers（官方 README 原文，08 路复核：https://github.com/Picovoice/falcon ，2026-12-25 查），用量数据联网时回传。页脚署名对配额、校验、转供三件事均无作用；内网不出网场景按公开条款跑不起来。

**找谁谈**：Picovoice Enterprise Sales Team——官方 README 原文 *“please reach out to our Enterprise Sales Team or your existing Picovoice contact”*（同上 URL）。具体销售邮箱**查不到**（公开渠道为官网定价/联系表单与 Console 账户体系），不编邮箱。

**价格量级（公开信息，证据等级 C）**：官方定价页本次及 08 路均未能逐字抓取；多个第三方 2026 年转述一致口径：Foundation $6,000/年（初创资格限定：成立 ≤5 年、≤20 人、融资 <$50M；Falcon 25,000 分钟/月）、Enterprise $30,000/年起（同配额、定制条款/SLA）。来源：https://www.exploreai.directory/tools/picovoice ；https://www.activepieces.com/blog/picovoice-pricing-2026-free-foundation-enterprise （均 2026-12-25 查）。**签约前以官方报价单为准**；超额价、配额扩容阶梯价公开渠道**查不到**。

**谈判要点（五项，缺一不可）**：①**离线/气隙许可**：是否有离线许可文件或私有校验，企业合同能否豁免联网校验与用量回传——内网场景的生死项，公开渠道查不到此选项；②**配额与超额**：25,000 分钟/月≈416 小时/月天花板，超额是硬停还是加收、单价多少、扩容阶梯；③**SaaS 转供**：把分离作为自有服务卖给终端客户是否触发 written consent 条款，须书面写清；④**Serverless 多实例**：共用 AccessKey 聚合扣分钟是否合规、冷启动校验频率/断网宽限/并发上限/校验服务 SLA；⑤**平台与精度**：Linux arm64 支持（公开矩阵只有 x86_64）、中文 DER 零公开数字——先用试用配额自测中文再谈钱。另注意免费层存续有冲突信号（08 路），评估窗口不可依赖。

**替代**：谈不下离线许可或量级超配额 → Nemotron-3（零出网、零配额、边际成本近零）。Falcon 的真实卖点是单核 RTF≈0.02 与人数不限（官方宣称，08 路）；若 cat哥月量在数百小时内且能接受出网校验，它是「谈判型候选」而非排除项——但**先谈后用，不谈不用**。

### 2.8 reverb-diarization v1/v2（Rev）——Rev Model Non-Production License，官方明示可谈商用

**代码/权重分开**：Reverb 分离 v1 为 pyannote 3.0 架构在 Rev 自有 26,000 小时标注数据上微调，v2 以 WavLM 替代 SincNet 特征（官方博客，2026-12-25 查）。底层框架 pyannote.audio 本身许可干净，但 **Rev 微调权重**受自有许可约束——干净的是骨架，值钱的权重不是。

**许可原文要点**：官方明说模型 *“accessible under a non-commercial license”*；「Rev Model Non-Production License」*“allows anyone to use our models for evaluation, research, and personal use at no cost”*；商用走 proprietary license，*“For information on usage-based or all-inclusive commercial licenses, please contact us at licensing@rev.com.”*
- https://www.rev.com/blog/introducing-reverb-open-source-asr-diarization （2026-12-25 查）
- https://www.rev.com/blog/open-source-asr-diarization-models （2026-12-25 查）

第三方与 sherpa-onnx 模型清单一致将其标为 non-commercial / 仅 testing、research、personal、evaluation（C 级旁证）。许可全文逐条文本本次未在官方页核到（查不到独立许可页原文），但官方两篇博客的非商用定性+商用联系方式已足够判定。

**为什么署名救不了**：这是典型的双许可（dual licensing）结构——免费层对价是「非生产用途」，商用权明码待售。署名既不在免费层条件里能换商用，也不能替代付费层合同。另注意训练数据为英文转录语料（ASR 侧 200,000 小时英文），中文分离效果官方数字**查不到**，授权到手仍须自测中文。

**找谁谈**：Rev 授权团队，官方公开邮箱 **licensing@rev.com**（上引两篇官方博客）。这是本清单里联系方式最明确的一家。

**价格量级（公开信息）**：官方博客公布的是 **ASR+分离捆绑**价：Reverb API/自托管 $0.20/音频小时、Turbo $0.10/音频小时（同上 URL，2026-12-25 查）。**纯分离（只要 diarization 不要 ASR）的拆分价公开渠道查不到**；unlimited/all-inclusive 授权为 custom pricing，须邮件询价。不编纯分离价格。

**谈判要点**：①**纯分离拆分**：能否只授权 diarization v1/v2 权重自托管、按什么计价（分钟/实例/年费买断），拒绝捆绑 ASR 时的价格；②**部署形态**：Serverless 弹性实例、私有化/内网离线、是否需联网计量回传（自托管容器的计量方式须问清）；③**分发与转供**：权重能否随私有化交付包给客户、SaaS 对外提供分离服务是否覆盖；④**中文与验收**：要求试用授权自测中文 DER，或合同里写精度验收/退出条款；⑤期限、涨价锁定、版本升级（v2 及后续）是否含在授权内。

**替代**：pyannote community-1（同为 pyannote 架构血统，CC-BY-4.0 署名即商用，中文有官方 DER）是 Reverb 的直接免费替代；除非自测证明 Reverb 中文显著更强且拆分价合理，否则不值得为英文微调权重付费。**判定：可谈，但优先级低于 Falcon，且先自测后询价。**

### 2.9 simple_diarizer（GPL-3.0）/ LinTO-diarization（AGPL-3.0）——商用不禁，署名不抵源码义务

**许可现状**：simple_diarizer 仓 License 为 GPL-3.0（https://github.com/cvqluu/simple_diarizer ，2026-12-25 查）；LinTO-diarization 仓 License 为 AGPL-3.0（https://github.com/linto-ai/linto-diarization/ ，2026-12-25 查，11 路同核）。两者均为薄封装：前者 Silero VAD + SpeechBrain embedding + 谱聚类，后者 pyannote/simple_diarizer 等引擎再封装，无自有模型权重（权重许可随上游，见 §2.6 与 pyannote 路）。

**为什么署名救不了**：GPL/AGPL 并不禁商用，禁的是「分发（AGPL 再加网络交互）却不给对应源码」。保留版权声明≈署名只是合规的一小部分；cat哥若分发私有化包/镜像（GPL 触发）或以网络服务提供修改版 LinTO（AGPL §13 触发），页脚致谢不履行源码交付义务。反之纯内部 SaaS 不分发时 GPL 义务按原文直读不触发、AGPL 修改版网络服务仍触发——这一区分须法务确认，工程上按硬门槛排除（REPORT/11 路）。

**找谁谈**：权利方为各仓作者/组织（cvqluu；linto-ai/LinTO 项目方）。公开商用豁免（dual licensing）渠道与价目**查不到**，只能经 GitHub 仓联系作者。谈判要点若执意：豁免范围（闭源分发/SaaS）、上游组件权利是否一并覆盖（作者只能豁免自己代码）、费用。价格**查不到**。

**替代**（默认且明显更优）：拼装思路（Silero+ECAPA/CAM+++谱聚类）本身不受版权保护，独立实现一遍成本低于谈判+法务审查；或直接用 sherpa/pyannote 组件。**判定：不谈，不抄代码。**

### 2.10 附带：ReDimNet/ReDimNet2 权重（许可未闭环，观察项）

代码 MIT（11 路），但权重许可原文未核到，第三方导出标注混杂（MIT/CC-BY/Apache 并存），且有含 CN-Celeb/VoxBlink2 的多语权重线索——若属实即落入 §2.3 的数据传导。署名救不了「查不到授权」。谈判前先向 IDRnD 上游索权重许可原文（公开授权邮箱查不到，经 GitHub 仓联系）；在闭环前按未授权处理，不进生产。替代同 §2.3。

---

## 3. 谈判路径总表

| 家 | 权利方 | 公开联系渠道 | 公开价格量级 | 谈判性质 | 建议 |
|---|---|---|---|---|---|
| DiariZen | BUT Speech@FIT（布尔诺理工） | https://speech.fit.vut.cz/ ；speech@fit.vutbr.cz（旧文献，待复核） | 查不到 | 数据传导兜底/重训合作 | **不谈**，换 Nemotron-3/pyannote |
| Sortformer v1 | NVIDIA | 企业销售/开发者门户（通用） | 查不到 | 为旧 NC 权重开商用口 | **不谈**，用 v2/Nemotron-3 |
| WeSpeaker CNCeleb | 清华 CSLT | wangdong99@mails.tsinghua.edu.cn 等（OpenSLR 页） | 查不到 | 数据集+权重双授权 | **不谈**，换 CAM++ |
| WeSpeaker VoxBlink2 | 作者团队（武大/昆山杜克） | yuke.lin@dukekunshan.edu.cn；ming.li369@dukekunshan.edu.cn | 查不到 | 同上，原始权利不在作者手 | **不谈**，换 CAM++ |
| NeMo MSDD | NVIDIA | 同上通用渠道 | 查不到 | 请发书面澄清/授权 | **不谈**，用 Nemotron-3 |
| EEND-EDA/GLA/TA/M2F/NTT | Hitachi / Fano Labs / NTT | Fano 官网 fano.ai（待复核）；余查不到 | 查不到 | 定制开发采购（无权重） | **不谈** |
| LS-EEND | 西湖大学李晓飞团队 | lixiaofei@westlake.edu.cn | 查不到 | 索书面授权+传导澄清 | **发一封邮件**，并行不阻塞 |
| SpeechBrain | —（Apache-2.0） | 无需 | 免费 | 无需授权 | 技术排除，非许可问题 |
| Picovoice Falcon | Picovoice | Enterprise Sales Team（官网表单/Console；邮箱查不到） | $6,000/年起、$30,000/年起（第三方转述，C 级） | 标准采购+离线/配额/转供谈判 | **可谈**，先自测中文+问离线 |
| reverb-diarization | Rev | **licensing@rev.com**（官方博客） | 捆绑 ASR $0.20/$0.10 每音频小时（官方）；纯分离查不到 | 双许可询价（拆分） | **可谈**，先自测后询价 |
| simple_diarizer / LinTO | 仓作者 / linto-ai | GitHub 仓 | 查不到 | copyleft 豁免 | **不谈**，独立重写 |
| ReDimNet 权重 | IDRnD | GitHub 仓 | 查不到 | 索许可原文 | 闭环前不用 |

---

## 4. 通用谈判要点清单（任一家开谈前逐项写进邮件/合同）

1. **授权标的**：具体权重文件+版本（钉哈希）、代码、衍生形态（量化/ONNX/CoreML 转换、微调、蒸馏）是否覆盖；买数据集权与买权重权分开写。
2. **使用范围三档分开报价**：①自有 SaaS/Serverless 推理对外收费；②权重随镜像/私有化交付包分发给客户；③嵌入终端产品/App 再分发。只谈①时明说不做②③换低价。
3. **数据权利链保证**：训练集清单及各自许可、权重商用是否受传导限制、权利方保证与赔偿（indemnity）范围——NC 家的核心条款，对方不敢写保证即视为谈不下来。
4. **计量与出网**：是否需联网校验/用量回传、气隙/内网离线方案、校验失败模式与 SLA（Falcon/Reverb 必问）。
5. **计价结构**：年费/分钟/实例/买断、配额与超额价、涨价锁定、期限与续约、版本升级是否包含。
6. **地域/独占/期限**：默认非独占、全球、授权期内不可撤销；撤销条款（如 NVIDIA 式 comply-or-cease）须明示接受与否。
7. **精度验收**：中文自测权（试用授权）、DER 验收线与不达标退出/退款——中文零数字家（Falcon/Reverb/LS-EEND）必备。
8. **署名安排**：页脚/固定页致谢可作为善意条款写入，但明确它不是对价主体，避免对方以「署名即可」口头放行代替书面授权。**口头/邮件一句「可以用」不等于授权，须落成书面许可文件。**

---

## 5. 谈不下来的总替代方案（与 REPORT 结论一致）

- **生产主线**：Nemotron-3-Diarization 官方 GGUF Q8（OpenMDW-1.1，署名义务仅分发时触发；8 人、零出网、沙箱实测 1–2 核 RTF 0.09–0.19 长音频口径），先标定中文阈值，>8 人 sherpa 兜底。
- **署名即商用的精度线**：pyannote community-1（CC-BY-4.0，页脚+固定页五要素合规，01/06 路），组件 ONNX 化+自研 VBx 上生产，或作离线标尺；Sortformer v2（CC-BY-4.0）仅 ≤4 人且法务认 CC 时作备胎。
- **零件线**：CAM++ 中文 embedding（Apache 声明路径，落地前逐权重核原文）+ Silero-VAD（MIT）+ 谱聚类/VBx 自组，替代 WeSpeaker 中文线/SpeechBrain 整套/simple_diarizer。
- **付费线**：Falcon（谈下离线+配额才成立）与 Rev Reverb（拆分价+中文自测过线才成立）为仅有的两个值得询价对象；纯分离云 API 另见 07/15 路（pyannoteAI Precision-3 等）。
- **研究线**：DiariZen、Sortformer v1、LS-EEND 等 NC/未授权模型只作非商用离线标尺与算法参考，权重一克不进收费链路；其 MIT/Apache 代码与 recipe 可借鉴自研。

**最终判定**：cat哥的页脚署名意愿，能合法解锁的是 CC-BY 系（pyannote community-1、Sortformer v2、VoxCeleb 线 embedding、TitaNet）与宽松许可系（Apache/MIT/OpenMDW，分发时另附许可全文）；本清单各家或因 NC、或因无授权、或因专有付费、或因 copyleft 源码义务、或因技术形态，署名一律救不了。其中真正值得进入谈判的只有 Falcon 与 Rev 两家商业双许可，LS-EEND 值得一封索权邮件，其余各家谈判成本高于换免费替代品，直接排除即可。
