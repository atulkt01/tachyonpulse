"""Profile a small CPU-heavy program and print where the time went.

Run from the repo root after `pip install -e .`:

    python examples/cpu_demo.py
"""

from tachyonpulse import Sampler, text_report


def fib(n):
    """Slow on purpose: recalculates the same values again and again."""
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)


def sum_of_squares(n):
    total = 0
    for i in range(n):
        total += i * i
    return total


def main():
    fib(30)
    sum_of_squares(5_000_000)


if __name__ == "__main__":
    with Sampler(interval=0.01) as sampler:
        main()
    print(text_report(sampler))
