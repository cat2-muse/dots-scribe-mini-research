# 16 社区说话人实测与 issue（纯说话人视角）

> 范围：cat哥只测纯说话人（diarization），ASR 质量帖不展开。本路只查 GitHub `studio-dots-ai/dots.scribe` issue/PR、HF `dots-studio/dots.scribe-mini` 讨论、第三方复现中与说话人分离相关的实证：label 漂移/合并/拆分、重叠漏检、人数数错、段重复循环、GGUF/CPU 路径分离质量。
> 硬规矩：不跑模型、不下大权重；证据分级附 URL 与日期；**严格区分 30B 与 mini，不把 30B issue 直接判 mini**。检索日期 2026-12-25。
> 分级：A=官方仓库/模型卡；B=第三方实测（有硬件/方法/样本）；C=社区 issue/分支实现自述；D=本文推断/转述汇总。

## 结论先行

1. **mini 专属的社区说话人实证几乎为空。** mini 2026-12-23 才发布【A】；截至 2026-12-25 检索，GitHub 上带实证的说话人 issue（#1/#6/#8）全部发表于 mini 发布之前（2026-12-19/21/22）、语境是 30B 长音频 chunk+拼接【C】；HF mini 模型页讨论区未检索到有效的社区分离实测串（搜索阴性，不等于不存在，见未核实项）。能算 mini 本体的第三方分离实测只有 1 家（Intel NPU 重构，2 场 AMI）【B】，且它切 2 分钟片+外挂声纹，不是 mini 单遍。
2. **合并/拆分有实证，但责任在「长音频拼接层」，不能直接判 mini 单遍。** issue #8（2026-12-22）两例：重叠轮次双人被合并为一人、chunk 边界处同一人被拆成两个 ID【C】。这是 `LongAudioTranscriber` 跨 chunk 声纹聚类（pyannote community-1 PLDA）拼接后的结果，不是模型单遍输出；mini 官方推荐路径是 ≤20 分钟单遍（speech.cpp）/≤40 分钟 vLLM，本身不走这套拼接【A】。它证明的是「切段必然引入身份对齐错误」这一结构性风险——mini 一旦切 20 分钟段同样要面对（每次调用标签清零【A/C】），但错误率不能照搬。
3. **段重复循环是已实证的生成式分离特有故障，且官方对 mini 亦自承。** 30B 语境 issue #6（2026-12-21，200 条长录音/606 chunk）：贪心解码循环刷段（383 条连续 "Right." 段、时间戳重置）、时间戳漂移 +122.7s【C】。mini 模型卡自承密集对话/长静默可致重复、早停、截断，建议切 20 分钟段【A】。对纯说话人而言，循环=假段污染 DER+吃光输出 token 预算致尾部真段截断；这是传统分离管线没有的失败模式。各路径都靠 AntiRep/json-antirep 兜底【A/C】，但兜底后的残余发生率无人公布。
4. **人数数错：官方 mini 只有一个粗指标，社区无独立计数。** 官方：31–40 分钟 12 场会议 11 场 speaker_count 与参考一致、长会议 label 可能漂移【A】——即长档人数错误率约 1/12 量级（样本极小）。30B 长音频拼接的社区评估（issue #1）给出人数 MAE 0.05–0.50、AliMeeting exact 95.0%【C】，但那是 30B+外挂聚类、且作者为拼接方案贡献者本人。mini 单遍的人数 exact 率、>8 人表现，社区零数据。
5. **GGUF/CPU 路径的分离质量无人测过 DER。** mini 的 speech.cpp 分支（Q8_0/F16）只做了 teacher-forced top-1 一致性（8/8）与中英会议 clip smoke【C】，无 DER/SOR；第三方 NPU 8-bit 称「与原版写的一样」、4-bit 直接胡言【B】——量化档位对分离的拐点只知在 4–8 bit 之间。30B 的社区 GGUF（STIAMO）测了单段 AliMeeting 的重叠时长检出（7.76s vs 参考 7.28s）并自承短/重叠轮次可能误归、跨 chunk 标签会变（1→2→1）【B/C，30B】，不可迁移为 mini 数字。**结论：官方 DER 6.26%/SOR 81–93% 是 vLLM BF16 口径【A】，本机要测的 GGUF/CPU 口径在社区是空白，必须自测。**

