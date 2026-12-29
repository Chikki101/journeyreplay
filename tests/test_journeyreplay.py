from journeyreplay.recorder import record
from journeyreplay.recording import Sample, load, summarize


def test_record_saves_successes_and_failures(tmp_path):
    now = [0.0]
    results = iter([40.0, None, None, 55.0])
    path = tmp_path / "ride.jsonl"
    count = record(path, duration=8, interval=2, measure=lambda: next(results),
                   clock=lambda: now[0],
                   sleep=lambda s: now.__setitem__(0, now[0] + s))
    assert count == 4
    assert [s.rtt_ms for s in load(path)] == [40.0, None, None, 55.0]


def test_consecutive_failures_are_one_outage():
    result = summarize([Sample(0, 40.0), Sample(2, None), Sample(4, None), Sample(6, 60.0)])
    assert (result["outages"], result["failed"], result["median_ms"]) == (1, 2, 50.0)


def test_half_written_last_line_is_ignored(tmp_path):
    path = tmp_path / "ride.jsonl"
    path.write_text('{"t": 0, "rtt_ms": 40}\n{"t": 2, "rt')
    assert len(load(path)) == 1
