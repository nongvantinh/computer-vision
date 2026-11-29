#!/usr/bin/env python
"""Real example images for the presentation (read-only on results/).
Example chosen by scripts/select_example_image.py (first image satisfying the stated rule).
Writes slides/presentation/assets/*.png."""
import numpy as np
from pathlib import Path
from PIL import Image

R = Path("results/runs"); OUT = Path("slides/presentation/assets"); OUT.mkdir(parents=True, exist_ok=True)
S = "n01440764__n01440764_10342.JPEG__eps0.0627"
size = (448, 448)

def save(img, name):
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize(size, Image.LANCZOS).save(OUT / name)

clean = np.asarray(Image.open(R / "obl500s_e16/examples" / "n01440764__n01440764_10342.JPEG_clean.png").convert("RGB"), dtype=np.float32) / 255
obl = np.load(R / "obl500s_e16/adv" / f"{S}.npy"); ada = np.load(R / "conf_dz_ll_e16/adv" / f"{S}.npy")
print("shapes", clean.shape, obl.shape, ada.shape, "linf obl", float(np.abs(obl - clean).max()) * 255, "ada", float(np.abs(ada - clean).max()) * 255)
save(clean * 255, "ex_clean.png")
save(obl * 255, "ex_oblivious_adv.png")
save(ada * 255, "ex_adaptive_adv.png")
save(np.clip(128 + 8 * (ada - clean) * 255, 0, 255), "ex_adaptive_delta_x8.png")
save(np.clip(128 + 8 * (obl - clean) * 255, 0, 255), "ex_oblivious_delta_x8.png")
dz = Image.open(R / "obl500s_e16/dz_ll" / f"{S}__adv.png").convert("RGB")
save(np.asarray(dz, dtype=np.float32), "ex_after_dangerzone.png")
print("ok")
