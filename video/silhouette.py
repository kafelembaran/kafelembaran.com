"""Teaser silhouettes: solid black figures on a dark backlit panel. menace=True adds glowing\neye slits and a red backlight; use it only for people convicted in court.

The figures are generic (not a likeness of anyone). What changes between people is the
pose and prop, taken from their role in the story: "suit", "book" (teacher),
"phone" (trader), "briefcase" (banker). Returns a PIL RGBA image of the whole panel.
"""
import math
import cairocffi as cairo
from PIL import Image

PW, PH = 520, 600            # panel size
INK = (0.02, 0.02, 0.025)


def _head(c, cx, top):
    c.move_to(cx, top)
    c.curve_to(cx + 56, top, cx + 76, top + 40, cx + 72, top + 88)
    c.curve_to(cx + 82, top + 92, cx + 84, top + 114, cx + 74, top + 128)
    c.curve_to(cx + 68, top + 156, cx + 56, top + 182, cx + 36, top + 198)
    c.curve_to(cx + 22, top + 210, cx + 10, top + 214, cx, top + 214)
    c.curve_to(cx - 10, top + 214, cx - 22, top + 210, cx - 36, top + 198)
    c.curve_to(cx - 56, top + 182, cx - 68, top + 156, cx - 74, top + 128)
    c.curve_to(cx - 84, top + 114, cx - 82, top + 92, cx - 72, top + 88)
    c.curve_to(cx - 76, top + 40, cx - 56, top, cx, top)
    c.close_path()


def _hair(c, cx, top):
    # a slightly ragged hair line so the outline is not a perfect egg
    c.move_to(cx - 74, top + 80)
    c.curve_to(cx - 86, top + 30, cx - 40, top - 14, cx + 6, top - 10)
    c.curve_to(cx + 30, top - 22, cx + 46, top - 6, cx + 52, top - 4)
    c.curve_to(cx + 84, top + 10, cx + 90, top + 50, cx + 76, top + 84)
    c.line_to(cx, top + 40); c.close_path()


def _torso(c, cx, y, half):
    c.move_to(cx - 30, y - 20)
    c.curve_to(cx - 40, y + 6, cx - half + 40, y + 10, cx - half + 8, y + 34)   # left shoulder
    c.curve_to(cx - half - 12, y + 60, cx - half - 6, y + 200, cx - half + 10, PH)
    c.line_to(cx + half - 10, PH)
    c.curve_to(cx + half + 6, y + 200, cx + half + 12, y + 60, cx + half - 8, y + 34)
    c.curve_to(cx + half - 40, y + 10, cx + 40, y + 6, cx + 30, y - 20)
    c.close_path()


def _stroke_arm(c, pts, w=46):
    c.move_to(*pts[0])
    if len(pts) == 3: c.curve_to(pts[1][0], pts[1][1], pts[1][0], pts[1][1], pts[2][0], pts[2][1])
    else: c.line_to(*pts[1])
    c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()


def _arm_phone(c, cx, y, half):
    # right arm bent up, old handset held at the ear
    _stroke_arm(c, [(cx + half - 30, y + 60), (cx + half + 50, y - 10), (cx + 92, y - 128)])
    c.save(); c.translate(cx + 92, y - 150); c.rotate(-0.35)
    c.rectangle(-15, -62, 30, 124); c.fill()
    c.rectangle(-26, -70, 52, 24); c.fill(); c.rectangle(-26, 46, 52, 24); c.fill()
    c.restore()


def _book(c, cx, y, half):
    # a book held up in front of the chest, its top corner standing out past the shoulder
    c.save(); c.translate(cx - half + 10, y + 150); c.rotate(-0.28)
    c.rectangle(-70, -95, 110, 150); c.fill(); c.restore()


