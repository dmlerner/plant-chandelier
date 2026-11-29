#!/usr/bin/env python3
"""Photoreal concept render of the plant chandelier.

SDXL base, img2img from images/mockup.png (a crude colour painting) plus
ControlNet-canny on images/guide.png (line drawing from the same camera), both
made by sketch.py, so the hexagon, cables and pots match the design. Runs locally on the
GTX 1080 Ti (~1 min/image) using the sd-cli venv's cached models:

    HF_HUB_OFFLINE=1 ~/gdrive_backup/coding/automatic1111/sd-cli/venv/bin/python \
        tools/render.py --seeds 1 2 3 4 --mode evening
"""
import argparse
import pathlib

import torch
from diffusers import ControlNetModel, StableDiffusionXLControlNetImg2ImgPipeline
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMAGES = ROOT / "images"

OBJECT = ("professional photo of a handmade plant chandelier: thin matte black hexagonal LED frame "
          "hanging from fine steel cables, soft warm white glow underneath; six white matte ceramic "
          "hanging pots full of lush trailing pothos and philodendron vines with heart-shaped leaves")
MOODS = {
    "evening": "plant chandelier with trailing vines, cozy living room at dusk, warm ambient light, shallow depth of field, "
               "realistic, interior design magazine",
    "day": "plant chandelier with trailing vines, bright airy living room, daylight, realistic, interior design magazine",
}
NEG = ("cartoon, illustration, render, cgi, blurry, lowres, deformed, chains, candles, "
       "crystal chandelier, bulbs, text, watermark, plastic plants, dead leaves, oversaturated")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3, 4])
    ap.add_argument("--mode", choices=MOODS, default="evening")
    ap.add_argument("--control", type=float, default=0.6, help="ControlNet strength")
    ap.add_argument("--strength", type=float, default=0.7, help="img2img denoise strength")
    ap.add_argument("--steps", type=int, default=25)
    args = ap.parse_args()

    control = Image.open(IMAGES / "guide.png").convert("RGB")
    init = Image.open(IMAGES / "mockup.png").convert("RGB")
    cn = ControlNetModel.from_pretrained("diffusers/controlnet-canny-sdxl-1.0", torch_dtype=torch.float16)
    pipe = StableDiffusionXLControlNetImg2ImgPipeline.from_pretrained(
        "stabilityai/stable-diffusion-xl-base-1.0", controlnet=cn, torch_dtype=torch.float16,
        variant="fp16", use_safetensors=True)
    pipe.enable_model_cpu_offload()
    pipe.enable_vae_slicing()

    for seed in args.seeds:
        g = torch.Generator("cpu").manual_seed(seed)
        img = pipe(prompt=OBJECT, prompt_2=MOODS[args.mode], negative_prompt=NEG, image=init, control_image=control,
                   strength=args.strength, num_inference_steps=args.steps,
                   guidance_scale=6.5, controlnet_conditioning_scale=args.control,
                   control_guidance_end=0.7, generator=g).images[0]
        out = IMAGES / f"render_{args.mode}_s{seed}_c{args.control:.2f}_d{args.strength:.2f}.png"
        img.save(out)
        print("wrote", out, flush=True)


if __name__ == "__main__":
    main()
