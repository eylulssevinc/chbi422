# Core binding factor beta / RUNX1 Runt domain

**Design target: CBF-beta** (PDB 1E50 chain D), the surface that contacts the
RUNX1 Runt domain.

## Why this interface

inv(16) acute myeloid leukaemia is defined by a single genetic lesion, the
`CBFB::MYH11` fusion producing CBF-beta-SMMHC, and the mechanism is
interface-level rather than enzymatic: the fusion binds RUNX1 with enhanced
avidity through both the native CBF-beta interface and fusion-specific
determinants in the myosin tail. The interface is chemical-probe validated
without being drugged: the bivalent inhibitor AI-10-49 selectively binds
CBF-beta-SMMHC, displaces RUNX1, restores RUNX1 transcriptional function and
delays leukaemia progression in mice. CBF-AML is favourable-risk but still
relapses at 40-50%, so the unmet need is real. No designed binder, nanobody,
DARPin, monobody or affibody was found against this interface.

## Which subunit, and the selectivity limit

**This campaign designs against CBF-beta, not against the Runt domain.** Two
reasons, one measured and one strategic:

- Measured: the CBF-beta face that contacts Runt is 35% hydrophobic
  (Ile102, Met101, Phe17, Val58, Pro100), while the Runt face that contacts
  CBF-beta is only 16% hydrophobic. By the campaign's load-bearing criterion the
  CBF-beta side is the more designable of the two.
- Strategic: a binder aimed at the Runt domain's CBF-beta-binding surface would
  block normal CBF as well as the oncoprotein.

**State the limit plainly.** Targeting CBF-beta is *not* selective for the
fusion either. CBF-beta-SMMHC retains the identical CBF-beta moiety, so any
binder to that surface engages wild-type CBF-beta equally. Genuine
fusion-selectivity would require the myosin-tail determinants, for which 1E50
contains no coordinates. Nothing produced here should be described as
fusion-selective.

## Structures

| PDB | Resolution | Chains used | Role |
|---|---|---|---|
| 1E50 | 2.6 A | D (CBF-beta), C (RUNX1 Runt) | Design target and native partner, DNA-free |
| 1H9D | 2.6 A | — | Native footprint in the DNA-bound state |

1E50 holds ten chains; C (Runt, 125 residues, author 54-178) and D (CBF-beta,
125 residues, author 2-135) are the most complete copies. The prepared target
is `prepared/CBFB_1E50_D_target.pdb`, chain D alone, with one recorded internal
gap at 71-79. `prepared/RUNT_1E50_C_target.pdb` is prepared as well, both as the
native partner reference and as a counter-screen target.

## Measured interface

| Comparison | Interface residues | Buried | Mean hydropathy | Fraction hydrophobic |
|---|---:|---:|---:|---:|
| CBF-beta vs Runt | 23 | 937 A^2 | -0.60 | 0.348 |
| Runt vs CBF-beta | 19 | 961 A^2 | -1.32 | 0.158 |

## Hotspots

`D17,D100,D101,D102,D104` — Phe17, Pro100, Met101, Ile102, Asn104.

Ile102 and Met101 are the hydrophobic anchor; Asn104 is the most contacted
residue in the interface (93 heavy-atom contacts within 5 A) and holds the patch
together. Val58 was considered and rejected: it buries 42 A^2 but sits 19-23 A
from Met101 and Ile102, a separate sub-site rather than part of one patch.

## Specificity controls

- **The RUNX1 Runt domain itself**, which should not be engaged by a CBF-beta
  binder.
- **RUNX2 and RUNX3 Runt domains**, if the campaign is later extended to the
  Runt face.
- **An unrelated target of similar size**, re-predicted under identical settings.

## Sources

Warren et al. 2000 (10.1093/emboj/19.12.3004) for 1E50; Kamel et al. 2026
(10.1016/j.prp.2026.156607) for the fusion mechanism and
(10.1007/s12672-026-05066-1) for AI-10-49; Testa & Cerchione 2026
(10.3390/hematolrep18050074) for relapse rates. See `docs/TARGET_SELECTION.md`
for which were read in full.
