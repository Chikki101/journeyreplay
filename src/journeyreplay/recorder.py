"""Measures delay by timing a TCP connection (needs no admin rights)."""
import socket
import time
from collections.abc import Callable
from pathlib import Path

from .recording import Sample, append


def probe(host: str, port: int, timeout: float = 3.0) -> float | None:
    start = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            pass
    except OSError:
        return None
    return round((time.perf_counter() - start) * 1000, 1)


def record(path: Path, duration: float, interval: float,
           measure: Callable[[], float | None],
           clock=time.monotonic, sleep=time.sleep) -> int:
    """clock and sleep are parameters so tests can run without waiting."""
    start = clock()
    count = 0
    while (elapsed := clock() - start) < duration:
        sample = Sample(round(elapsed, 2), measure())
        append(path, sample)
        count += 1
        print(f"{sample.t:8.1f}s  {sample.rtt_ms if sample.online else 'OFFLINE'}")
        spent = clock() - start - elapsed
        sleep(max(0.0, interval - spent))
    return count
