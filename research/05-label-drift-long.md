# 05 Label 漂移与长音频一致性（纯说话人视角）

> 范围：只看 diarization 的 label 一致性——同一人在长录音里是否被拆成多个 label（split）、多人是否被并成一个 label（merge）、label 是否中途切换/漂移、chunk 切分如何破坏全局身份。不研究 ASR 文本质量。
> 证据分级：**A**=官方对 mini 本体的直接陈述/数字；**B**=官方对 30B 或官方 long-audio recipe 的陈述（对 mini 仅间接参考）；**C**=第三方/issue 报告；**D**=本路推导/算账（假设写明）。查证日期 2026-12-25。

## 结论先行

1. **官方自己承认长会议 label 会漂移**（A）：mini 模型卡明说 “Speaker labels may drift in long meetings”，且推荐长录音切 20 分钟段。也就是说 20 分钟是官方推荐的工作单元，40 分钟只是“能跑完”的上限，不是“label 可靠”的承诺。
2. **31–40 分钟唯一的官方证据很弱**（A）：12 个 31–40 分钟会议，12/12 生成完成、11/12 说话人数与参考一致。没有 DER、没有逐场数据、没说数据集/语言/人数分布。人数对 ≠ 身份对：一次 split + 一次 merge 可以让人数恰好抵消，label 仍全错位。
3. **20 分钟（speech.cpp）不是 context 撑不住，是 recipe 准入上限；40 分钟（vLLM）是 context 预算贴边设计**（D 算账，见下）。对纯说话人而言，真正的风险不是“装不下”，而是单遍自回归生成越长，label 绑定越靠模型记忆、越容易漂移，且一旦截断/早停，尾部说话人整段丢失。
4. **chunk 切分必然重置 label**（A+B）：speech.cpp 每 call 是新 timeline、新一套 label；官方明说手工切分拼接会让 chunk1 的 `speaker_0` 与 chunk2 的 `speaker_0` 不是同一人。没有跨 chunk 声纹对齐（WeSpeaker+PLDA-VBx 一类），长录音的全局 label 就是碎的——这正是官方 long-audio recipe 存在的原因，但该 recipe 是为 30B 写的、实验性、且其历史数字含 test 调参（B）。
5. **纯说话人用法下，单遍长音频与 chunk+拼接是两种不同的失败模式**：单遍 = 漂移/截断风险随长度涨，但身份空间是全局的；chunk = 每段内更稳，但边界处 split/merge、短轮次丢失、身份对齐错误。选哪种必须实测 DER 随时间桶的变化，不能靠官方 11/12 人数对来拍板。

## 证据与数字

### 1. Label 的定义：录音内局部编号，不识别人（A）

- mini 模型卡：每轮含 speaker label、起止秒、文本；“Labels are local to a recording. They do not identify people.”即 `speaker_0/1/…` 只在单次调用内有意义，跨录音、跨 chunk 无身份含义。https://huggingface.co/dots-studio/dots.scribe-mini （2026-12-23 发布，2026-12-24 更新）
- GitHub README：speech.cpp 路径“Each call starts a new timeline and a new set of speaker labels.”——切 chunk = label 空间清零，这是结构性的，不是调参能解决的。https://github.com/studio-dots-ai/dots.scribe （2026-12-25 查证，main）
- speech.cpp 集成 issue：约束解码强制 first-appearance speaker order（按首次出现顺序编号）、speaker 上下界等不变量（C，2026-12-24）。这保证编号“格式合法”，不保证“同一人始终同一号”——漂移发生在语义层，语法约束管不到。https://github.com/nyosegawa/speech.cpp/issues/308

### 2. 20 / 40 分钟上限的真实约束（A + D 算账）

官方口径（A）：speech.cpp 每 call ≤20 分钟（Metal/CPU）；离线 vLLM ≤40 分钟无需额外 flag，但“evaluation at that length is still incomplete”；长录音推荐 20 分钟段。vLLM ≤20 分钟预留 22,000 输出 token，20–40 分钟自动扩 audio cache、输出预算升到 44,000；密集对话或长静音仍可导致重复、早停或截断，发生时重试 20 分钟段。mini context 81,920 token，含音频、TM2S 时间标记、prompt 与输出。出处同上 HF 模型卡与 GitHub README。

算账（D，假设写明）：

