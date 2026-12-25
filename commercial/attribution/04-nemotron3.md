# 04 Nemotron-3-Diarization：署名即可商用复核

> 分区：「署名即可商用的说话人分离模型」深研第 04 路。cat哥愿意页脚署名；本路纯桌面，**未跑模型、未下载权重**。
> 引用既有深研：`../04-nemotron3-official.md`、`../05-nemotron3-cpu.md`、`../17-sandbox-bench.md`（下称 04/05/17 路）。
> 证据分级：**【A】**官方原文（NVIDIA 模型卡 / OpenMDW 官方许可 / Creative Commons 官方 legal code / Apache 官方许可 / NVIDIA 官方运行时仓库）；**【B】**第三方转述；**【C】**本文直读推断。许可与模型卡 URL 均于 **2026-12-25** 访问/复核（HF 模型卡抓取缓存日期为 2026-12-23、文件树缓存为 2026-11-21，见来源清单注）。
> 本文是工程选型解读，**不是法律意见**；真要对外分发权重/镜像/私有化交付，法务应再过一遍原文。

## 结论先行

1. **它比「署名即可商用」还要宽：页脚署名在纯 SaaS 场景下是自愿加分，不是许可义务。**【A+C】权重许可 OpenMDW-1.1 的唯一 notice 类义务以「分发（distribute）Model Materials 的任何部分」为触发条件；纯 SaaS/Serverless 只在自己服务器上跑、只把说话人段表等输出给用户、不把权重/模型文件交给任何人时，该触发条件不成立，原文没有要求在产品 UI、页脚、API 响应或输出文件里署名。cat哥愿意页脚署名，等于主动超过许可下限——可以做、值得做（透明度+供应链自证），但别误以为「署了名就履行了全部义务」：一旦真分发，义务是把**许可全文副本 + 原有版权/来源通知**放进分发物里，页脚一行字替代不了。
2. **输出物零限制，是这条许可对商用最值钱的一句。**【A】OpenMDW-1.1 明文：不对使用 Model Materials 生成的输出的任何使用、修改、分享施加限制或义务。说话人段表、概率张量、与 ASR 拼出的带说话人标签转写，都可收费、可转售、可闭源二次加工，输出上不必带 OpenMDW、不必署名（页脚署名是产品层自愿行为，与输出权利无关）。
3. **与 CC BY 4.0 比，OpenMDW-1.1 的署名义务更弱、更窄。**【A】CC BY 在 Share（向公众提供）时要求一整套：创作者标识、版权通知、许可通知、免责通知、原作 URI、修改标注、许可文本/链接，且下游不得加限制、不得暗示背书；OpenMDW 只要求分发时保留两样东西（许可副本 + 已包含且适用的版权/来源通知），不要求标注修改、不要求 URI、不要求创作者标识的展示形式。反过来，OpenMDW 有 CC BY 没有的两条更「重」的尾巴：专利+版权诉讼防御性终止（CC BY 根本不授专利权）、使用者自负第三方权利清理（原文写得比 CC BY 的 as-is 更直白）。
4. **代码与权重必须分开记账。**【A】权重（含官方 GGUF）= OpenMDW-1.1；官方运行时 NeMo-Speech.cpp 代码 = Apache-2.0（NVIDIA 自有代码，第三方组件各自条款，仓库带 LICENSE/NOTICE/THIRD_PARTY_NOTICES.md，release 包内含 `share/licenses/nemo-speech/`）。两条许可的 notice 义务都以「分发/再分发」为触发；纯 SaaS 不分发时两者都不要求页脚署名。真分发镜像/安装包时，两套文件要一起带：OpenMDW 全文+来源通知、Apache LICENSE+NOTICE 内容+第三方通知。
5. **GGUF 官方件继承 OpenMDW-1.1，无单独许可。**【A+C】官方仓 `nvidia/Nemotron-3-Diarization` 同仓发布 `Nemotron-3-Diarization.q8_0.gguf`（107MB）与 `.nemo`（199MB）、`model.safetensors`（397MB），模型卡 License 节对「this model」整体声明受 OpenMDW-1.1 约束，未给 GGUF 单独条款；量化/格式转换不改变权重权利来源。注意官方仓文件树里**没有独立 LICENSE/NOTICE 文件**（2026-11-21 缓存所见），许可声明只在模型卡/README 里——这影响「保留原有通知」的具体动作，见 §2.2。社区 GGUF 仓普遍自述继承 OpenMDW-1.1【B】，但社区件布局互不兼容（05 路），商用只认官方件哈希。
6. **8 人硬顶与中文 DER 口径复核无变化，署名解决不了精度问题。**【A】上限 8 人是结构性的（输出 `[T,8]`），第 9 人无槽位，官方无兜底；中文官方评测只有 AliMeeting Test Near 6.40% / Far 10.47%（30.4s 离线档、collar=0、计重叠、强制对齐参考、2–4 人、各 20 条），无 AISHELL-4 评测、无中文电话/中文 >4 人评测。17 路沙箱实测另证：默认阈值会漏人、必须用自有中文音频标定 onset/offset——这是接入成本，不是许可成本。

