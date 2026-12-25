# 03 NOTSOFAR-1 / CHiME-8 重叠专项（纯说话人分离视角）

> 范围：只看 speaker diarization（谁何时说、重叠段是否被分出来），不评 ASR 转写质量。tcpWER/cpWER 仅在说明盲测排名口径时提及，不作比较结论。
> 日期：2026-12-25。证据分级：【官方】= dots-studio GitHub/HF 模型卡；【论文】= arXiv 技术报告或同行文献；【第三方】= 独立媒体/其他团队自报；【本地实测】= 本路无（未运行模型、未下载权重，遵硬规矩）。

## 结论先行

1. **mini 在 NOTSOFAR-1 盲测上的重叠召回宣称高于 30B，但 DER 更差**【官方】：mini SOR@0.6s **93.02%**、DER@0.25s **6.26%**；30B SOR **91.90%**、DER **5.43%**。即 mini 多召回 +1.12pp 持续重叠事件，代价是 DER +0.83pp。只看「重叠别吞」mini 赢，只看「谁何时说整体对不对」30B 赢——两者不是同一件事。
2. **SOR 是 dots 团队自创指标，只有 recall、没有 precision**【官方/论文】：≥600ms 的参考重叠事件中、预测多说话人重叠覆盖 ≥50% 时长的比例。它奖励「多报重叠」，不惩罚假重叠（false overlap）。mini SOR 更高而 DER 更差，与「更激进地报重叠」一致（推断，非官方解释）；mini 的 ovF1（帧级重叠 F1，含 precision）在 NOTSOFAR-1 上**查不到**，无法排除假重叠灌水。30B 有 ovF1 85.19% 兜底【论文】，mini 没有对应数字公开。
3. **DER 6.26% 不能和纯分离器（pyannote/DiariZen/Nemotron-3-Diarization）的 NOTSOFAR-1 DER 直接比**：dots 用 ±250ms collar + 未修改官方参考；纯分离器主流报 collar=0s，且参考标签版本各异（原始 segment 标签 vs forced-alignment 标签）、session 子集各异（160 全集 vs 80 子集 vs dev）。表面上 6.26% 远低于 DiariZen 16.7%、pyannote community-1 27.67%、Nemotron-3 11.00%，但口径差足以解释相当一部分差距，**不可据此宣称 mini 纯分离碾压专用 diarizer**。
4. **盲测条件本身是硬的**【论文/挑战官方】：160 个 single-channel session、3–7 说话人、每段 355–489s、未见房间+未见说话人、eval 重叠语音占比约四分之一到三成。这是远场单麦会议里最难的一档，数字含金量高于 AMI 类近讲集；但「盲」指 eval 标签不公开，不等于训练集没见过 NOTSOFAR-1 的 train split——dots 训练数据是否含 NOTSOFAR-1 train，**查不到**（竞品 DiariZen/Nemotron 明确用了）。
5. **对纯说话人用途的判定**：若只要「重叠段别丢 + 大致谁在说」，mini 官方数字是目前公开口径里最强的重叠召回之一；若要可审计的 DER（collar=0、与 pyannote 同口径、假重叠受控），现有证据**不够**，必须本地同口径复测后才能下结论。且 mini 数字是 vLLM BF16 + XGrammar + AntiRep 的 GPU 口径，沙箱 CPU/GGUF 路径是否保持此 DER/SOR，无公开证据。

## 证据与数字

### 1. 盲测条件（NOTSOFAR-1 是什么）

- NOTSOFAR-1 = Natural Office Talkers in Settings Of Far-field Audio Recordings，CHiME-8 Task 2：单设备远场会议 diarization + ASR，分 single-channel 与 known-geometry multi-channel 两轨；dots 评的是 **single-channel 轨**【挑战官方，2026-12-25 查阅】https://www.chimechallenge.org/challenges/chime8/task2/
- 数据规模：约 280 个会议、约 30 个会议室、每会 4–8 人（挑战页口径）、平均约 6 分钟；eval 集与 train/dev **说话人与房间均不重叠**，为 fully blind【挑战官方，同上】。
- dots 论文 Table 3 口径更具体：eval_set **160 个 full-length session、3–7 说话人、每段 355–489s、SOR 事件 9,482 个**【论文，2026-12-22】https://arxiv.org/html/2612.37240
- 重叠密度：CHiME-7/8 综述给 eval 重叠语音占总时长 **29.6%**（dev 仅 16.7%，分布漂移明显）【论文，2025-11-03 预印本】https://zqwang7.github.io/publications/CSL2026_CHiME7and8_Summary.pdf ；DiCoW 论文表给 eval %ov=25.2%【论文】https://pdfs.assets.alphaxiv.org/2501.00114v1.pdf 。两数不一致（统计口径/版本差），只能说「约 1/4–3/10 时长是重叠」，引用时须注明来源。无论哪个，都远高于一般会议集——这正是该集对纯分离的价值：重叠不是边角料，是主战场。
- 挑战原排名指标是 speaker-attributed tcpWER（diarization+ASR 联合），**不是 DER**【挑战官方】。dots 的 DER/SOR 是其自选的分离侧指标，不在 CHiME-8 官方排行榜口径内；查不到 dots 在官方 leaderboard 的提交记录。

