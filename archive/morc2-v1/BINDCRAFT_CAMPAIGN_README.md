# MORC2 BindCraft campaigns

Prepared 19 December 2026 from the project PDF, repository README, reference-v1 handoff/reports/maps, prepared coordinates and installed BindCraft source. The user requested **both** 60–90 aa minibinders and 15–25 aa peptides as separate campaigns. No designs, installations or scheduler submissions were performed during this setup.

**Subsequent startup repair:** three submitted jobs failed before design because installation was incomplete. See [the diagnosis and repair record](TROUBLESHOOTING.md). The launch commands below now request unlimited wall time, as requested by the user.

**Restored after scratch cleanup:** see [the 24 December restart audit and commands](RESTORE_RESTART.md). The restored pilot campaigns contain 20 relaxed minibinder trajectories and 22 relaxed peptide trajectories. Continuing in the same output directories preserves these results; interrupted optimization steps are not checkpointed.

## Review of work completed

The reference is suitable for an initial design pilot. Its checksum manifest passes. The existing records report 21 preparation checks and four ChimeraX round trips; this setup additionally verifies the input residue mask and hotspot identities. It does not repeat the full SASA analysis.

- The design target is WT 5OF9 chain B, with 538 observed residues: 1–510, 519–528 and 534–551. Use its protein-only PDB as provided. Missing loops are documented, not reconstructed; SEQRES does not make BindCraft model them.
- Patch A (`B15,B18,B21,B24`) is the primary hypothesis. Y18 has experimental mutational support. The prepared patch loses 312.4 of 325.6 Å² of solvent-accessible area to the native partner, about 96%.
- Patch B (`B207,B208,B227`) is a useful alternative part of the native footprint, with 220.2 of 366.5 Å² buried, about 60%. It is farther from ANP, but varies more across structures. It is a comparison surface, not a negative specificity control.
- The native dimer, cofactor-containing monomer, numbering maps and newer conformational references provide the needed assessment context. No binder generation or independent binder prediction has yet been done.
- The disease rationale is a hypothesis: the HSP90-inhibitor study motivates testing MORC2 stability, but does not demonstrate that an interface binder will cause degradation. Binding, blocking N-terminal engagement, degradation and anticancer activity are distinct outcomes.
- The project PDF explicitly allows mini-binders as well as peptides, and asks for a bounded design panel and independent reassessment. Both formats therefore fit the assignment, provided their settings and conclusions remain separate.

Keep `reference-v1` unchanged. The source target chain is B; BindCraft normally writes the target as **A** and the designed binder as **B**. Do not confuse the generated binder B with the reference target B. Use sequence/structure correspondence and the residue map, especially after the missing loops.

## Folder layout and Git

Neither repository needs moving, copying into the other, a submodule, nor a symlink:

```text
/scratch/esevinc22/BindCraft/                       # software, external weights
/scratch/esevinc22/chbi422-project/chbi422/         # project Git repository
    reference-v1/                                # frozen structural reference
    designs/bindcraft/                           # these configurations and scripts
/scratch/esevinc22/chbi422-runs/                   # generated results, outside Git
```

The target JSON files connect the folders through absolute paths. Commit the small settings, scripts, this guide and `setup_review.json`. Keep conda environments, AF2 weights and bulk trajectories outside the project repository. Later commit a curated shortlist and compact analysis tables. The `.gitignore` also excludes local launch logs. Nothing was committed or pushed by this setup.

Absolute paths describe this server. On another machine, update `starting_pdb` and `design_path` in the target JSONs, and set `MORC2_PROJECT_DIR`, `BINDCRAFT_DIR`, `BINDCRAFT_ENV` and `MORC2_CONDA_SH` for the launch script. Moving an installed conda environment is unnecessary.

## Recommended first campaigns

| Campaign | Length | Target hotspots | Advanced file | Filter file |
|---|---|---|---|---|
| Minibinder A | 60–90 | B15,B18,B21,B24 | `minibinder_pilot.json` | `default_filters.json` |
| Minibinder B | 60–90 | B207,B208,B227 | `minibinder_pilot.json` | `default_filters.json` |
| Peptide A | 15–25 | B15,B18,B21,B24 | `peptide_pilot.json` | `peptide_filters.json` |
| Peptide B | 15–25 | B207,B208,B227 | `peptide_pilot.json` | `peptide_filters.json` |

