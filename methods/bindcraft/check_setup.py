#!/usr/bin/env python3
"""Validate a BindCraft campaign's inputs and, optionally, the runtime and GPU.

Starts no designs. Every check is derived from campaigns.json and the prepared
coordinates, so adding a target needs no edit here.

    python check_setup.py                       # all campaigns, config only
    python check_setup.py --campaign pa_pb1_bindcraft_minibinder --gpu
"""
from __future__ import annotations

import argparse
import importlib
import importlib.util
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def ca_residues(pdb: Path) -> dict[tuple[str, int], str]:
    """Author chain and residue number to residue name, from CA records."""
    out = {}
    for line in pdb.read_text().splitlines():
        if line.startswith("ATOM  ") and line[12:16].strip() == "CA":
            out[(line[21], int(line[22:26]))] = line[17:20]
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bindcraft-dir", default="/scratch/esevinc22/BindCraft")
    ap.add_argument("--campaign", help="Check only this campaign id.")
    ap.add_argument("--config-only", action="store_true")
    ap.add_argument("--gpu", action="store_true",
                    help="Import BindCraft and confirm JAX sees a GPU. Needs an allocation.")
    args = ap.parse_args()

    bindcraft = Path(args.bindcraft_dir).resolve()
    errors: list[str] = []

    def check(ok, message):
        print(("PASS: " if ok else "FAIL: ") + message)
        if not ok:
            errors.append(message)

    registry = json.loads((HERE / "campaigns.json").read_text())
    campaigns = {k: v for k, v in registry.items() if not k.startswith("_")}
    if args.campaign:
        if args.campaign not in campaigns:
            print(f"Unknown campaign {args.campaign!r}. Known: {', '.join(sorted(campaigns))}")
            return 2
        campaigns = {args.campaign: campaigns[args.campaign]}

    target_keys = set(json.loads((bindcraft / "settings_target/PDL1.json").read_text()))
    advanced_keys = set(json.loads(
        (bindcraft / "settings_advanced/default_4stage_multimer.json").read_text()))
    filter_keys = set(json.loads(
        (bindcraft / "settings_filters/default_filters.json").read_text()))

    outputs: list[str] = []
    for name, campaign in campaigns.items():
        print(f"\n--- {name}: {campaign['description']}")
        for key in ("settings_target", "settings_advanced", "settings_filters"):
            check((HERE / campaign[key]).is_file(), f"{name}: {key} file present")

        target = json.loads((HERE / campaign["settings_target"]).read_text())
        check(set(target) == target_keys, f"{name}: target keys match the installed schema")

        advanced = json.loads((HERE / campaign["settings_advanced"]).read_text())
        check(set(advanced) == advanced_keys, f"{name}: advanced keys match the installed schema")

        filters = json.loads((HERE / campaign["settings_filters"]).read_text())
        check(set(filters) == filter_keys, f"{name}: filter keys match the installed schema")

        lengths = target["lengths"]
        check(len(lengths) == 2 and 0 < lengths[0] <= lengths[1],
              f"{name}: binder length range {lengths} is ordered and positive")
        check(isinstance(target["number_of_final_designs"], int)
              and target["number_of_final_designs"] > 0,
              f"{name}: positive accepted-design goal")

        pdb = Path(target["starting_pdb"])
        check(pdb.is_absolute() and pdb.is_file(), f"{name}: prepared target exists")
        if pdb.is_file():
            residues = ca_residues(pdb)
            chains = {c for c, _ in residues}
            check(chains == {target["chains"]},
                  f"{name}: prepared file holds exactly chain {target['chains']} (found {sorted(chains)})")
            hotspots = [h.strip() for h in target["target_hotspot_residues"].split(",") if h.strip()]
            check(set(hotspots) == set(campaign["expected_hotspot_residues"]),
                  f"{name}: hotspot string matches the registry")
            for hotspot, expected in campaign["expected_hotspot_residues"].items():
                found = residues.get((hotspot[0], int(hotspot[1:])))
                check(found == expected,
                      f"{name}: hotspot {hotspot} is {expected} (found {found})")

        output = Path(target["design_path"])
        check(output.is_absolute(), f"{name}: absolute output path")
        outputs.append(str(output))

    check(len(set(outputs)) == len(outputs), "every campaign writes to its own directory")

    if not args.config_only:
        print(f"\n--- runtime\nPython: {sys.executable}")
        for module in ["numpy", "pandas", "matplotlib", "scipy", "Bio",
                       "jax", "jaxlib", "colabdesign", "pyrosetta"]:
            check(importlib.util.find_spec(module) is not None, f"module installed: {module}")

        advanced = json.loads((HERE / "settings_advanced/minibinder_4stage.json").read_text())
        data_dir = Path(advanced["af_params_dir"] or str(bindcraft))
        models = ["model_1_ptm", "model_2_ptm"] + [f"model_{n}_multimer_v3" for n in range(1, 6)]
        for model in models:
            candidates = [data_dir / sub / (prefix + model + ".npz")
                          for sub in ("params", "") for prefix in ("params_", "")]
            check(any(p.is_file() and p.stat().st_size > 1024 * 1024 for p in candidates),
                  f"AF2 weight file present: {model}")
        for key, filename in [("dssp_path", "dssp"), ("dalphaball_path", "DAlphaBall.gcc")]:
            path = Path(advanced[key] or str(bindcraft / "functions" / filename))
            check(path.is_file() and os.access(str(path), os.X_OK), f"executable: {path}")

        if args.gpu and not errors:
            try:
                sys.path.insert(0, str(bindcraft))
                importlib.import_module("functions")
                jax = importlib.import_module("jax")
                devices = jax.devices()
                check(any(d.platform == "gpu" for d in devices), f"JAX GPU devices: {devices}")
            except Exception as exc:
                check(False, f"runtime imports / GPU initialisation: {exc}")

    print(f"\n{len(errors)} failed checks; no design was started.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
