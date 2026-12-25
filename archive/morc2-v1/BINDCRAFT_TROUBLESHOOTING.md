# BindCraft startup failures — 19 December 2026

The original jobs stopped in `check_setup.py`, before BindCraft started a design.
All target, hotspot, preset and frozen-reference checks passed.

| Job | Name | State / exit | Elapsed | Requested wall time |
|---|---|---|---|---|
| 2279139 | morc2-mini-smoke | FAILED / 1:0 | 3 seconds | 2 hours |
| 2279144 | morc2-pep-A | FAILED / 1:0 | 2 seconds | Unlimited |
| 2279199 | morc2-mini-smoke | FAILED / 1:0 | 2 seconds | 2 hours |

Each log contained the same 11 failures:

- `colabdesign` and `pyrosetta` were absent from the selected Python environment.
- Seven required AF2 parameter files were absent: models 1–2 PTM and models 1–5 multimer v3. The entire `BindCraft/params` directory was missing.
- `functions/dssp` and `functions/DAlphaBall.gcc` were present but lacked executable permission.

This was an incomplete installation, not a design rejection, GPU-memory error,
hotspot error or timeout. The conda dependency transaction had installed NumPy,
JAX and the other base packages, but the later pip, weight-download and chmod
steps were still missing. An abandoned conda installer (PID 726793) also remained
active after its terminal was closed; it was stopped before installing packages
into that environment.

## Unlimited runtime

`run.slurm` already contained `#SBATCH --time=0` when these failures were
investigated. Live scheduler checks confirmed `kutem_gpu` has unlimited maximum
wall time and a one-hour default; QOS `kutem` had no `MaxWall` value. A scheduler
test of the requested A100 resources with `--time=0` passed without submitting
a job. Job 2279144's accounting record independently confirms unlimited time was
already accepted.

The guide now uses `--time=0` explicitly for both smoke and pilot submissions,
and no longer wraps the direct Python command in a 24-hour `timeout`. An old
command-line `--time=02:00:00` overrides the script and explains the two-hour
limits on the failed minibinder smoke jobs. Editing the script does not modify
an already submitted job.

Accepted-design goals and relaxed-trajectory caps remain unchanged. They do not
bound the number of early failed attempts; unlimited jobs may need manual
cancellation if they repeatedly reject trajectories.

## Repair and verification

The runtime environment is `/home/esevinc22/.conda/envs/BindCraft`; the software
directory is `/scratch/esevinc22/BindCraft`. The repaired installation uses the
audited ColabDesign commit `8fd167defd1b0f98e29f00584ff4f3987e6935dc`, official
RosettaCommons PyRosetta wheels and the official AF2 parameter archive. Both
helper executables have been made executable. The prepared structural reference
and design settings are unchanged.

Installation verification and replacement smoke-job status are recorded below.
A passing setup check alone is not a completed design or evidence of MORC2
binding.

- The complete 5,587,968,000-byte AF2 archive was downloaded and extracted into
  `BindCraft/params` (15 model files). Its MD5 matched the official Google Storage
  metadata: `5cc59a561e80601862948ff36c6b040b`. All seven models required by these
  campaigns pass the project's presence checks.
- ColabDesign 1.1.3 is installed at the audited commit; imports of both
  `mk_afdesign_model` and `mk_mpnn_model` passed.
- DSSP runs and reports `mkdssp version 2.0.4`; DAlphaBall's shared libraries
  resolve. Both executables now have user execute permission.
- GPU validation job **2279373** completed successfully on an NVIDIA
  A100-SXM4-40GB, driver **595.58.03**. JAX **0.6.0** detected `CudaDevice(id=0)`
  and compiled/executed a GPU calculation. The conda JAXlib build is CUDA-enabled
  (`0.6.0`, `cuda126py310hec873cc_200`).
- Shell syntax and all project configuration/reference checks passed.
- PyRosetta **2026.29+releasequarterly.80a0635615** installed successfully from
  RosettaCommons. ColabDesign/PyRosetta imports and `python -m pip check` passed.
- The complete non-GPU setup check now reports **0 failed checks**. Its output is
  saved in `logs/setup-repaired-20261219.log`.

## Replacement smoke job

Peptide patch A smoke job **2279420** was submitted with the existing 20-residue
configuration, one accepted-design goal and one relaxed-trajectory cap:

```bash
sbatch --partition=kutem_gpu --account=kutem --qos=kutem \
  --gres=gpu:tesla_a100:1 --time=0 --job-name=morc2-pep-smoke \
  run.slurm peptide A smoke
```

The log is `logs/morc2-pep-smoke-2279420.log`; outputs and runtime snapshots are
under `/scratch/esevinc22/chbi422-runs/peptide_patchA_smoke/`.

## Smoke outcomes checked 21 December 2026

Live Slurm accounting and the saved outputs show:

| Job | Campaign | Slurm outcome | Elapsed | Result |
|---|---|---|---|---|
| 2279420 | Peptide A smoke | COMPLETED, exit 0:0, unlimited time | 53m12s | One relaxed trajectory; both tested MPNN sequences failed base AF2 filters; zero accepted designs |
| 2279918 | Minibinder A smoke | TIMEOUT, two-hour time limit | 2h00m03s | Two clashing trajectories and one low-confidence trajectory; a fourth attempt was interrupted; zero relaxed or accepted designs |

Both jobs passed installation/GPU preflight and ran AF2 optimization. The peptide
job exercised trajectory relaxation and MPNN/AF2 reassessment, but its sequences
failed pLDDT, i_pTM and i_pAE checks before downstream interface scoring. The
minibinder job did not reach relaxation or MPNN validation. Thus neither run
demonstrates an accepted binder or full execution of every scoring branch.

The peptide log's final "2 trajectories" message reflects the loop counter;
the actual output contains one trajectory record and one relaxed trajectory.
The minibinder's two-hour submission override caused the timeout despite the
script's unlimited default.

On 21 December, the full non-GPU setup check again reported zero failures,
`pip check` found no broken requirements, and shell syntax passed. Both pilot
output directories were absent, so the commands below begin separate new
campaigns. Their advanced settings differ from the matching smoke settings only
in `max_trajectories` (1 to 50); target lengths expand to the declared ranges and
the accepted-design goals increase to 10.

Both following commands passed `sbatch --test-only` using the live partition and
QOS configuration; no pilot jobs were submitted during this review:

```bash
cd /scratch/esevinc22/chbi422-project/chbi422/designs/bindcraft
mkdir -p logs

sbatch --partition=kutem_gpu --account=kutem --qos=kutem \
  --gres=gpu:tesla_a100:1 --time=0 --job-name=morc2-mini-A \
  run.slurm minibinder A pilot

sbatch --partition=kutem_gpu --account=kutem --qos=kutem \
  --gres=gpu:tesla_a100:1 --time=0 --job-name=morc2-pep-A \
  run.slurm peptide A pilot
```

These request one A100, 16 CPUs and 48 GiB host RAM each, without a Slurm wall-time
limit. Existing design filters, 10-accepted-design goals and 50-relaxed-trajectory
caps remain active. Monitor early output because the minibinder's later stages
and post-filter sequence interface scoring remain untested by these smoke jobs.
