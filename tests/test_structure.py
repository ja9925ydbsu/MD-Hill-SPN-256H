import unittest

from mdhill.reference import TIERS
from mdhill.structure import check_proposition_1, check_proposition_2


class StructureTests(unittest.TestCase):
    def test_proposition_1_scalar_squares(self):
        expected = {4: (0x33, 0x72), 8: (0x3D, 0x26), 16: (0x19, 0x5A), 32: (0xA9, 0xB7)}
        for n in TIERS:
            self.assertEqual(check_proposition_1(n), expected[n])

    def test_proposition_2_translation_symmetry(self):
        check_proposition_2(rounds=12, samples=1)


if __name__ == "__main__":
    unittest.main()
