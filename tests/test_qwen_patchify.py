"""Check that the differentiable Qwen2 image path matches its real processor."""
import numpy as np
import pytest


def test_qwen_patchify_matches_processor_and_keeps_gradient():
    torch = pytest.importorskip("torch")
    transformers = pytest.importorskip("transformers")
    from PIL import Image
    from src.models.qwen2_vl import patchify

    processor = transformers.Qwen2VLImageProcessor()
    pixels = np.random.default_rng(1234).integers(0, 256, (336, 336, 3), dtype=np.uint8)
    expected = processor(images=Image.fromarray(pixels), return_tensors="pt")
    image = torch.from_numpy(pixels.copy()).permute(2, 0, 1).unsqueeze(0).float() / 255
    image.requires_grad_()
    mean = torch.tensor(processor.image_mean).view(1, 3, 1, 1)
    std = torch.tensor(processor.image_std).view(1, 3, 1, 1)
    actual = patchify(image, mean, std)

    assert expected["image_grid_thw"].tolist() == [[1, 24, 24]]
    assert actual.shape == expected["pixel_values"].shape == (576, 1176)
    torch.testing.assert_close(actual, expected["pixel_values"], rtol=0, atol=1e-6)
    actual.sum().backward()
    assert torch.isfinite(image.grad).all()
    assert image.grad.abs().mean() > 0
