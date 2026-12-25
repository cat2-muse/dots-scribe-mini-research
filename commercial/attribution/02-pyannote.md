# 02 pyannote：署名即可商用核查（community-1 + segmentation-3.0 + embedding）

> 路线：署名即可商用的说话人分离模型深研第 02 路。cat哥愿意在收费网站页脚署名，本文回答「页脚署名够不够、怎么写、SaaS 形态是否满足」。
> 复核日期：2026-12-25。纯桌面核查，未运行模型、未下载权重。精度/部署数字复用并复核 `../06-pyannote-community1.md`（2026-12-25），不重做。
> 证据分级：**A**=官方模型卡/官方仓库/许可原文；**B**=第三方一手清单；**推断**=本文逻辑推导。**本文非法务意见**，上线前建议法务过目（06 未核实项第 10 条仍然成立）。

## 结论先行

1. **可以商用，页脚署名这条路走得通。** 整包 `pyannote/speaker-diarization-community-1` 权重 CC-BY-4.0【A】，无 NC、无 SA、无字段/用途限制；唯一实质条件是署名。CC BY 4.0 法律文本 §3(a)(2) 明文允许「以与媒介、手段、语境相称的任何合理方式」满足署名，并举例可用「指向包含所需信息的资源的 URI 或超链接」【A】——**收费网站页脚放短署名 + 链接到站内「开源许可/致谢」页放全量声明，是该条款的典型合规形态**（推断，依据见 §3）。
2. **逐件许可（代码与权重分开，详见 §1 表）**：community-1 整包权重 CC-BY-4.0；segmentation-3.0 独立仓权重 MIT（Copyright (c) 2023 CNRS）；embedding（WeSpeaker ResNet34-LM）权重 CC-BY-4.0（其代码仓 Apache-2.0，两者不可混）；PLDA 参数随整包 CC-BY-4.0；pyannote.audio 代码 MIT（Copyright (c) 2020 CNRS）。**注意**：segmentation 单独是 MIT，但它被打包进 community-1 后整包标 CC-BY-4.0，保守做法是整包按 CC-BY-4.0 署名、同时保留 MIT 版权声明，不可宣称整包是 MIT。
3. **SaaS 纯内部使用：署名义务是否触发有解释空间，但页脚署名可以一并满足。** CC BY 4.0 §3(a)(1) 的署名条件以「If You Share the Licensed Material」为前提，§1(i) 把 Share 定义为向公众提供材料（复制、公开展示、发行、传播、使公众可获取等）【A】。纯 SaaS 只把说话人时间戳结果返回给付费用户、不分发权重，是否构成 Share 存在解释空间（推断）；但只要照样在页脚+许可页署名，无论触发与否都已满足，成本为零。**反之，一旦分发含权重的制品**（镜像、私有化交付包、客户端 SDK、公开下载），Share 明确触发，且署名必须随制品走——此时只有网站页脚不够，制品内须附 NOTICE/许可文件（见 §4）。
4. **gated 是留资门、不是许可限制**【A】：community-1 填 Company/university + Use case 单选，同意偶发营销邮件；segmentation-3.0 独立仓填 Company/university + Website。工程含义只是构建流水线不能匿名拉权重，须人工接受一次后预置进自己的制品库（CC-BY-4.0/MIT 均允许再分发，署名随行）。
5. **精度/成本复核无变化**（06 结论）：中文 DER（全自动、无 forgiveness collar、重叠全计口径）AISHELL-4 11.7%、AliMeeting channel 1 20.3%、RAMC 20.8%【A】；原生 PyTorch 形态塞 1–2 核 Serverless 约实时量级（推断 RTF 0.9–1.8）、RSS 约 3.8GiB【B】，成本墙在运行时不在许可。署名解决了「能不能用」，没解决「跑不跑得起」。

## 1. 逐件许可与署名义务原文

### 1.1 总表（2026-12-25 复核）