## 证据

### 时间线锚点（区分 30B/mini 的前提）

- 30B 发布 2026-12-17；mini（BF16，基于 Qwen3-ASR-1.7B、30B 蒸馏）2026-12-23 发布，speech.cpp 本地路径 2026-12-24 宣布【A：https://huggingface.co/dots-studio/dots.scribe-mini ，2026-12-23/24 更新】。
- 因此 2026-12-23 之前的全部 issue/复现**在时间上不可能是 mini**。下表逐条标注归属。

### 证据表

| # | 证据 | 归属 | 级别/日期 | 说话人相关事实 | URL |
|---|---|---|---|---|---|
| 1 | issue #8 合并/拆分 | 30B+拼接层 | C，2026-12-22 | 例1：中文对话含 606–608s 重叠轮次，两名说话人最终全归 `speaker_2`（合并+重叠漏检）；例2：599.5s chunk 边界附近，同一 caller 短轮次拆成 `speaker_2`/`speaker_3`，重叠附近边界不干净（拆分）。测的是 `fix/pr2-long-audio-review` 的跨 chunk 拼接（community-1 PLDA） | https://github.com/studio-dots-ai/dots.scribe/issues/8 |
| 2 | issue #6 重复循环+时间戳漂移 | 30B 长 chunk | C，2026-12-21 | 200 条长录音/606 个 600s chunk、temperature=0：稀疏语音后幻觉填充词并循环至 `finish_reason=length`；一例重置 `start_s` 后刷 383 条 +0.40s 步进的 "Right." 段；72s 尾 chunk 亦重度循环；单 chunk 585.28s 音频时间戳漂到 708.01s（+122.7s）。temperature=0.3 重试修好 3 例 length 中的 2 例 | https://github.com/studio-dots-ai/dots.scribe/issues/6 |
| 3 | issue #1 长音频拼接方案+评估 | 30B+外挂聚类 | C，2026-12-19 | 立项动机即跨 chunk 身份断裂（chunk1 的 `speaker_0`≠chunk2 的 `speaker_0`）；方案=10 分钟切段+WeSpeaker ResNet34 x-vector+PLDA AHC/VBx 聚类。100 场/71.2h 评估：AMI DER 9.07%、人数 MAE 0.31；AliMeeting DER 5.47%、人数 exact 95.0%、MAE 0.05；AISHELL-4 DER 5.73%、MAE 0.40；Earnings21 拼接 DER 2.32%、MAE 0.41。原厂 community-1 参数在中文远场/长通话上过合并（over-merge），需调阈值。作者为方案贡献者（PR #2），非独立第三方 | https://github.com/studio-dots-ai/dots.scribe/issues/1 |
| 4 | mini 官方自承（模型卡） | **mini** | A，2026-12-23/24 | 长会议 label 可能漂移；密集对话/长静默可致重复、早停、截断，建议 20 分钟段；31–40 分钟 12 场全生成完、11 场人数对；DER@0.25s 6.26%（六 split 与 NOTSOFAR-1 同值）、SOR@0.6s 81.42%/93.02%，均为 vLLM BF16+XGrammar+AntiRep 口径；Transformers 本地结果可能与 vLLM 分数不同；标签仅录音内有效、不识别人 | https://huggingface.co/dots-studio/dots.scribe-mini |
| 5 | speech.cpp mini 分支 | **mini GGUF/CPU** | C，2026-12-24 | Q8_0 2.33GiB/F16 4.38GiB，≤20 分钟/1200s、22000 输出 token；`json-antirep` 默认抑制段内+跨段重复循环、强制 speaker 边界/首次出现顺序/时间单调；可选 speaker_count 上限钳制 ID。验证仅：CPU/Metal teacher-forced 参考校验 F16/Q8_0 8/8 top-1 一致、中英会议 clip smoke。**无 DER/SOR/人数数据**；issue 状态 open、分支为参考实现待上游合入 | https://github.com/nyosegawa/speech.cpp/issues/308 |
| 6 | slop.her.st Intel NPU 实测 | **mini（重构管线）** | B，2026-12-24 | Core Ultra 9 185H 自研 8-bit NPU 重构，2 场四人 AMI（17/14 分钟）：「词错或归错人」10.1%/16.0%（含文本错误，非纯 DER）；定性：保留他人短插话（优于其现行 Parakeet+Sortformer）。关键限定：切 2 分钟片+WeSpeaker ResNet34 跨片认人，拼接法在同 2 场上调过；会议 2 切片法比整段听多付 3 个百分点错误；4-bit 量化胡言、8-bit 与原版一致；近半耗时在 JSON 结构（括号/说话人名/时间戳） | https://slop.her.st/guides/dots-scribe-mini-npu |
| 7 | STIAMO dots.scribe-GGUF | 30B GGUF | B/C，2026-12-22 | Windows 混合量化（专家 Q4_K/Q5_K 等）+WeSpeaker 跨 chunk 对齐：47.32s 四人会议返回 4 人/19 轮（人数对，单例）；AliMeeting 节选检出重叠 7.76s vs 参考 7.28s（略过检）；211.69s 三 chunk 测试中同一人局部标签 1→2→1 靠声纹对齐拉回，无独立身份准确率。自承：短/重叠轮次可能误归、ID 跨录音重置。无全语料评估、无 BF16 对照 | https://huggingface.co/STIAMO/dots.scribe-GGUF |
| 8 | HF 讨论区/Space | mini | C/D，2026-12-23 | 搜索未检索到 mini 模型页有效的社区分离讨论串；第三方 Space（hugging-apps）上限 3 分钟、称数分钟内精度最佳，无分离质量数据。社区侧尚无公开 mini DER/SOR 独立复现 | https://huggingface.co/spaces/hugging-apps/dots-scribe-mini |
| 9 | 二手汇总交叉印证 | mini | D，2026-12-23 | VibeLeaderboard 明确：全部数字为 Dots Studio 自评，40 分钟有条件（输出预算、label 漂移、11/12 人数）。与 A 级原文一致，仅作印证 | https://www.vibeleaderboard.ai/intel/826a761d-a1d7-4210-a12d-6d32745614f3 |

