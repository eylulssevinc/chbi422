# reference-v1 handoff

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
