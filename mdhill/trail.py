"""Check the one-round characteristic with 22 active S-boxes (manuscript Section 5.4, Table 5).

Verifies that every difference propagates through the tier matrices as stated,
that each S-box transition has a nonzero difference distribution table entry,
and that 22 S-boxes are active. Run:  python -m mdhill.trail
"""
import math
from functools import reduce

from .primitives import SBOX, gf_mul
from .reference import matrices

S1 = ([0x9E], [0x68])
S2 = ([0x1A, 0x4F, 0xE5, 0x7D], [0xC1, 0xE7, 0xBA, 0x9C])
S3 = ([0x4C, 0xF0, 0x51, 0xED, 0x7E, 0xAD, 0x12, 0xC1], [0xD8, 0x18, 0x18, 0x41, 0x61, 0xF6, 0xAF, 0x1B])
S4_IN = [0x00, 0x53, 0x00, 0xF0, 0x3E, 0x00, 0x00, 0xD0, 0x00, 0xD3, 0x00, 0xED, 0x00, 0xD4, 0xF6, 0x19]


def ddt_entry(a, b):
    return sum(1 for x in range(256) if SBOX[x] ^ SBOX[x ^ a] == b)


def apply(n, inputs):
    """First block of M_n applied to inputs padded with zeros."""
    forward = matrices(n)[0]
    x = list(inputs) + [0] * (n - len(inputs))
    return [reduce(lambda p, q: p ^ q, (gf_mul(forward[i][j], x[j]) for j in range(n)), 0) for i in range(n)]


def main():
    assert apply(4, S1[1]) == S2[0], "M4 step"
    assert apply(8, S2[1]) == S3[0], "M8 step"
    assert apply(16, S3[1]) == S4_IN, "M16 step"
    entries = [ddt_entry(a, b) for a, b in zip(S1[0] + S2[0] + S3[0], S1[1] + S2[1] + S3[1])]
    assert all(entries), "infeasible S-box transition"
    best_s4 = [max(ddt_entry(a, b) for b in range(1, 256)) for a in S4_IN if a]
    active = len(entries) + len(best_s4)
    weight = sum(-math.log2(e / 256) for e in entries + best_s4)
    assert active == 22 and round(weight) == 138
    print(f"one-round characteristic: {active} active S-boxes, probability 2^-{weight:.0f} (bound allows at most 2^-132)")


if __name__ == "__main__":
    main()
