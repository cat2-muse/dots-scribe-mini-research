# 12 · Transformers / vLLM 说话人相关生成参数（dots.scribe-mini）

> 范围（2026-12-25 纠正后）：只看纯说话人（diarization）部署相关的生成参数、段落结构约束与 CPU 内存量级；ASR 精度差异不展开。本路未运行推理、未下载权重。
> 证据分级：**A**=官方模型卡 / 官方仓库文档原文；**B**=社区实现/issue（非官方口径）；**C**=本路基于 A/B 的推理（未实测）。日期为来源发布/更新日，查阅日 2026-12-25。

## 结论先行

1. **两条官方路径都没有「纯说话人」开关**【A】：Transformers 与离线 vLLM 入口都固定生成 `{speaker_count, segments[{speaker, start_s, end_s, text}]}`，文本与说话人段在同一次自回归生成里产出；事后丢弃 `text` 不能省生成成本，也没有只出段落的参数。
2. **XGrammar + AntiRep 是两条路径的默认件、且无文档化的关闭开关**【A】：官方只说「默认启用、无需额外 flag」。XGrammar 管 JSON 结构（段落字段完整性/可解析性），AntiRep 管重复——官方明确其作用域包含「duplicate segments（重复段）」，即直接保护说话人段不被重复段刷屏、吃光输出预算。
3. **关掉任何一个都属于改代码的未测配置**【C，基于 A】：关 XGrammar 的风险是 JSON 不闭合/字段缺失导致整段说话人结果不可解析；关 AntiRep 的风险是文本环/重复段循环消耗 22,000 token 输出预算后截断（Transformers 路径截断直接抛错），后半段说话人段整段丢失。官方未提供关/开的消融数据。
4. **纯说话人用 Transformers CPU 路径在本沙箱内存上不成立**【A+算术】：CPU 强制 FP32，2.35B 参数权重 alone 约 9.4 GB（≈8.75 GiB），已超沙箱 7.8 GiB 总内存约 0.95 GiB，还未计加载、KV cache、音频特征与解码内存。vLLM 路径则要求 BF16 NVIDIA GPU，沙箱无 GPU，同样不可用——纯说话人实测只能走其他路径（如 speech.cpp GGUF，非本路范围）。
5. **说话人相关可调参数几乎为零**【A】：官方文档中没有 `speaker_count` 输入、最大说话人数、label 约束等参数；能动的只有输出 token 预算（vLLM 的 `--max-new-tokens`）与切段长度（推荐 20 分钟）。label 仅在单条录音内有效、长会议可能漂移，官方明示。

## 证据与数字

### 两条路径的生成参数对照

| 项 | Transformers（`dots.scribe-mini` CLI / `dots_scribe.mini.transcribe`） | 离线 vLLM（`python -m dots_scribe.mini_vllm`） |
|---|---|---|
| 环境【A】 | Python 3.12 独立 venv，`dots.scribe[mini]`，HF 示例钉 commit `eece12870cecc3bc68911c2dde66edd39a48ae8c` | Python 3.12 独立 venv，`dots.scribe[mini-vllm]`（vLLM 0.35.0），同 commit |
| 设备/精度【A】 | `--device cpu` 用 **FP32**；`--device cuda` 需 BF16 NVIDIA GPU | BF16-capable NVIDIA GPU（无 CPU 选项） |
| 解码【A】 | greedy + compact JSON grammar + AntiRep（作用域：text loops 与 duplicate segments） | one greedy sequence + XGrammar + AntiRep；需 `VLLM_WORKER_MULTIPROC_METHOD=spawn`、专用进程 |
| 上下文【A】 | 81,920 token，prompt+音频+2 秒 TM2S 标记+输出共享 | 同左 |
| 输出预算【A】 | 默认 22,000 token；超上下文/内存需缩短输入；**截断生成抛错** | ≤20 分钟 22,000；20–40 分钟自动扩 audio cache（`max_num_batched_tokens=40960`）并升至 44,000；可 `--max-new-tokens` 覆盖、`--model` 指定权重 |
| 段长建议【A】 | Start with a short clip；实际时长取决于内存与解码设置 | 推荐 20 分钟切段；40 分钟评估未完，密集对话/长静默仍可重复、早停、截断 |
| 输出结构【A】 | `speaker_count` + `segments[]`，每段 `speaker/start_s/end_s/text`；Python 函数每次调用重新加载模型 | 同左 |
| 说话人参数【A】 | 无 speaker_count 输入/人数上限参数见于文档；label 录音内局部、不标识真人、长会议可漂移 | 同左 |

来源【A】：HF 模型卡 https://huggingface.co/dots-studio/dots.scribe-mini （2026-12-23 发布 mini、2026-12-24 更新）；官方仓库 https://github.com/studio-dots-ai/dots.scribe 及 `docs/MINI.md`（https://github.com/studio-dots-ai/dots.scribe/blob/main/docs/MINI.md ，查阅 2026-12-25）。

### XGrammar / AntiRep 对段落结构的作用

- **XGrammar**【A】：官方表述为「XGrammar for JSON structure」；HF Space 的 vendored 说明称 compact-JSON grammar 使输出「strictly parseable」【B：https://huggingface.co/spaces/hugging-apps/dots-scribe-mini ，2026-12-23】。对纯说话人的意义【C】：它约束的是结构合法性（字段齐全、JSON 闭合），不保证 speaker 归属正确、时间戳单调或人数与 `speaker_count` 一致——这些语义不变量官方文档未宣称由 grammar 强制。
  - 对照【B】：社区 speech.cpp 集成（2026-12-24，https://github.com/nyosegawa/speech.cpp/issues/308 ）的 `json-antirep` 额外强制 speaker bounds、首次出现顺序、`0 <= start_s < end_s <= audio_seconds` 等语义不变量，并支持 `speaker_count` 上限前缀。**这是 C++ 社区实现的能力，不能记到官方 Transformers/vLLM 头上**；恰说明官方两路在文档层面没有这些保证。
