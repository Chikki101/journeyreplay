"""Recording format: one JSON object per line, so a crash loses at most one sample."""
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from statistics import median


@dataclass(frozen=True)
class Sample:
    t: float              # seconds since the recording started
    rtt_ms: float | None  # None means the probe failed

    @property
    def online(self) -> bool:
        return self.rtt_ms is not None


def append(path: Path, sample: Sample) -> None:
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(asdict(sample)) + "\n")


def load(path: Path) -> list[Sample]:
    lines = path.read_text(encoding="utf-8").splitlines()
    samples = []
    for number, line in enumerate(lines, start=1):
        try:
            samples.append(Sample(**json.loads(line)))
        except json.JSONDecodeError:
            if number != len(lines):  # only a half-written last line is forgiven
                raise
    return samples


def summarize(samples: list[Sample]) -> dict:
    times = [s.rtt_ms for s in samples if s.online]
    outages, was_online = 0, True
    for s in samples:
        if was_online and not s.online:
            outages += 1
        was_online = s.online
    return {
        "samples": len(samples),
        "failed": len(samples) - len(times),
        "outages": outages,
        "median_ms": median(times) if times else None,
        "worst_ms": max(times, default=None),
    }
