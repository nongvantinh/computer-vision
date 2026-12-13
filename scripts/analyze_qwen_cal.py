"""Summarize the fixed 20-image Qwen2-VL attack calibration from raw jobs."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.evaluation.metrics import normalize_answer  # noqa: E402


def _rows(path: Path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="results/runs/qwen_cal_jpeg50_e16")
    ap.add_argument("--out", default="results/qwen_cal/calibration.json")
    ap.add_argument("--steps", type=int, default=500)
    args = ap.parse_args()
    T = args.steps
    run = Path(args.run)
    attacks = [json.loads(p.read_text()) for p in sorted((run / "jobs/attack").glob("*.json"))]
    valid = [r for r in attacks if not r.get("error") and len(r.get("loss_curve", [])) == T]
    curves = np.array([r["loss_curve"] for r in valid], dtype=float) if valid else np.empty((0, T))
    blocks = [(a, a + 100) for a in range(0, T, 100)]
    block_means = [float(curves[:, a:b].mean()) for a, b in blocks] if valid else []
    relative_drop = ((block_means[-2] - block_means[-1]) / max(abs(block_means[-2]), 1e-12)
                     if block_means else None)

    checkpoints = [r for r in _rows(run / "ckpt_results.jsonl")
                   if r.get("defense") == "jpeg50" and not r.get("error")]
    by_step: dict[int, dict[str, bool]] = {}
    for row in checkpoints:
        by_step.setdefault(int(row["ckpt_step"]), {})[row["image_id"]] = (
            normalize_answer(row["answer"]) == normalize_answer(row["target"]))
    steps = [b for _, b in blocks]
    complete_scores = all(len(by_step.get(step, {})) == 20 for step in steps)
    best = set()
    best_counts = {}
    for step in steps:
        best.update(image_id for image_id, ok in by_step.get(step, {}).items() if ok)
        best_counts[str(step)] = len(best)

    stable = (len(valid) == 20 and complete_scores and abs(relative_drop) <= 0.05
              and best_counts[str(steps[-1])] - best_counts[str(steps[-2])] <= 1)
    result = {
        "run": str(run), "expected_images": 20, "attack_jobs": len(attacks),
        "valid_full_budget_attacks": len(valid), "checkpoint_rows": len(checkpoints),
        "block_mean_target_loss": block_means,
        "relative_drop_last_100": relative_drop,
        "checkpoint_exact_success": {str(s): sum(by_step.get(s, {}).values()) for s in steps},
        "best_so_far_exact_success": best_counts,
        "complete_scores": complete_scores,
        "stable_by_registered_rule": stable if len(valid) == 20 and complete_scores else None,
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
