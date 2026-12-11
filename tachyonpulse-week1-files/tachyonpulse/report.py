"""Turn the sampler's raw counts into a readable top-functions table."""

from collections import Counter


def function_counts(samples):
    """Count, per function, its "own" and "total" samples.

    own   = samples where the function itself was running (top of the stack)
    total = samples where it was anywhere on the stack (itself or callees)
    """
    own = Counter()
    total = Counter()
    for stack, count in samples.items():
        functions = stack.split(";")
        own[functions[-1]] += count
        # set() so a recursive function is counted once per sample
        for name in set(functions):
            total[name] += count
    return own, total


def text_report(sampler, limit=15):
    """Return a text table of the functions that used the most time."""
    total_samples = sum(sampler.samples.values())
    if total_samples == 0:
        return "TachyonPulse: no samples taken (was the run very short?)"

    own, total = function_counts(sampler.samples)
    lines = [
        f"TachyonPulse report: {sampler.sample_count} looks in "
        f"{sampler.duration:.2f}s, every {sampler.interval * 1000:.0f} ms",
        "",
        f"{'own %':>7} {'total %':>8}  function",
    ]
    # Hottest first: sort by own time, then by total time to break ties.
    ranked = sorted(total, key=lambda name: (own[name], total[name]), reverse=True)
    for name in ranked[:limit]:
        own_pct = 100 * own[name] / total_samples
        total_pct = 100 * total[name] / total_samples
        lines.append(f"{own_pct:7.1f} {total_pct:8.1f}  {name}")
    return "\n".join(lines)
