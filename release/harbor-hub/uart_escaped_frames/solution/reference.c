#include <stdio.h>

static unsigned crc8(const unsigned *data, unsigned n) {
    unsigned crc = 0;
    for (unsigned i = 0; i < n; ++i) {
        crc ^= data[i];
        for (unsigned bit = 0; bit < 8; ++bit)
            crc = ((crc << 1) ^ ((crc & 128) ? 7 : 0)) & 255;
    }
    return crc;
}

int main(void) {
    unsigned raw[34], size = 0, bad = 0, byte;
    int active = 0, seen = 0, escaped = 0, invalid = 0;
    while (scanf("%x", &byte) == 1) {
        if (byte == 0x7e) {
            if (active && seen) {
                if (invalid || escaped || size < 2 || size != raw[0] + 2
                    || crc8(raw, size - 1) != raw[size - 1]) {
                    ++bad;
                } else {
                    if (!raw[0]) putchar('-');
                    for (unsigned i = 1; i < size - 1; ++i) printf("%02x", raw[i]);
                    putchar('\n');
                }
            }
            active = 1;
            size = 0;
            seen = escaped = invalid = 0;
            continue;
        }
        if (!active) continue;
        seen = 1;
        if (invalid) continue;
        if (escaped) {
            escaped = 0;
            if (byte == 0x5e || byte == 0x5d) byte ^= 0x20;
            else {
                invalid = 1;
                continue;
            }
        } else if (byte == 0x7d) {
            escaped = 1;
            continue;
        }
        if (size == 34 || (size == 0 && byte > 32)) invalid = 1;
        else raw[size++] = byte;
    }
    if (active && seen) ++bad;
    printf("bad %u\n", bad);
    return 0;
}
