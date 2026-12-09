#ifndef EMBEDDED_GYM_H
#define EMBEDDED_GYM_H

#include <stdint.h>

enum { GYM_TAPS = 64, GYM_BLOCK = 256 };
enum { FIR = 1, MAGNITUDE = 2, ABOVE = 3 };

typedef struct {
    /* Oldest to newest history followed by this frame's samples. */
    int16_t window[GYM_TAPS - 1 + GYM_BLOCK];
    int16_t coeff[GYM_TAPS];
} Signal;

typedef struct {
    int32_t filtered[GYM_BLOCK];
    uint8_t event[GYM_BLOCK];
} Output;

int32_t dot64(const int16_t *x, const int16_t *coeff);
void fir_block(const Signal *s, unsigned n, int32_t *filtered);
void evaluate(const uint8_t *ops, unsigned count, const Signal *s,
              unsigned n, int32_t threshold, Output *out);

#endif