一句话判定【C】：**许可层它是本批最省心的：纯 SaaS 连署名都不欠，页脚署名纯属自愿透明；真正的门槛仍是 8 人硬顶、中文真实 DER 与阈值标定。** 若产品形态将来变成私有化交付/镜像分发/客户端内嵌权重，义务立刻从「零」跳到「带齐两套许可文件」，页脚文案要提前按 §4 的分发版准备。

---

## 1. 对象与权利分层（代码/权重分开）

| 层 | 对象 | 许可 | 依据 |
|---|---|---|---|
| 权重 | `nvidia/Nemotron-3-Diarization` 全仓模型材料：`.nemo`、`model.safetensors`、官方 `Nemotron-3-Diarization.q8_0.gguf`、config/processor 配置、随附文档 | **OpenMDW-1.1** | 【A】模型卡：「This model is ready for commercial or non-commercial use.」+ License 节「Use of this model is governed by the OpenMDW License Agreement, version 1.1.」 |
| 运行时代码 | NeMo-Speech.cpp（NVIDIA 官方 C++ 运行时，ggml 底座） | **Apache-2.0**（NVIDIA 自有代码）；第三方组件各自条款 | 【A】官方仓库 README License 节 + 仓库根 LICENSE/NOTICE/THIRD_PARTY_NOTICES.md |
| 训练/评测代码 | NeMo Speech（Python） | Apache-2.0【B：仓库元数据，未逐文件核】 | 本路生产形态不用它，仅作 DER 复现工具（05 路） |
| 输出 | 说话人段表、逐帧概率、拼 ASR 后的带标签转写 | **无许可限制**（OpenMDW 明文） | 【A】见 §2.4 |
| 商标/名义 | NVIDIA、Nemotron 等名称 | OpenMDW 原文**未授商标权**（查不到商标条款）；Apache-2.0 §6 明文不授商标（运行时代码层） | 【A】两份原文均无商标授权；页脚文案须避免暗示背书，见 §4 |

模型身份复核【A】：2026-09-23 发布，约 99–100M 参数（卡 100M/论文 99M，04 路），31 层 Transformer + AOSC/FIFO，流式+离线同一 checkpoint，最多 8 人，输出 10ms 分辨率 `[T,8]` 概率。官方 GGUF 仅 Q8_0 一档、107,012,128 字节、SHA-256 `08456d9e22cd…c7a3a1`（05/17 路实测核对）。

## 2. OpenMDW-1.1 notice 义务逐条（原文）

许可全文：https://openmdw.ai/license/1-1/ （2026-12-25 访问）。全文很短，逐段引原文并标注触发条件。

### 2.1 接受与定义

> “By exercising rights granted to you under this agreement, you accept and agree to its terms.”
> “‘Model Materials’ means the materials provided to you under this agreement, consisting of: (1) one or more machine learning models (including architecture and parameters); and (2) all related artifacts (including associated data, documentation and software) that are provided to you hereunder.”

解读【C】：行使权利即接受条款，没有注册/激活/出网验证环节（与 Falcon 类激活出网形成对照）。Model Materials 含架构+参数及随附数据、文档、软件——官方 GGUF、config、模型卡文档都在内；但 NeMo-Speech.cpp 是另一个仓库、另一套许可（Apache-2.0），不因「随模型推荐」就并入 OpenMDW。反之，若有人把权重+运行时打包分发，两套许可在同一分发物里并行，互不吞并。

### 2.2 授权范围与唯一 notice 义务（再分发时）

