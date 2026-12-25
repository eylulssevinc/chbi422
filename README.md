# CHBI 422 Project 9 — Designing binders against disease-associated protein interfaces

**Group: Eylul Sevinc, Erkmen Erken, Selin Mert**

A multi-target, multi-method binder design campaign. Three protein–protein
interfaces, two generation methods, one shared analysis and provenance
pipeline. The deliverable the brief asks for is a ranked set of computational
design hypotheses and a documented filter cascade; interface occupancy supports
a blocking mechanism and nothing more.

> This repository previously targeted a single interface, MORC2's N-terminal
> dimerisation site. That campaign produced zero designs passing interface PAE
> in roughly three GPU-days and has been retired. The reasoning, the numbers and
> the lessons kept are in [`docs/MORC2_POSTMORTEM.md`](docs/MORC2_POSTMORTEM.md);
> the working material is preserved unchanged under
> [`archive/morc2-v1/`](archive/morc2-v1/).

## Targets

| Target | Interface | Design target | Format | Status |
|---|---|---|---|---|
| [`pa_pb1`](targets/pa_pb1/) | Influenza A PA C-terminal domain / PB1 N-terminal helix | 6SYI chain A | minibinder + peptide | **Primary** |
| [`cbfb_runx1`](targets/cbfb_runx1/) | CBF-beta / RUNX1 Runt domain, inv(16) AML | 1E50 chain D | minibinder | Active |
| [`eif4e`](targets/eif4e/) | eIF4E dorsal groove / 4E-BP1 and eIF4G helix | 3U7X chain A | minibinder | Active |
| [`shoc2`](targets/shoc2/) | SHOC2 concave LRR face / MRAS | — | — | Evaluated, not selected |

Each target directory holds its own README with the disease rationale, the
structures used, the measured interface, the hotspot choice and its reasoning,
and the specificity controls.

### How targets were chosen

The selection filter is in [`docs/TARGET_SELECTION.md`](docs/TARGET_SELECTION.md).
Its load-bearing criterion is that the epitope be **hydrophobic and concave
rather than hydrophilic, flat or charged** — exactly the criterion the retired
MORC2 site failed. Every candidate was measured rather than assumed, with
`scripts/analyze_interface.py`:

| Epitope | Interface residues | Buried | Mean hydropathy | Fraction hydrophobic |
|---|---:|---:|---:|---:|
| PA C-domain vs PB1 (2ZNL) | 30 | 962 A^2 | -0.54 | **0.333** |
| CBF-beta vs Runt (1E50) | 23 | 937 A^2 | -0.60 | **0.348** |
| eIF4E vs 4E-BP1 (3U7X) | 15 | 546 A^2 | -0.53 | **0.333** |
| RUNX1 Runt vs CBF-beta (1E50) | 19 | 961 A^2 | -1.32 | 0.158 |
| SHOC2 vs MRAS (7UPI) | 24 | 794 A^2 | -2.21 | 0.167 |
| SHOC2 vs PP1C (7UPI) | 34 | 1321 A^2 | -2.06 | 0.176 |

Two of the selection report's conclusions were changed by these measurements:
SHOC2 was dropped in favour of eIF4E, and for CBF-beta/RUNX1 the CBF-beta
subunit was chosen over the Runt domain. Both decisions are recorded with their
evidence in the relevant target README.

## Methods

Design methods for compact folded proteins are not interchangeable with methods
for short flexible peptides, and the two generators here fail differently on
purpose.

| Method | What it does | Why it is here |
|---|---|---|
| [BindCraft](methods/bindcraft/) | AlphaFold2 hallucination with induced fit, then ProteinMPNN, then structural assessment | The method the brief names; co-folds the target, so it succeeds and fails on different targets than a fixed-backbone pipeline |
| [BoltzGen](methods/boltzgen/) | All-atom generative design under a specification language, unifying design and structure prediction | A genuinely different objective, and the strongest single parallel bet; covers the peptide modality on the primary target |

Further methods are candidates rather than commitments: RFdiffusion3 (all-atom,
so cofactors can be held in context), beta-pairing targeted RFdiffusion (the one
method matched to a strand-mediated interface), RFpeptides (macrocycles for an
epitope a 55-100 residue scaffold cannot seat), PartialCraft, and Germinal for
CDR-loop interfaces.

### Running a campaign

Campaigns are named in `methods/<method>/campaigns.json`, which resolves every
settings file a run needs. A launch never depends on a filename convention. The
predeclared compute budget, hotspots, binder lengths and filter thresholds for
each round are recorded in [`docs/CAMPAIGN_LOG.md`](docs/CAMPAIGN_LOG.md) before
generation starts, as the brief requires.

```bash
cd methods/bindcraft
python check_setup.py --config-only            # validate every campaign, start nothing
sbatch --partition=kutem_gpu --account=kutem --qos=kutem \
       --gres=gpu:tesla_a100:1 --time=0 \
       --job-name=pa-bc run.slurm pa_pb1_bindcraft_minibinder
```

