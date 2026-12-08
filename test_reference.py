import json
from pathlib import Path
from random import Random
import unittest

from mdhill.bounds import active_bound
from mdhill.reference import Cipher, TIERS, matrices
from mdhill.primitives import gf_mat_mul


class ReferenceTests(unittest.TestCase):
    def test_manuscript_vector(self):
        path = Path(__file__).resolve().parents[1] / "vectors" / "appendix-a.json"
        vector = json.loads(path.read_text())
        cipher = Cipher(bytes.fromhex(vector["master_key"]), vector["rounds"])
        plain = bytes.fromhex(vector["plaintext"])
        encrypted = bytes.fromhex(vector["ciphertext"])
        self.assertEqual(cipher.encrypt(plain), encrypted)
        self.assertEqual(cipher.decrypt(encrypted), plain)

    def test_round_trips(self):
        rng = Random(256)
        for rounds in range(1, 13):
            cipher = Cipher(rng.randbytes(32), rounds)
            for _ in range(5):
                block = rng.randbytes(32)
                self.assertEqual(cipher.decrypt(cipher.encrypt(block)), block)

    def test_matrix_inverses(self):
        for n in TIERS:
            forward, inverse = matrices(n)
            identity = [[int(i == j) for j in range(n)] for i in range(n)]
            self.assertEqual(gf_mat_mul(forward, inverse), identity)

    def test_bounds(self):
        self.assertEqual([active_bound(r) for r in (1, 2, 3, 4, 6, 8, 12)],
                         [22, 61, 103, 145, 229, 313, 481])

    def test_invalid_sizes_and_rounds(self):
        for rounds in (0, 13, True, 1.5):
            with self.assertRaises(ValueError):
                Cipher(bytes(32), rounds)
        with self.assertRaises(ValueError):
            Cipher(bytes(31))
        cipher = Cipher(bytes(32))
        for operation in (cipher.encrypt, cipher.decrypt):
            with self.assertRaises(ValueError):
                operation(bytes(33))
