# 01 许可分类学：署名即可商用？——七种许可的署名义务核原文

> 路线：第 01 路（许可分类学）。问题：cat哥愿意在收费网站页脚 / 固定页面署名，哪些 diarization 模型这样就能合法商用？
> 范围：纯桌面核查，未跑模型、未下权重。引用已有 18 路选型深研（`commercial/01-18`）的模型—许可对应关系，不重做选型。
> 全部许可原文 URL 于 **2026-12-25** 访问。本文是工程层面的原文直读与实操推断，**不是法务意见**；标注「推断」处为本文逻辑推导，标注「查不到」处为原文无此规定。
> 代码许可与权重许可**分开**看：同一产品常是「代码一种许可 + 权重另一种许可」，署名义务取两者之并集（见 §9 对照表）。

---

## 0. 一句话结论

1. **纯 SaaS（权重只跑在自己服务器 / Serverless 上，用户只拿到说话人时间轴，不分发二进制、不分发权重）**：七种许可里，**没有任何一种把「网站页脚署名」写成商用前提**。Apache / MIT / BSD / OpenMDW / NVIDIA 的署名与附文义务都以「分发（distribute / redistribution）」为触发条件；CC BY / BY-SA 的署名义务以「Share（向公众提供 Licensed Material 本体）」为触发条件。只卖推理结果、不交付模型本体时，这些义务按原文直读**不被触发**【推断】。此时页脚署名是自愿的、成本为零的保险，而不是合法性的来源。
2. **一旦分发**（给客户私有化交付包、Docker 镜像、桌面 / 移动 App 内嵌权重、公开仓库或模型镜像里放权重 / 代码），**页脚一行字对多数许可不够**：Apache / MIT / BSD / OpenMDW / NVIDIA 都要求把**许可全文（或版权+许可声明）随分发物一起给**，网站固定页面只能作补充，不能替代分发包内的文件（理由逐条见 §2–§8）。**唯一明确允许「链接代替全文、合理方式即可」的，是 CC BY 与 CC BY-SA**——固定致谢页对 CC 系是原文支持的合规方式，前提是条目写全五要素（§2.2）。
3. **署名治不了的病**：训练数据权利链（如 CN-Celeb 禁商用、VoxCeleb 版权归原视频主，见 03 路）、gated 下载条件、NVIDIA 协议的可撤销 / 单方更新 / 赔偿条款——这些与署名无关，页脚写得再全也不消除。

---

## 1. 触发条件总览：义务何时被点火

| 许可 | 商用本身 | 署名 / 附文义务的触发点（原文） | 纯 SaaS 不分发时 | 分发权重 / 二进制时 |
|---|---|---|---|---|
| CC BY 4.0 | 允许（含改编） | Share Licensed Material（含修改版）时，§3(a) | 按直读不触发【推断】 | 触发；固定页可合规（§2） |
| CC BY-SA 4.0 | 允许（含改编） | 署名同 BY；SA 另需 Share **Adapted Material**，§3(b) | 两者均不触发【推断】 | 署名同 BY；分享改编权重则 SA 传染该改编物（§3） |
| Apache-2.0 | 允许 | Redistribution 时 §4(a)–(d) | 不触发 | 触发；须随包给许可副本等（§4） |
| MIT | 允许（明文含 sell） | 副本 / 实质部分中须含版权+许可声明 | 不触发 | 触发；声明须在副本内（§5） |
| BSD-2 / BSD-3 | 允许 | Redistribution（源码 / 二进制）时 | 不触发 | 触发；二进制须在随附文档 / 材料中复现声明（§6） |
| OpenMDW-1.1 | 允许（无限制 deal in） | distribute 任何部分 Model Materials 时 | 不触发 | 触发；分发内保留协议副本 + 版权 / 来源通知（§7） |
| NVIDIA Open Model | 明文 commercially usable | distribute Model 时 §3.1；但**使用条件**（§2）不以分发为前提 | 署名不触发，但 §2 使用条件全程适用 | 触发；协议副本 + Notice 文件内固定句（§8） |

两个边界情形先说清：