> “Subject to your compliance with this agreement, permission is hereby granted, free of charge, to deal in the Model Materials without restriction, including under all copyright, patent, database, and trade secret rights included or embodied therein.”
> “If you distribute any portion of the Model Materials, you shall retain in your distribution (1) a copy of this agreement, and (2) all copyright notices and other notices of origin included in the Model Materials that are applicable to your distribution.”

逐条拆【A+C】：

- **授权**：免费、无限制处置，权利类型明列版权、专利、数据库、商业秘密。原文没有收入上限、用户数上限、领域/用途黑名单、地域限制（模型卡 Deployment Geography: Global【A】）。商用、修改（含量化/微调/蒸馏再训的权利面）、再分发、SaaS 部署都在「without restriction」内；前提是遵守本协议（compliance）。
- **notice 义务只有这一条，且是条件式**：触发词是 “If you distribute any portion”——分发 Model Materials 的**任何部分**（哪怕只分发 GGUF 一个文件、只分发微调后权重、只把权重塞进客户镜像）才触发。触发后义务是两件，且位置在「in your distribution」（分发物内部）：
  1. 保留一份**本协议副本**（全文，不是链接、不是一句「OpenMDW-1.1」）；
  2. 保留 Model Materials 中**已包含、且适用于你的分发**的全部版权通知与其他来源通知（notices of origin）。
- **原文没有要求的**（逐项查无）：不要求在产品 UI/页脚/关于页展示署名；不要求标注「已修改」；不要求保留/提供源代码或训练代码（无 copyleft）；不要求下游沿用同一许可名义对外（但下游拿到材料时其权利仍源于本协议，见下）；不要求回馈社区、不要求注册产品。
- **「已包含的通知」具体是什么——本模型的一个实操坑**【A+C】：官方仓文件树（2026-11-21 缓存）只有权重、config、README 与若干说明 md，**没有独立 LICENSE/NOTICE 文件**；来源信息实际载体是模型卡/README 本身（模型名、NVIDIA 仓名、License 节那句 OpenMDW-1.1 声明）。稳妥做法：再分发时在分发物内放 `LICENSE.OpenMDW-1.1.txt`（全文）+ 一份 `NOTICE` 写明来源（NVIDIA `nvidia/Nemotron-3-Diarization`、官方仓 URL、所用文件与哈希、OpenMDW-1.1 声明原句），这同时满足 (1)(2) 并自证供应链。只在网页页脚写一行、而分发物里没有许可全文，**不满足**这一条。
- **下游权利**：原文未写 CC BY 式「每个接收者自动获得许可要约」句，也未写禁止附加限制句【A：全文查无】。直读【C】：你分发时保留协议副本，下游即在同一协议下行使权利；你若在分发物上另加与 OpenMDW 冲突的限制（例如禁止下游商用），原文没有明文禁止条款、但会与「without restriction」授权精神冲突且可能使你自己脱离 compliance——别加。这一格原文留白，属法务确认项，不编。

### 2.3 SaaS 纯使用不分发时：义务清单

场景界定【C】：权重只部署在 cat哥自己控制的 Serverless/服务器上，用户通过网站/API 提交音频、拿回段表/转写，**任何第三方都拿不到权重、GGUF、微调产物或模型文件**（包括不提供「下载模型包」、不做客户机房私有化交付、不把含权重的镜像推给客户/合作方）。

在此场景下逐条对原文：

| 条款 | 是否触发 | 说明 |
|---|---|---|
| 保留许可副本+来源通知（§2.2 第二段） | **不触发** | 触发条件是 distribute Model Materials；纯 SaaS 分发的是服务与输出，不是 Model Materials。原文无「network use / SaaS 视为分发」条款（无 AGPL 式网络条款，全文查无）【A】 |
| 页脚/UI 署名 | **原文不要求** | cat哥愿意署名属自愿；署了不增义务，不署不违约（此场景下）【C】 |
| 遵守协议（compliance 前提） | 适用 | 授权以 compliance 为前提；纯使用时实际要守的主要是下面两条 |
| 防御性终止 | 适用 | 见 §2.5；与是否分发无关 |
| AS-IS + 自负清理 | 适用 | 见 §2.5；风险在自己身上，与署名无关 |
| 输出限制 | 无 | 见 §2.4 |

