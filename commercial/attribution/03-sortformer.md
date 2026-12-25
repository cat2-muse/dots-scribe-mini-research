# 03 Sortformer：署名即可商用终核（v2 CC BY / v2.1 NVIDIA Open Model License）

> 分区：「署名即可商用的说话人分离模型」深研第 03 路。cat哥前提：**愿意在页脚署名**。
> 对象：`nvidia/diar_streaming_sortformer_4spk-v2`、`nvidia/diar_streaming_sortformer_4spk-v2.1`（附带排除 v1）。
> 复核基础：`commercial/09-sortformer-license.md`（2026-12-25 终核），本路于 **2026-12-25** 再次检索/打开原文复核，结论与 09 路一致，无推翻。
> 证据分级：**A**=HF 官方模型卡 / 许可官方原文；**B**=第三方/二手；**C**=本文对原文的直读推断。HF 两张卡页面抓取时间为 2026-11-22（工具标注），本路 2026-12-25 检索到同一 `main` 卡内容；NVIDIA 协议页与 CC deed 页为 2026-12-25 当日抓取。本路**未跑模型、未下载权重**，纯桌面核查。非法律意见。

## 结论先行

1. **v2 是真·「署名即可商用」，且是全系许可最干净的一版。**【A】官方卡 YAML `license: cc-by-4.0`、卡尾 Licence 节明示 CC-BY-4.0（原文见 §1.1）。CC BY 4.0 允许商用、改编、再分发，授权**不可撤销**（遵守条款前提下）；唯一核心义务是 **Share（向公众提供）权重或改版时按 §3 署名**。cat哥愿意页脚署名，正好覆盖——但页脚文案须含创作者、原模型链接、许可链接、是否修改四要素（文案见 §3.1），只写一句「感谢 NVIDIA」不够格。
2. **v2.1 也可商用、中文强得多，但不是「署名即可」这么简单：许可是可撤销的 NVIDIA 自家协议。**【A】官方卡 `license: other / license_name: nvidia-open-model-license`（原文见 §1.2）。协议明示 *"Models are commercially usable."*，但授权词是 **revocable**，且 §2.1 有诉讼终止、Guardrail 绕过终止、**单方更新协议、不同意就停用**三条（原文见 §2.2）。再分发义务也不是页脚署名，而是**给接收者协议副本 + Notice 文本文件写入固定英文句**（§3.1 原文）。页脚可以放（cat哥愿意放很好），但它**替代不了** Notice 文件义务；反之纯 SaaS 不分发权重时，页脚在协议上并非强制。
3. **页脚署名解决不了 Sortformer 的两个硬伤：4 人结构上限、v2 中文差。**【A】两版输出均为 T×4（80ms 帧 × 4 个 sigmoid 槽），官方明示 *"It can detect a maximum of 4 speakers"*；≥5 人 DER 崩到 38.90–42.56%（DIHARD III，collar 0s、计重叠，见 §4）。中文唯一官方评测 AliMeeting Test（普通话 2–4 人、20 条、collar 0s、计重叠、强制对齐参考）：v2 @30.4s 近/远场 **19.63% / 21.09%**（基本不可用），v2.1 @30.4s **11.73% / 13.55%**（可用但不强），见 §5。
4. **已被 Nemotron-3-Diarization 官方替代定位。**【A】v2、v2.1 两张官方卡顶部现挂同一公告原文：*"A new version of Sortformer diarization model Nemotron-3-Diarization has been released, supporting 8 speakers and greatly improved accuracy."* 后继 8 人、OpenMDW-1.1、AliMeeting 近/远 6.40%/10.47%（collar 0s、计重叠、强制对齐参考、30.4s 档，引 09 路对官方卡的核查）。「替代」是产品定位替代，**不是下架或撤销**：两卡 2026-12-25 检索仍在；且 v2 的 CC BY 授权本就不可撤销，NVIDIA 改卡也收不回已按 CC BY 取得的权利【C，对 CC 原文的直读】。
5. **在本路前提（愿意署名）下的判定**【C】：若只要 ≤4 人、且法务只认不可撤销标准许可 → v2，代价是中文 DER 差约 8 个百分点（对 v2.1）；若中文精度优先且能接受可撤销协议 → v2.1，但它被 Nemotron-3 在人数、中文、许可确定性上全面支配。**署名意愿不改变 09 路结论：主线仍应是 Nemotron-3，Sortformer 只配作 CC 许可硬要求时的备选（v2）或对照基线。** v1 为 CC-BY-NC-4.0，商用出局，不因署名而放行（09 路已终核，本路不重复展开）。