- **把权重上传到自己的 Serverless / 云厂商**：这是为运行而复制，通常不构成对公众的分发；但若镜像仓库是公开的、或交付给客户自托管，即构成分发【推断】。原文均未对「云上部署」单设条款，查不到专门规定。
- **输出物（说话人标签 + 时间轴）**：OpenMDW 与 NVIDIA 明文不限制输出（§7、§8）；其余五种许可原文对推理输出**均无专门条款，查不到**。按定义直读，时间轴是关于用户音频的事实性结果，不是权重 / 代码的副本或改编物，不落入上述触发点【推断】。例外是把输出与权重打包一起交付——那时触发的是权重分发，不是输出本身。

---

## 2. CC BY 4.0

原文：https://creativecommons.org/licenses/by/4.0/legalcode.en （2026-12-25 访问）。deed（摘要，无法律效力）见 06 路引用的 https://creativecommons.org/licenses/by/4.0/deed.en 。

### 2.1 原文要点

- 授权：全球、免版税、不可撤销，可 reproduce and Share、可 produce / reproduce / Share Adapted Material（§2(a)(1)）。无 NC、无 SA、无领域 / 收入限制。
- 署名义务（§3(a)(1)）：**If You Share** the Licensed Material (including in modified form)，必须：
  1. 保留许可方随材料提供的：(i) 创作者及指定署名对象的标识（按许可方请求的合理方式）、(ii) 版权通知、(iii) 指向本许可的通知、(iv) 免责声明通知、(v) 合理可行范围内的材料 URI / 超链接；
  2. **注明是否修改过**，并保留此前修改的注明；
  3. 注明材料以本许可授权，并附**许可全文，或其 URI / 超链接**（二选一，链接即可）。
- 履行方式（§3(a)(2)）：可用与媒介、手段、语境相称的**任何合理方式**满足；原文举例：提供一个包含所需信息的资源的 URI / 超链接，即可合理满足。
- 不得暗示背书（§2(a)(6) No endorsement）；专利与商标权**不在授权内**（§2(b)(2)）；不得对下游施加额外限制或技术措施（§2(a)(5)(B)）。
- 违约自动终止、30 天内纠正可自动恢复（§6）。

### 2.2 页脚 / 固定页够不够

**够——这是七种许可里唯一由原文直接支持「固定页 + 链接」合规的。** §3(a)(1)(C) 允许链接代替许可全文，§3(a)(2) 允许链接到含全部信息的页面。但「页脚一行 Powered by X, CC BY 4.0」**不够**，因为它通常漏掉：版权通知、免责声明通知、材料来源链接、修改注明。合规形态是：页脚放短句 + 链接到固定「开源许可 / 致谢」页，固定页上每个 CC BY 组件一条完整条目（五要素齐全）。

页脚文案要点（模板，`<>` 替换为实际值）：

> 说话人分离由 <模型名>（© <权利人>）提供，依 CC BY 4.0 授权；来源：<模型页 URL>；许可：https://creativecommons.org/licenses/by/4.0/ ；<未修改 / 已修改：如转换为 ONNX、量化、阈值调整>。详见本站《开源许可》页。

固定页条目还须含：许可方提供的版权通知原文、免责声明通知（如模型卡 / 仓库里有，照抄保留；没有则不虚构）。

### 2.3 SaaS 与输出

纯 SaaS 不 Share 权重本体时 §3(a) 按直读不触发【推断】（06、09 路同此读法）；但照样署名成本为零，且覆盖「将来转私有化交付」时忘记补署名的风险，建议照放。输出物无专门条款，查不到；时间轴不构成 Licensed Material 的 Share【推断】。

### 2.4 对应模型（引 01–18 路）

权重 CC BY 4.0：pyannote speaker-diarization-community-1（06 路，gated 下载另计）、Sortformer v2（09 路）、WeSpeaker VoxCeleb 权重（03/10 路）、TitaNet-Large（03 路）。注意 WeSpeaker 的 CN-Celeb 中文权重继承数据集禁商用，**不属本节**，署名也救不了（03 路）。

---

## 3. CC BY-SA 4.0

原文：https://creativecommons.org/licenses/by-sa/4.0/ （deed，2026-12-25 访问）；legalcode 全文 https://creativecommons.org/licenses/by-sa/4.0/legalcode （该 URL 见于 CC 官方文本转引，2026-12-25 检索核到 §1 Share 定义与 §3(b) 原文）。ShareAlike 解释页：https://wiki.creativecommons.org/ShareAlike_interpretation （2026-12-25 检索）。

