import argparse
import math
from pathlib import Path

from .recorder import probe, record
from .recording import load, summarize
from .speed import measure_speed

DEFAULT_SPEED_URL = "https://chikki101.github.io/journeyreplay/speedtest.bin"


def positive_seconds(text: str) -> float:
    value = float(text)
    if not (math.isfinite(value) and value > 0):
        raise argparse.ArgumentTypeError("must be a number greater than 0")
    return value


def web_url(text: str) -> str:
    if not text.startswith(("http://", "https://")):
        raise argparse.ArgumentTypeError("must start with http:// or https://")
    return text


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
    speed = commands.add_parser("speed", help="measure download speed once")
    speed.add_argument("--speed-url", type=web_url, default=DEFAULT_SPEED_URL)
    args = parser.parse_args(argv)

    if args.command == "speed":
        result = measure_speed(args.speed_url)
        print("download failed" if result is None else f"{result} kbit/s")
        return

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