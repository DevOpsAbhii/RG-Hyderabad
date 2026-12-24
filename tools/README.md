# RG Hyderabad Restaurant — Logo Build Tools

> **Note (2026-12-24):** The live logos in `public/images/` are now the
> **user-provided images** ("Glowing Hyderabad Restaurant Sign.png" and
> "Illuminated White and Orange RG Monogram.png"), cropped/copied into
> `rg-logo.png` / `rg-monogram.png` with the favicon rebuilt from the monogram.
> The scripts in this folder generate the older **vector** recreation — they
> now write to `tools/generated/` only and will NOT touch `public/`.

The scripts recreate the restaurant's signboard logo as vector assets.
All text is converted to SVG paths (no font files needed at runtime).

## Current live assets (in `public/images/`)

| File | Purpose |
|---|---|
| `rg-logo.png` | Signboard lockup (cropped from the provided sign image). Used in nav + footer + OG image. |
| `rg-monogram.png` | Interlocked RG monogram (transparent, from the provided monogram image). Used in hero. |
| `rg-favicon.png` | Monogram on dark rounded badge. |
| `public/favicon.ico` (16/32/48), `public/favicon.png` (512) | Generated from the badge. |

## Brand

- Orange-red: `#F4552E`, white lettering, dark wood/brown surfaces
- Signboard style: glowing white R + orange G monogram, orange "Hyderabad",
  Arabic حيدرآباد + RESTAURANT

## Regenerate (writes to tools/generated/, not public/)

```bash
python3 -m venv /tmp/rgvenv && /tmp/rgvenv/bin/pip install fonttools uharfbuzz skia-pathops pillow
/tmp/rgvenv/bin/python tools/build_logo.py   # writes rg-logo.svg + rg-monogram.svg
/tmp/rgvenv/bin/python tools/make_pngs.py    # writes PNGs + favicon.ico (needs node + @resvg/resvg-js)
```

`svg2png.js` requires `npm i @resvg/resvg-js`.

Fonts in `tools/fonts/` are OFL-licensed (Google Fonts): Lilita One, Oswald,
Cairo.
