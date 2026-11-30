#!/usr/bin/env python
"""Tail statistics of the median target-loss curve of the four adaptive runs (read-only).
Reports the relative drop of the mean over steps 400-500 against steps 300-400, and the final loss."""
import glob, json
import numpy as np
for rid in ["conf_dz_ll_e16", "conf_dz_ll_e08", "conf_jpeg50_e16", "conf_jpeg50_e08"]:
    cs = [json.load(open(p)).get("loss_curve") for p in sorted(glob.glob(f"results/runs/{rid}/jobs/attack/*.json"))]
    cs = [c for c in cs if c]; n = min(len(c) for c in cs)
    m = np.median(np.array([c[:n] for c in cs]), axis=0)
    a, b = m[n - 200:n - 100].mean(), m[n - 100:n].mean()
    print(f"{rid}: images={len(cs)} steps={n} drop={100 * (a - b) / a:.1f}% final={m[-10:].mean():.2f}")
