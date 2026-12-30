import argparse
import json
import sys
from collections import Counter


def analyze_blockers(file_path, threshold_ms=50, top_n=10):
    """
    Parse folded stack samples and return a structured report
    of suspected event loop blocking frames.
    """
    blocker_keywords = (
        "sleep", "recv", "read", "wait", "acquire",
        "select", "poll", "epoll", "lock", "socket"
    )
    total_samples = 0
    blocked_samples = 0
    blocker_counts = Counter()

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or " " not in line:
                    continue

                stack, count_str = line.rsplit(" ", 1)
                try:
                    count = int(count_str)
                except ValueError:
                    continue

                total_samples += count
                leaf_frame = stack.split(";")[-1]
                lower_frame = leaf_frame.lower()

                if any(kw in lower_frame for kw in blocker_keywords):
                    blocked_samples += count
                    blocker_counts[leaf_frame] += count
    except FileNotFoundError:
        print(f"Error: File not found -> {file_path}", file=sys.stderr)
        sys.exit(1)

    if total_samples == 0:
        return None

    block_pct = round((blocked_samples / total_samples) * 100, 2)
    top_blockers = [
        {
            "frame": frame,
            "samples": count,
            "percentage": round((count / total_samples) * 100, 2),
        }
        for frame, count in blocker_counts.most_common(top_n)
    ]

    return {
        "file": file_path,
        "total_samples": total_samples,
        "blocked_samples": blocked_samples,
        "blocked_percentage": block_pct,
        "threshold_ms": threshold_ms,
        "top_blockers": top_blockers,
    }


def detect_blockers(file_path, threshold_ms=50, top_n=10, as_json=False, output_path=None):
    """
    Scan folded stack samples for event loop blocking frames
    and print or export the summary report.
    """
    report = analyze_blockers(file_path, threshold_ms=threshold_ms, top_n=top_n)
    if report is None:
        if as_json:
            text = json.dumps({"file": file_path, "total_samples": 0, "top_blockers": []}, indent=2)
            print(text)
        else:
            print("No valid stack samples found.")
        return

    if as_json:
        text = json.dumps(report, indent=2)
        if output_path:
            with open(output_path, "w", encoding="utf-8") as out:
                out.write(text + "\n")
            print(f"JSON report written to {output_path}")
        else:
            print(text)
        return

    print(f"Total Samples   : {report['total_samples']}")
    print(f"Blocked Samples : {report['blocked_samples']} ({report['blocked_percentage']:.2f}%)")
    print(f"Threshold (ms)  : {report['threshold_ms']}ms")
    print("-" * 55)
    print(f"Top {top_n} Suspected Event Loop Blockers:")

    for item in report["top_blockers"]:
        print(f"  {item['samples']:6d} ({item['percentage']:5.2f}%)  {item['frame']}")


def main():
    parser = argparse.ArgumentParser(
        description="Detect event loop blockers and hung process frames from folded stack dumps."
    )
    parser.add_argument("input_file", help="Path to folded stack file (e.g., run1.txt)")
    parser.add_argument("--threshold", type=int, default=50, help="Blocking threshold in ms (default: 50)")
    parser.add_argument("--top", type=int, default=10, help="Number of top blocker frames to show (default: 10)")
    parser.add_argument("--json", action="store_true", help="Output report as structured JSON")
    parser.add_argument("-o", "--output", help="Write JSON report to a file path")
    args = parser.parse_args()

    detect_blockers(
        args.input_file,
        threshold_ms=args.threshold,
        top_n=args.top,
        as_json=args.json,
        output_path=args.output,
    )


if __name__ == "__main__":
    main()
