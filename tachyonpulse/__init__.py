"""TachyonPulse: a low-overhead sampling profiler for Python.

Week 1 gives you the core: a Sampler that looks at every thread's call
stack many times a second, and a text report of where the time went.

    from tachyonpulse import Sampler, text_report

    with Sampler(interval=0.01) as sampler:
        my_slow_function()
    print(text_report(sampler))
"""

from .report import text_report
from .sampler import Sampler

__all__ = ["Sampler", "text_report"]
__version__ = "0.1.0"