| 件 | 类型 | 许可 | 署名/保留义务 | gated | 来源【A】 |
|---|---|---|---|---|---|
| `pyannote/speaker-diarization-community-1` 整包（segmentation/ + embedding/ + plda/ + config） | 权重 | **CC-BY-4.0** | 适当署名 + 许可链接 + 标明改动 + 不得暗示背书（§2） | 是：公司/大学 + 用途 | 模型卡 front-matter `license: cc-by-4.0`，https://huggingface.co/pyannote/speaker-diarization-community-1/blob/main/README.md |
| `pyannote/segmentation-3.0` 独立仓 | 权重 | **MIT** | 保留版权声明与许可声明于所有副本/实质部分 | 是：公司/大学 + Website | front-matter `license: mit`，https://huggingface.co/pyannote/segmentation-3.0/blob/main/README.md ；LICENSE 原文 Copyright (c) 2023 CNRS，https://huggingface.co/pyannote/segmentation-3.0/blob/main/LICENSE |
| `pyannote/wespeaker-voxceleb-resnet34-LM`（embedding，WeSpeaker 权重包装） | 权重 | **CC-BY-4.0** | 同 CC-BY-4.0 署名 | 模型卡无 gated 字段（查不到 gated 条款） | front-matter `license: cc-by-4.0`，https://huggingface.co/pyannote/wespeaker-voxceleb-resnet34-LM/blob/main/README.md |
| PLDA 参数（`plda/plda.npz`、`plda/xvec_transform.npz`，VBx 用） | 权重/参数 | **CC-BY-4.0**（随整包） | 同 CC-BY-4.0 署名；另有指定署名句（B 级，见下） | 随整包 gated | 整包许可【A】同上；组件清单【B】https://huggingface.co/FinDIT-Studio/dia-models |
| `pyannote.audio` 库 | 代码 | **MIT** | 保留版权声明与许可声明 | 否（pip 安装） | 仓库 License: MIT，https://github.com/pyannote/pyannote-audio ；LICENSE 原文 Copyright (c) 2020 CNRS，https://raw.githubusercontent.com/pyannote/pyannote-audio/HEAD/LICENSE |
| `wenet-e2e/wespeaker` 工具包 | 代码 | **Apache-2.0** | 保留版权/许可/NOTICE（如分发其代码） | 否 | 仓库 License: Apache License 2.0，https://github.com/wenet-e2e/wespeaker |

易混点（必须分开）：

- **WeSpeaker 代码 Apache-2.0 ≠ 权重 Apache-2.0。** embedding 权重官方卡标 CC-BY-4.0，理由原文引用 WeNet 政策：预训练模型随其数据集许可，VoxCeleb 权重随 CC BY 4.0【A，wespeaker 模型卡 License 节】。第三方包把该权重标成 Apache-2.0 的情况存在（FinDIT-Studio/dia-models 即如此标【B】），**不可采信**，以官方卡为准；cat哥若从第三方包拿 ONNX 权重，署名仍按 CC-BY-4.0 做。
- **segmentation-3.0 MIT ≠ community-1 整包 MIT。** 整包官方标 CC-BY-4.0。整包内 `segmentation/` 子目录文件与独立仓 segmentation-3.0 是否逐字节相同、官方是否明文声明该映射：**查不到官方声明**（模型卡只给 segmentation 论文引用 Plaquet23、embedding 引用 Wang2023、聚类引用 Landini2022【A】；子目录结构为第三方清单【B】）。因此不能以「segmentation 是 MIT」为由免除整包署名；若只单独取用 segmentation-3.0 独立仓权重（自研聚类/embedding 搭配），则只负 MIT 保留声明义务。
- **PLDA 指定署名句（B 级，建议照录）**：第三方组件清单转引上游 `plda/README.md` 称 PLDA 须署名 *"PLDA model trained by BUT Speech@FIT; integration of VBx in pyannote.audio by Jiangyu Han and Petr Pálka."*【B，FinDIT-Studio/dia-models，2026-12-25 复核】。上游原文在 gated 仓内、本文未直接核到；CC BY 4.0 §3(a)(1)(A)(i) 要求保留许可方指定的署名对象，照录此句成本为零，建议写入许可页。
- community-1 模型卡**未附显式版权声明行与免责声明行**（2026-12-25 抓取的 README 全文无 Copyright 行）：§3(a)(1)(A)(ii)(iv) 只要求保留「许可方随材料提供的」版权/免责声明，未提供的无从保留；许可页中写明「无担保，见 CC BY 4.0 §5」可覆盖免责指向（推断）。