### 3.1 与 BY 的差异：只有 §3(b) ShareAlike

署名义务与 BY 逐字同构（§3(a)）。额外条件 §3(b)：**若 Share 自己制作的 Adapted Material**，则：

1. 你对该 Adapted Material 中你的贡献所施加的 Adapter's License，必须是相同 License Elements 的 CC 许可（本版或 later）或 BY-SA Compatible License；
2. 须附 Adapter's License 全文或 URI / 超链接（合理方式即可）；
3. 不得对 Adapted Material 施加额外 / 不同条款或技术措施限制下游行使该许可权利。

Adapted Material 定义（§1(a)）：源于 Licensed Material、且其翻译 / 改变 / 编排 / 转换 / 修改达到「需经版权许可」程度的材料。技术性格式转换不产生 Adapted Material（§2(a)(4)，与 BY 同）。

### 3.2 SA 传染范围（本节为直读 + 推断，逐项标注）

- **只传染 Adapted Material 本身，不传染整个产品**【原文 + CC 解释页】：SA 条件只及于你制作并分享的改编物中你的贡献；把 SA 材料原样与无关材料并置（mere aggregation / collection）不产生改编物，不触发 SA。落到 diarization：网站代码、自研 ASR、聚类后处理、商业条款，不因「用了 BY-SA 权重跑服务」而被要求 BY-SA。
- **纯 SaaS 不分发：SA 不触发**【原文条件句直读】。§3(b) 的前提是 Share Adapted Material；内部量化 / 微调 / 蒸馏后只在自己服务器上跑、不向公众提供该改编权重，SA 不点火。CC 解释页同旨：不 obligated to share 自己制作的改编物。署名同理不触发（同 §2.3）。
- **分发改编权重：SA 点火**。把微调 / 合并 / 蒸馏出的新权重随产品交付或公开，须以 BY-SA 4.0（或 later 同要素 / 兼容许可）授权你对该权重的贡献、附许可链接、不得加额外限制（如「禁止再分发」「仅限付费用户使用该权重」与 SA 冲突）。注意这不要求你公开训练数据或源码——CC 文本无源码公开概念，查不到此类义务；但下游拿到权重后可依 BY-SA 再分发，这是商业模式上要先想清的。
- **格式转换的灰区**【推断】：ONNX 导出、GGUF 转换这类纯格式 / 技术修改，按 §2(a)(4) 不产生 Adapted Material，SA 不触发、但 §3(a) 署名在 Share 时仍触发。量化（int8）是否只是技术修改、还是改变了参数值的改编，原文无针对权重的规定，**查不到**定论；稳妥做法是分发量化权重时按「已修改」注明署名（BY 部分），SA 是否适用留法务判断，或干脆不分发权重。
- **输出物**：无专门条款，查不到。说话人时间轴不是权重的改编物，SA 不及于输出【推断】；但若输出里嵌入了 SA 材料本体（如把 SA 样本音频拼进结果），另当别论，与 diarization 无关。
- **代码套 BY-SA 的额外含糊**：CC 许可为内容设计，未定义软件的「改编」边界（链接、编译、权重与代码打包算不算 Adapted Material，原文查不到）。权重 BY-SA + 自研代码分开交付 / 分开授权，是降低含糊的常规做法【推断】。

### 3.3 页脚文案要点

与 BY 相同五要素，另加两点：许可名写全 **CC BY-SA 4.0** 并链接 https://creativecommons.org/licenses/by-sa/4.0/ ；若分发改编权重，固定页须再加一句 Adapter's License 声明：

> <改编权重名> 系 <原模型>（© <权利人>，CC BY-SA 4.0，来源 <URL>）之改编（<修改说明>）；本改编物依 CC BY-SA 4.0 授权：<许可链接>。

### 3.4 对应模型

01–18 路候选里**未发现**权重为 CC BY-SA 4.0 的主流 diarization 模型（本路 grep 核过，查不到）；本节是为后续新模型出现 BY-SA 时备的分类规则。若将来遇到：SaaS 可用且页脚署名足够；分发改编权重则接受 SA 再分发后果，或不分发。

---

## 4. Apache-2.0

