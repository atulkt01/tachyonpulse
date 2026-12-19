def parse_file(filepath):
    total_lines = 0
    total_samples = 0

    with open(filepath, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            total_lines += 1
            _, count = line.rsplit(" ", 1)
            total_samples += int(count)

    print(f"Total lines: {total_lines}")
    print(f"Total samples: {total_samples}")


if __name__ == "__main__":
    parse_file("run1.txt")
