"""Realistic suit silhouettes (anonymous figures, not likenesses), 10 design options.

Figure styles: "stand" (three-quarter, hands in pockets), "bust" (front, chest up),
"profile" (side view). Backgrounds: studio, red, spot, blinds, file, city.
    python3 video/silhouette2.py      -> /tmp/silhouette_designs.png (numbered 1-10)
"""
import math, random
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

S = 600
INK = (0.015, 0.015, 0.02)


# ------------------------------------------------------------------ backgrounds
def bg_studio(c):
    g = cairo.RadialGradient(S * 0.35, S * 0.38, 20, S * 0.45, S * 0.45, S * 0.85)
    g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(0.6, 0.86, 0.86, 0.86); g.add_color_stop_rgb(1, 0.62, 0.62, 0.62)
    c.rectangle(0, 0, S, S); c.set_source(g); c.fill()
    g = cairo.LinearGradient(0, S * 0.72, 0, S)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(0.5, 0, 0, 0, 0.55); g.add_color_stop_rgba(1, 0, 0, 0, 0.95)
    c.rectangle(0, S * 0.72, S, S * 0.28); c.set_source(g); c.fill()
    c.set_line_width(1.2); c.set_source_rgba(0, 0, 0, 0.18)           # diagonal hatch at the bottom
    for k in range(-S, S, 9):
        c.move_to(k, S); c.line_to(k + 160, S - 160)
    c.stroke()


def bg_red(c):
    g = cairo.RadialGradient(S * 0.55, S * 0.25, 10, S * 0.55, S * 0.35, S * 0.8)
    g.add_color_stop_rgb(0, 0.55, 0.12, 0.08); g.add_color_stop_rgb(0.5, 0.20, 0.04, 0.03); g.add_color_stop_rgb(1, 0.02, 0.01, 0.01)
    c.rectangle(0, 0, S, S); c.set_source(g); c.fill()


