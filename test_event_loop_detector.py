import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout

from event_loop_detector import analyze_blockers, detect_blockers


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

    def test_analyze_blockers_structure(self):
        sample = "\n".join([
            "main;loop;epoll_wait 30",
            "main;worker;compute 70",
        ])
        path = self._write_temp_file(sample)

        report = analyze_blockers(path, threshold_ms=25, top_n=3)
        self.assertEqual(report["total_samples"], 100)
        self.assertEqual(report["blocked_samples"], 30)
        self.assertEqual(report["blocked_percentage"], 30.0)
        self.assertEqual(report["threshold_ms"], 25)
        self.assertEqual(report["top_blockers"][0]["frame"], "epoll_wait")

    def test_json_stdout_output(self):
        sample = "main;io;socket_recv 20\nmain;cpu;hash_data 80\n"
        path = self._write_temp_file(sample)

        buf = io.StringIO()
        with redirect_stdout(buf):
            detect_blockers(path, as_json=True)

        data = json.loads(buf.getvalue())
        self.assertEqual(data["total_samples"], 100)
        self.assertEqual(data["blocked_samples"], 20)
        self.assertEqual(data["top_blockers"][0]["frame"], "socket_recv")

    def test_json_file_export(self):
        sample = "main;lock;acquire_lock 15\n"
        path = self._write_temp_file(sample)
        out_path = path + ".json"
        self.addCleanup(lambda: os.path.exists(out_path) and os.remove(out_path))

        buf = io.StringIO()
        with redirect_stdout(buf):
            detect_blockers(path, as_json=True, output_path=out_path)

        self.assertTrue(os.path.exists(out_path))
        with open(out_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(data["blocked_samples"], 15)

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
