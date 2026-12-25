# 13 许可与商用简版（dots.scribe-mini）

> 核查日期：2026-12-25。声明：本文为公开资料整理，**非法律意见**；商用上线前应由法务复核当时版本原文。

## 结论先行

1. **可商用（按官方表述）**：代码仓与 mini 权重均为 Apache-2.0，无非商用（NC）、无月活/营收门槛、无单独授权费条款见于官方页面。Apache-2.0 允许使用、修改、分发（含商用），条件主要是保留许可与声明、标注修改。
2. **代码与权重一致、但分开授权**：GitHub README 明说源码 Apache-2.0、权重按各自模型卡条款单独分发；mini 模型卡明说权重 Apache-2.0。两者结论一致，不存在「代码 Apache、权重 NC」的官方分裂。
3. **基座与教师传导干净（均为 Apache-2.0 系）**：mini 基座 Qwen3-ASR-1.7B 为 Apache-2.0；蒸馏教师 dots.scribe 30B 官方模型卡为 Apache-2.0，其基座 Qwen3-Omni-30B-A3B-Instruct 亦为 Apache-2.0（HF 元数据写法有小瑕疵，见下）。未见 Qwen 自定义许可（如 1 亿月活需另行授权、Built with Qwen 强制署名）适用于这条链——那是其他 Qwen 模型（如 Qwen2.5 大尺寸）的条款，不要串。
4. **真雷区不在 mini 本体，在周边**：①可选长音频拼接组件运行时另下载的 WeSpeaker/pyannote 预训练权重为 CC-BY-4.0（需署名，商用可）；②训练数据许可未公开披露，无法核实；③商标不授权，不能暗示 Qwen/Dots 背书；④录音转写需取得被录者同意（官方明示），这是隐私/合规问题而非许可问题。
5. **一处第三方矛盾说法需警惕但不采信**：某第三方 Space 曾写 30B「CC-BY-NC-4.0 weights」，与官方模型卡 Apache-2.0 直接冲突；以官方为准，但说明早期传播有误读，引用时只引官方。

## 证据与数字

证据分级：A=官方仓/模型卡原文；B=官方关联项目原文；C=第三方转述（仅作矛盾提示）。

### 代码仓（A）

- GitHub 仓 `studio-dots-ai/dots.scribe` 标注 License: Apache License 2.0，根目录含 `LICENSE` 与 `THIRD_PARTY_NOTICES.md`（2026-12-25 抓取，当前 commit `3caf5215`）。https://github.com/studio-dots-ai/dots.scribe
- README License 节原文关键句：

  > "Source code is released under the Apache License 2.0; model weights are distributed separately under the terms on their model cards."

  即代码与权重分开授权，必须分别看——这是本节核查的出发点。

### mini 权重（A）

- HF 模型卡顶部标「BF16 · Apache 2.0」；Attribution 节原文：

  > "Dots Studio developed dots.scribe-mini based on Qwen3-ASR-1.7B for speaker-attributed transcription. The weights are licensed under the Apache License 2.0."

  https://huggingface.co/dots-studio/dots.scribe-mini （页面抓取 2026-12-24；2026-12-23 发布更新版权重，2026-12-24 增 ModelScope 同权重）
- 卡内未见 NC、月活门槛、地域限制、用途限制等附加条款；Attribution 指向的「attribution and modifications」明细页本次未能打开核对原文（见未核实项）。

### Qwen 基座传导（A/B）

- Qwen3-ASR 官方仓标注 Apache License 2.0，含 `LICENSE` 文件；技术报告原文："we release these models under the Apache 2.0 license." https://github.com/QwenLM/Qwen3-ASR ；https://arxiv.org/html/2601.21337
- 注意：Qwen 官方 HF 权重仓本身不带独立 LICENSE 文件、靠模型卡标签 apache-2.0（第三方 GGUF 仓转述此点，C 级）；传导链上建议自备保存 Qwen3-ASR 仓 LICENSE 原文备查。

### 蒸馏教师 30B 及其基座（A/B）