### 1.2 CC BY 4.0 署名义务原文要点【A】

来源：deed https://creativecommons.org/licenses/by/4.0/deed.en 与法律文本 https://creativecommons.org/licenses/by/4.0/legalcode.txt ，均 2026-12-25 复核。deed 非法律文本，以 legalcode 为准。

- 授权（§2(a)(1)）：全球、免版税、不可撤销地复制并 Share 许可材料、制作并 Share 改编材料；deed 明说 *"for any purpose, even commercially"*。收费商用在授权范围内。
- 署名条件（§3(a)(1)）：*"If You Share the Licensed Material (including in modified form), You must"*——保留许可方提供的信息：创作者/指定署名对象标识、版权声明、指向本许可的声明、免责声明、材料 URI/超链接（合理可行范围内）；标明是否改动并保留先前改动标识；标明材料以本许可授权并附许可文本或其 URI/超链接。
- 满足方式（§3(a)(2)）：*"You may satisfy the conditions in Section 3(a)(1) in any reasonable manner based on the medium, means, and context in which You Share the Licensed Material. For example, it may be reasonable to satisfy the conditions by providing a URI or hyperlink to a resource that includes the required information."* ——这是页脚短署名 + 许可页全量声明的直接依据。
- 无背书（§2(a)(6)）：不得明示或暗示与许可方有关联、受其赞助/背书/官方认可。页脚文案不得写「pyannote 官方合作/授权」类表述。
- 无下游限制（§2(a)(5)(b)）：不得对许可材料施加限制接收者行使许可权利的额外条款或技术措施。若分发权重，不能给权重加「禁止商用/禁止再分发」条款；SaaS 服务条款约束的是服务本身，不应写成对权重的限制（推断）。
- 移除请求（§3(a)(3)）：许可方要求时，须在合理可行范围内移除 §3(a)(1)(A) 信息——极低概率事件，知悉即可。
- 商标/专利不在授权内（§2(b)(2)）：署名中提及 pyannote 名称作事实性指称可以，但不要用其 logo 作自家品牌背书（推断）。

### 1.3 MIT 署名义务原文要点【A】

segmentation-3.0 与 pyannote.audio 的 LICENSE 均为标准 MIT：可自由使用、复制、修改、合并、发布、分发、再许可、销售，条件仅一条——*"The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software."* 版权行分别为 `Copyright (c) 2023 CNRS`（segmentation-3.0）与 `Copyright (c) 2020 CNRS`（pyannote.audio）。落点：许可页或制品 NOTICE 中保留这两行 + MIT 全文或链接；纯 SaaS 不分发代码时该条件字面不触发，照样写进许可页零成本（推断）。

## 2. 页脚署名文案模板（中英各一）

设计原则：页脚放**短署名**（作品名 + 来源链接 + 许可链接 + 改动标识 + 指向许可页），许可页放**全量声明**（逐件清单 + PLDA 指定句 + MIT 版权行 + 免责指向）。短署名本身已含 §3(a)(1) 的核心要素，许可页链接再满足 §3(a)(2) 的超链接示例，双保险。

### 2.1 中文版（页脚短署名）