原文：http://www.apache.org/licenses/LICENSE-2.0 （2026-12-25 访问，跳转至 https://www.apache.org/licenses/LICENSE-2.0 ）。

### 4.1 原文要点（§4 Redistribution 四条件）

分发 Work 或 Derivative Works（任何媒介、源码或目标形式）时必须：

- (a) 给每个接收者**一份本许可副本**；
- (b) 修改过的文件须带**显著声明**说明你改过；
- (c) 分发的 Derivative Works 源码形式中，保留原作的全部版权、专利、商标与署名通知（与衍生部分无关者除外）；
- (d) 若原作含 NOTICE 文本文件，分发的衍生作品须在以下任一处含 NOTICE 中署名通知的可读副本：随附的 NOTICE 文件、源码 / 文档、或**衍生作品生成的展示界面中通常出现第三方通知之处**。

另：商标不授权（§6），仅允许为说明来源与复现 NOTICE 内容的合理惯常使用；专利授权 + 主动提起专利诉讼则专利授权终止（§3）；可对自己的修改加自己的版权声明与不同许可条款，前提是整体合规（§4 末段）；Derivative Works 不含与原作可分离、或仅通过接口链接的作品（§1 定义）。

### 4.2 页脚 / 固定页够不够

- **纯 SaaS：§4 不触发**，页脚署名纯属自愿【直读】。
- **分发时：页脚不够，固定页也不够单独承担**。(a) 要求给接收者许可副本——把全文放在网站固定页、包里只放链接，是否算「give a copy」原文未明说，查不到支持链接替代的条款（与 CC 明文允许链接形成对照）。(d) 的「展示界面」选项只覆盖 NOTICE 内容的复现位置，不替代 (a)。合规形态：分发包内放 LICENSE 全文 + NOTICE（如上游有）+ 修改声明；网站固定页再镜像一份作公开致谢，是加分不是替代。
- 改动注明是**文件级**的（(b) modified files carry prominent notices），页脚一句「已修改」不能替代被改文件内的声明【直读】。权重场景下「文件」如何对应（改了权重文件 / 配置）原文未针对模型规定，查不到；实操上在包内 README / NOTICE 写明转换 / 量化 / 微调事实【推断】。

### 4.3 页脚文案要点（自愿致谢 / 固定页条目）

> <组件名> © <权利人>，依 Apache License 2.0 授权（全文见本站《开源许可》页 / 随附 LICENSE 文件）；<如适用：本产品对其作了 <修改说明>>。

商标红线：不得用权利人商标 / 产品名给自己产品命名或暗示官方背书（§6）；「基于 X 构建」的事实性描述属合理说明来源范围【推断】。

### 4.4 对应模型（引 01–18 路）

代码 Apache-2.0：3D-Speaker（01 路）、NeMo-Speech.cpp 运行时（05 路）。权重 Apache-2.0（卡面声明）：CAM++ 系列、FSMN-VAD（01/02 路，含 FSMN-VAD 与 FunASR 模型协议何者为准的未决项，见 01 路硬伤——那是权重归属问题，不是 Apache 条款问题）、SpeechBrain ECAPA-TDNN 权重（03 路）。权重套 Apache 时，(b)(c) 的「文件 / 源码形式」如何映射到 .onnx / .pt，原文查不到模型专属规定，按 §4.2 实操处理。

---

## 5. MIT

原文：https://opensource.org/licenses/MIT （2026-12-25 访问）。

### 5.1 原文要点

授权：免费 deal in the Software without restriction，明文包括 use / copy / modify / merge / publish / distribute / sublicense / **sell**。唯一条件一句：

> 版权通知与本许可声明须包含于软件的**全部副本或实质部分**中。

无改动注明要求、无 NOTICE 机制、无商标条款、无专利授权条款（均查不到——是原文没有，不是遗漏）。「实质部分」未定义。

### 5.2 页脚 / 固定页够不够

- **纯 SaaS：不触发**（用户没拿到副本）【直读】。
- **分发时：页脚一行不够**；须把「© <年> <权利人> + MIT 全文」**包含在副本内**（包内 LICENSE 文件是最稳形态）。固定页全文 + 包内指向固定页的说明，是否满足「included in all copies」原文未明说，查不到链接替代条款；离线交付时固定页更不在副本内。结论同 Apache：包内文件为主，固定页为辅。
- 商标：MIT 不授权也不禁止商标使用；用权利人名义宣传仍受商标法与反不正当竞争约束，许可本身查不到背书授权。页脚致谢用事实性表述即可。

