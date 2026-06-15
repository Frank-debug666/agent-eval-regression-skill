import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from evaluator import run_case


class EvaluatorTests(unittest.TestCase):
    def test_successful_case(self):
        case = {"id":"ok", "command":"python -c \"print('ready')\"", "stdout_contains":["ready"]}
        result = run_case(case, Path.cwd())
        self.assertTrue(result["passed"])

    def test_failed_assertion(self):
        case = {"id":"fail", "command":"python -c \"print('no')\"", "stdout_contains":["yes"]}
        result = run_case(case, Path.cwd())
        self.assertFalse(result["passed"])


if __name__ == "__main__":
    unittest.main()

