#!/bin/bash
#SBATCH --job-name=boltzgen
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=0
#SBATCH --output=logs/%x-%j.log
#SBATCH --no-requeue

# Usage: sbatch [resources] run.slurm <campaign-id>
# Campaign ids are the keys of campaigns.json. Submit from methods/boltzgen.
#
# BoltzGen runs a fixed pipeline: design, inverse folding, folding, analysis,
# filtering. It stops when num_designs candidates have been generated and
# filtered to budget, so unlike BindCraft it has a definite end. --time=0 is
# requested anyway so a slow queue cannot truncate it.
#
# Re-running the same campaign with --reuse continues from existing results
# rather than starting over.
set -eo pipefail
PROJECT_DIR="${PROJECT_DIR:-/scratch/esevinc22/chbi422-project/chbi422}"
BOLTZGEN_DIR="${BOLTZGEN_DIR:-/scratch/esevinc22/BoltzGen}"
BOLTZGEN_ENV="${BOLTZGEN_ENV:-/home/esevinc22/.conda/envs/boltzgen}"
RUNS_DIR="${RUNS_DIR:-/scratch/esevinc22/chbi422-runs}"
CONDA_SH="${CONDA_SH:-/opt/ohpc/pub/compiler/conda3/latest/etc/profile.d/conda.sh}"
# Provenance records the project and tool commits, so git must be on PATH.
# Compute nodes do not load it by default.
if ! command -v git >/dev/null 2>&1; then
    source /etc/profile.d/lmod.sh 2>/dev/null || true
    module load git 2>/dev/null || true
fi
source "$CONDA_SH"
conda activate "$BOLTZGEN_ENV"
set -u

campaign="${1:?Usage: sbatch [resources] run.slurm <campaign-id>}"
shift || true
method_dir="$PROJECT_DIR/methods/boltzgen"
registry="$method_dir/campaigns.json"

read -r spec protocol num_designs budget < <(python - "$registry" "$campaign" <<'PY'
import json, sys
data = json.load(open(sys.argv[1]))
name = sys.argv[2]
if name not in data or name.startswith("_"):
    known = ", ".join(k for k in data if not k.startswith("_"))
    sys.exit(f"Unknown campaign {name!r}. Known campaigns: {known}")
e = data[name]
print(e["spec"], e["protocol"], e["num_designs"], e["budget"])
PY
)
spec="$method_dir/$spec"
output="$RUNS_DIR/$campaign"

export PYTHONUNBUFFERED=1
export OMP_NUM_THREADS="${SLURM_CPUS_PER_TASK:-1}"

# Parse the specification and confirm the binding site before spending a GPU on
# it. The annotated mmCIF this writes is the record of what was actually asked
# for; it is kept with the run.
mkdir -p "$output/provenance"
provenance="$output/provenance/$(date -u +%Y%m%dT%H%M%SZ)_${SLURM_JOB_ID:-interactive}"
mkdir -p "$provenance"
boltzgen check "$spec" --output "$provenance/checked"

exec 9>"$output/.boltzgen.lock"
flock -n 9 || { echo "Another job is using $output" >&2; exit 1; }

cp "$spec" "$provenance/design_spec.yaml"
cp "$registry" "$provenance/campaigns.json"
cp "$method_dir/run.slurm" "$provenance/run.slurm"
for extra in "${spec%.yaml}"_site_map.csv; do
    [[ -f "$extra" ]] && cp "$extra" "$provenance/"
done
echo "$campaign" > "$provenance/campaign_id.txt"
python -m pip freeze > "$provenance/pip-freeze.txt"
conda list --explicit > "$provenance/conda-explicit.txt"
nvidia-smi > "$provenance/nvidia-smi.txt"
python - "$BOLTZGEN_DIR" "$provenance" "$PROJECT_DIR" <<'PY'
import json, os, platform, subprocess, sys
from pathlib import Path
boltzgen, dest, project = map(Path, sys.argv[1:4])
def git(*args, cwd):
    try:
        return subprocess.run(['git', *args], cwd=cwd, capture_output=True,
                              text=True, check=True).stdout.strip()
    except Exception as exc:
        return f'unavailable: {exc}'
import boltzgen as pkg
(dest / 'runtime.json').write_text(json.dumps({
    'python': sys.version,
    'platform': platform.platform(),
    'boltzgen_directory': str(boltzgen),
    'boltzgen_module': pkg.__file__,
    'boltzgen_commit': git('rev-parse', 'HEAD', cwd=boltzgen),
    'boltzgen_dirty': git('status', '--porcelain', cwd=boltzgen),
    'slurm_job_id': os.getenv('SLURM_JOB_ID'),
    'project_commit': git('rev-parse', 'HEAD', cwd=project),
    'project_dirty': git('status', '--porcelain', cwd=project),
}, indent=2) + '\n')
PY

boltzgen run "$spec" \
    --output "$output" \
    --protocol "$protocol" \
    --num_designs "$num_designs" \
    --budget "$budget" \
    --devices 1 \
    "$@" 2>&1 | tee "$provenance/run.log"
