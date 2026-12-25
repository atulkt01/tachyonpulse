import argparse
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser(prog="tachyonpulse attach")
    parser.add_argument("pid", type=int)
    parser.add_argument("--duration", type=int, default=10)
    parser.add_argument("--out", default="run1.txt")
    args = parser.parse_args()

    command = [
        sys.executable, "-m", "profiling.sampling", "attach",
        "--collapsed",
        "-d", str(args.duration),
        "-o", args.out,
        str(args.pid),
    ]
    print("Running:", " ".join(command))
    subprocess.run(command)


if __name__ == "__main__":
    main()
