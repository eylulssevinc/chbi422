<!--
Input material, not instructions. This is the target reassessment produced after
the MORC2 campaign was retired, reproduced verbatim as received. Where it
conflicts with Project_instructions.pdf, the project instructions win.

Two of its conclusions were changed by measurement after it was written, and the
repository follows the measurements:

  - SHOC2 (its Tier 2) was dropped in favour of eIF4E (its Tier 3) because the
    SHOC2 epitope measured 17% hydrophobic against eIF4E's 33%. See
    targets/shoc2/README.md.
  - For CBF-beta/RUNX1 it leaves the choice of subunit open; this campaign
    designs against CBF-beta, and states that neither choice is selective for
    the CBFB::MYH11 fusion. See targets/cbfb_runx1/README.md.

Citation markers of the form (cite index="N-M") are from the tool that produced
the report and are left as written.
-->

# Replacing MORC2: tractable PPI interfaces for de novo binder design

Prepared for CHBI 422 Project 9 (Eylul Sevinc, Erkmen Erken, Selin Mert), 25 December 2026.

## Diagnosis and selection filter

### Why the MORC2 campaign failed

Three GPU-days with nothing clearing interface PAE is almost always a statement about the
binding site, not about the installation. The published evidence on BindCraft points at
specific interface properties, and the MORC2 N-terminal dimer interface fails most of them.