```bash
cd methods/boltzgen
boltzgen check specs/pa_pb1_peptide.yaml --output /tmp/checked   # verify the binding site
sbatch --partition=kutem_gpu --account=kutem --qos=kutem \
       --gres=gpu:tesla_a100:1 --time=0 \
       --job-name=papb1-bg run.slurm pa_pb1_boltzgen_peptide
```

Both launchers take a campaign id, re-verify the inputs before touching a GPU,
take an exclusive lock on the output directory, and write a provenance snapshot
(settings, registry, launcher, pip freeze, conda list, `nvidia-smi`, source
hashes, project commit) before the first trajectory. Outputs go to
`/scratch/esevinc22/chbi422-runs/<campaign-id>/`, outside the repository.

## Preparation and analysis pipeline

Target-agnostic, in `scripts/`:

| Script | What it does |
|---|---|
| `analyze_interface.py` | Per-residue contacts, SASA free and bound, area buried on complex formation, hydropathy, and the author-to-`label_seq_id` numbering map |
| `prepare_target.py` | One chain, waters and hydrogens and crystallisation additives removed, nothing minimised or rebuilt, gaps recorded not modelled; writes PDB, mmCIF, observed FASTA and a preparation record |
| `make_boltzgen_spec.py` | Translates a measured footprint from author numbering into the `label_seq_id` BoltzGen selects on, and writes the map it used |

**Numbering is the trap.** BindCraft hotspots are author numbering; BoltzGen
selections are `label_seq_id`. These differ by hundreds of positions on a
cropped domain. Every spec is verified with `boltzgen check` and the annotated
output compared residue-by-residue against the intended footprint before a GPU
is allocated; `check_setup.py` verifies every BindCraft hotspot resolves to the
amino acid the campaign registry pins it to.

Preparation never rebuilds anything. Unobserved residues are absent, not
modelled, and the preparation record states the author numbering, the gaps and
everything removed, so the prepared file and the deposition can always be
reconciled.

## Filter cascade and failure triage

Two changes from the retired campaign, both forced by what it failed to learn.

1. **Do not gate on interface PAE or ipTM alone.** i_pTM discriminates
   on-target from off-target binding but does not track affinity. Accepted
   designs are re-scored through AlphaFold initial-guess with the designed pose
   as the seed and ranked on ipSAE.
2. **Run a relaxed-filter arm first, diagnostically.** The current runs use
   `settings_filters/relaxed_filters.json`, which loosens the AlphaFold
   confidence gates and the softer interface-quality gates while keeping the
   physical ones (dG < 0, buried area > 0, unsatisfied H-bonds capped, hotspot
   RMSD capped). Three days producing zero accepted designs carries almost no
   information; three days producing a hundred low-quality interfaces carries a
   lot. Designs accepted under this arm are candidates for re-scoring, not
   finalists.

If a target yields nothing, in order of cost: relax filters to test whether
interfaces form at all; **drop hotspots and let the design loss choose the
site**, then compare where it lands against the native footprint; widen the
binder length range in both directions; switch generator; switch to beta-pairing
conditioning if the epitope presents an edge strand; and only then change
target. Record which rung was reached — the funnel is more informative with the
failures in it.

## Controls

- **Positive control.** The native partner peptide or domain, folded by the same
  predictor under the same settings. Without it a low confidence score cannot be
  attributed to the design. For PA-PB1 the removed 6SYI peptide is retained for
  exactly this.
- **Negative controls.** Shuffled-sequence designs retaining composition, and
  designs re-predicted against an unrelated target of similar size.
- **Specificity counter-screens.** Per target, named in each target README.

## Reporting

For every surviving design: interface buried surface area, clash count, hotspot
engagement mapped back to author numbering, secondary structure of the designed
interface, and the confidence metrics. Finalists are re-predicted with Boltz-2
or AF3 from sequence, several seeds each, without the designed pose or hotspot
restraints, reporting **seed-to-seed variance rather than the best seed**. Each
finalist complex is superposed on the native partner complex and the overlap
reported as a quantity — which native contacts are occluded, how much of the
native buried area is covered, whether it clashes with the native partner — not
as a picture.

### Mapping to the brief's research questions

1. **Accessible, defensible hotspots** — the measured footprints above plus the
   accessibility analysis in the assembly context.
2. **Candidates without clashes or unrealistic geometry** — the
   generation-to-acceptance funnel with clash and geometry statistics.
3. **Rank change under independent reassessment** — the AF3 or Boltz-2
   multi-seed re-prediction, reported as rank change, not agreement.
4. **Native-interface overlap and control discrimination** — the superposition
   and the counter-screens together.

## Scope

A designed binder that occupies the interface supports a blocking hypothesis and
nothing further. Affinity, disruption of the native association in cells, and
any phenotype remain separate experimental questions. For PA-PB1 in particular,
peptide inhibition of this interface is already published, so the contribution
is the design method and the generated scaffolds, not the discovery that the
interface can be blocked.

## Layout

```
docs/           target selection report, MORC2 post-mortem
targets/<t>/    raw/ prepared/ maps/ analysis/ and a README per target
methods/<m>/    campaigns.json, run.slurm, settings, specs
scripts/        target-agnostic preparation and analysis
archive/        the retired MORC2 campaign, unchanged
```

Structure metadata is from RCSB PDB (CC0).
