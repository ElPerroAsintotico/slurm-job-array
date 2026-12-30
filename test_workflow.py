from pathlib import Path
from tempfile import TemporaryDirectory

from workflow import RANGES, merge, worker


def test_merge_requires_every_file_and_deduplicates() -> None:
    with TemporaryDirectory() as directory:
        run = Path(directory)
        for task in reversed(range(1, len(RANGES))):
            worker(run, task)
        try:
            merge(run)
        except FileNotFoundError:
            assert not (run / "merged.txt").exists()
        else:
            raise AssertionError("The merge accepted an incomplete array")

        worker(run, 0)
        assert merge(run) == (203, 160)
        values = list(map(int, (run / "merged.txt").read_text().split()))
        assert values == sorted(set(values))
        assert values[0] == 2 and 1097 in values and 1100 not in values
