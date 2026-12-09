#include <stdio.h>

int main(void) {
    int channels, frames, budget;
    if (scanf("%d%d%d", &channels, &frames, &budget) != 3) return 1;
    int debt[64] = {0};
    for (int frame = 0; frame < frames; ++frame) {
        int level[64], granted[64] = {0}, spare = budget;
        for (int i = 0; i < channels; ++i) {
            int target;
            if (scanf("%d", &target) != 1) return 1;
            level[i] = target / 256;
            spare -= level[i];
            debt[i] += target % 256;
            if (debt[i] > 1023) debt[i] = 1023;
        }
        while (spare > 0) {
            int best = -1;
            for (int step = 0; step < channels; ++step) {
                int i = (frame + step) % channels;
                if (!granted[i] && level[i] < 255 && debt[i] >= 256
                    && (best < 0 || debt[i] > debt[best])) best = i;
            }
            if (best < 0) break;
            --spare;
            granted[best] = 1;
            debt[best] -= 256;
            ++level[best];
        }
        for (int i = 0; i < channels; ++i) printf("%s%d", i ? " " : "", level[i]);
        putchar('\n');
    }
    printf("carry");
    for (int i = 0; i < channels; ++i) printf(" %d", debt[i]);
    putchar('\n');
    return 0;
}
