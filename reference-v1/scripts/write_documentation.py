"""Build the release index and structural preparation report from measured outputs."""
from pathlib import Path
import csv,json
import prepare_reference as p
ROOT=p.ROOT
def readcsv(path):return list(csv.DictReader((ROOT/path).open()))
def main():
    stats=json.loads((ROOT/'analysis/native_interface_summary.json').read_text())
    patches=json.loads((ROOT/'analysis/patch_geometry.json').read_text())
    hotspots=readcsv('maps/hotspots.csv');ctx=readcsv('analysis/patch_context_accessibility.csv')
    constructs=readcsv('maps/construct_summary.csv')
    table='| Patch | Hotspots | Monomer SASA (Å²) | Burial by partner (Å²) | Cβ span (Å) | Closest ANP atom (Å) |\n|---|---|---:|---:|---:|---:|\n'
    for q in patches:table+=f'| {q["patch"]} | `{q["hotspot_string"]}` | {q["monomer_sasa_sum_A2"]:.1f} | {q["native_burial_sum_A2"]:.1f} | {q["CB_maximum_span_A"]:.1f} | {q["minimum_ANP_distance_A"]:.1f} |\n'
    readme=f'''# MORC2 reference-v1

Frozen locally on 17 December 2026. Structural preparation is complete; no binder generation or prediction jobs were run. This is the fixed reference handoff for the design and validation collaborators. Changes to structures, numbering, masks or hotspots require reference-v2.

## Fixed target and patches

Use **WT 5OF9, author chain B**, with **538 observed residues / 4,357 heavy atoms**. Retained coordinates: **1–510, 519–528, 534–551**. Preserve chain B and original residue identifiers.

{table}
Patch A is the primary Y18-centred hypothesis; patch B is a distinct D208-centred comparison. These are coordinate-supported design patches, not experimentally validated binder epitopes.

## Start here

| File | Use |
|---|---|
| [PREPARATION_REPORT.md](PREPARATION_REPORT.md) | Decisions, measurements, construct context, limitations and figure captions |
| [HANDOFF.md](HANDOFF.md) | Exact inputs and conventions for Persons 2 and 3 |
| [prepared/MORC2_5OF9_B_protein.pdb](prepared/MORC2_5OF9_B_protein.pdb) | Protein-only design scaffold |
| [prepared/MORC2_5OF9_B_cofactors.pdb](prepared/MORC2_5OF9_B_cofactors.pdb) | Same monomer with B701 Zn, B702 ANP and B703 Mg |
| [prepared/5OF9_native_dimer_cofactors.pdb](prepared/5OF9_native_dimer_cofactors.pdb) | Native partner competition reference, same coordinate frame |
| [maps/hotspots.csv](maps/hotspots.csv) | Exact patches and per-residue support |
| [maps/residue_map_5OF9.csv](maps/residue_map_5OF9.csv) | Canonical, author, label and observed-sequence numbering |
| [maps/missing_residues.csv](maps/missing_residues.csv) | All recorded native missing ranges, by structure and chain |
| [figures/reference_v1_inspection.cxs](figures/reference_v1_inspection.cxs) | Reopen the prepared ChimeraX inspection session |
| [analysis/validation_checks.json](analysis/validation_checks.json) | 21 passed numerical and structural checks |
| [analysis/chimerax_roundtrip.json](analysis/chimerax_roundtrip.json) | Four passed independent ChimeraX PDB reader checks |
| [manifest.json](manifest.json), [CHECKSUMS.sha256](CHECKSUMS.sha256) | Frozen file inventory and hashes |

## Directory index

| Directory | Contents |
|---|---|
| `raw/` | Unmodified mmCIFs, biological assemblies, 5OF9 PDB, RCSB metadata and canonical UniProt FASTA |
| `prepared/` | Protein-only and cofactor-containing monomer/dimer files; biological and observed sequences |
| `maps/` | Residue maps, exact retained mask, missing segments, construct discrepancies, alternate conformers, cofactors and caution regions |
| `analysis/` | Native contacts, SASA/burial, residue quality, gap distances, context fits, patch sensitivity and validation |
| `context/` | Entire observed newer assemblies transformed onto target chain B, fitting either protomer separately |
| `figures/` | Six rendered PNGs and four reopenable ChimeraX sessions |
| `configs/` | Original BindCraft target-setting fragments for patches A and B; no jobs or budgets are launched |
| `scripts/` | Reproducible download, preparation, measurement, rendering, documentation and validation scripts |
| `logs/` | Download provenance, software versions, rendering log and read-only upstream preprocessing audit |

## Essential interpretation

The internal gaps are **not rebuilt**. SEQRES records describe the biological range 1–551, while ATOM records contain only the 538 observed positions. The original 1–603 experimental construct and full-length WT sequence remain separately recorded. The gap-omitting FASTA is a model-input diagnostic, never an expression construct.

The inspected original BindCraft/ColabDesign preprocessing retains observed coordinates and their numbering gaps but skips missing target positions; it does not recover the two unresolved loops. For independent biological sequence prediction, use the supplied WT 1–551 sequence and its map, with explicit attention to those loops. Do not treat the 538-position sequence as a naturally occurring MORC2 sequence.

9CDF, 9CDG and 9CDH have full-length construct sequences but no modeled MORC2 coordinates after residue 551. No DNA atoms are modeled in any downloaded reference, including the DNA-associated 9CDJ/9CDH entries. Full-length and DNA accessibility therefore remain unresolved by these coordinate files. 9CDG contains ATP and an extra deposited Mg on chain B; it is not silently made chemically equivalent to WT 5OF9–ANP.

The local reference is frozen and usable; the earlier plan's two-person review has not been represented as completed, and no remote repository/release was created.
'''
    (ROOT/'README.md').write_text(readme)
    detail='| Patch | Residue | Exposed side-chain SASA (Å²) | Burial (Å²) | Partner residues within 5 Å | Mean B (Å²) |\n|---|---|---:|---:|---|---:|\n'
    for r in hotspots:detail+=f'| {r["patch"]} | {r["residue_name"]}{r["prepared_residue"]} | {float(r["sidechain_monomer_sasa_A2"]):.1f} | {float(r["buried_by_partner_A2"]):.1f} | {r["partner_contact_residues"].replace(";",", ")} | {float(r["mean_B_A2"]):.1f} |\n'
    ctable='| Structure | Construct | Observed residues A / B | Nucleotide in coordinates | Modeled CTD after 551 / DNA |\n|---|---|---|---|---|\n'
    labels={'5OF9':'WT 1–603','9CDF':'1–1032; phosphodead 6×S→A','9CDG':'1–1032; S87A','9CDI':'WT 1–603','9CDJ':'WT 1–603; DNA-associated','9CDH':'1–1032; phosphodead; DNA-associated'}
    for pid in p.IDS:
        cr=[r for r in constructs if r['pdb_id']==pid]
        ct=next(r for r in ctx if r['pdb_id']==pid)
        ctable+=f'| {pid} | {labels[pid]} | {cr[0]["observed_residues"]} / {cr[1]["observed_residues"]} | {ct["nucleotide"]} | None / none |\n'
    ctxtable='| Structure, aligned chain B | Patch A SASA / burial (Å²) | Patch A Cα RMSD (Å) | Patch B SASA / burial (Å²) | Patch B Cα RMSD (Å) |\n|---|---:|---:|---:|---:|\n'
    for pid in p.IDS:
        a=next(r for r in ctx if r['pdb_id']==pid and r['aligned_chain']=='B' and r['patch']=='A')
        b=next(r for r in ctx if r['pdb_id']==pid and r['aligned_chain']=='B' and r['patch']=='B')
        ctxtable+=f'| {pid} | {float(a["cofactor_monomer_patch_sasa_A2"]):.1f} / {float(a["buried_by_partner_and_its_cofactors_A2"]):.1f} | {float(a["patch_CA_rmsd_to_5OF9_B_A"]):.2f} | {float(b["cofactor_monomer_patch_sasa_A2"]):.1f} / {float(b["buried_by_partner_and_its_cofactors_A2"]):.1f} | {float(b["patch_CA_rmsd_to_5OF9_B_A"]):.2f} |\n'
    report=f'''# MORC2 structural preparation report — reference-v1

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

The native dimer has **{stats['native_residue_contact_pairs_5A']} contacting residue pairs**, involving **{stats['native_contact_residues_A']} A residues and {stats['native_contact_residues_B']} B residues**. The complete table is `analysis/native_residue_contacts_5A.csv`.

SASA was computed analytically with ChimeraX `spheres_surface_area`, a 1.40 Å probe and Bondi protein-heavy-atom radii C=1.70, N=1.55, O=1.52 and S=1.80 Å. The same radii/method were used for isolated and dimer states. Main native-interface metrics exclude waters and cofactors.

| Metric | Å² |
|---|---:|
| Isolated chain A SASA | {stats['sasa_A_A2']:.1f} |
| Isolated chain B SASA | {stats['sasa_B_A2']:.1f} |
| A/B dimer SASA | {stats['sasa_AB_A2']:.1f} |
| Total ΔSASA = SASA(A)+SASA(B)−SASA(AB) | {stats['total_delta_sasa_A2']:.1f} |
| Half total ΔSASA, often called interface area | {stats['half_total_delta_sasa_A2']:.1f} |
| Chain-B SASA buried by A | {stats['B_burial_A2']:.1f} |

The displayed molecular surfaces are visualization surfaces; their triangle area is not substituted for these SASA measurements. Other programs' default radii may produce different absolute areas.

## Frozen candidate patches

{table}
{detail}
**Patch A:** Y18 is supported by the published Y18A dimerization experiment. T15/T21/T24 give neighbouring polar contacts around its exposed aromatic side chain. The patch is strongly buried by the native partner and remains locally similar in the newer references. This is the primary pilot hypothesis.

**Patch B:** M207/D208/E227 form a compact alternative within the native footprint, spatially separated from Y18. D208 contacts residues at the partner's CC1 base; E227 contacts a neighbouring partner segment. The patch sits farther from ANP, but its conformation varies more, especially in 9CDF. It is a comparison hypothesis, not an experimentally established second hotspot.

Both patches have complete observed side chains and solvent-exposed side-chain area. Their selected atoms do not occupy the native ANP volume. This does not guarantee a future binder's approach will avoid the pocket. `maps/caution_regions.csv` identifies the mobile N terminus, protein atoms close to unresolved/cropped endpoints and cofactor-pocket neighbourhoods for subsequent inspection; it is not passed as an invented BindCraft setting.

## Newer assembly comparisons

{ctable}
The six PD substitutions are **S725A, S730A, S739A, S743A, S777A and S779A**. They are present in the deposited construct sequences but lie in unresolved coordinates. S87A is modeled in 9CDG. Preserve these annotations even where the experimentally modeled local sequence matches WT.

For each newer entry, each protomer was separately fitted to 5OF9 B using common Cα atoms in core regions 30–79 and 110–250. This omits the N-terminal interface, ATP lid and flexible CC1. Up to five iterations prune deviations above 2 Å; retained residue IDs, transforms, final fit RMSD and RMSD over all initially matched core atoms are saved in `analysis/context_fits.json`. The entire observed assembly receives the same rigid transform. Aligned coordinate files retain their source chain IDs.

{ctxtable}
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
'''
    (ROOT/'PREPARATION_REPORT.md').write_text(report)
    (ROOT/'HANDOFF.md').write_text('''# reference-v1 handoff

## Person 2: design inputs

- Target: `prepared/MORC2_5OF9_B_protein.pdb`; chain **B**.
- Patch A: **B15,B18,B21,B24**; patch B: **B207,B208,B227**.
- Use the respective `configs/patch_A_target_fragment.json` or `patch_B_target_fragment.json` in the original BindCraft settings. Resolve relative paths from the reference-v1 root or convert them to absolute paths when assembling a run configuration. These fragments are not complete launch configurations.
- Keep the same target for both patches. The prior plan's 60–90 aa minibinder format and pilot attempt/time limits remain proposals; no thresholds or budgets were changed here.
- The scaffold has 538 observed positions, retaining author numbering through 551. BindCraft/ColabDesign does not recover unresolved loops from SEQRES. The gap-omitting observed FASTA is diagnostic, not an expression construct.
- Protect cofactor volumes and reject contacts depending on unresolved/cropped surfaces using the supplied assessment references/maps. The caution CSV is for inspection; it is not an unsupported JSON key.
- Pin the actual installed generator, ColabDesign, weights and GPU environment before the first trajectory; inspected public-source commits are not an installed-environment claim.

## Person 3: fixed assessment references

- WT biological 1–551 sequence: `prepared/MORC2_WT_1-551_biological.fasta`; canonical full length: `prepared/MORC2_canonical_Q9Y6X9.fasta`.
- Use the biological sequence including unresolved loops for biological-sequence prediction. Keep a matched 538-position scaffold control distinguishable where useful; never silently interchange sequences or numbering.
- Native dimer: `prepared/5OF9_native_dimer_cofactors.pdb`; receptor correspondence is **chain B**, native opposing partner is **chain A**. Fit a predicted target onto B and apply the same transform to its binder before restoring A.
- Cofactor monomer: `prepared/MORC2_5OF9_B_cofactors.pdb`; one ANP, Mg and Zn. Do not rename ANP as ATP without changing actual chemical input.
- Reference geometry: `analysis/native_residue_contacts_5A.csv`, `native_interface_summary.json`, and `maps/residue_map_5OF9.csv`.
- Whole newer observed assemblies aligned from either protomer are in `context/`; construct/mutation/gap annotations are in `maps/`.
- No reference resolves protein beyond residue 551 or DNA coordinates. Record full-length/DNA obstruction as unknown rather than passed.
- These structural files include patch definitions. For an independent first prediction pass, do not use hotspot restraints, designed binder poses or generator rankings as conditioning inputs.

## Data dictionary

| Field or convention | Meaning |
|---|---|
| Å / `_A` | Distance in Angstrom |
| Å² / `_A2` | Area or B factor, as named in the column |
| Heavy atom | Element other than H or D; zero-occupancy and unchosen alternate atoms excluded |
| Contact | At least one inter-protomer protein-heavy-atom separation ≤5.0 Å |
| Total ΔSASA | Sum of both isolated protein SASAs minus combined SASA; no factor of one half |
| Half total ΔSASA | Half that value, reported separately |
| Residue burial | Isolated-residue atom-area sum minus its sum in the combined environment |
| Canonical residue | Position in human MORC2 Q9Y6X9 (1–1032) |
| Prepared residue | Author PDB number retained on B; includes numbering gaps |
| Input sequence index | One-based index among observed target residues; 1–538 |
| Empty CSV field | Not applicable/unavailable, never a fabricated zero |
| Modeled DNA count = 0 | No DNA atoms in the deposited model; does not establish absence of DNA experimentally |

Keep reference-v1 unchanged. A new crop, reconstructed loop, numbering convention or hotspot change requires reference-v2 and a new manifest. Verify the checksum manifest when transferring this package. Person 1/2 collaborator review has not been represented as completed.
''')
    (ROOT/'RELEASE_NOTES.md').write_text('''# reference-v1 release notes — 2026-12-17

Initial local structural handoff. Includes WT chain-B scaffold, native dimer, ANP/Mg/Zn references, canonical numbering and all missing segments, 188 native residue contact pairs, SASA measurements, two candidate patches, five newer assembly comparisons, rendered inspection views, reproducible scripts and validation records.

Corrections to assumptions in the initial instructions: full-length construct annotations do not imply resolved C-terminal domains; the newer models stop at residue 551. DNA-associated entries contain no modeled DNA. 9CDG's deposited nucleotide is ATP, not ANP. Exact missing segments and the original BindCraft missing-target preprocessing behaviour are documented.

No design trajectories or binder sequences exist in this release. This package was frozen locally; no external publication or human collaborator sign-off is claimed.
''')
    print('Wrote README, preparation report, handoff and release notes.')

if __name__=='__main__':main()
