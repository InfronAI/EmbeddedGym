# Decode and resynchronize framed UART telemetry

Implement a bounded binary frame decoder that resynchronizes after corrupt input.

Edit `/app/submission.c`. The executable reads one request from stdin and writes only the result to stdout. Use the standard library. The verifier runs offline on additional inputs.

Input contains whitespace-separated hexadecimal byte tokens, with no 0x prefix. A 7e delimiter starts a frame and closes any previous frame. The same delimiter may be shared by adjacent frames. Ignore preamble bytes before the first delimiter. An empty interval between delimiters is idle. A nonempty interval at EOF without a closing delimiter is malformed.

Inside a frame, 7d 5e decodes to 7e and 7d 5d decodes to 7d. All other escape sequences are invalid. A delimiter always closes the frame, including immediately after a dangling escape. Decoded bytes must be exactly length (0..32), length payload bytes, then CRC-8. CRC starts at zero, uses polynomial 07, processes length then payload, MSB first, with no reflection or final XOR. Resynchronize at each delimiter after an invalid frame.

Print valid payloads as lowercase contiguous hex on separate lines, or a single hyphen for a valid empty payload. After EOF print bad followed by the number of malformed frames. The stream can contain up to 100,000 wire bytes. Use bounded per-frame storage.

## Public example

```text
17 48 7e 02 7d 5d 7d 5e e0 7e 02 05 7e 00 00 7e
```

### Expected stdout

```text
7d7e
-
bad 1
```

```sh
gcc -std=c11 -O2 -Wall -Wextra -Werror submission.c -o submission
./submission < example.txt
```