### 5.3 页脚文案要点

> <组件名> © <权利人>，依 MIT License 授权；许可全文见本站《开源许可》页（分发包内含 LICENSE 文件）。

固定页条目须复现 MIT 全文并填对版权行（年份 + 权利人照上游 LICENSE 抄，不自创）。

### 5.4 对应模型（引 01–18 路）

代码 MIT：pyannote.audio（06 路）、FunASR 工具包代码（02 路；权重另计）。权重 MIT：pyannote/segmentation-3.0（01 路，gated 下载另计）、speaker-diarization-3.1 权重（06 路对照表）。

---

## 6. BSD（2-Clause 与 3-Clause）

原文：BSD-2-Clause https://spdx.org/licenses/BSD-2-Clause.html ；BSD-3-Clause https://spdx.org/licenses/BSD-3-Clause.html （均 2026-12-25 访问）。任务书只写「BSD」，两档都核；实际遇到哪档以组件 LICENSE 原文为准，另有 BSD-4-Clause（广告条款）等变体，本路未核、遇到再查。

### 6.1 原文要点

共同条件：源码再分发须保留版权通知、本条件清单与免责声明（条款 1）；**二进制再分发**须在**随分发提供的文档和 / 或其他材料**中复现版权通知、条件清单与免责声明（条款 2）。无改动注明要求、无专利 / 商标授权条款（查不到）。

BSD-3 独有条款 3：未经事先书面许可，不得用版权持有人或贡献者姓名**背书或推广**衍生产品。

### 6.2 页脚 / 固定页够不够

- **纯 SaaS：不触发**【直读】（无再分发）。
- **分发二进制时**：条款 2 的「documentation and/or other materials provided with the distribution」是七种许可里对「文档承载声明」写得最明确的——产品文档 / 固定许可页**若随分发提供或在产品内可达**，有原文依据承载 BSD 声明【直读 + 推断】；但纯网站页脚、且交付物离线时用户看不到，是否算「provided with」存疑。稳妥形态仍是包内 LICENSE / NOTICE 文件 + 固定页镜像。
- BSD-3 页脚致谢注意：事实性署名（「含 X，BSD-3-Clause」）与「用其姓名推广产品」是两回事；把权利人名字放进广告语 / 产品名即踩条款 3【直读】。

### 6.3 页脚文案要点

> <组件名> © <权利人>，依 BSD-<2/3>-Clause 授权；版权通知、条件与免责声明全文见本站《开源许可》页（分发包内含 LICENSE 文件）。

固定页须复现三件套：版权行 + 条件清单 + 免责声明，缺一不算复现。

### 6.4 对应模型（引 01–18 路）

代码 BSD-2：WhisperX（分离能力实为 pyannote，权重 CC BY 另计）、whisper-diarization（同理权重另计）；scikit-learn 谱聚类零件 BSD（11 路提及、未逐个核原文）。即 BSD 在本领域多为**代码 / 零件层**，权重层另有许可，署名取并集。

---

## 7. OpenMDW-1.1

原文：https://openmdw.ai/license/1-1/ （2026-12-25 访问，全文仅数段）。04 路已逐条核过，本节按分类学角度补齐页脚判定。

### 7.1 原文要点

- 对象定义：Model Materials = 模型（架构 + 参数）+ 随附相关制品（数据、文档、软件）。这是七种里**唯一为模型权重而写**的许可。
- 授权：免费、without restriction 地 deal in Model Materials，含版权、专利、数据库、商业秘密权利。
- 唯一分发义务：**If you distribute any portion** of the Model Materials，须在分发中保留 (1) 本协议副本，(2) Model Materials 中适用于该分发的全部版权通知与**来源通知**（notices of origin）。
- 输出：明文**不施加任何限制或义务**于使用 Model Materials 生成的输出的使用、修改、分享。
- 防御性终止：主动起诉主张 Model Materials 侵专利 / 版权，授权终止（被诉反击除外）。
- AS IS + 使用者自负第三方权利清理（clearing rights）。
- 原文**没有**：UI 署名要求、改动注明要求、NOTICE 文件名要求、商标条款（商标既未授权也未提及，查不到）、收入 / 用户数 / 领域限制。

