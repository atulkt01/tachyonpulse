from collections import Counter


def parse_file(filepath, show_self=False):
    total_lines = 0
    total_samples = 0
    func_counts = Counter()
    self_counts = Counter()

    with open(filepath, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            total_lines += 1
            stack, count_str = line.rsplit(" ", 1)
            count = int(count_str)
            total_samples += count

            frames = stack.split(";")
            for func in set(frames):
                func_counts[func] += count
            self_counts[frames[-1]] += count

    print(f"Total lines: {total_lines}")
    print(f"Total samples: {total_samples}")
    print(f"Unique functions: {len(func_counts)}")

    counts = self_counts if show_self else func_counts
    label = "self (leaf)" if show_self else "inclusive"
    print(f"\nTop 10 functions ({label}):")
    for func, count in counts.most_common(10):
        pct = (count / total_samples) * 100 if total_samples else 0
        print(f"  {pct:5.1f}%  {count:8d}  {func}")


if __name__ == "__main__":
    parse_file("run1.txt")
