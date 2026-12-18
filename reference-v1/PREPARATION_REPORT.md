# MORC2 structural preparation report — reference-v1

Prepared 17 December 2026. All values below were measured from the downloaded coordinates by the included scripts. No binders were generated, docked or validated.

## Decision

Use the complete observed **WT 5OF9 chain B** as the design scaffold, retaining the ATPase/transducer/CW context. Use the cofactor-containing native A/B dimer as the competition reference. Freeze patches A and B below. Avoid an additional arbitrary crop.

The scientific objective is to obstruct **N-terminal ATPase association**. Full-length MORC2 also associates through its C-terminal region; neither binding at this surface nor a clash overlay establishes dissociation of the entire protein, inhibition, cellular delivery or anticancer activity.

## Source and numbering audit

Human MORC2 canonical UniProt **Q9Y6X9** is 1,032 residues. 5OF9 declares MORC2 1–603 plus G/P/R expression-tag positions −2/−1/0, giving a 606-position deposited polymer sequence per chain. All native positions in the deposited WT construct match the downloaded canonical sequence. Tags are not native substitutions.

| Chain | Observed mask | Observed residues | Missing native residues |
|---|---|---:|---|
| A | 5–321, 329–514, 519–551 | 536 | 1–4, 322–328, 515–518, 552–603 |
| B | 1–510, 519–528, 534–551 | 538 | 511–518, 529–533, 552–603 |

Chain B includes the native N terminus absent from chain A and lacks A's 322–328 gap. Both have CW-region gaps. B's residues 1–4 are relatively mobile: they are not chosen as hotspots. No expected standard amino-acid heavy atoms are missing from the observed residues in either chain. The only alternate residue in 5OF9 is A237 ARG (0.50/0.50); conformer A was chosen for derived dimer measurements by a recorded tie rule. The original file retains both. Chain B has no alternate locations.

The B510→B519 C–N distance is **15.12 Å**, and B528→B534 is **6.77 Å**. These are unresolved-loop breaks, not peptide bonds. No loop coordinates or shortened biological sequence have been invented. PDB SEQRES records preserve all 551 biological sequence positions through the last observed residue. The original deposited files retain the full 603-residue construct annotation.

`maps/residue_map_5OF9.csv` has a row for every deposited polymer position, including tags and unobserved residues. It maps label sequence index, author number, canonical number, prepared number and the observed-input sequence index. For the selected hotspots all prepared, canonical and observed-input numbers agree. This ceases to hold after the internal gaps.

## Preparation and chemical context

Derived files contain protein heavy atoms with author chains/numbers, insertion codes, occupancies and B factors preserved. Hydrogens/deuteriums, waters and unselected alternate conformations were omitted from derived files. Raw files remain untouched. No minimization, protonation, side-chain rebuilding or metal-site optimization was performed.

| File | Protein residues | Total heavy atoms | Cofactors |
|---|---:|---:|---|
| `MORC2_5OF9_B_protein.pdb` | 538 | 4,357 | None; coordinates remain the holo-derived conformation |
| `MORC2_5OF9_B_cofactors.pdb` | 538 | 4,390 | B701 Zn, B702 ANP (31 heavy atoms), B703 Mg |
| `5OF9_native_dimer_protein.pdb` | 1,074 | 8,700 | None |
| `5OF9_native_dimer_cofactors.pdb` | 1,074 | 8,766 | One ANP, Mg and Zn per protomer |

The monomer and native-dimer B atoms match the original 5OF9 coordinates exactly to the source precision. `raw/5OF9_assembly1.cif` is the untouched biological dimer. Its identity assembly operation and coordinates were checked against the asymmetric unit. All other downloaded biological assemblies also use the identity operation; raw/assembly coordinate differences are at most 0.0005 Å from formatting precision.

Original AF2-based BindCraft does not explicitly design in the ligand/metal environment. Keep these atoms in assessment references, inspect binder penetration into their volume and preserve coordination geometry. Static lack of overlap cannot establish preservation of ATP hydrolysis or metal binding.

## Native interface measurements

A protein contact is any heavy-atom pair from opposite protomers separated by **≤5.0 Å**. Residue-pair rows report the closest atoms/distance and number of atom contacts; this is a geometric definition, not an energetic hotspot calculation.

The native dimer has **188 contacting residue pairs**, involving **68 A residues and 69 B residues**. The complete table is `analysis/native_residue_contacts_5A.csv`.

SASA was computed analytically with ChimeraX `spheres_surface_area`, a 1.40 Å probe and Bondi protein-heavy-atom radii C=1.70, N=1.55, O=1.52 and S=1.80 Å. The same radii/method were used for isolated and dimer states. Main native-interface metrics exclude waters and cofactors.

| Metric | Å² |
|---|---:|
| Isolated chain A SASA | 28452.7 |
| Isolated chain B SASA | 29027.9 |
| A/B dimer SASA | 51949.3 |
| Total ΔSASA = SASA(A)+SASA(B)−SASA(AB) | 5531.2 |
| Half total ΔSASA, often called interface area | 2765.6 |
| Chain-B SASA buried by A | 2749.7 |

