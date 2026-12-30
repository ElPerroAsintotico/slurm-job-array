"""One independent prime search per half-open range, then a single merge."""

import argparse
from math import isqrt
from pathlib import Path
from tempfile import TemporaryDirectory

RANGES = (
    (2, 50),
    (100, 200),
    (500, 600),
    (200, 300),
    (1000, 1100),
    (2, 100),
    (400, 500),
    (300, 400),
    (600, 700),
    (1050, 1150),
    (50, 150),
    (700, 800),
)


def worker(run: Path, task: int) -> None:
    """The array index owns exactly one input and one output."""
    start, stop = RANGES[task]
    primes = [
        n for n in range(start, stop) if all(n % d for d in range(2, isqrt(n) + 1))
    ]
    (run / f"primes_{task}.txt").write_text("".join(f"{n}\n" for n in primes))


def merge(run: Path) -> tuple[int, int]:
    """Read the manifest in full. A glob could silently miss a failed task."""
    entries = [
        int(value)
        for task in range(len(RANGES))
        for value in (run / f"primes_{task}.txt").read_text().split()
    ]
    unique = sorted(set(entries))
    (run / "merged.txt").write_text("".join(f"{n}\n" for n in unique))
    return len(entries), len(unique)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("local")
    commands.add_parser("size")
    commands.add_parser("merge").add_argument("run", type=Path)
    task = commands.add_parser("worker")
    task.add_argument("run", type=Path)
    task.add_argument("index", type=int, choices=range(len(RANGES)))
    args = parser.parse_args()

    if args.action == "size":
        print(len(RANGES))
        return
    if args.action == "worker":
        worker(args.run, args.index)
        return
    if args.action == "local":
        with TemporaryDirectory() as directory:
            for index in range(len(RANGES)):
                worker(Path(directory), index)
            count, distinct = merge(Path(directory))
    else:
        count, distinct = merge(args.run)
    print(f"{count} entries → {distinct} distinct primes")


if __name__ == "__main__":
    main()
