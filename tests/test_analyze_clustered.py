import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import analyze_clustered as ac  # noqa: E402


def _vec(per_class_success, n=10):
    out = {}
    for c, k in per_class_success.items():
        for j in range(n):
            out[f"{c}/{j}"] = (c, int(j < k))
    return out


def test_sign_test_floor_and_direction():
    a = _vec({f"c{i}": 5 for i in range(20)})
    b = _vec({f"c{i}": 0 for i in range(20)})
    r = ac.analyse(a, b)
    assert r["classes_a_higher"] == 20 and r["classes_b_higher"] == 0
    assert abs(r["class_sign_p"] - 2 / 2 ** 20) < 1e-12
    assert abs(r["diff"] - 0.5) < 1e-12


def test_ties_dropped_and_concentration():
    a = _vec({**{f"c{i}": 0 for i in range(16)}, **{f"c{i}": 4 for i in range(16, 20)}})
    b = _vec({f"c{i}": 0 for i in range(20)})
    r = ac.analyse(a, b)
    assert (r["classes_a_higher"], r["classes_tied"]) == (4, 16)
    assert abs(r["class_sign_p"] - 0.125) < 1e-12
    assert r["classes_with_success_a"] == 4


def test_holm_monotone():
    adj = ac.holm([0.01, 0.04, 0.03])
    assert adj[0] == 0.03 and adj[2] == 0.06 and adj[1] == 0.06
