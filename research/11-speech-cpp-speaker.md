# 11 · speech.cpp GGUF 说话人输出完整性（nemoramo `dots-scribe-mini-tm2s` 分支）

> 范围（cat哥纠正后）：只看纯说话人维度——`speaker/start/end` 输出是否完整、量化档体积、转换链路、CPU 支持、已知限制/issue，命令级细节喂 18 号实测。转写质量不研究。
> 证据分级：**A**=官方仓库/模型页/分支代码与文档原文；**B**=分支作者在 issue 中的自述验证（未经上游合并/第三方复核）；**C**=本文推算/推断，须实测证伪。查证日期均为 2026-12-25。本文未运行推理、未下载大权重；分支代码为只读文本核查。

## 结论先行

1. **说话人输出结构完整、可直接喂 DER 评分**（A）：`speech asr --speakers --timestamps --format json` 输出原生 `segments[]`，每段含整数 `speaker`（0 起、按首次出现顺序编号）、`start`/`end`（秒）、`text`；重叠语音保留为时间重叠的独立段，不会被裁剪合并。18 号只需把 `segments` 转 RTTM 即可算 DER，无需解析模型原始 JSON——运行时已代为解析并做语义校验。
2. **没有“纯说话人模式”**（A）：该模型只能走 `speech asr`（`speech diarize` 是另一个 Nemotron 模型），解码必然生成含文本的完整 TM2S JSON，`text` 无法关闭。测纯说话人 = 跑完整转写后丢弃 `text`；RTF 测到的是“说话人+文本”总成本，这一点汇报时必须明说。唯一例外 `--speaker-count 0` 直接返回空（那是关掉一切，不是纯说话人）。
3. **量化只验证了 Q8_0（2.33 GiB）与 F16（4.38 GiB）两档**（A/B）：官方文档与分支作者都只承诺这两档。`speech quantize` 工具本身支持 `q6_k/q5_k/q4_k`、布局代码也允许这些类型存矩阵（含解绑的 `dec.output`），所以 Q4_K 大概率能转出来（C，估 ~1.2–1.4 GiB），但说话人精度零验证——只能作为 18 号的探索项，不能当基线。
4. **没有现成 GGUF 可下载，必须自转换**（A）：HF 仓库只有 BF16（4.70 GB），GGUF 需走「下 BF16 → `convert_tm2s.py` 转 F32 GGUF（估 ~9.4 GB）→ `speech quantize`」三步，转换期磁盘峰值估 ≥17 GB（C，未含 uv/torch 环境）。分支尚未合并上游 main、模型不在 speech.cpp 目录里（无 `speech pull` 名字），上游 issue #308 仍 open（B，2026-12-24 提出）。
5. **CPU 路径是官方支持路径、沙箱可跑**（A）：Linux x86-64 默认构建即 CPU 后端，`--device cpu --threads N`；作者称 CPU 与 Metal 上都做过 teacher-forced 参考校验（B）。单次上限 1200 s/22000 输出 token，超限在解码前直接拒绝；截断或语义校验失败时整段 `segments` 被丢弃、只回文本+`untimed`——这是纯说话人评分最需要盯的失败模式（A，代码实证）。

## 证据与数字

### 1. 分支成熟度与出处

