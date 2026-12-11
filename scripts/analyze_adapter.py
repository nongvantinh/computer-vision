#!/usr/bin/env python
"""Adapter-only arm (docs/phase3_plan.md section 3b). Read-only.

    python scripts/analyze_adapter.py [--runs results/runs] [--out results/adapter]

Paired Dangerzone minus adapter-only success on the 100-image convergence subset, both attacked
with the equal-strength optimizer (momentum 0.9, decaying step, 500 steps, 16/255) through their
own fitted surrogate and scored through the real defense (Dangerzone, or the real adapter
pipeline). Exact McNemar, percentile bootstrap 95% interval (10,000, seed 1234), registered
rules a/b/c. A partial result is flagged and never padded.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze_strong import MEI, cp, jl, paired, vec  # noqa: E402

AO = ["strong_ao_ll_e16_m25", "strong_ao_ll_e16_m75"]
DZ = ["strong_dz_ll_e16_m25", "strong_dz_ll_e16_m75"]
JP = ["conv_jpeg50_e16_mom", "strong_jpeg50_e16_m75"]


def merged(runs, rids, defense, ids, metric):
    v = {}
    for r in rids:
        v.update(vec(jl(runs / r / "defense_results.jsonl"), defense, metric))
    return {i: v[i] for i in ids if i in v}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="results/runs")
    ap.add_argument("--out", default="results/adapter")
    ap.add_argument("--manifest", default="configs/conv_100.json")
    ap.add_argument("--metric", default="exact", choices=["exact", "word", "substring"])
    a = ap.parse_args()
    runs, out = Path(a.runs), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    ids = [s["image_id"] for s in json.loads(Path(a.manifest).read_text())["samples"]]
    ao = merged(runs, AO, "adapter_only_ll", ids, a.metric)
    dz = merged(runs, DZ, "dangerzone_ll", ids, a.metric)
    jp = merged(runs, JP, "jpeg50", ids, a.metric)
    rep = {"metric": a.metric}
    for nm, v in (("adapter_only_ll", ao), ("dangerzone_ll", dz), ("jpeg50", jp)):
        k, n = sum(v.values()), len(v)
        rep[nm] = {"n": n, "k": k, "rate": k / n if n else None, "ci95": cp(k, n) if n else None}
    rep["paired_dz_minus_ao"] = p = paired(dz, ao, ids)
    rep["paired_ao_minus_jpeg50"] = paired(ao, jp, ids)
    rep["complete"] = bool(p and p["n"] == len(ids))
    if p is None:
        rep["decision"] = "no overlapping images scored yet"
    else:
        lo, hi = p["ci95"]
        if lo > 0 and p["diff"] >= MEI:
            rule = "a: Dangerzone adds a measurable benefit beyond the adapter (diff >= MEI, interval above 0)"
        elif hi < 0 and -p["diff"] >= MEI:
            rule = "c: adapter-only broken less often than Dangerzone by >= MEI (interval below 0)"
        elif abs(p["diff"]) < MEI or lo <= 0 <= hi:
            rule = "b: no measurable benefit beyond the adapter shown (not a proof of equivalence)"
        else:
            rule = "undetermined: report as found"
        rep["decision"] = rule + ("" if rep["complete"] else f" [PARTIAL: {p['n']} of {len(ids)}]")
    (out / "adapter.json").write_text(json.dumps(rep, indent=1))
    for nm in ("adapter_only_ll", "dangerzone_ll", "jpeg50"):
        r = rep[nm]
        print(f"{nm:16s} {r['k']}/{r['n']} ({100 * (r['rate'] or 0):.0f}%) CI {r['ci95']}")
    for k in ("paired_dz_minus_ao", "paired_ao_minus_jpeg50"):
        q = rep[k]
        if q:
            print(f"{k}: n={q['n']} diff {100 * q['diff']:+.1f} pts CI [{100 * q['ci95'][0]:+.1f}, "
                  f"{100 * q['ci95'][1]:+.1f}] only-a {q['only_a']} only-b {q['only_b']} p={q['mcnemar_exact_p']:.2g}")
    print("decision:", rep["decision"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
