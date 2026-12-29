import unittest
from ast_mutator import audit

class TestAstMutator(unittest.TestCase):
    def test_catches_surviving_boundary_mutant(self):
        code = "def is_pos(x):\n    return x > 0\n"
        weak = "from subject_mod import is_pos\nassert is_pos(1) is True\n"
        r = audit(code, weak)
        self.assertTrue(r["ok"])
        self.assertEqual(len(r["surviving"]), 1)

    def test_kills_mutant_with_boundary_test(self):
        code = "def is_pos(x):\n    return x > 0\n"
        strong = "from subject_mod import is_pos\nassert is_pos(1) is True\nassert is_pos(0) is False\n"
        r = audit(code, strong)
        self.assertTrue(r["ok"])
        self.assertEqual(r["mutation_score_pct"], 100.0)

if __name__ == "__main__":
    unittest.main()
