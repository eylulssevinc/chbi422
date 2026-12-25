# Restored campaign restart — checked 24 December 2026

Both campaigns can continue in their restored output directories. This is a
continuation of the saved campaign results, not a checkpoint of an interrupted
AlphaFold optimization or sequence-validation step.

## Scheduler and restored snapshot

| Campaign | Previous job | Scheduler state | Elapsed | Saved relaxed trajectories | Accepted designs |
|---|---|---|---|---:|---:|
| Minibinder A | 2317608 | FAILED, exit 1:0 | 2d 8h 14m 49s | 20 | 0 |
| Peptide A | 2317611 | FAILED, exit 1:0 | 2d 8h 30m 11s | 22 | 0 |

Both previous jobs had unlimited wall time. No jobs were active for this account
when checked. The saved logs stop during work without a final exception or
completion message. Slurm gives no specific failure reason, so the restored
logs do not establish that cleanup caused the failures. Any results generated
after the backup was taken are not recoverable from this snapshot alone.

The minibinder log contains 79 started attempts: 20 relaxed, 30 low-confidence,
28 clashing, and an unfinished attempt `MORC2_patchA_mini_l86_s260183` whose last
saved log line is optimization step 31. It has no saved trajectory PDB.

The peptide log contains 57 started attempts: 22 relaxed, 25 low-confidence,
9 clashing, and one unrelaxed-only structure:
`Trajectory/MORC2_patchA_peptide_pilot_l15_s788554.pdb`. That last structure parses
correctly but has no relaxed PDB or trajectory-statistics row. It is preserved
for potential later reassessment. A normal restart does not automatically finish
its relaxation, MPNN sampling or validation.

All 400 minibinder and 105 peptide MPNN candidates recorded as tested in these
saved logs failed base AF2 validation. Thus the zero accepted counts reflect
recorded filter outcomes; they are not evidence that the Accepted folders were
lost during copying. No filters or design settings were changed during recovery.

## Verification performed

- The current target, advanced and filter JSONs exactly match each campaign's
  original provenance snapshots.
- BindCraft Python source hashes match the original runtime snapshots.
- All four CSVs in each campaign parse with the expected row widths and complete
  final newlines. Relaxed PDB names correspond exactly to trajectory-statistics
  rows: 20 minibinder and 22 peptide records.
- All 42 relaxed PDBs and the one unrelaxed-only peptide PDB passed strict parsing,
  finite-coordinate and chain-length checks: 538 target residues and the expected
  binder length.
- All seven required AF2 NPZ files passed ZIP member CRC checks after restoration.
- The full non-GPU setup check reports zero failures, including the frozen
  reference checksums. Shell syntax passes and both output locks are available.
- Both restart commands below passed `sbatch --test-only`. This review did not
  submit replacement jobs or change campaign outputs.

## Restart commands

```bash
cd /scratch/esevinc22/chbi422-project/chbi422/designs/bindcraft
mkdir -p logs

sbatch --partition=kutem_gpu --account=kutem --qos=kutem \
  --gres=gpu:tesla_a100:1 --time=0 --job-name=morc2-mini-A-resume \
  run.slurm minibinder A pilot

sbatch --partition=kutem_gpu --account=kutem --qos=kutem \
  --gres=gpu:tesla_a100:1 --time=0 --job-name=morc2-pep-A-resume \
  run.slurm peptide A pilot
```

Keep the existing `design_path`, `binder_name`, settings and campaign folders.
The changed Slurm job names only distinguish the new scheduler logs. Do not
delete CSVs, PDBs or `.bindcraft.lock` to restart; an existing unlocked lock file
is normal. Submit each command once.

In this installed source, existing CSVs are retained and new rows appended.
Saved Accepted PDBs and `Trajectory/Relaxed` PDBs determine the stopping conditions;
previously saved trajectory names are skipped. Each new launch records another
provenance directory. There is no `--resume` flag to add.

The current limits remain 10 accepted sequences or 50 relaxed trajectories per
campaign, whichever is reached first. Therefore the restored campaigns allow
up to 30 additional relaxed minibinder trajectories and 28 additional relaxed
peptide trajectories. Early rejected attempts do not count toward those caps.
Per-process loop counters and elapsed-time messages restart, so use the cumulative
CSV/PDB counts and all scheduler job records for campaign totals.

Each replacement job requests unlimited Slurm wall time, one A100, 16 CPUs and
48 GiB host RAM. The wrapper rechecks GPU initialization at startup. These are
new allocations and recompile models; no in-memory optimization state survives
the old process or the scratch cleanup.
