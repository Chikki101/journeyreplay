import argparse
import math
from pathlib import Path

from .recorder import probe, record
from .recording import load, summarize


def positive_seconds(text: str) -> float:
    value = float(text)
    if not (math.isfinite(value) and value > 0):
        raise argparse.ArgumentTypeError("must be a number greater than 0")
    return value


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="journeyreplay")
    commands = parser.add_subparsers(dest="command", required=True)
    rec = commands.add_parser("record", help="log network delay to a file")
    rec.add_argument("file", type=Path)
    rec.add_argument("--duration", type=positive_seconds, default=60, help="seconds")
    rec.add_argument("--interval", type=positive_seconds, default=2, help="seconds")
    rec.add_argument("--host", default="1.1.1.1")
    rec.add_argument("--port", type=int, default=443)
    commands.add_parser("summary", help="describe a recording").add_argument("file", type=Path)
    args = parser.parse_args(argv)

    if args.command == "summary":
        if not args.file.exists():
            parser.error(f"{args.file} does not exist")
        for key, value in summarize(load(args.file)).items():
            print(f"{key}: {value}")
        return

    if args.file.exists():
        parser.error(f"{args.file} already exists, choose a new name")
    args.file.parent.mkdir(parents=True, exist_ok=True)
    try:
        record(args.file, args.duration, args.interval,
               lambda: probe(args.host, args.port))
    except KeyboardInterrupt:
        print("Stopped early. Samples so far are saved.")