边界提醒【C】，以下任一发生即从「纯 SaaS」滑入「分发」，§2.2 义务立刻触发：给客户私有化部署包/离线镜像；客户端 App 内嵌 GGUF；把微调/量化后权重发给合作方或公开仓；「企业版」交付含权重的容器镜像。员工/承包商在受控环境内接触权重是否算 distribute，原文未定义 distribute——查不到定义，按保守口径：对外交付算、内部使用不算，灰区留法务。

### 2.4 输出物限制：无

> “This agreement does not impose any restrictions or obligations with respect to any use, modification, or sharing of any outputs generated by using the Model Materials.”

【A】直读：段表、概率、带说话人标签的转写、基于输出做的统计/二次产品，使用、修改、分享（含收费、转售、闭源）均无限制无义务；输出不必标注 OpenMDW、不必署名 NVIDIA、不必同许可分享。注意这条只解除**本协议**对输出的限制；输出内容本身若涉及用户音频的个人信息/版权，仍受其他法律与用户协议约束，与模型许可无关【C】。

### 2.5 两条「重」尾巴（与署名无关，但商用必须知道）

> “If you file, maintain, or voluntarily participate in a lawsuit against any person or entity asserting that the Model Materials directly or indirectly infringe any patent or copyright, then all rights and grants made to you hereunder are terminated, unless that lawsuit was in response to a corresponding lawsuit first brought against you.”
> “THE MODEL MATERIALS ARE PROVIDED ‘AS IS’, WITHOUT WARRANTY OF ANY KIND…”（含适销性、特定用途、权属、不侵权、准确性等，至法律允许的最大程度）
> “YOU ARE SOLELY RESPONSIBLE FOR (1) CLEARING RIGHTS OF OTHER PERSONS THAT MAY APPLY TO THE MODEL MATERIALS OR ANY USE THEREOF…; (2) OBTAINING ANY NECESSARY CONSENTS, PERMISSIONS OR OTHER RIGHTS…; OR (3) PERFORMING ANY DUE DILIGENCE…”
> “IN NO EVENT SHALL THE PROVIDERS OF THE MODEL MATERIALS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY…”

- **防御性终止**【A】：主动起诉（或自愿参与诉讼）主张该 Model Materials 直接/间接侵犯专利**或版权**，全部授权终止；被诉后反击除外。注意对象是「针对 Model Materials 的侵权主张」，不是泛指与 NVIDIA 的任何诉讼。正常商用不触发；它的实际含义是：用了这权重，就别反手拿专利/版权去打这权重本身。
- **AS-IS + 自负清理**【A】：NVIDIA 不担保权属/不侵权/准确性；第三方权利清理、必要同意、尽调全在使用者。训练数据含 David AI 授权数据、VoxConverse test split 等（04 路），权利链 NVIDIA 不兜底。这是宽松许可通病，但 OpenMDW 把「solely responsible」写得比 MIT/CC BY 更直白，商用前法务需知悉。
- 原文**没有**的常见条款（查无）【A】：无商标授权、无背书条款、无终止后宽限/恢复条款（不像 CC BY §6(b) 的 30 天补救恢复）、无管辖/争议解决条款、无版本升级自动适用条款。终止恢复与商标使用两格留白，别自行假设。

## 3. 与 CC BY 义务强度对比

对照文本：CC BY 4.0 legal code，https://creativecommons.org/licenses/by/4.0/legalcode （2026-12-25 访问）。只比义务强度，不比适用对象（CC BY 本为版权作品设计、明文不授专利/商标权；OpenMDW 为模型材料设计、明文含专利/数据库/商业秘密）。

CC BY §3(a)(1) 原文要点【A】：If You Share the Licensed Material (including in modified form), You must: (A) retain（若许可方随材料提供）创作者及指定署名者标识（按许可方要求的合理方式）、版权通知、指向本许可的通知、指向免责声明的通知、原作 URI/超链接（合理可行范围内）；(B) indicate if You modified… 并保留既往修改标注；(C) indicate 本材料以本许可授权，并附许可文本或 URI/超链接。§3(a)(2)：可用与媒介/语境相称的合理方式满足（如链接到含所需信息的资源）。另有 §2(a)(5)(B) 下游不得附加限制/技术措施、§2(a)(6) 不得暗示背书、§3(a)(3) 许可方要求时须移除署名信息、§6 违约自动终止但 30 天内补救可恢复。

