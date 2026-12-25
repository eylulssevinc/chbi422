#!/usr/bin/env python3
"""Prepare a single-chain design target from a deposited structure.

Follows the preparation discipline carried over from the retired MORC2
reference: extract one chain, drop waters and hydrogens, drop crystallisation
additives, do not minimise or rebuild anything, and record what was removed and
what was never observed. Missing segments are reported, never modelled.

Writes, under the chosen output directory:
    <name>_target.pdb        the prepared design target, protein only
    <name>_target.cif        the same chain in mmCIF, for tools that select on
                             label_seq_id (BoltzGen)
    <name>_partner.pdb       the native partner chain(s), kept separately as the
                             footprint reference and positive control
    <name>_observed.fasta    the sequence actually present in the coordinates
    <name>_preparation.json  what was kept, what was dropped, where the gaps are

Usage:
    python scripts/prepare_target.py targets/pa_pb1/raw/6SYI.cif \
        --target-chain A --partner-chains B \
        --name PA_6SYI_A --out-dir targets/pa_pb1/prepared
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import gemmi

# Common crystallisation and cryoprotection additives. These are dropped from
# the prepared target: they are artefacts of the experiment, not cofactors of
# the interface. Anything else found is kept and reported, so that a real
# cofactor is never silently discarded.
ADDITIVES = {
    "HOH", "DOD", "EDO", "PGE", "PEG", "P6G", "1PE", "2PE", "GOL", "MPD",
    "SO4", "PO4", "ACT", "ACY", "CL", "NA", "K", "BR", "IOD", "NO3", "FMT",
    "DMS", "TRS", "EPE", "IMD", "CIT", "MES", "BME", "TLA", "MLI", "UNX",
}


def one_letter(chain: gemmi.Chain) -> str:
    return gemmi.one_letter_code(chain.get_polymer().extract_sequence())


def gaps(chain: gemmi.Chain) -> list[dict]:
    """Breaks in author numbering among observed polymer residues."""
    numbers = [r.seqid.num for r in chain.get_polymer()]
    out = []
    for before, after in zip(numbers, numbers[1:]):
        if after != before + 1:
            out.append({"after_auth_seq_id": before,
                        "before_auth_seq_id": after,
                        "missing_residues": after - before - 1})
    return out


def subset(structure: gemmi.Structure, chain_ids: list[str],
           keep_het: bool) -> tuple[gemmi.Structure, list[str]]:
    """A copy of the structure holding only the named chains."""
    out = gemmi.Structure()
    out.name = structure.name
    out.spacegroup_hm = structure.spacegroup_hm
    out.cell = structure.cell
    out.resolution = structure.resolution
    model = gemmi.Model("1")
    dropped: list[str] = []
    for chain in structure[0]:
        if chain.name not in chain_ids:
            continue
        fresh = gemmi.Chain(chain.name)
        for residue in chain:
            if residue.name in ADDITIVES:
                dropped.append(f"{chain.name}/{residue.name}{residue.seqid.num}")
                continue
            if residue.het_flag == "H" and not keep_het:
                dropped.append(f"{chain.name}/{residue.name}{residue.seqid.num}")
                continue
            clean = gemmi.Residue()
            clean.name = residue.name
            clean.seqid = residue.seqid
            clean.het_flag = residue.het_flag
            for atom in residue:
                if atom.element == gemmi.Element("H"):
                    continue
                if atom.altloc not in ("", "\x00", "A"):
                    continue
                copy = gemmi.Atom()
                copy.name, copy.element = atom.name, atom.element
                copy.pos, copy.occ, copy.b_iso = atom.pos, atom.occ, atom.b_iso
                copy.altloc = "\x00"
                clean.add_atom(copy)
            if len(clean):
                fresh.add_residue(clean)
        model.add_chain(fresh)
    out.add_model(model)
    out.setup_entities()
    # Declare each polymer entity's sequence as exactly the residues that were
    # observed. Two things depend on this. Without it the exported mmCIF carries
    # "." in every label_seq_id and no _entity_poly_seq category at all, and
    # BoltzGen's mmCIF reader refuses the file; and it fixes the meaning of a
    # label_seq_id selection to "nth observed residue", which is the only
    # numbering this prepared file can honestly support, since unobserved
    # positions were never modelled. The preparation record states the author
    # numbering and the gaps so the two can always be reconciled.
    for entity, chain in zip(out.entities, out[0]):
        if entity.entity_type == gemmi.EntityType.Polymer and not entity.full_sequence:
            entity.full_sequence = [r.name for r in chain.get_polymer()]
    # gemmi invents subchain ids such as "Axp", and those become label_asym_id
    # in the exported mmCIF. BoltzGen matches a spec's chain id against
    # label_asym_id, so a spec written against the author chain would be
    # rejected. Force the two to agree.
    for chain in out[0]:
        for residue in chain:
            residue.subchain = chain.name
    for entity in out.entities:
        entity.subchains = [c.name for c in out[0]]
    out.assign_label_seq_id(True)
    return out, dropped


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("structure", type=Path)
    ap.add_argument("--target-chain", required=True)
    ap.add_argument("--partner-chains", default="",
                    help="Comma-separated chains kept separately as the native partner.")
    ap.add_argument("--keep-het", action="store_true",
                    help="Keep non-additive heteroatoms in the target (cofactors).")
    ap.add_argument("--name", required=True)
    ap.add_argument("--out-dir", required=True, type=Path)
    args = ap.parse_args()

    args.out_dir.mkdir(parents=True, exist_ok=True)
    structure = gemmi.read_structure(str(args.structure))
    structure.setup_entities()
    structure.remove_alternative_conformations()
    structure.remove_hydrogens()
    structure.remove_waters()

    target, dropped = subset(structure, [args.target_chain], args.keep_het)
    chain = target[0][args.target_chain]
    numbers = [r.seqid.num for r in chain.get_polymer()]

    target.write_pdb(str(args.out_dir / f"{args.name}_target.pdb"))
    doc = target.make_mmcif_document()
    doc.write_file(str(args.out_dir / f"{args.name}_target.cif"))

    sequence = one_letter(chain)
    (args.out_dir / f"{args.name}_observed.fasta").write_text(
        f">{args.name} observed residues {numbers[0]}-{numbers[-1]} "
        f"from {args.structure.name} chain {args.target_chain}\n"
        + "\n".join(sequence[i:i + 60] for i in range(0, len(sequence), 60)) + "\n"
    )

    record = {
        "source_structure": args.structure.name,
        "resolution_angstrom": structure.resolution,
        "target_chain": args.target_chain,
        "observed_residues": len(numbers),
        "auth_numbering_range": [numbers[0], numbers[-1]],
        "internal_gaps": gaps(chain),
        "dropped_residues": sorted(set(dropped)),
        "kept_heteroatoms": sorted({
            r.name for r in chain if r.het_flag == "H"
        }),
        "observed_sequence": sequence,
        "treatment": (
            "Waters, hydrogens and alternate conformations beyond A removed; "
            "listed crystallisation additives removed. No minimisation, no "
            "rebuilding, no renumbering. Unobserved residues are absent, not modelled."
        ),
    }

    partner_chains = [c.strip() for c in args.partner_chains.split(",") if c.strip()]
    if partner_chains:
        partner, _ = subset(structure, partner_chains, args.keep_het)
        partner.write_pdb(str(args.out_dir / f"{args.name}_partner.pdb"))
        record["partner_chains"] = {
            c: {
                "observed_residues": len(partner[0][c].get_polymer()),
                "sequence": one_letter(partner[0][c]),
            }
            for c in partner_chains
        }

    (args.out_dir / f"{args.name}_preparation.json").write_text(
        json.dumps(record, indent=2) + "\n")

    print(f"{args.name}: {len(numbers)} residues, auth {numbers[0]}-{numbers[-1]}, "
          f"{len(record['internal_gaps'])} internal gaps, "
          f"dropped {len(record['dropped_residues'])} additive/het residues")


if __name__ == "__main__":
    main()
