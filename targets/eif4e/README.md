# eIF4E dorsal groove / 4E-BP1 and eIF4G helix

**Third target.** A small, rigid ~25 kDa protein whose partners bind through a
canonical helix in a hydrophobic groove.

## Why this interface

Selected in preference to SHOC2 on measured epitope chemistry. The campaign's
load-bearing criterion is that the epitope be hydrophobic rather than
hydrophilic or charged; the eIF4E dorsal groove is 33% hydrophobic, the same
class as the primary PA-PB1 target, while the SHOC2 surface that contacts MRAS
measured only 17% hydrophobic and arginine-dominated. See
`targets/shoc2/README.md` for that measurement and the decision.

The specificity control here is unusually good: the paralogue 4EHP/eIF4E2 binds
the same 4E-BP1 peptide (5NVN), so cross-reactivity is measurable against a real
protein rather than a scrambled sequence.

The interface is clear of generated binders. The only protein-based precedent is
an engineered autonomous VH domain raised to interrogate the eIF4F complex,
which is selection-derived rather than designed. No approved drug acts at this
interface.

The honest caveat: at 546 A^2 of buried area this is the smallest of the three
epitopes, so a 55-100 residue minibinder has less to bury than it does on
PA-PB1. If this target fails while PA-PB1 succeeds, interface size is the first
explanation to test, and a peptide or macrocycle format is the natural response.

## Structures

| PDB | Resolution | Chains used | Role |
|---|---|---|---|
| 3U7X | 2.1 A | A (eIF4E), C (4E-BP1 50-63 `TRIIYDRKFLMECR`) | Design target and footprint reference; cap-free |
| 5NVN | 1.9 A | — | 4EHP/eIF4E2 with the same 4E-BP1 peptide: paralogue specificity control |
| 1WKW, 3AM7 | — | — | Further peptide complexes, not yet downloaded |

The prepared target is `prepared/EIF4E_3U7X_A_target.pdb`, chain A alone, 187
observed residues spanning author numbering 31-217, no internal gaps, ten
crystallisation additives removed.

## Measured interface

| Comparison | Interface residues | Buried | Mean hydropathy | Fraction hydrophobic |
|---|---:|---:|---:|---:|
| eIF4E vs 4E-BP1 50-63 | 15 | 546 A^2 | -0.53 | 0.333 |

## Hotspots

`A37,A38,A69,A73,A135` — His37, Pro38, Val69, Trp73, Leu135.

Trp73 is the anchor, the most contacted residue in the groove (52 heavy-atom
contacts within 5 A) and the residue the canonical YXXXXL-phi motif packs
against. Val69 and Leu135 are the hydrophobic walls. Leu131 and Ile138 belong to
the groove in the literature but are barely touched by this particular 4E-BP1
construct (3 and 6 contacts, 14 A^2 each), so they were left out rather than
assumed.

## Specificity controls

- **4EHP / eIF4E2 (5NVN)**, the paralogue that binds the same peptide.
- **An unrelated target of similar size**, re-predicted under identical settings.

## Sources

Siddiqui et al. 2012 (10.1016/j.jmb.2011.12.002) for 3U7X; Frosi et al. 2022
(10.1038/s41467-022-32463-1) for the VH domain precedent. See
`docs/TARGET_SELECTION.md` for which were read in full.
