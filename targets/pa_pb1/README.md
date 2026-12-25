# Influenza A PA C-terminal domain / PB1 N-terminal helix

**Primary target.** The PB1 N-terminal peptide inserts as a helix into a deep
hydrophobic cavity in the PA C-terminal domain. Blocking it prevents assembly of
the heterotrimeric viral polymerase.

## Why this interface

- **Epitope chemistry.** The measured native footprint is 33% hydrophobic by
  Kyte-Doolittle, walled by Trp619, Trp706, Phe710, Leu666 and Ile621. This is
  the tractable class for binder design, and it is the criterion the retired
  MORC2 site failed.
- **A ready-made template.** PDB 6SYI gives the isolated PA C-terminal domain
  with an optimised peptide inhibitor bound at 1.6 A: single domain, no
  cofactor at the interface, nothing to hold in context.
- **The interface is blockable.** PB1-derived peptides from phage display
  disrupt PA-PB1 and inhibit polymerase activity in cells. That de-risks the
  biology. It also means the contribution here is the design method and the
  generated scaffolds, not the discovery that the interface can be blocked.
- **No approved drug acts here.** Baloxavir and its analogues hit the PA
  endonuclease, favipiravir PB1, onradivir the PB2 cap-binding site. PA-PB1
  inhibitors remain preclinical. The approved drugs have a resistance problem:
  PA I38T reduces baloxavir susceptibility 30-50-fold, with post-treatment
  resistance in 5% of H1N1 and 11% of H3N2 adults, rising to 24% and 65% in
  children under five.
- **No de novo designed protein binder, nanobody, DARPin or monobody** was found
  against PA-PB1.
- **A viral target removes the human off-target burden**, and a ~420-residue
  domain keeps trajectories affordable.

## Structures

| PDB | Resolution | Chains used | Role |
|---|---|---|---|
| 6SYI | 1.6 A | A (PA C-domain), B (optimised peptide `DYNPYLLFLK`) | Design target; B is the footprint reference and positive control |
| 2ZNL | 2.3 A | A (PA C-domain), B (PB1 1-15 `MDVNPTLLFLKVPAQ`) | Native complex, for footprint overlap |
| 3CM8 | 2.9 A | — | Second native complex, cross-structure check |

The prepared target is `prepared/PA_6SYI_A_target.pdb` (and `.cif`): chain A
alone, 422 observed residues spanning author numbering 256-716, waters,
hydrogens and five crystallisation additives (4 ethylene glycol, 1 triethylene
glycol) removed, nothing minimised or rebuilt. Two internal gaps are recorded
and not modelled: 373-396 and 426-440.

## Measured interface

| Comparison | Interface residues | Buried on the PA side | Mean hydropathy | Fraction hydrophobic |
|---|---:|---:|---:|---:|
| 6SYI PA vs optimised peptide | 24 | 807 A^2 | -0.61 | 0.333 |
| 2ZNL PA vs native PB1 1-15 | 30 | 962 A^2 | -0.54 | 0.333 |

The two agree closely on which residues matter, which is the cross-structure
consistency the hotspot choice rests on. Full per-residue tables are in
`analysis/`.

## Hotspots

`A620,A621,A666,A706,A710` — Pro620, Ile621, Leu666, Trp706, Phe710.

Derived from the residues contacting the bound peptide in 6SYI, not chosen by
inspection: these are the five that combine high buried area, accessibility in
the free target, and hydrophobic character. Trp706 is the most contacted residue
in the interface (92 heavy-atom contacts within 5 A). Maximum pairwise CB
distance across the set is 16.3 A, consistent with an elongated groove that
seats an extended 10-15mer.

For BoltzGen the binding site is the full measured footprint, all 24 residues
losing at least 10 A^2, expressed in `label_seq_id` and verified with
`boltzgen check`. The author-to-label map is
`methods/boltzgen/specs/pa_pb1_peptide_site_map.csv`.

## Specificity controls

- **Influenza B polymerase (7Z43).** Type A and type B polymerases have evolved
  distinct interfaces; B is a natural negative control from the same structural
  series.
- **PA from divergent influenza A subtypes.**
- **The second and third interfaces in the same pathway**, for the brief's
  requirement of two or three interactions: PB1-PB2, and the polymerase's
  recruitment of the host Pol II CTD (5M3H, 7Z4O).

## Sources

Obayashi et al. 2008 (10.1038/nature07225) and He et al. 2008
(10.1038/nature07120) for the original structures; Hejdanek et al. 2021
(10.1016/j.antiviral.2020.104971) for 6SYI; Massari et al. 2016
(10.1021/acs.jmedchem.5b01474) for the target's history; Li et al. 2026
(10.1016/j.apsb.2025.11.033) for the drug and resistance landscape; Krischuns et
al. 2022 (10.1371/journal.ppat.1010328) for the type A/B CTD distinction. These
were compiled during target selection; see `docs/TARGET_SELECTION.md` for which
were read in full.