### 2. DER / SOR 口径（读数前必看）

- **DER@0.25s**【官方】：含重叠语音计分，参考边界 ±250ms collar 内不计错；NOTSOFAR-1 用**未修改的官方参考**（六个双语 split 用的是 final600——600ms 单说话人停顿归一化，两者不可混比）。https://github.com/studio-dots-ai/dots.scribe （2026-12-25 查阅，README 更新至 2026-12-24）
- **SOR@0.6s（Sustained Overlap Recall）**【论文，公式 Eq.8】：参考连续重叠区间 ≥0.6s 的事件集（NOTSOFAR-1 共 9,482 个），预测多说话人重叠覆盖该事件 ≥50% 时长记为召回，取事件级平均。注意三点：(a) <600ms 的短重叠（插话、backchannel 类）**不计**；(b) 事件级等权，长短事件同权，与时长加权的 DER 不同；(c) **只测 recall**，多报重叠不受罚——假重叠只会通过 DER 的 false alarm/confusion 间接暴露。
- **ovF1**【论文】：帧级 overlap F1，含 precision，是 SOR 的制衡指标。30B 在 NOTSOFAR-1 为 **85.19%**；mini 的 NOTSOFAR-1 ovF1 **查不到**（官方只给了六 split 平均 ovF1 77.10%【官方 HF 卡】https://huggingface.co/dots-studio/dots.scribe-mini ）。
- mini 数字的运行口径【官方】：**vLLM BF16 + XGrammar + AntiRep**，单次 pass、无 sliding window、无外部 diarizer。Transformers 本地路径、speech.cpp GGUF 路径的 DER/SOR 官方未给，模型卡提示不同 runtime 结果可能漂移【第三方转述】https://www.vibeleaderboard.ai/intel/826a761d-a1d7-4210-a12d-6d32745614f3 （2026-12-23）。

### 3. mini vs 30B（同表、同口径，可比）

| NOTSOFAR-1（160 blind SC session） | DER@0.25s ↓ | SOR@0.6s ↑ | ovF1 ↑ | Exact speaker count ↑ |
|---|---:|---:|---:|---:|
| dots.scribe 30B | **5.43%** | 91.90% | 85.19%【论文】 | 83.12%【论文】 |
| dots.scribe-mini | 6.26% | **93.02%** | 查不到 | 查不到 |

来源：DER/SOR【官方】GitHub README benchmark 表（同上 URL）；30B 的 ovF1/人数准确率【论文】Table 3 及正文（同上 arXiv URL）。mini 由 30B 蒸馏、基座 Qwen3-ASR-1.7B、约 2.35B 参数、BF16 4.70GB、Apache-2.0【官方】https://huggingface.co/dots-studio/dots.scribe-mini 。

解读（标注推断）：

- mini 在六个双语 split 上 SOR 是**低于** 30B 的（81.42% vs 84.57%【官方】），唯独 NOTSOFAR-1 反超。单集反超 + DER 同时变差，更像阈值/激进程度差异而非能力反超；无置信区间、无逐 session 分布，1.12pp 是否显著**查不到**（9,482 事件下粗算二项 SE 约 0.26pp，但事件在 session 内相关，有效样本远小于事件数，不能据此宣称显著）。
- 巧合提醒：mini 六 split 平均 DER 与 NOTSOFAR-1 DER **同为 6.26%**【官方两表】。两集参考口径不同（final600 vs 未修改官方），数值撞车纯属巧合的概率不低，但引用时必须注明是哪一个 6.26%，防止误读为同一指标。
- 30B 按人数分层【论文】：7 人 session（n=16）DER 10.22%、SOR 86.15%，仍为各层 DER 第一。mini 的人数分层**查不到**——纯分离场景里人数越多越难，mini 在 6–7 人档的退化程度是未知数。