Run A first for each format. Run the matching B campaign with the same settings and budget for an interpretable comparison. Length bounds are inclusive. Peptide presets strongly favor helices; these are linear, structured peptide hypotheses, not a general flexible/cyclic peptide search. The target patch's own secondary structure does not dictate the binder's secondary structure.

Each pilot aims for **10 accepted sequences**, with **50 relaxed trajectories** as an additional stopping condition. A smoke run uses A, a fixed length (70 aa minibinder or 20 aa peptide), a goal of one accepted sequence and a limit of one relaxed trajectory. Both now request **unlimited wall time**, as requested by the user. A smoke run can end successfully with no accepted design; it checks execution, not binding success.

`run.slurm` uses `#SBATCH --time=0`, which [requests no Slurm wall-time limit](https://slurm.schedmd.com/sbatch.html#OPT_time). Removing the directive would instead use the partition's default. On 19 December 2026 the live `kutem_gpu` partition reported `MaxTime=UNLIMITED` and `DefaultTime=01:00:00`; the `kutem` QOS had no `MaxWall` value, and `sbatch --test-only --time=0` accepted the requested A100 resources. The failed peptide job 2279144 already had `TimeLimit=UNLIMITED`. Command-line options override script directives: an old `--time=02:00:00` submission still imposes two hours. Use `--time=0` explicitly as shown below. The accepted-design and relaxed-trajectory limits remain active; wall time does not change the loss function or quality filters.

The installed `check_n_trajectories()` counts PDBs in `Trajectory/Relaxed`. Thus `max_trajectories` **does not cap all attempted trajectories**; early failures do not count toward it. With unlimited wall time there is no hard GPU-hour ceiling, and repeated early failures can continue indefinitely. Inspect smoke and A results before starting the remaining campaigns, and record cumulative GPU-hours for the project's compute-budget report. The original 24-hour pilot/2-hour smoke proposal in `setup_review.json` is a historical setup record, superseded by this runtime choice.

Ten sequences may include multiple MPNN variants of the same backbone. Count unique trajectories and cluster interfaces when selecting the final panel. A small course-project pilot is not equivalent to the larger experimental campaigns recommended by the BindCraft authors.

## Advanced settings and rationale

The installed BindCraft commit is `7713aa0d0d351e4117a8befeb8541f3a8ebd3368`, matching the source version audited in reference-v1.

| Setting | Minibinder | Peptide | Reason |
|---|---|---|---|
| Base preset | `default_4stage_multimer.json` | `peptide_3stage_multimer.json` | Match the candidate format |
| `use_multimer_design` | true | true | Standard multimer design with monomer-model complex reassessment |
| `design_algorithm` | 4stage | 3stage | Preserve tested optimization schedules |
| `sample_models` | true | true | Retain model sampling |
| `weights_helicity` | −0.3 | 0.95 | Actual installed preset values; do not invent a helix-only minibinder objective |
| `use_rg_loss` | true | false | Globular minibinder versus peptide geometry |
| `predict_initial_guess` | false | true | Peptide preset already uses pose initialization; record its bias |
| `predict_bigbang` | **true** | false | Minibinder complexes contain 598–628 residues; most exceed the upstream 600-residue guideline |
| `rm_template_seq_design/predict` | false | false | Start with the observed target conformation; these settings do not make the target perfectly rigid |
| `rm_template_sc_design/predict` | false | false | Retain target side-chain template information |
| `enable_mpnn` | true | true | Already enabled in both base presets |
| `mpnn_fix_interface` | true | true | Preserve the hallucinated interface during initial MPNN redesign |
| `num_seqs` | 20 | 10 | Keep the base sampling counts |
| `max_mpnn_sequences` | 2 | 2 | Limit accepted close variants per trajectory |
| `sampling_temp` | 0.1 | 0.1 | Preserve base MPNN temperature |
| `num_recycles_design/validation` | 1 / 3 | 1 / 3 | Preserve base settings; minibinder beta optimization can raise design recycles to 3 |
| `omit_AAs`, `force_reject_AA` | C, **true** | C, true | Avoid unintended cysteine-dependent designs in these linear campaigns |
| `max_trajectories` | 50 | 50 | Relaxed-trajectory limit; see wall-time caveat above |
| `enable_rejection_check` | **false** | **false** | Use the declared pilot budget without an acceptance-rate early stop |

Other loss weights remain as shipped. The minibinder `predict_bigbang` setting initializes atomic positions from the designed complex; its reassessment is still conditioned by the generated geometry even with `predict_initial_guess=false`. Treat BindCraft validation as internal consistency, and reserve independent sequence-based prediction for the next phase.

Both configurations turn off animations, keep plots, save MPNN FASTAs, and retain unrelaxed models and binder monomers where the pipeline permits. These choices help diagnosis and later comparison. Some early-failed models are still deleted by upstream code. Trajectory pickles remain disabled. Blank `af_params_dir`, `dssp_path` and `dalphaball_path` use BindCraft's installation-relative defaults; fill them only if these assets live elsewhere.

Do not start with `_flexible` or `_hardtarget` minibinder settings solely to increase pass counts. They change how much the target or prediction is conditioned. `_mpnn` means **redesign the interface too**, not simply enable ProteinMPNN. If the peptide's interface occupies most of its sequence and too few distinct MPNN variants result, a separately named `_mpnn` peptide campaign is a reasonable follow-up; it also changes `num_seqs` from 10 to 50 in this installation. Diagnose before choosing it.

## Filters

The two project filter files are exact copies of the installed standard presets. Start with them unchanged. Important average thresholds are:

| Metric | Minibinder | Peptide |
|---|---:|---:|
| `Average_pLDDT` | ≥0.80 | ≥0.80 |
| `Average_pTM` | ≥0.55 | ≥0.55 |
| `Average_i_pTM` | ≥0.50 | ≥0.40 |
| `Average_i_pAE` | ≤0.35 | ≤0.30 |
| `Average_Surface_Hydrophobicity` | ≤0.35 | ≤0.50 |
| `Average_ShapeComplementarity` | ≥0.60 | ≥0.55 |
| `Average_n_InterfaceResidues` | ≥7 | ≥4 |
| `Average_n_InterfaceHbonds` | ≥3 | ≥1 |
| `Average_n_InterfaceUnsatHbonds` | ≤4 | ≤3 |
| `Average_Hotspot_RMSD` | ≤6 Å | ≤3 Å |
| `Average_Binder_pLDDT` (alone) | ≥0.80 | ≥0.80 |
| `Average_Binder_RMSD` (alone vs designed) | ≤3.5 Å | ≤2.5 Å |

The files also contain per-model thresholds, energy, area, amino-acid composition and loop filters. Read the complete JSON when modifying a metric. For example, minibinder shape complementarity has an average threshold of 0.60 but individual complex-model thresholds of 0.55. Both must pass. `higher=true` accepts values ≥ the threshold; `higher=false` accepts values ≤ it; `threshold=null` disables that check. JSON uses lowercase `true`, `false` and `null`.

Confidence is on a 0–1 scale. BindCraft's PAE metrics are normalized (documented as division by 31), so 0.35 is not 0.35 Å. `i_pTM` and Rosetta `dG` are not measured affinity or proof of inhibition. The stock `dSASA≥1` filter mainly requires nonzero burial; it does not establish useful native-interface coverage.

**`Hotspot_RMSD` does not measure hotspot engagement.** In this source it is the unaligned binder RMSD between the initial trajectory and the reassessed complex. A binder can stay in an unintended pose and pass. Also, the shipped `Relaxed_Clashes` thresholds are null; early geometric checks are not a substitute for inspecting final clashes.

Add a separate project-specific assessment after generation:

1. Measure actual target–binder heavy-atom contacts within 5 Å using the mapped input numbering. A defensible predeclared priority rule is Y18 plus at least one of T15/T21/T24 for A, and at least two of M207/D208/E227 for B. Label this a geometric selection rule, not a validated binding criterion. Retain borderline cases in the analysis rather than hiding them.
2. Fit the generated target (normally A) to reference **B**, applying the same transform to the binder. Restore native partner **A** and quantify overlap with its footprint/volume. Overlap with the native partner is the desired competition hypothesis; clashes with the target itself are undesirable.
3. Restore ANP, Mg and Zn from the cofactor reference. Reject serious cofactor penetration and poses relying on the unresolved loops, artificial exposed ends or implausible target rearrangement. Original BindCraft does not explicitly design these ligands.
4. Independently reassess with biological MORC2 1–551 plus binder sequence, without the designed binder pose or hotspot restraints. Use the 551-residue biological FASTA, not the 538-position diagnostic observed sequence. Explicitly distinguish any matched 538-position control. Use multiple seeds for finalists and evaluate both convincing and poor designs.
5. Use MORC3/MORC4 or another justified related-protein control, plus a small matched shuffled/unmodified control panel where appropriate. Patch B alone is not a specificity test. The current structures cannot establish full-length/DNA accessibility.

If peptide failures are dominated by isolated-binder confidence/RMSD despite convincing complexes, an induced-fit follow-up may relax those specific tests. Keep it in a new campaign and change every relevant `Average_`, `1_`, `2_`, etc. entry. Do not silently relax only the average. Avoid `no_filters.json`; `peptide_relaxed_filters.json` disables several physical checks, so use it only as an explicitly exploratory follow-up with independent assessment.

## Installation status and repair

**Historical initial-review status:** `/home/esevinc22/.conda/envs/BindCraft/bin/python` was Python 3.10.22, with no JAX, JAXlib, ColabDesign, PyRosetta, NumPy or BioPython. `BindCraft/params` was absent and the supplied DSSP/DAlphaBall files lacked executable permission. See [the subsequent repair record](TROUBLESHOOTING.md) for current verification; the commands below document how to complete an incomplete environment. A different completed environment can be selected with `BINDCRAFT_ENV`.

The upstream installer assumes the new environment is at `$(conda info --base)/envs/BindCraft`, whereas this account's environment is under `/home/esevinc22/.conda/envs/BindCraft`. Avoid blindly rerunning the create-environment step. The following commands adapt its dependency list and address the environment by its actual prefix. Skip completed steps after checking the installation; do not start another install into an environment with an active installer. A compatible NVIDIA driver and GPU-enabled JAX must be verified on the compute node.

```bash
source /opt/ohpc/pub/compiler/conda3/latest/etc/profile.d/conda.sh
conda activate /home/esevinc22/.conda/envs/BindCraft

conda install -p /home/esevinc22/.conda/envs/BindCraft \
  --solver=libmamba --strict-channel-priority --override-channels \
  -c conda-forge -c nvidia \
  python=3.10 pip git pandas matplotlib 'numpy<2.0.0' biopython scipy pdbfixer \
  seaborn libgfortran5 tqdm jupyter ffmpeg fsspec py3dmol \
  chex dm-haiku 'flax<0.10.0' dm-tree joblib ml-collections \
  immutabledict optax 'jax>=0.4,<=0.6.0' \
  'jaxlib>=0.4,<=0.6.0=*cuda*' cuda-nvcc cudnn

# Pin the ColabDesign version whose preprocessing was audited in reference-v1.
python -m pip install --no-deps \
  'git+https://github.com/sokrypton/ColabDesign.git@8fd167defd1b0f98e29f00584ff4f3987e6935dc'
python -m pip install pyrosetta \
  --find-links https://west.rosettacommons.org/pyrosetta/quarterly/release.cxx11thread.serialization

cd /scratch/esevinc22/BindCraft
mkdir -p params
wget -c -O params/alphafold_params_2022-12-06.tar \
  https://storage.googleapis.com/alphafold/alphafold_params_2022-12-06.tar
tar -tf params/alphafold_params_2022-12-06.tar > /dev/null
tar -xf params/alphafold_params_2022-12-06.tar -C params
chmod u+x functions/dssp functions/DAlphaBall.gcc
```

Stop on any failed installation command. If the conda solve cannot detect a compatible CUDA driver on the login host, perform the GPU-dependent environment check/solve in an allocated GPU session or follow the cluster's CUDA instructions; do not guess a `CONDA_OVERRIDE_CUDA` value. The environment remains unverified until imports and JAX GPU initialization succeed. Weight presence checks alone do not prove that the arrays load correctly; the smoke run tests that.

Installation can take tens of minutes, and a ten-minute period with no new terminal output does not establish a hang. There is no measured installation-time estimate for this machine. Inspect the last status line:

| Terminal status | Meaning / next action |
|---|---|
| `Collecting package metadata` | Downloading or processing repository indexes; first-time indexes can be large. |
| `Solving environment` | Searching compatible versions; CUDA/JAX constraints can make this slow. |
| `Proceed ([y]/n)?` | Waiting for your response. Type `y` and Enter to approve the listed package transaction. |
| Downloading / extracting / verifying / executing transaction | Installing packages; shared storage or large CUDA packages can dominate time. |

The checked conda configuration already uses **libmamba**, with flexible channel priority. The command above now explicitly keeps libmamba, pins Python 3.10, limits channels to the two listed, and requests strict priority to reduce the search space. These are per-command options; no global conda settings were changed. Strict priority can expose an unsatisfiable dependency set, so it is a diagnostic improvement rather than a guaranteed fix. See [Conda's solver performance advice](https://conda.github.io/conda-libmamba-solver/user-guide/performance/).

If the existing install is progressing, let it finish; do not start another install into the same environment. If a retry is needed while it is still collecting metadata or solving, interrupt that command first with Ctrl-C, wait for the shell prompt, then use the revised command. Do not interrupt an executing transaction just to change solver flags. The assistant's sandbox cannot inspect the separate interactive terminal process, so the final terminal lines are needed to distinguish these cases; the environment history alone cannot reveal the current stage.

## Validate and launch

Use **one A100 in `kutem_gpu`**. Two GTX 1080 Ti cards do not pool their VRAM for a single BindCraft trajectory. T4 is a less suitable first choice for this 538-residue target. The A100's actual memory capacity was not measured here; the job records `nvidia-smi`. `--mem` requests CPU RAM, not GPU VRAM. A100 is not an automatic guarantee against an out-of-memory error.

The account/QOS `kutem` and GPU name below match the local SLURM configuration and the user's existing submission example. The wrapper requests 16 CPUs and 48 GiB host RAM, below the partition's 3,800 MiB/CPU cap. Change resources if your account policy requires it. No queue availability or account entitlement was tested here.

```bash
cd /scratch/esevinc22/chbi422-project/chbi422/designs/bindcraft
mkdir -p logs

# Works without the scientific dependencies; checks all six target configs.
python3 check_setup.py --config-only

# Run after completing installation. This does not require a GPU.
/home/esevinc22/.conda/envs/BindCraft/bin/python check_setup.py

# Run each smoke job before its matching pilots.
sbatch --partition=kutem_gpu --account=kutem --qos=kutem \
  --gres=gpu:tesla_a100:1 --time=0 \
  --job-name=morc2-mini-smoke run.slurm minibinder A smoke

sbatch --partition=kutem_gpu --account=kutem --qos=kutem \
  --gres=gpu:tesla_a100:1 --time=0 \
  --job-name=morc2-pep-smoke run.slurm peptide A smoke
```

The wrapper validates imports and JAX GPU visibility on the allocated node before design, snapshots the exact JSON files and software environment, records source hashes and GPU information, and prevents two wrapper jobs from writing to the same campaign directory. It uses an explicit BindCraft path, avoiding reliance on SLURM's copied-script location.

After inspecting the smoke logs, start the A pilots:

```bash
sbatch --partition=kutem_gpu --account=kutem --qos=kutem \
  --gres=gpu:tesla_a100:1 --time=0 --job-name=morc2-mini-A \
  run.slurm minibinder A pilot

sbatch --partition=kutem_gpu --account=kutem --qos=kutem \
  --gres=gpu:tesla_a100:1 --time=0 --job-name=morc2-pep-A \
  run.slurm peptide A pilot
```

For the B comparisons, use the same commands with job names ending `-B` and arguments `minibinder B pilot` / `peptide B pilot`. The script requests unlimited wall time for each job. Do not count smoke outputs in the matched A/B pilot comparison.

The underlying minibinder A command, for an already activated environment **inside an existing GPU allocation**, is:

```bash
cd /scratch/esevinc22/BindCraft
python -u bindcraft.py \
  --settings /scratch/esevinc22/chbi422-project/chbi422/designs/bindcraft/settings_target/minibinder_patch_A_pilot.json \
  --filters /scratch/esevinc22/chbi422-project/chbi422/designs/bindcraft/settings_filters/default_filters.json \
  --advanced /scratch/esevinc22/chbi422-project/chbi422/designs/bindcraft/settings_advanced/minibinder_pilot.json
```

For peptide A use `peptide_patch_A_pilot.json`, `peptide_filters.json` and `peptide_pilot.json`. Prefer the wrapper to retain provenance and its output-directory lock. Do not run the direct command concurrently with a wrapper targeting the same output. Do not launch design on a login node.

## Updating settings and reading results

Each target JSON is complete. Edit **only** the project copies. The `reference-v1/configs/*_target_fragment.json` files contain three input fields and are not complete launch settings. For example:

```bash
cd /scratch/esevinc22/chbi422-project/chbi422/designs/bindcraft
python3 - <<'PY'
import json
from pathlib import Path
p = Path('settings_target/minibinder_patch_A_pilot.json')
cfg = json.loads(p.read_text())
cfg['number_of_final_designs'] = 10
cfg['lengths'] = [60, 90]
p.write_text(json.dumps(cfg, indent=2) + '\n')
PY
python3 check_setup.py --config-only
```

Use `settings_target/<format>_patch_<A|B>_pilot.json` for hotspots, length, output path and accepted goal; use `settings_advanced/<format>_pilot.json` for sampling and relaxed-trajectory caps; use `settings_filters/*.json` for thresholds. A `seed` key is not supported by these target settings: the pipeline randomly samples seeds and records them in design names and trajectory statistics. Exact rerunning of a specified seed would require an explicit supported code change, not an invented JSON key.

Before launching a changed protocol, give it a new `binder_name` and **new `design_path`**, and save distinctly named config copies. The supplied wrapper selects the six named baseline configs; adapt its paths deliberately or use the explicit Python command for extra campaigns. Do not mix different thresholds/length regimes in one output directory. `setup_review.json` is a setup-time record; per-launch snapshots are the authoritative record after edits. The preset-equality check deliberately flags modified filter copies so changes are visible.

Outputs are under `/scratch/esevinc22/chbi422-runs/<format>_patch<A|B>_<stage>/`:

- `trajectory_stats.csv`: attempted trajectories reaching the pipeline's reporting stage, seeds, lengths and trajectory metrics; use the run log as well when accounting for crashes/timeouts.
- `mpnn_design_stats.csv`: completed candidate scoring and filter outcomes. Early AF2 failures are also summarized in `failure_csv.csv`, so this CSV alone is not the complete attempt denominator.
- `failure_csv.csv`: which checks fail; inspect this before relaxing filters.
- `Accepted/`: candidates passing the configured internal filters, still awaiting project-specific assessment.
- `final_design_stats.csv` and `Accepted/Ranked/`: populated/reranked when the accepted-design goal is reached. They may remain empty if the run hits its trajectory or time budget first.
- `provenance/`: per-launch settings, source hashes, conda/pip records, GPU information and run log.

Monitor with `squeue -u "$USER"` and `tail -f logs/<job-name>-<job-id>.log`; stop an unwanted job with `scancel <job-id>`. A timeout can interrupt an in-progress trajectory; upstream continuation is not an exact mid-trajectory checkpoint. Inspect the log and CSVs before resubmitting. If early filters repeatedly reject designs, examine the intended binding site and target geometry first. Compare formats using pass rate, unique backbones, actual hotspot engagement, native-partner overlap and independent reassessment, not raw ipTM ranking across lengths.

## Sources

- [Project instructions](../../Project_instructions.pdf) and [preparation report](../../reference-v1/PREPARATION_REPORT.md).
- [Douse et al., 2018](https://www.nature.com/articles/s41467-018-03045-x): Y18A, N-terminal dimerization and HUSH silencing.
- [Yang et al., 2022](https://onlinelibrary.wiley.com/doi/full/10.1002/ctm2.825): HSP90 inhibitors, MORC2 stability and the disease rationale.
- [BindCraft design guide](https://github.com/martinpacesa/BindCraft/wiki/De-novo-binder-design-with-BindCraft): format-specific presets and interpretation.
- [Installed BindCraft source version](https://github.com/martinpacesa/BindCraft/tree/7713aa0d0d351e4117a8befeb8541f3a8ebd3368): exact settings, filtering, chain assumptions and stopping behavior checked locally.
- [Audited ColabDesign parameter loader](https://github.com/sokrypton/ColabDesign/blob/8fd167defd1b0f98e29f00584ff4f3987e6935dc/colabdesign/af/alphafold/model/data.py): AF2 weight path conventions.