- mini 卡与 GitHub 均明说："We distilled knowledge from dots.scribe 30B into Mini"（A）。
- 教师 dots.scribe 30B 模型卡 License 节原文："dots.scribe uses the Apache License 2.0." 并注明 Qwen 团队开发原始 Qwen3-Omni、Dots 独立开发、不暗示上游背书；上游署名 "Copyright 2025 Alibaba Cloud"。https://huggingface.co/dots-studio/dots.scribe （2026-12-25 抓取）
- 教师基座 Qwen3-Omni-30B-A3B-Instruct：QwenLM/Qwen3-Omni 官方仓标注 Apache-2.0 含 LICENSE（B）；但其 HF 模型卡元数据 license 字段写作 `other` + license_name `apache-2.0`、且 HF 仓无 LICENSE 文件（多家第三方一致指出，C 级）。实质是 Apache-2.0，写法不规范——若直接用教师权重商用，保存 GitHub LICENSE 原文更稳妥。https://github.com/QwenLM/Qwen3-Omni ；https://huggingface.co/Qwen/Qwen3-Omni-30B-A3B-Instruct
- 蒸馏传导判断：教师与基座同为 Apache-2.0，无 NC/copyleft 传染条款，蒸馏产物以 Apache-2.0 发布在许可链上自洽；Apache-2.0 本身不要求衍生作品同许可，mini 自愿同为 Apache-2.0。

### Apache-2.0 义务原文要点（B，许可标准文本）

https://opensource.org/license/Apache-2.0

- 第 2 条授权：perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable 的复制、衍生、分发权（含商用，无用途限制）。
- 第 4 条再分发条件：(a) 附许可副本；(b) 修改文件带显著修改声明；(c) 保留原版权/专利/商标/署名声明；(d) 原分发含 NOTICE 文件的，衍生分发须含其署名内容（放 NOTICE/文档/界面展示均可）。
- 第 3 条专利授权 + 专利诉讼反诉终止；第 6 条商标不授权（仅可合理描述来源）；第 7/8 条无担保、免责。

### 周边组件（A）

- `THIRD_PARTY_NOTICES.md`（2026-12-25 抓取）：可选长音频拼接（`speaker_embeddings`/`vbx`）涉及 VBx（Apache-2.0）、WeSpeaker 代码（Apache-2.0）但其预训练权重 `pyannote/wespeaker-voxceleb-resnet34-LM` 为 **CC-BY-4.0**、pyannote 代码 MIT 但 PLDA 参数 **CC-BY-4.0**；均运行时另下载、不打包。https://github.com/studio-dots-ai/dots.scribe/blob/main/THIRD_PARTY_NOTICES.md
- CC-BY-4.0 允许商用，但必须署名并标注修改；只用 mini 本体（纯说话人+转写单模型）不触发这一层。

### 第三方矛盾说法（C，不采信）

- 第三方 Space `hugging-apps/dots-scribe` 写 30B 为 "(Apache-2.0 code, CC-BY-NC-4.0 weights)"，与官方卡冲突；官方自家 Space 写 "(Apache-2.0 code and weights)"。以官方为准，前者疑为早期误读。https://huggingface.co/spaces/hugging-apps/dots-scribe ；https://huggingface.co/spaces/dots-studio/dots-scribe

## 与五问关系

本节只回答许可层：五问（准确率/RTF/纯说话人/语言数/混合语言）中无一被许可限制——商用部署、改权重、量化再分发（如转 GGUF）在 Apache-2.0 下均允许，只需履行署名/声明义务。cat哥新范围「只测纯说话人」亦无许可障碍；若纯说话人方案要叠加官方可选长音频拼接组件，则多一层 CC-BY-4.0 署名义务（见上）。

商用落地清单（简）：①产品内附 Apache-2.0 全文 + 保留 Dots Studio / Qwen（Alibaba Cloud）署名与 NOTICE 内容；②标注对权重/代码的修改（如量化、剪枝）；③不用 Qwen/dots 商标做产品背书式宣传；④转写前取得录音同意、注意个人信息合规；⑤保存核查当日 LICENSE/模型卡快照（权重 2026-12-23 已更新过一次，条款可能随版本变）。

## 未核实项

1. mini 模型卡「attribution and modifications」链接明细页原文未打开（抓取失败），其中是否有超出 Apache-2.0 的署名格式要求，未核实。
2. mini HF 仓内是否含独立 `LICENSE`/`NOTICE` 文件、yaml `license` 字段原文，未直接核对文件清单（模型卡正文与第三方索引均显示 apache-2.0）。
3. ModelScope 版 mini 权重许可字段是否与 HF 一致，未核实。
4. 训练/蒸馏数据（含合成数据与会议语料）的许可与授权链，官方未公开披露，无法核实——这是 Apache-2.0 表述之外最大的残余风险，法务尽调时应向 Dots Studio 索取说明。
5. speech.cpp 等第三方运行时/GGUF 转换仓的许可不在本节范围，未核实。
