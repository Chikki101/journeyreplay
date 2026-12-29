"""Estimates download speed by timing a small file download."""
import time
import urllib.request
from http.client import HTTPException


def measure_speed(url: str, timeout: float = 10.0) -> float | None:
    """Return kbit/s, or None if the download failed."""
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            size = len(response.read())
    except (OSError, HTTPException):
        return None
    if size == 0:
        return None
    return round(size * 8 / 1000 / (time.perf_counter() - start), 1)