#!/usr/bin/env python
"""Figures for the final presentation, from results/confirmatory_matched and results/convergence.
Read-only on results; writes slides/figures/*.pdf."""
import csv, json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "slides" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})

rows = {(r["condition"], round(float(r["epsilon"]) * 255)): r
        for r in csv.DictReader(open(ROOT / "results/confirmatory_matched/rates.csv"))}
conds = [("obl_jpeg50", "JPEG 50, oblivious", "#9aa5b1"), ("ada_jpeg50", "JPEG 50, adaptive", "#e08e0b"),
         ("obl_dangerzone_ll", "Dangerzone, oblivious", "#b7c4e0"), ("ada_dangerzone_ll", "Dangerzone, adaptive", "#2f5fb3")]
fig, ax = plt.subplots(figsize=(6.4, 3.6))
w = 0.2
for i, (c, lab, col) in enumerate(conds):
    xs, ys, lo, hi = [], [], [], []
    for j, e in enumerate((8, 16)):
        r = rows[(c, e)]; k = float(r["rate"]) * 100
        xs.append(j + (i - 1.5) * w); ys.append(k)
        lo.append(k - float(r["ci_lo"]) * 100); hi.append(float(r["ci_hi"]) * 100 - k)
    ax.bar(xs, ys, w, yerr=[lo, hi], color=col, label=lab, capsize=2)
ax.set_xticks([0, 1]); ax.set_xticklabels(["8/255", "16/255"])
ax.set_ylabel("Targeted success (%), exact match"); ax.set_ylim(0, 100)
ax.legend(frameon=False, fontsize=9, loc="upper left")
fig.tight_layout(); fig.savefig(OUT / "asr_matched.pdf"); plt.close(fig)

cv = [r for r in csv.DictReader(open(ROOT / "results/convergence/success_by_step.csv")) if r["attack"] == "jpeg50"]
steps = [int(r["step"]) for r in cv]; final = [float(r["rate_final"]) * 100 for r in cv]
best = [float(r["rate_best"]) * 100 for r in cv]
fig, ax = plt.subplots(figsize=(5.2, 3.4))
ax.plot(steps, final, "o-", color="#e08e0b", label="final iterate")
ax.plot(steps, best, "s--", color="#7a5a1f", label="best so far")
ax.set_xlabel("PGD steps (cumulative)"); ax.set_ylabel("Success through JPEG 50 (%)")
ax.set_ylim(0, 60); ax.legend(frameon=False)
fig.tight_layout(); fig.savefig(OUT / "convergence_jpeg50.pdf"); plt.close(fig)
print("ok")
