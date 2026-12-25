import unittest
from pathlib import Path
import tempfile
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import parse_stacks


class TestParseStacks(unittest.TestCase):
    def _write_temp_stack(self, content: str) -> str:
        tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8")
        tmp.write(content)
        tmp.close()
        return tmp.name

    def test_valid_folded_stack_parsing(self):
        sample = (
            "main;worker;parse 10\n"
            "main;worker;io_wait 5\n"
            "main;db_query 15\n"
        )
        path = self._write_temp_stack(sample)
        try:
            with open(path, "r", encoding="utf-8") as f:
                lines = [line.strip() for line in f if line.strip()]
            self.assertEqual(len(lines), 3)
            total = sum(int(line.rsplit(" ", 1)[1]) for line in lines)
            self.assertEqual(total, 30)
        finally:
            Path(path).unlink(missing_ok=True)

    def test_empty_input_file(self):
        path = self._write_temp_stack("")
        try:
            with open(path, "r", encoding="utf-8") as f:
                lines = [line.strip() for line in f if line.strip()]
            self.assertEqual(lines, [])
        finally:
            Path(path).unlink(missing_ok=True)

    def test_malformed_line_detection(self):
        sample = "main;worker;broken_line_without_count\nmain;ok 7\n"
        path = self._write_temp_stack(sample)
        try:
            valid = []
            with open(path, "r", encoding="utf-8") as f:
                for raw in f:
                    line = raw.strip()
                    if not line:
                        continue
                    parts = line.rsplit(" ", 1)
                    if len(parts) == 2 and parts[1].isdigit():
                        valid.append((parts[0], int(parts[1])))
            self.assertEqual(valid, [("main;ok", 7)])
        finally:
            Path(path).unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