> 说话人分离由 [pyannote/speaker-diarization-community-1](https://huggingface.co/pyannote/speaker-diarization-community-1)（pyannote 团队）驱动，依 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 许可使用，权重未作改动。完整开源许可声明见[《开源许可与致谢》](/licenses)。

若做过改动（ONNX 转换/量化/换聚类实现/改阈值配置），把「权重未作改动」替换为对应改动标识，例如：「已作改动：转换为 ONNX 格式部署，权重数值未改」或「已作改动：聚类部分为自研实现」。§2(a)(4) 规定为行使许可权利所必需的技术性格式转换本身不构成改编材料，但标明改动是 §3(a)(1)(B) 的硬要求，写明转换事实最稳妥（推断）。

### 2.2 英文版（页脚短署名）

> Speaker diarization powered by [pyannote/speaker-diarization-community-1](https://huggingface.co/pyannote/speaker-diarization-community-1) by the pyannote team, used under the [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) license. Model weights unmodified. See our [open-source licenses page](/licenses) for full attribution.

改动版替换句：`Modified: converted to ONNX for deployment; weights otherwise unmodified.`

### 2.3 许可页全量声明模板（中英可同页并列，二选一亦可）

```markdown
# 开源许可与致谢 / Open-Source Licenses

## pyannote/speaker-diarization-community-1（说话人分离模型权重）
- 来源 Source: https://huggingface.co/pyannote/speaker-diarization-community-1
- 作者 Authors: pyannote team (Hervé Bredin et al.)
- 许可 License: Creative Commons Attribution 4.0 International (CC BY 4.0)
  https://creativecommons.org/licenses/by/4.0/
- 改动 Changes: 无 / None.（或如实填写：ONNX 转换、量化、自研聚类等）
- PLDA model trained by BUT Speech@FIT; integration of VBx in
  pyannote.audio by Jiangyu Han and Petr Pálka.
- 嵌入模型 Speaker embedding: pyannote/wespeaker-voxceleb-resnet34-LM
  (WeSpeaker ResNet34-LM, Wang et al.), CC BY 4.0,
  https://huggingface.co/pyannote/wespeaker-voxceleb-resnet34-LM
- 无担保：许可材料按「原样」提供，见 CC BY 4.0 第 5 条免责声明。
  No warranties; see Section 5 of CC BY 4.0.

## pyannote/segmentation-3.0（语音分割模型权重）
MIT License, Copyright (c) 2023 CNRS.
来源 Source: https://huggingface.co/pyannote/segmentation-3.0
（附 MIT 全文）

## pyannote.audio（推理代码库）
MIT License, Copyright (c) 2020 CNRS.
来源 Source: https://github.com/pyannote/pyannote-audio
（附 MIT 全文）
```

注意：模板中「作者 pyannote team (Hervé Bredin et al.)」为事实性指称；模型卡未给指定署名格式（查不到官方推荐署名文案），此写法满足 §3(a)(1)(A)(i) 的创作者标识（推断）。不得加「官方授权/合作伙伴」字样（§2(a)(6)）。

## 3. gated 留资条款原文

### 3.1 community-1【A，模型卡 front-matter，2026-12-25 复核】

`extra_gated_prompt` 原文：

> "Your input helps us strengthen the pyannote community and improve our open-source offerings. This pipeline is released under the CC-BY-4.0 license and will always remain freely accessible. By providing your details, you agree that we may email you occasionally with important news about pyannote models, invitations to try premium pipelines, and information about specific services designed for researchers and professionals like you."

`extra_gated_fields` 两项：`Company/university`（文本必填）；`Use case`（单选：meeting / conversation / ccaas / voice agents / dubbing / training / other）。外加 HF 账号（姓名/邮箱由 HF 记录）与 access token（Setup 三步：装 pyannote.audio、接受用户条件、建 token）。

判定：官方自述「CC-BY-4.0、永远免费可及」，留资换偶发营销邮件，**无 NC、无用途禁区、无分成/审计条款**。cat哥收费网站选 meeting 或 other 均如实即可；填的公司名与页脚署名无联动要求（查不到此类要求）。

### 3.2 segmentation-3.0 独立仓【A，同日复核】

`extra_gated_prompt` 原文要点：*"Though this model uses MIT license and will always remain open-source, we will occasionnally email you about premium models and paid services around pyannote."* 字段：`Company/university` + `Website`（均文本）。同理为营销留资门。

### 3.3 embedding 独立仓

`pyannote/wespeaker-voxceleb-resnet34-LM` 模型卡无 `extra_gated_*` 字段【A】，查不到 gated 条款；但经 community-1 整包获取时被整包 gated 覆盖。单独取用该权重是否需接受条件：以实际下载时 HF 页面为准，本文查不到额外条款。

### 3.4 工程摩擦（复用 06）

构建/Serverless 冷启不能匿名拉 gated 权重：人工接受一次 → git-lfs clone 整包（官方 Offline use 章节明文支持本地路径离线加载【A】）→ 预置进镜像/制品库，署名文件随行。不要用第三方未授权镜像绕门后丢署名；CC-BY-4.0 本身允许再分发，正规预置即合规。另注意 pyannote.audio 遥测：官方 README 提供 `PYANNOTE_METRICS_ENABLED=0` 关闭，默认开关状态官方未明说，内网/商用部署须显式关并断网冒烟验证（06 结论，2026-12-25 复核 README Telemetry 节无变化）。

## 4. SaaS 使用时署名义务是否满足

分三种形态判定（推断，非法务意见）：

| 形态 | 是否 Share 许可材料 | 页脚署名是否满足 | 还需什么 |
|---|---|---|---|
| **纯 SaaS**：权重只在自家 Serverless/服务器内运行，用户只拿到说话人时间戳/转写结果 | 大概率否（不向公众提供权重本身；结果时间戳不是许可材料）——但有解释空间，不能断言义务绝不触发 | **满足且超额**：页脚短署名 + 许可页全量声明已覆盖 §3(a)(1) 全部要素与 §3(a)(2) 合理方式；即使义务被认定触发，也已履行 | 无。保持页脚在含分离功能的页面可见、许可页链接可达即可 |
| **SaaS + 公开 API/文档宣称使用 pyannote** | 同上 | 满足；注意文案不得暗示背书（§2(a)(6)），「powered by」事实性表述可以，「pyannote 官方合作」不可以 | 无 |
| **分发制品**：私有化交付包、含权重镜像对外提供、客户端/边缘 SDK、公开下载权重 | **是**，明确触发 | **仅网站页脚不够**：署名须随制品走，接收者拿到制品时应能看到 | 制品内附 NOTICE/许可文件（用 §2.3 全量声明 + MIT 全文 + CC BY 4.0 链接）、标明改动、不得附加限制接收者权利的条款（§2(a)(5)(b)）；网站页脚保留作补充 |

补充两点：

- **收费不影响判定**：CC BY 4.0 与 MIT 均明文允许商用/销售，收费网站、付费 API、按量计费都不需要额外授权、不需要分成（查不到任何分成条款）。
- **署名位置**：法律文本不要求署名出现在每个结果页/每次 API 响应中，只要求「合理方式」【A，§3(a)(2)】。页脚全站可见 + 许可页，比藏在用户协议深处更稳妥；API-only 产品无网页时，把署名放进 API 文档与响应头/元数据字段是等价合理方式（推断，官方无针对 API 的署名指引，查不到）。

## 5. 精度与部署成本复核（复用 06，2026-12-25 对官方卡复核一致）

### 5.1 精度：中文 DER（标口径）【A】

官方口径原文：*"fully automatic processing, no forgiveness collar, nor skipping overlapping speech"*，表注 last updated 2025-09（模型卡 Benchmark 节，同日复核数字无变化）。

| 数据集 | community-1 DER | legacy 3.1 | precision-2（付费） | 口径 |
|---|---:|---:|---:|---|
| AISHELL-4（中文会议） | **11.7%** | 12.2% | 11.4% | 全自动给人数估计、无 collar、重叠全计 |
| AliMeeting channel 1（中文会议） | **20.3%** | 24.5% | 15.2% | 同上 |
| RAMC（中文对话） | **20.8%** | 22.2% | 10.5% | 同上 |

纪律：此口径是最严口径，**不得与 collar=0.25s 的 DER（如 dots.scribe-mini 6.26%）跨口径排名**。中文远场/自由对话仍在 20% 量级，付费档同口径低三分之一到一半——社区档天花板是产品分层，署名换不来精度。官方未公布 DER 分解与人数准确率（查不到）。

### 5.2 部署成本【A/B + 推断，复用 06】

- 权重本体约 33MB（segmentation 约 5.9MB + embedding 约 26.6MB + PLDA 约 0.27MB）【B，第三方清单】；官方 gated 未下载核对确切体积（查不到官方文件清单数字）。
- 原生形态 Python + PyTorch + torchcodec + ffmpeg【A】：CPU-only torch 展开约 0.9GB、镜像约 1.0–1.5GB（推断）；第三方一手 CPU 数 MacBook Air M3 RTF 0.52（含加载、占 3.43 核、RSS 3.79GiB）【B】，折算 1–2 核 Serverless 墙钟 RTF 约 0.9–1.8（推断）。官方不公布 CPU RTF/冷启/内存（查不到）。
- 判定不变：**许可与署名零障碍，成本墙在 PyTorch 运行时**。若采用，合理形态是 ONNX 化两神经组件 + 自研/移植 VBx（PLDA 参数仅约 0.27MB），此时改动标识按 §2.1 改动版文案写；或接受原生形态的内存档与约实时 RTF 做离线批处理。给人数先验 `num_speakers`/`min_speakers`/`max_speakers` 官方支持【A】，增益幅度官方未公布（查不到）。

## 6. 硬伤与未核实项

1. **SaaS 是否触发 Share 无官方/判例定论**（本文为文本推断）：页脚+许可页署名已把该风险对冲掉，但「义务不存在」不能作为对外宣称。
2. **整包内组件与独立仓的映射无官方声明**：segmentation 子目录是否即 segmentation-3.0、embedding 子目录是否即 wespeaker-voxceleb-resnet34-LM 逐字节相同，查不到官方明文；整包按 CC-BY-4.0 处理是保守解，若法务要逐件拆分需向 pyannote 索取确认或下载后比对哈希（本文未下载）。
3. **PLDA 指定署名句为 B 级转引**，上游 `plda/README.md` 原文未直接核到（gated）；照录无害，但引用时标 B。
4. **第三方包许可标注不可信**：已见把 WeSpeaker 权重标 Apache-2.0 的包【B】；从任何第三方渠道拿权重/ONNX 导出，许可一律回官方卡复核，署名按 CC-BY-4.0。
5. **官方无推荐署名文案、无 API 场景署名指引**（查不到）：§2 模板为本文按 §3(a) 要素拟制，非官方背书格式。
6. **精度/成本未实测**：DER 为官方表、CPU 成本为第三方数+折算推断；x86 1–2 核 Serverless 真实 RTF/冷启/峰值内存查不到可信一手数，选型承诺前须自测（06 未核实项延续）。
7. **商标**：pyannote 名称/logo 的商标政策查不到专门条款；页脚只作事实性文字指称、不使用 logo，是稳妥边界（推断）。

## 来源清单（均 2026-12-25 复核）

- community-1 模型卡（许可/gated/DER/离线/人数参数）：https://huggingface.co/pyannote/speaker-diarization-community-1/blob/main/README.md 【A】
- segmentation-3.0 模型卡与 LICENSE：https://huggingface.co/pyannote/segmentation-3.0/blob/main/README.md ；https://huggingface.co/pyannote/segmentation-3.0/blob/main/LICENSE 【A】
- embedding 模型卡：https://huggingface.co/pyannote/wespeaker-voxceleb-resnet34-LM/blob/main/README.md 【A】
- CC BY 4.0 deed 与法律文本：https://creativecommons.org/licenses/by/4.0/deed.en ；https://creativecommons.org/licenses/by/4.0/legalcode.txt 【A】
- pyannote.audio 仓库与 LICENSE：https://github.com/pyannote/pyannote-audio ；https://raw.githubusercontent.com/pyannote/pyannote-audio/HEAD/LICENSE 【A】
- WeSpeaker 代码仓：https://github.com/wenet-e2e/wespeaker 【A】
- 组件清单/PLDA 署名转引（B 级）：https://huggingface.co/FinDIT-Studio/dia-models 【B】
- 前置深研：`../06-pyannote-community1.md`（精度/部署/VBx/遥测细节出处）
