"""v0.39: the CI runs unittest. Four new test files written for pytest passed on this machine and would not have run there."""
import ast
import unittest
from pathlib import Path


class TestsRunUnderUnittest(unittest.TestCase):
    def test_no_test_needs_pytest_or_sits_outside_a_class(self):
        wrong = []
        for path in sorted(Path(__file__).parent.glob("test_*.py")):
            for node in ast.parse(path.read_text(encoding="utf-8")).body:
                names = [a.name for a in node.names] if isinstance(node, ast.Import) else [getattr(node, "module", None) or ""]
                if any(n.split(".")[0] == "pytest" for n in names) or (isinstance(node, ast.FunctionDef) and node.name.startswith("test_")):
                    wrong.append(f"{path.name}:{node.lineno}")
        self.assertEqual(wrong, [])


if __name__ == "__main__":
    unittest.main()