def _briefcase(c, cx, y, half):
    hx, hy = cx + half + 4, PH - 170
    _stroke_arm(c, [(cx + half - 20, y + 60), (cx + half + 42, y + 170), (hx, hy - 6)], w=42)
    c.rectangle(hx - 68, hy + 10, 136, 100); c.fill()                         # case
    c.set_line_width(12); c.rectangle(hx - 24, hy - 12, 48, 22); c.stroke()  # handle


def _panel(c, menace):
    # dark backlit panel: a dim glow behind the head fading to near black
    g = cairo.RadialGradient(PW / 2, PH * 0.30, 10, PW / 2, PH * 0.40, PW * 0.72)
    if menace:
        g.add_color_stop_rgb(0, 0.46, 0.16, 0.12); g.add_color_stop_rgb(0.45, 0.20, 0.07, 0.06)
    else:
        g.add_color_stop_rgb(0, 0.42, 0.40, 0.37); g.add_color_stop_rgb(0.45, 0.18, 0.17, 0.16)
    g.add_color_stop_rgb(1, 0.03, 0.03, 0.03)
    c.rectangle(0, 0, PW, PH); c.set_source(g); c.fill()
    c.save(); c.translate(PW / 2, PH * 0.30)                    # faint backlight rays
    for k in range(40):
        a = k * 2 * math.pi / 40
        c.move_to(0, 0)
        c.line_to(math.cos(a + 0.02) * 560, math.sin(a + 0.02) * 560)
        c.line_to(math.cos(a - 0.02) * 560, math.sin(a - 0.02) * 560); c.close_path()
    c.set_source_rgba(1, 0.9, 0.8, 0.025); c.fill(); c.restore()


def _eyes(c, cx, y):
    # narrow slanted slits (inner corners low), with a soft glow
    for sx in (-1, 1):
        ex = cx + sx * 31
        g = cairo.RadialGradient(ex, y, 2, ex, y, 26)
        g.add_color_stop_rgba(0, 1.0, 0.80, 0.62, 0.40); g.add_color_stop_rgba(1, 1.0, 0.5, 0.3, 0)
        c.arc(ex, y, 26, 0, 2 * math.pi); c.set_source(g); c.fill()
        c.save(); c.translate(ex, y); c.scale(-sx, 1); c.rotate(0.30)
        c.move_to(-22, -1); c.line_to(20, -3); c.curve_to(10, 5, -8, 6, -22, -1); c.close_path()
        c.restore(); c.set_source_rgb(1.0, 0.95, 0.86); c.fill()


def draw(pose="suit", menace=False):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, PW, PH)
    c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    _panel(c, menace)
    cx, top = PW / 2, 92
    neck_y = top + 236
    half = 150
    c.set_source_rgb(*INK)
    _hair(c, cx, top); c.fill()
    _head(c, cx, top); c.fill()
    c.rectangle(cx - 34, top + 180, 68, 70); c.fill()             # neck
    _torso(c, cx, neck_y, half); c.fill()
    if pose == "phone": _arm_phone(c, cx, neck_y, half)
    elif pose == "book": _book(c, cx, neck_y, half)
    elif pose == "briefcase": _briefcase(c, cx, neck_y, half)
    # floor shadow: the lower body sinks into the dark
    g = cairo.LinearGradient(0, PH - 220, 0, PH)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.9)
    c.rectangle(0, PH - 220, PW, 220); c.set_source(g); c.fill()
    if menace: _eyes(c, cx, top + 124)
    c.rectangle(3, 3, PW - 6, PH - 6); c.set_line_width(4); c.set_source_rgb(0.30, 0.28, 0.25); c.stroke()
    buf = bytes(surf.get_data())
    return Image.frombuffer("RGBA", (PW, PH), buf, "raw", "BGRA", 0, 1).copy()


if __name__ == "__main__":
    row = Image.new("RGB", (PW * 4 + 60, PH + 40), (10, 10, 10))
    for i, (p, m) in enumerate((("suit", True), ("book", False), ("phone", False), ("briefcase", True))):
        row.paste(draw(p, m).convert("RGB"), (20 + i * (PW + 7), 20))
    row.save("/tmp/silhouettes.png")