### 7.2 页脚 / 固定页够不够

- **纯 SaaS：无义务**，页脚署名纯自愿；输出商用明文无限制。这是「署名即可商用」问题下**最宽松**的一档——其实连署名都不要求。
- **分发时：页脚 / 固定页链接不够替代**「retain in your distribution (1) a copy of this agreement」——协议副本须在分发物内；来源通知同理随包保留。固定页可镜像全文作公开记录。
- 商标：原文沉默不等于授权；不得用 NVIDIA 等权利人商标 / logo 暗示背书，依据是商标法而非本协议【推断】。

### 7.3 页脚文案要点（自愿）

> 说话人分离模型 <模型名> © <权利人>，依 OpenMDW-1.1 授权（https://openmdw.ai/license/1-1/ ）。

### 7.4 对应模型与一个坑

Nemotron-3-Diarization 权重 OpenMDW-1.1（04/05 路），运行时 NeMo-Speech.cpp 代码 Apache-2.0，两层分开署名 / 附文。

**坑（本路实测）**：2026-12-25 检索中出现把 OpenMDW 写成「NVIDIA Open Model Data Warehouse License」、附带 §3 再分发 / §4 固定署名句 / §6 商标等条款的第三方页面，与 openmdw.ai 官方原文**不一致**。判定一律以 https://openmdw.ai/license/1-1/ 原文为准，不要抄第三方「OpenMDW」文本进分发包。

---

## 8. NVIDIA Open Model License

原文：https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license （Last Modified: October 24, 2025；2026-12-25 访问）。09 路已核 Sortformer v2.1 适用本协议，本节补分类判定。

### 8.1 原文要点

- 明示：Models are commercially usable；可创建与分发 Derivative Models；**不主张输出所有权**（§2.4 另言输出责任在使用者）。
- 分发义务 §3.1：分发 Model 时，给接收者**一份本协议**，并在随附的 **“Notice” 文本文件**中含固定署名句：*“Licensed by NVIDIA Corporation under the NVIDIA Open Model License”*。
- §3.2 Cosmos 专属：分发 / 提供含 NVIDIA Cosmos Model 的产品或服务等情形，须在相关网站 / UI / 博客 / about 页 / 产品文档放 “Built on NVIDIA Cosmos”——**这是七种许可里唯一明文要求网站 / UI 展示署名的条款，但只适用于 Cosmos 模型**。Sortformer / diarization 模型非 Cosmos，按原文不触发【直读】；将来若用 Cosmos 系模型做分离相关功能，页脚 / about 页即成硬义务。
- §3.3：可对自己的修改加自己的版权声明与不同许可条款（整体合规前提下）。无改动注明要求（查不到）。
- 商标 §5：不授权使用 NVIDIA 商号 / 商标 / 产品名，合理说明来源与复现 Notice 内容除外。
- **非署名的重条款**（页脚治不了）：授权明文 **revocable**（§2.2，依 §2.1）；NVIDIA 可随时更新协议以合规，使用者须遵守更新版或停止复制 / 使用 / 分发（§2.1）；绕过 Guardrail 自动终止；提起版权 / 专利诉讼终止；使用须符合 NVIDIA Trustworthy AI 条款（§2.3，并入外部文本）；使用者赔偿 NVIDIA 第三方索赔（§8 Indemnity）；特拉华州法律 + 加州 Santa Clara 县专属管辖（§10）；出口管制合规（§11）。

### 8.2 页脚 / 固定页够不够

- **纯 SaaS**：§3.1 署名不触发（未分发 Model）；但 §2 使用条件（Trustworthy AI、可撤销、更新或停用、赔偿、管辖）**不以分发为前提，SaaS 照样受约束**。页脚署名对这些条款无任何抵销作用。
- **分发时**：页脚 / 固定页**不够**——§3.1 指定署名句须在随分发的 “Notice” 文本文件内，且须给协议副本。网站署名不能替代 Notice 文件（Cosmos 的 §3.2 是额外义务，不是替代关系）。

### 8.3 页脚文案要点（自愿致谢；分发时另备 Notice 文件）

