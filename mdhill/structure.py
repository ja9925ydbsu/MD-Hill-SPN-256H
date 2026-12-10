"""Structural checks for the manuscript's Propositions 1 and 2 and S-box metrics.

Proposition 1: each M_n is a Hadamard-Cauchy (XOR-convolution) matrix and
M_n^2 = c_n^2 I with c_n the XOR of the first row, so M_n^-1 = c_n^-2 M_n.
Proposition 2: with zero round keys the cipher commutes with every byte
translation pi_t(s)[p] = s[p xor t]; with round keys fixed by pi_t the keyed
cipher satisfies E(K, pi_t(P)) = pi_t(E(K, P)) (manuscript Section 5.5).

Run:  python -m mdhill.structure            (add --sbox for DDT/Walsh/BCT, ~1 min)
"""
import sys
from functools import reduce
from random import Random

from .primitives import SBOX, SBOX_INV, gf_inv, gf_mat_mul, gf_mul
from .reference import TIERS, Cipher, matrices


def row_sum(n):
    """c_n: XOR of the entries of the first row of M_n."""
    return reduce(lambda a, b: a ^ b, matrices(n)[0][0])


def check_proposition_1(n):
    forward, inverse = matrices(n)
    assert all(forward[i][j] == gf_inv(n ^ i ^ j) for i in range(n) for j in range(n)), "not dyadic"
    c = row_sum(n)
    c2 = gf_mul(c, c)
    square = gf_mat_mul(forward, forward)
    assert all(square[i][j] == (c2 if i == j else 0) for i in range(n) for j in range(n)), "square not scalar"
    c2_inv = gf_inv(c2)
    assert all(inverse[i][j] == gf_mul(c2_inv, forward[i][j]) for i in range(n) for j in range(n)), "inverse mismatch"
    return c, c2


def translate(block, t):
    return bytes(block[p ^ t] for p in range(32))


def invariant_cipher(t, rounds=12, seed=5):
    """Cipher whose round keys are all fixed by pi_t (a weak-key instance)."""
    rng = Random(seed)
    cipher = Cipher(bytes(32), rounds)
    keys = []
    for _ in range(rounds + 1):
        k = bytearray(rng.randbytes(32))
        for p in range(32):
            if (p ^ t) > p:
                k[p ^ t] = k[p]
        keys.append(bytes(k))
    cipher.keys = tuple(keys)
    return cipher


def check_proposition_2(rounds=12, samples=3, seed=1):
    rng = Random(seed)
    zero = Cipher(bytes(32), rounds)
    zero.keys = tuple(bytes(32) for _ in range(rounds + 1))
    for t in range(32):
        for _ in range(samples):
            s = rng.randbytes(32)
            assert zero.encrypt(translate(s, t)) == translate(zero.encrypt(s), t), f"unkeyed, t={t}"
    weak = invariant_cipher(5, rounds)
    p = rng.randbytes(32)
    assert weak.encrypt(translate(p, 5)) == translate(weak.encrypt(p), 5), "weak-key relation"


def sbox_metrics():
    parity = lambda v: bin(v).count("1") & 1
    ddt = max(sum(1 for x in range(256) if SBOX[x] ^ SBOX[x ^ a] == b) for a in range(1, 256) for b in range(256))
    walsh = max(abs(sum(-1 if parity(a & x) ^ parity(b & SBOX[x]) else 1 for x in range(256)))
                for a in range(256) for b in range(1, 256))
    bct = max(sum(1 for x in range(256) if SBOX_INV[SBOX[x] ^ b] ^ SBOX_INV[SBOX[x ^ a] ^ b] == a)
              for a in range(1, 256) for b in range(1, 256))
    return ddt, walsh, bct


def main(argv):
    for n in TIERS:
        c, c2 = check_proposition_1(n)
        print(f"Proposition 1: n={n:2d}  c_n=0x{c:02X}  c_n^2=0x{c2:02X}  M_n^-1 = c_n^-2 M_n")
    check_proposition_2()
    print("Proposition 2: zero-key 12-round cipher commutes with all 32 translations;")
    print("               pi_5-invariant round keys give E(K, pi_5(P)) = pi_5(E(K, P))")
    if "--sbox" in argv:
        ddt, walsh, bct = sbox_metrics()
        assert (ddt, walsh, bct) == (4, 32, 6)
        print(f"S-box: max DDT {ddt}, max |Walsh| {walsh}, max BCT {bct}")


if __name__ == "__main__":
    main(sys.argv[1:])
