# Dither Glass

Five dark Orca app themes with a glass feel: near-black surfaces, one neon accent
per palette, and its own dithered, faded scene tuned to that accent.

Inspired by MonoCode (github.com/hardbeat920/monocode); not affiliated.

| Theme | Base | Primary | Scene | Wallpaper |
|---|---|---|---|---|
| Dither Glass — Violet | `#0a0b12` | `#9d7bff` | neon rainy alley | `images/violet.webp` |
| Dither Glass — Cyan | `#06161c` | `#22d3ee` | arctic coastline at blue hour, glacial ice, faint aurora | `images/cyan.webp` |
| Dither Glass — Pink | `#150610` | `#ff4fd8` | Tokyo park path at night, cherry blossoms, pink lanterns | `images/pink.webp` |
| Dither Glass — Amber | `#140f06` | `#f5b942` | desert dunes at warm dusk, dust haze, distant mesas | `images/amber.webp` |
| Dither Glass — Ice | `#0a0b12` | `#cbd5e1` | snowy mountain ridge and pine forest under moonlight | `images/ice.webp` |

Theme ids: `dither-glass-dark`, `dither-glass-cyan`, `dither-glass-pink`,
`dither-glass-amber`, `dither-glass-ice`.

## What it does

- Sets a dark app theme: near-black canvas, soft near-white text, one neon primary per palette,
  cyan links and coordinated chart and syntax accents. Text pairs are kept at or above a
  4.5:1 contrast ratio on their surfaces.
- Ships one wallpaper per palette, `images/{violet,cyan,pink,amber,ice}.webp`, each from its own
  scene in `images/sources/` (no text, logos or people), rendered MonoCode-style. Luminance
  (Rec. 709) is gamma-corrected at 0.6 with a 0.28 midtone floor, then mapped through the theme's
  4-level ramp with ordered Bayer 8x8 dithering at 1280x720 and a
  nearest-neighbour 2x upscale, so the dither cells are 2 px at final resolution. The result is a
  coarse retro dither grain, not a smooth photo.
- Fades each wallpaper from top to bottom: full strength across the top ~8%, then a smoothstep
  alpha ramp down to fully transparent at the bottom edge. It is strongest behind the top of the
  chat and fades out toward the composer.
- Colors the code editor and its syntax with the same palette.

Ramps: violet `#0a0b12`/`#160a33`/`#b98cff`/`#fff4ff`, cyan `#06161c`/`#0a2a36`/`#22d3ee`/`#dcfbff`,
pink `#150610`/`#3a0b2a`/`#ff4fd8`/`#ffe8f8`, amber `#140f06`/`#33230a`/`#f5b942`/`#fff4dc`,
ice `#0a0b12`/`#262a38`/`#cbd5e1`/`#ffffff`.

The undithered sources are kept in `images/sources/` (`neon-night`, `arctic-coast`, `tokyo-park`,
`desert-dunes`, `snowy-ridge`), and a comparison sheet of the five variants is at
`preview/variants.png`.

## Regenerate the wallpapers

```sh
python3 scripts/render-backgrounds.py
```

Requires Pillow and numpy. The script writes all five `images/*.webp` files and
`preview/variants.png`; it reads each scene from `images/sources/` and never touches the themes.

## Activate

1. Install it (content-only, no approval):

   ```sh
   orca plugin install mithunsmenon_TAI/dither-glass --json
   ```

2. Open **Settings -> Appearance**.
3. Set **Dark theme** to one of the five **Dither Glass** variants. Each variant shows its own
   scene; switching the dark theme is how you switch scenery (Orca has no per-chat
   background picker).
4. To see the wallpaper, set terminal **Background Opacity** below 1 (for example 0.8), and on
   macOS choose a **Window material** (vibrancy) for the window chrome.

## How much wallpaper you see

- Themes paint their wallpaper at full strength (opacity 1.0). The agent chat canvas is clamped
  to at least 0.8 opacity, so about 20% of the image reaches the eye behind chat; the coarse
  dither is sized to stay visible at that contribution. Message bubbles, code blocks, approval and
  question cards, the composer and menus stay opaque.
- Terminals show the wallpaper according to your Background Opacity setting.
- Sidebars, the code editor and pages stay opaque. A chat split beside terminals in one tab stays
  opaque.
- Orca never blurs the image; the wallpaper is static (no video).

## Notes

Published from `mithunsmenon_TAI/dither-glass` as a content-only plugin. Changing a theme JSON or
an image requires reinstalling or updating the plugin.

Licensed under the MIT license; see `LICENSE`.
