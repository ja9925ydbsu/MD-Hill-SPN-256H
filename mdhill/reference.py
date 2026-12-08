"""Appendix A reference implementation with raw 256-bit keys."""
import hmac
from functools import lru_cache

from .primitives import SBOX, SBOX_INV, gf_inv, gf_mat_inv, gf_mat_vec, xor_bytes

TIERS = (4, 8, 16, 32)


@lru_cache(maxsize=len(TIERS))
def matrices(size):
    forward = [[gf_inv(i ^ (size + j)) for j in range(size)]
               for i in range(size)]
    return tuple(map(tuple, forward)), tuple(map(tuple, gf_mat_inv(forward)))


def mix(state, matrix):
    size = len(matrix)
    return bytes(value
                 for start in range(0, len(state), size)
                 for value in gf_mat_vec(matrix, state[start:start + size]))


class Cipher:
    """Prepared raw-key context. Reduced rounds omit their terminal M32."""

    def __init__(self, key, rounds=12):
        if len(key) != 32 or type(rounds) is not int or not 1 <= rounds <= 12:
            raise ValueError("Expected a 32-byte key and an integer round count from 1 to 12")
        self.keys = tuple(hmac.digest(key, b"MDH256H-RK" + r.to_bytes(2, "big"), "sha256")
                          for r in range(rounds + 1))
        self.rounds = rounds

    def encrypt(self, block):
        if len(block) != 32:
            raise ValueError("Expected a 32-byte block")
        state = xor_bytes(block, self.keys[0])
        for r in range(1, self.rounds + 1):
            for n in TIERS:
                state = state.translate(bytes(SBOX))
                if n != 32 or r != self.rounds:
                    state = mix(state, matrices(n)[0])
            state = xor_bytes(state, self.keys[r])
        return state

    def decrypt(self, block):
        if len(block) != 32:
            raise ValueError("Expected a 32-byte block")
        state = block
        for r in range(self.rounds, 0, -1):
            state = xor_bytes(state, self.keys[r])
            for n in reversed(TIERS):
                if n != 32 or r != self.rounds:
                    state = mix(state, matrices(n)[1])
                state = state.translate(bytes(SBOX_INV))
        return xor_bytes(state, self.keys[0])