- 官方背书（A）：studio-dots-ai/dots.scribe 于 2026-12-24 在 README 与 `docs/MINI.md` 宣布 speech.cpp 集成，指向 nemoramo 的 `dots-scribe-mini-tm2s` 分支，称 Metal/CPU 本地跑、单次至多 20 分钟、带说话人标签与段级时间戳。来源：https://github.com/studio-dots-ai/dots.scribe （2026-12-24 更新，2026-12-25 查证）。
- 未合并（B）：分支作者 nemoramo 于 2026-12-24T06:37Z 在上游 nyosegawa/speech.cpp 开 issue #308 请求支持，说明因该仓 PR 仅限 collaborator，故以「基于 main `d3eba60`、ggml 子模块未改、单 commit 参考实现」形式推送分支，请维护者 review/自取；查证时 issue 为 open。来源：https://github.com/nyosegawa/speech.cpp/issues/308 。分支：https://github.com/nemoramo/speech.cpp/tree/dots-scribe-mini-tm2s ，官方文档钉住 commit `a25de98e03b7a4e26e3b46c58c22d773dc350401`（A，MINI.md 原文）。
- 作者自述验证（B，issue #308）：macOS Metal Release 构建通过；`tm2s-constraint-check`、`tm2s-check --mini-20min`、FP32 teacher-forced 参考校验在 CPU 与 Metal GPU 上 F16/Q8_0 均 8/8 top-1 一致；`checks/smoke/tm2s_smoke.py` 覆盖 CLI/worker/HTTP；英/普多说话人会议片段 F16 与 Q8_0 均跑过。注意：这是作者自述，无 CI 徽章/第三方复现背书，证据等级 B。
- 一个版本小刺（A，代码核查）：转换脚本写入 GGUF 元数据 `speech.requires = "0.21.0"`，而分支 `VERSION` 文件为 `0.20.0`。是否被加载器强制拦截未核实；18 号第一步先 `speech info` 验证，别等推理时才发现。

### 2. 说话人输出完整性（核心）

模型原始输出是 TM2S JSON `{speaker_count, segments[{speaker:"speaker_0",start_s,end_s,text}]}`；分支运行时用内置约束解码（默认 `json-antirep`）强制该结构，再解析为 speech.cpp 原生结果（A，分支 `docs/models/qwen3-asr.md`、`docs/adr/...tm2s...md`、引擎代码核查）：

| 维度 | 行为 | 等级 |
|---|---|---|
| 字段 | CLI JSON 每文件一对象：`text`、`stop`，加 `--timestamps` 给 `segments[{start,end,text}]`+`tokens:[]`，加 `--speakers` 给段内 `speaker` 整数。建议两旗同加 | A |
| 编号 | `speaker` 为 0,1,2…，按首次出现顺序、连续无跳号（校验器强制 first-appearance 顺序）；标签仅在单次调用内有效，无身份识别、无 speaker embedding 输出 | A |
| 时间 | 段级 `start<end`、start 单调不减、`end ≤` 音频真实时长（按重采样前样本数精确校验）；仅段级、无词级时间（HTTP 请求 word 粒度会被拒） | A |
| 重叠 | 允许相邻段时间重叠（只约束 start 顺序，不约束 end），重叠语音以独立段保留——对 DER/overlap 评分是加分项 | A |
| 人数上限提示 | `--speaker-count K`（0–99）把 `{"speaker_count":K,...}` 作为前缀强制注入，语义是上限（实际 distinct 可少于 K）；`K=0` 三种解码模式都直接返回空文本/空段。已知人数时可用它压制虚增说话人，但测“模型自己数人”时不要加 | A |
| 解码模式 | `json-antirep`（默认，结构约束+重复抑制）/ `json`（只约束结构）/ `greedy`（无约束）。纯说话人基线用默认；`greedy` 仅作对照 | A |
| 失败模式 ⚠️ | 生成未闭合 JSON（达 22000 token 上限，退出码 3/`model_limit`）或语义校验失败（speaker 越界、首现顺序乱、start 倒序、end 超时长）时：**已完成段的 speaker/start/end 全部丢弃**，只回拼接文本并置 `untimed`，`segments=[]`。即 DER 评分会整条样本无段可用，必须统计 `untimed` 率 | A（引擎代码） |
| 原始计数丢失 | 模型自报的 `speaker_count` 不透传到 CLI JSON，只能由 `max(speaker)+1` 反推 distinct 数；若模型报数 > 实际出现数，该信息丢失 | A（代码核查） |
| 语言字段 | TM2S 变体不填 `languages`（`language` 选项只校验 en/zh、不引导解码）；CLI JSON 里不要期待语言字段 | A（代码核查） |
| 纯说话人开关 | **无**。选项全集仅 `language/timestamps/speakers/decoding/speaker_count`；无 `prompt`、无 `draft`、无关文本选项。`--speakers` 与 `--vad` 互斥（VAD 切段会让每段重编号） | A |

