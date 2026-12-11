"""The sampling thread at the heart of TachyonPulse.

Instead of timing every function call (slow), a sampling profiler takes a
quick look at all threads every few milliseconds and counts what it sees.
If a function shows up in 30% of the looks, it used about 30% of the time.
The program runs untouched between looks, which keeps the overhead low.
"""

import sys
import threading
import time
from collections import Counter

from .stacks import stack_of


class Sampler:
    """Samples the call stack of every thread in the process.

    Use start()/stop(), or a `with` block:

        with Sampler(interval=0.01) as sampler:
            do_work()
        print(sampler.samples.most_common(5))
    """

    def __init__(self, interval=0.01):
        if interval <= 0:
            raise ValueError("interval must be a positive number of seconds")
        self.interval = interval      # seconds between two looks
        self.samples = Counter()      # stack string -> times seen
        self.sample_count = 0         # how many looks we took
        self.duration = 0.0           # seconds between start() and stop()
        self._stop_event = threading.Event()
        self._thread = None
        self._started_at = None

    @property
    def running(self):
        return self._thread is not None and self._thread.is_alive()

    def start(self):
        if self.running:
            raise RuntimeError("this sampler is already running")
        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._run, name="tachyonpulse-sampler", daemon=True
        )
        self._started_at = time.perf_counter()
        self._thread.start()

    def stop(self):
        if not self.running:
            return
        self._stop_event.set()
        self._thread.join()
        self.duration = time.perf_counter() - self._started_at

    def _run(self):
        my_id = threading.get_ident()
        # wait() sleeps for `interval` seconds, but wakes up early and
        # returns True as soon as stop() sets the event.
        while not self._stop_event.wait(self.interval):
            self._take_sample(skip_thread_id=my_id)

    def _take_sample(self, skip_thread_id):
        # sys._current_frames() maps each thread id to the frame that
        # thread is running right now.
        for thread_id, frame in sys._current_frames().items():
            if thread_id == skip_thread_id:
                continue  # don't profile the profiler
            self.samples[stack_of(frame)] += 1
        self.sample_count += 1

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.stop()
        return False  # never hide an exception from the profiled code
