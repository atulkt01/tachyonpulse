import argparse
import sys
from collections import Counter


def load_stacks(filepath):
    """Read a folded stack file and return sample totals and function counters."""
    total_lines = 0
    skipped_lines = 0
    total_samples = 0
    func_counts = Counter()
    self_counts = Counter()

    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            if " " not in line:
                skipped_lines += 1
                continue
            stack, count_str = line.rsplit(" ", 1)
            try:
                count = int(count_str)
            except ValueError:
                skipped_lines += 1
                continue

            total_lines += 1
            total_samples += count
            frames = stack.split(";")
            for func in set(frames):
                func_counts[func] += count
            self_counts[frames[-1]] += count

    return total_lines, skipped_lines, total_samples, func_counts, self_counts


def print_summary(
    total_lines,
    skipped_lines,
    total_samples,
    func_counts,
    self_counts,
    show_self=False,
    top_n=10,
    min_pct=0.0,
):
    """Format and print the parsed stack trace summary table."""
    print(f"Total lines: {total_lines}")
    if skipped_lines:
        print(f"Skipped malformed lines: {skipped_lines}")
    print(f"Total samples: {total_samples}")
    print(f"Unique functions: {len(func_counts)}")

    counts = self_counts if show_self else func_counts
    label = "self (leaf)" if show_self else "inclusive"
    print(f"\nTop {top_n} functions ({label}, min {min_pct:.1f}%):")
    for func, count in counts.most_common(top_n):
        pct = (count / total_samples) * 100 if total_samples else 0
        if pct < min_pct:
            continue
        print(f"  {pct:5.1f}%  {count:8d}  {func}")


def parse_file(filepath, show_self=False, top_n=10, min_pct=0.0):
    if top_n <= 0:
        print("Error: --top must be a positive integer.", file=sys.stderr)
        sys.exit(1)

    try:
        stats = load_stacks(filepath)
    except FileNotFoundError:
        print(f"Error: file not found: {filepath}", file=sys.stderr)
        sys.exit(1)
    except OSError as exc:
        print(f"Error reading {filepath}: {exc}", file=sys.stderr)
        sys.exit(1)

    print_summary(*stats, show_self=show_self, top_n=top_n, min_pct=min_pct)


def main():
    parser = argparse.ArgumentParser(
        description="Summarize folded stack trace files."
    )
    parser.add_argument(
        "filepath",
        nargs="?",
        default="run1.txt",
        help="Path to the folded stack file (default: run1.txt)",
    )
    parser.add_argument(
        "--self",
        action="store_true",
        dest="show_self",
        help="Show top functions by self (leaf) sample count",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=10,
        help="Number of top functions to display (default: 10)",
    )
    parser.add_argument(
        "--min-pct",
        type=float,
        default=0.0,
        help="Hide functions below this percentage threshold (default: 0.0)",
    )
    args = parser.parse_args()
    parse_file(
        args.filepath,
        show_self=args.show_self,
        top_n=args.top,
        min_pct=args.min_pct,
    )


if __name__ == "__main__":
    main()
