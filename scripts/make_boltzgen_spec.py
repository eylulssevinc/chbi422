#!/usr/bin/env python3
"""Write a BoltzGen design specification from a prepared target and a footprint.

BoltzGen selects target residues by the 1-based ``label_seq_id`` of the stored
polymer sequence, not by the author numbering that BindCraft hotspot strings,
PDB viewers and the literature use. Converting by hand is the obvious way to
put a binding site in the wrong place, so this script reads the prepared mmCIF,
builds the author-to-label map, translates the measured native footprint, and
writes both the spec and the map it used.

Always run ``boltzgen check`` on the result and inspect the annotated mmCIF
before generating: that is the only way to confirm the selection landed where
it was meant to.

Usage:
    python scripts/make_boltzgen_spec.py \
        --target-cif targets/pa_pb1/prepared/PA_6SYI_A_target.cif \
        --target-chain A \
        --footprint-csv targets/pa_pb1/analysis/6SYI_PA_vs_optpeptide.csv \
        --binder-length 12 45 --binder-id P \
        --out methods/boltzgen/specs/pa_pb1_peptide.yaml
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import gemmi


def author_to_label(path: Path, chain_id: str) -> dict[int, int]:
    """Map author residue number to label_seq_id for one chain of an mmCIF."""
    block = gemmi.cif.read(str(path)).sole_block()
    table = block.find(
        "_atom_site.",
        ["auth_asym_id", "label_seq_id", "auth_seq_id", "label_comp_id", "group_PDB"],
    )
    mapping: dict[int, int] = {}
    names: dict[int, str] = {}
    for row in table:
        if row[4] != "ATOM" or row[0] != chain_id or row[1] in (".", "?"):
            continue
        auth, label = int(row[2]), int(row[1])
        mapping.setdefault(auth, label)
        names.setdefault(auth, row[3])
    return mapping, names


def compress(numbers: list[int]) -> str:
    """Render a sorted list as the comma/range notation the spec accepts."""
    numbers = sorted(set(numbers))
    parts, start = [], 0
    while start < len(numbers):
        end = start
        while end + 1 < len(numbers) and numbers[end + 1] == numbers[end] + 1:
            end += 1
        parts.append(f"{numbers[start]}..{numbers[end]}" if end > start else str(numbers[start]))
        start = end + 1
    return ",".join(parts)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--target-cif", required=True, type=Path)
    ap.add_argument("--target-chain", required=True)
    ap.add_argument("--footprint-csv", required=True, type=Path,
                    help="Output of analyze_interface.py for the native complex.")
    ap.add_argument("--min-delta-sasa", type=float, default=10.0,
                    help="Area a residue must lose to the native partner to count (A^2).")
    ap.add_argument("--binder-length", nargs=2, type=int, required=True, metavar=("MIN", "MAX"))
    ap.add_argument("--binder-id", default="P")
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()

    mapping, names = author_to_label(args.target_cif, args.target_chain)

    footprint = []
    for row in csv.DictReader(args.footprint_csv.open()):
        if float(row["delta_sasa"]) >= args.min_delta_sasa:
            footprint.append((int(row["auth_seq_id"]), row["residue"],
                              float(row["delta_sasa"])))
    if not footprint:
        raise SystemExit("No footprint residues passed the buried-area cutoff.")

    missing = [a for a, _, _ in footprint if a not in mapping]
    if missing:
        raise SystemExit(
            f"Footprint residues absent from the prepared target: {missing}. "
            "The footprint and the prepared target must come from the same chain."
        )

    labels = [mapping[a] for a, _, _ in footprint]

    map_path = args.out.with_name(args.out.stem + "_site_map.csv")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with map_path.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["auth_seq_id", "label_seq_id", "residue", "delta_sasa"])
        for auth, name, area in sorted(footprint):
            writer.writerow([auth, mapping[auth], name, area])

    annotation = "\n".join(
        f"#   label {mapping[a]:>4}  =  author {a:>4}  {n}  ({d:.0f} A^2 buried by the native partner)"
        for a, n, d in sorted(footprint)
    )
    low, high = args.binder_length
    spec = f"""# BoltzGen design specification
# Target: {args.target_cif.name} chain {args.target_chain}
# Binding site: the measured native footprint, every residue losing at least
# {args.min_delta_sasa:.0f} A^2 of solvent-accessible surface to the native partner.
#
# Indices below are label_seq_id, which is what BoltzGen selects on. The author
# numbering used elsewhere in this repository is given alongside; the machine
# readable version of this table is {map_path.name}.
#
{annotation}
#
# Verify before generating:
#   boltzgen check {args.out} --output checked/
# then colour the written mmCIF by B-factor and confirm the highlighted surface
# is the intended one.

entities:
  # The designed binder: a peptide of {low} to {high} residues, sequence and
  # structure both generated.
  - protein:
      id: {args.binder_id}
      sequence: {low}..{high}

  # The target, held fixed at its deposited coordinates.
  - file:
      path: {args.target_cif.resolve()}
      include:
        - chain:
            id: {args.target_chain}
      binding_types:
        - chain:
            id: {args.target_chain}
            binding: {compress(labels)}
      structure_groups: "all"
"""
    args.out.write_text(spec)
    print(f"{args.out}: {len(labels)} binding-site residues, "
          f"binder {low}-{high} aa, map written to {map_path}")


if __name__ == "__main__":
    main()
