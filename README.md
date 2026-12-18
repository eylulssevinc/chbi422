# CHBI 422 PROJECT: Design of Peptides to Disrupt N-terminal dimerization of MORC2

## Project 9: Design of Peptides to Disrupt Disease-Associated Protein Interactions
## Group Members: Eylul Sevinc, Erkmen Erken, Selin Mert

We chose **human MORC2’s N-terminal dimerization interface** because experiments link this interaction to both MORC2’s biological function and its stability in cancer cells.

MORC2 is an ATP-dependent chromatin regulator that helps organize DNA and supports gene silencing by the HUSH complex. ATP binding promotes association of the N-terminal modules of two MORC2 molecules. The strongest evidence for targeting this interface comes from **Douse et al. (2018)**: changing the interface residue **Y18 to alanine** prevented N-terminal dimerization and abolished HUSH-dependent silencing, while ATP binding and hydrolysis remained possible. This showed that disrupting the interface can impair MORC2 function without directly blocking its catalytic pocket. [pmc.ncbi.nlm.nih.gov](https://pmc.ncbi.nlm.nih.gov/articles/PMC5811534/?utm_source=chatgpt.com)

The cancer rationale comes from **Yang et al. (2022)**. They reported that compounds disrupting MORC2 homodimerization promoted its movement into the cytoplasm and degradation through **chaperone-mediated autophagy**. In this pathway, HSPA8 recognizes the protein and delivers it to the lysosomal receptor LAMP2A for degradation. Treatment also suppressed MORC2-associated breast cancer progression in their models. **Our hypothesis is that a binder occupying the dimer interface could interfere with N-terminal association and potentially destabilize MORC2.** The paper motivates this strategy; it does not establish that our binders will reproduce those cellular effects. [Wiley Online Library](https://onlinelibrary.wiley.com/doi/full/10.1002/ctm2.825?utm_source=chatgpt.com)

For structural design, we selected **wild-type MORC2 from PDB 5OF9**, a 1.81 Å crystal structure of the N-terminal ATPase/transducer/CW region. It provides an experimentally observed dimer interface with the ATP analogue **ANP**, magnesium and structural zinc. [rcsb.org](https://www.rcsb.org/structure/5OF9?utm_source=chatgpt.com) We chose **chain B** because its coordinates are more complete than chain A near the N terminus. These chains have the same WT sequence; chain B is a better coordinate starting point, not a different MORC2 variant. We retained the complete observed module because distant sequence regions contribute to its fold and interface.

In **`reference-v1`**, I:

- Extracted chain B as a protein-only design target, exposing the surface normally occupied by its partner.
- Saved matching monomer and native-dimer references containing ANP, Mg and Zn, preserving their original coordinates.
- Mapped the structure to canonical human MORC2 numbering and documented tags, missing segments and alternate conformations.
- Measured native contacts, solvent exposure and burial upon dimer formation, then compared the proposed patches across newer structures.
- Saved reproducible scripts, ChimeraX views, validation results and checksums.

The target contains **538 observed residues**, numbered **1–510, 519–528 and 534–551**. Missing loops were recorded rather than reconstructed. Waters and hydrogens were removed from the prepared files; the protein was not minimized or otherwise remodeled.

We selected two compact regions for comparison:

| Patch | Residues on chain B | Reason |
|---|---|---|
| **A — primary** | T15, Y18, T21, T24 | Centres on experimentally supported Y18; strongly buried by the native partner and relatively consistent across structures |
| **B — comparison** | M207, D208, E227 | Another exposed part of the native footprint, farther from ANP; offers a different approach but shows greater structural variation |

For **BindCraft**, we will run separate campaigns for these two patches using the **same prepared monomer**. The original pipeline reads the target’s sequence and coordinates from a PDB file; we do not need to supply an existing binder sequence. Its main inputs are: [GitHub](https://github.com/martinpacesa/BindCraft?utm_source=chatgpt.com)

| Input | Our choice |
|---|---|
| Target structure | `MORC2_5OF9_B_protein.pdb` |
| Target chain | `B` |
| Hotspot guidance | `B15,B18,B21,B24` or `B207,B208,B227` |
| Binder length | Initially **60–90 amino acids** |
| Sequence being designed | The binder; MORC2’s sequence remains fixed |
| Run settings | Output location, accepted-design goal, sampling settings and quality filters |

BindCraft uses AlphaFold2-based optimization to generate candidate binders, followed by ProteinMPNN sequence design and structural assessment. Hotspots guide the search; they do not guarantee the final binding site. We will therefore inspect actual contacts, folding, clashes and interface confidence. [GitHub](https://github.com/martinpacesa/BindCraft?utm_source=chatgpt.com) Original BindCraft also **does not explicitly include ligands during design**, so cofactor compatibility must be assessed afterward. [GitHub](https://github.com/martinpacesa/BindCraft/issues/366?utm_source=chatgpt.com) Its preprocessing skips unresolved target positions, making the numbering map and later checks against the biological sequence particularly important.

The remaining structures have distinct assessment roles:

| Reference | What we will test |
|---|---|
| **Original 5OF9 dimer** | Whether a predicted binder occupies space required by the native partner, supporting a competition hypothesis |
| **5OF9 with ANP/Mg/Zn** | Whether the binder clashes with cofactors or distorts their surroundings |
| **9CDI and 9CDJ** | Whether the proposed binding region remains plausible in alternative WT conformations |
| **9CDF, 9CDG and 9CDH** | Sensitivity to other observed conformations, retaining their PD or S87A mutant annotations |

We also plan **Boltz-2 reassessment from the target and binder sequences**, including cofactor context, without supplying the designed binder pose or hotspot restraints. This asks whether another prediction method recovers a similar interaction. Later MORC3/MORC4 comparisons will assess predicted specificity. [GitHub](https://github.com/jwohlwend/boltz/blob/main/docs/prediction.md?utm_source=chatgpt.com)

The intended mechanism is specifically **blocking N-terminal engagement**: full-length MORC2 can remain associated through its C-terminal region. [nature.com](https://www.nature.com/articles/s41467-025-60751-z?utm_source=chatgpt.com) Furthermore, our downloaded references contain neither resolved protein beyond residue 551 nor modeled DNA, so they cannot establish complete cellular accessibility. Binding, disruption of association, degradation and anticancer activity remain separate questions to test.