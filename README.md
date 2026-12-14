# Dither Glass

Ten Orca app themes with a glass feel: five dark and five light palettes, one accent per
palette, and a dithered, top-to-bottom fading scene tuned to that accent. Orca keeps separate
Light and Dark theme slots, so one Dither Glass light theme and one Dither Glass dark theme can
be chosen together and follow the system appearance.

Inspired by MonoCode (github.com/hardbeat920/monocode); not affiliated.

## Dark themes

| Theme | Base | Primary | Scene | Wallpaper |
|---|---|---|---|---|
| Dither Glass — Violet | `#0a0b12` | `#9d7bff` | neon rainy alley | `images/violet.webp` |
| Dither Glass — Cyan | `#06161c` | `#22d3ee` | arctic coastline at blue hour, glacial ice, faint aurora | `images/cyan.webp` |
| Dither Glass — Pink | `#150610` | `#ff4fd8` | Tokyo park path at night, cherry blossoms, pink lanterns | `images/pink.webp` |
| Dither Glass — Amber | `#140f06` | `#f5b942` | desert dunes at warm dusk, dust haze, distant mesas | `images/amber.webp` |
| Dither Glass — Ice | `#0a0b12` | `#cbd5e1` | snowy mountain ridge and pine forest under moonlight | `images/ice.webp` |

Theme ids: `dither-glass-dark`, `dither-glass-cyan`, `dither-glass-pink`,
`dither-glass-amber`, `dither-glass-ice`.

## Light themes

Same scenes, re-dithered on a light ramp: pale sky, tinted mids, the saturated accent, dark
detail in the shadows.

| Theme | Base | Primary | Scene | Wallpaper |
|---|---|---|---|---|
| Dither Glass Light — Violet | `#f6f2ff` | `#7c3aed` | neon rainy alley, light ramp | `images/light-violet.webp` |
| Dither Glass Light — Cyan | `#eefbfd` | `#0891b2` | arctic coastline at blue hour, glacial ice, faint aurora, light ramp | `images/light-cyan.webp` |
| Dither Glass Light — Pink | `#fff1fa` | `#db2777` | Tokyo park path at night, cherry blossoms, pink lanterns, light ramp | `images/light-pink.webp` |
| Dither Glass Light — Amber | `#fff8ec` | `#b45309` | desert dunes at warm dusk, dust haze, distant mesas, light ramp | `images/light-amber.webp` |
| Dither Glass Light — Ice | `#f6f8fb` | `#475569` | snowy mountain ridge and pine forest under moonlight, light ramp | `images/light-ice.webp` |

Theme ids: `dither-glass-light-violet`, `dither-glass-light-cyan`,
`dither-glass-light-pink`, `dither-glass-light-amber`, `dither-glass-light-ice`.

## What it does

- Sets a dark or light app theme: near-black canvas with soft near-white text, or a pale tinted
  canvas with near-black text, and one primary per palette. Text pairs are kept at or above a
  4.5:1 contrast ratio on their surfaces; `--primary-foreground` is white where the accent is dark
  enough and near-black where it is not (light cyan).
- Ships one wallpaper per theme, `images/{violet,cyan,pink,amber,ice}.webp` and
  `images/light-{violet,cyan,pink,amber,ice}.webp`, each from its own scene in `images/sources/`
  (no text, logos or people), rendered MonoCode-style. Luminance (Rec. 709) is gamma-corrected at
  0.6 with a 0.28 midtone floor (dark) or inverted before the ramp (light), then mapped through
  the theme's 4-level ramp with ordered Bayer 8x8 dithering at 1280x720 and a
  nearest-neighbour 2x upscale, so the dither cells are 2 px at final resolution. The result is a
  coarse retro dither grain, not a smooth photo.
- Fades each wallpaper from top to bottom: full strength across the top ~8%, then a smoothstep
  alpha ramp down to fully transparent at the bottom edge. It is strongest behind the top of the
  chat and fades out toward the composer.
- Colors the code editor and its syntax with the same palette.

Ramps: violet `#0a0b12`/`#160a33`/`#b98cff`/`#fff4ff`, cyan `#06161c`/`#0a2a36`/`#22d3ee`/`#dcfbff`,
pink `#150610`/`#3a0b2a`/`#ff4fd8`/`#ffe8f8`, amber `#140f06`/`#33230a`/`#f5b942`/`#fff4dc`,
ice `#0a0b12`/`#262a38`/`#cbd5e1`/`#ffffff`.

Light ramps: violet `#fbf8ff`/`#d9ccff`/`#7c5cff`/`#2a1b5c`, cyan `#f2fdff`/`#b9e8f4`/`#0891b2`/`#0b3441`,
pink `#fff5fb`/`#ffd0e4`/`#ec5aa2`/`#4a0f2c`, amber `#fffaf0`/`#f3d49a`/`#d98a16`/`#3d2205`,
ice `#f8fafc`/`#d3dfee`/`#5b6b82`/`#202836`.

The undithered sources are kept in `images/sources/` (`neon-night`, `arctic-coast`, `tokyo-park`,
`desert-dunes`, `snowy-ridge`), and a comparison sheet of all ten variants is at
`preview/variants.png` (dark rows first, then light).

## Regenerate the wallpapers

```sh
python3 scripts/render-backgrounds.py
```

Requires Pillow and numpy. The script writes all ten `images/*.webp` files and
`preview/variants.png`; it reads each scene from `images/sources/` and never touches the themes.

## Activate

1. Install it (content-only, no approval):

   ```sh
   orca plugin install icodelifee/dither-glass --json
   ```

2. Open **Settings -> Appearance**.
3. Set **Dark theme** and **Light theme**. Orca follows the system appearance and swaps between
   the two slots, so pair a dark variant with a light one (for example Dither Glass — Violet in
   Dark and Dither Glass Light — Violet in Light) and the wallpaper changes with the appearance.
   Each variant shows its own scene; switching themes is how you switch scenery (Orca has no
   per-chat background picker).
4. To see the wallpaper, set terminal **Background Opacity** below 1 (for example 0.8), and on
   macOS choose a **Window material** (vibrancy) for the window chrome.

## How much wallpaper you see

- Themes paint their wallpaper at full strength (opacity 1.0). The agent chat canvas is clamped
  to at least 0.8 opacity, so about 20% of the image reaches the eye behind chat; the coarse
  dither is sized to stay visible at that contribution on both the dark and the light canvases.
  Message bubbles, code blocks, approval and question cards, the composer and menus stay opaque.
- Terminals show the wallpaper according to your Background Opacity setting.
- Sidebars, the code editor and pages stay opaque. A chat split beside terminals in one tab stays
  opaque.
- Orca never blurs the image; the wallpaper is static (no video).

## Notes

Published from `icodelifee/dither-glass` as a content-only plugin. Changing a theme JSON or an
image requires reinstalling or updating the plugin. The light themes were added in 0.5.0; the
five dark themes are unchanged.

Licensed under the MIT license; see `LICENSE`.
