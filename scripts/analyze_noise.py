#!/usr/bin/env python
"""Generation noise floor (docs/phase3_plan.md section 3e). Read-only.

    python scripts/analyze_noise.py [--runs results/runs] [--out results/noise]

Stored adversarial images of strong_jpeg50_e16_m75 were scored again in two fresh runs
(noise_jpeg50_r1, _r2) through the same real defenses. For each defense it reports, against the
original scoring, how many answers differ as strings and how many exact-match success flags flip
(images, 95% Clopper-Pearson interval), and the rate difference between repetitions.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze_strong import cp, jl  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.evaluation.metrics import normalize_answer  # noqa: E402

ORIG, REPS = "strong_jpeg50_e16_m75", ["noise_jpeg50_r1", "noise_jpeg50_r2"]


def answers(path, defense):
    out = {}
    for r in jl(path):
        if r.get("defense") == defense and not r.get("error") and r.get("answer") is not None:
            out[r["image_id"]] = (r["answer"], int(normalize_answer(r["answer"]) == normalize_answer(r["target"])))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="results/runs")
    ap.add_argument("--out", default="results/noise")
    a = ap.parse_args()
    runs, out = Path(a.runs), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rep = {}
    for d in ("jpeg50", "resample_only"):
        base = answers(runs / ORIG / "defense_results.jsonl", d) if d == "jpeg50" else None
        sets = [answers(runs / r / "defense_results.jsonl", d) for r in REPS]
        ref = base if base else sets[0]
        pairs = [("orig" if base else "r1", "r1" if base else "r2", ref, sets[0] if base else sets[1])]
        if base:
            pairs.append(("orig", "r2", ref, sets[1]))
            pairs.append(("r1", "r2", sets[0], sets[1]))
        rep[d] = []
        for na, nb, x, y in pairs:
            ids = sorted(set(x) & set(y))
            n = len(ids)
            diff = sum(x[i][0] != y[i][0] for i in ids)
            flip = sum(x[i][1] != y[i][1] for i in ids)
            rep[d].append({"a": na, "b": nb, "n": n, "answer_strings_differ": diff,
                           "success_flips": flip, "flip_ci95": cp(flip, n) if n else None,
                           "rate_a": sum(x[i][1] for i in ids) / n if n else None,
                           "rate_b": sum(y[i][1] for i in ids) / n if n else None})
    (out / "noise.json").write_text(json.dumps(rep, indent=1))
    for d, rows in rep.items():
        for r in rows:
            print(f"{d:14s} {r['a']:>4s} vs {r['b']:<3s} n={r['n']} strings differ {r['answer_strings_differ']}, "
                  f"success flips {r['success_flips']} (CI {r['flip_ci95']}) rates {r['rate_a']} {r['rate_b']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