### 按故障类型归纳（社区实证状态）

- **label 漂移**：mini 官方自承长会议可能漂移【A，#4】；社区无 mini 漂移速率/随时间桶 DER 数据。30B 侧漂移主要表现为跨 chunk 标签变化（#3/#7），机制不同（拼接 vs 单遍记忆），不可互推【D】。
- **合并（merge）**：实证 2 处——拼接后重叠双人合并为一人【C，#1】；原厂聚类参数对中文远场过合并、需调阈值【C，#3】。均为 30B+聚类层。mini 单遍合并率：无数据；官方 DER 6.26% 里混淆分量未拆【A，#4】。
- **拆分（split）**：实证 1 处——边界附近同一人拆两 ID【C，#1】；跨 chunk 同一人标签 1→2→1【B/C，#7，30B】。mini 单遍拆分率：无数据。
- **重叠漏检**：合并例即重叠漏检实例（606–608s）【C，#1】；反向证据：mini 第三方定性保留短插话【B，#6】、30B GGUF 重叠时长略过检 7.76 vs 7.28s【B/C，#7】。短重叠（<600ms）不在官方 SOR 分母内【A，#4】，社区无短重叠召回数字。
- **人数数错**：mini 官方 11/12（31–40 分钟）【A，#4】；30B 拼接 MAE 0.05–0.50【C，#3】；30B GGUF 单例 4 人数对【B/C，#7】。mini ≤20 分钟档人数 exact 率：无任何数据。
- **段重复循环**：30B 实证多例+刷段形态（383 段）【C，#2】；mini 官方自承同类故障【A，#4】；两条 mini 路径均以 AntiRep/json-antirep 为默认防线【A/C，#4/#5】，残余率未公布。纯说话人评分时必须把「循环/截断发生率」单列，否则 DER 被假段与尾部缺失双向污染【D】。
- **GGUF/CPU 分离质量**：mini 只有 top-1 一致性与 smoke【C，#5】+NPU 8-bit 定性等价、4-bit 崩【B，#6】；DER 级证据为零。官方亦警告本地路径结果可能不同于 vLLM 分数【A，#4】。