---

## 1. 模型卡 license 字段原文（截图式引用）

### 1.1 v2：CC BY 宣称终核【A】

官方卡：https://huggingface.co/nvidia/diar_streaming_sortformer_4spk-v2/blob/main/README.md （2026-12-25 检索复核，页面抓取 2026-11-22）

卡首 YAML 元数据原文（节录 license 行）：

```yaml
license: cc-by-4.0
library_name: nemo
```

卡尾 `## Licence` 节原文（全文两句，无其他限定）：

> License to use this model is covered by the CC-BY-4.0. By downloading the public and release version of the model, you accept the terms and conditions of the CC-BY-4.0 license.

核查要点：

- YAML 字段与卡尾正文**互相印证**，均为 CC-BY-4.0，无 NC、SA、ND 后缀，无 `other`，无附加条款链接。宣称属实。
- 卡上无「仅研究」「需另签协议」「收入上限」等任何与 CC BY 冲突的文字（通读卡面未见）。
- 转换仓（ONNX/CoreML/GGUF）标 CC-BY-4.0 的与原卡一致；个别仓特意声明「不是 v2.1」正是怕与下条混淆【B，09 路溯源】。引用许可时认官方卡，不认转换仓。
- 残余风险不在许可文本，而在**上游改卡**：建议钉死 revision 并留存本节原文快照【C】。即便将来卡面变更，已取得副本的 CC BY 权利不可撤销（见 §2.1）。

### 1.2 v2.1：NVIDIA Open Model License【A】

官方卡：https://huggingface.co/nvidia/diar_streaming_sortformer_4spk-v2.1/blob/main/README.md （2026-12-25 检索复核，页面抓取 2026-11-22）

卡首 YAML 原文：

```yaml
license: other
license_name: nvidia-open-model-license
license_link: >-
  https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/
library_name: nemo
```

卡尾 `## Licence` 节原文（全文一句）：

> Use of this model is governed by the NVIDIA Open Model License Agreement.

核查要点：

- v2.1 **不是 CC BY**。任何「Sortformer v2.1 是 CC BY」的说法均错，源头多为转换仓抄错（09 路已实证 FluidInference v2.1 CoreML 仓误标 CC BY、镜像仓纠正）。
- 卡面本身不含协议全文，权利义务全在 `license_link` 指向的 NVIDIA 协议页，须读原文（§2.2）。
- 附带卡面质量问题：v2.1 卡 "How to Use" 示例里 `from_pretrained("nvidia/diar_streaming_sortformer_4spk-v2")` 写的是 v2（复制粘贴错误）【A】。钉 revision、认 YAML+卡尾，不认示例代码。

### 1.3 代码与权重分开（硬规矩）

| 层 | 许可 | 证据 |
|---|---|---|
| v2 权重（含官方 Q8_0 GGUF、`.nemo`） | CC-BY-4.0 | 官方卡 YAML+卡尾【A】，§1.1 |
| v2.1 权重（`.nemo`；社区 GGUF/ONNX/CoreML 转换件为 Derivative Model） | NVIDIA Open Model License | 官方卡 YAML+卡尾【A】，§1.2；协议 §1.1 定义 Derivative Model 含 modifications / works based on the Model |
| NeMo Speech 框架代码（`NVIDIA-NeMo/Speech`） | Apache-2.0 | GitHub 仓 License 字段 Apache License 2.0【B，2026-12-25 检索】https://github.com/NVIDIA-NeMo/Speech |
| NeMo-Speech.cpp 运行时代码（v2 官方 GGUF 的本地运行时） | Apache-2.0（NVIDIA 自有代码；第三方组件各自条款） | GitHub 仓 License 字段【B，2026-12-25 检索】https://github.com/NVIDIA/NeMo-Speech.cpp |
| Riva 部署 | 另行条款，本路未核 | 查不到则不下结论；走 Riva 路径须另核【09 路同】 |

即：**Apache-2.0 只覆盖代码，不覆盖权重**；权重商用合法性只看 §1.1/§1.2 两张卡。反之 CC BY / NVIDIA 协议也不给代码授权。用自研引擎加载权重时，代码侧与权重侧义务分别履行。

---

