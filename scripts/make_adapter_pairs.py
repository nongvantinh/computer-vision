#!/usr/bin/env python
"""Real adapter-only outputs for fitting a surrogate (docs/phase3_plan.md section 3b).

Pushes the clean and adversarial images of a finished run through the REAL adapter-only
pipeline (PDF wrap, pdftoppm 150 dpi, Lanczos resize; lossless embed) and writes the pairs in
the file layout scripts/fit_dangerzone_surrogate.py reads (`--pairs-dir`). The run directory
is only read.

    python scripts/make_adapter_pairs.py --run results/runs/full_200 --out /tmp/ao_pairs
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PIL import Image  # noqa: E402
from src.defenses import build_defense  # noqa: E402
from src.defenses.base import array_to_pil, pil_to_array  # noqa: E402
from src.experiment.layout import RunLayout  # noqa: E402
from src.experiment.store import load_adv_image  # noqa: E402
from src.utils.resume import sanitize_id  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--defense", default="adapter_only_ll",
                    help="real in-repo defense whose outputs are the fit targets")
    a = ap.parse_args()
    lay, out = RunLayout(Path(a.run)), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    d = build_defense(a.defense)
    rows = [json.loads(l) for l in lay.attack_results.open() if l.strip()]
    if a.limit:
        rows = rows[: a.limit]
    seen = set()
    for r in rows:
        sid = sanitize_id(r["image_id"])
        if sid not in seen:
            seen.add(sid)
            x = pil_to_array(Image.open(lay.examples / f"{sid}_clean.png"))
            array_to_pil(d.sanitize(x).image).save(out / f"{sid}__clean.png")
        adv = load_adv_image(lay, r["image_id"], r["epsilon"])
        if adv is not None:
            array_to_pil(d.sanitize(adv).image).save(
                out / f"{sid}__eps{r['epsilon']:.4f}__adv.png")
    print("wrote", len(list(out.glob("*.png"))), "pairs to", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