The displayed molecular surfaces are visualization surfaces; their triangle area is not substituted for these SASA measurements. Other programs' default radii may produce different absolute areas.

## Frozen candidate patches

| Patch | Hotspots | Monomer SASA (Å²) | Burial by partner (Å²) | Cβ span (Å) | Closest ANP atom (Å) |
|---|---|---:|---:|---:|---:|
| A | `B15,B18,B21,B24` | 325.6 | 312.4 | 15.3 | 11.8 |
| B | `B207,B208,B227` | 366.5 | 220.2 | 12.4 | 24.8 |

| Patch | Residue | Exposed side-chain SASA (Å²) | Burial (Å²) | Partner residues within 5 Å | Mean B (Å²) |
|---|---|---:|---:|---|---:|
| A | THR15 | 57.4 | 55.8 | 83, 84, 85, 86 | 27.2 |
| A | TYR18 | 103.4 | 104.8 | 18, 22, 84, 85, 100, 101, 102, 425 | 24.3 |
| A | THR21 | 64.2 | 71.0 | 85, 90, 100, 101, 102, 425 | 20.1 |
| A | THR24 | 58.0 | 80.8 | 100, 423, 424, 425, 431 | 21.0 |
| B | MET207 | 50.3 | 23.1 | 434 | 28.8 |
| B | ASP208 | 123.9 | 106.6 | 283, 286, 287, 435 | 35.3 |
| B | GLU227 | 106.6 | 90.5 | 434, 437, 441 | 41.1 |

**Patch A:** Y18 is supported by the published Y18A dimerization experiment. T15/T21/T24 give neighbouring polar contacts around its exposed aromatic side chain. The patch is strongly buried by the native partner and remains locally similar in the newer references. This is the primary pilot hypothesis.

**Patch B:** M207/D208/E227 form a compact alternative within the native footprint, spatially separated from Y18. D208 contacts residues at the partner's CC1 base; E227 contacts a neighbouring partner segment. The patch sits farther from ANP, but its conformation varies more, especially in 9CDF. It is a comparison hypothesis, not an experimentally established second hotspot.

Both patches have complete observed side chains and solvent-exposed side-chain area. Their selected atoms do not occupy the native ANP volume. This does not guarantee a future binder's approach will avoid the pocket. `maps/caution_regions.csv` identifies the mobile N terminus, protein atoms close to unresolved/cropped endpoints and cofactor-pocket neighbourhoods for subsequent inspection; it is not passed as an invented BindCraft setting.

## Newer assembly comparisons

| Structure | Construct | Observed residues A / B | Nucleotide in coordinates | Modeled CTD after 551 / DNA |
|---|---|---|---|---|
| 5OF9 | WT 1–603 | 536 / 538 | ANP | None / none |
| 9CDF | 1–1032; phosphodead 6×S→A | 508 / 504 | ANP | None / none |
| 9CDG | 1–1032; S87A | 500 / 503 | ATP | None / none |
| 9CDI | WT 1–603 | 508 / 504 | ANP | None / none |
| 9CDJ | WT 1–603; DNA-associated | 467 / 462 | ANP | None / none |
| 9CDH | 1–1032; phosphodead; DNA-associated | 469 / 464 | ANP | None / none |

The six PD substitutions are **S725A, S730A, S739A, S743A, S777A and S779A**. They are present in the deposited construct sequences but lie in unresolved coordinates. S87A is modeled in 9CDG. Preserve these annotations even where the experimentally modeled local sequence matches WT.

For each newer entry, each protomer was separately fitted to 5OF9 B using common Cα atoms in core regions 30–79 and 110–250. This omits the N-terminal interface, ATP lid and flexible CC1. Up to five iterations prune deviations above 2 Å; retained residue IDs, transforms, final fit RMSD and RMSD over all initially matched core atoms are saved in `analysis/context_fits.json`. The entire observed assembly receives the same rigid transform. Aligned coordinate files retain their source chain IDs.

| Structure, aligned chain B | Patch A SASA / burial (Å²) | Patch A Cα RMSD (Å) | Patch B SASA / burial (Å²) | Patch B Cα RMSD (Å) |
|---|---:|---:|---:|---:|
| 5OF9 | 325.6 / 312.4 | 0.00 | 366.5 / 220.2 | 0.00 |
| 9CDF | 260.5 / 253.6 | 0.84 | 296.4 / 176.8 | 2.39 |
| 9CDG | 324.3 / 305.6 | 0.47 | 331.1 / 180.6 | 0.49 |
| 9CDI | 318.1 / 300.3 | 0.33 | 314.5 / 131.7 | 0.94 |
| 9CDJ | 306.4 / 296.4 | 0.53 | 294.9 / 159.7 | 0.85 |
| 9CDH | 301.6 / 292.8 | 0.42 | 310.4 / 172.9 | 0.80 |

The table uses each source's own nucleotide/metal context and local coordinates, not simply the 5OF9 patch placed over a different protein. SASA is for the separated monomer plus its own cofactors; burial adds the partner and its cofactors. All selected residues are observed on both protomers in every reference. Complete chain-A and chain-B comparisons are in `analysis/patch_context_accessibility.csv`.

