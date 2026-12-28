#!/usr/bin/env python
"""Journal-readiness arms (docs/phase3_plan.md sections 3f to 3j). Read-only.

    python scripts/analyze_journal.py [--runs results/runs] [--out results/journal]

Every contrast is paired on the images of configs/conv_100.json, exact normalized match, exact
McNemar plus percentile bootstrap (analyze_strong.paired). Rules are those of the plan. A run that
is missing or partial is flagged, never padded.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analyze_strong import MEI, cp, jl, paired  # noqa: E402
import analyze_strong as _as  # noqa: E402
from src.evaluation.metrics import normalize_answer  # noqa: E402

DZ_ORIG = ["strong_dz_ll_e16_m25", "strong_dz_ll_e16_m75"]
JP_ORIG = ["conv_jpeg50_e16_mom", "strong_jpeg50_e16_m75"]


def vec(rows, defense, metric="exact", eps=None):
    """Like analyze_strong.vec but with the epsilon of the arm (16/255 by default, 8/255 for 3i)."""
    eps = _as.EPS if eps is None else eps
    out = {}
    for r in rows:
        if r.get("error") or r.get("defense") != defense or abs(float(r["epsilon"]) - eps) >= 1e-6:
            continue
        out[r["image_id"]] = int(_as.L.tiers(r["answer"], r["target"])[metric])
    return out


def get(runs, rids, defense, ids, metric="exact", eps=None):
    v = {}
    for r in rids:
        f = runs / r / "defense_results.jsonl"
        if f.exists():
            v.update(vec(jl(f), defense, metric, eps))
    return {i: v[i] for i in ids if i in v}


def rate(v):
    k, n = sum(v.values()), len(v)
    return {"n": n, "k": k, "rate": k / n if n else None, "ci95": cp(k, n) if n else None}


def contrast(a, b, ids, name_a, name_b):
    t = paired(a, b, ids)
    out = {"a": name_a, "b": name_b, "paired": t}
    if t is None:
        out["decision"] = "no overlapping images scored yet"
        return out
    lo, hi = t["ci95"]
    if lo > 0 and t["diff"] >= MEI:
        d = f"a: {name_a} above {name_b} by >= 15 points, interval above 0"
    elif hi < 0 and -t["diff"] >= MEI:
        d = f"a: {name_a} below {name_b} by >= 15 points, interval below 0"
    else:
        d = f"b: no difference between {name_a} and {name_b} shown"
    if t["n"] < len(ids):
        d += f" [PARTIAL: {t['n']} of {len(ids)}]"
    out["decision"] = d
    return out


def ckpt_series(run, ids):
    rows = [r for r in jl(run / "ckpt_results.jsonl")
            if r.get("defense") == "jpeg50" and not r.get("error")]
    by = {}
    for r in rows:
        by.setdefault(int(r["ckpt_step"]), {})[r["image_id"]] = (
            normalize_answer(r["answer"]) == normalize_answer(r["target"]))
    best, series = set(), {}
    for step in sorted(by):
        best |= {i for i, ok in by[step].items() if ok}
        series[step] = {"n_scored": len(by[step]), "success": sum(by[step].values()),
                        "best_so_far": len(best)}
    return series


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="results/runs")
    ap.add_argument("--out", default="results/journal")
    ap.add_argument("--manifest", default="configs/conv_100.json")
    a = ap.parse_args()
    runs, out = Path(a.runs), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    ids = [s["image_id"] for s in json.loads(Path(a.manifest).read_text())["samples"]]
    rep = {}
    dz0 = get(runs, DZ_ORIG, "dangerzone_ll", ids)
    jp0 = get(runs, JP_ORIG, "jpeg50", ids)
    rep["baseline"] = {"dangerzone_ll_500": rate(dz0), "jpeg50_bpda_500": rate(jp0)}

    refit = get(runs, ["refit_dz_ll_e16"], "dangerzone_ll", ids)           # 3f
    rep["3f_refit"] = {"refit_dz": rate(refit), **contrast(refit, dz0, ids, "refit surrogate", "original surrogate")}
    r = rep["3f_refit"]["paired"]
    if r:
        lo, hi = r["ci95"]
        rep["3f_refit"]["rule"] = ("a: interval includes 0 and |diff| < 15 points, headline does not depend on the "
                                   "fit images" if lo <= 0 <= hi and abs(r["diff"]) < MEI else
                                   "b: refit rate replaces 98% where quoted")

    eot = get(runs, ["eot_jpeg50_e16"], "jpeg50", ids)                     # 3g
    rep["3g_eot"] = {"eot_jpeg50": rate(eot), **contrast(eot, jp0, ids, "EOT JPEG 50 attack", "BPDA JPEG 50 attack")}

    c2000 = runs / "conv2000_jpeg50_e16"                                   # 3h
    if (c2000 / "ckpt_results.jsonl").exists():
        s = ckpt_series(c2000, ids)
        rep["3h_converged"] = {"series": s, "final_defense_scored": rate(get(runs, ["conv2000_jpeg50_e16"], "jpeg50", ids))}
        if 1500 in s and 2000 in s and s[2000]["n_scored"] == len(ids) and s[1500]["n_scored"] == len(ids):
            gain = s[2000]["best_so_far"] - s[1500]["best_so_far"]
            rep["3h_converged"]["gain_1500_to_2000"] = gain
            rep["3h_converged"]["converged"] = gain <= 2
    E8 = 0.031372549
    c4 = runs / "conv4000_jpeg50_e16"                                      # 3h, extension
    if (c4 / "ckpt_results.jsonl").exists():
        s4 = ckpt_series(c4, ids)
        rep["3h_conv4000"] = {"series": s4, "final_defense_scored":
                              rate(get(runs, ["conv4000_jpeg50_e16"], "jpeg50", ids))}
        if 3500 in s4 and 4000 in s4 and s4[4000]["n_scored"] == len(ids) == s4[3500]["n_scored"]:
            g = s4[4000]["best_so_far"] - s4[3500]["best_so_far"]
            rep["3h_conv4000"]["gain_3500_to_4000"] = g
            rep["3h_conv4000"]["converged"] = g <= 2
    u = {k: get(runs, [rid], d, ids, eps=E8) for k, rid, d in (
        ("jpeg50", "u8_jpeg50", "jpeg50"), ("dz", "u8_dz_ll", "dangerzone_ll"),
        ("ao", "u8_ao_ll", "adapter_only_ll"), ("rs", "u8_rs", "resample_only"))}   # 3i
    rep["3i_u8"] = {"rates": {k: rate(v) for k, v in u.items()},
                    "dz_minus_jpeg50": contrast(u["dz"], u["jpeg50"], ids, "Dangerzone", "JPEG 50"),
                    "ao_minus_dz": contrast(u["ao"], u["dz"], ids, "adapter-only", "Dangerzone"),
                    "rs_minus_ao": contrast(u["rs"], u["ao"], ids, "resample-only", "adapter-only"),
                    "rs_minus_jpeg50": contrast(u["rs"], u["jpeg50"], ids, "resample-only", "JPEG 50")}
    qj = get(runs, ["qwen_jpeg50_e16_s1000"], "jpeg50", ids)               # 3j
    qd = get(runs, ["qwen_dz_ll_e16_s1000"], "dangerzone_ll", ids)
    rep["3j_qwen"] = {"jpeg50": rate(qj), "dangerzone_ll": rate(qd),
                      **contrast(qd, qj, ids, "Dangerzone", "JPEG 50")}
    (out / "journal.json").write_text(json.dumps(rep, indent=1, default=str))
    print(json.dumps(rep, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
