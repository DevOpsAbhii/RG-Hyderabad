"""Build RG Hyderabad logo — full signboard lockup + monogram + favicon.
Fonts: monogram R/G -> Fredoka w700; wordmark -> Lilita One;
RESTAURANT -> Fjalla One; Arabic -> Cairo XBold (harfbuzz shaping).
All text converted to vector paths; transparent background.
Unit system: cap height = 200, shared baseline y = 200.
"""
import sys
sys.path.insert(0, "/tmp/rg-brand")
from typolib import FontKit
import uharfbuzz as hb
import pathops
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONTS = "/tmp/rg-brand/fonts"
OUT = "/home/abhishek/RG-Hyderabad/tools/generated"

ORANGE = "#F4552E"
WHITE = "#FFFFFF"

F_MONO = f"{FONTS}/Fredoka-Bold.ttf"   # wght 700 wdth 100
F_WORD = f"{FONTS}/LilitaOne.ttf"
F_REST = f"{FONTS}/Oswald-Bold.ttf"
F_AR = f"{FONTS}/Cairo-XBold.ttf"

# geometry (cap = 200)
R_BASE = 200
G_BASE = 192          # G raised ~8u (visual apex above R top on sign)
G_X = 85              # G left edge offset from R left (photo 20px/47cap)
GAP = 10              # interlock gap
WM_GAP = 55           # gap G right -> H left (photo 13px)
WM_HSCALE = 0.86
WM_TRACK = -4
UL_TOP = 251          # 51u below baseline (photo 12px/47cap)
UL_H = 51
UL_LEFT = -42         # underline starts 42u left of R (photo 10px)
AR_TOP = -13          # arabic madda top (photo 594 -> -50px/47cap)
AR_H = 175            # arabic total height (photo 594-635 = 42px)
AR_HSCALE = 1.22
AR_GAP = 71           # wordmark end -> arabic left
REST_CAP = 104        # (photo 638-662 = 24px)
REST_BASE = 277       # (photo bottom 662 -> 77u below baseline)
REST_GAP = 45         # wordmark end -> RESTAURANT left
REST_TRACK = 32       # letterspaced caps (photo w 220px at cap 24px)
PAD = 14


def p2d(path):
    pen = SVGPathPen(None)
    path.draw(pen)
    return pen.getCommands()


def draw_hb_glyph(fk_font, gid, sx, sy, tx, ty):
    """One harfbuzz glyph -> pathops.Path at scale (sx, sy), translate (tx,ty). SVG y-down."""
    p = pathops.Path()
    pen = p.getPen()
    fk_font.draw_glyph_with_pen(gid, TransformPen(pen, (sx, 0, 0, -sy, tx, ty)))
    p.simplify()
    return p


def shape_text(fk, text):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(fk.hb_font, buf, {"kern": True, "liga": True})
    return buf.glyph_infos, buf.glyph_positions


def text_path(fk, text, cap_target, x, y, hscale=1.0, tracking=0.0, ref="H"):
    """Shape text; scale so ref glyph height = cap_target; baseline at (x, y)."""
    # measure ref glyph height at scale 1
    infos, positions = shape_text(fk, "H")
    gid = infos[0].codepoint
    pref = draw_hb_glyph(fk.hb_font, gid, 1.0, 1.0, 0, 0)
    _, y0, _, y1 = pref.bounds
    refh = y1 - y0
    s = cap_target / refh
    p = pathops.Path()
    pen = p.getPen()
    xx = x
    infos, positions = shape_text(fk, text)
    for info, pos in zip(infos, positions):
        g = draw_hb_glyph(fk.hb_font, info.codepoint, s * hscale, s, xx + pos.x_offset * s, y - pos.y_offset * s)
        p.addPath(g)
        xx += pos.x_advance * s * hscale + tracking
    return p, xx - x


def glyph_left_aligned(fk, ch, cap_target, x, y):
    """Single glyph, LEFT EDGE at x, baseline y. Returns (path, width, scale)."""
    p0, _ = text_path(fk, ch, cap_target, 0, 0)
    x0, y0, x1, y1 = p0.bounds
    p, w = text_path(fk, ch, cap_target, x - x0, y)
    return p, (x1 - x0), p