## 2. 两套许可原文关键条款

### 2.1 CC BY 4.0（v2）【A】

原文：https://creativecommons.org/licenses/by/4.0/ （deed，2026-12-25 访问抓取）；法律文本 Section 2/3 条款引 09 路对原文的核查（同日）。

deed 关键句原文：

> **Share** — copy and redistribute the material in any medium or format for any purpose, even commercially.
>
> **Adapt** — remix, transform, and build upon the material for any purpose, even commercially.
>
> The licensor cannot revoke these freedoms as long as you follow the license terms.
>
> **Attribution** — You must give appropriate credit, provide a link to the license, and indicate if changes were made. You may do so in any reasonable manner, but not in any way that suggests the licensor endorses you or your use.
>
> **No additional restrictions** — You may not apply legal terms or technological measures that legally restrict others from doing anything the license permits.

法律文本要点（09 路原文核查）：

- Section 2(a)(1)：授权 *"reproduce and Share the Licensed Material, in whole or in part"* 与 *"produce, reproduce, and Share Adapted Material"*，**无 NonCommercial 限定**；授权为 irrevocable。
- Section 3(a) Attribution：触发条件是 **If You Share** 权重（含改版）——须保留（在许可方随附提供范围内）创作者标识、版权通知、许可通知、免责通知、原文 URI（合理可行范围内），注明是否修改，并附许可文本或链接；方式合理即可（§3(a)(2) any reasonable manner），不得暗示背书。
- 无 copyleft：自有代码、服务、收费模式可闭源；不得对下游施加额外限制。

对 cat哥的直读【C】：付费 Serverless 跑 v2 出分离结果、**不分发权重**时，§3 署名义务在文本上不被触发（Share 的对象是 Licensed Material 本身，不是输出段表）；但 cat哥愿意页脚署名，放了即同时满足「将来若分发镜像/权重」的署名要素（配合镜像内 LICENSE 文件更稳，见 §3.3）。这是三版里唯一「署名即可、且署名后权利不可收回」的版本。

### 2.2 NVIDIA Open Model License（v2.1）：可撤销性条款原文【A】

原文：https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/ （2026-12-25 访问抓取；页首 *"Last Modified: October 24, 2025"*，页尾 *"Version Release Date: October 24, 2025"*）

商用确认（协议前言）原文：

> - Models are commercially usable.
> - You are free to create and distribute Derivative Models.
> - NVIDIA does not claim ownership to any outputs generated using the Models or Derivative Models.

授权条款 §2.2 原文（注意 **revocable** 一词）：

> 2. License Grant. The rights granted herein are explicitly conditioned on Your full compliance with the terms of this Agreement. Subject to the terms and conditions of this Agreement, NVIDIA hereby grants to You a perpetual, worldwide, non-exclusive, no-charge, royalty-free, **revocable (as stated in Section 2.1)** license to publicly perform, publicly display, reproduce, use, create derivative works of, make, have made, sell, offer for sale, distribute (through multiple tiers of distribution) and import the Model.

可撤销/终止条款 §2.1 原文（全文）：

> 1. Conditions for Use. The Model and any Derivative Model are subject to additional terms as described in Section 2 and Section 3 of this Agreement and govern Your use. If You institute copyright or patent litigation against any entity (including a cross-claim or counterclaim in a lawsuit) alleging that the Model or a Derivative Model constitutes direct or contributory copyright or patent infringement, then any licenses granted to You under this Agreement for that Model or Derivative Model will terminate as of the date such litigation is filed. If You bypass, disable, reduce the efficacy of, or circumvent any technical limitation, safety guardrail or associated safety guardrail hyperparameter, encryption, security, digital rights management, or authentication mechanism (collectively "Guardrail") contained in the Model without a substantially similar Guardrail appropriate for your use case, your rights under this Agreement will automatically terminate. NVIDIA may indicate in relevant documentation that a Model is a Special-Purpose Model. **NVIDIA may update this Agreement to comply with legal and regulatory requirements at any time and You agree to either comply with any updated license or cease Your copying, use, and distribution of the Model and any Derivative Model.**

再分发条款 §3.1 原文（署名义务的真身）：

> 1. If you distribute the Model, You must give any other recipients of the Model a copy of this Agreement and include the following attribution notice within a "Notice" text file with such copies: **"Licensed by NVIDIA Corporation under the NVIDIA Open Model License"**;