文本格式备选（A）：`--format text --speakers --timestamps` 每段一行 `FILE<TAB>START<TAB>END<TAB>SPEAKER<TAB>TEXT`（三位小数），可直接脚本转 RTTM；但 JSON 更稳（含 `stop`/`untimed` 信号），推荐 JSON 为主。

### 3. 量化档与体积

| 档 | 体积 | 状态 |
|---|---|---|
| BF16 源权重（HF） | 4.70 GB（`model.safetensors` 4,698,521,600 B，约 2.35B 参数含音频编码器） | A，https://huggingface.co/dots-studio/dots.scribe-mini |
| F32 GGUF（转换中间产物） | 估 ~9.4 GB（2.35B×4 B，未含词表元数据） | C 推算，官方未给数字 |
| **F16 GGUF** | **4.38 GiB** | A，官方 MINI.md + 分支文档一致 |
| **Q8_0 GGUF** | **2.33 GiB** | A，同上；官方推荐档 |
| Q6_K / Q5_K / Q4_K | 未公布；按同仓 qwen3-asr-1.7b 目录档位比例（Q8_0 2.18 GB→Q4_K 1.16 GB，约 0.53×）粗估 Q4_K ~1.2–1.4 GiB | C 推算 |

- 工具能力（A，分支 `docs/cli.md`）：`speech quantize MODEL OUT --type f16|q8_0|q6_k|q5_k|q4_k|iq4_nl`，输入必须是 F32 GGUF，CPU 上执行，部分张量按家族需要保留更宽类型；布局代码中矩阵存储类型允许 F32/F16/Q8_0/Q6_K/Q5_K/Q4_K，解绑输出头 `dec.output` 与普通线性层同等参与量化。也就是说 Q4_K 在机制上通，但 TM2S 变体从未被作者验证过——说话人段边界对量化噪声的敏感度未知（C）。
- 沙箱内存视角（C）：Q8_0 文件 2.33 GiB，运行时峰值必然高于文件体积（KV cache 随音频时长涨，1200 s 时输入占 18,022/81,920 位置，A）；沙箱 7.8 GiB 内存下 Q8_0 短片段应可跑，长片段峰值须 18 号实测并记录 RSS。F16 4.38 GiB 在沙箱里风险明显更高，不建议作基线。
- 无预量化 GGUF 分发（A）：HF 仓库明示「只提供 BF16，GGUF 不包含」；speech.cpp 目录里也没有该模型名，`speech pull`/按名下载走不通。

### 4. 转换链路（给 18 号的可执行命令）

前置（A，官方 MINI.md）：Git、CMake ≥3.20、C++17 编译器、`hf`（huggingface_hub CLI）、`uv`；转换环境由 `reference/qwen3-asr/pyproject.toml` 锁定 Python ≥3.12,<3.13、torch 2.10.0、transformers 5.18.0、qwen-asr 0.0.6（`uv --frozen` 按 uv.lock 装，体积不小，预留磁盘）。

