#!/usr/bin/env python3
"""Measure a native protein-protein interface and propose design hotspots.

Target-agnostic. Given an mmCIF/PDB file, a target chain and one or more
partner chains, this reports per-residue:

  - heavy-atom contacts to the partner within a cutoff
  - solvent-accessible surface area of the target residue in the isolated
    target chain, in the complex, and the area buried on complex formation
  - Kyte-Doolittle hydrophobicity of the residue

and writes a numbering map (author numbering as deposited, the 1-based
``label_seq_id`` index BoltzGen selections use, and the position in the
observed-residue sequence) so that hotspots can be restated in whichever
numbering a design tool expects.

Nothing here is specific to one target: the campaign's selection criteria are
recorded in docs/TARGET_SELECTION.md, not in this script.

Usage:
    python scripts/analyze_interface.py STRUCTURE --target-chain A \
        --partner-chains B --out-prefix targets/pa_pb1/analysis/6SYI_A_vs_B
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import gemmi
from Bio.PDB import MMCIFParser, PDBParser
from Bio.PDB.SASA import ShrakeRupley

# Kyte & Doolittle (1982) J Mol Biol 157:105-132.
KYTE_DOOLITTLE = {
    "ALA": 1.8, "ARG": -4.5, "ASN": -3.5, "ASP": -3.5, "CYS": 2.5,
    "GLN": -3.5, "GLU": -3.5, "GLY": -0.4, "HIS": -3.2, "ILE": 4.5,
    "LEU": 3.8, "LYS": -3.9, "MET": 1.9, "PHE": 2.8, "PRO": -1.6,
    "SER": -0.8, "THR": -0.7, "TRP": -0.9, "TYR": -1.3, "VAL": 4.2,
}

# Tien et al. (2013) PLoS ONE 8:e80635, theoretical maxima. Used only to
# express exposure as a fraction; absolute areas are reported alongside.
MAX_ASA = {
    "ALA": 129.0, "ARG": 274.0, "ASN": 195.0, "ASP": 193.0, "CYS": 167.0,
    "GLN": 225.0, "GLU": 223.0, "GLY": 104.0, "HIS": 224.0, "ILE": 197.0,
    "LEU": 201.0, "LYS": 236.0, "MET": 224.0, "PHE": 240.0, "PRO": 159.0,
    "SER": 155.0, "THR": 172.0, "TRP": 285.0, "TYR": 263.0, "VAL": 174.0,
}


def numbering_map(path: Path, chain_id: str) -> list[dict]:
    """Author numbering, label_seq_id and observed-sequence index for a chain.

    ``label_seq_id`` is the index BoltzGen design specifications select on; the
    author number is what PDB viewers, BindCraft hotspot strings and the
    literature use. Unresolved positions are reported with observed=False so a
    hotspot that lands in a gap is visible rather than silently shifted.
    """
    doc = gemmi.cif.read(str(path))
    block = doc.sole_block()
    rows: list[dict] = []
    seen: set[int] = set()
    table = block.find(
        "_atom_site.",
        ["label_asym_id", "auth_asym_id", "label_seq_id", "auth_seq_id",
         "label_comp_id", "group_PDB"],
    )
    for row in table:
        if row[5] != "ATOM":
            continue
        if row[1] != chain_id:
            continue
        if row[2] in (".", "?"):
            continue
        label_seq = int(row[2])
        if label_seq in seen:
            continue
        seen.add(label_seq)
        rows.append({
            "label_seq_id": label_seq,
            "auth_seq_id": int(row[3]),
            "residue": row[4],
            "label_asym_id": row[0],
            "observed": True,
        })
    rows.sort(key=lambda r: r["label_seq_id"])
    for index, row in enumerate(rows, start=1):
        row["observed_index"] = index
    return rows


def load_model(path: Path):
    parser = MMCIFParser(QUIET=True) if path.suffix == ".cif" else PDBParser(QUIET=True)
    return parser.get_structure(path.stem, str(path))[0]


def strip(chain, keep_waters: bool = False):
    """Drop waters and, optionally, leave heteroatoms in place."""
    for residue in list(chain):
        if residue.id[0] == "W" or residue.get_resname() == "HOH":
            chain.detach_child(residue.id)
        elif not keep_waters and residue.id[0] != " ":
            chain.detach_child(residue.id)


def sasa_by_residue(model, chain_ids: list[str]) -> dict[tuple[str, int], float]:
    """Shrake-Rupley SASA per residue over exactly the named chains."""
    import copy

    subset = copy.deepcopy(model)
    for chain in list(subset):
        if chain.id not in chain_ids:
            subset.detach_child(chain.id)
        else:
            strip(chain)
    ShrakeRupley().compute(subset, level="R")
    return {
        (chain.id, residue.id[1]): residue.sasa
        for chain in subset
        for residue in chain
    }


def contacts(model, target_chain: str, partner_chains: list[str], cutoff: float):
    """Heavy-atom contact counts and minimum distances to the partner."""
    import numpy as np
    from Bio.PDB import NeighborSearch

    partner_atoms = [
        atom
        for chain in model
        if chain.id in partner_chains
        for residue in chain
        if residue.id[0] == " "
        for atom in residue
        if atom.element != "H"
    ]
    if not partner_atoms:
        raise SystemExit(f"No partner atoms found in chains {partner_chains}")
    search = NeighborSearch(partner_atoms)

    result: dict[int, dict] = {}
    for chain in model:
        if chain.id != target_chain:
            continue
        for residue in chain:
            if residue.id[0] != " ":
                continue
            count = 0
            closest = float("inf")
            partners: set[str] = set()
            for atom in residue:
                if atom.element == "H":
                    continue
                for other in search.search(atom.coord, cutoff):
                    count += 1
                    distance = float(np.linalg.norm(atom.coord - other.coord))
                    closest = min(closest, distance)
                    parent = other.get_parent()
                    partners.add(
                        f"{parent.get_parent().id}/{parent.get_resname()}{parent.id[1]}"
                    )
            if count:
                result[residue.id[1]] = {
                    "contacts": count,
                    "min_distance": round(closest, 2),
                    "partners": ";".join(sorted(partners)),
                }
    return result


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("structure", type=Path)
    ap.add_argument("--target-chain", required=True)
    ap.add_argument("--partner-chains", required=True,
                    help="Comma-separated author chain ids forming the native partner.")
    ap.add_argument("--cutoff", type=float, default=5.0,
                    help="Heavy-atom contact cutoff in angstrom (default 5.0).")
    ap.add_argument("--out-prefix", required=True, type=Path)
    args = ap.parse_args()

    partner_chains = [c.strip() for c in args.partner_chains.split(",") if c.strip()]
    model = load_model(args.structure)

    found = sasa_by_residue(model, [args.target_chain])
    bound = sasa_by_residue(model, [args.target_chain] + partner_chains)
    touching = contacts(model, args.target_chain, partner_chains, args.cutoff)

    mapping = {}
    if args.structure.suffix == ".cif":
        mapping = {r["auth_seq_id"]: r for r in numbering_map(args.structure, args.target_chain)}

    rows = []
    for chain in model:
        if chain.id != args.target_chain:
            continue
        for residue in chain:
            if residue.id[0] != " ":
                continue
            number = residue.id[1]
            name = residue.get_resname()
            free = found.get((args.target_chain, number), 0.0)
            complexed = bound.get((args.target_chain, number), 0.0)
            entry = touching.get(number, {})
            rows.append({
                "auth_seq_id": number,
                "label_seq_id": mapping.get(number, {}).get("label_seq_id", ""),
                "observed_index": mapping.get(number, {}).get("observed_index", ""),
                "residue": name,
                "contacts": entry.get("contacts", 0),
                "min_distance": entry.get("min_distance", ""),
                "sasa_free": round(free, 1),
                "sasa_complex": round(complexed, 1),
                "delta_sasa": round(free - complexed, 1),
                "rel_sasa_free": round(free / MAX_ASA[name], 3) if name in MAX_ASA else "",
                "hydropathy": KYTE_DOOLITTLE.get(name, ""),
                "partners": entry.get("partners", ""),
            })

    args.out_prefix.parent.mkdir(parents=True, exist_ok=True)
    csv_path = args.out_prefix.with_suffix(".csv")
    with csv_path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    interface = [r for r in rows if r["delta_sasa"] >= 10.0]
    buried = sum(r["delta_sasa"] for r in interface)
    hydropathy = [r["hydropathy"] for r in interface if r["hydropathy"] != ""]
    summary = {
        "structure": str(args.structure),
        "target_chain": args.target_chain,
        "partner_chains": partner_chains,
        "contact_cutoff_angstrom": args.cutoff,
        "target_residues_observed": len(rows),
        "interface_residues": len(interface),
        "buried_area_target_side_A2": round(buried, 1),
        "mean_interface_hydropathy": round(sum(hydropathy) / len(hydropathy), 2) if hydropathy else None,
        "fraction_interface_hydrophobic": round(
            sum(1 for h in hydropathy if h > 0) / len(hydropathy), 3) if hydropathy else None,
        "interface_residues_by_buried_area": [
            f"{r['residue']}{r['auth_seq_id']}"
            for r in sorted(interface, key=lambda r: -r["delta_sasa"])
        ],
        "note": (
            "delta_sasa is the area the target residue loses when the named partner "
            "chains are present. An interface residue is one losing at least 10 A^2. "
            "Hydropathy is Kyte-Doolittle; positive is hydrophobic."
        ),
    }
    args.out_prefix.with_suffix(".json").write_text(json.dumps(summary, indent=2) + "\n")

    if mapping:
        map_path = args.out_prefix.parent / f"numbering_{args.structure.stem}_{args.target_chain}.csv"
        with map_path.open("w", newline="") as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=["label_seq_id", "auth_seq_id", "observed_index",
                            "residue", "label_asym_id", "observed"],
            )
            writer.writeheader()
            writer.writerows(mapping.values())

    print(f"{args.structure.stem} chain {args.target_chain} vs {','.join(partner_chains)}: "
          f"{summary['interface_residues']} interface residues, "
          f"{summary['buried_area_target_side_A2']} A^2 buried, "
          f"mean hydropathy {summary['mean_interface_hydropathy']}")


if __name__ == "__main__":
    main()