The selected patches remain exposed on separated modules and buried to differing extents in closed assemblies. Expected obstruction by the opposite N-terminal protomer supports a competitive-occupancy hypothesis. It cannot establish access to an already closed dimer or favourable thermodynamic competition.

**Accessibility limit:** 9CDF/9CDG/9CDH were prepared from full-length constructs but the deposited models contain no protein atoms after residue 551. None of the six coordinate sets contains modeled DNA atoms. Therefore neither distal CTD obstruction nor DNA collision can be excluded with these data. DNA-associated entry titles describe experimental context, not the presence of DNA coordinates. No complete experimental full-length structure has been invented or silently substituted.

## Gaps and actual BindCraft preprocessing

A read-only audit saved official original-BindCraft and ColabDesign source at the commit IDs in `logs/upstream_source_audit/provenance.json`; these are inspected source versions, not claimed installed design environments. No downloaded code was executed.

The inspected ColabDesign binder preparation sets missing-target handling to skip unresolved positions. Its 538-position target keeps source residue-index gaps; SEQRES alone does not restore the 13 internal missing positions. The provided observed FASTA documents this computational scaffold and must not be used as an expression sequence. Target residues after the gaps require the explicit sequence-index map.

For later independent prediction with biological MORC2 1–551, use `prepared/MORC2_WT_1-551_biological.fasta`, which includes both unresolved loops. Keep results from 538-position and 551-position inputs distinguishable. The hotspot choices are remote from the unresolved CW loops; any designed pose exploiting artificial endpoints must be rejected during full-context evaluation. A rebuilt or otherwise revised design target creates reference-v2 and must be labelled as modeled.

## Validation and release scope

Twenty-one numerical checks passed, including the full retained atom identity/coordinate comparison, 538-position sequence map, hotspot identity, complete heavy atoms, cofactor inventory, independent KD-tree reproduction of the 188 contact pairs, and an approximately zero buried area/no-contact result after translating the partner by 1,000 Å. A self-fit checks the alignment transform convention.

All four prepared PDBs were independently reopened in ChimeraX 1.12. Their chain IDs, atom/residue counts and 551-position SEQRES sequences matched expectations. Six figures and four sessions were saved and representative images visually inspected. See the two JSON validation records.

This is a **locally frozen structural handoff**, not a claim that the earlier plan's two-person review occurred. No GitHub publication, collaborator message, GPU environment installation, binder design, independent binder prediction or experimental validation was performed. The unresolved full-length/DNA accessibility is an explicit property of this version.

## Figure guide

| Figure | Interpretation |
|---|---|
| `01_native_dimer.png` | 5OF9 partner A light grey, target B blue, Y18 orange; ANP magenta, Mg lime, Zn gold. Dashed links denote missing segments. |
| `02_monomer_patches.png` | Isolated chain-B molecular surface facing the native partner: patch A orange, patch B purple. |
| `03_patch_A_close.png` | Labelled Y18-centred surface. |
| `03_patch_B_close.png` | Labelled M207/D208/E227 surface. |
| `04_context_overlay.png` | Fitted chain B: 5OF9 blue, 9CDF orange, 9CDG purple, 9CDI green, 9CDJ salmon. Closed partners are hidden for clarity; retained in the context files/sessions. |
| `05_missing_region_endpoints.png` | Observed residues flanking missing loops and the cropped C terminus coloured red where visible; no missing segment is rebuilt. |

## Reproduction

Run `scripts/fetch_sources.py` inside ChimeraX to obtain public source files (existing downloads are reused). Run `prepare_reference.py`, then `define_patches.py` with the Python bundled with ChimeraX. Run `render_reference.py` and `verify_in_chimerax.py` in the ChimeraX GUI. Then run `validate_reference.py`, `write_documentation.py` and `freeze_release.py` with bundled Python. Inspect the code before rerunning; it rewrites derived outputs. Regeneration is work on a new reference version once another collaborator has consumed v1.

## Primary sources

- [RCSB 5OF9](https://www.rcsb.org/structure/5OF9) and its downloaded mmCIF/biological assembly.
- [Douse et al., 2018](https://doi.org/10.1038/s41467-018-03045-x): Y18A and N-terminal ATPase dimerization.
- [Tan et al., 2025](https://doi.org/10.1038/s41467-025-60751-z): newer MORC2 constructs and assembly context.
- [9CDF](https://www.rcsb.org/structure/9CDF), [9CDG](https://www.rcsb.org/structure/9CDG), [9CDI](https://www.rcsb.org/structure/9CDI), [9CDJ](https://www.rcsb.org/structure/9CDJ), [9CDH](https://www.rcsb.org/structure/9CDH).
- [UniProt Q9Y6X9](https://www.uniprot.org/uniprotkb/Q9Y6X9/entry).
- [ChimeraX SASA/buried-area documentation](https://www.rbvi.ucsf.edu/chimerax/docs/user/commands/measure.html).
- [Original BindCraft](https://github.com/martinpacesa/BindCraft) and [ColabDesign](https://github.com/sokrypton/ColabDesign); exact inspected source commits saved locally.
