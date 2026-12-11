"""Sampling check of the two-round impossible differential (manuscript Section 5.8, Proposition 4).

Forward: a one-byte difference at the input of round 1 stays inside its 16-byte
half up to the input of M32 (at most 16 active bytes). Backward: a nonzero
difference after the fourth S-layer of round 2 that is zero on one half gives at
least 17 active bytes at the input of M32 in round 1. The proof is in the
manuscript; this script samples both halves. Run:  python -m mdhill.impossible
"""
import sys
from functools import reduce
from random import Random

from .primitives import SBOX, SBOX_INV, gf_mul
from .reference import matrices


def mix(n, state, inverse=False):
    matrix = matrices(n)[1 if inverse else 0]
    out = []
    for start in range(0, 32, n):
        block = state[start:start + n]
        out += [reduce(lambda p, q: p ^ q, (gf_mul(matrix[i][j], block[j]) for j in range(n)), 0) for i in range(n)]
    return out


def main(argv):
    trials = int(argv[0]) if argv else 2000
    rng = Random(11)
    forward_max = 0
    for _ in range(trials):
        s = [rng.randrange(256) for _ in range(32)]
        p, d = rng.randrange(32), rng.randrange(1, 256)
        t = list(s); t[p] ^= d
        for n in (4, 8, 16):
            s = mix(n, [SBOX[x] for x in s]); t = mix(n, [SBOX[x] for x in t])
        diff = [a ^ b for a, b in zip(s, t)]
        assert all(v == 0 for q, v in enumerate(diff) if q // 16 != p // 16)
        forward_max = max(forward_max, sum(1 for v in diff if v))
    backward_min = 33
    for _ in range(trials):
        u = [rng.randrange(256) for _ in range(32)]
        half = rng.randrange(2)
        delta = [0] * 32
        for q in range(16 * half, 16 * half + 16):
            if rng.random() < 0.5:
                delta[q] = rng.randrange(1, 256)
        if not any(delta):
            delta[16 * half] = 1
        v = [a ^ b for a, b in zip(u, delta)]
        for n in (16, 8, 4):
            u = [SBOX_INV[x] for x in mix(n, u, True)]; v = [SBOX_INV[x] for x in mix(n, v, True)]
        u, v = mix(32, u, True), mix(32, v, True)
        backward_min = min(backward_min, sum(1 for a, b in zip(u, v) if a != b))
    assert forward_max <= 16 < 17 <= backward_min
    print(f"forward: at most {forward_max} active bytes at the round-1 M32 input; "
          f"backward: at least {backward_min} ({trials} samples each)")


if __name__ == "__main__":
    main(sys.argv[1:])