其他须知条款（原文要点，09 路通读复核一致）：

- §2.3 AI Ethics：使用须符合 NVIDIA Trustworthy AI 条款（协议内链 https://www.nvidia.com/en-us/agreements/trustworthy-ai/terms/ ）。
- §2.4：NVIDIA 拥有模型本体；使用者拥有自有 Derivative Models；*"NVIDIA claims no ownership rights in outputs."*
- §3.2 的 "Built on NVIDIA Cosmos" 页脚式义务**只针对 Cosmos 模型**，与 Sortformer 无关——即 v2.1 本身没有页脚署名义务。
- §3.3：可为自有修改加自有版权声明与不同许可条款（前提整体合规）。
- §5 商标不授权（合理描述来源、复现 Notice 除外）；§6 AS IS 无担保；§8 使用者赔偿 NVIDIA；§10 特拉华州法律、加州 Santa Clara 县法院专属管辖；§11 出口管制。通读未见收入上限、用户数上限、领域上限。

可撤销性的准确边界【C，对原文直读】：协议**没有**写「NVIDIA 可无理由任意撤销」；撤销/终止被 §2.2 锚定为 *"as stated in Section 2.1"*，即三条触发：①对模型提起版权/专利侵权诉讼→授权自起诉日终止；②绕过 Guardrail 且无同等替代→权利自动终止；③**NVIDIA 以合规为由随时更新协议→使用者二选一：接受新版，或停止复制、使用与分发模型及衍生模型**。第③条是与 CC BY / OpenMDW 的本质区别：它使「今天合规」不保证「明天同条件合规」，长期产品押注的确定性弱一档。正常会议分离服务不触①②，实际风险集中在③的协议漂移与 §8 赔偿/§10 管辖的法务成本。cat哥若只做自有服务、不再分发权重，日常义务仅剩合规使用本身；一旦分发镜像/权重/转换件，§3.1 的协议副本+Notice 文件义务立即触发，页脚署名不能替代。

---

## 3. 署名义务与页脚文案（中英，可直接贴）

### 3.1 v2（CC BY 4.0）

义务清单【A+C】：Share 权重/改版时——创作者标识（NVIDIA）+ 原模型 URI + 许可标识与链接 + 是否修改 + 不暗示背书；镜像/仓库内随附 LICENSE 全文或链接。纯 SaaS 不分发权重时页脚为自愿超额履行，无害且建议保留（将来分发时现成合规）。

页脚文案（未修改权重、仅部署推理时）：

