#!/usr/bin/env python
"""Randomized-target arm (docs/phase3_plan.md section 3d). Read-only.

Paired Dangerzone (lossless adapter) minus JPEG 50 success on the 40 images of configs/rt_40.json,
each with its own randomly drawn target. Descriptive: the same 40 images under the fixed targets of
the equal-strength runs of section 2b. Rules a/b/c are fixed in the plan. Partial data is flagged.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze_strong import MEI, cp, jl, paired, vec  # noqa: E402

DZ_FIXED = ["strong_dz_ll_e16_m25", "strong_dz_ll_e16_m75"]
JP_FIXED = ["conv_jpeg50_e16_mom", "strong_jpeg50_e16_m75"]


def merged(runs, rids, defense, ids, metric):
    v = {}
    for r in rids:
        v.update(vec(jl(runs / r / "defense_results.jsonl"), defense, metric))
    return {i: v[i] for i in ids if i in v}


def rate(v):
    k, n = sum(v.values()), len(v)
    return {"n": n, "k": k, "rate": k / n if n else None, "ci95": cp(k, n) if n else None}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="results/runs")
    ap.add_argument("--out", default="results/rt")
    ap.add_argument("--manifest", default="configs/rt_40.json")
    ap.add_argument("--metric", default="exact")
    a = ap.parse_args()
    runs, out = Path(a.runs), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    ids = [s["image_id"] for s in json.loads(Path(a.manifest).read_text())["samples"]]
    jp = merged(runs, ["rt_jpeg50_e16"], "jpeg50", ids, a.metric)
    dz = merged(runs, ["rt_dz_ll_e16"], "dangerzone_ll", ids, a.metric)
    rep = {"metric": a.metric, "n_images": len(ids), "randomized_jpeg50": rate(jp),
           "randomized_dangerzone_ll": rate(dz),
           "fixed_target_jpeg50": rate(merged(runs, JP_FIXED, "jpeg50", ids, a.metric)),
           "fixed_target_dangerzone_ll": rate(merged(runs, DZ_FIXED, "dangerzone_ll", ids, a.metric))}
    t = paired(dz, jp, ids)
    rep["paired_dz_minus_jpeg50"] = t
    rep["complete"] = bool(t and t["n"] == len(ids))
    if t is None:
        dec = "no overlapping images scored yet"
    else:
        lo, hi = t["ci95"]
        if lo > 0 and t["diff"] >= MEI:
            dec = "a: ordering holds with randomized targets"
        elif hi < 0:
            dec = "c: sign reversal, interval below 0 (reported as found)"
        else:
            dec = "b: no ordering shown at this sample size"
        if not rep["complete"]:
            dec += f" [PARTIAL: {t['n']} of {len(ids)}]"
    rep["decision"] = dec
    (out / "rt.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
