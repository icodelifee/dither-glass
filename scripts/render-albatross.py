#!/usr/bin/env python3
"""Render the Dither Glass Albatross background: an ASCII night ocean and gliding birds.

Outputs (run from the plugin root):
  images/albatross.mp4         1280x720, 20 fps, 20 s, H.264, no audio
  images/albatross-still.webp  2560x1440 poster (the theme's `background.path`)

Every animated term completes a whole number of cycles over the 20 s loop, so
frame 400 would equal frame 0 and the video loops without a seam. The frame
PNGs stay in a temporary folder outside the plugin and are removed afterwards.
"""

import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
WIDTH, HEIGHT = 1280, 720
FPS = 20
SECONDS = 20
FRAMES = FPS * SECONDS
COLS, ROWS = 160, 45
CELL_W, CELL_H = WIDTH // COLS, HEIGHT // ROWS
RAMP = " .:-=+*#%@"
TAU = 2 * np.pi

BASE = np.array([10, 11, 18], np.float32)  # #0a0b12
WHITE = np.array([232, 226, 255], np.float32)  # #e8e2ff
VIOLET = np.array([157, 123, 255], np.float32)  # #9d7bff
OCEAN_TOP = 30.0  # first ocean row; the horizon sits just above the lower third
STILL_FRAME = 80  # 4 s in: the near bird is centered and all three are in view
FONT_CANDIDATES = (
    "/System/Library/Fonts/Menlo.ttc",
    "/System/Library/Fonts/SFNSMono.ttf",
    "/System/Library/Fonts/Monaco.ttf",
    "/System/Library/Fonts/Supplemental/Andale Mono.ttf",
)


def glyph_bank() -> np.ndarray:
    """One anti-aliased 8x16 coverage mask per ramp glyph (space stays empty)."""
    font = None
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            font = ImageFont.truetype(path, 13)
            break
    if font is None:
        font = ImageFont.load_default(size=13)
    bank = np.zeros((len(RAMP), CELL_H, CELL_W), np.float32)
    for index, char in enumerate(RAMP):
        if char == " ":
            continue
        tile = Image.new("L", (CELL_W, CELL_H), 0)
        ImageDraw.Draw(tile).text((CELL_W / 2, CELL_H / 2), char, font=font, fill=255, anchor="mm")
        bank[index] = np.asarray(tile, np.float32) / 255.0
    return bank


BANK = glyph_bank()


def stars() -> list[tuple[float, float, int, float, float]]:
    rng = np.random.default_rng(7)
    return [
        (rng.random(), rng.uniform(0.03, 0.60), int(rng.integers(1, 4)),
         rng.random(), rng.uniform(0.3, 1.0))
        for _ in range(80)
    ]


STARS = stars()


def mix(a: np.ndarray, b: np.ndarray, amount):
    amount = np.clip(amount, 0, 1)
    if np.ndim(amount):
        amount = amount[..., None]
    return a + (b - a) * amount


def put(glyph, color, row, col, index, tint):
    """Write a cell; denser glyphs win, so shapes stay solid where they overlap."""
    if 0 <= row < ROWS and 0 <= col < COLS and index >= glyph[row, col]:
        glyph[row, col] = index
        color[row, col] = tint


def draw_bird(glyph, color, bx, by, span, flap, brightness, heading):
    tint = mix(WHITE, VIOLET, (1 - brightness) * 0.8)
    edge = min(bx / 18, (COLS - bx) / 18, 1)
    lum = brightness * (0.3 + 0.7 * edge)
    amp = span * 0.05
    dihedral = span * 0.16
    for side in (-1, 1):
        steps = max(16, span * 3)
        for step in range(steps + 1):
            t = step / steps
            wx = bx + side * heading * (1.5 + t * span / 2)
            arch = np.sin(np.pi * t**0.8)
            wy = by - dihedral * arch - flap * amp * t**1.1
            half = 1.5 * (1 - t) ** 1.5 + 0.18
            col = int(round(wx))
            rows = [(int(round(wy - half)), 8, 1.0)]
            if half >= 0.65:
                rows.append((int(round(wy)), 9, 1.0))
            if half >= 1.15:
                rows.append((int(round(wy + half * 0.55)), 7, 0.85))
            rows.append((int(round(wy + half + 0.35)), 4, 0.55))
            for row, index, weight in rows:
                shade = mix(tint, VIOLET, 0.42 * t) * (0.42 + 0.58 * lum) * weight
                put(glyph, color, row, col, index if lum > 0.55 else index - 2, shade)
    tail = int(round(bx - 2.4 * heading))
    for dy in (-1, 0, 1):
        put(glyph, color, int(round(by + 0.4 + dy * 0.5)), tail, 5, tint * 0.55 * lum)
    for dx, dy in ((-1.2, 0), (-0.6, -0.5), (0, 0), (0.6, -0.5), (0.6, 0.5), (1.2, 0)):
        put(glyph, color, int(round(by + dy)), int(round(bx + dx * heading)), 9,
            tint * (0.55 + 0.45 * lum))
    put(glyph, color, int(round(by - 0.5)), int(round(bx + 1.9 * heading)), 8,
        tint * (0.6 + 0.4 * lum))
    put(glyph, color, int(round(by - 0.7)), int(round(bx + 2.6 * heading)), 4,
        tint * 0.7 * lum)


