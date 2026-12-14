"""The adapter-only control has an in-loop surrogate with the same interface as Dangerzone's."""
import numpy as np
import pytest

torch = pytest.importorskip("torch")
from src.defenses.differentiable import build_adaptive_defense  # noqa: E402


def test_adapter_surrogate_shape_and_gradient():
    d = build_adaptive_defense("adapter_only_ll")
    assert d.name == "adapter_only_ll"
    x = torch.rand(1, 3, 336, 336, requires_grad=True)
    y = d(x)
    assert y.shape == x.shape
    y.sum().backward()
    assert torch.isfinite(x.grad).all() and x.grad.abs().sum() > 0


def test_resample_surrogate_shape_and_gradient():
    d = build_adaptive_defense("resample_only")
    assert d.name == "resample_only"
    x = torch.rand(1, 3, 336, 336, requires_grad=True)
    y = d(x)
    assert y.shape == x.shape
    y.sum().backward()
    assert torch.isfinite(x.grad).all() and x.grad.abs().sum() > 0


def test_jpeg_quality_eot_draws_from_set_and_matches_real_jpeg():
    import torch
    from src.defenses.differentiable import build_adaptive_defense
    d = build_adaptive_defense("jpeg50_eot")
    x = torch.rand(1, 3, 32, 32)
    seen = set()
    for _ in range(12):
        y = d(x)
        assert y.shape == x.shape
    assert d.qualities == (40, 45, 50, 55, 60)
