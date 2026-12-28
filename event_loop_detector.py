import argparse
import sys
from collections import Counter


def detect_blockers(file_path, threshold_ms=50, top_n=10):
    """
    Scan folded stack samples for event loop blocking frames
    (common asyncio/IO stalls) and summarize hung process hotspots.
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
        print("No valid stack samples found.")
        return

    block_pct = (blocked_samples / total_samples) * 100
    print(f"Total Samples   : {total_samples}")
    print(f"Blocked Samples : {blocked_samples} ({block_pct:.2f}%)")
    print(f"Threshold (ms)  : {threshold_ms}ms")
    print("-" * 55)
    print(f"Top {top_n} Suspected Event Loop Blockers:")

    for frame, count in blocker_counts.most_common(top_n):
        pct = (count / total_samples) * 100
        print(f"  {count:6d} ({pct:5.2f}%)  {frame}")


def main():
    parser = argparse.ArgumentParser(
        description="Detect event loop blockers and hung process frames from folded stack dumps."
    )
    parser.add_argument("input_file", help="Path to folded stack file (e.g., run1.txt)")
    parser.add_argument("--threshold", type=int, default=50, help="Blocking threshold in ms (default: 50)")
    parser.add_argument("--top", type=int, default=10, help="Number of top blocker frames to show (default: 10)")
    args = parser.parse_args()

    detect_blockers(args.input_file, args.threshold, args.top)


if __name__ == "__main__":
    main()
