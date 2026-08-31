from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "validate_tsv.py"


class ValidateTsvTests(unittest.TestCase):
    def run_validator(self, fields: list[str]) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "row.tsv"
            file.write_text("\t".join(fields) + "\n", encoding="utf-8")
            return subprocess.run([sys.executable, str(SCRIPT), str(file)], text=True, capture_output=True)

    def test_accepts_34_columns(self) -> None:
        result = self.run_validator([""] * 34)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_rejects_placeholder(self) -> None:
        fields = [""] * 34
        fields[4] = "1905"
        result = self.run_validator(fields)
        self.assertNotEqual(result.returncode, 0)

    def test_rejects_bad_column_count(self) -> None:
        result = self.run_validator([""] * 33)
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
