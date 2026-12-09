#include <stdio.h>
#include <stdlib.h>
#include "gym.h"

int main(void) {
    const uint8_t signed_ops[] = {FIR, ABOVE};
    const uint8_t magnitude_ops[] = {FIR, MAGNITUDE, ABOVE};
    Signal signal = {0};
    Output out;

    signal.coeff[62] = -1;
    signal.coeff[63] = 2;
    signal.window[63] = 2;
    evaluate(signed_ops, 2, &signal, 1, 4, &out);
    if (out.filtered[0] != 4 || out.event[0] != 0) return EXIT_FAILURE;

    signal.window[62] = 2;
    signal.window[63] = -3;
    evaluate(magnitude_ops, 3, &signal, 1, 4, &out);
    if (out.filtered[0] != -8 || out.event[0] != 1) return EXIT_FAILURE;

    puts("FIR smoke test passed");
    return EXIT_SUCCESS;
}
