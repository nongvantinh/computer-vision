import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EPS = 0.062745098


def _write(runs, rid, defense, succ):
    d = runs / rid
    d.mkdir(parents=True)
    with (d / "defense_results.jsonl").open("w") as f:
        for iid, ok in succ.items():
            f.write(json.dumps({"image_id": iid, "epsilon": EPS, "defense": defense, "target": "horn",
                                "answer": "horn" if ok else "dog", "error": None}) + "\n")


def _run(tmp_path, jpeg, dz):
    ids = [s["image_id"] for s in json.loads((ROOT / "configs/conv_100.json").read_text())["samples"]]
    runs = tmp_path / "runs"
    j = {i: int(k in jpeg) for k, i in enumerate(ids)}
    z = {i: int(k in dz) for k, i in enumerate(ids)}
    _write(runs, "strong_jpeg50_e16_m75", "jpeg50", j)
    _write(runs, "strong_dz_ll_e16_m75", "dangerzone_ll", z)
    _write(runs, "conf_jpeg50_e16", "jpeg50", {i: 0 for i in ids})
    _write(runs, "conf_dz_ll_e16", "dangerzone_ll", {i: 0 for i in ids})
    out = tmp_path / "out"
    subprocess.run([sys.executable, str(ROOT / "scripts/analyze_strong.py"), "--runs", str(runs),
                    "--out", str(out)], check=True, cwd=ROOT, capture_output=True)
    return json.loads((out / "strong.json").read_text())


def test_large_gap_rule_a(tmp_path):
    rep = _run(tmp_path, jpeg=set(range(0, 20)), dz=set(range(0, 80)))
    assert rep["complete"] and rep["decision"].startswith("a: Dangerzone")
    assert abs(rep["paired_dz_minus_jpeg50_strong"]["diff"] - 0.60) < 1e-9


def test_small_gap_rule_b(tmp_path):
    rep = _run(tmp_path, jpeg=set(range(0, 40)), dz=set(range(0, 45)))
    assert rep["decision"].startswith("b:")


def test_reversed_gap_names_jpeg(tmp_path):
    rep = _run(tmp_path, jpeg=set(range(0, 80)), dz=set(range(0, 20)))
    assert rep["decision"].startswith("a: JPEG 50")