```bash
# 1) 克隆分支并钉 commit（官方文档原文命令）
git clone --branch dots-scribe-mini-tm2s https://github.com/nemoramo/speech.cpp.git
cd speech.cpp
git checkout --detach a25de98e03b7a4e26e3b46c58c22d773dc350401
git submodule update --init --recursive
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release --target speech-cli -j 4

# 2) 下钉版 BF16 权重 + 钉版 prompt 文件（转换器逐文件验 size+SHA-256，版本对不上直接报错）
hf download dots-studio/dots.scribe-mini --revision 4bff64777bedc9154346bfe188262676272f6906 --local-dir mini-hf
git clone https://github.com/studio-dots-ai/dots.scribe.git dots-scribe
git -C dots-scribe checkout --detach eece12870cecc3bc68911c2dde66edd39a48ae8c

# 3) 转 F32 GGUF（layout 2 / variant=tm2s，prompt 内嵌进 GGUF）
uv run --project reference/qwen3-asr --frozen python reference/qwen3-asr/convert_tm2s.py \
  mini-hf dots-scribe/src/dots_scribe/prompts dots.scribe-mini-F32.gguf

# 4) 量化（基线 Q8_0；F16 可选）
./build/speech quantize dots.scribe-mini-F32.gguf dots.scribe-mini-Q8_0.gguf --type q8_0
# ./build/speech quantize dots.scribe-mini-F32.gguf dots.scribe-mini-F16.gguf --type f16
```

注意（A/C）：①转换器钉死权重 revision 与 prompt 的 SHA-256，拿最新 main 权重/prompt 混搭会被拒——必须照钉版下；②旧版 GGUF 若报缺 `qwen3-asr.variant` 键，按官方说法用此转换器重新生成；③磁盘峰值：BF16 4.7 GB + F32 ~9.4 GB（C）+ Q8_0 2.5 GB + uv 环境，动手前先确认可用空间，量化验证通过后再删 F32 中间产物；④再分发权重须保留 Apache-2.0 LICENSE/ATTRIBUTION 并注明转换（A）。

### 5. CPU / Metal / 其他后端

- CPU（A，分支 `docs/install.md`）：非 macOS 默认构建即 CPU 后端；Linux 要求 x86-64 + AVX2/FMA/F16C（Haswell/Excavator 起）、glibc ≥2.34（Ubuntu 22.04/Debian 12 起）。运行加 `--device cpu`（默认 auto 取首个 GPU、无 GPU 时落 CPU，沙箱建议显式写死），`--threads N` 默认取性能核数——沙箱持续 CPU 上限约 1.5 核，18 号应对比 `--threads 1` 与 `2` 并在报告中注明，RTF 串行单跑、不与其它引擎并发。
- Metal（A/B）：macOS Apple Silicon 默认构建带 Metal，`--device` 不写即用；作者的验证主要在 macOS Metal + CPU 上完成（B）。
- Vulkan（A/C）：`-DGGML_VULKAN=ON` 可构建、Windows/Linux 有发布包，但 TM2S 变体在 Vulkan 上无任何验证记录（C）；CUDA 构建「能编、未校验未发布」（A）。沙箱无 GPU，这两条与实测无关，仅记录完整性。
- 音频输入（A）：WAV（16/24/32-bit PCM 或 float32、任意采样率、多声道取平均、内部重采样到 16 kHz）；其它格式先 `ffmpeg -i in.mp3 out.wav`。stderr 会报加载时间、音频秒数、耗时与 RTFx（音频秒/耗时秒，越大越快），18 号可直接抄录再换算 RTF=1/RTFx。

### 6. 已知限制与 issue 清单

1. **未合并、未进目录**（B）：issue #308 open；无预编译包、无按名下载，只能自克隆分支自转换。分支若被作者 force-push，钉 commit `a25de98` 可复现。
2. **单次 ≤1200 s**（A）：超限解码前拒绝（退出非 0，stderr 含 1200 提示）；切 20 分钟段则每段时间轴与说话人编号清零，跨段同一人无法关联——纯说话人长会议评分须按段算或自做拼接对齐。
3. **22000 输出 token 上限**（A）：密集语音/频繁换人时长音频可能截断→`model_limit`+`untimed`+段全丢（见上表）。官方亦提醒 GGUF 精度未经其 benchmark 测量，14.88% cpWER/cpCER、6.26% DER 是 BF16 vLLM 口径，**不能**当 GGUF Q8_0 的预期值（A，MINI.md 明示）。
4. **段级时间、无词级**（A）；无置信度、无 overlap 概率、无 embedding——纯说话人只能拿到硬段表。
5. **人数上限 99**（A）：`speaker_count` 结构约束 0–99，超 99 人场景直接不适用（会议场景一般够）。
6. **`speech.requires=0.21.0` vs 分支 VERSION 0.20.0**（A，未核实影响）：先 `speech info` 探路。
7. 语言仅 en/zh 元数据校验、不引导（A）；纯说话人评分不受影响，但非中英音频的说话人质量无任何承诺（C）。

