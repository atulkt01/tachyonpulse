# Event Loop Blocker Detector

event_loop_detector.py analyzes folded stack dump files to detect potential asyncio/IO event loop blockers and hung process hotspots.

## Features
- Scans leaf stack frames for common blocking calls (sleep, recv, read, wait, acquire, select, poll, epoll, lock, socket).
- Reports total samples, blocked sample counts, and blocked percentage.
- Supports configurable threshold and top-N limits.
- Exports structured JSON reports to stdout or a file.

## Usage
- Basic summary: python event_loop_detector.py run1.txt
- Custom limits: python event_loop_detector.py run1.txt --threshold 100 --top 5
- JSON stdout: python event_loop_detector.py run1.txt --json
- JSON file export: python event_loop_detector.py run1.txt --json -o report.json

## Running Unit Tests
python -m unittest test_event_loop_detector.py -v