- 输入速率：官方 USAGE 给 30B 的估算是约 13 audio token/秒 + TM2S 标记（每 2 秒一个整数锚点）+ prompt；其表格 21 分钟≈18,900、48 分钟≈43,200 输入 token，斜率恰为 15 token/秒；20 分钟 FP8 实测输入 18,022 token，与 15×1200=18,000 吻合（B）。假设 mini 输入速率同为 ~15 token/秒（同 TM2S 机制、prompt 长度相近，未实测 mini 的确切 prompt token 数）。
- 20 分钟：输入 ~18,000 + 输出预留 22,000 = ~40,000，仅占 81,920 的一半。**结论：speech.cpp 的 20 分钟不是 context 墙，是 recipe/准入上限**（speech.cpp issue 亦称 “single-pass 20-minute recipe（1,200 s / 22,000 output tokens）”，C）。
- 40 分钟：输入 ~36,000 + 输出 44,000 = ~80,000，距 81,920 只剩 ~1,920 token 余量。输出预算速率 22,000/1,200 = 18.33 token/秒音频；若输出按此速率随长度线性增长，context 恰在 ~41 分钟耗尽。**40 分钟是贴着 context 设计的上限，几乎没有给异常密集输出的余量。**
- 对纯说话人的含义：输出 token 里文本占大头、label/时间戳是每轮固定开销。密集短轮次（频繁换人、重叠插话）会抬高每秒输出 token 速率；一旦撞上 22k/44k 预算或触发重复/早停，失败形态是**尾部整段缺失**——后半程的说话人轮次直接没了，这对 diarization 是灾难性的（DER 的 miss 部分暴涨），且静默发生时不易察觉。官方建议的解法就是切回 20 分钟段（A）。

### 3. 官方长会议证据复核：12 场 31–40 分钟（A，但很弱）

- 原文（HF 模型卡，2026-12-24 版）：“In a separate test on 12 meetings lasting 31–40 minutes, all 12 generations finished and the speaker count matched the reference in 11 meetings. Practical duration depends on the recording, memory and decoding settings.”
- 复核要点：
  - **只报了完成率（12/12）与人数命中（11/12≈91.7%），没报 DER**。人数命中对 label 漂移几乎不敏感：同一人被拆成两个 label（+1）同时另两人被合并（−1），人数仍对；label 中途互换（swap）人数也对。
  - 没说：数据集、语言、每场人数、重叠程度、用的是 vLLM 还是 Transformers、那 1 场人数错的差了几个。n=12 且无分布，无法外推到任意长录音。
  - 与之对照，mini 的正式 benchmark（六个双语 split，AMI/AliMeeting/AISHELL-4，2,359 clips）DER 6.26%，但其中 long split 约 10 分钟量级（30B 技术报告口径：short ≤60 s、long ~10 min，B；mini 沿用同一套 split，A）。**即 20–40 分钟区间的 DER 官方没有公开数字**，6.26% 不能外推到 40 分钟单遍。
- 技术报告（30B，2026-12-22，arXiv:2612.37240）称单遍外推到 25–30 分钟、12+ 说话人，且 long（~10 min）比 short 的 DER 还略好（6.53%→6.03%），归因于更长声学上下文（B）。注意：这是 30B、且上限只到 ~10 分钟的对比；mini 更小、且 31–40 分钟远超该验证区间，不能借用这个结论说 mini 长音频不漂移。https://arxiv.org/html/2612.37240

### 4. Chunk 切分对 label 的破坏与官方 recipe（B 为主）

官方 long-audio recipe（USAGE.md，2026-12-25 查证 main）是给 30B 服务端写的实验性管线，mini 的 speech.cpp/vLLM 入口并未宣称内置等价拼接（A 层面的缺席）。其结构恰好说明 chunk 破坏 label 的方式与补救成本：

- **切分**：默认 ≤1,200 秒单遍；更长则在目标边界 ±15 秒内找低能量停顿切分，每请求含 overlap 与尾巴仍 ≤1,200 秒；截断时建议 `--chunk-duration-s 300 --chunk-overlap-s 30`。https://github.com/studio-dots-ai/dots.scribe/blob/main/docs/USAGE.md#hour-scale-long-audio
- **身份对齐**：每 chunk 内排除重叠区间，取 5 秒干净单人窗（2.5 秒 stride）抽 WeSpeaker ResNet34-LM 256 维 x-vector，经 PLDA 投影后 AHC（ahc_threshold=0.65）初始化 + VBx（vbx_fa=0.22、vbx_fb=0.8、20 iter）聚类，得到全局 `speaker_0..K-1`。
- **已知脆弱点（官方自述）**：跨 chunk 对齐可能引入人数偏差，尤其短轮次/重叠轮次；solo 语音 <0.5 秒的说话人默认拿不到 embedding，未匹配的局部 ID 保持独立、会**虚增人数**；overlap 轮次配对要求文本匹配且时间 IoU≥80%，措辞变化/切分不同/同时说相同词都可导致漏检或重复；同一全局 ID 出现在重叠里只发 warning 不拆分。限制一节明说 stitching “can split one speaker into several IDs or merge simultaneous voices”。
- **历史数字（B，须打折）**：原作者用 ~10 分钟 chunk 在 100 场（71.2 小时）上调参，含标为 Test 的 split；AMI Test（16 场，12.5–47.8 分钟）DER 9.07%、人数 MAE 0.31；AliMeeting Test（20 场，29.4–34.8 分钟）DER 5.47%、MAE 0.05；AISHELL-4 Test（20 场，36.3–39.6 分钟）DER 5.73%、MAE 0.40；Earnings21（44 通，18.3–95.6 分钟）stitching DER 2.32%、MAE 0.41。官方同时声明：这些是 overlap 处理改版前的历史调参结果，更新后实现的独立 held-out 评估 pending。且全是 30B chunk 输出，**不是 mini**。Issue #1（2026-12-19）是该 recipe 的原始报告。https://github.com/studio-dots-ai/dots.scribe/issues/1
- **未拼接的对照**（同表）：不做 stitching 直接拼 chunk，DER 高达 46.80%–63.05%——量化了“chunk 重置 label 而不对齐”的破坏程度：chunk 内再准，全局身份也是碎的。

