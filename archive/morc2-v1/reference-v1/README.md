# MORC2 reference-v1

Frozen locally on 17 December 2026. Structural preparation is complete; no binder generation or prediction jobs were run. This is the fixed reference handoff for the design and validation collaborators. Changes to structures, numbering, masks or hotspots require reference-v2.

## Fixed target and patches

Use **WT 5OF9, author chain B**, with **538 observed residues / 4,357 heavy atoms**. Retained coordinates: **1–510, 519–528, 534–551**. Preserve chain B and original residue identifiers.

| Patch | Hotspots | Monomer SASA (Å²) | Burial by partner (Å²) | Cβ span (Å) | Closest ANP atom (Å) |
|---|---|---:|---:|---:|---:|
| A | `B15,B18,B21,B24` | 325.6 | 312.4 | 15.3 | 11.8 |
| B | `B207,B208,B227` | 366.5 | 220.2 | 12.4 | 24.8 |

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
