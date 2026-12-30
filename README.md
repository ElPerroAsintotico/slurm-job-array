# Twelve tasks, one Slurm array

Twelve overlapping intervals contain **203 prime entries and 160 distinct primes**. Each interval can be processed independently. The final count depends on two things: every task finishing successfully and the merge removing duplicates.

```mermaid
flowchart LR
    A["Login node: sbatch"] --> B["Array 0–11"]
    B --> C["Task 0: [2, 50)"]
    B --> D["Task 7: [300, 400)"]
    B --> E["10 other tasks"]
    C --> F["12 files on shared storage"]
    D --> F
    E --> F
    F -->|afterok| G["Merge: 160 primes"]
```

## Run on a laptop

```sh
python3 workflow.py local
# 203 entries → 160 distinct primes
```

This runs the same worker and merge functions sequentially in a temporary directory. Python 3.11+ is sufficient.

## Run on a cluster

From a shared directory with Python and Slurm available on the compute nodes:

```sh
bash submit.sh 4
```

The script makes a separate directory for each run, copies the worker there and submits `--array=0-11%4`. The `%4` caps concurrency. Slurm decides how many tasks can actually run and where to place them. Each requests one CPU.

`SLURM_ARRAY_TASK_ID` selects an interval. Task 7 writes 16 primes to `primes_7.txt`. Each task has separate output and error logs. The second submission uses `--dependency=afterok:<array_id>` so the scheduler can release the merge as soon as the full array succeeds.

## Follow one execution

The original orchestrator scanned five files across three directories. It put every interval on a line of `work_items.txt`. Array indices start at zero, so task 7 read line eight. In this example you can see that same entry directly in `RANGES[7]` in [workflow.py](workflow.py).

```sh
# Inspect the worker without submitting anything to a cluster.
run=$(mktemp -d)
python3 workflow.py worker "$run" 7
wc -l "$run/primes_7.txt"    # 16
head -n 3 "$run/primes_7.txt"    # 307, 311, 313
```

On a cluster, [submit.sh](submit.sh) prints the array ID and run directory. Enter that ID when prompted below. `squeue` shows queued and running work; `sacct` needs Slurm accounting enabled.

```sh
read -r array_id
squeue --array --jobs="$array_id"
sacct --jobs="$array_id" --format=JobID,State,ExitCode,Elapsed
```

With four free CPUs and equal task lengths, twelve tasks would finish in three rounds. In practice the scheduler can fill an idle slot as soon as one worker exits. The workers never have to agree on a round or wait for their neighbours.

Task 0 covers `[2, 50)` and task 5 covers `[2, 100)`. The first 15 primes therefore appear twice even when everything runs perfectly. Deduplication belongs in the merge, where all intervals are visible.

## If a task fails

Inspect its `task-<array_id>-<task_id>.err` log and correct the problem before submitting a fresh run. The merge reads every expected filename explicitly. A missing output raises an error even if the merge is run by hand. [The test](test_workflow.py) deliberately withholds task 0.

This compact version keeps the twelve intervals from our coursework, inlines the input manifest and uses trial division up to the square root. The workload is deliberately small; it illustrates scheduling and dependencies without claiming a speedup.