### 5. 失败模式旁证（C，均为 30B 时期、mini 发布前）

- Issue #6（2026-12-21）：600 秒 chunk 上贪心解码重复循环（稀疏语音后幻觉填充词并 loop 到 `finish_reason=length`）、时间戳 overshoot +122.7 秒。mini 发布于 12-23，故这不是 mini 的报告；但它说明同族单遍自回归在长 chunk + 稀疏/静音段的失效形态，与官方对 mini 的“长静音可致重复/早停/截断”警告同向。https://github.com/studio-dots-ai/dots.scribe/issues/6
- Issue #8（2026-12-22）：long-audio stitching 后边界附近两人被并成同一 label、同一人边界前后被拆成两个 label——正是 chunk 对齐的 merge/split 典型伤。https://github.com/studio-dots-ai/dots.scribe/issues/8
- mini 自带 AntiRep + XGrammar（vLLM）/ json-antirep（speech.cpp）默认开启（A/C），意在压重复循环；但无公开数据量化它在 20–40 分钟上把漂移/截断压到什么程度。

## 与五问的关系（纯说话人改向后）

cat哥 已纠正范围：只测纯说话人，ASR 不关心。本路对五问的贡献收敛为三点：

- **准确率（分离口径）**：官方 DER 6.26% 只覆盖 ≤~10 分钟量级的 split；20 分钟段是官方推荐工作单元，31–40 分钟只有 11/12 人数命中的弱证据、无 DER。长录音分离准确率目前是**未证**状态，必须自测。
- **是否纯说话人**：label 是录音内局部编号、不识别人；单遍内靠模型记忆维持身份（会漂移），chunk 间靠外部声纹聚类对齐（实验性、30B recipe）。没有“关掉文本只出说话人”的官方模式证据（本路未查到；文本生成仍是输出主体，截断风险也由文本长度驱动）。
- **本沙箱 RTF 的长音频含义**：本路不跑模型、不报 RTF；仅指出长度选择与成本/风险的耦合——40 分钟单遍是全有全无（截断则尾部全丢、重跑整段），20 分钟或更短 chunk 可单段重试，但要付跨段对齐的工程与误差成本。RTF 数字以实测路为准。

## 建议的实测设计（供实测路，非本路执行）

1. 同一长录音（≥40 分钟、已知参考 DER）跑三种切法：40 分钟单遍（若路径允许）、2×20 分钟、4×10 分钟（后两者带/不带声纹对齐各一版），比较全局 DER 与人数 MAE。
2. **按时间桶报 DER**（0–10/10–20/20–30/30–40 分钟）：漂移的特征是后桶 confusion 涨；只报全程 DER 会把漂移平均掉。
3. **分开报 split / merge / swap**：用全局最优映射算 confusion，再用每桶独立最优映射算一遍，两者差值即“label 中途漂移/互换”的量；人数对但桶映射不一致 = 漂移实锤。
4. 专测**长间隔后重现**的说话人（消失 10+ 分钟再开口）与**短插话者**（solo 总量 <0.5 秒量级）：前者考单遍记忆，后者考 chunk 对齐的 embedding 缺失虚增。
5. 记录每段 `finish_reason` 与输出 token 数，验证密集段是否逼近 22k/44k 预算、截断是否静默。

## 未核实项

- mini 在 20 分钟、31–40 分钟单遍的 DER / split-merge 率：官方未公开，本路未跑模型，无数字。
- 12 场长会议的来源、语言、人数分布、所用后端、错的那场差几人：官方未披露。
- mini 的确切 prompt token 数与输入 token/秒：算账借用了 30B 的 15 token/秒斜率（B→D），mini 侧未实测；结论对 ±10% 速率变化不敏感（40 分钟仍贴边、20 分钟仍宽裕）。
- speech.cpp 的 20 分钟上限是硬拒绝还是可改参数放宽、放宽后 label 质量如何：issue 只称 recipe，未见放宽实验。
- 官方 long-audio recipe 能否直接套 mini 的 chunk 输出（接口/参数是否适配 mini 的轮次分布）：文档以 30B 服务端为对象，未见 mini 适配声明。
- AntiRep 在长音频上对漂移/截断的实际抑制效果：无公开量化。
- GGUF 量化（Q8_0/F16）对 label 一致性的影响：官方 benchmark 是 vLLM BF16 口径，量化版长音频分离质量未见数据。
