#!/usr/bin/env python
"""Paired Dangerzone-minus-JPEG-50 comparison along the convergence grid (read-only).

    python scripts/convergence_paired.py [--runs results/runs] [--out results/convergence]

Same 100 images, 16/255, each defense attacked adaptively through itself, exact match,
final iterate at the steps both arms have (500, 1000, 2000). Exact McNemar, percentile
bootstrap (10000 resamples, seed 1234) for the difference in rates. Nothing is ranked
here: the paper's rule (decision.json) says the budget is not adequate for a ranking
claim, so this table only shows whether the gap moves with the budget.
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from scipy.stats import binomtest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import scripts.analyze_convergence as ac  # noqa: E402
from src.evaluation import labels as L  # noqa: E402


def curves(runs, atk, ids, metric="exact"):
    base = ac.vec(ac.jl(runs / ac.CONF[atk] / "defense_results.jsonl"), atk, metric)
    by = {500: {i: base[i] for i in ids if i in base}}
    for rid in ac.CONV[atk]:
        for r in ac.jl(runs / rid / "ckpt_results.jsonl"):
            if r.get("error") or r.get("defense") != atk:
                continue
            by.setdefault(int(r["ckpt_step"]), {})[r["image_id"]] = int(
                L.tiers(r["answer"], r["target"])[metric])
        # final iterate through the conv run's own defense rows (as analyze_convergence does)
        fin = ac.vec(ac.jl(runs / rid / "defense_results.jsonl"), atk, metric)
        fin = {i: fin[i] for i in ids if i in fin}
        if fin:
            by[1000 if rid.endswith("s1000") else 2000] = fin
    return by


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="results/runs")
    ap.add_argument("--out", default="results/convergence")
    ap.add_argument("--manifest", default="configs/conv_100.json")
    a = ap.parse_args()
    runs = Path(a.runs)
    ids = [s["image_id"] for s in json.loads(Path(a.manifest).read_text())["samples"]]
    dz, jp = curves(runs, "dangerzone_ll", ids), curves(runs, "jpeg50", ids)
    rng = np.random.default_rng(1234)
    rows = []
    for s in sorted(set(dz) & set(jp)):
        d = np.array([dz[s][i] for i in ids]); j = np.array([jp[s][i] for i in ids])
        b, c = int(((d == 1) & (j == 0)).sum()), int(((d == 0) & (j == 1)).sum())
        p = binomtest(b, b + c, 0.5).pvalue if b + c else 1.0
        diffs = []
        for _ in range(10000):
            ix = rng.integers(0, len(ids), len(ids))
            diffs.append(d[ix].mean() - j[ix].mean())
        lo, hi = np.percentile(diffs, [2.5, 97.5])
        rows.append({"step": s, "k_dz": int(d.sum()), "k_jpeg50": int(j.sum()),
                     "dz_only": b, "jpeg_only": c, "diff": float(d.mean() - j.mean()),
                     "ci95": [float(lo), float(hi)], "mcnemar_exact_p": float(p), "n": len(ids)})
    Path(a.out, "paired_dz_minus_jpeg.json").write_text(json.dumps(rows, indent=1))
    for r in rows:
        print(f"step {r['step']:5d}  DZ {r['k_dz']:3d}  JPEG {r['k_jpeg50']:3d}  dz-only {r['dz_only']:3d}  "
              f"jpeg-only {r['jpeg_only']:3d}  diff {100*r['diff']:+.1f} pts  CI [{100*r['ci95'][0]:+.1f}, "
              f"{100*r['ci95'][1]:+.1f}]  p={r['mcnemar_exact_p']:.2e}")


if __name__ == "__main__":
    main()