- **AntiRep**【A】：`docs/MINI.md` 明示「repetition control scoped to text loops and duplicate segments」。对纯说话人的意义【C】：重复段抑制直接防止同一 speaker 段被复制刷屏——否则 DER 会被假段污染、且 22,000 token 预算被吃光导致尾部真段截断。反向风险【C，未核实】：真实会议中合法的重复短回应（如多人连说「对」）是否会被误抑制，官方无说明、无消融。
- **开着也非保险**【A】：官方明示密集对话/长静默下仍可出现 repetition、early stopping、truncation，建议切 20 分钟段重试。长会议 label 漂移亦明示。31–40 分钟 12 场测试中 speaker count 与参考一致 11/12【A，HF 模型卡；该测试的路径归属在 MINI.md 中记为 BF16+XGrammar+AntiRep 评估】。

### 关掉后的段落格式风险（无官方消融，以下为分级推理）

- 官方未提供 `--no-xgrammar` / `--no-antirep` 之类开关【A：文档只说默认启用、无需 flag】；关闭需改源码，属未测配置。
- 关 XGrammar【C】：greedy 自由生成 JSON，长输出（万 token 级）下括号/引号/字段名漂移概率随长度累积；一旦不闭合，整条录音的说话人段全部不可解析——纯说话人场景下这是全有全无失败，比单段错误严重。
- 关 AntiRep【C+B】：文本环与重复段失去抑制。机制旁证【B】：官方仓库 issue #6（2026-12-21，https://github.com/studio-dots-ai/dots.scribe/issues/6 ）记录 30B 长音频 greedy（temperature=0）出现重复环直至 `finish_reason=length`、甚至 383 个连续重复段——**注意这是 30B 长音频 recipe、非 mini、非 AntiRep 关闭消融**，只能说明该模型族 greedy 重复环是真实失效模式，不能量化 mini 关 AntiRep 的后果。
- 两者都关【C】：重复环 + 无结构约束叠加，最可能结局是输出预算耗尽后截断，Transformers 路径抛错、无部分结果可用。

### CPU 路径内存量级（纯说话人部署算账）

- 参数量【A】：约 2.35B（含音频编码器），BF16 权重 4.70 GB。算术核对：2.35×10⁹ × 2 B = 4.70 GB ✓；FP32 为 2.35×10⁹ × 4 B = **9.40 GB ≈ 8.75 GiB**，与官方「CPU inference uses FP32. Allow about 9.4 GB for the weights alone, plus memory for loading and decoding」【A】一致；MINI.md 另加 audio features。
- 沙箱对照：总内存 7.8 GiB（≈8.38 GB）。**仅 FP32 权重就超总内存约 0.95 GiB**，遑论加载瞬时副本、KV cache（81,920 上下文、22,000 输出预算）、音频特征、PyTorch/Transformers/XGrammar 运行时。结论：Transformers `--device cpu` 在本沙箱必然 OOM/swap 抖动，不构成纯说话人部署选项；官方亦提示「Start with a short clip」暗示其定位是能跑通而非生产 CPU 路径【C】。
- 为何不能留在 BF16 省一半【A+C】：官方 CPU 路径明确用 FP32，未提供 dtype 参数文档；Zen5 虽有 BF16 指令，PyTorch CPU BF16 算子覆盖与速度官方未宣称——改 dtype 属未测魔改，且即便 BF16 权重 4.38 GiB 装得下，KV/激活/运行时余量与速度均无官方数字，本路不编造。
- vLLM 路径【A】：BF16 权重 4.70 GB + KV cache 须装入 GPU 显存预算，但要求 NVIDIA GPU，沙箱无卡，直接排除。

## 与五问的关系（纠正后以纯说话人为主）

- **纯说话人**：本路核心结论——官方 TF/vLLM 两路无纯说话人模式、无说话人参数可调，XGrammar+AntiRep 是段落结构完整性的默认防线且不可（经文档）关闭；CPU 内存量级判定 TF-CPU 在沙箱不可行。
- **准确率**：不展开（范围纠正）；仅记录官方分数口径为 vLLM BF16+XGrammar+AntiRep，TF 本地结果「may differ」【A】——即换路径/关约束后官方 DER 数字不再适用。
- **本沙箱 RTF**：两路均不可运行（内存/GPU），无 RTF 可报，禁止外推。
- **语言数 / 混合语言**：非本路范围，未查。

## 未核实项

1. `[mini]` extra 的精确依赖版本（transformers/torch/xgrammar 钉版）：README/MINI.md/HF 模型卡均未列出，需读仓库 `pyproject.toml` 原文核实（本路未取到）。
2. AntiRep 的具体算法与阈值（n-gram 窗口、重复段判定、是否误伤合法重复短段）：官方文档未披露。
3. XGrammar grammar 的确切约束范围（是否约束 speaker 取值域、时间戳格式/单调性、speaker_count 与段内 label 一致性）：官方文档未披露；社区 speech.cpp 的语义不变量不可平移。
4. 关 XGrammar/AntiRep 的真实失败率：无官方消融；issue #6 为 30B 旁证，非 mini 数据。
5. TF-CPU 加载峰值内存的实测值（BF16 safetensors 转 FP32 的瞬时双份占用）：官方只给「9.4 GB + loading/decoding」，无峰值数字；本路未下载权重实测。
6. 是否存在未文档化的环境变量/参数可关约束或设 speaker 上限：文档层面无，需读源码确认。