| 维度 | OpenMDW-1.1（本模型权重） | CC BY 4.0 | 谁更重 |
|---|---|---|---|
| 触发条件 | distribute Model Materials 任何部分 | Share（向公众提供，含改编）Licensed Material | 相近；两者纯内部/SaaS 不交材料时都不触发署名类义务【C】 |
| 保留物 | 许可全文副本 + 已包含且适用的版权/来源通知，共 2 件 | 创作者标识、版权通知、许可通知、免责通知、原作 URI、许可文本/链接，至多 6 件 | **CC BY 更重** |
| 修改标注 | 不要求 | 必须标注是否修改并保留既往标注 | **CC BY 更重** |
| 署名展示形式 | 不规定（保留通知即可，不要求 UI 展示） | 合理方式即可，页脚/链接页可满足；许可方指定方式须尊重 | **CC BY 略重** |
| 下游附加限制 | 原文未明文禁止（留白） | 明文禁止附加限制/技术措施 | CC BY 更明确 |
| 背书暗示 | 原文无条款（但商标法另管） | 明文不构成背书许可 | CC BY 更明确 |
| 专利 | 明文授权专利权 + 专利/版权诉讼防御性终止 | 明文不授专利权 | **OpenMDW 授权更宽、终止尾巴更重** |
| 输出/改编物 | 输出明文零限制 | Adapted Material 可自选 Adapter's License，但不得妨碍接收者遵守 CC BY；原作部分仍 CC BY | **OpenMDW 更宽** |
| 违约后果 | 诉讼终止明文；一般违约后果原文未细写 | 自动终止 + 30 天补救恢复 | CC BY 更可预期 |
| 担保/清理 | AS-IS + 使用者 solely responsible 清理第三方权利 | AS-IS 免责（§5），无「自负清理」明文句 | **OpenMDW 尾巴更重** |
| 商标 | 未授（查无） | 明文不授 | 相同 |

判定【C】：若把 CC BY 模型比作「署名即可商用」的基准线，OpenMDW-1.1 在**署名/notice 维度明显更轻**（件数少、无修改标注、无展示形式要求），cat哥愿意页脚署名的做法若原样套到 CC BY 模型上通常也够（合理方式+链接），套到本模型则已超额。OpenMDW 真正比 CC BY 重的是**风险分配**（自负清理、诉讼终止、无补救恢复明文），这部分页脚署名帮不上忙，只能靠法务知悉+供应链留档（文件哈希、许可全文存档、来源记录）。

## 4. 页脚署名文案模板（中英）

设计原则【C】：① 只陈述事实（用了谁的什么模型、什么许可），不暗示 NVIDIA 背书/合作/认证；② 带许可名与官方仓链接，方便用户与审计追溯；③ 纯 SaaS 版是自愿声明，不要写成「经 NVIDIA 授权」之类超出原文的话——原文是公开许可，不是单独授权；④ 分发版页脚之外必须另带许可文件，文案里要指得到。

### 4.1 纯 SaaS / 网站页脚（自愿署名版，推荐）

中文（页脚一行）：

> 说话人分离由 NVIDIA Nemotron-3-Diarization 模型驱动，依 OpenMDW-1.1 许可使用。模型来源：huggingface.co/nvidia/Nemotron-3-Diarization

中文（页脚+链接，HTML 语义）：

```html
说话人分离由 <a href="https://huggingface.co/nvidia/Nemotron-3-Diarization" rel="noopener">NVIDIA Nemotron-3-Diarization</a> 驱动，
依 <a href="https://openmdw.ai/license/1-1/" rel="noopener">OpenMDW-1.1</a> 许可使用；本服务与 NVIDIA 无隶属或背书关系。
```

English:

> Speaker diarization is powered by NVIDIA's Nemotron-3-Diarization model, used under the OpenMDW-1.1 license. Source: huggingface.co/nvidia/Nemotron-3-Diarization. This service is not affiliated with or endorsed by NVIDIA.

若同时用了官方运行时，可加半句（仍属自愿，Apache-2.0 纯 SaaS 不要求）：

> 运行时：NeMo-Speech.cpp（Apache-2.0）。 / Runtime: NeMo-Speech.cpp (Apache-2.0).

### 4.2 「开源许可 / 第三方声明」页条目（比页脚完整，推荐与 4.1 配套）

中文：