def draw_ocean(glyph, color, time):
    x = (np.arange(COLS) + 0.5) / COLS
    wave_lines = 6
    for line in range(wave_lines):
        depth = line / (wave_lines - 1)
        base = OCEAN_TOP + 0.4 + depth * 12.2
        freq = 1.1 + 1.5 * depth
        amp = 0.45 + 1.35 * depth
        cycles = 2 if line % 2 == 0 else 3
        direction = 1 if line % 3 else -1
        phase = line * 1.9
        warp = 0.55 * np.sin(TAU * (1.7 * x - 1.0 * time) + phase * 0.5)
        crest = np.sin(TAU * (freq * x + direction * cycles * time) + phase + warp)
        rows = base + amp * crest
        for col in range(COLS):
            strength = 0.55 + 0.35 * (0.5 + 0.5 * crest[col])
            strength *= 1 - 0.35 * depth
            strength *= 0.62 + 0.38 * (0.5 + 0.5 * np.sin(
                TAU * (1.3 * x[col] + 2 * time) + phase))
            shade = mix(np.array([52, 42, 86], np.float32),
                        np.array([150, 132, 208], np.float32), strength)
            if crest[col] > 0.72:
                shade = mix(shade, VIOLET, 0.7)
            row = int(round(rows[col]))
            put(glyph, color, row, col, 5 if crest[col] < 0.72 else 6,
                shade * (0.55 + 0.45 * strength))
            if crest[col] > 0.62:
                put(glyph, color, row + 1, col, 3, shade * 0.5)
            elif line < 4 and (col * 2654435761 + line * 97) % 100 < 7:
                put(glyph, color, row + 1, col, 1, shade * 0.35)


def render_frame(time: float) -> Image.Image:
    glyph = np.zeros((ROWS, COLS), np.uint8)
    color = np.tile(BASE, (ROWS, COLS, 1))

    # Sparse, twinkling stars: each k completes k cycles per loop.
    for sx, sy, k, phase, bright in STARS:
        value = bright * (0.65 + 0.35 * np.sin(TAU * (k * time + phase)))
        tint = mix(WHITE, VIOLET, 0.4 if value > 0.8 else 0.0) * (0.4 + 0.6 * value)
        put(glyph, color, int(sy * ROWS), int(sx * COLS),
            5 if value > 0.75 else (2 if value > 0.4 else 1), tint)

    # A soft glow marks the horizon.
    rows = (np.arange(ROWS) + 0.5) / ROWS
    glow = np.exp(-((rows - 0.662) / 0.03) ** 2) * 0.5
    for row in range(ROWS):
        if glow[row] > 0.10:
            tint = mix(np.array([74, 61, 122], np.float32), VIOLET, 0.4) * glow[row]
            for col in range(0, COLS, 2):
                put(glyph, color, row, col, 2, tint)

    draw_ocean(glyph, color, time)

    # span, row, x0, wraps per loop, flaps per loop, phase, brightness, heading
    for span, row0, x0, wraps, flaps, phase, brightness, heading in (
        (30, 17.5, 0.14, 2, 2, 0.30, 1.00, 1),
        (18, 10.5, 0.05, 1, 2, 0.55, 0.66, 1),
        (11, 7.5, 0.55, -1, 3, 0.15, 0.42, -1),
    ):
        bx = ((x0 + wraps * time) % 1.0) * COLS
        by = row0 + 0.5 * np.sin(TAU * (time + phase))
        draw_bird(glyph, color, bx, by, span, np.sin(TAU * (flaps * time + phase)),
                  brightness, heading)

    mask = BANK[glyph].transpose(0, 2, 1, 3).reshape(HEIGHT, WIDTH)
    rgb = np.repeat(np.repeat(color, CELL_H, axis=0), CELL_W, axis=1)
    frame = BASE + (rgb - BASE) * mask[..., None]

    # Bake the fades: slight at the top, to solid #0a0b12 across the bottom 35%.
    y = (np.arange(HEIGHT) + 0.5) / HEIGHT
    top = np.clip(y / 0.08, 0, 1)
    top = 0.82 + 0.18 * (top * top * (3 - 2 * top))
    bottom = np.clip((y - 0.65) / 0.35, 0, 1)
    bottom = 1 - bottom * bottom * (3 - 2 * bottom)
    alpha = np.minimum(top, bottom)[:, None, None]
    frame = BASE + (frame - BASE) * alpha
    return Image.fromarray(np.clip(frame, 0, 255).astype(np.uint8), "RGB")


def encode(frames_dir: Path) -> None:
    out = ROOT / "images" / "albatross.mp4"
    out.parent.mkdir(exist_ok=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-framerate", str(FPS), "-i", str(frames_dir / "frame_%04d.png"),
            "-frames:v", str(FRAMES),
            "-c:v", "libx264", "-preset", "slow", "-crf", "24",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an",
            str(out),
        ],
        check=True,
    )
    print(f"{out.relative_to(ROOT)}  {out.stat().st_size / 1024 / 1024:.2f} MiB")


def main() -> None:
    frames_dir = Path(tempfile.mkdtemp(prefix="dither-glass-albatross-"))
    try:
        still = None
        for frame in range(FRAMES):
            image = render_frame(frame / FRAMES)
            image.save(frames_dir / f"frame_{frame:04d}.png", "PNG", compress_level=1)
            if frame == STILL_FRAME:
                still = image
        assert still is not None
        encode(frames_dir)
        poster = still.resize((WIDTH * 2, HEIGHT * 2), Image.Resampling.NEAREST)
        path = ROOT / "images" / "albatross-still.webp"
        poster.save(path, "WEBP", quality=90, method=6)
        print(f"{path.relative_to(ROOT)}  {path.stat().st_size / 1024 / 1024:.2f} MiB")
    finally:
        shutil.rmtree(frames_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
