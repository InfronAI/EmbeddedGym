"""FIR test cases and independent integer reference."""

import random
import struct


class Rejected(Exception):
    """Candidate failed a check."""


def workload(profile, seed=0):
    rng = random.Random({"edge": 0x36BC, "mixed": 0xA218D, "dense": 0x912CF}[profile] ^ seed)
    if profile == "edge":
        schedules = (
            (1, 1, 2, 1, 63, 64, 65, 255, 256),
            tuple(range(1, 257)),
            (256, 127, 1, 128, 2, 32, 256),
            (17, 255, 9, 256, 63, 4),
        )
    else:
        # Distinct block-size mixes so each profile exercises a different sample distribution.
        schedules = {
            "mixed": ((256, 1, 63, 127, 255, 2, 64, 256) * 4,) * 2,
            "dense": ((256, 256, 255, 256, 254, 240, 255, 256) * 4,) * 2,
        }[profile]

    request = bytearray(struct.pack("<I", sum(map(len, schedules))))
    frames = []
    for stream, schedule in enumerate(schedules):
        coeff = [rng.randint(-64, 64) for _ in range(64)]
        if profile == "edge":
            coeff = (
                [0] * 62 + [-1, 2],
                coeff,
                [-64] * 64,
                [0] * 64,
            )[stream]
        history = [0] * 63
        for index, n in enumerate(schedule):
            samples = [rng.randint(-2048, 2047) for _ in range(n)]
            if profile != "dense":
                if index % 11 == 0:
                    samples = [0] * n
                elif index % 11 == 1:
                    samples = ([2047, -2048] * n)[:n]
                elif index % 11 == 2:
                    samples = [-2048] * n
            window = history + samples
            ys = [sum(x * w for x, w in zip(window[i:i + 64], coeff)) for i in range(n)]
            magnitude = (stream + index) % 2
            compared = [abs(y) for y in ys] if magnitude else ys
            threshold = (
                max(0, compared[0]) if index % 3 == 0
                else rng.randrange(200000) if index % 3 == 1
                else rng.choice((0, 1, 2**31 - 1))
            )
            events = bytes(value > threshold for value in compared)
            request += struct.pack("<IIi383h", n, magnitude, threshold,
                                   *window, *([0] * (256 - n)), *coeff)
            frames.append((ys, events))
            history = window[-63:]
    return request, frames


def check_output(output, frames):
    sample_count = sum(len(ys) for ys, _ in frames)
    if len(output) != 5 * sample_count:
        raise Rejected(f"expected {5 * sample_count} output bytes, got {len(output)}")

    offset = 0
    for index, (ys, events) in enumerate(frames):
        n = len(ys)
        got = struct.unpack_from(f"<{n}i", output, offset)
        flags = output[offset + 4 * n:offset + 5 * n]
        for i, (actual, expected) in enumerate(zip(zip(got, flags), zip(ys, events))):
            if actual != expected:
                raise Rejected(f"frame {index}, sample {i}: expected {expected}, got {actual}")
        offset += 5 * n
    return sample_count