def bg_spot(c):
    c.rectangle(0, 0, S, S); c.set_source_rgb(0.02, 0.02, 0.02); c.fill()
    c.move_to(S * 0.50, -10); c.line_to(S * 0.62, -10); c.line_to(S * 0.95, S); c.line_to(S * 0.15, S); c.close_path()
    g = cairo.LinearGradient(0, 0, 0, S); g.add_color_stop_rgba(0, 1, 0.97, 0.9, 0.55); g.add_color_stop_rgba(1, 1, 0.97, 0.9, 0.10)
    c.set_source(g); c.fill()
    c.save(); c.translate(S * 0.55, S * 0.93); c.scale(1, 0.18); c.arc(0, 0, 210, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(1, 0.97, 0.9, 0.25); c.fill()


def bg_blinds(c):
    g = cairo.LinearGradient(0, 0, S, S); g.add_color_stop_rgb(0, 0.92, 0.90, 0.85); g.add_color_stop_rgb(1, 0.55, 0.53, 0.50)
    c.rectangle(0, 0, S, S); c.set_source(g); c.fill()
    c.save(); c.translate(S / 2, S / 2); c.rotate(-0.18)
    for y in range(-S, S, 34):
        c.rectangle(-S, y, 2 * S, 15)
    c.set_source_rgba(0, 0, 0, 0.35); c.fill(); c.restore()


def bg_file(c):
    c.rectangle(0, 0, S, S); c.set_source_rgb(0.86, 0.82, 0.72); c.fill()          # manila paper
    rnd = random.Random(4)
    for _ in range(900):
        x, y = rnd.random() * S, rnd.random() * S
        c.rectangle(x, y, 1.4, 1.4); c.set_source_rgba(0.3, 0.25, 0.15, rnd.random() * 0.25); c.fill()
    c.set_source_rgba(0.35, 0.30, 0.20, 0.35); c.set_line_width(1)
    for y in range(70, S, 26):
        c.move_to(30, y); c.line_to(S * 0.42, y); c.stroke()                       # typed lines
    c.save(); c.translate(S * 0.20, S * 0.80); c.rotate(-0.25)                    # stamp
    c.rectangle(-95, -30, 190, 60); c.set_line_width(5); c.set_source_rgba(0.65, 0.10, 0.08, 0.75); c.stroke()
    c.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(30)
    c.move_to(-82, 11); c.show_text("FAIL ARKIB"); c.restore()


def bg_city(c):
    g = cairo.LinearGradient(0, 0, 0, S); g.add_color_stop_rgb(0, 0.05, 0.07, 0.12); g.add_color_stop_rgb(1, 0.22, 0.20, 0.24)
    c.rectangle(0, 0, S, S); c.set_source(g); c.fill()
    rnd = random.Random(9); x = 0
    while x < S:                                                                   # skyline seen through a window
        w = rnd.randint(30, 70); h = rnd.randint(120, 330)
        c.rectangle(x, S - h, w - 4, h); c.set_source_rgb(0.08, 0.09, 0.12); c.fill()
        for wy in range(int(S - h + 10), S, 14):
            for wx in range(x + 5, x + w - 10, 10):
                if rnd.random() < 0.3:
                    c.rectangle(wx, wy, 4, 6); c.set_source_rgba(1, 0.85, 0.5, 0.6); c.fill()
        x += w
    c.set_source_rgba(0, 0, 0, 0.9); c.set_line_width(14)                          # window frame
    c.move_to(S * 0.5, 0); c.line_to(S * 0.5, S); c.move_to(0, S * 0.45); c.line_to(S, S * 0.45); c.stroke()


BG = {"studio": bg_studio, "red": bg_red, "spot": bg_spot, "blinds": bg_blinds, "file": bg_file, "city": bg_city}


# ------------------------------------------------------------------ figures
def eyes(c, pts, kind):
    for (ex, ey, sgn) in pts:
        if kind == "red":
            g = cairo.RadialGradient(ex, ey, 1, ex, ey, 30); g.add_color_stop_rgba(0, 1, 0.12, 0.06, 0.95); g.add_color_stop_rgba(0.4, 0.9, 0.05, 0.02, 0.45); g.add_color_stop_rgba(1, 1, 0, 0, 0)
            c.arc(ex, ey, 30, 0, 2 * math.pi); c.set_source(g); c.fill(); col = (1, 0.18, 0.10)
        else:
            g = cairo.RadialGradient(ex, ey, 1, ex, ey, 16); g.add_color_stop_rgba(0, 1, 1, 1, 0.45); g.add_color_stop_rgba(1, 1, 1, 1, 0)
            c.arc(ex, ey, 16, 0, 2 * math.pi); c.set_source(g); c.fill(); col = (1, 1, 0.97)
        c.save(); c.translate(ex, ey); c.scale(sgn, 1); c.rotate(0.28)
        c.move_to(-12, -1); c.line_to(11, -2); c.curve_to(5, 3, -4, 3.5, -12, -1); c.close_path(); c.restore()
        c.set_source_rgb(*col); c.fill()
        if kind == "red":                                   # white-hot core
            c.save(); c.translate(ex, ey); c.scale(sgn, 1); c.rotate(0.28)
            c.move_to(-6, -0.8); c.line_to(6, -1.3); c.curve_to(3, 1.2, -2, 1.4, -6, -0.8); c.close_path(); c.restore()
            c.set_source_rgb(1, 0.85, 0.75); c.fill()


def fig_stand(c, tie=(0.85, 0.12, 0.10), hat=False, eye="white", rim=None):
    """Three-quarter standing figure, hands in pockets (like a studio stock silhouette)."""
    c.set_source_rgb(*INK)
    # head
    c.move_to(352, 58); c.curve_to(392, 58, 410, 92, 404, 130)
    c.curve_to(402, 150, 396, 168, 384, 180); c.curve_to(372, 192, 358, 194, 346, 190)
    c.curve_to(336, 186, 328, 176, 324, 166); c.curve_to(312, 166, 304, 150, 308, 136)
    c.curve_to(300, 96, 318, 58, 352, 58); c.close_path(); c.fill()
    c.move_to(318, 92); c.curve_to(316, 54, 360, 38, 388, 56); c.curve_to(404, 66, 410, 84, 404, 100); c.line_to(340, 80); c.close_path(); c.fill()  # hair
    # neck + body (one outline): shoulders, arms down, hands in pockets, jacket, legs
    c.move_to(336, 176); c.line_to(334, 206)
    c.curve_to(300, 214, 262, 222, 244, 248)             # left shoulder
    c.curve_to(230, 270, 226, 330, 228, 380)             # left upper arm
    c.curve_to(230, 430, 236, 470, 250, 500)             # left forearm to pocket
    c.line_to(262, 600); c.line_to(452, 600)
    c.curve_to(458, 540, 470, 500, 468, 470)             # right hip / pocket
    c.curve_to(472, 420, 470, 340, 462, 290)             # right arm
    c.curve_to(456, 250, 448, 226, 420, 214)             # right shoulder
    c.curve_to(400, 206, 384, 200, 378, 182); c.close_path(); c.fill()
    if hat:
        c.save(); c.translate(356, 74); c.rotate(-0.06)
        c.save(); c.scale(1, 0.22); c.arc(0, 0, 92, 0, 2 * math.pi); c.restore(); c.fill()          # brim
        c.move_to(-52, 0); c.curve_to(-54, -40, -40, -62, 0, -60); c.curve_to(40, -62, 54, -40, 52, 0); c.close_path(); c.fill()
        c.restore()
    # shirt V, tie, lapels with stitching, pocket square, buttons
    c.move_to(340, 206); c.line_to(376, 196); c.line_to(372, 300); c.close_path(); c.set_source_rgb(0.97, 0.97, 0.97); c.fill()
    if tie:
        c.move_to(352, 212); c.line_to(366, 208); c.line_to(368, 222); c.line_to(356, 224); c.close_path()
        c.move_to(356, 224); c.line_to(368, 222); c.line_to(378, 300); c.line_to(368, 318); c.line_to(358, 302); c.close_path()
        c.set_source_rgb(*tie); c.fill()
    c.set_source_rgb(*INK)
    c.move_to(372, 300); c.line_to(392, 214); c.line_to(400, 250); c.close_path(); c.fill()       # right lapel over shirt
    c.set_dash([3, 4]); c.set_line_width(1.4); c.set_source_rgba(0.75, 0.75, 0.75, 0.8)
    c.move_to(338, 212); c.curve_to(318, 250, 322, 300, 360, 352); c.stroke()                      # left lapel stitch
    c.move_to(392, 214); c.line_to(400, 250); c.line_to(376, 330); c.stroke()                      # right lapel stitch
    c.move_to(244, 250); c.curve_to(262, 320, 266, 420, 256, 495); c.stroke()                      # arm seam
    c.move_to(458, 292); c.curve_to(440, 360, 438, 430, 446, 480); c.stroke()
    c.set_dash([])
    c.move_to(410, 266); c.line_to(436, 262); c.line_to(428, 254); c.close_path(); c.set_source_rgb(0.95, 0.95, 0.95); c.fill()  # pocket square
    for by in (372, 412):
        c.arc(362, by, 3.2, 0, 2 * math.pi); c.set_source_rgba(0.6, 0.6, 0.6, 0.9); c.fill()
    if rim:                                                                         # coloured rim light on the far edge
        c.set_line_width(3); c.set_source_rgba(*rim, 0.8)
        c.move_to(404, 100); c.curve_to(410, 130, 402, 160, 384, 180); c.move_to(420, 214); c.curve_to(448, 226, 456, 250, 462, 290)
        c.curve_to(470, 340, 472, 420, 468, 470); c.stroke()
    if eye: eyes(c, [(338, 128, -1), (372, 126, 1)], eye)


def fig_bust(c, tie=(0.85, 0.12, 0.10), eye="white"):
    """Front-facing, chest up."""
    cx = S / 2
    c.set_source_rgb(*INK)
    c.move_to(cx, 80); c.curve_to(cx + 62, 80, cx + 84, 126, cx + 80, 180)
    c.curve_to(cx + 92, 186, cx + 92, 214, cx + 80, 226); c.curve_to(cx + 72, 262, cx + 50, 290, cx, 292)
    c.curve_to(cx - 50, 290, cx - 72, 262, cx - 80, 226); c.curve_to(cx - 92, 214, cx - 92, 186, cx - 80, 180)
    c.curve_to(cx - 84, 126, cx - 62, 80, cx, 80); c.close_path(); c.fill()
    c.move_to(cx - 84, 160); c.curve_to(cx - 96, 92, cx - 40, 56, cx + 10, 62); c.curve_to(cx + 70, 60, cx + 100, 110, cx + 84, 160); c.line_to(cx, 120); c.close_path(); c.fill()
    c.move_to(cx - 40, 270); c.line_to(cx - 44, 330)
    c.curve_to(cx - 120, 344, cx - 200, 360, cx - 230, 420); c.curve_to(cx - 250, 470, cx - 252, 560, cx - 250, S)
    c.line_to(cx + 250, S); c.curve_to(cx + 252, 560, cx + 250, 470, cx + 230, 420)
    c.curve_to(cx + 200, 360, cx + 120, 344, cx + 44, 330); c.line_to(cx + 40, 270); c.close_path(); c.fill()
    c.move_to(cx - 44, 334); c.line_to(cx + 44, 334); c.line_to(cx, 470); c.close_path(); c.set_source_rgb(0.97, 0.97, 0.97); c.fill()
    if tie:
        c.move_to(cx - 12, 340); c.line_to(cx + 12, 340); c.line_to(cx + 9, 358); c.line_to(cx - 9, 358); c.close_path()
        c.move_to(cx - 9, 358); c.line_to(cx + 9, 358); c.line_to(cx + 18, 460); c.line_to(cx, 480); c.line_to(cx - 18, 460); c.close_path()
        c.set_source_rgb(*tie); c.fill()
    c.set_source_rgb(*INK)
    for sx in (-1, 1):
        c.move_to(cx + sx * 46, 332); c.line_to(cx + sx * 80, 420); c.line_to(cx + sx * 60, 440); c.line_to(cx + sx * 6, 560); c.line_to(cx + sx * 30, 560); c.close_path(); c.fill()
    c.set_dash([3, 4]); c.set_line_width(1.4); c.set_source_rgba(0.75, 0.75, 0.75, 0.8)
    for sx in (-1, 1):
        c.move_to(cx + sx * 48, 336); c.line_to(cx + sx * 82, 420); c.line_to(cx + sx * 62, 442); c.line_to(cx + sx * 10, 560); c.stroke()
    c.set_dash([])
    c.move_to(cx + 120, 430); c.line_to(cx + 158, 424); c.line_to(cx + 146, 412); c.close_path(); c.set_source_rgb(0.95, 0.95, 0.95); c.fill()
    if eye: eyes(c, [(cx - 32, 196, -1), (cx + 32, 196, 1)], eye)


def fig_profile(c, tie=(0.85, 0.12, 0.10), eye="white"):
    """Side view facing right, head and shoulders."""
    c.set_source_rgb(*INK)
    c.move_to(250, 110); c.curve_to(270, 70, 340, 60, 370, 92)       # skull
    c.curve_to(392, 112, 396, 140, 392, 162)                            # forehead
    c.curve_to(396, 172, 412, 192, 418, 204); c.curve_to(420, 210, 412, 214, 402, 214)   # nose
    c.curve_to(404, 222, 406, 228, 400, 232); c.curve_to(404, 238, 404, 246, 396, 250)  # lips
    c.curve_to(398, 262, 392, 276, 376, 280); c.curve_to(358, 284, 340, 286, 330, 296)  # chin, jaw
    c.line_to(334, 340)                                                  # throat
    c.curve_to(400, 360, 440, 380, 460, 430); c.curve_to(476, 480, 478, 560, 476, S)  # chest
    c.line_to(120, S); c.curve_to(118, 520, 130, 440, 170, 400)         # back
    c.curve_to(200, 372, 228, 356, 236, 330); c.curve_to(226, 290, 224, 250, 232, 210)  # nape
    c.curve_to(224, 170, 232, 134, 250, 110); c.close_path(); c.fill()
    c.move_to(336, 338); c.line_to(372, 350); c.line_to(350, 420); c.close_path(); c.set_source_rgb(0.95, 0.95, 0.95); c.fill()  # collar
    if tie:
        c.move_to(352, 352); c.line_to(368, 354); c.line_to(366, 470); c.line_to(356, 480); c.close_path(); c.set_source_rgb(*tie); c.fill()
    c.set_dash([3, 4]); c.set_line_width(1.4); c.set_source_rgba(0.75, 0.75, 0.75, 0.8)
    c.move_to(340, 344); c.curve_to(330, 400, 330, 470, 350, S); c.stroke(); c.set_dash([])
    if eye: eyes(c, [(368, 168, 1)], eye)


DESIGNS = [
    ("1  Studio, berdiri", "studio", lambda c: fig_stand(c)),
    ("2  Studio, mata merah", "studio", lambda c: fig_stand(c, eye="red")),
    ("3  Latar merah", "red", lambda c: fig_stand(c, rim=(1, 0.35, 0.25))),
    ("4  Lampu sorot", "spot", lambda c: fig_stand(c, tie=(0.08, 0.08, 0.08), rim=(1, 0.95, 0.85))),
    ("5  Noir, topi", "blinds", lambda c: fig_stand(c, tie=(0.08, 0.08, 0.08), hat=True)),
    ("6  Separuh badan", "studio", lambda c: fig_bust(c)),
    ("7  Separuh badan, merah", "red", lambda c: fig_bust(c, eye="red")),
    ("8  Profil sisi", "studio", lambda c: fig_profile(c)),
    ("9  Fail arkib", "file", lambda c: fig_stand(c)),
    ("10 Tingkap kota", "city", lambda c: fig_stand(c, rim=(1, 0.8, 0.5))),
]


def draw(n):
    """Design n (1-10) as a PIL RGBA image."""
    label, bg, fig = DESIGNS[n - 1]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    BG[bg](c); fig(c)
    return Image.frombuffer("RGBA", (S, S), bytes(surf.get_data()), "raw", "BGRA", 0, 1).copy()


if __name__ == "__main__":
    th = 420; sheet = Image.new("RGB", (th * 5 + 60, (th + 50) * 2 + 20), (16, 16, 16)); d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype("/home/claude/kafelembaran.com/video/fonts/Inter.ttf", 24)
    for i in range(10):
        x, y = 10 + (i % 5) * (th + 10), 10 + (i // 5) * (th + 50)
        sheet.paste(draw(i + 1).convert("RGB").resize((th, th)), (x, y))
        d.text((x + 4, y + th + 10), DESIGNS[i][0], font=f, fill=(235, 230, 215))
    sheet.save("/tmp/silhouette_designs.png")


# ------------------------------------------------------------------ profile (side view), refined
def _profile_face(c):
    """Front edge of the face only (for rim light)."""
    c.move_to(330, 78); c.curve_to(364, 76, 392, 100, 396, 140); c.curve_to(398, 160, 394, 170, 398, 182)
    c.curve_to(404, 196, 420, 206, 424, 214); c.curve_to(422, 220, 414, 222, 406, 222)
    c.curve_to(410, 228, 410, 234, 403, 238); c.curve_to(408, 242, 408, 250, 399, 256)
    c.curve_to(402, 272, 392, 288, 372, 290); c.curve_to(358, 291, 348, 292, 344, 300)


def fig_profile2(c, tie=(0.85, 0.12, 0.10), eye="white", hat=False, rim=None):
    c.set_source_rgb(*INK)
    _profile_face(c)
    c.line_to(348, 334)                                                   # throat
    c.curve_to(410, 352, 456, 378, 470, 430); c.curve_to(482, 480, 484, 560, 482, S)   # chest
    c.line_to(104, S); c.curve_to(110, 510, 132, 440, 186, 404)          # back
    c.curve_to(222, 380, 258, 356, 272, 330)                              # trapezius up to the nape
    c.curve_to(280, 306, 282, 284, 280, 268)
    c.curve_to(258, 252, 248, 204, 254, 156)                              # back of the skull
    c.curve_to(262, 108, 292, 80, 330, 78); c.close_path(); c.fill()
    # short hair: a slightly fuller crown and back of the head
    c.move_to(262, 150); c.curve_to(262, 100, 300, 70, 338, 72); c.curve_to(368, 74, 384, 90, 390, 108)
    c.curve_to(360, 92, 320, 96, 296, 120); c.curve_to(280, 140, 276, 200, 282, 262)
    c.curve_to(262, 240, 256, 190, 262, 150); c.close_path(); c.fill()
    if hat:
        c.save(); c.translate(326, 92); c.rotate(0.05)
        c.save(); c.scale(1, 0.16); c.arc(0, 0, 118, 0, 2 * math.pi); c.restore(); c.fill()
        c.move_to(-70, 2); c.curve_to(-74, -52, -50, -78, 0, -76); c.curve_to(50, -78, 70, -52, 66, 2); c.close_path(); c.fill()
        c.restore()
    # collar, tie, lapel
    c.move_to(346, 332); c.line_to(386, 346); c.line_to(364, 414); c.close_path(); c.set_source_rgb(0.96, 0.96, 0.96); c.fill()
    if tie:
        c.move_to(358, 348); c.line_to(376, 352); c.line_to(372, 368); c.line_to(360, 366); c.close_path()
        c.move_to(360, 366); c.line_to(372, 368); c.line_to(380, 474); c.line_to(368, 488); c.line_to(362, 474); c.close_path()
        c.set_source_rgb(*tie); c.fill()
    c.set_source_rgb(*INK)
    c.move_to(386, 346); c.curve_to(400, 380, 404, 420, 396, 470); c.line_to(420, 470); c.curve_to(420, 420, 410, 372, 392, 340); c.close_path(); c.fill()
    c.set_dash([3, 4]); c.set_line_width(1.4); c.set_source_rgba(0.75, 0.75, 0.75, 0.8)
    c.move_to(390, 348); c.curve_to(404, 384, 408, 424, 400, 476); c.stroke()
    c.move_to(272, 336); c.curve_to(250, 400, 246, 470, 256, S); c.stroke()              # shoulder seam
    c.set_dash([])
    if rim:
        c.set_line_width(3.2); c.set_source_rgba(*rim, 0.9)
        c.save(); c.rectangle(0, 124, S, S); c.clip(); _profile_face(c); c.stroke(); c.restore()
        c.move_to(348, 334); c.curve_to(410, 352, 456, 378, 470, 430); c.stroke()
    if eye: eyes(c, [(380, 168, 1)], eye)


def bg_fog(c):
    g = cairo.LinearGradient(0, 0, 0, S); g.add_color_stop_rgb(0, 0.42, 0.43, 0.45); g.add_color_stop_rgb(1, 0.10, 0.10, 0.11)
    c.rectangle(0, 0, S, S); c.set_source(g); c.fill()
    rnd = random.Random(5)
    for _ in range(40):
        x, y, r = rnd.random() * S, rnd.random() * S * 0.9, rnd.uniform(40, 140)
        g = cairo.RadialGradient(x, y, 1, x, y, r); g.add_color_stop_rgba(0, 0.85, 0.85, 0.85, 0.10); g.add_color_stop_rgba(1, 0.85, 0.85, 0.85, 0)
        c.arc(x, y, r, 0, 2 * math.pi); c.set_source(g); c.fill()


def bg_split(c):
    c.rectangle(0, 0, S, S); c.set_source_rgb(0.03, 0.03, 0.03); c.fill()
    g = cairo.LinearGradient(S * 0.55, 0, S, 0); g.add_color_stop_rgb(0, 0.95, 0.94, 0.90); g.add_color_stop_rgb(1, 0.70, 0.69, 0.66)
    c.rectangle(S * 0.55, 0, S * 0.45, S); c.set_source(g); c.fill()


def bg_halo(c):
    c.rectangle(0, 0, S, S); c.set_source_rgb(0.04, 0.04, 0.05); c.fill()
    g = cairo.RadialGradient(S * 0.55, S * 0.28, 60, S * 0.55, S * 0.28, 190)
    g.add_color_stop_rgba(0, 0.93, 0.91, 0.85, 1); g.add_color_stop_rgba(0.75, 0.80, 0.78, 0.72, 1); g.add_color_stop_rgba(1, 0.8, 0.78, 0.72, 0)
    c.arc(S * 0.55, S * 0.28, 190, 0, 2 * math.pi); c.set_source(g); c.fill()


BG.update({"fog": bg_fog, "split": bg_split, "halo": bg_halo})


def _mirror(f):
    def g(c):
        c.save(); c.translate(S, 0); c.scale(-1, 1); f(c); c.restore()
    return g


PROFILE_DESIGNS = [
    ("1  Studio", "studio", lambda c: fig_profile2(c)),
    ("2  Studio, mata merah", "studio", lambda c: fig_profile2(c, eye="red")),
    ("3  Latar merah", "red", lambda c: fig_profile2(c, rim=(1, 0.35, 0.25))),
    ("4  Lampu sorot", "spot", lambda c: fig_profile2(c, tie=(0.08, 0.08, 0.08), rim=(1, 0.96, 0.88))),
    ("5  Noir, topi", "blinds", lambda c: fig_profile2(c, tie=(0.08, 0.08, 0.08), hat=True)),
    ("6  Fail arkib", "file", lambda c: fig_profile2(c)),
    ("7  Tingkap kota", "city", lambda c: fig_profile2(c, rim=(1, 0.8, 0.5))),
    ("8  Separuh cahaya", "split", lambda c: fig_profile2(c, rim=(1, 1, 1))),
    ("9  Kabus", "fog", lambda c: fig_profile2(c, eye="red")),
    ("10 Halo, menghadap kiri", "halo", _mirror(lambda c: fig_profile2(c, tie=(0.08, 0.08, 0.08)))),
]


def draw_profile(n):
    label, bg, fig = PROFILE_DESIGNS[n - 1]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    BG[bg](c); fig(c)
    return Image.frombuffer("RGBA", (S, S), bytes(surf.get_data()), "raw", "BGRA", 0, 1).copy()


def profile_sheet(path="/tmp/profile_designs.png"):
    th = 420; sheet = Image.new("RGB", (th * 5 + 60, (th + 50) * 2 + 20), (16, 16, 16)); d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype("/home/claude/kafelembaran.com/video/fonts/Inter.ttf", 24)
    for i in range(10):
        x, y = 10 + (i % 5) * (th + 10), 10 + (i // 5) * (th + 50)
        sheet.paste(draw_profile(i + 1).convert("RGB").resize((th, th)), (x, y))
        d.text((x + 4, y + th + 10), PROFILE_DESIGNS[i][0], font=f, fill=(235, 230, 215))
    sheet.save(path)


# ------------------------------------------------------------------ profile, female
def _profile_face_f(c):
    c.move_to(330, 86); c.curve_to(362, 84, 388, 104, 392, 142); c.curve_to(394, 160, 390, 170, 394, 182)
    c.curve_to(400, 194, 410, 202, 414, 210); c.curve_to(412, 216, 406, 218, 400, 218)       # smaller nose
    c.curve_to(406, 226, 406, 232, 398, 236); c.curve_to(405, 241, 404, 250, 396, 254)       # fuller lips
    c.curve_to(396, 268, 388, 282, 372, 284); c.curve_to(360, 286, 350, 290, 346, 298)       # softer chin


def fig_profile_f(c, eye="white", rim=None):
    c.set_source_rgb(*INK)
    _profile_face_f(c)
    c.line_to(350, 336)                                                    # slimmer neck
    c.curve_to(400, 350, 438, 372, 452, 420); c.curve_to(464, 470, 466, 560, 464, S)
    c.line_to(122, S); c.curve_to(126, 512, 146, 446, 196, 412)
    c.curve_to(228, 392, 262, 370, 276, 340); c.curve_to(284, 312, 286, 288, 284, 270)
    c.curve_to(262, 254, 252, 206, 258, 160); c.curve_to(266, 112, 294, 88, 330, 86); c.close_path(); c.fill()
    # shoulder-length hair with a side fringe, falling behind the neck
    c.move_to(392, 132); c.curve_to(380, 86, 340, 68, 300, 76)
    c.curve_to(254, 88, 236, 140, 238, 200); c.curve_to(238, 260, 230, 320, 216, 362)
    c.curve_to(240, 372, 268, 368, 290, 352); c.curve_to(300, 330, 304, 300, 300, 270)
    c.curve_to(320, 200, 340, 150, 392, 132); c.close_path(); c.fill()
    # blouse neckline and blazer lapel (no tie), thin necklace
    c.move_to(350, 334); c.line_to(392, 350); c.line_to(368, 420); c.close_path(); c.set_source_rgb(0.95, 0.95, 0.95); c.fill()
    c.set_source_rgb(*INK)
    c.move_to(392, 350); c.curve_to(404, 384, 406, 424, 398, 474); c.line_to(422, 474); c.curve_to(420, 420, 412, 374, 396, 344); c.close_path(); c.fill()
    c.set_line_width(1.6); c.set_source_rgba(0.85, 0.78, 0.6, 0.9)
    c.move_to(352, 338); c.curve_to(358, 360, 368, 372, 378, 378); c.stroke()
    c.arc(378, 380, 3.5, 0, 2 * math.pi); c.fill()
    c.set_dash([3, 4]); c.set_line_width(1.4); c.set_source_rgba(0.75, 0.75, 0.75, 0.8)
    c.move_to(396, 352); c.curve_to(408, 386, 410, 426, 402, 478); c.stroke()
    c.move_to(276, 346); c.curve_to(256, 406, 252, 474, 262, S); c.stroke(); c.set_dash([])
    if rim:
        c.set_line_width(3.2); c.set_source_rgba(*rim, 0.9)
        c.save(); c.rectangle(0, 124, S, S); c.clip(); _profile_face_f(c); c.stroke(); c.restore()
        c.move_to(350, 336); c.curve_to(400, 350, 438, 372, 452, 420); c.stroke()
    if eye: eyes(c, [(376, 168, 1)], eye)


def person_panel(gender="m", menace=False, eye=None):
    """Design 3 (red backlight, rim light). Glowing eye only when menace=True.
    eye="red" is Jeffrey Epstein's trademark in every Fail Arkib video."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(surf); c.set_antialias(cairo.ANTIALIAS_BEST)
    bg_red(c)
    eye = eye or ("white" if menace else None)
    if gender == "f": fig_profile_f(c, eye=eye, rim=(1, 0.35, 0.25))
    else: fig_profile2(c, eye=eye, rim=(1, 0.35, 0.25))
    c.rectangle(2, 2, S - 4, S - 4); c.set_line_width(3); c.set_source_rgba(0.5, 0.2, 0.15, 0.8); c.stroke()
    return Image.frombuffer("RGBA", (S, S), bytes(surf.get_data()), "raw", "BGRA", 0, 1).copy()
