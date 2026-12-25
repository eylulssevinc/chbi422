# SHOC2 — evaluated, not selected

SHOC2's concave LRR face was the reassessment report's Tier 2 recommendation. It
was measured and then dropped in favour of eIF4E. The raw structures and the
measurement are kept here because the decision rests on them and because the
brief asks for the selection funnel, not only its output. There is no prepared
design target in this directory.

## The case for it

The strongest human disease case of the three candidates, and the most
genuinely untouched: no designed binder, no nanobody, no DARPin, no monobody in
the literature searched. MRAS, SHOC2 and PP1C are mutated in rasopathies, SHOC2
has emerged as a target in RTK-RAS-driven cancer, and the affinity is weak
enough to compete with: SHOC2 (80-582) binds GppNHp-MRAS at KD 6.12 uM.

## Why it was dropped

The campaign's load-bearing criterion is that the epitope be hydrophobic and
concave rather than hydrophilic, flat or charged. Measured against 7UPI:

| Comparison | Interface residues | Buried | Mean hydropathy | Fraction hydrophobic |
|---|---:|---:|---:|---:|
| SHOC2 vs MRAS | 24 | 794 A^2 | -2.21 | 0.167 |
| SHOC2 vs PP1C-alpha | 34 | 1321 A^2 | -2.06 | 0.176 |
| *(eIF4E vs 4E-BP1, for comparison)* | 15 | 546 A^2 | -0.53 | 0.333 |
| *(PA C-domain vs PB1, for comparison)* | 30 | 962 A^2 | -0.54 | 0.333 |

Both SHOC2 faces are strongly polar. The MRAS-facing epitope is dominated by
Arg288, Arg177, Tyr131, Tyr198, Arg200 and Lys109 — the arginine-rich, charged
class the method is reported to handle worst. The report had argued that
Met173, Met219 and the MRAS Ala76/Met77 patch gave "a real hydrophobic anchor";
on measurement Met173 and Met219 are present but minor, and they do not change
the character of the surface. The report's own caveat that the SHOC2-PP1C
contacts are "mostly polar and solvated", with 16 coordinated waters at the
MRAS-SHOC2 interface, extends to the MRAS side as well.

This is a correction to the reassessment report by measurement, not a
disagreement about the biology.

## If it is picked up later

Target the SHOC2-MRAS side, not the SHOC2-PP1C side. Centre on Met173 with the
MRAS Ala76/Met77 patch, plus Arg200 and Met219, whose mutation abolished binding
in cells. Structures are 7T7A (apo SHOC2, 1.79 A, two copies, no gaps, clean)
and 7UPI (the MRAS-SHOC2-PP1C holoenzyme, 2.89 A). Note that RAS itself is
already taken: de novo Ras isoform-selective binders have been designed by
targeting the disordered Ras C-termini.

Sources: Hauseman et al. 2022 (10.1038/s41586-022-05086-1), Kwon et al. 2022
(10.1038/s41586-022-04928-2).
