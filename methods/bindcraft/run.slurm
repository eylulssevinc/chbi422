#!/bin/bash
#SBATCH --job-name=bindcraft
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --time=0
#SBATCH --output=logs/%x-%j.log
#SBATCH --no-requeue

# Usage: sbatch [resources] run.slurm <campaign-id>
# Campaign ids are the keys of campaigns.json, which also names the three
# settings files each campaign uses. Submit from methods/bindcraft.
#
# --time=0 requests unlimited wall time, subject to partition and QOS policy.
# A --time on the command line overrides this directive. The run still stops
# on its own when number_of_final_designs accepted designs or max_trajectories
# relaxed trajectories are reached, whichever comes first.
#
# Paths are explicit because Slurm copies this script to its spool directory.
set -eo pipefail
PROJECT_DIR="${PROJECT_DIR:-/scratch/esevinc22/chbi422-project/chbi422}"
BINDCRAFT_DIR="${BINDCRAFT_DIR:-/scratch/esevinc22/BindCraft}"
BINDCRAFT_ENV="${BINDCRAFT_ENV:-/home/esevinc22/.conda/envs/BindCraft}"
CONDA_SH="${CONDA_SH:-/opt/ohpc/pub/compiler/conda3/latest/etc/profile.d/conda.sh}"
# Provenance records the project and tool commits, so git must be on PATH.
# Compute nodes do not load it by default.
if ! command -v git >/dev/null 2>&1; then
    source /etc/profile.d/lmod.sh 2>/dev/null || true
    module load git 2>/dev/null || true
fi
source "$CONDA_SH"
conda activate "$BINDCRAFT_ENV"
set -u

campaign="${1:?Usage: sbatch [resources] run.slurm <campaign-id>}"
method_dir="$PROJECT_DIR/methods/bindcraft"
registry="$method_dir/campaigns.json"

read -r settings advanced filters < <(python - "$registry" "$campaign" <<'PY'
import json, sys
registry, name = sys.argv[1], sys.argv[2]
data = json.load(open(registry))
if name not in data or name.startswith("_"):
    known = ", ".join(k for k in data if not k.startswith("_"))
    sys.exit(f"Unknown campaign {name!r}. Known campaigns: {known}")
entry = data[name]
print(entry["settings_target"], entry["settings_advanced"], entry["settings_filters"])
PY
)
settings="$method_dir/$settings"
advanced="$method_dir/$advanced"
filters="$method_dir/$filters"

export PYTHONUNBUFFERED=1
export OMP_NUM_THREADS="${SLURM_CPUS_PER_TASK:-1}"
python "$method_dir/check_setup.py" --bindcraft-dir "$BINDCRAFT_DIR" --campaign "$campaign" --gpu

output=$(python -c 'import json,sys; print(json.load(open(sys.argv[1]))["design_path"])' "$settings")
mkdir -p "$output"
exec 9>"$output/.bindcraft.lock"
flock -n 9 || { echo "Another job is using $output" >&2; exit 1; }

provenance="$output/provenance/$(date -u +%Y%m%dT%H%M%SZ)_${SLURM_JOB_ID:-interactive}"
mkdir -p "$provenance"
cp "$settings" "$provenance/target.json"
cp "$advanced" "$provenance/advanced.json"
cp "$filters" "$provenance/filters.json"
cp "$registry" "$provenance/campaigns.json"
cp "$method_dir/run.slurm" "$provenance/run.slurm"
cp "$method_dir/check_setup.py" "$provenance/check_setup.py"
echo "$campaign" > "$provenance/campaign_id.txt"
python -m pip freeze > "$provenance/pip-freeze.txt"
conda list --explicit > "$provenance/conda-explicit.txt"
nvidia-smi > "$provenance/nvidia-smi.txt"
python - "$BINDCRAFT_DIR" "$provenance" "$PROJECT_DIR" <<'PY'
import hashlib, importlib.metadata, json, os, platform, subprocess, sys
from pathlib import Path
bindcraft, dest, project = map(Path, sys.argv[1:4])
files = [bindcraft / 'bindcraft.py'] + sorted((bindcraft / 'functions').glob('*.py'))
def git(*args, cwd):
    try:
        return subprocess.run(['git', *args], cwd=cwd, capture_output=True,
                              text=True, check=True).stdout.strip()
    except Exception as exc:
        return f'unavailable: {exc}'
metadata = {
    'python': sys.version,
    'platform': platform.platform(),
    'bindcraft_directory': str(bindcraft),
    'slurm_job_id': os.getenv('SLURM_JOB_ID'),
    'project_commit': git('rev-parse', 'HEAD', cwd=project),
    'project_dirty': git('status', '--porcelain', cwd=project),
    'source_sha256': {str(p.relative_to(bindcraft)): hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in files},
    'colabdesign_direct_url': importlib.metadata.distribution('colabdesign').read_text('direct_url.json'),
}
(dest / 'runtime.json').write_text(json.dumps(metadata, indent=2) + '\n')
PY

cd "$BINDCRAFT_DIR"
python -u "$BINDCRAFT_DIR/bindcraft.py" \
    --settings "$settings" --filters "$filters" --advanced "$advanced" \
    2>&1 | tee "$provenance/run.log"
