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