The method paper is explicit that <cite index="1-3">hydrophobic binding sites are considered
more tractable for computational binder design</cite>, and frames charged surfaces as the hard
end of the range — <cite index="1-4">nucleic-acid interfaces are described as undruggable
because of their large, charged and convex surfaces, and one allergen site is characterised as
a highly charged helical site</cite> ([Pacesa et al. 2025](https://doi.org/10.1038/s41586-025-09429-6)).
Across twelve targets that paper reports <cite index="1-3">success rates from 10% to 100%,
averaging 46.3%</cite>, so a zero-yield campaign sits far outside the method's normal behaviour.

The sharpest data come from an independent group that ran the pipeline off the shelf.
<cite index="2-3">Against MDM2 (PDB 1YCR), 7 of 15 purified peptides bound specifically, with
KD values of 65–165 nM, bracketing the p53 control at 123 nM. Against the WDR5 WIN site, none
of the ten tested peptides showed detectable binding</cite>, and <cite index="2-4">against the
WDR5 MYC site 6 of 9 bound at 219–650 nM</cite>, while <cite index="2-5">six peptides each
against PD-1 and PD-L1 gave no binders</cite>. The authors' explanation is mechanical:
<cite index="2-6">all designs were predicted to be α-helical, whereas the natural MLL and MYC
peptides bind WDR5 as largely unstructured loops, and the PD-1/PD-L1 failure is attributed to
short peptides lacking stable structure, higher entropy costs, and smaller, more linear
interfaces</cite> ([Filius et al. 2025](https://doi.org/10.1021/acschembio.5c00774)).

Read against that, the MORC2 N-terminal interface was a hard case from the start. Patch A is
T15/Y18/T21/T24 — three threonines and a tyrosine, a polar patch rather than a hydrophobic
hotspot. Y18 sits eleven residues from a terminus whose neighbourhood is partly unresolved, the
association is ATP-gated rather than constitutive, the prepared target is a 538-residue
multidomain module rather than a compact epitope-bearing domain, and the native contact is a
broad, relatively flat dimer surface. Any one of those is survivable; together they describe the
regime where the design loss has nothing to grip.

### The filter applied to candidates

**Correction to an earlier draft of this section.** An earlier version made the native partner's
secondary structure a primary criterion, on the strength of the authors' loop-versus-helix
explanation. Their own data does not support that: the WDR5 MYC site is also loop-binding in
nature and gave 6 of 9 binders. Worse, the PD-1/PD-L1 peptide failures do not transfer to
minibinders at all — the same two targets yielded <cite index="1-1">7 of 9 PD-L1 designs binding,
with binder4 at Kd 615 nM, and 13 of 53 PD-1 designs binding by BLI</cite> in the method paper
([Pacesa et al. 2025](https://doi.org/10.1038/s41586-025-09429-6)). The entropy and
interface-linearity arguments are about 10–20-residue peptides, not 60–90-residue folded
scaffolds. Criterion 1 below is therefore restated in terms of the epitope's chemistry, which is
what the evidence actually supports.

1. The epitope is hydrophobic and concave rather than hydrophilic, flat or charged. This is the
   load-bearing criterion, and it is method-general: (cite index="37-1">designing proteins that
   bind with high affinity to hydrophilic protein target sites remains a challenging
   problem</cite> ([Sappington et al. 2026](https://doi.org/10.1038/s41467-025-67866-3)).
2. A high-resolution structure of the complex already exists, ideally with a peptide bound, so
   there is both a design template and ground truth for native-footprint overlap.
3. The epitope sits on one rigid domain of roughly 300 residues or fewer, with no cofactor at
   the interface.
4. Native affinity is micromolar rather than picomolar, so competition is thermodynamically
   reachable.
5. No published de novo designed protein binder against that interface.
6. No approved drug acting at that interface.

## Recommended targets

### Tier 1 — Influenza A PA C-terminal domain / PB1 N-terminal helix

This is the closest structural analogue to the one case that reliably works. The PB1 N-terminal
peptide inserts as a helix into a deep hydrophobic cavity in the PA C-terminal domain, described
in two simultaneous 2008 structures
([Obayashi et al. 2008](https://doi.org/10.1038/nature07225) (not read in full);
[He et al. 2008](https://doi.org/10.1038/nature07120) (not read in full)) and
<cite index="24-1">as a target it became an active field of research after those crystal
structures appeared</cite> ([Massari et al. 2016](https://doi.org/10.1021/acs.jmedchem.5b01474) (not read in full)).
Decisively for a design campaign, PDB **6SYI** gives the isolated PA C-terminal domain with an
optimised peptide inhibitor bound at **1.6 Å**
([Hejdánek et al. 2021](https://doi.org/10.1016/j.antiviral.2020.104971) (not read in full)) —
a ready-made, ligand-free, cofactor-free, single-domain target of the right size.

On novelty, searches of Europe PMC returned no de novo designed protein or miniprotein binder
against PA–PB1, and no nanobody, DARPin or monobody either. What does exist is peptide work
derived from PB1's own sequence: <cite index="25-1">phage display was used to identify
PB1-derived peptides with enhanced affinity for PA, characterised by biophysical methods and
X-ray crystallography, which disrupted the PB1–PA interaction and inhibited polymerase activity
in cell-based assays</cite> ([Florez Prada et al. 2026](https://doi.org/10.64898/2026.07.29.740963) (not read in full)).
That is good news rather than bad: it establishes experimentally that the interface is blockable
by a polypeptide, which de-risks the biology, while leaving generated binders unclaimed. Your
novelty claim becomes "first de novo generated minibinder at PA–PB1", not "first inhibitor".

On criterion 3 the case is clean. Approved polymerase drugs hit other sites —
<cite index="3-1">baloxavir marboxil, suraxavir marboxil, seloxavir marboxil and pixavir
marboxil target the PA endonuclease, favipiravir targets PB1, and onradivir targets the PB2
cap-binding site</cite> — and <cite index="3-3">no approved drug targets the PA–PB1 interface,
where inhibitors remain preclinical, with reported examples a cycloheptathiophene derivative at
EC50 0.08–0.46 µM and an oleanolic acid derivative at EC50 0.60–1.83 µM, described as early-stage
and needing substantial optimisation</cite>. The existing drugs also have a documented problem:
<cite index="3-4">PA I38T reduces baloxavir susceptibility roughly 30–50-fold in influenza A, and
post-treatment resistance appeared in 5% of H1N1 and 11% of H3N2 adults and adolescents, rising to
24% and 65% in children under five</cite>, while <cite index="3-5">oseltamivir resistance still
causes sporadic outbreaks</cite> ([Li et al. 2026](https://doi.org/10.1016/j.apsb.2025.11.033)).

The project brief asks for two or three interactions from the same pathway with specificity
controls, and the influenza polymerase supplies them without any stretching: PA–PB1 as the primary
interface, PB1–PB2 as the second, and the polymerase's recruitment of the host Pol II CTD as a
third (5M3H, 7Z4O). The specificity control is built in and structurally characterised —
<cite index="26-1">type B and type A influenza polymerases have evolved distinct binding
interfaces to recruit the Pol II CTD</cite>
([Krischuns et al. 2022](https://doi.org/10.1371/journal.ppat.1010328) (not read in full); this
record carries a publisher correction, 10.1371/journal.ppat.1011073, which I did not open), so
influenza B polymerase (7Z43) is a natural negative control from the same structural series.
A viral target also removes the human off-target burden, and a ~250-residue domain makes
trajectories cheap.

### Tier 2 — SHOC2 concave LRR face / MRAS and PP1C

The most genuinely untouched target on the list: no designed binder, no nanobody, no DARPin, no
monobody in the literature searched. It is also the one with the strongest human disease case.
<cite index="14-1">MRAS, SHOC2 and PP1C are mutated in rasopathies, SHOC2 has emerged as a
potential target in RTK–RAS-driven cancer, SHOC2 bridges PP1C and MRAS through its concave
surface, and rasopathy mutations of all three subunits map to subunit interfaces and enhance
complex formation</cite> ([Hauseman et al. 2022](https://doi.org/10.1038/s41586-022-05086-1)).

Two properties make it designable. First, the affinity is weak enough to compete with:
<cite index="23-1">SHOC2 (80–582) binds immobilised GppNHp-MRAS with KD = 6.12 µM, PP1Cα shows no
binding to MRAS or SHOC2 alone, and PP1Cα increases SHOC2's affinity for MRAS 70-fold</cite>.
Second, the interfaces lie where a designed scaffold can reach — <cite index="23-2">the interfaces
lie on SHOC2's concave LRR face, with MRAS contacting the descending loops and β-strands of
LRRs 2–10 and PP1Cα contacting the ascending loops</cite> — and the hotspots are named:
<cite index="23-3">SHOC2–MRAS contacts include Asp106, Asn265, Thr150, Asp175, Thr196 and Met173
(a hydrophobic patch with MRAS Ala76 and Met77), Tyr198, and Gln269/His270 at the three-subunit
junction, while Arg200 and Met219 sit at the MRAS SWI–SWII interface and their mutation abolished
binding in cells</cite>. Met173/Met219 and the Ala76/Met77 patch give you a real hydrophobic anchor.
Structures are 7T7A (apo SHOC2, 1.79 Å) and 7UPI (cryo-EM holoenzyme)
([Kwon et al. 2022](https://doi.org/10.1038/s41586-022-04928-2) (not read in full)).

Two honest caveats. <cite index="23-2">SHOC2–PP1Cα buries 1,762 Å², about 881 Å² per surface, of
about 4,966 Å² of total intersubunit burial</cite>, so these are large interfaces rather than
compact pockets, and <cite index="23-4,23-5">the SHOC2–PP1Cα contacts are mostly polar and
solvated, with 16 coordinated waters at the MRAS–SHOC2 interface, and the paper gives no pocket or
druggability analysis</cite>. Target the SHOC2–MRAS side, not the SHOC2–PP1C side, and note that
RAS itself is already taken — de novo Ras isoform-selective binders have been designed by
targeting the disordered Ras C-termini ([Zhang et al. 2026](https://doi.org/10.1016/j.chembiol.2026.02.008) (not read in full)).

### Tier 3 — eIF4E dorsal groove / 4E-BP1 and eIF4G helix

A small, rigid, ~25 kDa target whose partners bind through a canonical helix in a hydrophobic
groove, with cap-free peptide complexes available: PDB 3U7X at 2.1 Å
([Siddiqui et al. 2012](https://doi.org/10.1016/j.jmb.2011.12.002) (not read in full)), plus 1WKW
and 3AM7. The specificity control is unusually good: the paralogue 4EHP/eIF4E2 binds the same
4E-BP1 peptide (5NVN), so cross-reactivity is measurable against a real protein rather than a
scramble. The interface is otherwise clean of generated binders; the only protein-based
precedent is an engineered antibody fragment, <cite index="27-1">an autonomous VH domain raised to
modulate intracellular pathways and interrogate the eIF4F complex</cite>
([Frosi et al. 2022](https://doi.org/10.1038/s41467-022-32463-1) (not read in full)), which is
selection-derived, not designed. No approved drug acts at this interface.

## Targets to avoid, and why

| Interface | Reason to drop |
|---|---|
| β-catenin–BCL9 | <cite index="28-1">De novo designed miniproteins disrupting BCL9–β-catenin were published in 2026</cite> ([Dai et al. 2026](https://doi.org/10.1016/j.ijbiomac.2026.152719) (not read in full)) |
| LEDGF PWWP–HIV IN | Designed proteinaceous binders published ([Vantieghem et al. 2026](https://doi.org/10.1002/pro.70726) (not read in full)) |
| MYC–MAX | Designed binders published ([Prakash et al. 2026](https://doi.org/10.3390/biologics6010009) (not read in full)) |
| STAT3 | Minibinders designed against specific sites ([Sragovicz & Tobias 2026](https://doi.org/10.64898/2026.10.24.761574) (not read in full)) |
| KEAP1–NRF2 | Repeatedly designed, including RFdiffusion-guided peptides ([Morena et al. 2025](https://doi.org/10.1016/j.csbj.2025.02.032) (not read in full)) |
| Nucleosome acidic patch | BindCraft peptides designed and validated ([Oleinikov et al. 2026](https://doi.org/10.3389/fbioe.2026.1946220) (not read in full)) |
| HPV16 E6–E6AP | Good geometry (4GIZ, [Zanier et al. 2013](https://doi.org/10.1126/science.1229934) (not read in full)) but crowded: an AI-designed peptide P9 ([Hua et al. 2026](https://doi.org/10.1016/j.jconrel.2025.114536) (not read in full)), stapled covalent peptides ([Emanuelson et al. 2025](https://doi.org/10.1021/acschembio.4c00878) (not read in full)), plus a nanobody and an affibody |
| PfAMA1–RON2 | Clean of designed binders, 1.6 Å complex (3SRI, [Vulliez-Le Normand et al. 2012](https://doi.org/10.1371/journal.ppat.1002755) (not read in full)), but <cite index="29-1">the D2 loop partially covers the RON2-binding site, must be displaced for invasion, and is very mobile</cite> ([Saul et al. 2024](https://doi.org/10.1016/j.yjsbx.2024.100110) (not read in full)) — a conformational-selection problem on top of the design problem |
| NEK7–NLRP3 | Mechanism now contested: <cite index="30-1">NEK7 accelerates but is in principle dispensable for NLRP3 activation, so therapeutic targeting of the NEK7–NLRP3 interaction might have an incomplete effect</cite> ([Wöhrle et al. 2026](https://doi.org/10.1016/j.jmb.2026.169960) (not read in full)) |
| ~~CBFβ–RUNX1~~ | **Moved out of this list — see "Second sweep" below.** The demotion rested on the discredited secondary-structure criterion |
| RB1 pocket–E7 LxCxE | 1GUX at 1.85 Å ([Lee et al. 1998](https://doi.org/10.1038/36038) (not read in full)), but the motif binds as an extended strand, not a helix |

## Tools to run in parallel with BindCraft

Run a pre-filter first. Two cheap models now triage designability before you commit GPU-days:
<cite index="31-1">IARA, a graph neural network trained on BindCraft trajectories, maps binder
designability of an input protein in seconds using seven residue features, and identified the
optimal binding interface for practically all validation targets across BindCraft, RFdiffusion
and BoltzGen runs</cite> ([Almeida-Souza 2026](https://doi.org/10.64898/2026.04.16.718848) (not read in full)),
and Surf2Spot predicts partner-independent binder hotspots
([Zhao et al. 2026](https://doi.org/10.1093/bib/bbag542) (not read in full)). For any human target,
also check whether candidates already exist: <cite index="32-1">the Human Bindome embeds BindCraft
in a parallelised framework with automated domain-level target selection and reports 306,146 binder
candidates covering 8,296 human proteins, 40.9% of the proteome, each with a sequence, a predicted
complex and confidence metrics, at bindome.epfl.ch</cite>
([Wenckstern et al. 2026](https://doi.org/10.64898/2026.07.30.741542) (not read in full)).
Querying MORC2 there would tell you directly whether anyone's BindCraft run has ever produced a
confident candidate against it.

| Tool | What it is | Why it fails differently from BindCraft |
|---|---|---|
| **BoltzGen** | <cite index="33-1">An all-atom generative model for proteins and peptides binding a wide range of biomolecular targets, unifying design and structure prediction, controlled by a design specification language over covalent bonds, structure constraints and binding sites, validated in eight campaigns across 26 targets spanning nanobodies to disulfide-bonded peptides and disordered proteins to small molecules, with weights, data and code released</cite> ([Stark et al. 2025](https://doi.org/10.1101/2025.11.20.689494) (not read in full)) | Different objective entirely; <cite index="33-1">it identified nanobody binders for targets with low similarity to proteins with known bound structures</cite>. The strongest single parallel bet |
| **RFdiffusion + ProteinMPNN + AF2 initial guess** | The canonical alternative pipeline | Keeps the target fixed instead of co-folding it, so it succeeds and fails on different targets than BindCraft's induced-fit hallucination |
| **β-pairing targeted RFdiffusion** | Binder design through engineered β-strand pairing ([Sappington et al. 2026](https://doi.org/10.1038/s41467-025-67866-3) (not read in full)) | The one method actually matched to a strand-mediated interface. This is what you would use if you keep MORC2, or go to CBFβ–RUNX1 |
| **RFdiffusion3** | <cite index="34-1">Free-atom diffusion satisfying complex atomic constraints faster and more accurately than previous methods across challenges from enzyme to RNA design</cite> ([Butcher et al. 2026](https://doi.org/10.1126/science.aeh2982) (not read in full)) | All-atom, so cofactors can be held in context — relevant if a target keeps ANP/Mg/Zn nearby |
| **PartialCraft** | Partial and modular binder design ([Silke et al. 2026](https://doi.org/10.64898/2026.12.07.771309) (not read in full)) | Built for cases where whole-binder hallucination collapses |
| **RFpeptides** | <cite index="35-1">Accurate de novo design of high-affinity protein-binding macrocycles</cite> ([Rettie et al. 2025](https://doi.org/10.1038/s41589-025-01929-w) (not read in full)) | A different modality for the same epitope, useful where a 60–90-residue scaffold cannot seat |
| **Germinal** | <cite index="36-1">Efficient generation of epitope-targeted antibodies</cite> ([Mille-Fragoso et al. 2026](https://doi.org/10.1038/s41587-026-03187-0) (not read in full)); OpenGerminal is an open reimplementation | CDR-loop interfaces, which neither BindCraft nor vanilla RFdiffusion can produce |

Also change your scoring. Interface PAE and ipTM are weak discriminators of affinity —
<cite index="1-6">i_pTM discriminated on- from off-target binding but does not correlate with
affinity</cite> ([Pacesa et al. 2025](https://doi.org/10.1038/s41586-025-09429-6)) — and the
community has moved to AlphaFold initial-guess re-scoring plus ipSAE. For orientation on the
field as a whole, a current review covers the generation methods and their open problems
([Khramushin et al. 2026](https://doi.org/10.1016/j.sbi.2026.103240) (not read in full)); a recent
preprint also tests directly how far disordered regions can be bound at all
([Sztangierska et al. 2026](https://doi.org/10.64898/2026.12.07.772011) (not read in full)),
which matters for any epitope near a flexible terminus.

## If you keep MORC2 anyway

Three things are worth trying before abandoning it, in order of cost: relax the filters to see
whether any interface forms at all, which distinguishes "nothing binds" from "nothing passes";
drop the hotspot restraints entirely and let the design loss choose the site, since
<cite index="1-5">hotspots are optional and the binding site is otherwise chosen by the combined
design loss</cite>, then check where the trajectories actually land; and switch to β-pairing
targeted RFdiffusion, which is the method built for strand-mediated contacts like the one
around Y18.

## What the project can and cannot claim

Interface occupancy supports a competitive-blocking hypothesis and nothing more. Affinity,
disruption of the native association, and any downstream consequence remain separate
experimental questions, exactly as your MORC2 write-up already states. For the influenza target
specifically, note that peptide inhibition of PA–PB1 is already demonstrated, so the contribution
is the design method and the generated scaffolds, not the discovery that the interface is
blockable.

## Structures to download

| Interface | PDB | Resolution | Notes |
|---|---|---|---|
| PA C-terminal domain + optimised peptide | 6SYI | 1.6 Å | Best design template; no ligands |
| PA(C)–PB1(N) | 2ZNL, 3CM8 | 2.3 Å, 2.9 Å | Native complexes for footprint overlap |
| Influenza B polymerase | 7Z43 | 3.1 Å | Specificity control |
| FluPol + Pol II CTD | 5M3H, 7Z4O | 2.5 Å, 3.4 Å | Second and third interfaces in the pathway |
| Apo SHOC2 | 7T7A | 1.79 Å | Design target |
| SHOC2–PP1c–MRAS | 7UPI | 2.89 Å | Native footprint, cryo-EM |
| eIF4E + 4E-BP1 peptide, cap-free | 3U7X | 2.1 Å | Design target |
| 4EHP + 4E-BP1 | 5NVN | 1.9 Å | Paralogue specificity control |

| CBFβ–RUNX1 Runt, DNA-free | 1E50 | 2.6 Å | Design target (see below) |
| CBFβ–RUNX1–DNA | 1H9D | 2.6 Å | Native footprint in the DNA-bound state |

Structure metadata is from RCSB PDB (CC0).

## Second sweep, without the secondary-structure filter

Once criterion 1 is restated on epitope chemistry, β-strand and extended-peptide interfaces stop
being disqualified. With β-pairing conditioning they become actively favourable, since that method
exists precisely to complement polar groups on target edge strands. A second search over that class
produced one promotion, one optional extra and a set of clearances.

**Promoted: CBFβ–RUNX1 Runt domain (inv(16) AML).** The disease is defined by a single genetic
lesion, and the mechanism is interface-level rather than enzymatic:
(cite index="38-1">inv(16) AML is defined by the CBFB::MYH11 fusion producing CBFβ-SMMHC, which
promotes leukemogenesis through aberrant protein–protein interactions, most notably by binding
RUNX1 with enhanced avidity through both the native CBFβ interface and fusion-specific determinants
within the myosin tail</cite> ([Kamel et al. 2026a](https://doi.org/10.1016/j.prp.2026.156607) (not read in full)).
The interface is chemical-probe validated without being drugged:
(cite index="39-1">the bivalent inhibitor AI-10-49 selectively binds CBFβ-SMMHC, displacing RUNX1 and
restoring RUNX1 transcriptional function, and delays leukemia progression in murine models</cite>
([Kamel et al. 2026b](https://doi.org/10.1007/s12672-026-05066-1) (not read in full)). Criterion 3 is
satisfied in the "drug exists but has significant problems" sense rather than the "no drug" sense:
(cite index="40-1">CBF-AML is regarded as favorable-risk AML but remains challenging, with relapse
rates around 40–50%</cite> ([Testa & Cerchione 2026](https://doi.org/10.3390/hematolrep18050074) (not read in full)).
No designed binder, nanobody, DARPin, monobody or affibody was found against this interface.
**PDB 1E50 at 2.6 Å is the DNA-free AML1/CBFβ heterodimer**
([Warren et al. 2000](https://doi.org/10.1093/emboj/19.12.3004) (not read in full)) — the right
starting coordinates, with 1H9D as the DNA-bound comparison.

One design subtlety must be decided before any trajectory is run, and it is the same selectivity
question MORC2 raised. Because the fusion binds RUNX1 *more* tightly than wild-type CBFβ, a binder
aimed at the Runt domain's CBFβ-binding surface would block normal CBF as well as the oncoprotein.
The selective play is to target CBFβ itself, or the fusion-specific myosin-tail determinants, and
to use wild-type CBFβ as the counter-screen rather than as the target. State which of these the
campaign is doing.

**Optional extra: influenza A nucleoprotein oligomerisation.** Clean of designed and
selection-derived protein binders, essential for RNP assembly, no approved drug. Weaker than PA–PB1
on one axis that matters: the oligomerisation interface is largely captured in low-resolution
helical reconstructions, and the best ordered entries are nucleotide complexes such as 7DXP at 2.3 Å
([Tang et al. 2021](https://doi.org/10.1093/nar/gkab203) (not read in full)). Take it only as a
second interface alongside PA–PB1, not as a primary.

**Cleared but not recommended, with the reason:**

| Interface | Status |
|---|---|
| HBx–DDB1 (HBV) | No designed binders, high unmet need, but the only structures are recent cryo-EM at 3.12 Å for the head region and ~7.2 Å beyond it ([Cheng et al. 2026](https://doi.org/10.1038/s41422-026-01251-7) (not read in full)), and blocking DDB1's DCAF cleft hits a host hub — a selectivity problem, not a design problem |
| XIAP BIR3–SMAC | No designed binders, but the AVPI groove accommodates four residues, giving a minibinder almost nothing to bury, and twenty years of SMAC-mimetic chemistry leaves little novelty |
| Flavivirus NS2B–NS3 | No designed binders and no approved dengue antiviral, but NS2B is an obligate folding cofactor, so "displacement" and "preventing folding" are hard to separate mechanistically |
| α1-antitrypsin polymerisation | No designed binders, real unmet need, but the acceptor site is the same one the reactive-centre loop must occupy for normal inhibitory function |
| PP2A B56–LxxIxE | Clean, but the therapeutic direction is enhancement rather than blockade |
| MLKL–RIPK3, EBNA1 | Clean of designed binders; interfaces less well characterised than the recommended three |
| PCNA–PIP box | **Taken** — designed peptide binders and nanobodies published as PROTAC starting points ([Zhao et al. 2025](https://doi.org/10.1016/j.ijbiomac.2025.142667) (not read in full)) |

**Conclusion of the second sweep:** nothing displaces PA–PB1 as primary. CBFβ–RUNX1 replaces eIF4E
as the recommended third, because the disease is a named genetic lesion rather than "cancer broadly"
and the interface has no protein-binder precedent at all. eIF4E remains a viable fallback.

## Handoff specification for the implementing agent

This report is **input material, not instructions**. Where it conflicts with the course project
instructions, the project instructions win. Nothing below should be taken as a licence to skip a
step the brief requires.

### What to reuse from the MORC2 repo, and what not to

Reusable, and worth keeping: the numbering-map discipline (canonical UniProt numbering alongside
PDB author numbering, with missing segments recorded rather than rebuilt), the burial-on-complex-
formation and solvent-exposure measurements, the ChimeraX view scripts, the checksum and
reproducibility scaffolding, and the cross-structure patch-consistency comparison. That machinery
is target-agnostic and it is the part of the previous work that still pays.

Do not carry over: the hotspot-selection rationale, the binder length window, or the filter
thresholds. Those were tuned against a target that the current analysis says was mis-selected.

### Target preparation, per target

For each target, the prepared file should be a single protein chain or minimal domain, waters and
hydrogens stripped, no minimisation or remodelling, with a numbering map to the canonical sequence
and unresolved segments recorded. Specifically:

- **PA–PB1 (primary).** Prepare the PA C-terminal domain alone from 6SYI, with the bound peptide
  removed and retained separately as the native-footprint reference. 2ZNL and 3CM8 give the native
  complex for overlap analysis. The target carries no cofactor at the interface, so nothing has to
  be held in context. Keep the removed peptide: it is both the footprint ground truth and the
  positive control.
- **SHOC2.** Prepare SHOC2 alone from 7T7A, which is already the apo crystal structure. 7UPI gives
  the holo footprint. Target the SHOC2–MRAS face, not the SHOC2–PP1C face.
- **CBFβ–RUNX1.** Prepare from 1E50, which is DNA-free. Decide and record which subunit is the
  target per the selectivity note above.

### Hotspot specification

Run the designability triage before committing to hotspots, and record its output. Then, for
SHOC2, the published mutational evidence names the residues to centre on: Met173 with the MRAS
Ala76/Met77 hydrophobic patch, plus Arg200 and Met219, whose mutation abolished binding in cells.
For PA–PB1 the bound peptide in 6SYI defines the cavity directly, so derive hotspots from the
residues contacting it rather than choosing them by inspection.

Run at least one arm with hotspots omitted entirely, letting the design loss choose the site, and
compare where it lands against the native footprint. On the previous campaign this arm was never
run, and it is the cheapest way to distinguish a bad site from a bad pipeline.

### Filter cascade

Record a predeclared compute budget, binder length range, seeds and thresholds before generating,
as the brief requires. Two changes from the previous campaign:

1. Do not gate on interface PAE or ipTM alone. i_pTM discriminates on-target from off-target
   binding but does not track affinity. Re-score accepted designs through AlphaFold initial-guess
   with the designed pose as the seed, and rank on ipSAE.
2. Run a relaxed-filter arm first, purely diagnostically, to establish whether any interface forms
   at all before tightening. Three days producing zero accepted designs carries almost no
   information; three days producing a hundred low-quality interfaces carries a lot.

Report interface buried surface area, clash count, hotspot engagement mapped back to canonical
numbering, secondary structure of the designed interface, and the confidence metrics, for every
design that survives.

### Controls and counter-screens

- **Positive control:** the native partner peptide or domain, folded by the same predictor under
  the same settings. Without it, a low confidence score cannot be attributed to the design.
- **Negative controls:** shuffled-sequence designs retaining composition, and designs re-predicted
  against an unrelated target of similar size.
- **Specificity counter-screens:** for PA–PB1, influenza B polymerase (7Z43) and PA from divergent
  influenza A subtypes; for SHOC2, other leucine-rich-repeat proteins and MRAS versus HRAS, KRAS
  and NRAS; for CBFβ–RUNX1, wild-type CBFβ if the fusion is the target, and RUNX2 and RUNX3 Runt
  domains in either case.

### Competition analysis

Superpose each finalist complex onto the native partner complex and report the overlap explicitly:
which native contacts the design occludes, how much of the native buried area it covers, and
whether it clashes with the native partner. This is the only part of the work that speaks to the
blocking hypothesis, and it should be reported as a quantity, not as a picture.

### Independent reassessment

Re-predict finalists with Boltz-2 or AF3 from sequence, several seeds each, without supplying the
designed pose or hotspot restraints, and report seed-to-seed variance rather than the best seed.
A design that only reproduces under its own pose seed has not been independently reassessed.

### Failure triage, in order of cost

If a target yields nothing: relax filters to test whether interfaces form; drop hotspots and let
the loss choose; widen the binder length range in both directions; switch generator; switch to
β-pairing conditioning if the epitope presents an edge strand; and only then change target. Record
which rung was reached, because the funnel the brief asks for is more informative with the failures
in it than without.

### Mapping to the brief

Research question 1 is answered by the designability triage plus the accessibility analysis in the
full-length and assembly context. Question 2 by the generation-to-acceptance funnel with clash and
geometry statistics. Question 3 by the AF3 or Boltz-2 reassessment with multiple seeds, reported as
rank change, not as agreement. Question 4 by the superposition and the counter-screens together.

### Scope note

A designed binder that occupies the interface supports a blocking hypothesis and nothing further.
Affinity, disruption of the native association in cells, and any phenotype remain separate
experimental questions. For PA–PB1 in particular, peptide inhibition of this interface is already
published, so the contribution is the design method and the generated scaffolds, not the discovery
that the interface can be blocked.
