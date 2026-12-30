#!/usr/bin/env bash
# Run from a directory shared by the login and compute nodes.
set -euo pipefail
cd "$(dirname "$0")"
limit=${1:-4}
[[ $limit =~ ^[1-9][0-9]*$ ]] || { echo "Expected a positive concurrency limit" >&2; exit 2; }
size=$(python3 workflow.py size)
run=$(mktemp -d run.XXXXXXXX)
cp workflow.py "$run/"
cd "$run"

array=$(sbatch --parsable --array="0-$((size-1))%$limit" --ntasks=1 --cpus-per-task=1 \
    --output='task-%A-%a.out' --error='task-%A-%a.err' \
    --wrap='python3 workflow.py worker . "$SLURM_ARRAY_TASK_ID"')
# Federated clusters may return jobid;cluster.
id=${array%%;*}
[[ $id =~ ^[0-9]+$ ]] || { echo "Unexpected sbatch response: $array" >&2; exit 1; }
echo "Array $id in $PWD"
sbatch --dependency="afterok:$id" --output='merge-%j.out' \
    --wrap='python3 workflow.py merge .'
