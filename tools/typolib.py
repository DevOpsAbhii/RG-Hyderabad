"""Shared helpers: font text -> SVG path, glyph path extraction, boolean ops."""
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.misc.transform import Transform
from fontTools.pens.recordingPen import RecordingPen
import pathops
import json


class FontKit:
    def __init__(self, font_path):
        self.font_path = font_path
        blob = hb.Blob.from_file_path(font_path)
        face = hb.Face(blob)
        self.hb_font = hb.Font(face)
        self.upem = face.upem
        self.tt = TTFont(font_path)
        self.glyph_set = self.tt.getGlyphSet()
        self.glyph_order = self.tt.getGlyphOrder()

    def shape(self, text, features=None):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb_font, buf, features or {"kern": True, "liga": True})
        return buf.glyph_infos, buf.glyph_positions

    def text_path(self, text, size, x=0.0, y=0.0, tracking=0.0):
        """Shape text and return (svg_path_d, advance_width). Baseline at (x, y) in SVG coords."""
        scale = size / self.upem
        infos, positions = self.shape(text)
        dx = x
        parts = []
        for info, pos in zip(infos, positions):
            gname = self.glyph_order[info.codepoint]
            pen = SVGPathPen(self.glyph_set)
            t = Transform(scale, 0, 0, -scale,
                          dx + pos.x_offset * scale,
                          y - pos.y_offset * scale)
            tpen = TransformPen(pen, t)
            self.glyph_set[gname].draw(tpen)
            d = pen.getCommands()
            if d:
                parts.append(d)
            dx += pos.x_advance * scale + tracking
        return " ".join(parts), dx - x

    def glyph_path(self, ch, size, x=0.0, y=0.0, hscale=1.0):
        """Path for a single glyph with its own horizontal scale, baseline at (x,y)."""
        scale = size / self.upem
        infos, positions = self.shape(ch)
        info = infos[0]
        gname = self.glyph_order[info.codepoint]
        pen = SVGPathPen(self.glyph_set)
        t = Transform(scale * hscale, 0, 0, -scale, x, y)
        tpen = TransformPen(pen, t)
        self.glyph_set[gname].draw(tpen)
        advance = self.glyph_set[gname].width * scale * hscale
        return pen.getCommands(), advance

    def metrics(self):
        cap = None
        try:
            os2 = self.tt["OS/2"]
            cap = os2.sCapHeight
        except Exception:
            pass
        return {"upem": self.upem, "cap": cap}


def recording_to_skia(recording_pen):
    """Convert recorded fontTools pen ops into skia pathops.Path."""
    path = pathops.Path()
    for op, args in recording_pen.value:
        if op == "moveTo":
            path.moveTo(*args[0])
        elif op == "lineTo":
            path.lineTo(*args[0])
        elif op == "qCurveTo":
            # fontTools qCurveTo may carry multiple control points + end point
            pts = list(args)
            # TrueType implied on-curve midpoints: expand manually
            expand = []
            prev = None
            for p in pts[:-1]:
                if prev is not None:
                    mid = ((prev[0] + p[0]) / 2.0, (prev[1] + p[1]) / 2.0)
                    expand.append(mid)
                    expand.append(p)
                else:
                    expand.append(p)
                prev = p
            path.moveTo(*pts[0]) if False else None
            # handled below
            raise RuntimeError("use glyph drawing via pathops-friendly pen instead")
        elif op == "curveTo":
            path.cubicTo(*args[0])
        elif op == "closePath":
            path.close()
        else:
            raise RuntimeError(f"unhandled op {op}")
    return path