### 7. 给 18 号的实测命令清单（说话人向）

```bash
# 探路：元数据/选项/设备（不加载推理）
./build/speech info --json ./dots.scribe-mini-Q8_0.gguf   # 查 token_timestamps=false、options 含 speakers/speaker_count
./build/speech devices

# 基线：纯说话人提取（JSON，段含 speaker/start/end/text，评分时丢 text）
SPEECH_NO_UPDATE_CHECK=1 ./build/speech asr ./dots.scribe-mini-Q8_0.gguf \
  --device cpu --threads 2 --speakers --timestamps --format json meeting.wav > out.jsonl
# 检查：stop=="complete"、无 untimed、segments 非空、0<=start<end<=时长、speaker 首现连续

# 对照组（可选）：已知人数提示 / 解码模式
#   --speaker-count 2        # 上限提示，观察虚增/漏检变化
#   --decoding json          # 去掉 antirep，看段完整性变化
#   --decoding greedy        # 无约束，看结构崩坏率（预期 untimed 上升）

# 探索项（非基线）：Q4_K 是否可转、体积、段完整性
./build/speech quantize dots.scribe-mini-F32.gguf dots.scribe-mini-Q4_K.gguf --type q4_k
ls -lh dots.scribe-mini-*.gguf
```

评分转换（C，方法建议）：`segments` → RTTM 行 `SPEAKER <file> 1 <start> <end-start> <NA> <NA> speaker_<n> <NA> <NA>`，重叠段原样保留；`untimed`/`stop=model_limit` 的样本单独计数、不计入 DER 分母时须在报告中明示口径。

## 与五问的关系（按新范围收窄）

- **是否纯说话人**：输出端是（speaker/start/end 完整、重叠保留、可直接 DER 评分）；计算端不是——无纯说话人模式，必须整段生成含文本 JSON，成本与失败模式（token 上限截断丢段）都由文本生成主导。
- **本沙箱 RTF**：本路未跑模型、无数字；路径已打通到命令级（Q8_0 2.33 GiB + CPU 后端 + `--threads` 可控），RTF 由 18 号串行实测，stderr 自带 RTFx 可抄。
- **准确率**：GGUF 档说话人精度（DER）零官方数字，BF16 的 6.26% DER 不可平移；须 18 号用 Q8_0 实测。转写准确率按新范围不研究。
- **语言数/混合语言**：元数据仅 en/zh 且不引导解码；对纯说话人评分无直接影响，非中英音频质量未承诺。

## 未核实项

1. Q6_K/Q5_K/Q4_K 对 TM2S 变体实际能否量化成功、确切体积、说话人段完整性/DER 变化（机制上允许，零验证）。
2. F32 GGUF 中间产物体积与转换期内存/磁盘峰值（本文 ~9.4 GB 为参数量推算）；uv 环境实际占用。
3. `speech.requires=0.21.0` 与分支 VERSION 0.20.0 不一致是否影响加载。
4. Q8_0 在沙箱（约 1.5 核、7.8 GiB）上的真实 RTF、RSS 峰值（尤其 5–20 分钟长音频 KV 增长）、`untimed` 发生率——全部待 18 号实测。
5. Vulkan 后端 TM2S 可用性（沙箱无关，仅完整性记录）；上游 issue #308 后续是否合并、合并后目录名与预量化包是否存在（2026-12-25 时点为未合并）。
6. 作者自述的 CPU/Metal 校验（8/8 top-1 等）无第三方复现，等级 B；18 号首跑即是对其的独立验证。
