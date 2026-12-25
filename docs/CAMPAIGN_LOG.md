# Campaign log — predeclared budget and launch record

The brief requires a bounded candidate set under a **predeclared** compute
budget, with target hotspots, binder lengths, design seeds and filtering
thresholds recorded before generating. This file is that record. It was written
against the settings the jobs were launched with; the per-run provenance
snapshots under each output directory are the machine-readable copy.

## Round 1 — launched 25 December 2026

Four concurrent A100 jobs on `kutem_gpu` (node rk02), submitted with
`--time=0` (unlimited wall time, bounded instead by the stopping conditions
below). The GPU allocation is the real constraint: four of eight A100s.

| Job | Campaign | Method | Format | Target |
|---|---|---|---|---|
| 2371347 | `pa_pb1_bindcraft_minibinder` | BindCraft | minibinder | PA C-domain, 6SYI chain A |
| 2371348 | `cbfb_bindcraft_minibinder` | BindCraft | minibinder | CBF-beta, 1E50 chain D |
| 2371349 | `eif4e_bindcraft_minibinder` | BindCraft | minibinder | eIF4E, 3U7X chain A |
| 2371350 | `pa_pb1_boltzgen_peptide` | BoltzGen | peptide | PA C-domain, 6SYI chain A |

### Predeclared parameters

**BindCraft, all three campaigns.** Advanced settings
`minibinder_4stage.json`, filters `relaxed_filters.json`.

| Parameter | Value |
|---|---|
| Binder length range | 55–100 residues, sampled per trajectory |
| Design algorithm | 4-stage multimer hallucination, `predict_bigbang` on |
| Seeds | Drawn per trajectory and recorded in `trajectory_stats.csv`; not fixed in advance |
| Accepted-design goal | 25 per campaign |
| Relaxed-trajectory cap | 200 per campaign |
| MPNN | soluble weights `v_48_020`, 20 sequences per trajectory, 2 carried forward, interface fixed |
| Omitted residue | Cysteine, enforced |

**BoltzGen, PA–PB1.** Protocol `peptide-anything`.

| Parameter | Value |
|---|---|
| Binder length range | 12–45 residues |
| Intermediate designs | 2,000 (200 diffusion batches of 10) |
| Final ranked budget | 100 |
| Binding site | The full measured native footprint, all 24 residues losing ≥10 Å² to the 6SYI peptide |
| Inverse folding | SolubleMPNN, cysteine avoided |

### Hotspots, in author numbering

| Campaign | Hotspots | Residues |
|---|---|---|
| PA–PB1 | `A620,A621,A666,A706,A710` | Pro620, Ile621, Leu666, Trp706, Phe710 |
| CBF-beta | `D17,D100,D101,D102,D104` | Phe17, Pro100, Met101, Ile102, Asn104 |
| eIF4E | `A37,A38,A69,A73,A135` | His37, Pro38, Val69, Trp73, Leu135 |

Each was derived from the measured native footprint rather than chosen by
inspection; the reasoning is in the target READMEs. `check_setup.py` verifies
every hotspot resolves to the pinned amino acid before a GPU is allocated, and
the BoltzGen binding site was verified residue-by-residue against
`boltzgen check` output.

### Filter thresholds

Round 1 runs the **relaxed-filter diagnostic arm** deliberately. Relative to
BindCraft's stock `default_filters.json`, 42 thresholds are loosened:

| Filter | Stock | Round 1 |
|---|---|---|
| i_pTM | ≥ 0.50 | ≥ 0.35 |
| i_pAE | ≤ 0.35 | ≤ 0.45 |
| pLDDT | ≥ 0.80 | ≥ 0.70 |
| Binder pLDDT | ≥ 0.80 | ≥ 0.70 |
| Binder RMSD | ≤ 3.5 | ≤ 5.0 |
| Shape complementarity | ≥ 0.60 | ≥ 0.45 |
| Interface H-bonds | ≥ 3 | ≥ 2 |
| Unsatisfied H-bonds | ≤ 4 | ≤ 5 |
| Interface residues | ≥ 7 | ≥ 5 |
| Surface hydrophobicity | ≤ 0.35 | ≤ 0.40 |
| Hotspot RMSD | ≤ 6 | ≤ 8 |

The physical gates are unchanged: ΔG < 0, buried area > 0, and the clash and
geometry checks. **Designs accepted under this arm are candidates for
re-scoring, not finalists.** The reason is in the MORC2 post-mortem: the retired
campaign produced 505 MPNN candidates and zero accepted designs under stock
thresholds, which cannot distinguish "no interface forms" from "interfaces form
and miss the gate".

### Stopping conditions

A campaign ends at 25 accepted designs or 200 relaxed trajectories, whichever
comes first. BoltzGen ends after 2,000 intermediate designs are filtered to 100.
No job is bounded by wall time.

### First status snapshot, ~1 hour in

| Campaign | Attempted | Relaxed | Low confidence | Clashing | Accepted |
|---|---:|---:|---:|---:|---:|
| `pa_pb1_bindcraft_minibinder` | 1 | 1 | 0 | 0 | 0 |
| `cbfb_bindcraft_minibinder` | 11 | 2 | 8 | 1 | 0 |
| `eif4e_bindcraft_minibinder` | 7 | 5 | 1 | 1 | 0 |

BoltzGen was still building its one-time ESMFold2 scoring runtime and had not
begun generating. Per-trajectory cost scales with target size, which is why
PA–PB1 (422 residues) is far behind eIF4E (187) and CBF-beta (125).

These counts are a liveness check, not a result. Compare against the retired
MORC2 baseline in `../archive/morc2-v1/` and
`/scratch/esevinc22/chbi422-runs/archive-morc2/`: 107 and 80 trajectories
attempted, 30 and 31 relaxed, 505 MPNN candidates, **zero** accepted.

### Planned decision points

- **~6 hours:** liveness and funnel shape. Is the MPNN column filling, and is
  anything reaching Accepted?
- **~24 hours:** per-target yield. Decide whether to let an arm continue, swap
  it for a second generation method, or move down the failure-triage ladder.

### Failure triage ladder, in order of cost

Relax filters to test whether interfaces form at all → drop hotspots and let the
design loss choose the site, then compare where it lands against the native
footprint → widen the binder length range in both directions → switch generator
→ switch to beta-pairing conditioning if the epitope presents an edge strand →
and only then change target. Record which rung was reached; the funnel is more
informative with the failures in it.

## Round 2

Not yet launched.
