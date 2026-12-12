#!/usr/bin/env python
"""Plain-resample arm (docs/phase3_plan.md section 3c). Read-only.

    python scripts/analyze_resample.py [--runs results/runs] [--out results/resample]

Paired resample-only minus adapter-only and resample-only minus JPEG 50 success on the
100-image convergence subset. Each arm uses the equal-strength optimizer (momentum 0.9,
decaying step, 500 steps, 16/255) and is scored through its real defense. Exact McNemar,
percentile bootstrap 95% intervals (10,000, seed 1234), and the registered rules in
docs/phase3_plan.md section 3c apply. A partial result is flagged and never padded.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze_strong import MEI, cp, jl, paired, vec  # noqa: E402

RS = ["strong_rs_e16"]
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
    ap.add_argument("--out", default="results/resample")
    ap.add_argument("--manifest", default="configs/conv_100.json")
    ap.add_argument("--metric", default="exact", choices=["exact", "word", "substring"])
    a = ap.parse_args()
    runs, out = Path(a.runs), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    ids = [s["image_id"] for s in json.loads(Path(a.manifest).read_text())["samples"]]
    rs = merged(runs, RS, "resample_only", ids, a.metric)
    ao = merged(runs, AO, "adapter_only_ll", ids, a.metric)
    dz = merged(runs, DZ, "dangerzone_ll", ids, a.metric)
    jp = merged(runs, JP, "jpeg50", ids, a.metric)
    rep = {"metric": a.metric}
    for nm, v in (("resample_only", rs), ("adapter_only_ll", ao), ("dangerzone_ll", dz), ("jpeg50", jp)):
        k, n = sum(v.values()), len(v)
        rep[nm] = {"n": n, "k": k, "rate": k / n if n else None, "ci95": cp(k, n) if n else None}
    rep["paired_rs_minus_ao"] = p = paired(rs, ao, ids)
    rep["paired_rs_minus_jpeg50"] = q = paired(rs, jp, ids)
    rep["paired_rs_minus_dz"] = paired(rs, dz, ids)
    rep["complete"] = bool(p and q and p["n"] == len(ids) and q["n"] == len(ids))

    def rule(t, a_, b_):
        if t is None:
            return "no overlapping images scored yet"
        lo, hi = t["ci95"]
        if lo > 0 and t["diff"] >= MEI:
            return f"a: {a_} above {b_} by >= MEI, interval above 0"
        if hi < 0 and -t["diff"] >= MEI:
            return f"a: {a_} below {b_} by >= MEI, interval below 0"
        return f"b: no difference between {a_} and {b_} shown (interval includes 0 or |diff| < MEI)"

    adapter_n = p["n"] if p else 0
    jpeg_n = q["n"] if q else 0
    adapter_flag = "" if adapter_n == len(ids) else f" [PARTIAL: {adapter_n} of {len(ids)}]"
    jpeg_flag = "" if jpeg_n == len(ids) else f" [PARTIAL: {jpeg_n} of {len(ids)}]"
    rep["decision_vs_adapter"] = rule(p, "resample-only", "adapter-only") + adapter_flag
    rep["decision_vs_jpeg50"] = rule(q, "resample-only", "JPEG 50") + jpeg_flag
    (out / "resample.json").write_text(json.dumps(rep, indent=1))
    for nm in ("resample_only", "adapter_only_ll", "dangerzone_ll", "jpeg50"):
        r = rep[nm]
        print(f"{nm:16s} {r['k']}/{r['n']} ({100 * (r['rate'] or 0):.0f}%) CI {r['ci95']}")
    for k in ("paired_rs_minus_ao", "paired_rs_minus_jpeg50", "paired_rs_minus_dz"):
        t = rep[k]
        if t:
            print(f"{k}: n={t['n']} diff {100 * t['diff']:+.1f} pts CI [{100 * t['ci95'][0]:+.1f}, "
                  f"{100 * t['ci95'][1]:+.1f}] only-a {t['only_a']} only-b {t['only_b']} p={t['mcnemar_exact_p']:.2g}")
    print("decision vs adapter:", rep["decision_vs_adapter"])
    print("decision vs jpeg50:", rep["decision_vs_jpeg50"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
