from collections import Counter


def parse_file(filepath):
    total_lines = 0
    total_samples = 0
    func_counts = Counter()

    with open(filepath, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            total_lines += 1
            stack, count_str = line.rsplit(" ", 1)
            count = int(count_str)
            total_samples += count

            for func in set(stack.split(";")):
                func_counts[func] += count

    print(f"Total lines: {total_lines}")
    print(f"Total samples: {total_samples}")
    print(f"Unique functions: {len(func_counts)}")
    print("\nTop 10 functions (inclusive):")
    for func, count in func_counts.most_common(10):
        pct = (count / total_samples) * 100 if total_samples else 0
        print(f"  {pct:5.1f}%  {count:8d}  {func}")


if __name__ == "__main__":
    parse_file("run1.txt")
