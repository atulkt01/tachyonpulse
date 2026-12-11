import threading
import time

import pytest

from tachyonpulse import Sampler, text_report
from tachyonpulse.report import function_counts


def wait_here():
    time.sleep(0.3)


def busy_loop(seconds):
    end = time.perf_counter() + seconds
    while time.perf_counter() < end:
        pass


def test_sampler_sees_the_running_function():
    with Sampler(interval=0.005) as sampler:
        wait_here()
    assert sampler.sample_count > 0
    assert any("wait_here" in stack for stack in sampler.samples)


def test_sampler_sees_other_threads():
    worker = threading.Thread(target=wait_here)
    with Sampler(interval=0.005) as sampler:
        worker.start()
        worker.join()
    assert any("wait_here" in stack for stack in sampler.samples)


def test_sampler_does_not_profile_itself():
    with Sampler(interval=0.005) as sampler:
        wait_here()
    assert not any("_take_sample" in stack for stack in sampler.samples)


def test_report_lists_the_busy_function():
    with Sampler(interval=0.005) as sampler:
        busy_loop(0.3)
    report = text_report(sampler)
    assert "busy_loop" in report


def test_function_counts_own_and_total():
    samples = {"main;work": 3, "main;work;helper": 1}
    own, total = function_counts(samples)
    assert own["work"] == 3
    assert own["helper"] == 1
    assert total["main"] == 4
    assert total["work"] == 4


def test_interval_must_be_positive():
    with pytest.raises(ValueError):
        Sampler(interval=0)


def test_cannot_start_twice():
    sampler = Sampler()
    sampler.start()
    try:
        with pytest.raises(RuntimeError):
            sampler.start()
    finally:
        sampler.stop()
