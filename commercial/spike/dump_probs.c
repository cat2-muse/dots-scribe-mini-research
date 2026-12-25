/* Nemotron-3-Diarization 接入 spike: 逐帧概率导出 + 段表 (NeMo-Speech.cpp C ABI)
 * 用法:
 *   dump_probs MODEL PRESET SR RAW_F32 PROBS_BIN SEGS_JSON [onset offset pad_on pad_off min_gap min_dur]
 *   dump_probs --resident MODEL PRESET SR LISTFILE   (LISTFILE 每行: raw_f32 probs_bin segs_json)
 * 计时打到 stderr: create_s / per-file infer_s (push+finish+probs+segs)。
 * 段表 cfg 全 0 = 库默认; 概率为 frame-major float32, 帧率见 segs_json 元数据。
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "nemo_speech/diar.h"

static double now_s(void) {
    struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + ts.tv_nsec / 1e9;
}
static void die(const char *what, nemo_speech_asr_status st) {
    fprintf(stderr, "FAIL %s status=%d err=%s\n", what, (int)st,
            nemo_speech_asr_last_error() ? nemo_speech_asr_last_error() : "?");
    exit(1);
}

static int run_one(nemo_speech_diar_model *model, int sr, const char *raw_path,
                   const char *probs_path, const char *segs_path,
                   const nemo_speech_diar_segmentation_config *cfg) {
    FILE *f = fopen(raw_path, "rb");
    if (!f) { perror(raw_path); return 1; }
    fseek(f, 0, SEEK_END); long bytes = ftell(f); fseek(f, 0, SEEK_SET);
    size_t n = bytes / sizeof(float);
    float *audio = malloc(bytes ? bytes : 4);
    if (fread(audio, 1, bytes, f) != (size_t)bytes) { fclose(f); return 1; }
    fclose(f);

    double t0 = now_s();
    nemo_speech_diar_stream *stream = NULL;
    nemo_speech_asr_status st = nemo_speech_diar_stream_open(model, &stream);
    if (st) die("stream_open", st);
    /* 分块 push 模拟 Serverless 整文件到达后切块喂入 */
    size_t chunk = (size_t)sr * 10, off = 0;
    while (off < n) {
        size_t m = n - off < chunk ? n - off : chunk;
        st = nemo_speech_diar_stream_push_f32(stream, audio + off, m, sr);
        if (st) die("push", st);
        off += m;
    }
    st = nemo_speech_diar_stream_finish(stream);
    if (st) die("finish", st);
    double t_infer = now_s() - t0;

    int64_t frames = nemo_speech_diar_frame_count(stream);
    int64_t start = nemo_speech_diar_frame_probs_start(stream);
    int32_t nspk = nemo_speech_diar_num_speakers(model);
    double spf = nemo_speech_diar_seconds_per_frame(model);
    size_t cap = (size_t)(frames - start) * (size_t)nspk;
    float *probs = malloc(cap * sizeof(float) + 4);
    st = nemo_speech_diar_frame_probs(stream, probs, cap);
    if (st) die("frame_probs", st);
    if (probs_path && strcmp(probs_path, "-")) {
        FILE *pf = fopen(probs_path, "wb");
        fwrite(probs, sizeof(float), cap, pf); fclose(pf);
    }

    size_t count = 0;
    st = nemo_speech_diar_segments(stream, cfg, NULL, 0, &count);
    if (st) die("segments(count)", st);
    nemo_speech_diar_segment *segs = malloc(count * sizeof(*segs) + 8);
    st = nemo_speech_diar_segments(stream, cfg, segs, count, &count);
    if (st) die("segments", st);

    if (segs_path && strcmp(segs_path, "-")) {
        FILE *sf = fopen(segs_path, "w");
        fprintf(sf, "{\"frames\":%lld,\"probs_start\":%lld,\"num_speakers\":%d,"
                    "\"seconds_per_frame\":%.6f,\"audio_s\":%.3f,\"infer_s\":%.3f,"
                    "\"segments\":[",
                (long long)frames, (long long)start, nspk, spf,
                (double)n / sr, t_infer);
        for (size_t i = 0; i < count; i++)
            fprintf(sf, "%s{\"start\":%.3f,\"end\":%.3f,\"speaker\":\"%d\"}",
                    i ? "," : "", segs[i].start_time, segs[i].end_time, segs[i].speaker);
        fprintf(sf, "]}\n"); fclose(sf);
    }
    fprintf(stderr, "infer_s=%.3f audio_s=%.1f frames=%lld segs=%zu\n",
            t_infer, (double)n / sr, (long long)frames, count);
    free(segs); free(probs); free(audio);
    nemo_speech_diar_stream_close(stream);
    return 0;
}

int main(int argc, char **argv) {
    int resident = argc > 1 && !strcmp(argv[1], "--resident");
    int base = resident ? 2 : 1;
    if (argc < base + 3) { fprintf(stderr, "usage\n"); return 2; }
    const char *model_path = argv[base];
    const char *preset = argv[base + 1];
    int sr = atoi(argv[base + 2]);

    nemo_speech_diar_model_config mcfg;
    memset(&mcfg, 0, sizeof(mcfg));
    mcfg.size = sizeof(mcfg);
    mcfg.model_path = model_path;
    mcfg.gpu = -1;
    mcfg.preset = preset;
    double t0 = now_s();
    nemo_speech_diar_model *model = NULL;
    nemo_speech_asr_status st = nemo_speech_diar_create(&mcfg, &model);
    if (st) die("create", st);
    fprintf(stderr, "create_s=%.3f num_speakers=%d spf=%.4f\n", now_s() - t0,
            nemo_speech_diar_num_speakers(model),
            nemo_speech_diar_seconds_per_frame(model));

    int rc = 0;
    if (resident) {
        FILE *lf = fopen(argv[base + 3], "r");
        if (!lf) { perror(argv[base + 3]); return 1; }
        char raw[1024], probs[1024], segs[1024];
        while (fscanf(lf, "%1023s %1023s %1023s", raw, probs, segs) == 3)
            rc |= run_one(model, sr, raw, probs, segs, NULL);
        fclose(lf);
    } else {
        nemo_speech_diar_segmentation_config cfg;
        memset(&cfg, 0, sizeof(cfg));
        cfg.size = sizeof(cfg);
        if (argc >= base + 10) {
            cfg.onset = atof(argv[base + 6]);
            cfg.offset = atof(argv[base + 7]);
            cfg.pad_onset_sec = atof(argv[base + 8]);
            cfg.pad_offset_sec = atof(argv[base + 9]);
            if (argc >= base + 12) {
                cfg.min_gap_sec = atof(argv[base + 10]);
                cfg.min_duration_sec = atof(argv[base + 11]);
            }
        }
        rc = run_one(model, sr, argv[base + 3], argv[base + 4], argv[base + 5],
                     argc >= base + 10 ? &cfg : NULL);
    }
    nemo_speech_diar_destroy(model);
    return rc;
}
