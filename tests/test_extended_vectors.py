import json
import unittest
from pathlib import Path

from mdhill.reference import Cipher


class ExtendedVectorTests(unittest.TestCase):
    def test_reduced_round_ciphertexts(self):
        data = json.loads((Path(__file__).resolve().parents[1] / "vectors" / "extended.json").read_text())
        key, plaintext = bytes.fromhex(data["key"]), bytes.fromhex(data["plaintext"])
        for entry in data["reduced_round_ciphertexts"]:
            cipher = Cipher(key, entry["rounds"])
            self.assertEqual(cipher.encrypt(plaintext).hex(), entry["ciphertext"])
            self.assertEqual(cipher.decrypt(bytes.fromhex(entry["ciphertext"])), plaintext)

    def test_round_keys(self):
        data = json.loads((Path(__file__).resolve().parents[1] / "vectors" / "extended.json").read_text())
        cipher = Cipher(bytes.fromhex(data["key"]), 12)
        self.assertEqual([k.hex() for k in cipher.keys], data["round_keys"])


if __name__ == "__main__":
    unittest.main()
