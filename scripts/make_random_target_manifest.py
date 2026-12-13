#!/usr/bin/env python
"""Randomized-target subset (docs/phase3_plan.md section 3d).

    python scripts/make_random_target_manifest.py          # writes configs/rt_40.json
    python scripts/make_random_target_manifest.py --check  # verifies the committed file

Rule (decided 2026-12-13, before any run): take the first 2 images of each class in
configs/conv_100.json order (20 classes, 40 images). Each image gets its own target, drawn with
numpy default_rng(9876) in manifest order from the 20 benchmark class names, excluding the image's
own class and the target that class had in the fixed-target design. Targets therefore vary within
a class, so class and target are no longer confounded.
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SRC, OUT = ROOT / "configs/conv_100.json", ROOT / "configs/rt_40.json"
RULE = ("first 2 images per class in conv_100 order; per-image target drawn with default_rng(9876) "
        "from the 20 benchmark classes excluding the own class and the old fixed target")


def build() -> dict:
    src = json.loads(SRC.read_text())
    per, picked = defaultdict(int), []
    for s in src["samples"]:
        if per[s["wnid"]] < 2:
            per[s["wnid"]] += 1
            picked.append(dict(s))
    classes = {}
    for s in src["samples"]:
        classes[s["wnid"]] = (s["class_id"], s["class_name"])
    wnids = sorted(classes)
    rng = np.random.default_rng(9876)
    for s in picked:
        ok = [w for w in wnids if w not in (s["wnid"], s["target_wnid"])]
        w = ok[int(rng.integers(len(ok)))]
        s["target_wnid"], (s["target_class_id"], s["target_class_name"]) = w, classes[w]
    out = {k: v for k, v in src.items() if k != "samples"}
    out["rt"] = {"parent_manifest": "configs/conv_100.json", "rng": 9876, "n": len(picked), "rule": RULE}
    out["samples"] = picked
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    new = build()
    if a.check:
        assert json.loads(OUT.read_text()) == new, "configs/rt_40.json differs from the rule"
        print("ok")
    else:
        OUT.write_text(json.dumps(new, indent=1) + "\n")
        print("wrote", OUT, len(new["samples"]))


if __name__ == "__main__":
    main()