> <模型名> 依 NVIDIA Open Model License 授权使用；Licensed by NVIDIA Corporation under the NVIDIA Open Model License。

注意商标 §5：可事实性说明来源，不得把 NVIDIA / 模型名用作自有产品品牌或暗示背书。

### 8.4 对应模型

Sortformer v2.1 权重（09 路）。与同系对比：v1 CC BY-NC-4.0 商用出局、v2 CC BY 4.0（§2 规则）、v2.1 本协议——同模型三版本三许可，选版即选许可，署名文案不可混用。

---

## 9. 代码 vs 权重：diarization 常见组合的义务并集

引 01–18 路结论，组合形态举例（模型选型不在本路重做）：

| 组合 | 代码层 | 权重层 | 纯 SaaS 页脚 | 分发时额外动作 |
|---|---|---|---|---|
| pyannote community-1 | MIT（pyannote.audio） | CC BY 4.0（gated 下载） | 固定页 CC 五要素条目即覆盖权重层；代码层自愿致谢 | 包内 MIT LICENSE 全文；CC 条目随文档 / 固定页；权重再分发带署名 |
| Sortformer v2 | 依集成方式另计 | CC BY 4.0 | 同上 | 同上 |
| Sortformer v2.1 | 依集成方式另计 | NVIDIA Open Model | 页脚自愿；§2 使用条件全程适用 | 协议副本 + Notice 文件固定句 |
| Nemotron-3-Diarization | Apache-2.0（NeMo-Speech.cpp） | OpenMDW-1.1 | 页脚自愿，两层均无硬义务 | 包内 Apache LICENSE（+NOTICE 如有）+ OpenMDW 协议副本与来源通知 |
| 3D-Speaker / CAM++ | Apache-2.0 | Apache-2.0（卡面声明，FSMN-VAD 归属未决见 01 路） | 页脚自愿 | 包内 LICENSE + 修改声明 + NOTICE 复现 |
| WhisperX 形态 | BSD-2 | pyannote CC BY 4.0 | CC 五要素条目 | BSD 三件套随文档 / 包内 + CC 条目 |

通则：**权重许可决定署名文案，代码许可决定包内文件**；两层触发条件不同（CC 看 Share、其余看分发），取并集执行不会错。

---

## 10. 义务强度排序

分两个维度排，避免把「署名负担」与「整体商业风险」混为一谈。

### 10.1 署名 / 附文负担（分发场景，从重到轻）

1. **CC BY-SA 4.0**——署名五要素 + 分享改编物时 SA 授权与无额外限制，唯一带 copyleft 的。
2. **CC BY 4.0**——署名五要素最细（版权 / 免责 / 来源 / 修改注明），但链接可代全文、固定页可合规，执行成本低。
3. **Apache-2.0**——许可副本 + 文件级修改声明 + 通知保留 + NOTICE 复现，件数最多。
4. **NVIDIA Open Model**——协议副本 + Notice 文件固定句，动作简单但位置写死。
5. **BSD-3-Clause**——三件套复现 + 不得用姓名背书推广。
6. **BSD-2-Clause ≈ MIT ≈ OpenMDW-1.1**——一份声明 / 协议副本随包即可；OpenMDW 另有输出明文豁免，对权重场景最贴合。

### 10.2 整体商业风险（SaaS 场景，从高到低）

1. **CC BY-SA 4.0**——SaaS 本身安全；风险在将来分发改编权重时 SA 再分发后果，以及量化是否算改编的灰区。
2. **NVIDIA Open Model**——署名轻，但可撤销、单方更新或停用、Trustworthy AI 并入、赔偿与境外管辖，是唯一「用着用着条款会变」的。
3. **CC BY 4.0**——不可撤销、规则清晰；风险只在署名漏要素（固定页写全即可消除）。
4. **Apache-2.0**——不可撤销、含专利授权；风险在分发时漏 NOTICE / 修改声明。
5. **BSD-3 / BSD-2 / MIT**——不可撤销（原文未写撤销条款）、义务极简；无专利授权是相对 Apache 的弱点。
6. **OpenMDW-1.1**——为权重而写、输出明文无限制、无 UI 署名；残余风险是协议较新（04 路记 OSI 审批未决）与自负权利清理——后者各宽松许可皆有，只是它写得直白。

