#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <valgrind/callgrind.h>
#include "gym.h"

typedef struct {
    uint32_t n;
    uint32_t magnitude;
    int32_t threshold;
    Signal signal;
    Output out;
} Frame;

int main(int argc, char **argv) {
    const int check_library = argc == 2 && strcmp(argv[1], "--check-library") == 0;
    uint32_t count;
    if (fread(&count, sizeof(count), 1, stdin) != 1 || count == 0 || count > 4096)
        return EXIT_FAILURE;
    Frame *frames = calloc(count, sizeof(*frames));
    if (!frames) return EXIT_FAILURE;

    for (uint32_t i = 0; i < count; ++i) {
        Frame *f = &frames[i];
        if (fread(&f->n, sizeof(f->n), 1, stdin) != 1 ||
            fread(&f->magnitude, sizeof(f->magnitude), 1, stdin) != 1 ||
            fread(&f->threshold, sizeof(f->threshold), 1, stdin) != 1 ||
            fread(f->signal.window, sizeof(int16_t), GYM_TAPS - 1 + GYM_BLOCK, stdin)
                != GYM_TAPS - 1 + GYM_BLOCK ||
            fread(f->signal.coeff, sizeof(int16_t), GYM_TAPS, stdin) != GYM_TAPS ||
            f->n == 0 || f->n > GYM_BLOCK || f->magnitude > 1)
            return EXIT_FAILURE;

        /* Detect samples and event bytes the candidate leaves unwritten. */
        memset(&f->out, 0xa5, sizeof(f->out));
    }

    static const uint8_t ops[2][3] = {{FIR, ABOVE}, {FIR, MAGNITUDE, ABOVE}};
    CALLGRIND_START_INSTRUMENTATION;
    for (uint32_t i = 0; i < count; ++i) {
        Frame *f = &frames[i];
        evaluate(ops[f->magnitude], 2 + f->magnitude, &f->signal,
                 f->n, f->threshold, &f->out);
    }
    CALLGRIND_STOP_INSTRUMENTATION;

    for (uint32_t i = 0; i < count; ++i) {
        const Frame *f = &frames[i];
        if (check_library) {
            int32_t filtered[GYM_BLOCK];
            memset(filtered, 0xa5, sizeof(filtered));
            fir_block(&f->signal, f->n, filtered);
            for (unsigned j = 0; j < f->n; ++j) {
                if (filtered[j] != f->out.filtered[j] ||
                    dot64(f->signal.window + j, f->signal.coeff) != f->out.filtered[j]) {
                    fprintf(stderr, "library mismatch at frame %u, sample %u\n", i, j);
                    return EXIT_FAILURE;
                }
            }
        }
        if (fwrite(f->out.filtered, sizeof(int32_t), f->n, stdout) != f->n ||
            fwrite(f->out.event, sizeof(uint8_t), f->n, stdout) != f->n)
            return EXIT_FAILURE;
    }
    free(frames);
    return fflush(stdout) == 0 ? EXIT_SUCCESS : EXIT_FAILURE;
}