## 与纯说话人七问的关系

（七问=DER / 重叠 / 人数 / label 稳定 / 能否关文本只出说话人 / 文本生成成本占比 / 与 sherpa·pyannote 纯分离管线对比）

1. **DER**：社区无 mini 独立 DER；唯一第三方数字（10.1%/16.0%）含文本错误、且为切片+声纹混合管线【B，#6】，不可当 DER 用。官方 6.26% 未被任何人复现【A/D】。
2. **重叠**：方向性证据偏正面（短插话保留【B】、重叠双出机制【A】），但有合并漏检反例（30B 拼接语境【C】）；短重叠召回是全社区空白，自测必须单设 <600ms 桶。
3. **人数**：长档约 1/12 场数错（官方小样本【A】）；常规档无数据。自测需报 exact 率+MAE，不能只报 DER。
4. **label 稳定**：单遍内靠模型记忆、官方自承会漂【A】；切段则标签清零、身份对齐错误已被 30B 实证（合并/拆分【C】）。两种用法失败模式不同，自测须分开（单遍长档 vs 切段拼接）。
5. **能否关文本只出说话人**：本路证据无任何社区实现做到关文本；speech.cpp 只有 speaker_count 上限钳制与结构约束【C，#5】，生成仍含 text。循环故障（#2）正是文本生成连带污染说话人段的实证。
6. **文本生成成本占比**：第三方实测近半耗时在 JSON 结构 token（括号/说话人名/时间戳）【B，#6】——纯说话人用途下这是直接的浪费量级旁证（细账归 08 路）。
7. **与 sherpa/pyannote 对比**：社区侧唯一同场对照是 Parakeet+Sortformer（非 sherpa/pyannote），且只给定性（短插话保留）+含文本的综合错误率【B，#6】；30B 拼接方案反过来要借 pyannote 社区聚类（community-1 PLDA/WeSpeaker）补长音频身份【C，#3】——说明端到端模型与传统声纹聚类在社区实践中是互补而非替代。与 sherpa/pyannote 的纯 DER 同场对比，社区零数据，必须自测。

## 未核实项

1. **HF 讨论区全量**：本路为关键词搜索阴性，未做 HF discussions API 全量枚举；mini 模型页/30B 页/Space 下是否有零星分离反馈帖，未核实。
2. **GitHub issue/PR 全量**：只覆盖搜索命中的 #1/#2(PR)/#6/#8 与 speech.cpp #308；#3–#5、#7 等编号内容、PR 评论区、2026-12-23 后 mini 专属新 issue，未全量枚举。
3. **mini 单遍的合并/拆分/漂移率、人数 exact 率、短重叠召回**：社区无数据，官方未拆分——全部待本研究自测。
4. **GGUF Q8_0/F16 与 CPU 路径的 DER/SOR**：官方与社区均未公布；量化对分离的拐点只知 4-bit 崩、8-bit 定性等价（NPU 重构口径【B】），speech.cpp Q8_0 是否等价未测。
5. **AntiRep/json-antirep 兜底后的循环/截断残余率**：无任何一路径公布；issue #6 的 temperature 重试效果为 30B 语境，mini 是否适用未核实。
6. **issue #1 评估的可信度**：作者为拼接方案贡献者、参数在其评估集上调过（自承调阈值），DER/人数数字未经独立复现；且为 30B 口径。
7. **中文社区实测**（B站/知乎/小红书等）：本路搜索未命中带分离指标的中文复现帖；B站视频本身归 17 路核查，本路不重复判定。
