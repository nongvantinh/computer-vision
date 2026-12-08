#!/usr/bin/env python
"""Figures for docs/paper/paper-final.tex. Read-only on results/.

    python scripts/make_paper_final_figures.py

Inputs:  results/confirmatory_matched/{rates,tests}.json, results/convergence/success_by_step.json
Outputs: docs/paper/figures/fig_main_matched.pdf, fig_diff_matched.pdf, fig_convergence.pdf
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from scipy.stats import beta  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/paper/figures"
OUT.mkdir(parents=True, exist_ok=True)
EPS = {8: 0.031372549, 16: 0.062745098}
COL = {"obl": "#6b7280", "ada": "#1d4ed8"}
DEF = {"jpeg50": "JPEG 50", "dangerzone_ll": "Dangerzone"}
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "pdf.fonttype": 42})


def cp(k, n, a=0.05):
    lo = 0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
    return lo, hi


def main():
    rates = json.loads((ROOT / "results/confirmatory_matched/rates.json").read_text())
    tests = json.loads((ROOT / "results/confirmatory_matched/tests.json").read_text())["tests"]
    conv = json.loads((ROOT / "results/convergence/success_by_step.json").read_text())

    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.1), sharey=True)
    for ax, (e, eps) in zip(axes, EPS.items()):
        for di, d in enumerate(DEF):
            for ai, kind in enumerate(("obl", "ada")):
                r = next(x for x in rates if x["condition"] == f"{kind}_{d}" and abs(x["epsilon"] - eps) < 1e-3)
                x = di + (ai - 0.5) * 0.38
                ax.bar(x, 100 * r["rate"], 0.36, color=COL[kind],
                       label=("defense-unaware" if kind == "obl" else "defense-aware") if di == 0 else None)
                lo, hi = r["ci95"]
                ax.errorbar(x, 100 * r["rate"], yerr=[[100 * (r["rate"] - lo)], [100 * (hi - r["rate"])]],
                            color="black", capsize=2, lw=0.8)
                ax.text(x, 100 * hi + 2, f"{r['k']}/{r['n']}", ha="center", fontsize=8)
        ax.set_xticks(range(len(DEF)), list(DEF.values()))
        ax.set_ylim(0, 100)
        ax.set_title(f"$\\epsilon$ = {e}/255")
    axes[0].set_ylabel("targeted success (%)")
    axes[0].legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(OUT / "fig_main_matched.pdf")
    plt.close(fig)

    names = {"adaptive_vs_oblivious[jpeg50]": "JPEG 50: aware minus unaware",
             "adaptive_vs_oblivious[dangerzone_ll]": "Dangerzone: aware minus unaware",
             "cdr_vs_jpeg_adaptive[dangerzone_ll vs jpeg50]": "Dangerzone minus JPEG 50 (both aware)"}
    fig, ax = plt.subplots(figsize=(7.0, 3.0))
    y, ticks, labels = 0, [], []
    for e, eps in EPS.items():
        for key, nm in names.items():
            t = next(x for x in tests if x["id"].startswith(key) and abs(x["epsilon"] - eps) < 1e-3)
            lo, hi = t["diff_ci95"]
            d = t["diff_a_minus_b"]
            ax.errorbar(100 * d, y, xerr=[[100 * (d - lo)], [100 * (hi - d)]], fmt="o", color="#1d4ed8", capsize=3)
            ticks.append(y)
            labels.append(f"{nm}, {e}/255")
            y -= 1
        y -= 0.5
    ax.axvline(15, ls="--", color="#b45309", lw=1)
    ax.text(15.8, ticks[0] + 0.4, "15-point minimum\neffect of interest", fontsize=8, color="#b45309", va="top")
    ax.set_yticks(ticks, labels, fontsize=8)
    ax.set_xlabel("difference in targeted success (percentage points), 95% CI")
    ax.set_xlim(0, 90)
    fig.tight_layout()
    fig.savefig(OUT / "fig_diff_matched.pdf")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(5.0, 3.9))
    style = {"jpeg50": ("#b45309", "JPEG 50"), "dangerzone_ll": ("#1d4ed8", "Dangerzone")}
    for atk, (col, name) in style.items():
        rows = [r for r in conv if r["attack"] == atk]
        steps = [r["step"] for r in rows]
        fin = [100 * r["rate_final"] for r in rows]
        best = [100 * r["rate_best"] for r in rows]
        ci = [cp(r["k_final"], r["n"]) for r in rows]
        ax.errorbar(steps, fin, yerr=[[f - 100 * c[0] for f, c in zip(fin, ci)],
                                      [100 * c[1] - f for f, c in zip(fin, ci)]],
                    fmt="o-", color=col, capsize=3, label=f"{name} final iterate (95% CI)")
        ax.plot(steps, best, "s--", color=col, alpha=0.55, label=f"{name} best so far")
        for s_, f in zip(steps, fin):
            ax.annotate(f"{f:.0f}%", (s_, f), textcoords="offset points", xytext=(6, -12),
                        fontsize=8, color=col)
    ax.set_xticks([500, 1000, 1500, 2000], ["500", "1,000", "1,500", "2,000"])
    ax.set_xlim(300, 2200)
    ax.set_xlabel("optimization steps")
    ax.set_ylabel("targeted success (%)")
    ax.set_ylim(0, 105)
    ax.legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
    fig.tight_layout()
    fig.savefig(OUT / "fig_convergence.pdf")
    plt.close(fig)
    print("figures written to", OUT)


if __name__ == "__main__":
    main()
