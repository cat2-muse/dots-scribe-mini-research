# 10 署名页实务：页脚、固定许可页、交付包与尽调存档

> 路线：第 10 路（署名页实务）。前提：cat哥愿意在收费网站页脚 / 固定页面署名。
> 依据：第 01 路《许可分类学》（`01-license-taxonomy.md`，2026-12-25 核原文）+ 本路 2026-12-25 复核的许可原文与官方实务页。纯桌面，未跑模型。
> 本文是工程实操模板，**不是法务意见**。标注「原文」= 许可文本直接规定；「实务」= 本文建议的落地方式；「查不到」= 原文无此规定，不要当义务、也不要当豁免。
> 模板中 `<...>` 必须替换为上游原文值（权利人、年份、版权通知照抄上游，**不自创**）。

---

## 0. 一句话结论：三层分工，互不替代

| 层 | 位置 | 干什么 | 能替代谁 |
|---|---|---|---|
| **页脚短版** | 全站页脚 / App「关于」入口 | 让任何访客一键可达署名；点名主要模型 | 谁都替代不了，只是入口 |
| **固定许可页长版** | 稳定 URL，如 `/licenses`、`/开源许可` | 每组件一条完整条目（五要素 / 全文镜像 / 修改说明） | 对 **CC BY** 可作原文支持的合规载体（01 路 §2.2）；对 Apache/MIT/OpenMDW 只是公开镜像 |
| **分发包内文件** | Docker 镜像 / 私有化交付包 / App 安装包内 `LICENSES/` + `NOTICE` | 满足 Apache §4、MIT「included in all copies」、OpenMDW「retain in your distribution」 | 网站页面替代不了它；它也替代不了 CC 的公开署名可达性 |

纯 SaaS（权重只在自己服务器 / Serverless 上跑、只交付说话人时间轴）时，四类许可的署名义务按原文直读多不触发（01 路 §0、§1）；此时三层照做是**零成本保险**：将来转私有化交付、公开镜像、被客户尽调时不用补作业。真正容易翻车的不是 SaaS 页脚写没写，而是**分发那一刻包里没文件、页面上还是旧模型**。

---

## 1. 页脚 vs 固定页：合规形态

### 1.1 按场景选形态

| 场景 | 页脚 | 固定许可页 | 包内文件 | 说明 |
|---|---|---|---|---|
| 纯 SaaS 收费站 | ✅ 放 | ✅ 放 | — | 自愿但强烈建议；CC 系按五要素写全，等于提前合规 |
| API 服务（客户调接口拿时间轴） | ✅ 放（官网 + 开发者文档页脚） | ✅ 放 | API 文档附一节链接固定页 | 客户不拿到权重；文档链接防客户转述时丢署名【实务】 |
| 私有化交付（客户机房 / 客户云） | 客户站点页脚保留入口（合同约定，见 §5） | 随包 HTML 版 + 官网版双份 | ✅ **必须** | 这是「分发」，Apache/MIT/OpenMDW 义务点火 |
| Docker 公开镜像 / 公开仓库放权重 | 仓库 README 顶部链接 | ✅ 放 | ✅ **必须**（镜像内 + 仓库内） | 公开 = 对公众分发；gated 权重另有再分发问题，署名救不了（01 路 §0.3） |
| 桌面 / 移动 App 内嵌权重 | App 内「设置 → 开源许可」入口 | App 内离线页（不依赖联网） | ✅ **必须**（安装包内） | 离线时网站固定页不在用户手里，不能算「随附」【推断，01 路 §5.2】 |
| 白标 / OEM（客户品牌下销售） | 可只放「开源许可」入口、不点名模型【实务】 | ✅ 放（可不带我方品牌） | ✅ **必须**，且合同禁止客户删改 | 白标能藏的是我方品牌，藏不了上游署名义务（§5.2） |

### 1.2 固定许可页的硬规格【实务】

1. **稳定 URL**：`/licenses`（英文）与 `/zh/licenses` 或单页双语；URL 一旦上线不改名，改版走 301 并保留锚点。每个组件一个锚点：`/licenses#<组件-slug>`，页脚、交付文档、客户合同都链锚点不链首页。
2. **免登录可达**：不放在付费墙 / 登录后；页脚链接全站可见（包括落地页、定价页、API 文档）。只在登录后可见的署名，对 CC 的「合理方式」和客户尽调都打折。
3. **不用 JS 渲染正文**：许可条目须为服务端直出 HTML，爬虫与离线保存都能拿到；不要做成图片、不要只放 PDF。
4. **页首三件套**：页面标题、最后更新日期、版本记录入口（§4）。条目增删改必须留痕（§4.3），不许静默覆盖。
5. **双语**：中英同页上下对照或语言切换，**许可名、版权行、固定句保留英文原文**，中文只作说明（见 §3 模板）。许可全文以英文原文为准，中文译文须标注「译文仅供参考，以英文原文为准」【实务；四类许可原文均未提供官方中文版，查不到】。
6. **不暗示背书**：页面与页脚只作事实性陈述（「使用了 X」），不用上游 logo、不写「官方合作 / 认证 / 推荐」（CC §2(a)(6) No endorsement、Apache §6 商标，01 路 §2.1、§4.1）。

