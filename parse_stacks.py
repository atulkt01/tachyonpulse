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


if __name__ == "__main__":
    parse_file("run1.txt")