### 10.3 直接回答 cat哥的问题

「页脚 / 固定页署名就能合法商用」成立的范围：

- **纯 SaaS 收费**：七种许可**全部可商用**，且页脚署名在法律上多为自愿——真正决定合法性的是许可本身允许商用（BY / BY-SA / Apache / MIT / BSD / OpenMDW / NVIDIA 均允许），不是署名动作。署名照放，作保险与礼貌。
- **分发权重 / 二进制**：只有 **CC BY / CC BY-SA** 能靠「固定页完整条目 + 链接」合规（BY-SA 另受 SA 约束）；其余五种必须**随包附许可 / 声明文件**，页脚只能补充。
- **署名永远不够的情形**：NC 许可（如 Sortformer v1）、训练数据禁商用权重（如 CN-Celeb 系）、gated 条件未履行、NVIDIA §2 使用条件——这些与署名无关，须换模型 / 换版本 / 谈授权。

---

## 11. 固定「开源许可」页的建议结构（实操）

一个页面覆盖全部组件，每组件一条，字段固定：

1. 组件名 + 用途（代码 / 权重分开列）；
2. 权利人 + 版权通知原文（照上游抄）；
3. 许可名 + 许可链接（CC 系链接 deed / legalcode；其余链接本站镜像的全文锚点）；
4. 来源 URL（模型页 / 仓库，CC 系为五要素之一，其余为自愿）；
5. 修改说明（未修改 / 转换 / 量化 / 微调 / 阈值调整——CC 系必填，Apache 分发时文件级声明另行落实）；
6. 免责声明通知（上游提供的照抄；MIT / BSD / Apache 条目直接复现全文即含）；
7. NVIDIA 条目含固定句；OpenMDW 条目含协议链接。

页脚只放一句总括 + 链接到该页，例如：「本站说话人分离功能使用了开源模型与组件，署名与许可见《开源许可》。」——页脚负责可达性，固定页负责完整性，分发包负责随附文件，三层不互相替代。

---

## 12. 查不到 / 未核实清单

1. CC 系、Apache、MIT、BSD 对**推理输出**的专门条款：原文均查不到，本文按定义直读推断输出不触发义务。
2. 量化 / 蒸馏权重在 CC 下是否构成 Adapted Material：原文无权重专属规定，查不到定论（§3.2）。
3. Apache §4(b)(c)「文件 / 源码形式」对权重文件的映射：原文查不到模型专属规定，按包内 README / NOTICE 实操（§4.2）。
4. 「固定页链接」是否满足 Apache §4(a) / MIT「included in all copies」/ OpenMDW「retain in your distribution」：原文均无链接替代条款，查不到支持依据，故按不够处理。
5. BSD-4-Clause 及其他 BSD 变体：本路未核，遇到具体组件再查其 LICENSE 原文。
6. CC BY-SA 4.0 权重 diarization 模型：01–18 路候选中查不到，本节为规则备查。
7. 各模型卡 / gated 条款是否在标准许可外附加条件：属逐模型核查，已在 01–18 路各自处理，本路不重复。

## 来源（全部 2026-12-25 访问 / 检索）

- CC BY 4.0 legalcode：https://creativecommons.org/licenses/by/4.0/legalcode.en
- CC BY-SA 4.0 deed：https://creativecommons.org/licenses/by-sa/4.0/ ；legalcode：https://creativecommons.org/licenses/by-sa/4.0/legalcode ；ShareAlike 解释：https://wiki.creativecommons.org/ShareAlike_interpretation
- Apache-2.0：http://www.apache.org/licenses/LICENSE-2.0
- MIT：https://opensource.org/licenses/MIT
- BSD-2-Clause：https://spdx.org/licenses/BSD-2-Clause.html ；BSD-3-Clause：https://spdx.org/licenses/BSD-3-Clause.html
- OpenMDW-1.1：https://openmdw.ai/license/1-1/
- NVIDIA Open Model License：https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license
- 模型—许可对应：`commercial/01-18` 各路（01 3D-Speaker、02 FunASR、03 embedding、04/05 Nemotron-3、06 pyannote community-1、09 Sortformer、10 WeSpeaker、11 SpeechBrain/WhisperX 等）