### 1.3 页脚的硬规格【实务】

- 一行总括 + 链接；只用一个模型时可点名（模板 §2.2），多组件时不逐个点名、统一链固定页。
- 链接文字用「开源许可 / Open Source Licenses」，不要用「致谢」 alone——「致谢」暗示自愿，「许可」表明这是权利声明，尽调时更站得住。
- 页脚链接不加 `rel="nofollow"`、不被 robots 屏蔽；移动端同样可见，不折叠进二级菜单深处。

---

## 2. 页脚短版模板（中英）

### 2.1 通用版（多组件，推荐默认）

中文：

> 本站说话人分离功能使用了开源模型与组件，署名与许可见《[开源许可](/licenses)》。

English:

> Speaker diarization on this site uses open-source models and components. Attribution and licenses: [Open Source Licenses](/licenses).

### 2.2 单模型点名版（四类各一，中英）

**CC BY 4.0**（如 pyannote community-1、Sortformer v2，见 01 路 §2.4）：

> 说话人分离由 `<模型名>`（© `<权利人>`）提供，依 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 授权；`<未修改 / 已修改：…>`。详见《[开源许可](/licenses#<slug>)》。
>
> Speaker diarization is provided by `<Model>` (© `<Rightsholder>`), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); `<unmodified / modified: …>`. See [Open Source Licenses](/licenses#<slug>).

**Apache-2.0**（如 CAM++ 权重、3D-Speaker 代码，01 路 §4.4）：

> 本站使用了 `<组件名>`（© `<权利人>`），依 Apache License 2.0 授权，详见《[开源许可](/licenses#<slug>)》。
>
> This site uses `<Component>` (© `<Rightsholder>`), licensed under the Apache License 2.0. See [Open Source Licenses](/licenses#<slug>).

**MIT**（如 pyannote.audio 代码、segmentation-3.0 权重，01 路 §5.4）：

> 本站使用了 `<组件名>`（© `<年份> <权利人>`），依 MIT License 授权，详见《[开源许可](/licenses#<slug>)》。
>
> This site uses `<Component>` (© `<Year> <Rightsholder>`), licensed under the MIT License. See [Open Source Licenses](/licenses#<slug>).

**OpenMDW-1.1**（如 Nemotron-3-Diarization 权重，01 路 §7.4）：

> 说话人分离模型 `<模型名>`（© `<权利人>`）依 [OpenMDW-1.1](https://openmdw.ai/license/1-1/) 授权，详见《[开源许可](/licenses#<slug>)》。
>
> The speaker diarization model `<Model>` (© `<Rightsholder>`) is licensed under [OpenMDW-1.1](https://openmdw.ai/license/1-1/). See [Open Source Licenses](/licenses#<slug>).

说明：Apache / MIT / OpenMDW 原文**没有规定页脚文案**（查不到），以上是自愿致谢的实务写法；CC BY 页脚短版必须带修改注明与许可链接，完整五要素在固定页补齐（01 路 §2.2）。页脚出现权利人名字只作事实性署名，不与我方品牌并列排版成「联合出品」样式。

---

## 3. 固定许可页长版模板（中英）

### 3.1 页首（中英）

> # 开源许可与署名
> 最后更新：`<YYYY-MM-DD>`（版本记录见页末）
> 本页列出 `<产品名>` 使用的第三方开源模型与组件。每个组件的权利归其权利人所有；本页署名不表示权利人对本产品的背书或推荐。许可全文以英文原文为准，中文说明仅供参考。分发包（私有化 / 镜像 / 安装包）内另附各许可全文文件，与本页不一致时以包内文件与许可原文为准。

> # Open Source Licenses & Attribution
> Last updated: `<YYYY-MM-DD>` (see version history at the end of this page)
> This page lists third-party open-source models and components used by `<Product>`. All rights in each component belong to its rightsholder; attribution on this page does not imply endorsement by the rightsholder. License texts in English prevail. Distribution packages additionally include the full license texts; in case of discrepancy, the packaged texts and the original licenses prevail.

### 3.2 条目字段（每组件一条，代码与权重分开列）

固定字段顺序，缺项写「上游未提供」不留空、不虚构：

```
组件名 / Component:
用途 / Used for:（权重 / 代码 / 运行时，及在本产品中的功能）
版本 / Version:（上游版本号 + 仓库 commit / revision，见 §4）
权利人 / Rightsholder:（照上游版权行抄）
版权通知 / Copyright notice:（原文照抄）
许可 / License:（名称 + 链接；全文见本页下方 / 包内 LICENSES/<文件>）
来源 / Source:（模型页 / 仓库 URL）
修改说明 / Modifications:（未修改 / 已修改：类型+日期，见 §4.2 分类）
免责声明通知 / Disclaimer notice:（上游提供的照抄；未提供则写「上游未单独提供」）
```

### 3.3 CC BY 4.0 长版条目

中文：

> ### `<模型名>`（说话人分离权重）
> - 权利人：`<权利人>`；版权通知：`<照抄上游版权行>`
> - 来源：`<模型页 URL>`
> - 许可：本组件依 [Creative Commons Attribution 4.0 International（CC BY 4.0）](https://creativecommons.org/licenses/by/4.0/) 授权，许可全文：https://creativecommons.org/licenses/by/4.0/legalcode.en
> - 修改说明：`<未修改，原样使用。/ 已修改：于 <日期> 作 <格式转换 ONNX / int8 量化 / 阈值调整 / 微调>，修改由 <我方主体> 完成；原模型权利仍归 <权利人>。>`
> - 免责声明通知：`<照抄上游免责声明；上游未单独提供的，写：上游未单独提供免责声明通知，许可原文含免责条款（CC BY 4.0 §5）。>`

English:

> ### `<Model>` (speaker diarization weights)
> - Rightsholder: `<Rightsholder>`; Copyright notice: `<verbatim upstream notice>`
> - Source: `<model page URL>`
> - License: This component is licensed under the [Creative Commons Attribution 4.0 International License (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). Full text: https://creativecommons.org/licenses/by/4.0/legalcode.en
> - Modifications: `<Unmodified. / Modified on <date>: <converted to ONNX / int8-quantized / thresholds adjusted / fine-tuned> by <our entity>; rights in the original model remain with <Rightsholder>.>`
> - Disclaimer notice: `<verbatim upstream disclaimer, or: No separate disclaimer notice was provided upstream; see Section 5 of CC BY 4.0.>`

要点【原文，01 路 §2.1】：五要素 = 创作者标识、版权通知、许可通知、免责声明通知、材料来源链接，外加修改注明与许可链接/全文。CC 官方署名实务用 TASL 口诀（Title / Author / Source / License）+ 修改注明，与五要素同构（来源见文末）。标题在 4.0 为可选、其余为要求；实务上标题照写（即模型名）。

### 3.4 Apache-2.0 长版条目

中文：

> ### `<组件名>`（`<权重 / 代码>`）
> - 版权通知：`<照抄上游版权行>`
> - 来源：`<仓库 / 模型页 URL>`；版本：`<版本 / commit>`
> - 许可：依 Apache License, Version 2.0 授权。许可全文见本页下方镜像及分发包内 `LICENSES/Apache-2.0.txt`；原文：https://www.apache.org/licenses/LICENSE-2.0
> - NOTICE：`<上游含 NOTICE 文件的：其署名通知复现于分发包 NOTICE 文件及本条目下方；上游无 NOTICE 文件的写：上游未附 NOTICE 文件。>`
> - 修改说明：`<未修改。/ 已修改：<文件/权重> 于 <日期> 作 <修改类型>；被修改文件内含显著修改声明（源码场景），权重场景见分发包 README 修改记录。>`

English:

> ### `<Component>` (`<weights / code>`)
> - Copyright notice: `<verbatim upstream notice>`
> - Source: `<repo / model page URL>`; Version: `<version / commit>`
> - License: Licensed under the Apache License, Version 2.0. Full text is mirrored below and included in distribution packages as `LICENSES/Apache-2.0.txt`; original: https://www.apache.org/licenses/LICENSE-2.0
> - NOTICE: `<Attribution notices from the upstream NOTICE file are reproduced in the package NOTICE file and below. / Upstream provides no NOTICE file.>`
> - Modifications: `<Unmodified. / Modified on <date>: <type>; modified files carry prominent change notices (source), weight changes are recorded in the package README.>`

条目下方**镜像 Apache-2.0 全文**（照原文粘贴，不改字、不节选）。提醒：固定页镜像不替代分发包内副本（01 路 §4.2）；页上写明包内路径，是为了让客户尽调时能对上号。

### 3.5 MIT 长版条目

中文：

> ### `<组件名>`（`<代码 / 权重>`）
> - 来源：`<仓库 / 模型页 URL>`；版本：`<版本 / commit>`
> - 许可：依 MIT License 授权，全文如下（分发包内同附 `LICENSES/MIT-<组件slug>.txt`）：
>
> ```
> Copyright (c) <年份> <权利人，照上游 LICENSE 抄>
>
> Permission is hereby granted, free of charge, to any person obtaining a copy
> of this software and associated documentation files (the "Software"), to deal
> in the Software without restriction, including without limitation the rights
> to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
> copies of the Software, and to permit persons to whom the Software is
> furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in
> all copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
> IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
> FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
> AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
> LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
> OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
> SOFTWARE.
> ```
> - 修改说明：`<未修改 / 已修改：…>`（MIT 原文不要求修改注明，此项为自愿记录【原文查不到该义务】）

English 条目同构：标题 `### <Component> (<code / weights>)`，字段 `Source / Version / License: MIT License, full text below (also shipped as LICENSES/MIT-<slug>.txt) / Modifications:`，全文块与中文版共用同一英文原文，不重复翻译。

注意：多个 MIT 组件**各贴一份**（版权行不同），不许合并成一份「MIT 通用文本」把权利人抹掉——MIT 义务正是「版权通知 + 许可声明」成对保留（01 路 §5.1）。

### 3.6 OpenMDW-1.1 长版条目

中文：

> ### `<模型名>`（说话人分离权重）
> - 版权 / 来源通知：`<照抄上游版权与来源通知>`
> - 来源：`<模型页 URL>`；版本：`<版本 / revision>`
> - 许可：依 OpenMDW License Agreement, version 1.1（OpenMDW-1.1）授权，原文：https://openmdw.ai/license/1-1/ ；协议全文镜像于本页下方，分发包内附 `LICENSES/OpenMDW-1.1.txt`。
> - 修改说明：`<未修改 / 已修改：…>`（OpenMDW 原文不要求修改注明与 UI 署名，此项为自愿记录【原文，01 路 §7.1】）
> - 输出说明：依 OpenMDW-1.1，使用本模型生成的输出（说话人时间轴）不受该协议限制。

English:

> ### `<Model>` (speaker diarization weights)
> - Copyright / origin notices: `<verbatim upstream notices>`
> - Source: `<model page URL>`; Version: `<version / revision>`
> - License: Licensed under the OpenMDW License Agreement, version 1.1 (OpenMDW-1.1): https://openmdw.ai/license/1-1/ . Full text mirrored below and shipped in distribution packages as `LICENSES/OpenMDW-1.1.txt`.
> - Modifications: `<Unmodified. / Modified: …>` (not required by OpenMDW-1.1; recorded voluntarily)
> - Outputs: Under OpenMDW-1.1, outputs generated using this model (speaker timelines) are not restricted by the agreement.

防坑【01 路 §7.4】：只认 openmdw.ai 原文；网上流传带「固定署名句 / 商标条款」的第三方「OpenMDW」文本与官方不一致，**不要抄进页面或分发包**。固定页与包内文件都从官方原文或上游随附 LICENSE 复制。

### 3.7 页末固定段（中英）

> ## 说明
> - 本页未列出的我方自研代码与模型，权利归 `<我方主体>` 所有，未经许可不得使用；第三方组件权利归各自权利人所有，本页不构成对第三方组件的再授权，下游使用者应依各组件许可原文行使权利。
> - 发现署名遗漏或错误，请联系 `<联系邮箱>`，我们将在核实后更正并记入版本记录。

> ## Notes
> - Our proprietary code and models not listed here remain the property of `<our entity>`. Rights in third-party components belong to their respective rightsholders; this page does not re-license them — downstream users should rely on each component's original license.
> - To report missing or incorrect attribution, contact `<email>`; verified corrections will be made and recorded in the version history.

---

## 4. 版本与改动记录怎么留

### 4.1 组件登记表（内部台账，固定页的数据源）

固定页不要手写维护——从一份登记表生成，手写必漂移【实务】。登记表（YAML/JSON/表格均可）每组件一行，字段：

```yaml
- slug: <组件-slug>            # 锚点与 LICENSES 文件名共用
  name: <组件名>
  role: weights | code | runtime
  rightsholder: <照上游抄>
  copyright_notice: "<原文照抄>"
  license: CC-BY-4.0 | Apache-2.0 | MIT | OpenMDW-1.1   # SPDX 标识优先；OpenMDW 尚不在 SPDX 列表时用 LicenseRef-OpenMDW-1.1（见文末 REUSE）
  license_url: <许可原文 URL>
  source_url: <模型页/仓库 URL>
  upstream_version: <版本号>
  upstream_revision: <commit / revision 全哈希，不写 main>
  obtained_on: <YYYY-MM-DD>     # 取得日期
  files:                        # 实际使用的每个文件
    - path: <文件名>
      sha256: <哈希>
      size_bytes: <大小>
  modifications: []             # 见 §4.2，无修改写空并在页面显示「未修改」
  gated: false                  # 是否 gated 下载、条款接受记录在哪
  snapshot_dir: <尽调存档路径，见 §6>
  status: active | retired      # 下线组件不删行，标 retired 并记日期
```

### 4.2 修改分类与记录格式

「改没改」按动作分档记录，避免一律写「已修改」或一律装「未修改」：

| 动作 | CC BY 注明 | Apache 注明 | 记录内容 |
|---|---|---|---|
| 原样使用 | 写「未修改」 | 无 | 版本 + 哈希即可 |
| 格式转换（ONNX/GGUF 导出） | 写「已修改：格式转换」（技术性转换不产生改编物，01 路 §3.1，但注明无害） | 包内 README 记一笔 | 工具 + 版本、转换日期、转换前后哈希 |
| 量化（int8 等） | 写「已修改：量化」 | 同上 | 量化方式、校准集来源（自有/公开）、前后哈希 |
| 剪枝 / 蒸馏 / 微调 / 合并 | 写「已修改：…」并保留此前修改注明（CC 原文要求） | 修改声明 + 自己对修改部分的版权声明可另加（01 路 §4.1） | 方法、数据来源与许可、日期、负责人 |
| 阈值 / 配置调整（不改权重文件） | 实务上写「权重未修改，推理参数经调整」 | 无文件修改则无 §4(b) 义务【推断】 | 参数名、原值→新值、生效版本 |
| 代码补丁 | 不适用（代码层许可另计） | **被改文件内**显著声明【原文 §4(b)】 | 文件清单 + 补丁说明；声明模板见下 |

Apache 文件级修改声明模板（写进被改文件头部注释）：

```
Modified by <我方主体> on <YYYY-MM-DD>: <一句话改了什么>。
Original work Copyright <年份> <权利人>, licensed under Apache License 2.0.
```

CC 修改注明保留链：上游若已注明其修改（如基于 A 微调出 B），我方条目须同时保留上游的修改注明再加我方的，不许只写我方一层【原文，01 路 §2.1 第 2 点】。

### 4.3 固定页版本记录（页末公开）

每次条目增删改在页末追加一行，旧行不删：

```
## 版本记录 / Version history
- 2026-12-25：新增 <组件>（<许可>）条目；<组件> 修改说明由「未修改」更新为「已修改：int8 量化」。
- 2026-12-25: Added <Component> (<license>); updated modification note for <Component>.
```

内部台账另记：谁改的、对应产品版本、对应部署批次。**换模型 = 先改登记表与固定页、再上线**，顺序反了就会出现「线上跑新模型、页面署旧模型」的窗口期，这是最常见的实务事故（§7 反例 12）。

### 4.4 留存期限

四类许可原文均未规定署名记录留存期限（查不到）。实务建议：登记表、快照、版本记录**随产品存续期 + 下线后至少覆盖客户合同追溯期**保留，不随组件下线删除；存储成本可忽略，删了无法自证。

---

## 5. 客户交付 / 私有化：义务转移与随包清单

### 5.1 义务不能「转移」掉，只能「传递」下去

- 我方把含权重的包交付客户 = 我方在**分发**，Apache §4 / MIT / OpenMDW / CC §3(a) 的义务在交付那一刻由**我方**履行（包内文件齐全、署名完整），不能靠合同写一句「署名义务由客户承担」免除我方对上游的义务【推断：许可义务随分发行为产生，合同只能分配我方与客户之间的责任与费用，不能改上游许可】。
- 客户若再分发（转售、给其子公司/客户部署、公开镜像），客户成为新的分发者，须同样保留全部通知；我方合同应**明文要求客户保留并传递**，并给客户现成的包内文件与固定页 HTML，使其「想合规就能合规」。
- 客户纯内部使用（不分发）时，客户侧无新增署名义务；但客户站点若对公众提供服务，页脚入口保留与否由合同约定——CC 场景建议保留（客户 Share 权重与否的边界由客户行为决定，保留入口成本为零）。

### 5.2 合同条款清单【实务，非法律文本，须法务落字】

1. 第三方组件清单作为合同附件（即登记表导出件），注明各组件许可，客户确认知悉。
2. 客户不得删除、遮蔽、改动包内 `LICENSES/`、`NOTICE`、固定页 HTML 及产品内「开源许可」入口；白标仅允许替换我方品牌，不及于上游署名。
3. 客户再分发时须原样传递全部许可文件与通知，并对其下游施加同等保留义务。
4. 客户不得使用上游权利人名称/logo 宣传、不得暗示背书（传递 CC/Apache 商标与背书红线）。
5. 上游许可变更、组件下架、权利主张时的通知与替换机制（谁通知谁、多久内换版）；我方对自研部分与集成行为负责，上游组件本身的权利瑕疵责任分配写明，不写「全部由客户承担」式空话。
6. 审计与纠正：发现署名缺失时限期补正（CC 有 30 天纠正恢复机制，01 路 §2.1；其余许可无此明文，合同自设纠正期）。

### 5.3 随包文件清单（私有化 / Docker / 安装包通用）

```
<交付包根>/
├── LICENSES/
│   ├── Apache-2.0.txt            # Apache 全文（有 Apache 组件时）
│   ├── MIT-<slug>.txt            # 每 MIT 组件一份，含其版权行
│   ├── OpenMDW-1.1.txt           # OpenMDW 协议副本（官方原文）
│   ├── CC-BY-4.0.txt             # CC 全文或 deed+legalcode 链接页（实务放全文）
│   └── <其他许可>.txt
├── NOTICE                        # Apache 上游 NOTICE 复现 + 各组件署名汇总（见 §5.4）
├── THIRD-PARTY-NOTICES.md        # = 固定许可页的离线版（同登记表生成）
├── licenses.html                 # 固定页 HTML 快照（客户内网可达）
├── README-交付说明.md            # 含修改记录、组件版本、哈希校验方法
├── MANIFEST.sha256               # 包内全部文件哈希（含权重）
└── <权重与程序文件…>
```

Docker 镜像同理：文件打进镜像固定路径（如 `/licenses/`），并在镜像 label / README 写明路径；只把链接写在 Docker Hub 描述页不够（离线拉取后链接不在镜像内）【推断，同 01 路 §4.2/§5.2】。

### 5.4 NOTICE 文件模板

```
<产品名> 第三方组件署名 / Third-party notices
本产品包含以下第三方组件，各组件权利归其权利人所有，许可全文见 LICENSES/ 目录。
This product includes the following third-party components. Full license texts are in LICENSES/.

---
<组件名> (<权重/代码>, 版本 <x>, 来源 <URL>)
<版权通知原文>
Licensed under <许可名>. <修改说明一句话 / Unmodified.>
<Apache 组件且上游有 NOTICE 的：在此原样复现上游 NOTICE 署名通知>

---
（逐组件重复；我方自研部分单独一段，写明我方版权与授权范围，不与上游混排）
```

---

## 6. 尽调清单：权重来源存档 / 许可快照 / 哈希

目的：任何时候被问「你商用的这个权重，凭什么」，能在十分钟内拿出**取得时**的证据链，而不是事后上网现查（上游页面会改、会下架、会换许可）。

### 6.1 取得时存档（每组件一个目录，取得当天完成）

- [ ] 模型页 / 仓库页快照：HTML 或 PDF 全页保存（含许可标签、gated 状态、权利人声明），文件名带日期；只截图不够（不可检索、易裁剪争议），截图作补充。
- [ ] 许可文件原文：上游随附 `LICENSE` / `LICENSE.md` 原样保存；模型卡 YAML 的 `license:` 字段与 LICENSE 文件**交叉核对**，不一致时以更严者为准并记录差异、暂停商用待确认【实务】。
- [ ] README / 模型卡全文快照（含训练数据声明、用途限制、引用要求）；训练数据许可单独一行记录（数据禁商用时权重许可再宽也救不了，01 路 §0.3）。
- [ ] gated 条款：接受页面快照 + 接受账号 + 日期 + 条款全文；谁接受的、用的哪个账号，写进登记表。
- [ ] 版本钉死：仓库 commit / revision 全哈希、文件清单（名/大小）、每文件 SHA-256；**不记录 `main` 这类浮动引用**。
- [ ] 权重文件哈希：取得时算 SHA-256 存登记表；我方转换/量化后新文件另算哈希并记血缘（源哈希 → 产物哈希 → 工具版本）。
- [ ] 代码层同查：推理代码、运行时、聚类零件各一份（代码许可与权重许可分开，01 路 §9）。
- [ ] 商标面：权利人名称/logo 使用边界记录（只署名、不宣传）。

### 6.2 快照的完整性

- [ ] 快照目录整体算一份清单哈希（`MANIFEST.sha256`），存档后只读；改动走新目录 + 变更记录，不覆盖旧快照。
- [ ] 快照存两份：工作仓一份、独立备份一份（对象存储/离线盘）；不只存在某台 Serverless 实例或个人电脑。
- [ ] 每份快照附 `provenance.md`：谁、何时、从哪个 URL、以什么账号、用什么工具取得；哈希如何算的。

### 6.3 上线前复核（每次换版 / 换模型走一遍）

- [ ] 登记表、固定页、包内文件三处组件清单一致（自动生成则跑生成脚本并 diff）。
- [ ] 页脚链接可达、锚点存在、免登录可见（无痕窗口实测）。
- [ ] 包内 `LICENSES/` 与登记表许可集合一致：不多放（放了没用的许可文本会误导尽调）、不少放。
- [ ] 修改说明与实际产物一致：量化了就写量化，阈值改了就写参数调整，不写「未修改」糊弄。
- [ ] 输出物检查：交付物里不夹带权重本体之外的上游材料（如上游示例音频、文档整段复制）而未署名。

### 6.4 定期与事件触发复核

- [ ] 定期（实务建议每季度）：上游页面是否换许可/下架/发权利声明；固定页链接是否失效。
- [ ] 事件触发：上游发新版、客户提出尽调、收到权利人联系、准备公开镜像/私有化交付——任一发生即复核对应组件。
- [ ] 发现问题时的动作顺序：先下线/换版止血 → 补署名/补文件 → 记版本记录 → 通知已交付客户补包；CC 场景注意 30 天纠正窗口（01 路 §2.1）。

机器可读增强【实务，可选】：登记表同时导出 SBOM（CycloneDX ML-BOM 把模型作 `machine-learning-model` 组件，带哈希/许可/血缘；或 SPDX），客户尽调要 SBOM 时直接给，不临时拼。REUSE 规范的 `LICENSES/` 目录 + SPDX 标识命名与 §5.3 清单同构，可直接借用其命名法（OpenMDW 未入 SPDX 列表前用 `LicenseRef-OpenMDW-1.1` 标识、文件名仍放协议原文）。

---

## 7. 常见错误署名反例

| # | 反例 | 错在哪 | 正确做法 |
|---|---|---|---|
| 1 | 页脚只写「Powered by `<模型名>`」 | CC 五要素缺四（无权利人/许可/来源/修改注明）；其余许可无任何文件 | 页脚短版模板 §2.2 + 固定页长版 |
| 2 | 「本产品使用 CC 授权的模型」 | CC 有六种许可，不写 BY 与版本等于没写（CC 官方实务明说） | 写全 `CC BY 4.0` 并链许可 |
| 3 | 链接只链模型主页、不链许可 | CC 要求附许可全文或其 URI | 来源链接与许可链接两个都给 |
| 4 | 把许可全文自行翻译/节选后贴页面 | 改字后的文本不是许可原文，尽调不认 | 英文原文照贴，中文另作说明并标注以原文为准 |
| 5 | 页首写「© `<我方>` 版权所有」罩住整页含上游条目 | 把上游权利写成我方的 | 我方版权只罩自研部分，上游条目各归其主（§3.7） |
| 6 | 分发包只放官网固定页链接（Apache/MIT/OpenMDW） | 三者原文无链接替代条款（查不到），离线即无文件 | 包内 `LICENSES/` + `NOTICE`（§5.3） |
| 7 | MIT 只写组件名 +「MIT 协议」四字 | MIT 义务是版权通知+许可声明成对保留 | 全文含版权行随包/上页（§3.5） |
| 8 | 多个 MIT 组件合并一份文本、删各版权行 | 同上，权利人被抹掉 | 每组件一份（§3.5） |
| 9 | Apache 上游有 NOTICE，分发时没复现 | 违反 §4(d) | 复现于包内 NOTICE/文档/展示界面之一（§5.4） |
| 10 | 改了 Apache 代码文件，只在页脚写「已修改」 | §4(b) 是文件级显著声明 | 被改文件内写声明（§4.2 模板） |
| 11 | 抄第三方「OpenMDW」文本（含固定署名句）进包 | 与 openmdw.ai 官方原文不一致（01 路 §7.4 实测坑） | 只用官方原文/上游随附 LICENSE |
| 12 | 线上已换新模型，固定页还是旧模型条目 | 署名与实际使用不符，尽调一查一个准 | 先改登记表+固定页再上线（§4.3） |
| 13 | 量化/微调后仍写「未修改」 | CC 修改注明义务；也误导客户对精度的预期 | 按 §4.2 分类如实写 |
| 14 | 只调了阈值就写「已修改权重」/或什么都不写 | 两种都不准确 | 写「权重未修改，推理参数经调整」 |
| 15 | 用上游 logo 与我方 logo 并排、写「官方推荐」 | CC No endorsement + Apache 商标红线 | 纯文字事实性署名（§1.2.6） |
| 16 | 署名页放在登录后 / 被 robots 屏蔽 / JS 渲染空白 | 可达性不成立，「合理方式」打折 | 免登录、服务端直出（§1.2） |
| 17 | 客户白标时把上游署名一并去掉 | 白标藏不了上游义务（§5.2） | 合同明文保留，入口可低调不可删 |
| 18 | gated 权重转手公开镜像并「署名齐全」 | gated 条款与再分发限制不是署名能治的 | 不再分发 gated 本体；客户自取或谈授权 |
| 19 | 只查权重许可、不查代码/数据层 | 代码 MIT/Apache、训练数据 NC 都会单独点火（01 路 §9） | 三层分开登记（§6.1） |
| 20 | 版权行年份/权利人凭印象填 | 自创版权通知等于假署名 | 照上游 LICENSE 抄；上游没写的写「上游未提供」 |
| 21 | 固定页条目静默覆盖、删除下线组件 | 无痕迹，历史交付无法自证 | 版本记录追加、下线标 retired（§4.3） |
| 22 | 页脚署名了就宣称「已获授权商用」对外宣传 | 署名不是授权来源，许可本身才是（01 路 §10.3）；NC/数据雷区署名救不了 | 宣传口径只说「使用了 X（许可）」，授权结论留内部台账 |

---

## 8. 上线签核清单（一页纸版）

```
□ 登记表已更新（新组件/新版本/修改记录），快照已存档并算哈希
□ 固定页已由登记表生成，页脚链接与锚点无痕窗口实测可达
□ （分发时）包内 LICENSES/ + NOTICE + THIRD-PARTY-NOTICES.md + MANIFEST.sha256 齐全
□ 修改说明与产物一致；版权行照抄上游；无 logo/背书表述
□ 合同附件组件清单与登记表一致（私有化/白标时）
□ 版本记录已追加一行；旧快照未覆盖
签核：<姓名> <日期> 对应产品版本：<x.y.z>
```

---

## 9. 查不到清单

1. Apache / MIT / OpenMDW 对**页脚/UI 署名文案**的规定：原文查不到，本文模板为自愿实务。
2. 四类许可对**署名记录/快照留存期限、哈希存档**的要求：原文查不到，§4.4/§6 为实务建议。
3. 四类许可的**官方中文译文**：查不到，故中文只作说明、英文原文为准。
4. 「固定页链接」满足 Apache §4(a)/MIT/OpenMDW 分发义务的依据：原文查不到，按不够处理（01 路 §12.4）。
5. 合同中义务分配的**标准条款文本**：许可原文不提供，§5.2 仅为条款清单，须法务落字。

## 来源（全部 2026-12-25 访问 / 检索）

- 第 01 路《许可分类学》`01-license-taxonomy.md`（七种许可原文核查与页脚判定，本文直接引用其结论）
- CC BY 4.0 legalcode：https://creativecommons.org/licenses/by/4.0/legalcode.en
- CC 官方署名实务（TASL）：https://wiki.creativecommons.org/index.php?title=Recommended_practices_for_attribution&oldid=117724
- Apache-2.0 原文：https://www.apache.org/licenses/LICENSE-2.0 ；ASF 应用指引（LICENSE/NOTICE 放置）：https://apache.org/legal/apply-license.html
- MIT 原文：https://opensource.org/license/mit （01 路引 https://opensource.org/licenses/MIT ，同文本）
- OpenMDW-1.1 原文：https://openmdw.ai/license/1-1/
- REUSE 规范（LICENSES/ 目录与 SPDX 命名）：https://reuse.software/spec-3.2/
- CycloneDX ML-BOM 实务（模型组件/哈希/血缘字段）：https://playciso.com/blog/cyclonedx-ml-bom-example （第三方实务文，仅作 SBOM 字段参考，非许可依据）
