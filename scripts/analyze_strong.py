#!/usr/bin/env python
"""Equal-strength arm (docs/phase3_plan.md section 2b). Read-only.

    python scripts/analyze_strong.py [--runs results/runs] [--out results/strong]

Momentum 0.9 + linear step decay, 500 steps, 16/255, applied to both defenses on the
100-image convergence subset, each attack scored through its own real defense, exact match.
Runs per defense are merged over their image sets (JPEG 50: conv_jpeg50_e16_mom [25] +
strong_jpeg50_e16_m75; Dangerzone: strong_dz_ll_e16_m25 + strong_dz_ll_e16_m75). Reports
  - each defense's rate with an exact 95% interval;
  - the paired Dangerzone-minus-JPEG-50 difference on the images both arms have (exact
    McNemar, percentile bootstrap 95% interval, 10,000 resamples, seed 1234);
  - each defense's paired change against the constant-step 500-step confirmatory run;
  - the registered decision (rule a / b / c of section 2b) and a completeness note.
A partial result is reported as partial and is never padded with other images.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import beta, binomtest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.evaluation import labels as L  # noqa: E402

EPS = 0.062745098
MEI = 0.15
ARMS = {"jpeg50": ["conv_jpeg50_e16_mom", "strong_jpeg50_e16_m75"],
        "dangerzone_ll": ["strong_dz_ll_e16_m25", "strong_dz_ll_e16_m75"]}
CONF = {"jpeg50": "conf_jpeg50_e16", "dangerzone_ll": "conf_dz_ll_e16"}


def jl(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.open() if l.strip()] if p.exists() else []


def vec(rows, defense, metric="exact"):
    out = {}
    for r in rows:
        if r.get("error") or r.get("defense") != defense:
            continue
        if abs(float(r["epsilon"]) - EPS) >= 1e-6:
            continue
        out[r["image_id"]] = int(L.tiers(r["answer"], r["target"])[metric])
    return out


def cp(k, n, a=0.05):
    lo = 0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
    return float(lo), float(hi)


def paired(a: dict, b: dict, ids, seed=1234):
    ids = [i for i in ids if i in a and i in b]
    x = np.array([a[i] for i in ids]); y = np.array([b[i] for i in ids])
    n = len(ids)
    if n == 0:
        return None
    only_a, only_b = int(((x == 1) & (y == 0)).sum()), int(((x == 0) & (y == 1)).sum())
    p = binomtest(only_a, only_a + only_b, 0.5).pvalue if only_a + only_b else 1.0
    rng = np.random.default_rng(seed)
    d = [x[ix].mean() - y[ix].mean() for ix in (rng.integers(0, n, n) for _ in range(10000))]
    lo, hi = np.percentile(d, [2.5, 97.5])
    return {"n": n, "k_a": int(x.sum()), "k_b": int(y.sum()), "only_a": only_a,
            "only_b": only_b, "diff": float(x.mean() - y.mean()),
            "ci95": [float(lo), float(hi)], "mcnemar_exact_p": float(p)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="results/runs")
    ap.add_argument("--out", default="results/strong")
    ap.add_argument("--manifest", default="configs/conv_100.json")
    ap.add_argument("--metric", default="exact", choices=["exact", "word", "substring"])
    a = ap.parse_args()
    runs, out = Path(a.runs), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    ids = [s["image_id"] for s in json.loads(Path(a.manifest).read_text())["samples"]]

    strong, conf, rep = {}, {}, {"metric": a.metric, "arms": {}}
    for d, rids in ARMS.items():
        v = {}
        for rid in rids:
            v.update(vec(jl(runs / rid / "defense_results.jsonl"), d, a.metric))
        strong[d] = {i: v[i] for i in ids if i in v}
        c = vec(jl(runs / CONF[d] / "defense_results.jsonl"), d, a.metric)
        conf[d] = {i: c[i] for i in ids if i in c}
        k, n = sum(strong[d].values()), len(strong[d])
        rep["arms"][d] = {"n": n, "k": k, "rate": k / n if n else None,
                          "ci95": cp(k, n) if n else None,
                          "vs_constant_step_500": paired(strong[d], conf[d], ids)}
    rep["paired_dz_minus_jpeg50_strong"] = paired(strong["dangerzone_ll"], strong["jpeg50"], ids)
    rep["paired_dz_minus_jpeg50_constant_step_same_images"] = paired(
        {i: conf["dangerzone_ll"][i] for i in strong["dangerzone_ll"] if i in conf["dangerzone_ll"]},
        {i: conf["jpeg50"][i] for i in strong["jpeg50"] if i in conf["jpeg50"]}, ids)

    p = rep["paired_dz_minus_jpeg50_strong"]
    complete = bool(p and p["n"] == len(ids))
    rep["complete"] = complete
    if p is None:
        rep["decision"] = "no overlapping images scored yet"
    else:
        lo, hi = p["ci95"]
        if lo > 0 and p["diff"] >= MEI:
            rule = "a: Dangerzone broken more often than JPEG 50 (diff >= MEI, interval above 0)"
        elif hi < 0 and -p["diff"] >= MEI:
            rule = "a: JPEG 50 broken more often than Dangerzone (|diff| >= MEI, interval below 0)"
        elif abs(p["diff"]) < MEI or lo <= 0 <= hi:
            rule = "b: no ordering (inside the minimum effect or interval includes 0)"
        else:
            rule = "undetermined: report as found"
        if p["diff"] < 0 and lo < 0 < hi:
            rule += "; sign differs from the confirmatory direction (rule c if it is not noise)"
        rep["decision"] = rule + ("" if complete else f" [PARTIAL: {p['n']} of {len(ids)} images]")
    (out / "strong.json").write_text(json.dumps(rep, indent=1))
    for d, r in rep["arms"].items():
        rt = "n/a" if r["rate"] is None else f"{r['k']}/{r['n']} ({100 * r['rate']:.0f}%)"
        v = r["vs_constant_step_500"]
        print(f"{d:14s} strong {rt}", "" if not v else
              f"| constant-step same images {v['k_b']}/{v['n']}, change {100 * v['diff']:+.1f} pts, "
              f"only-strong {v['only_a']}, only-constant {v['only_b']}, p={v['mcnemar_exact_p']:.2g}")
    if p:
        print(f"paired DZ - JPEG50 (strong): n={p['n']} diff {100 * p['diff']:+.1f} pts "
              f"CI [{100 * p['ci95'][0]:+.1f}, {100 * p['ci95'][1]:+.1f}] p={p['mcnemar_exact_p']:.2g}")
    print("decision:", rep["decision"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
