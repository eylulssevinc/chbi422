#!/usr/bin/env python3
"""One-screen progress report for every campaign under the runs directory.

Reads only what the generators have already written, so it is safe to run
against a live job. Reports the funnel BindCraft produces (trajectories
attempted, relaxed, rejected low-confidence or clashing, MPNN candidates,
accepted designs) and, for the accepted and candidate sets, the distribution of
the confidence metrics that actually decide acceptance.

A zero in the accepted column is only informative next to the MPNN column: the
point of the relaxed-filter arm is to tell "no interface forms" apart from
"interfaces form and miss the gate".

Usage:
    python scripts/campaign_status.py
    python scripts/campaign_status.py --runs-dir /scratch/esevinc22/chbi422-runs
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from statistics import median


def count_pdbs(path: Path) -> int:
    return len(list(path.glob("*.pdb"))) if path.is_dir() else 0


def column(rows: list[dict], name: str) -> list[float]:
    out = []
    for row in rows:
        value = row.get(name, "")
        try:
            out.append(float(value))
        except (TypeError, ValueError):
            continue
    return out


def spread(values: list[float]) -> str:
    if not values:
        return "     -"
    return f"{median(values):.2f}/{max(values):.2f}"


def read_csv(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    with path.open(newline="") as handle:
        try:
            return list(csv.DictReader(handle))
        except csv.Error:
            return []


def bindcraft_report(run: Path) -> dict | None:
    trajectory = run / "Trajectory"
    if not trajectory.is_dir():
        return None
    mpnn = read_csv(run / "mpnn_design_stats.csv")
    final = read_csv(run / "final_design_stats.csv")
    return {
        "kind": "bindcraft",
        "attempted": (count_pdbs(trajectory) + count_pdbs(trajectory / "LowConfidence")
                      + count_pdbs(trajectory / "Clashing")),
        "relaxed": count_pdbs(trajectory / "Relaxed"),
        "lowconf": count_pdbs(trajectory / "LowConfidence"),
        "clashing": count_pdbs(trajectory / "Clashing"),
        "mpnn": len(mpnn),
        "accepted": count_pdbs(run / "Accepted"),
        "final_rows": len(final),
        "i_ptm": spread(column(mpnn, "Average_i_pTM")),
        "i_pae": spread(column(mpnn, "Average_i_pAE")),
        "plddt": spread(column(mpnn, "Average_pLDDT")),
    }


def boltzgen_report(run: Path) -> dict | None:
    if not (run / "intermediate_designs").is_dir() and not (run / "config").is_dir():
        return None
    metrics = next(run.glob("**/all_designs_metrics.csv"), None)
    rows = read_csv(metrics) if metrics else []
    return {
        "kind": "boltzgen",
        "intermediate": len(list((run / "intermediate_designs").glob("**/*.cif"))),
        "inverse_folded": len(list((run / "intermediate_designs_inverse_folded").glob("**/*.cif"))),
        "final": len(list((run / "final_ranked_designs").glob("**/*.cif"))),
        "scored": len(rows),
        "iptm": spread(column(rows, "design_to_target_iptm")),
        "rmsd": spread(column(rows, "filter_rmsd")),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs-dir", type=Path,
                    default=Path("/scratch/esevinc22/chbi422-runs"))
    ap.add_argument("--json", action="store_true", help="Emit the raw report.")
    args = ap.parse_args()

    reports: dict[str, dict] = {}
    for run in sorted(p for p in args.runs_dir.iterdir() if p.is_dir()):
        report = bindcraft_report(run) or boltzgen_report(run)
        if report:
            reports[run.name] = report

    if args.json:
        print(json.dumps(reports, indent=2))
        return

    bindcraft = {k: v for k, v in reports.items() if v["kind"] == "bindcraft"}
    if bindcraft:
        print("BindCraft   (median/best over MPNN candidates)")
        print(f"{'campaign':<34}{'tried':>6}{'relax':>6}{'lowcf':>6}{'clash':>6}"
              f"{'mpnn':>6}{'accpt':>6}   {'i_pTM':>11}{'i_pAE':>11}{'pLDDT':>11}")
        for name, r in bindcraft.items():
            print(f"{name:<34}{r['attempted']:>6}{r['relaxed']:>6}{r['lowconf']:>6}"
                  f"{r['clashing']:>6}{r['mpnn']:>6}{r['accepted']:>6}   "
                  f"{r['i_ptm']:>11}{r['i_pae']:>11}{r['plddt']:>11}")
        print("\ni_pTM and pLDDT: higher is better. i_pAE: lower is better.")

    boltzgen = {k: v for k, v in reports.items() if v["kind"] == "boltzgen"}
    if boltzgen:
        print("\nBoltzGen")
        print(f"{'campaign':<34}{'interm':>8}{'ifold':>8}{'scored':>8}{'final':>8}"
              f"   {'iptm':>11}{'rmsd':>11}")
        for name, r in boltzgen.items():
            print(f"{name:<34}{r['intermediate']:>8}{r['inverse_folded']:>8}"
                  f"{r['scored']:>8}{r['final']:>8}   {r['iptm']:>11}{r['rmsd']:>11}")

    if not reports:
        print(f"No campaign output found under {args.runs_dir}")


if __name__ == "__main__":
    main()