> 中文：说话人分离由 NVIDIA Streaming Sortformer 4spk v2（nvidia/diar_streaming_sortformer_4spk-v2，https://huggingface.co/nvidia/diar_streaming_sortformer_4spk-v2）提供，依 Creative Commons Attribution 4.0 International（CC BY 4.0，https://creativecommons.org/licenses/by/4.0/）许可使用；本服务未修改该模型权重。NVIDIA 未对本服务作出背书。
>
> English: Speaker diarization is powered by NVIDIA Streaming Sortformer 4spk v2 (nvidia/diar_streaming_sortformer_4spk-v2, https://huggingface.co/nvidia/diar_streaming_sortformer_4spk-v2), used under the Creative Commons Attribution 4.0 International license (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/). Model weights are unmodified. NVIDIA does not endorse this service.

页脚文案（量化/格式转换/微调等已修改时，替换「未修改」句）：

> 中文：……依 CC BY 4.0 许可使用；本服务对该模型作了如下修改：[量化为 Q8_0 GGUF / 转换为 ONNX / 微调，择一如实填写]。NVIDIA 未对本服务作出背书。
>
> English: … used under CC BY 4.0. Changes were made: [quantized to Q8_0 GGUF / converted to ONNX / fine-tuned — state truthfully]. NVIDIA does not endorse this service.

### 3.2 v2.1（NVIDIA Open Model License）

义务清单【A+C】：①合规使用（Trustworthy AI、出口管制等）；②**分发**模型/衍生件时：给接收者协议副本 + Notice 文本文件含固定句（下）；③不使用 NVIDIA 商标暗示背书（合理描述来源除外）。页脚署名非协议强制，cat哥愿意放则按下文放，但**不能替代②**。

Notice 文件固定句（必须英文原文，一字不改，§3.1）：

```text
Licensed by NVIDIA Corporation under the NVIDIA Open Model License
```

页脚文案（自愿署名版）：

> 中文：说话人分离由 NVIDIA Streaming Sortformer 4spk v2.1（nvidia/diar_streaming_sortformer_4spk-v2.1，https://huggingface.co/nvidia/diar_streaming_sortformer_4spk-v2.1）提供。Licensed by NVIDIA Corporation under the NVIDIA Open Model License（https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/）。[如有修改在此注明：本服务对该模型作了……修改。] NVIDIA 未对本服务作出背书。
>
> English: Speaker diarization is powered by NVIDIA Streaming Sortformer 4spk v2.1 (nvidia/diar_streaming_sortformer_4spk-v2.1, https://huggingface.co/nvidia/diar_streaming_sortformer_4spk-v2.1). Licensed by NVIDIA Corporation under the NVIDIA Open Model License (https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/). [Changes were made: … — if applicable.] NVIDIA does not endorse this service.

注意：中文页脚里也保留英文固定句原文——§3.1 要求的是该句本身，译文不构成履行【C】。

### 3.3 落地动作（两版通用）【C】

1. 钉死所用 revision，留存模型卡 README 与许可全文快照（防上游改卡/改协议时无据）。
2. 镜像/仓库内放 `LICENSE`（v2 放 CC BY 4.0 全文；v2.1 放 NVIDIA 协议副本）+ `NOTICE`（v2 写 §3.1 页脚要素；v2.1 写固定句），页脚与文件双保险。
3. 页脚链接可点击直达原模型卡与许可原文；修改状态如实更新（量化也算修改，须注明）。

---

## 4. 4 人上限：结构硬顶，超限崩塌【A】

官方卡原文（两版相同）：

> - S is the maximum number of speakers (in this model, S = 4).
> - T is the total number of frames, including zero-padding. Each frame corresponds to a segment of 0.08 seconds of audio.
>
> - It can detect a maximum of 4 speakers; performance degrades on recordings with 5 and more speakers.

即输出固定 T×4、80ms/帧、4 个 sigmoid 槽，第 5 人起无槽位，只能被合并/漏检，静默出错不报错。超限实测（全部计重叠；DIHARD III collar 0s，CALLHOME-part2 collar 0.25s；v2 为带优化后处理口径，v2.1 卡对照表后处理未明示）：

| 口径 | ≤4 人 | ≥5 人 |
|---|---|---|
| v2 @1.04s，DIHARD III Eval（≤4 人 219 条 / 5–9 人 40 条） | 13.24% | **42.56%** |
| v2 @30.4s，DIHARD III Eval | 13.45% | **41.40%** |
| v2.1 @1.04s，DIHARD III Eval | 15.09% | **41.42%** |
| v2.1 @30.4s，DIHARD III Eval | 14.84% | **38.90%** |
| v2 @1.04s，CALLHOME-part2（collar 0.25s） | 4 人 12.44% | 5 人 21.68%、6 人 28.74%（样本仅 5/3 条） |

官方无超限兜底（无聚类回退、无分窗链接，卡面查不到）。长会议「累计 >4 个不同说话人、任一时段 ≤4 人」时 AOSC 缓存淘汰后 label 是否漂移，官方未说明，**查不到**，须自测。cat哥场景只要可能出现 >4 人，Sortformer 全系直接排除，署名与否无关。

## 5. 中文 DER 口径【A】

先纠正常见误读：卡上 **CH109 不是中文**，是 CALLHOME American English Speech（`call_home_american_english_speech` / `CHAES_2spk_109sessions`，双人英文电话 109 场，collar 0.25s、计重叠，v2 @30.4s 带后处理 4.61%、v2.1 @30.4s 5.04%），不得作中文证据。

真中文官方数字只有 **AliMeeting Test**：普通话会议、2–4 人、20 条、近场/远场两路、**collar 0s、计重叠、强制对齐（forced alignment）参考 RTTM**；下表引 v2.1 官方卡对照表（后处理口径卡未明示；v2 数值与其自卡无后处理行一致，跨卡比较须标此口径差）：

| 模型 | 输入缓冲 | AliMeeting Test 近场 DER | AliMeeting Test 远场 DER |
|---|---|---|---|
| v2 | 30.4s（离线档） | 19.63% | 21.09% |
| v2 | 1.04s（低延迟档） | 19.98% | 22.09% |
| v2.1 | 30.4s | **11.73%** | **13.55%** |
| v2.1 | 1.04s | 12.60% | 15.60% |
| Nemotron-3（对照，引 09 路官方卡核查） | 30.4s | **6.40%** | **10.47%** |

口径与边界：

- 训练侧两版均含 AISHELL-4 与 AliMeeting-train（卡面 datasets 字段及训练集清单【A】），AliMeeting Test 属同分布评测，真实中文业务音频大概率更差【C】。
- 两卡共同警告原文：*"The model was trained on publicly available speech datasets, primarily in English… Performance may degrade on non-English speech."*
- AISHELL-4 DER、中文电话、中文方言、中文 >4 人：官方均未公布，**查不到**。
- 结论：v2 许可最干净但中文差约 8 个百分点（对 v2.1 近场）；cat哥中文为主场景下，单为 CC BY 选 v2 是拿精度换许可洁癖，须明知代价。

## 6. 与 Nemotron-3 的关系：已被替代（定位），未被撤销（权利）

- **官方定位替代**【A】：v2、v2.1 两卡顶部同一公告原文（2026-12-25 检索复核）：

  > ## 🚨 Announcement: New Model Version Available
  >
  > A new version of Sortformer diarization model Nemotron-3-Diarization has been released, supporting 8 speakers and greatly improved accuracy.

- **后继规格**：8 人上限（vs 4）、权重许可 OpenMDW-1.1（官方卡 `license: openmdw-1.1`，2026-12-25 检索【B/A 之间：检索结果引官方卡字段】https://huggingface.co/nvidia/Nemotron-3-Diarization/blob/main/README.md ）、AliMeeting 近/远 6.40%/10.47%（collar 0s、计重叠、强制对齐参考、30.4s 档，09 路核查）。论文口径亦称其针对原模型四人限制扩到八人且精度效率双升【B，arXiv:2611.12246 检索摘要】。
- **不是下架/撤销**：两张 Sortformer 卡 2026-12-25 仍可检索到；v2 的 CC BY 权利不可撤销（§2.1），v2.1 权利存续取决于 §2.1 触发条件而非后继发布本身【C】。选 Sortformer 的剩余理由只剩：①≤4 人 + 只认 CC 不可撤销标准许可 → v2；②既有 NeMo/Riva/CoreML/ONNX 集成不想迁；③作 Nemotron-3 对照基线/备胎。除此之外 v2.1 被全面支配。

## 硬伤

1. **4 人硬槽位**【A】：超限 DER 38.90–42.56%（DIHARD III，collar 0s、计重叠），静默崩塌，官方无兜底。页脚署名救不了。
2. **v2 中文差 / v2.1 许可可撤销，二选一的代价都在**【A】：干净许可版中文近场 19.63%，中文可用版（11.73%）带 comply-or-cease 单方更新条款。没有「中文好 + 许可干净」的 Sortformer。
3. **v2.1 署名义务易误解**【A】：真义务是分发时协议副本+Notice 固定句，页脚放得再漂亮也不替代；反之纯 SaaS 页脚非强制。做错方向（只放页脚就分发镜像）即违约。
4. **中文证据薄**【A】：唯一官方中文评测 AliMeeting Test 20 条同分布小样本；AISHELL-4/方言/中文电话/>4 人全查不到。
5. **上游文档质量**【A】：v2.1 卡示例代码写错模型名、转换仓许可抄错史、两卡同挂替代公告——必须钉 revision + 留许可快照，不能裸引「Sortformer 是 CC BY」这类笼统说法（只对 v2 成立，v1 是 NC、v2.1 是 NVIDIA 协议）。

## 未核实项

- 两张 HF 卡为 2026-11-22 抓取版经 2026-12-25 检索复核；若上游在抓取后改卡，本路未见。落地前应以钉死 revision 的卡面为准。
- v2/v2.1 精确参数量官方卡未写（约 117M 为二手【B】，09 路同）；本路判定不依赖此数。
- v2.1 是否被标注为 Special-Purpose Model：卡面未见标注，查不到明确声明。
- Riva 部署条款、NeMo 容器条款：不在本路范围，未核。
- 长会议累计 >4 人时 AOSC label 漂移、中文真实业务 DER、Q8 量化中文 DER 漂移：官方查不到，须自测（本路按任务约束未跑模型）。
- 本文件为工程选型核查，非法律意见；v2.1 协议撤销/更新/赔偿条款进入正式产品前建议法务过目原文。
