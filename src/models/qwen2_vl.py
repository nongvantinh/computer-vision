"""Differentiable Qwen2-VL-2B wrapper for the second-model check.

The experiment stores 336 by 336 RGB arrays. Qwen2-VL's image processor turns
that size into a 1 by 24 by 24 patch grid. We reproduce its normalization and
patch ordering with torch so the loss has a path back to the stored pixels.
The prompt and grid come from the official processor, then are checked against
the differentiable path. This wrapper is specific to the fixed 336-pixel input.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


IMAGE_SIZE = 336
PATCH_SIZE = 14
MERGE_SIZE = 2
TEMPORAL_PATCH_SIZE = 2


@dataclass
class Qwen2VLConfig:
    model_id: str = "Qwen/Qwen2-VL-2B-Instruct"
    revision: str = "1860c46f12b7449d0f5b426a7474ab715342bc65"
    device: str = "cuda"
    dtype: str = "float16"
    gradient_checkpointing: bool = True
    load_in_4bit: bool = False


def patchify(image_nchw, mean, std):
    """Match Qwen2VLImageProcessor patch layout for a 336-pixel RGB image.

    `image_nchw` is in [0,1]. Output is (576,1176), with the still image
    repeated across two temporal frames as in the official processor.
    """
    if tuple(image_nchw.shape) != (1, 3, IMAGE_SIZE, IMAGE_SIZE):
        raise ValueError(f"Qwen2-VL expects (1,3,336,336), got {tuple(image_nchw.shape)}")
    x = (image_nchw - mean) / std
    x = x.repeat(TEMPORAL_PATCH_SIZE, 1, 1, 1)
    grid_h = IMAGE_SIZE // PATCH_SIZE
    grid_w = IMAGE_SIZE // PATCH_SIZE
    x = x.reshape(1, TEMPORAL_PATCH_SIZE, 3,
                  grid_h // MERGE_SIZE, MERGE_SIZE, PATCH_SIZE,
                  grid_w // MERGE_SIZE, MERGE_SIZE, PATCH_SIZE)
    x = x.permute(0, 3, 6, 4, 7, 2, 1, 5, 8)
    return x.reshape(grid_h * grid_w, 3 * TEMPORAL_PATCH_SIZE * PATCH_SIZE * PATCH_SIZE)


class Qwen2VLWrapper:
    def __init__(self, cfg: Qwen2VLConfig | None = None):
        import torch
        from transformers import AutoProcessor, Qwen2VLForConditionalGeneration

        self.cfg = cfg or Qwen2VLConfig()
        self.torch = torch
        self.device = self.cfg.device
        self.dtype = getattr(torch, self.cfg.dtype)
        self.processor = AutoProcessor.from_pretrained(
            self.cfg.model_id, revision=self.cfg.revision, use_fast=False)
        ip = self.processor.image_processor
        if (ip.patch_size, ip.merge_size, ip.temporal_patch_size) != (14, 2, 2):
            raise ValueError("Qwen2-VL processor patch settings changed")
        kwargs = dict(torch_dtype=self.dtype, low_cpu_mem_usage=True,
                      revision=self.cfg.revision)
        if self.cfg.load_in_4bit:
            from transformers import BitsAndBytesConfig
            kwargs["quantization_config"] = BitsAndBytesConfig(
                load_in_4bit=True, bnb_4bit_quant_type="nf4",
                bnb_4bit_compute_dtype=self.dtype, bnb_4bit_use_double_quant=True)
            kwargs["device_map"] = {"": 0}
        self.model = Qwen2VLForConditionalGeneration.from_pretrained(
            self.cfg.model_id, **kwargs)
        if not self.cfg.load_in_4bit:
            self.model.to(self.device)
        self.model.eval()
        self.model.requires_grad_(False)
        if self.cfg.gradient_checkpointing:
            self.model.gradient_checkpointing_enable(
                gradient_checkpointing_kwargs={"use_reentrant": False})
        self._mean = torch.tensor(ip.image_mean, device=self.device).view(1, 3, 1, 1)
        self._std = torch.tensor(ip.image_std, device=self.device).view(1, 3, 1, 1)
        self._prompt_cache: dict = {}
        self._target_cache: dict = {}

    def to_pixel_values(self, image_01):
        x = image_01
        if x.dim() == 3:
            x = x.permute(2, 0, 1).unsqueeze(0)
        if x.shape[-2:] != (IMAGE_SIZE, IMAGE_SIZE):
            raise ValueError("Qwen2-VL run requires 336 by 336 stored images")
        return patchify(x.to(self.device), self._mean, self._std).to(self.dtype)

    def make_image_tensor(self, image_np: np.ndarray, requires_grad: bool = True):
        t = self.torch.tensor(np.asarray(image_np, dtype=np.float32), device=self.device)
        t.requires_grad_(requires_grad)
        return t

    def _prompt_ids(self, question: str):
        if question in self._prompt_cache:
            return self._prompt_cache[question]
        from PIL import Image
        conv = [{"role": "user", "content": [
            {"type": "image"}, {"type": "text", "text": question}]}]
        prompt = self.processor.apply_chat_template(conv, add_generation_prompt=True)
        dummy = Image.new("RGB", (IMAGE_SIZE, IMAGE_SIZE))
        enc = self.processor(text=[prompt], images=[dummy], return_tensors="pt")
        expected_grid = (1, IMAGE_SIZE // PATCH_SIZE, IMAGE_SIZE // PATCH_SIZE)
        if tuple(enc["image_grid_thw"][0].tolist()) != expected_grid:
            raise ValueError(f"Qwen2-VL image grid changed: {enc['image_grid_thw']}")
        if tuple(enc["pixel_values"].shape) != (576, 1176):
            raise ValueError(f"Qwen2-VL pixel layout changed: {enc['pixel_values'].shape}")
        out = {k: enc[k].to(self.device) for k in
               ("input_ids", "attention_mask", "image_grid_thw")}
        self._prompt_cache[question] = out
        return out

    def _target_ids(self, target_answer: str):
        if target_answer not in self._target_cache:
            self._target_cache[target_answer] = self.processor.tokenizer(
                " " + target_answer.strip(), add_special_tokens=False,
                return_tensors="pt")["input_ids"].to(self.device)
        return self._target_cache[target_answer]

    def target_loss(self, image_01, question: str, target_answer: str):
        enc = self._prompt_ids(question)
        tgt = self._target_ids(target_answer)
        ids = self.torch.cat([enc["input_ids"], tgt], dim=1)
        mask = self.torch.cat([enc["attention_mask"], self.torch.ones_like(tgt)], dim=1)
        labels = self.torch.cat([self.torch.full_like(enc["input_ids"], -100), tgt], dim=1)
        pixels = self.to_pixel_values(image_01)
        out = self.model(input_ids=ids, attention_mask=mask,
                         image_grid_thw=enc["image_grid_thw"],
                         pixel_values=pixels, labels=labels)
        return out.loss

    @property
    def no_grad(self):
        return self.torch.no_grad

    def generate(self, image_01, question: str, max_new_tokens: int = 16) -> str:
        enc = self._prompt_ids(question)
        if not self.torch.is_tensor(image_01):
            image_01 = self.make_image_tensor(image_01, requires_grad=False)
        with self.torch.no_grad():
            pixels = self.to_pixel_values(image_01)
            gen = self.model.generate(
                input_ids=enc["input_ids"], attention_mask=enc["attention_mask"],
                image_grid_thw=enc["image_grid_thw"], pixel_values=pixels,
                do_sample=False, num_beams=1, max_new_tokens=max_new_tokens)
        return self.processor.tokenizer.decode(
            gen[0, enc["input_ids"].shape[1]:], skip_special_tokens=True).strip()
