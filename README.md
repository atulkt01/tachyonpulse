# TachyonPulse
Zero-overhead production async and thread profiler for Python 3.15.
Built as part of my Infotact Solutions internship.

## Status

Week 1: the sampling core and a text report. Thread names, asyncio tasks,
flame graphs and a command line come next.

## How it works

TachyonPulse is a sampling profiler. A small background thread wakes up
every few milliseconds, reads the current call stack of every other thread
with `sys._current_frames()`, and counts each stack it sees. A function that
shows up in 30% of the samples used about 30% of the time. Because the
program runs untouched between samples, the slowdown stays small.

## Install

```
git clone https://github.com/atulkt01/tachyonpulse
cd tachyonpulse
python -m pip install -e ".[dev]"
```

## Quick start

```python
from tachyonpulse import Sampler, text_report

with Sampler(interval=0.01) as sampler:   # look every 10 ms
    my_slow_function()

print(text_report(sampler))
```

Try the demo:

```
python examples/cpu_demo.py
```

In the report, **own %** is time spent in the function itself, and
**total %** includes the functions it called.

## Tests

```
python -m pytest
```

## Project layout

```
tachyonpulse/
  __init__.py   # public API: Sampler, text_report
  sampler.py    # the background sampling thread
  stacks.py     # turns frames into readable stack strings
  report.py     # top-functions text report
examples/       # small programs to profile
tests/          # pytest tests
```