### 4. 竞品数字与来源（只比分离侧）

**(a) 端到端 SA-ASR 竞品——dots 论文 Table 3 同口径自测**【论文，2026-12-22】https://arxiv.org/html/2612.37240

| 系统 | DER@0.25s ↓ | ovF1 ↑ | SOR@0.6s ↑ | Exact Spk ↑ |
|---|---:|---:|---:|---:|
| dots.scribe 30B | 5.43% | 85.19% | 91.90% | 83.12% |
| Nemotron-3.5-Transcribe（模块化，内置 Sortformer 做分离） | 6.67% | 81.48% | 85.41% | 77.50% |
| MOSS-Transcribe-Diarize 0.9B | 11.09% | 66.57% | 57.48% | 60.00% |
| Gemini 4 Neon（商业多模态） | 53.22% | 28.92% | 19.62% | 87.50% |

官方宣传的「others: 19.6%–85.4%」即此表 SOR 的 min–max（Gemini 19.62% 到 Nemotron 85.41%）【官方】。注意：这是 **dots 团队自己跑的竞品**，非各家自报；Nemotron 在该集输出 untimed text，其分离数字来自内置 Sortformer【官方 HF 卡说明】。mini 的 93.02% 若放入此表为最高 SOR，但 mini 不在论文 Table 3 内（论文早于 mini 发布），是模型卡后补数字，竞品未在 mini 发布时重跑。

**(b) 纯分离器（diarization-only）——各家自报，口径互不相同，不可与上表直比**

| 系统 | NOTSOFAR-1 DER | 口径 | 来源 |
|---|---:|---|---|
| Nemotron-3-Diarization（~100M，纯分离） | 11.00%（offline 30.4s buffer）；14.53%（0.32s 低延迟） | collar=0s、含重叠、**forced-alignment 参考标签**（非原始标签）、160 session SC | 【第三方转述 NVIDIA 模型卡】https://ete.ua/en/diaryzatsiia-movtsiv-lokalno-modeli-i-chas-gpu/ （2026-10-24 读卡）；论文版同数 https://www.paperpeel.com/paper/2611.12246 |
| DiariZen-Large-s80-v2（纯分离） | 16.7% | collar=0s、单声道、原始标签口径 | 【官方（DiariZen 项目）】https://huggingface.co/BUT-FIT/diarizen-wavlm-large-s80-md-v2/blob/main/README.md |
| pyannote community-1（纯分离） | 27.67% | collar=0s、含重叠、**80-session 子集**、SUPlime 团队复跑 | 【第三方】https://pypi.org/project/suplime/ |
| SUPlime / SUPlime-L（纯分离） | 20.04% / 22.68% | collar=0s、80-session 子集 | 【第三方（作者自报）】同上 |
| pyannote 3.1（纯分离） | 32.2% | 原始标签、collar 口径见论文 | 【论文】https://arxiv.org/html/2609.11007 |

**不可比之处（逐条）**：

1. **collar**：dots ±250ms vs 纯分离器 0s。collar 抹掉边界附近误差，对 turn 密集、重叠多的 NOTSOFAR-1 影响尤其大；同系统 collar 0→0.25s 的 DER 降幅在该集上查不到 dots 的对照数，无法换算。
2. **参考标签**：dots 用未修改官方参考；Nemotron-3 用 forced-alignment 标签（其论文明确说与原始标签结果「not directly comparable」，因原始 segment 标签把段内静音标成语音）【论文】https://www.paperpeel.com/paper/2611.12246 。dots 论文亦指出停顿标注约定可**翻转 diarization 排名**——这正是他们六 split 用 final600 的理由，但 NOTSOFAR-1 又用未修改参考，口径选择本身带立场。
3. **子集**：dots/Nemotron-3 为 160 session 全集；pyannote/SUPlime 为 80-session 子集（哪一半、如何抽样查不到细节）；另有 dev 集数字（如 Nemotron 级联在 dev 177 session 的 DER 6.42%【第三方】https://huggingface.co/kvizas/parakeet-tdt-0.6b-diar-adapters ）与 eval 不可混。
4. **训练域**：DiariZen、Nemotron-3 明确把 NOTSOFAR-1 train 纳入训练【各自官方/论文】；dots 训练数据构成中是否含 NOTSOFAR-1 train **查不到**。三者 eval 均为未见房间/说话人，但「同域训练」与「零样本跨域」含金量不同。
5. **系统形态**：dots 是生成式 SA-ASR 顺带输出分离（文本生成占推理大头，见其他分区），纯分离器是帧级分类/聚类；DER 相同也不等价于成本相同。反之，dots 的分离受文本解码约束（如 AntiRep、输出 token 预算），长音频/密重叠下可能截断——这是纯分离器没有的失效模式，NOTSOFAR-1 的 355–489s 长度测不到 20–40 分钟档的漂移。

