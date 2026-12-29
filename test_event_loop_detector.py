import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout

from event_loop_detector import detect_blockers


class TestEventLoopDetector(unittest.TestCase):
    def _write_temp_file(self, content):
        tmp = tempfile.NamedTemporaryFile(mode="w", delete=False, encoding="utf-8")
        tmp.write(content)
        tmp.close()
        self.addCleanup(lambda: os.path.exists(tmp.name) and os.remove(tmp.name))
        return tmp.name

    def test_detects_blocking_frames(self):
        sample = "\n".join([
            "main;asyncio_run;time_sleep 40",
            "main;handle_request;socket_recv 10",
            "main;compute;matrix_mul 50",
        ])
        path = self._write_temp_file(sample)

        buf = io.StringIO()
        with redirect_stdout(buf):
            detect_blockers(path, threshold_ms=50, top_n=5)

        output = buf.getvalue()
        self.assertIn("Total Samples   : 100", output)
        self.assertIn("Blocked Samples : 50 (50.00%)", output)
        self.assertIn("time_sleep", output)
        self.assertIn("socket_recv", output)
        self.assertNotIn("matrix_mul", output)

    def test_handles_empty_or_invalid_lines(self):
        sample = "\n".join([
            "",
            "malformed_line_without_count",
            "main;bad_count notanumber",
        ])
        path = self._write_temp_file(sample)

        buf = io.StringIO()
        with redirect_stdout(buf):
            detect_blockers(path)

        self.assertIn("No valid stack samples found.", buf.getvalue())

    def test_missing_file_exits(self):
        with self.assertRaises(SystemExit) as ctx:
            detect_blockers("non_existent_stack_dump.txt")
        self.assertEqual(ctx.exception.code, 1)


if __name__ == "__main__":
    unittest.main()
