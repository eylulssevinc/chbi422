# The MORC2 campaign: what was run, what happened, what it cost

This is the compact record of the project's first target. The full working
material is preserved unchanged under [`archive/morc2-v1/`](../archive/morc2-v1/):
the prepared structures, the patch analysis, the ChimeraX views, the checksums,
and the original campaign README, troubleshooting log and restart notes.
Nothing was deleted. This page exists so that the history is legible without
reading all of it.

## The target

Human MORC2's N-terminal dimerisation interface, prepared from PDB 5OF9 chain B
(1.81 A, N-terminal ATPase/transducer/CW module with ANP, Mg and Zn). 538
observed residues, numbered 1-510, 519-528 and 534-551, with missing loops
recorded rather than rebuilt.

The rationale was sound as biology. Douse et al. (2018) showed that Y18A
prevents N-terminal dimerisation and abolishes HUSH-dependent silencing while
leaving ATP binding and hydrolysis intact, and Yang et al. (2022) reported that
compounds disrupting MORC2 homodimerisation drive its degradation through
chaperone-mediated autophagy. Two patches were defined:

| Patch | Residues | Role |
|---|---|---|
| A | T15, Y18, T21, T24 | Primary; centred on the experimentally supported Y18 |
| B | M207, D208, E227 | Comparison; another exposed part of the native footprint |

## What was run

BindCraft, two formats against patch A: minibinder (60-90 aa) and peptide
(15-25 aa), under BindCraft's stock `default_filters.json` and
`peptide_filters.json`.

| Campaign | Job | State | Elapsed | Relaxed trajectories | MPNN candidates | Accepted |
|---|---|---|---:|---:|---:|---:|
| Minibinder A | 2317608 | FAILED | 2d 08h 15m | 20 | 400 | **0** |
| Peptide A | 2317611 | FAILED | 2d 08h 30m | 22 | 105 | **0** |
| Minibinder A (resumed) | 2341309 | CANCELLED | 20h 18m | — | — | **0** |
| Peptide A (resumed) | 2341316 | CANCELLED | 20h 18m | — | — | **0** |

Roughly three GPU-days of A100 time. All 505 MPNN candidates failed base
AlphaFold2 validation; nothing reached the interface-PAE gate. The two FAILED
states carry no exception in the logs and no scheduler reason, so they are
unexplained terminations, not design rejections. The zero accepted counts are
recorded filter outcomes, independently verified against the saved CSVs during
recovery.

## Why the site was the problem, not the installation

The installation was verified in detail before the long runs: the AF2 parameter
archive matched its official MD5, ColabDesign was pinned to an audited commit,
PyRosetta imported, DSSP and DAlphaBall ran, and a GPU validation job compiled
and executed a JAX calculation on an A100. The setup check reported zero
failures. A zero-yield campaign on a verified installation is a statement about
the binding site.

Read against the published behaviour of the method, the site was a hard case
from the start:

- **The epitope is polar, not hydrophobic.** Patch A is three threonines and a
  tyrosine. The BindCraft paper is explicit that hydrophobic sites are the
  tractable ones and treats large charged surfaces as the hard end of the range.
  This is the load-bearing criterion, and MORC2 patch A fails it.
- **The site is a broad, flat dimer surface**, not a compact pocket, so the
  design loss has little to grip.
- **Y18 sits eleven residues from a terminus** whose neighbourhood is partly
  unresolved.
- **The association is ATP-gated**, not constitutive.
- **The prepared target is a 538-residue multidomain module**, not a compact
  epitope-bearing domain, which makes every trajectory expensive.

For calibration: across twelve targets the method paper reports success rates
from 10% to 100%, averaging 46.3%. A zero-yield campaign sits far outside that.

## What was never tried, and should have been

Three cheap diagnostics were available and none was run. They are now standing
policy for every target in this repository, written into
[the filter cascade](../README.md#filter-cascade-and-failure-triage):

1. **A relaxed-filter arm.** Three days producing zero accepted designs carries
   almost no information: it cannot separate "no interface forms" from
   "interfaces form and miss the gate". Three days producing a hundred
   low-quality interfaces carries a lot.
2. **A no-hotspot arm.** Hotspots are optional in BindCraft; the binding site is
   otherwise chosen by the combined design loss. Letting the loss choose and
   then checking where it lands is the cheapest way to distinguish a bad site
   from a bad pipeline.
3. **A second generator.** BindCraft co-folds the target and fails in its own
   characteristic way; a method that holds the target fixed, or one built for
   strand-mediated contacts, fails differently.

## What carried forward, and what did not

**Kept**, because it is target-agnostic and it is the part of the previous work
that still pays: the numbering-map discipline (canonical numbering alongside PDB
author numbering, with missing segments recorded rather than rebuilt), the
burial-on-complex-formation and solvent-exposure measurements, the provenance
and checksum scaffolding, the Slurm launcher design, and the cross-structure
consistency comparison. All of it is now in `scripts/` and `methods/`, rewritten
to take any target.

**Dropped**, because it was tuned against a target the current analysis says was
mis-selected: the hotspot-selection rationale, the binder length window, and the
filter thresholds.

## If anyone returns to MORC2

In order of cost: relax the filters to find out whether any interface forms at
all; drop the hotspot restraints and let the design loss choose the site, then
check where the trajectories land; and switch to beta-pairing targeted
RFdiffusion, which is the method built for strand-mediated contacts like the one
around Y18. It would also be worth querying the Human Bindome
(bindome.epfl.ch), which reports BindCraft candidates for 8,296 human proteins,
to see whether any run has ever produced a confident candidate against MORC2.
