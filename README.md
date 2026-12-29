# journeyreplay

Record how a mobile network behaves on a train or bus ride, then (planned) replay it
on your laptop to find where an app breaks.

## Usage
    pip install -e ".[dev]"
    journeyreplay record recordings/ride.jsonl --duration 600
    journeyreplay summary recordings/ride.jsonl

## Status
- [x] Record delay and disconnections
- [ ] Record download speed
- [ ] Replay through a local proxy
- [ ] HTML report

## Related tools
Mahimahi and Toxiproxy also emulate poor networks. This project focuses on an easy
record, replay and report workflow.