## 与纯说话人七问的关系

1. **能否纯分离（关文本只出说话人）**：本分区证据显示其分离是与转写联合生成的（JSON segment 含 speaker/start/end/text，可导出 RTTM【官方】https://github.com/studio-dots-ai/dots.scribe ），NOTSOFAR-1 数字即在此联合模式下取得；是否存在 diarization-only 模式、关文本后 DER/SOR 是否保持，本分区**查不到**（归其他分区核 prompt/接口）。即便能关，93.02%/6.26% 也不能自动迁移到纯分离模式。
2. **DER 口径**：DER@0.25s、含重叠、未修改官方参考、160 blind SC session——口径本身写得清楚、可复现性中等（缺逐 session 结果与评分脚本对 mini 的公开链接，本分区未核到）。与纯分离器 collar=0 口径**不可直比**，是本分区最重要的口径结论。
3. **沙箱 RTF**：官方数字为 vLLM BF16 GPU 口径；NOTSOFAR-1 每段约 6–8 分钟、密重叠，输出 segment 数多，文本生成 token 量大——纯分离用途下这部分成本是纯浪费（定性判断，量化归实测分区）。本路未测 RTF。
4. **小测质量（本地小样本能否验证）**：SOR 需 ≥600ms 重叠事件、DER 需参考标注，小样本（如几段自录会议）只能验「重叠段是否被拆成两条、人数对不对」的定性行为，验不出 93% vs 85% 的量级差；且 NOTSOFAR-1 eval 标签不公开，本地无法复现官方分，只能用 dev/自有标注近似，口径须自声明。
5. **纯分离竞品**：同口径（Table 3）下 mini SOR 高于 Nemotron-3.5 的 Sortformer 分离（85.41%）与 MOSS（57.48%）；异口径下纯分离器 DER 11–28%（collar=0）与 mini 6.26%（collar=0.25s）不可排座次。若纯分离是刚需且要 CPU 轻量，Nemotron-3-Diarization（~100M）/pyannote 的成本结构与 mini（2.35B 生成式）不在一个量级，须同口径本地对测才能定。
6. **语言敏感性**：NOTSOFAR-1 为英语会议【挑战官方】，本分区的强数字只证明英语远场重叠分离；中文/粤语重叠分离证据在六双语 split（SOR mini 81.42%，低于其 NOTSOFAR-1 的 93.02%【官方】），提示重叠召回有明显的集/语言依赖，不能把 93.02% 外推到中文会议。
7. **适配判定**：重叠召回是 mini 最硬的卖点且盲测条件真实；但「SOR 自创且只测 recall + mini 缺 ovF1/人数准确率 + DER 口径与纯分离器不可比 + GPU 口径数字」四点叠加，判定为**值得本地同口径实测、不宜凭官方表直接选型**。实测时至少补：collar=0 DER、ovF1（含 precision）、假重叠率、人数准确率、GGUF/CPU 路径同指标。

## 未核实项

- mini 在 NOTSOFAR-1 的 ovF1、exact speaker-count accuracy、人数分层（3–7 人）DER/SOR、DER 分解（miss/FA/confusion）：官方与论文均**查不到**。
- mini SOR 93.02% 的假重叠（precision）侧：查不到，无法排除激进报重叠。
- dots 训练数据是否含 NOTSOFAR-1 train split（同域训练 vs 零样本）：查不到。
- mini 数字在 speech.cpp GGUF / Transformers CPU 路径下是否保持（DER/SOR 漂移量）：查不到公开数字。
- dots 是否向 CHiME-8 官方 leaderboard 提交过、官方 tcpWER 排名：查不到（且属 ASR 联合指标，本路不追）。
- 80-session 子集（pyannote/SUPlime 口径）的抽样方式，及 collar 0↔0.25s 在该集的换算量：查不到。
- 本地实测：本路按硬规矩未运行任何模型推理、未下载权重；所有数字均为官方/论文/第三方转述，已逐条标注。