def main():
    fk_mono = FontKit(F_MONO)
    fk_word = FontKit(F_WORD)
    fk_rest = FontKit(F_REST)
    fk_ar = FontKit(F_AR)

    # ---------- monogram ----------
    import math
    K = 0.5523
    def circle(cx, cy, rad):
        p = pathops.Path(); pen = p.getPen()
        k = rad * K
        pen.moveTo((cx + rad, cy))
        pen.curveTo((cx + rad, cy + k), (cx + k, cy + rad), (cx, cy + rad))
        pen.curveTo((cx - k, cy + rad), (cx - rad, cy + k), (cx - rad, cy))
        pen.curveTo((cx - rad, cy - k), (cx - k, cy - rad), (cx, cy - rad))
        pen.curveTo((cx + k, cy - rad), (cx + rad, cy - k), (cx + rad, cy))
        pen.closePath()
        p.simplify()
        return p

    # R: Lilita One glyph, cap-fit to 200, widened to sign width 170
    r, _ = text_path(fk_word, "R", 200, 0, R_BASE)
    rx0, ry0, rx1, ry1 = r.bounds
    r_hs = 170.0 / (rx1 - rx0)
    r, _ = text_path(fk_word, "R", 200, 0, R_BASE, hscale=r_hs)
    rx0, ry0, rx1, ry1 = r.bounds
    r.transform(1, 0, 0, 1, -rx0, 0)
    rx0, ry0, rx1, ry1 = r.bounds
    print(f"R: x[{rx0:.1f},{rx1:.1f}] y[{ry0:.1f},{ry1:.1f}] w={rx1-rx0:.1f}")

    # G: custom geometric C-ring + bar (matches signboard lettering)
    def wedge(cx, cy, rad, a1, a2, steps=32):
        p = pathops.Path(); pen = p.getPen()
        pen.moveTo((cx, cy))
        for i in range(steps + 1):
            a = math.radians(a1 + (a2 - a1) * i / steps)
            pen.lineTo((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        pen.closePath()
        p.simplify()
        return p

    GCY, RO, RI = 105.0, 98.0, 58.0   # ring center y, outer/inner radius
    # auto-position ring center x so the ring clears the R's counter (+ gap margin)
    counter = None
    for c in r.contours:
        if abs(c.area) < 0.4 * abs(r.area):
            counter = c
    counter_exp = pathops.Path(counter)
    counter_exp.stroke(2 * GAP + 2, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
    counter_exp.convertConicsToQuads()
    counter_exp = pathops.Path()
    pathops.union([c2 for c2 in r.contours if abs(c2.area) < 0.4 * abs(r.area)], counter_exp.getPen())
    # counter_exp now = filled counter; expand by stroke via union with stroked copy
    cst = pathops.Path(counter)
    cst.stroke(2 * GAP + 2, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
    cst.convertConicsToQuads()
    counter_exp = pathops.Path()
    pathops.union([counter, cst], counter_exp.getPen())

    def _ring_pair(cx):
        a = circle(cx, GCY, RO)
        h = circle(cx, GCY, RI)
        rg = pathops.Path()
        pathops.difference([a], [h], rg.getPen())
        return rg

    GCX = 177.0
    while GCX < 320:
        rg = _ring_pair(GCX)
        test = pathops.Path()
        pathops.intersection([rg], [counter_exp], test.getPen())
        if abs(test.area) < 1.0:
            break
        GCX += 2
    print(f"G ring cx auto -> {GCX}")
    BAR_H = 21.0                                  # bar half-height
    BAR_X0, BAR_X1 = GCX + 11, GCX + RO
    ann = circle(GCX, GCY, RO)
    hole = circle(GCX, GCY, RI)
    ring = pathops.Path()
    pathops.difference([ann], [hole], ring.getPen())
    wdg = wedge(GCX, GCY, RO + 10, -20, 20)
    ring2 = pathops.Path()
    pathops.difference([ring], [wdg], ring2.getPen())
    bar = pathops.Path(); bpen = bar.getPen()
    bpen.moveTo((BAR_X0, GCY - BAR_H)); bpen.lineTo((BAR_X1, GCY - BAR_H))
    bpen.lineTo((BAR_X1, GCY + BAR_H)); bpen.lineTo((BAR_X0, GCY + BAR_H)); bpen.closePath()
    bar.simplify()
    bar_x = pathops.Path(bar)
    bar_x.stroke(2 * GAP, pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN, 4)
    bar_x.convertConicsToQuads()
    g_clean = pathops.Path()
    pathops.difference([ring2], [bar_x], g_clean.getPen())
    g = pathops.Path()
    pathops.union([g_clean, bar], g.getPen())
    gx0, gy0, gx1, gy1 = g.bounds
    print(f"G: x[{gx0:.1f},{gx1:.1f}] y[{gy0:.1f},{gy1:.1f}]")

    r_ring = pathops.Path(r)
    r_ring.stroke(2 * GAP, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
    r_ring.convertConicsToQuads()
    g_cut = pathops.Path()
    pathops.difference([g], [r_ring], g_cut.getPen())
    print(f"G cut: {g.area:.0f} -> {g_cut.area:.0f}")
    mono_right = gx1

    # ---------- wordmark ----------
    wm_x = mono_right + WM_GAP
    wm, wm_adv = text_path(fk_word, "Hyderabad", 200, wm_x, R_BASE, hscale=WM_HSCALE, tracking=WM_TRACK)
    wx0, wy0, wx1, wy1 = wm.bounds
    print(f"wordmark: x[{wx0:.1f},{wx1:.1f}] y[{wy0:.1f},{wy1:.1f}] w={wx1-wx0:.1f}")
    wm_end = wx1

    # ---------- underline ----------
    ul_right = wm_end - 10
    ul_d = f"M{UL_LEFT:.1f} {UL_TOP:.1f}H{ul_right:.1f}V{UL_TOP + UL_H:.1f}H{UL_LEFT:.1f}Z"

    # ---------- arabic ----------
    buf = hb.Buffer()
    buf.add_str("حيدرآباد")
    buf.guess_segment_properties()
    hb.shape(fk_ar.hb_font, buf)
    # raw bounds at scale 1
    raw = pathops.Path()
    xx = 0.0
    upem = fk_ar.upem
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        gg = draw_hb_glyph(fk_ar.hb_font, info.codepoint, 1.0, 1.0, xx + pos.x_offset / upem, -pos.y_offset / upem)
        raw.addPath(gg)
        xx += pos.x_advance / upem
    ax0, ay0, ax1, ay1 = raw.bounds
    s_ar = AR_H / (ay1 - ay0)
    ar_left = wm_end + AR_GAP
    ar = pathops.Path()
    baseline_y = AR_TOP - ay0 * s_ar
    xx = ar_left - ax0 * s_ar * AR_HSCALE
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        gg = draw_hb_glyph(fk_ar.hb_font, info.codepoint, s_ar * AR_HSCALE, s_ar,
                           xx + pos.x_offset * s_ar * AR_HSCALE, baseline_y - pos.y_offset * s_ar)
        ar.addPath(gg)
        xx += pos.x_advance * s_ar * AR_HSCALE
    ax0b, ay0b, ax1b, ay1b = ar.bounds
    print(f"arabic: x[{ax0b:.1f},{ax1b:.1f}] y[{ay0b:.1f},{ay1b:.1f}] w={ax1b-ax0b:.1f}")

    # ---------- RESTAURANT ----------
    rest_left = wm_end + REST_GAP
    rest, _ = text_path(fk_rest, "RESTAURANT", REST_CAP, rest_left, REST_BASE, ref="R", tracking=REST_TRACK)
    bx0, by0, bx1, by1 = rest.bounds
    print(f"RESTAURANT: x[{bx0:.1f},{bx1:.1f}] y[{by0:.1f},{by1:.1f}] w={bx1-bx0:.1f}")

    # ---------- assemble full lockup ----------
    xs = [rx0, mono_right, wx0, wx1, UL_LEFT, ul_right, ax0b, ax1b, bx0, bx1]
    ys = [ry0, gy0, wy1, UL_TOP + UL_H, ay0b, ay1b, by0, by1]
    minx, maxx = min(xs), max(xs)
    miny, maxy = min(ys), max(ys)
    vb = (minx - PAD, miny - PAD, maxx - minx + 2 * PAD, maxy - miny + 2 * PAD)
    print(f"canvas: x[{minx:.0f},{maxx:.0f}] y[{miny:.0f},{maxy:.0f}] ratio={(maxx-minx)/(maxy-miny):.2f}")

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]:.1f} {vb[1]:.1f} {vb[2]:.1f} {vb[3]:.1f}" role="img" aria-label="RG Hyderabad Restaurant">
  <title>RG Hyderabad Restaurant</title>
  <path d="{p2d(g_cut)}" fill="{ORANGE}"/>
  <path d="{p2d(r)}" fill="{WHITE}"/>
  <path d="{p2d(wm)}" fill="{ORANGE}"/>
  <path d="{ul_d}" fill="{ORANGE}"/>
  <path d="{p2d(ar)}" fill="{ORANGE}"/>
  <path d="{p2d(rest)}" fill="{WHITE}"/>
</svg>'''
    open(f"{OUT}/rg-logo.svg", "w").write(svg)
    print("wrote rg-logo.svg", len(svg), "bytes")

    # ---------- monogram ----------
    mx0, my0 = rx0, gy0
    mx1, my1 = mono_right, ry1
    side = max(mx1 - mx0, my1 - my0) + 2 * PAD
    cx, cy = (mx0 + mx1) / 2, (my0 + my1) / 2
    msvg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{cx - side / 2:.1f} {cy - side / 2:.1f} {side:.1f} {side:.1f}" role="img" aria-label="RG">
  <title>RG</title>
  <path d="{p2d(g_cut)}" fill="{ORANGE}"/>
  <path d="{p2d(r)}" fill="{WHITE}"/>
</svg>'''
    open(f"{OUT}/rg-monogram.svg", "w").write(msvg)
    print("wrote rg-monogram.svg")


if __name__ == "__main__":
    main()
