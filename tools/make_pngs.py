"""Generate PNG deliverables + favicon from the SVGs."""
import re, subprocess, sys
from PIL import Image

IMG = "/home/abhishek/RG-Hyderabad/tools/generated"
OUT = "/tmp/rg-brand/out"

# read monogram svg paths + viewBox
mono_svg = open(f"{IMG}/rg-monogram.svg").read()
paths = re.findall(r'<path d="([^"]+)"', mono_svg)
vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', mono_svg).group(1).split()]
gx, gy, gw, gh = vb
print("monogram viewBox:", vb, "paths:", len(paths))

ORANGE, WHITE, BADGE = "#F4552E", "#FFFFFF", "#221006"
# favicon: dark rounded badge + monogram at ~72%
F = 512
inset = 0.16
avail = F * (1 - 2 * inset)
s = avail / max(gw, gh)
tx = (F - gw * s) / 2 - gx * s
ty = (F - gh * s) / 2 - gy * s
favicon_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {F} {F}">
  <rect width="{F}" height="{F}" rx="100" fill="{BADGE}"/>
  <g transform="translate({tx:.1f},{ty:.1f}) scale({s:.4f})">
    <path d="{paths[0]}" fill="{ORANGE}"/>
    <path d="{paths[1]}" fill="{WHITE}"/>
  </g>
</svg>'''
open(f"{IMG}/rg-favicon.svg", "w").write(favicon_svg)
print("wrote rg-favicon.svg")

# render PNGs
jobs = [
    (f"{IMG}/rg-logo.svg", f"{IMG}/rg-logo.png", 2200),
    (f"{IMG}/rg-monogram.svg", f"{IMG}/rg-monogram.png", 1024),
    (f"{IMG}/rg-favicon.svg", f"{IMG}/rg-favicon.png", 512),
    (f"{IMG}/rg-favicon.svg", "/tmp/rg-brand/out/favicon_48.png", 48),
]
for src, dst, width in jobs:
    subprocess.run(["node", "/tmp/rg-brand/svg2png.js", src, dst, str(width)], check=True)

# favicon.ico with multiple sizes from 512 png
img = Image.open(f"{IMG}/rg-favicon.png")
img.save("/home/abhishek/RG-Hyderabad/tools/generated/favicon.ico",
         format="ICO", sizes=[(16, 16), (32, 32), (48, 48)])
print("wrote public/favicon.ico")

# also a root favicon.png (512) for manifest/apple-touch convenience
img.save("/home/abhishek/RG-Hyderabad/tools/generated/favicon.png", format="PNG")
print("wrote public/favicon.png")
