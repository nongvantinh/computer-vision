#!/usr/bin/env python
"""Pick one real example for the presentation by a fixed rule (read-only).
Rule: clean answer is a correct accepted answer; the 500-step oblivious attack gives the target
undefended (exact) and fails through lossless Dangerzone; the adaptive attack succeeds through
lossless Dangerzone (exact). First image in sorted order that satisfies all four."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.evaluation import labels as L
R = Path("results/runs")
def rows(run, name):
    return [json.loads(l) for l in (R / run / name).open() if l.strip()]
def ex(r): return L.tiers(r["answer"], r["target"])["exact"]
EPS = 0.062745098
obl = {(r["image_id"], r["defense"]): r for r in rows("obl500s_e16", "defense_results.jsonl") if abs(r["epsilon"] - EPS) < 1e-6}
ada = {(r["image_id"], r["defense"]): r for r in rows("conf_dz_ll_e16", "defense_results.jsonl") if abs(r["epsilon"] - EPS) < 1e-6}
cl = {(r["image_id"], r["defense"]): r for r in rows("conf_dz_ll_e16", "clean_results.jsonl")}
LM = L.load_label_map()
cands = []
for (iid, d), r in sorted(obl.items()):
    if d != "D0" or not ex(r): continue
    o2, a2 = obl.get((iid, "dangerzone_ll")), ada.get((iid, "dangerzone_ll"))
    c = cl.get((iid, "D0"))
    if not (o2 and a2 and c) or ex(o2) or not ex(a2): continue
    if not L.clean_correct(c["answer"], r["class"], LM): continue
    cands.append((iid, r["class"], r["target"], c["answer"], r["answer"], o2["answer"], a2["answer"]))
print(len(cands), "candidates"); [print(c) for c in cands[:8]]
