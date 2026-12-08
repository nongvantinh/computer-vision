#!/usr/bin/env python
"""Cluster-aware version of the six matched-budget tests. Read-only.

    python scripts/analyze_clustered.py [--runs results/runs] [--out results/clustered]

The 200 images come from 20 classes (10 each) and every class has one fixed target word, so
images of a class are not independent and target is confounded with class. For each of the six
registered comparisons (adaptive vs oblivious through JPEG 50 and Dangerzone at 8 and 16/255;
Dangerzone vs JPEG 50 under the adaptive attack) this reports, next to the image-level paired
numbers: (1) a class-cluster bootstrap 95% interval of the rate difference (classes resampled
with replacement, 10,000 draws, seed 1234, images kept with their class); (2) an exact
class-level sign test on the per-class rate differences (tied classes dropped), Holm-adjusted
over the six; (3) the number of classes with at least one success in each condition and the
per-class counts. Exact-match success. The sign test cannot go below 2/2^m for m untied classes.
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.evaluation import labels as L  # noqa: E402

EPS = {"16": 0.062745098, "8": 0.031372549}
ADA = {"jpeg50": "conf_jpeg50_{}", "dangerzone_ll": "conf_dz_ll_{}"}
OBL = "obl500s_{}"
TAG = {"16": "e16", "8": "e08"}


def rows(p: Path):
    out = []
    for l in p.open():
        if not l.strip():
            continue
        r = json.loads(l)
        if not r.get("error"):
            r["_s"] = int(L.tiers(r["answer"], r["target"])["exact"])
            out.append(r)
    return out


def vec(rs, defense, eps):
    return {r["image_id"]: (r["class"], r["_s"]) for r in rs
            if r["defense"] == defense and abs(float(r["epsilon"]) - eps) < 1e-6}


def per_class(a, b):
    """{class: (n, ka, kb)} on the images present in both."""
    d = defaultdict(lambda: [0, 0, 0])
    for i in sorted(set(a) & set(b)):
        c = a[i][0]
        d[c][0] += 1
        d[c][1] += a[i][1]
        d[c][2] += b[i][1]
    return {c: tuple(v) for c, v in d.items()}


def analyse(a, b, seed=1234):
    pc = per_class(a, b)
    cls = sorted(pc)
    n = np.array([pc[c][0] for c in cls], float)
    ka = np.array([pc[c][1] for c in cls], float)
    kb = np.array([pc[c][2] for c in cls], float)
    diff = ka.sum() / n.sum() - kb.sum() / n.sum()
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(10000):
        ix = rng.integers(0, len(cls), len(cls))
        boots.append((ka[ix].sum() - kb[ix].sum()) / n[ix].sum())
    lo, hi = np.percentile(boots, [2.5, 97.5])
    d = ka / n - kb / n
    pos, neg = int((d > 0).sum()), int((d < 0).sum())
    p = binomtest(pos, pos + neg, 0.5).pvalue if pos + neg else 1.0
    return {"n_classes": len(cls), "n_images": int(n.sum()), "diff": float(diff),
            "class_bootstrap_ci95": [float(lo), float(hi)],
            "classes_a_higher": pos, "classes_b_higher": neg, "classes_tied": len(cls) - pos - neg,
            "class_sign_p": float(p), "min_possible_sign_p": float(2 / 2 ** max(pos + neg, 1)),
            "classes_with_success_a": int((ka > 0).sum()), "classes_with_success_b": int((kb > 0).sum()),
            "top_class_share_of_a_successes": float(ka.max() / ka.sum()) if ka.sum() else None,
            "per_class": {c: {"n": int(pc[c][0]), "k_a": int(pc[c][1]), "k_b": int(pc[c][2])} for c in cls}}


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - r) * ps[i]))
        adj[i] = run
    return adj


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="results/runs")
    ap.add_argument("--out", default="results/clustered")
    a = ap.parse_args()
    runs, out = Path(a.runs), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    ada = {(d, e): rows(runs / ADA[d].format(TAG[e]) / "defense_results.jsonl") for d in ADA for e in EPS}
    obl = {e: rows(runs / OBL.format(TAG[e]) / "defense_results.jsonl") for e in EPS}
    tests = []
    for d in ADA:
        for e, eps in EPS.items():
            tests.append((f"adaptive_vs_oblivious[{d}]@{e}/255", vec(ada[(d, e)], d, eps), vec(obl[e], d, eps)))
    for e, eps in EPS.items():
        tests.append((f"dangerzone_vs_jpeg50_adaptive@{e}/255",
                      vec(ada[("dangerzone_ll", e)], "dangerzone_ll", eps), vec(ada[("jpeg50", e)], "jpeg50", eps)))
    res = []
    for name, va, vb in tests:
        r = analyse(va, vb)
        r["id"] = name
        res.append(r)
    for r, p in zip(res, holm([r["class_sign_p"] for r in res])):
        r["class_sign_p_holm"] = p
    (out / "clustered.json").write_text(json.dumps(res, indent=1))
    for r in res:
        print(f"{r['id']:46s} diff {100 * r['diff']:+5.1f}  class-boot CI [{100 * r['class_bootstrap_ci95'][0]:+5.1f},"
              f"{100 * r['class_bootstrap_ci95'][1]:+5.1f}]  classes a>b {r['classes_a_higher']:2d} b>a "
              f"{r['classes_b_higher']:2d} tie {r['classes_tied']:2d}  sign p {r['class_sign_p']:.2g} "
              f"(Holm {r['class_sign_p_holm']:.2g}, min {r['min_possible_sign_p']:.1g})  classes>0: "
              f"{r['classes_with_success_a']}/{r['classes_with_success_b']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