> **Nemotron-3-Diarization（说话人分离模型）**
> 版权与来源：NVIDIA，官方仓库 https://huggingface.co/nvidia/Nemotron-3-Diarization 。
> 许可：OpenMDW License Agreement, version 1.1（全文：https://openmdw.ai/license/1-1/ ）。
> 使用方式：本服务在自有服务器上运行该模型（含官方 Q8_0 GGUF 权重），仅向用户返回说话人分离结果，不分发模型权重。模型输出依该许可不受限制。
> 运行时（如适用）：NeMo-Speech.cpp，Apache License 2.0，https://github.com/NVIDIA/NeMo-Speech.cpp 。
> 本服务与 NVIDIA 无隶属、合作或背书关系；NVIDIA 与 Nemotron 为其权利人商标。

English:

> **Nemotron-3-Diarization (speaker diarization model)**
> Origin: NVIDIA, official repository https://huggingface.co/nvidia/Nemotron-3-Diarization .
> License: OpenMDW License Agreement, version 1.1 (full text: https://openmdw.ai/license/1-1/ ).
> Use: This service runs the model (including the official Q8_0 GGUF weights) on its own servers and returns diarization results only; model weights are not distributed. Model outputs are unrestricted under the license.
> Runtime (if applicable): NeMo-Speech.cpp, Apache License 2.0, https://github.com/NVIDIA/NeMo-Speech.cpp .
> This service is not affiliated with, sponsored, or endorsed by NVIDIA. NVIDIA and Nemotron are trademarks of their respective owners.

### 4.3 真分发时（镜像/安装包/私有化/内嵌权重）：页脚不够，文件清单

分发物内至少放【A+C】：

```
licenses/
  LICENSE.OpenMDW-1.1.txt        # OpenMDW-1.1 全文（满足权重义务 (1)）
  NOTICE.model.txt               # 来源通知：NVIDIA / nvidia/Nemotron-3-Diarization /
                                 # 官方仓 URL / 文件名与 SHA-256 / 「Use of this model is
                                 # governed by the OpenMDW License Agreement, version 1.1.」
                                 # （满足权重义务 (2)，因官方仓无独立 NOTICE 文件）
  LICENSE.Apache-2.0.txt         # 若分发 NeMo-Speech.cpp 代码/二进制（Apache §4(a)）
  NOTICE.runtime.txt             # 运行时 NOTICE 内容可读副本（Apache §4(d)）
  THIRD_PARTY_NOTICES.md         # 运行时第三方组件通知，原样保留
```

Apache-2.0 §4 原文要点【A】（https://www.apache.org/licenses/LICENSE-2.0 ，2026-12-25 访问）：再分发须 (a) 给接收者一份许可副本；(b) 修改过的文件带显著修改通知；(c) 分发源码形态时保留原有版权/专利/商标/署名通知；(d) 原作含 NOTICE 文件时，衍生分发须在 NOTICE 文件/源码或文档/通常出现第三方通知的展示处三者之一附 NOTICE 署名通知的可读副本。官方运行时 release 包已把这些放在 `share/licenses/nemo-speech/`【A】，打包时别删。纯 SaaS 不分发代码时，§4 同样不触发。

页脚在分发场景可沿用 4.1/4.2 文案作展示层补充，但**合规动作在文件清单，不在页脚**。

### 4.4 文案红线

- 不要写：「NVIDIA 官方合作/认证/授权服务」「Powered by NVIDIA®」式商标性背书暗示；不要用 NVIDIA logo（商标未授）。
- 不要写：「模型已开源」——OpenMDW 是宽松的模型许可，但权重不是源码意义上的开源，且 OSI 审批状态 04 路记录为未决【B】；写「依 OpenMDW-1.1 许可使用」最准。
- 若改过权重（微调/再量化/蒸馏）再分发：OpenMDW 不要求标注修改，但 NOTICE 里如实写「基于官方权重微调/量化」是供应链诚信，且避免下游误认官方件；页脚可加「（经本服务微调）/ (fine-tuned by this service)」【C】。

## 5. GGUF 官方件许可继承

- **同仓同许可**【A】：官方仓文件树含 `Nemotron-3-Diarization.q8_0.gguf`（107MB）、`Nemotron-3-Diarization.nemo`（199MB）、`model.safetensors`（397MB）及 config/说明文件（2026-11-21 缓存所见）；模型卡 License 节对「this model」整体声明 OpenMDW-1.1，未对任一文件格式单独声明不同许可。GGUF 是同一组参数的量化容器，权利来源仍是 NVIDIA 的 Model Materials，继承 OpenMDW-1.1【C：格式转换不产生新权利主体】。
- **自己转/自己量化**【A+C】：授权「without restriction」含修改；用官方转换器或自有工具从 `.nemo`/safetensors 转 GGUF、改量化档，产物仍是 Model Materials 的处置结果，再分发时同样触发 §2.2 两件套。社区仓自述「Inherited from the base model: OpenMDW License 1.1」等【B】与此一致，但社区件互不兼容、精度背书参差（05 路），商用只认官方件 + 官方运行时这一对，哈希钉死。
- **GGUF 内嵌元数据**：官方 GGUF 是否内嵌许可/来源元数据字段，**查不到**（本路未下载、未解析文件；04/05/17 路亦未记录内嵌许可字段）。不要假设「文件里自带 notice」——再分发时按 §4.3 外置文件带齐。
- **运行时与权重解耦**【A】：NeMo-Speech.cpp 能加载多个模型、权重也能被其他运行时加载；Apache-2.0 只管代码、OpenMDW 只管权重。换社区运行时（如 transcribe.cpp/speech.cpp）时，运行时许可是另一笔账（05 路记 transcribe.cpp 二手称 MIT、未核原文），权重账不变。

## 6. 8 人上限与中文 DER 口径复核

### 6.1 8 人上限

- 【A】模型卡：「handles up to eight speakers」；Transformers 示例输出 `(1, num_frames, 8)`；AOSC 按 8 人设计、训练模拟混合 1–8 人。结构性硬顶，非参数可调；官方无已知人数先验输入、无人数上下限参数（04 路）。
- 【A】超限证据：DIHARD III 5–9 人子集（含 9 人录音）30.4s 离线档 DER 27.58%，远差于 1–4 人子集 9.13%（口径：collar=0、计重叠、原始参考、259 条全集中的 40 条）。
- 查不到【A：卡与论文均未描述】：≥9 人时槽位淘汰/复用规则、长会议累计 >8 个不同说话人（任一时段 ≤8）时 label 是否漂移。17 路 fixture 中 4 人例已出现第 4 人被并入（默认与 onset0.5 均 3/4，流式档 05 例可出对），提示多人归属是真实弱区而非纯理论上限。
- 产品含义【C】：≤8 人会议/通话/播客可作主线；>8 人圆桌/多方会议须明确排除、降级提示或外加分窗+声纹链接自研层（官方无兜底）。页脚署名与此无关，但产品文案别承诺「任意人数」。

### 6.2 中文 DER（官方口径逐项标）

官方中文评测只有 AliMeeting Test 两格【A】（模型卡 2026-12-23 缓存复核，数字与 04 路一致）：

| 数据集 | 人数/条数 | 参考标注 | collar | 重叠 | 30.4s 离线 | 1.04s | 0.64s | 0.32s |
|---|---|---|---|---|---|---|---|---|
| AliMeeting Test Near（普通话，耳机麦混合） | 2–4 人 / 20 条 | 强制对齐 | 0s | 计入 | **6.40%** | 6.59% | 6.74% | 7.19% |
| AliMeeting Test Far（普通话，远场） | 2–4 人 / 20 条 | 强制对齐 | 0s | 计入 | **10.47%** | 10.80% | 11.03% | 11.60% |

口径纪律【A+C】：

- 延迟档是**输入缓冲延迟**（(CHUNK_LEN+RIGHT_CONTEXT)×80ms），不含计算时间；cat哥离线批处理对应 30.4s 档拿最好数字。人数计数 SCA：Near 30.4s 档 90%、Far 100%（各 20 条小样本，勿过度解读）。
- 强制对齐参考 ≠ 原始段级标注，官方明文警告换参考即换协议、不可直接比；与 dots.scribe-mini 的 DER@0.25s 原始参考、pyannote 原始参考数字**不可直接相减**。
- 训练含 AliMeeting Train（真实+模拟 6,745h）与 AISHELL-4 Train（04 路），AliMeeting Test 属同分布评测，真实中文会议大概率更差；**无 AISHELL-4 评测、无中文电话、无中文 >4 人、无方言评测**（查不到官方数字）。
- 第三方中文旁证（05 路汇总，非官方、非 GGUF/CPU 口径）【B】：AISHELL-4 约 9.8–10.97%、MagicData-RAMC 电话双人 21.13%、中文 6 人播客手标 22.2%。保守预期锚看电话/播客档，别拿 6.40% 对用户承诺。
- 17 路沙箱实测（合成 fixture，绝对 DER 不可外推，只看相对与失败模式）：官方 GGUF Q8 + 官方运行时 v0.4.0，v3-offline 1 核 RTF 0.128/2 核 0.091（短 fixture）、10 分钟长音频 0.191/0.133，RSS 144–252MB；默认阈值漏人，onset 0.5/offset 0.1 探索档 DER collar0 21.9%→15.9%。**阈值必须用自有中文音频标定**，这是上线前必做项，与许可无关。

## 7. 硬伤与未核实项

硬伤（对 cat哥场景，按与署名的关系分）：

1. **署名不解决风险分配**【A】：AS-IS + 自负第三方权利清理 + 诉讼防御性终止，页脚写多漂亮都不转移。留档动作：许可全文存档、官方件哈希钉死、来源与版本记录、法务知悉。
2. **分发形态一变，义务跳变**【C】：纯 SaaS 零 notice 义务 → 私有化/镜像/内嵌权重立刻要带齐 OpenMDW+Apache 两套文件。产品路线若有企业私有化，先把 §4.3 清单做进打包流水线，别等交付时补。
3. **官方仓无独立 LICENSE/NOTICE 文件**【A】：再分发时「保留已包含通知」的载体含糊，需自制 NOTICE.model.txt 自证（§4.3）。若官方仓后续补了 LICENSE/NOTICE 文件，以新版文件树为准复核。
4. **8 人硬顶 + 多人归属弱**【A】：见 §6.1；>8 人无官方兜底。
5. **中文证据薄**【A】：官方中文 DER 仅 AliMeeting 40 条、2–4 人、同分布、强制对齐口径；真实中文远场/电话/多人须自有集验证。
6. **商标与背书留白**【A】：OpenMDW 无商标/背书条款，页脚只能事实陈述，不能借 NVIDIA 名义背书。

未核实项（查不到，不编）：

- OpenMDW-1.1 中 distribute 的定义、内部/承包商接触是否算分发、下游附加限制的效力、违约补救/恢复——原文均未写。
- 官方 GGUF 内嵌元数据是否含许可/来源字段——未下载解析，查不到。
- 官方仓当前（2026-12-25 实时）文件树是否已补 LICENSE/NOTICE——本路所见为 2026-11-21 缓存，实时状态未证。
- NeMo Speech（Python）与社区运行时（transcribe.cpp/speech.cpp）的许可原文——本路未逐文件核；生产若用官方 C++ 运行时则只需 Apache-2.0 一笔。
- 中文方言、中文电话、>8 人、长会议累计 >8 人的官方 DER/行为——官方无数据。
- OpenMDW 的 OSI 审批最终状态——04 路记为未决【B】，本路未复核，不影响条款直读结论。

## 来源清单

- 【A】OpenMDW-1.1 许可原文：https://openmdw.ai/license/1-1/ （2026-12-25 访问）
- 【A】NVIDIA 官方模型卡：https://huggingface.co/nvidia/Nemotron-3-Diarization （2026-12-25 访问，页面缓存 2026-12-23）
- 【A】官方仓文件树：https://huggingface.co/nvidia/Nemotron-3-Diarization/tree/main （2026-12-25 访问，缓存 2026-11-21）
- 【A】NeMo-Speech.cpp 官方仓库（README License 节、根 LICENSE/NOTICE/THIRD_PARTY_NOTICES.md）：https://github.com/NVIDIA/NeMo-Speech.cpp （2026-12-25 访问）
- 【A】Apache License 2.0 原文：https://www.apache.org/licenses/LICENSE-2.0 （2026-12-25 访问）
- 【A】CC BY 4.0 legal code：https://creativecommons.org/licenses/by/4.0/legalcode （2026-12-25 访问）
- 【B】社区 GGUF 仓许可自述（继承 OpenMDW-1.1）：https://huggingface.co/handy-computer/Nemotron-3-Diarization-gguf ；https://huggingface.co/sakasegawa/Nemotron-3-Diarization-GGUF ；https://huggingface.co/Glimpse-Dictation/Nemotron-3-Diarization-gguf （2026-12-25 检索）
- 既有深研（本地）：`../04-nemotron3-official.md`、`../05-nemotron3-cpu.md`、`../17-sandbox-bench.md`
