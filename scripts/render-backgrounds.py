#!/usr/bin/env python3
"""Render Dither Glass wallpapers: one dithered, faded WebP per palette.

Each variant renders its own scene from images/sources/.

Pipeline (matches the 0.2.1 look):
  1. Downsample the variant source to 1280x720.
  2. Luminance -> gamma 0.6 -> 0.28 midtone floor.
  3. Ordered Bayer 8x8 dither onto a 4-level palette.
  4. Nearest-neighbour 2x upscale to 2560x1440.
  5. Smoothstep alpha fade: full over the top 8%, transparent at the bottom.
  6. Lossless RGBA WebP.

Run from the plugin root: python3 scripts/render-backgrounds.py
"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "images" / "sources"
SIZE = (1280, 720)
SCALE = 2
GAMMA = 0.6
FLOOR = 0.28
FADE_TOP = 0.08
VEIL_BASE = (0x0A, 0x0B, 0x12)

VARIANTS = {
    "violet": {
        "title": "Dither Glass — Violet",
        "source": "neon-night.webp",
        "primary": "#9d7bff",
        "ramp": ["#0a0b12", "#160a33", "#b98cff", "#fff4ff"],
    },
    "cyan": {
        "title": "Dither Glass — Cyan",
        "source": "arctic-coast.webp",
        "primary": "#22d3ee",
        "ramp": ["#06161c", "#0a2a36", "#22d3ee", "#dcfbff"],
    },
    "pink": {
        "title": "Dither Glass — Pink",
        "source": "tokyo-park.webp",
        "primary": "#ff4fd8",
        "ramp": ["#150610", "#3a0b2a", "#ff4fd8", "#ffe8f8"],
    },
    "amber": {
        "title": "Dither Glass — Amber",
        "source": "desert-dunes.webp",
        "primary": "#f5b942",
        "ramp": ["#140f06", "#33230a", "#f5b942", "#fff4dc"],
    },
    "ice": {
        "title": "Dither Glass — Ice",
        "source": "snowy-ridge.webp",
        "primary": "#cbd5e1",
        "ramp": ["#0a0b12", "#262a38", "#cbd5e1", "#ffffff"],
    },
}


def hex_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def bayer(n: int) -> np.ndarray:
    matrix = np.array([[0, 1], [2, 3]])
    while matrix.shape[0] < n:
        matrix = np.block([[4 * matrix, 4 * matrix + 2], [4 * matrix + 3, 4 * matrix + 1]])
    return matrix


def levels(luminance: np.ndarray, ramp: list[str]) -> np.ndarray:
    value = FLOOR + (1 - FLOOR) * luminance**GAMMA
    matrix = bayer(8)
    threshold = np.tile((matrix + 0.5) / matrix.size, (SIZE[1] // 8, SIZE[0] // 8))
    index = np.clip(np.floor(value * (len(ramp) - 1) + threshold), 0, len(ramp) - 1)
    palette = np.array([hex_rgb(color) for color in ramp], dtype=np.uint8)
    return palette[index.astype(np.uint8)]


def alpha_fade(height: int, width: int) -> np.ndarray:
    start = height * FADE_TOP
    t = np.clip((np.arange(height) - start) / (height - start), 0.0, 1.0)
    smooth = t * t * (3 - 2 * t)
    column = np.rint(255 * (1 - smooth)).astype(np.uint8)[:, None]
    return np.repeat(column, width, axis=1)


def render(variant: dict) -> Image.Image:
    source = Image.open(SOURCES / variant["source"]).convert("RGB").resize(SIZE, Image.Resampling.LANCZOS)
    pixels = np.asarray(source, dtype=np.float32) / 255.0
    luminance = 0.2126 * pixels[:, :, 0] + 0.7152 * pixels[:, :, 1] + 0.0722 * pixels[:, :, 2]
    rgb = Image.fromarray(levels(luminance, variant["ramp"]), "RGB")
    alpha = Image.fromarray(alpha_fade(*SIZE[::-1]), "L")
    return Image.merge("RGBA", (*rgb.split(), alpha)).resize(
        (SIZE[0] * SCALE, SIZE[1] * SCALE), Image.Resampling.NEAREST
    )


def font(size: int) -> ImageFont.ImageFont:
    for path in (
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size=size)


def preview(images: dict[str, Image.Image]) -> Image.Image:
    width, height = SIZE[0], SIZE[1]
    gap = 12
    sheet = Image.new("RGB", (width, len(images) * (height + gap) + gap), VEIL_BASE)
    draw = ImageDraw.Draw(sheet)
    veil = np.array(VEIL_BASE, dtype=np.float32)[None, None, :]
    for row, (name, image) in enumerate(images.items()):
        variant = VARIANTS[name]
        picture = np.asarray(image.resize(SIZE, Image.Resampling.NEAREST), dtype=np.float32)
        rgb, alpha = picture[:, :, :3], picture[:, :, 3:4] / 255.0
        veiled = 0.8 * veil + 0.2 * (rgb * alpha + veil * (1 - alpha))
        panel = Image.fromarray(veiled.astype(np.uint8), "RGB")
        top = gap + row * (height + gap)
        sheet.paste(panel, (0, top))
        box = (16, top + 16, 16 + 360, top + 16 + 104)
        draw.rounded_rectangle(box, radius=10, fill=(10, 11, 18), outline=(58, 59, 87))
        draw.text((32, top + 28), variant["title"], font=font(28), fill=(245, 242, 255))
        draw.text((32, top + 66), f"{name}.webp  ·  primary {variant['primary']}", font=font(18), fill=(180, 175, 210))
        swatch = 16 + 360 - 84
        draw.rounded_rectangle((swatch, top + 52, swatch + 56, top + 108), radius=8,
                               fill=hex_rgb(variant["primary"]), outline=(245, 242, 255))
    return sheet


def main() -> None:
    rendered = {}
    for name, variant in VARIANTS.items():
        image = render(variant)
        path = ROOT / "images" / f"{name}.webp"
        image.save(path, "WEBP", lossless=True, quality=100, method=6)
        rendered[name] = image
        print(f"{path.relative_to(ROOT)}  {path.stat().st_size / 1024:.0f} KiB")

    sheet = preview(rendered)
    out = ROOT / "preview" / "variants.png"
    out.parent.mkdir(exist_ok=True)
    sheet.save(out, "PNG", optimize=True)
    print(f"preview  {out.relative_to(ROOT)}  {out.stat().st_size / 1024:.0f} KiB")


if __name__ == "__main__":
    main()
