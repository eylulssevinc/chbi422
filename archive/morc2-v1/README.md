# Retired MORC2 campaign — preserved unchanged

This directory holds the project's first target exactly as it stood when the
campaign was retired on 25 December 2026. Nothing here has been edited. For the
compact account of what was run and why it was retired, read
[`docs/MORC2_POSTMORTEM.md`](../../docs/MORC2_POSTMORTEM.md).

| Path | What it is |
|---|---|
| `reference-v1/` | The frozen prepared reference: 5OF9 chain B as a design target, native dimer and cofactor references, numbering maps, patch analysis, ChimeraX views, validation results, checksums and the scripts that produced them |
| `BINDCRAFT_CAMPAIGN_README.md` | The original campaign setup and launch guide |
| `BINDCRAFT_TROUBLESHOOTING.md` | The 19 December installation failure, its diagnosis and the verified repair |
| `BINDCRAFT_RESTORE_RESTART.md` | The 24 December restart review after both long jobs terminated |
| `bindcraft_setup_review.json` | Machine-readable setup review |
| `settings/settings_target/` | The six MORC2 target settings, patches A and B, peptide and minibinder, smoke and pilot |

The design outputs themselves are not in the repository; they are under
`/scratch/esevinc22/chbi422-runs/` in `minibinder_patchA_pilot`,
`peptide_patchA_pilot` and the two matching smoke directories.

The paths inside these files point at the old repository layout
(`reference-v1/`, `designs/bindcraft/`). They are left as written, because
correcting them would make the record disagree with the runs it describes.

## What was carried forward

The machinery, not the choices. `scripts/` and `methods/` in the current
repository are rewrites of this work made target-agnostic: the numbering-map
discipline, the burial and exposure measurements, the provenance and checksum
scaffolding, and the Slurm launcher design. The hotspot rationale, binder length
window and filter thresholds were dropped, because they were tuned against a
target the current analysis says was mis-selected.
