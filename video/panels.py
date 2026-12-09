"""Visual panels for the middle scenes: 960x540 window under the headline.
Each panel is {"type": ..., params}. Types:
  clip      {"file": "clips/x.mp4", "start": 0.5, "bar": {"label": "NVIDIA ~90%", "value": 0.9}}  (footage, slow push-in)
  cores     {"left": "CPU", "right": "GPU", ...captions}            few big cores vs many small cores
  pair      {"left": "Huang", "right": "Wanita disyaki|perisik China"}  two figures + dotted line + "?"
  calendar  {"month": "NOV 2026", "day": "12", "struck": "CEO", "who": "Jensen Huang", "note": "CEO interim:", "note2": "Colette Kress"}
  timeline  {"start": 1993, "end": 2026, "ticks": [2000, 2010, 2020], "left": "Asas Nvidia", "right": "Letak jawatan", "caption": "{n} tahun sebagai CEO"}
  equals    {"left_icon": "barrel|chip|person|globe|book|money", "left": "...", "right_icon": "...", "right": "..."}
  block     {"from": "AMERIKA", "to": "CHINA", "caption": "...", "item": "chip"}
  chain     {"steps": ["Reka bentuk", "Fabrikasi wafer", "Pemasangan & ujian"], "highlight": 2, "note": "MALAYSIA", "note2": "13% dunia"}
  middle    {"left": "AMERIKA", "right": "CHINA", "mid": "MY", "caption": "Malaysia di tengah"}
  bars      {"items": [["Nvidia", 90], ["Lain-lain", 10]], "unit": "%", "caption": "..."}
  text      {"lines": ["...", "..."]}                               fallback: big quote-style text
"""
import math, subprocess, os
from PIL import Image, ImageDraw, ImageFilter
from kl import F, FG, GOLD, ORANGE, TEAL_D, RED, MUTED, DIM, ease_out, back_out, text_w, fade
FONTMAP = {"inter": "inter", "lora": "lora", "poppins": "poppins"}
GRID = (60, 110, 104, 255); OFF_TXT = (130, 160, 155, 255); INK_ON = TEAL_D; PANEL_BG = TEAL_D
def set_theme(t):
    """Rebind panel colours/fonts for a style. Keys: FG GOLD ORANGE TEAL_D RED MUTED DIM GRID OFF_TXT FONTMAP."""
    globals().update(t)

CX0, CY0, CW, CH = 60, 790, 960, 540
MASK = Image.new("L", (CW, CH), 0); ImageDraw.Draw(MASK).rounded_rectangle([0, 0, CW - 1, CH - 1], radius=28, fill=255)

class Clip:
    def __init__(self, path, start=0.0):
        self.path, self.start, self.p, self.last, self.n = path, start, None, None, 0
        self.sw, self.sh = int(CW * 1.12) // 2 * 2, int(CH * 1.12) // 2 * 2
    def frame(self, age, dur):
        if self.p is None:
            self.p = subprocess.Popen(["ffmpeg", "-loglevel", "quiet", "-ss", str(self.start), "-stream_loop", "-1", "-i", self.path, "-vf",
                                       f"fps=30,scale={self.sw}:{self.sh}:force_original_aspect_ratio=increase,crop={self.sw}:{self.sh},eq=saturation=0.85",
                                       "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        sz = self.sw * self.sh * 3
        while self.n <= int(age * 30):
            buf = self.p.stdout.read(sz)
            if len(buf) < sz: break
            self.last = Image.frombytes("RGB", (self.sw, self.sh), buf); self.n += 1
        if self.last is None: return Image.new("RGBA", (CW, CH), PANEL_BG)
        z = 1.0 + 0.1 * min(1, age / max(dur, 0.1)); w, h = int(self.sw / z), int(self.sh / z)
        x0, y0 = (self.sw - w) // 2, (self.sh - h) // 2
        return self.last.crop((x0, y0, x0 + w, y0 + h)).resize((CW, CH), Image.BICUBIC).convert("RGBA")
    def close(self):
        if self.p: self.p.kill()

def label(d, x, y, s, size=36, col=None, font="inter", wg=700):
    font = FONTMAP.get(font, font)
    d.text((x, y), s, font=F(font, size, wg if font in ("inter", "lora", "playfair") else None), fill=col or FG, anchor="mm")
def lines(d, x, y, s, size=32, col=None, gap=42):
    for j, part in enumerate(s.split("|")): label(d, x, y + j * gap - (len(s.split("|")) - 1) * gap / 2, part, size, col)

def person(d, x, y, s, col):
    d.ellipse([x - 28 * s, y - 120 * s, x + 28 * s, y - 64 * s], fill=col)
    d.rounded_rectangle([x - 50 * s, y - 56 * s, x + 50 * s, y + 60 * s], radius=int(40 * s), fill=col)
def chip(d, x, y, s, col):
    d.rounded_rectangle([x - 60 * s, y - 60 * s, x + 60 * s, y + 60 * s], radius=int(10 * s), fill=col)
    for k in range(5):
        o = -48 * s + k * 24 * s
        for a, b, c, e in ((x + o, y - 60 * s, x + o, y - 82 * s), (x + o, y + 60 * s, x + o, y + 82 * s), (x - 60 * s, y + o, x - 82 * s, y + o), (x + 60 * s, y + o, x + 82 * s, y + o)):
            d.line([(a, b), (c, e)], fill=col, width=max(2, int(6 * s)))
def barrel(d, x, y, s, col):
    d.rounded_rectangle([x - 55 * s, y - 75 * s, x + 55 * s, y + 75 * s], radius=int(18 * s), fill=col)
    for yy in (-35, 35): d.line([(x - 55 * s, y + yy * s), (x + 55 * s, y + yy * s)], fill=INK_ON, width=max(1, int(7 * s)))
def globe(d, x, y, s, col):
    r = 80 * s; d.ellipse([x - r, y - r, x + r, y + r], outline=col, width=max(2, int(8 * s)))
    d.ellipse([x - r * 0.45, y - r, x + r * 0.45, y + r], outline=col, width=max(2, int(6 * s))); d.line([(x - r, y), (x + r, y)], fill=col, width=max(2, int(6 * s)))
def book(d, x, y, s, col):
    d.polygon([(x, y - 40 * s), (x - 90 * s, y - 60 * s), (x - 90 * s, y + 60 * s), (x, y + 80 * s)], fill=col)
    d.polygon([(x, y - 40 * s), (x + 90 * s, y - 60 * s), (x + 90 * s, y + 60 * s), (x, y + 80 * s)], fill=col); d.line([(x, y - 40 * s), (x, y + 80 * s)], fill=INK_ON, width=max(2, int(5 * s)))
def money(d, x, y, s, col):
    d.rounded_rectangle([x - 100 * s, y - 55 * s, x + 100 * s, y + 55 * s], radius=int(12 * s), fill=col)
    d.ellipse([x - 30 * s, y - 30 * s, x + 30 * s, y + 30 * s], outline=INK_ON, width=max(2, int(7 * s)))
ICONS = {"barrel": barrel, "chip": chip, "person": person, "globe": globe, "book": book, "money": money}

def info(P, age):
    t = P["type"]; im = Image.new("RGBA", (CW, CH), PANEL_BG); d = ImageDraw.Draw(im)
    if t == "cores":
        label(d, 240, 50, P.get("left", "CPU"), 40, GOLD); label(d, 720, 50, P.get("right", "GPU"), 40, GOLD)
        for k in range(4):
            r, c = divmod(k, 2); x0, y0 = 120 + c * 125, 110 + r * 125
            d.rounded_rectangle([x0, y0, x0 + 110, y0 + 110], radius=12, fill=GOLD if int(age * 2.5) % 4 == k else DIM)
        for r in range(12):
            for c in range(12):
                on = (math.sin(age * 6 + r * 0.7 + c * 0.4) + 1) / 2 > 0.45
                d.rectangle([560 + c * 33, 90 + r * 24, 586 + c * 33, 108 + r * 24], fill=GOLD if on else DIM)
        lines(d, 240, 420, P.get("left_caption", "beberapa teras besar|kira satu demi satu"), 30)
        lines(d, 720, 420, P.get("right_caption", "ribuan teras kecil|kira serentak"), 30)
        d.line([(480, 70), (480, 470)], fill=GRID, width=3)
    elif t == "pair":
        person(d, 260, 330, 1.3, FG); person(d, 700, 330, 1.3, MUTED)
        for j in range(int(14 * ease_out((age - 0.4) / 1.0))): d.ellipse([350 + j * 21, 268, 360 + j * 21, 278], fill=GOLD)
        if age > 1.3: label(d, 480, 210, "?", 110 * min(1, back_out((age - 1.3) / 0.4)), ORANGE, "lora")
        lines(d, 260, 470, P.get("left", ""), 32); lines(d, 700, 470, P.get("right", ""), 30)
    elif t == "calendar":
        k = back_out(age / 0.5); w, h = 360 * k, 380 * k; x0, y0 = 350 - w / 2, 270 - h / 2
        if k > 0.05:
            d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=20, fill=FG)
            d.rounded_rectangle([x0, y0, x0 + w, y0 + h * 0.25], radius=20, fill=RED); d.rectangle([x0, y0 + h * 0.15, x0 + w, y0 + h * 0.25], fill=RED)
            if k > 0.9: label(d, x0 + w / 2, y0 + h * 0.13, P.get("month", ""), 40, FG, "poppins"); label(d, x0 + w / 2, y0 + h * 0.6, P.get("day", ""), 170, INK_ON, "lora")
        k2 = ease_out((age - 0.8) / 0.5)
        if k2 > 0 and P.get("struck"):
            label(d, 720, 200, P["struck"], 54, fade(FG, k2), "poppins"); tw = text_w(F("poppins", 54), P["struck"])
            if age > 1.4: d.line([(720 - tw / 2 - 10, 200), (720 - tw / 2 - 10 + (tw + 20) * ease_out((age - 1.4) / 0.3), 200)], fill=RED, width=8)
        if k2 > 0 and P.get("who"): label(d, 720, 290, P["who"], 40, fade(FG, k2))
        k3 = ease_out((age - 2.0) / 0.5)
        if k3 > 0 and P.get("note"): label(d, 720, 380, P["note"], 34, fade(GOLD, k3)); label(d, 720, 425, P.get("note2", ""), 40, fade(FG, k3))
    elif t == "timeline":
        a, b = P["start"], P["end"]; x0, x1, y = 110, 850, 270; p = ease_out(age / 2.2)
        d.line([(x0, y), (x1, y)], fill=GRID, width=14); d.line([(x0, y), (x0 + (x1 - x0) * p, y)], fill=GOLD, width=14)
        for yr in [a] + P.get("ticks", []) + [b]:
            fx = (yr - a) / (b - a); xx = x0 + (x1 - x0) * fx; on = p >= fx - 0.001
            d.ellipse([xx - 16, y - 16, xx + 16, y + 16], fill=GOLD if on else GRID); label(d, xx, y + 70, str(yr), 46, FG if on else OFF_TXT)
        label(d, x0 + 60, y - 80, P.get("left", ""), 42); label(d, x1 - 60, y - 80, P.get("right", ""), 42, ORANGE)
        label(d, (x0 + x1) / 2, 455, P.get("caption", "{n} tahun").format(n=int(round((b - a) * p))), 72, GOLD, "lora")
    elif t == "equals":
        k = ease_out(age / 0.5); ICONS[P.get("left_icon", "barrel")](d, 230, 250, 1.4 * k + 0.01, MUTED)
        if age > 0.6: label(d, 480, 250, P.get("sign", "="), 140 * min(1, back_out((age - 0.6) / 0.4)), GOLD, "lora")
        k2 = ease_out((age - 0.9) / 0.5)
        if k2 > 0: ICONS[P.get("right_icon", "chip")](d, 730, 250, 1.3 * k2 + 0.01, GOLD)
        lines(d, 230, 450, P.get("left", ""), 32); lines(d, 730, 450, P.get("right", ""), 32, GOLD)
    elif t == "block":
        label(d, 180, 120, P.get("from", ""), 44, FG, "poppins"); label(d, 780, 120, P.get("to", ""), 44, FG, "poppins")
        d.rounded_rectangle([60, 170, 300, 400], radius=24, outline=FG, width=5); d.rounded_rectangle([660, 170, 900, 400], radius=24, outline=FG, width=5)
        cyc = (age % 2.2) / 2.2; ICONS[P.get("item", "chip")](d, 200 + 280 * ease_out(min(1, cyc / 0.6)), 285, 0.55, GOLD)
        if cyc > 0.55:
            k = min(1, back_out((cyc - 0.55) / 0.2)); r = 70 * k
            d.ellipse([560 - r, 285 - r, 560 + r, 285 + r], outline=RED, width=12); d.line([(560 - r * 0.7, 285 - r * 0.7), (560 + r * 0.7, 285 + r * 0.7)], fill=RED, width=12)
        label(d, 480, 470, P.get("caption", ""), 32, GOLD)
    elif t == "chain":
        steps = P["steps"]; n = len(steps); bw = (880 - 40 * (n - 1)) / n; hl = P.get("highlight", n - 1)
        for j, s in enumerate(steps):
            k = ease_out((age - j * 0.4) / 0.4)
            if k <= 0: continue
            x0 = 40 + j * (bw + 40); on = j == hl
            d.rounded_rectangle([x0, 150, x0 + bw, 330], radius=20, fill=GOLD if on else DIM)
            lines(d, x0 + bw / 2, 240, s.replace(" & ", " &|"), 30, INK_ON if on else FG)
            if j < n - 1: label(d, x0 + bw + 20, 240, "›", 60, GOLD)
        if age > 1.3 and P.get("note"):
            k = max(0.3, back_out((age - 1.3) / 0.4)); xh = 40 + hl * (bw + 40) + bw / 2
            label(d, xh, 400, P["note"], 38 * k, GOLD, "poppins"); label(d, xh, 455, P.get("note2", ""), 34 * k, FG)
    elif t == "middle":
        sh = math.sin(age * 9) * 6 if age > 1.0 else 0; push = 60 * ease_out(age / 1.2)
        for cx, txt in ((200 + push, P.get("left", "")), (760 - push, P.get("right", ""))):
            d.ellipse([cx - 170, 100, cx + 170, 440], fill=DIM, outline=FG, width=4); label(d, cx, 270, txt, 42, FG, "poppins")
        d.ellipse([418, 208 + sh, 542, 332 + sh], fill=GOLD); label(d, 480, 270 + sh, P.get("mid", "MY"), 44, INK_ON, "poppins")
        label(d, 480, 485, P.get("caption", ""), 36, GOLD, "lora")
    elif t == "bars":
        items = P["items"]; mx = max(v for _, v in items); unit = P.get("unit", "")
        for j, (name, v) in enumerate(items):
            y = 90 + j * (360 / len(items)); p = ease_out((age - j * 0.2) / 1.2)
            label(d, 150, y + 30, name, 32, FG); d.rounded_rectangle([280, y + 8, 280 + 560 * v / mx * p + 1, y + 52], radius=12, fill=GOLD if j == P.get("highlight", 0) else DIM)
            d.text((300 + 560 * v / mx * p, y + 30), f"{v * p:.{0 if float(v).is_integer() else 1}f}{unit}", font=F("inter", 32, 700), fill=FG, anchor="lm")
        label(d, 480, 480, P.get("caption", ""), 32, GOLD)
    elif t == "text":
        for j, s in enumerate(P["lines"]):
            k = ease_out((age - j * 0.3) / 0.5); sz = P.get("size", 88)
            while sz > 40 and text_w(F(FONTMAP.get("lora", "lora"), sz, 700), s) > 900: sz -= 4
            label(d, 480, 270 + (j - (len(P["lines"]) - 1) / 2) * (sz * 1.35), s, sz, fade(GOLD if j == 0 else FG, k), "lora")
    return im

class Panel:
    def __init__(self, spec, root):
        self.P = spec; self.clip = Clip(os.path.join(root, spec["file"]), spec.get("start", 0)) if spec["type"] == "clip" else None
        if spec.get("type") in ("photo", "photos", "tonton"): self.P = dict(spec, _root=root)
        if self.clip and not os.path.exists(self.clip.path):     # footage missing: fall back to a text panel
            self.clip = None; self.P = {"type": "text", "lines": spec.get("fallback", ["", ""])}
    def render(self, age, dur, frame_fn=None):
        im = self.clip.frame(age, dur) if self.clip else info(self.P, age)
        bar = self.P.get("bar")
        if bar:
            d = ImageDraw.Draw(im); p = ease_out(age / 1.6)
            d.rounded_rectangle([40, CH - 70, CW - 40, CH - 34], radius=18, fill=(0, 0, 0, 150))
            d.rounded_rectangle([40, CH - 70, 40 + (CW - 80) * bar["value"] * p, CH - 34], radius=18, fill=GOLD)
            d.text((CW - 50, CH - 82), bar["label"], font=F("poppins", 30), fill=FG, anchor="rb")
        if frame_fn: return frame_fn(im, self.clip is not None)
        out = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); out.paste(im, (0, 0), MASK)
        ImageDraw.Draw(out).rounded_rectangle([0, 0, CW - 1, CH - 1], radius=28, outline=fade(GOLD, 0.8), width=4)
        return out

# ---------------- added 17 Nov 2026: pagoda, flex, seats, seatrows, trio, versus ----------------
def _col(k):
    return {"accent": GOLD, "fg": FG, "muted": MUTED, "dim": DIM, "red": RED}.get(k, FG)

def pagoda(d, cx, base, age, P, scale=1.0):
    floors = 5; shake = P.get("shake", True); amp = P.get("amp", 10) * scale
    gx = (4 * math.sin(age * 28)) if shake and int(age * 2) % 3 != 2 else 0          # ground jolts
    hl = P.get("highlight_pillar", False); fh = 58 * scale; top = base - floors * fh - 30 * scale
    xs = []
    for i in range(floors):
        ph = math.sin(age * 5.5) * ((-1) ** i) * amp * (i + 1) / floors if shake else 0
        xs.append(cx + gx + ph)
    # central pillar first (behind floors when not highlighted)
    pcol = GOLD if hl else FG
    d.line([(cx + gx, base), (xs[-1], top - 50 * scale)], fill=pcol, width=int((14 if hl else 8) * scale))
    for i in range(floors):
        w = (300 - i * 34) * scale; y1 = base - i * fh; y0 = y1 - fh * 0.62; x = xs[i]
        d.rectangle([x - w * 0.36, y0, x + w * 0.36, y1], fill=MUTED)
        if hl: d.rectangle([x - 7 * scale, y0, x + 7 * scale, y1], fill=GOLD)
        ry = y0; d.polygon([(x - w / 2 - 14 * scale, ry + 6 * scale), (x + w / 2 + 14 * scale, ry + 6 * scale), (x + w * 0.3, ry - fh * 0.38), (x - w * 0.3, ry - fh * 0.38)], fill=FG)
        labs = P.get("labels", [])
        if i < len(labs) and labs[i]:
            d.text((x + w / 2 + 40 * scale, (y0 + y1) / 2), labs[i], font=F(FONTMAP.get("inter", "inter"), 30 * scale, 700), fill=FG, anchor="lm")
    d.line([(xs[-1], top - 10 * scale), (xs[-1], top - 80 * scale)], fill=FG, width=int(6 * scale))
    for k in range(4): d.ellipse([xs[-1] - 9 * scale, top - 30 * scale - k * 14 * scale, xs[-1] + 9 * scale, top - 18 * scale - k * 14 * scale], outline=FG, width=3)
    d.line([(cx - 260 * scale, base + 4), (cx + 260 * scale, base + 4)], fill=FG, width=6)
    if P.get("pillar_label"):
        ly = base - fh * 2.4; lx = max(cx - 290 * scale, text_w(F(FONTMAP.get("inter", "inter"), 30 * scale, 700), P["pillar_label"]) + 30)
        d.text((lx, ly), P["pillar_label"], font=F(FONTMAP.get("inter", "inter"), 30 * scale, 700), fill=GOLD if hl else FG, anchor="rm")
        d.line([(lx + 8, ly), (cx + gx - 12, ly)], fill=GOLD if hl else FG, width=3)
    if P.get("height_label"):
        hx = cx + 230 * scale; d.line([(hx, base), (hx, top - 80 * scale)], fill=FG, width=3)
        for yy in (base, top - 80 * scale): d.line([(hx - 12, yy), (hx + 12, yy)], fill=FG, width=3)
        d.text((hx + 18, (base + top) / 2), P["height_label"], font=F(FONTMAP.get("inter", "inter"), 34 * scale, 700), fill=FG, anchor="lm")

def info_extra(P, age):
    t = P["type"]; im = Image.new("RGBA", (CW, CH), PANEL_BG); d = ImageDraw.Draw(im)
    if t == "pagoda":
        pagoda(d, P.get("cx", 400 if P.get("labels") else 480), 470, age, P)
        if P.get("caption"): label(d, 480, 515, P["caption"], 30, FG)
        if P.get("question") and age > 0.8: label(d, 820, 200, "?", 140, GOLD, "lora")
    elif t == "flex":
        # left: rigid block tower that cracks and leans; right: flexible stack that sways back
        lean = min(1, max(0, (age - 1.0) / 0.8)) * 9 if P.get("crack", True) else 0
        L = Image.new("RGBA", (220, 340), (0, 0, 0, 0)); ld = ImageDraw.Draw(L); ld.rectangle([50, 20, 170, 330], fill=MUTED)
        if age > 1.0: ld.line([(60, 200), (110, 175), (95, 150), (160, 120)], fill=RED, width=6)
        L = L.rotate(-lean, center=(110, 330), resample=Image.BICUBIC); im.alpha_composite(L, (130, 90))
        for i in range(6):
            off = math.sin(age * 5) * ((-1) ** i) * 6 * (i + 1) / 6
            d.rectangle([610 + off, 410 - i * 52, 730 + off, 450 - i * 52], fill=MUTED); d.line([(670, 450), (670 + off, 410 - i * 52)], fill=GOLD, width=4)
        d.line([(80, 424), (880, 424)], fill=FG, width=5)
        label(d, 240, 480, P.get("left", "Keras: retak"), 34, FG); label(d, 670, 480, P.get("right", "Lentur: bertahan"), 34, GOLD)
    elif t == "seats":
        total = P["total"]; groups = P["groups"]; cols = P.get("cols", 14); r = P.get("r", 22); gap = 2 * r + 10
        rows = (total + cols - 1) // cols; x0 = (CW - (cols - 1) * gap) / 2; y0 = 80 + (300 - (rows - 1) * gap) / 2
        seq = [c for _, n, c in groups for _ in range(n)]
        for k in range(total):
            rr, cc = divmod(k, cols); col = _col(seq[k]) if k < len(seq) else DIM
            d.ellipse([x0 + cc * gap - r, y0 + rr * gap - r, x0 + cc * gap + r, y0 + rr * gap + r], fill=col)
        lx = 120
        for name, n, c in groups:
            d.ellipse([lx, 450, lx + 26, 476], fill=_col(c)); t2 = f"{name} {n}"
            d.text((lx + 36, 463), t2, font=F(FONTMAP.get("inter", "inter"), 30, 700), fill=FG, anchor="lm"); lx += 80 + text_w(F(FONTMAP.get("inter", "inter"), 30, 700), t2)
    elif t == "seatrows":
        rows = P["rows"]; y = 70
        for name, won, total, note in rows:
            d.text((40, y + 22), name, font=F(FONTMAP.get("inter", "inter"), 32, 700), fill=FG, anchor="lm")
            r = 8 if total > 40 else 10; gap = 2 * r + 4; x0 = 260
            for k in range(total):
                rr, cc = divmod(k, 28); d.ellipse([x0 + cc * gap, y + rr * gap, x0 + cc * gap + 2 * r, y + rr * gap + 2 * r], fill=GOLD if k < won else DIM)
            d.text((x0, y + 2 * gap * ((total - 1) // 28 + 1) - 4), f"{won}/{total}  {note}".strip(), font=F(FONTMAP.get("inter", "inter"), 26, 600), fill=FG); y += 150
    elif t == "trio":
        names = P["names"]; d.rectangle([150, 250, 810, 268], fill=FG)                       # the beam they hold up
        d.rectangle([466, 40, 494, 250], fill=GOLD); label(d, 480, 30, P.get("pillar", ""), 30, GOLD)
        for j, nm in enumerate(names):
            x = 220 + j * 260; person(d, x, 380, 1.0, FG); lines(d, x, 480, nm, 28, FG, 34)
    elif t == "versus":
        for j, side in enumerate((P["left"], P["right"])):
            x = 240 + j * 480
            lines(d, x, 200, side["text"], 36, FG, 48)
            m = side.get("mark"); c = GOLD if m == "yes" else RED
            if m == "yes": d.line([(x - 40, 380), (x - 10, 410), (x + 50, 340)], fill=c, width=12)
            elif m == "no": d.line([(x - 40, 340), (x + 40, 420)], fill=c, width=12); d.line([(x + 40, 340), (x - 40, 420)], fill=c, width=12)
            if side.get("note"): label(d, x, 470, side["note"], 30, FG)
        d.line([(480, 80), (480, 460)], fill=DIM, width=3)
    return im

EXTRA_TYPES = {"pagoda", "flex", "seats", "seatrows", "trio", "versus"}
_info_base = info
def info(P, age):
    return info_extra(P, age) if P["type"] in EXTRA_TYPES else _info_base(P, age)

# ---------------- added 18 Nov 2026: tree, compound, grid (maths episodes) ----------------
def _sup(d, x, y, base, sup, size, col, anchor_mid=True):
    """Draw base text with a superscript; (x, y) is the centre of the whole expression."""
    fb = F(FONTMAP.get("anton", "anton"), size); fs = F(FONTMAP.get("anton", "anton"), int(size * 0.5))
    wb, ws = text_w(fb, base), text_w(fs, sup); x0 = x - (wb + ws + 6) / 2 if anchor_mid else x
    d.text((x0, y), base, font=fb, fill=col, anchor="lm"); d.text((x0 + wb + 6, y - size * 0.32), sup, font=fs, fill=col, anchor="lm")
    return x0 + wb + ws + 6

def info_maths(P, age):
    t = P["type"]; im = Image.new("RGBA", (CW, CH), PANEL_BG); d = ImageDraw.Draw(im)
    fi = lambda sz, w=700: F(FONTMAP.get("inter", "inter"), sz, w)
    if t == "tree":
        gens = P.get("gens", 7); y0, step = 36, 56; shown = min(gens, int(max(0, age - P.get("start", 0)) / P.get("pace", 0.4)))
        TX = CW / 2 - 40; prev = [(TX, y0)]; d.ellipse([TX - 9, y0 - 9, TX + 9, y0 + 9], fill=GOLD)
        d.text((TX + 24, y0), P.get("you", "Anda"), font=fi(34), fill=FG, anchor="lm")
        collapse = P.get("collapse") and age > P.get("collapse_at", 1.2)
        for g in range(1, shown + 1):
            n = 2 ** g; span = min(780, 60 * n); x0 = TX - span / 2; gap = span / (n - 1); y = y0 + g * step
            r = max(2.5, min(8, gap * 0.36)); cur = []
            for k in range(n):
                x = x0 + k * gap; cur.append((x, y))
                if g <= 5: d.line([prev[k // 2], (x, y)], fill=DIM, width=2)
                dead = collapse and g == gens and (k * 37) % 128 < 28          # ~22% of the last row are repeats
                d.ellipse([x - r, y - r, x + r, y + r], fill=(DIM if dead else (GOLD if g == gens else FG)))
            prev = cur
            d.text((CW - 8, y), str(n), font=fi(30, 700), fill=MUTED, anchor="rm")
        if shown >= gens:
            if collapse: label(d, CW / 2, 498, P.get("collapse_label", "≈ 100 orang berbeza"), 56, GOLD)
            else:
                fa = F(FONTMAP.get("anton", "anton"), 72); tail = f"  =  {2 ** gens}"; wt = text_w(fa, tail)
                xe = _sup(d, CW / 2 - wt / 2 - 30, 498, "2", str(gens), 72, FG); d.text((xe, 498), tail, font=fa, fill=GOLD, anchor="lm")
    elif t == "compound":
        base = P.get("base", 0.99); N = P.get("n", 100); k = max(1, min(N, int(1 + max(0, age - P.get("start", 0)) * P.get("speed", 40))))
        v = base ** k; t_full = P.get("start", 0) + N / P.get("speed", 40); flip = P.get("flip") and k >= N and age > t_full + 0.8
        _sup(d, CW / 2, 105, "0.99", str(k), 140, FG); d.text((CW / 2, 250), f"= {v * 100:.0f}%", font=F(FONTMAP.get("anton", "anton"), 120), fill=GOLD, anchor="mm")
        bx0, bx1, by = 40, CW - 40, 340
        d.rounded_rectangle([bx0, by, bx1, by + 64], radius=28, fill=DIM)
        d.rounded_rectangle([bx0, by, bx0 + (bx1 - bx0) * v, by + 64], radius=28, fill=FG)
        d.text((bx0, by + 100), P.get("clean_label", "peluang semua moyang bersih"), font=fi(38, 700), fill=FG, anchor="lm")
        if flip:
            q = ease_out((age - t_full - 0.8) / 0.6)
            d.rounded_rectangle([bx0 + (bx1 - bx0) * v, by, bx0 + (bx1 - bx0) * (v + (1 - v) * q), by + 64], radius=28, fill=RED)
            d.text((bx1, by + 165), f"1 − {v:.2f} = {1 - v:.2f}  →  {(1 - v) * 100:.0f}%", font=fi(50, 800), fill=RED, anchor="rm")
    elif t == "grid":
        cols = P.get("cols", 10); rows = P.get("rows", 10); total = cols * rows; fill = P["filled"]
        on = min(fill, int(age * P.get("speed", 45))); r = 17; gap = 42; x0 = (CW - (cols - 1) * gap) / 2; y0 = 26
        for k in range(total):
            rr, cc = divmod(k, cols); x = x0 + cc * gap; y = y0 + rr * gap
            d.ellipse([x - r, y - r, x + r, y + r], fill=(RED if k < on else DIM))
        if P.get("caption"): label(d, CW / 2, 455, P["caption"], 50, FG)
        if P.get("note"): label(d, CW / 2, 512, P["note"], 34, MUTED)
    return im

MATHS_TYPES = {"tree", "compound", "grid"}
_info_prev = info
def info(P, age):
    return info_maths(P, age) if P["type"] in MATHS_TYPES else _info_prev(P, age)

# ---------------- added 19 Nov 2026: levels (chance climbs per ancestor level) ----------------
def info_levels(P, age):
    """{"type":"levels","rows":[["Ibu bapa",2],...],"base":0.99,"at":[t0,t1,...]}  bars reveal at each 'at' (s from scene start)."""
    im = Image.new("RGBA", (CW, CH), PANEL_BG); d = ImageDraw.Draw(im)
    fi = lambda sz, w=700: F(FONTMAP.get("inter", "inter"), sz, w)
    rows = P["rows"]; base = P.get("base", 0.99); at = P.get("at") or [0.8 + 1.6 * i for i in range(len(rows))]
    top, rh = 34, (CH - 60) / len(rows); lx, bx0, bx1 = 24, 330, 800
    for i, (name, n) in enumerate(rows):
        y = top + i * rh + rh / 2; q = ease_out((age - at[i]) / 0.6) if age > at[i] else 0
        last = i == len(rows) - 1; col = RED if last else GOLD
        d.text((lx, y), name, font=fi(34, 700), fill=FG if q else DIM, anchor="lm")
        d.text((bx0 - 16, y), str(n), font=fi(30, 700), fill=MUTED if q else DIM, anchor="rm")
        d.rounded_rectangle([bx0, y - 18, bx1, y + 18], radius=18, fill=DIM)
        v = 1 - base ** n
        if q:
            d.rounded_rectangle([bx0, y - 18, bx0 + max(36, (bx1 - bx0) * v * q), y + 18], radius=18, fill=col)
            d.text((CW - 20, y), f"{v * 100 * q:.0f}%", font=F(FONTMAP.get("anton", "anton"), 44), fill=col, anchor="rm")
    return im

MATHS_TYPES.add("levels")
_info_maths_prev = info_maths
def info_maths(P, age):
    return info_levels(P, age) if P["type"] == "levels" else _info_maths_prev(P, age)

# ---------------- added 20 Nov 2026: gtimeline (2000-2026 axis + list of countries ticked off) ----------------
def info_gtimeline(P, age):
    """{"type":"gtimeline","year":2003.2,"prev":2001.9,"note":"...","done":["Iraq"],"mark":["Lubnan"],
        "countries":[...7...],"window":true,"events":[2000,2001.7,...]}"""
    im = Image.new("RGBA", (CW, CH), PANEL_BG); d = ImageDraw.Draw(im)
    a, b, x0, x1, y = P.get("start", 2000), P.get("end", 2026), 70, 890, 168
    X = lambda yr: x0 + (x1 - x0) * (yr - a) / (b - a)
    fi = lambda sz, w=700: F(FONTMAP.get("inter", "inter"), sz, w)
    if P.get("window"):                                   # the claimed 5-year window, Nov 2001 to Nov 2006
        k = ease_out(age / 0.8) if P.get("window") == "grow" else 1
        d.rectangle([X(2001.85), y - 22, X(2001.85) + (X(2006.85) - X(2001.85)) * k, y + 22], fill=fade(GOLD, 0.35))
        if k > 0.5: d.text(((X(2001.85) + X(2006.85)) / 2, y + 40), "5 tahun", font=fi(28), fill=GOLD, anchor="mt")
    d.line([(x0, y), (x1, y)], fill=MUTED, width=6)
    for yr in (2000, 2005, 2010, 2015, 2020, 2026):
        d.line([(X(yr), y - 12), (X(yr), y + 12)], fill=MUTED, width=4)
        if not (P.get("window") and yr == 2005): d.text((X(yr), y + 30), str(yr), font=fi(26, 600), fill=MUTED, anchor="mt")
    for ev in P.get("events", []): d.ellipse([X(ev) - 9, y - 9, X(ev) + 9, y + 9], fill=FG)
    yr = P.get("year", a); pv = P.get("prev", yr); cur = pv + (yr - pv) * ease_out(age / 0.9)
    cx = X(cur); d.ellipse([cx - 17, y - 17, cx + 17, y + 17], fill=RED)
    lab = P.get("label", str(int(yr)))
    tw = text_w(F(FONTMAP.get("anton", "anton"), 60), lab); lx = min(max(cx, 20 + tw / 2), CW - 20 - tw / 2)
    d.text((lx, y - 34), lab, font=F(FONTMAP.get("anton", "anton"), 60), fill=RED, anchor="md")
    note = P.get("note", "")
    if note:
        k = ease_out((age - 0.4) / 0.5); sz = 50
        rows = note.split("|")
        while sz > 30 and max(text_w(F(FONTMAP.get("lora", "lora"), sz, 700), r) for r in rows) > 880: sz -= 2
        for j, r in enumerate(rows):
            d.text((CW / 2, 300 + (j - (len(rows) - 1) / 2) * sz * 1.25), r, font=F(FONTMAP.get("lora", "lora"), sz, 700), fill=fade(FG, k), anchor="mm")
    cs = P.get("countries", ["Iraq", "Syria", "Lubnan", "Libya", "Somalia", "Sudan", "Iran"])
    done, mark = set(P.get("done", [])), P.get("mark", [])
    cw, gap = 118, 10; tot = len(cs) * cw + (len(cs) - 1) * gap; sx = (CW - tot) / 2; cy0, cy1 = 420, 486
    for j, c in enumerate(cs):
        bx = sx + j * (cw + gap)
        if c in mark:
            q = ease_out((age - P.get("mark_at", 0.9) - 0.35 * mark.index(c)) / 0.4)
        else:
            q = 1.0 if c in done else 0.0
        if q > 0:
            grow = 1 + 0.12 * math.sin(min(1, q) * math.pi) if c in mark else 1
            pad = (grow - 1) * 30
            d.rounded_rectangle([bx - pad, cy0 - pad, bx + cw + pad, cy1 + pad], radius=16, fill=RED if c in mark else FG)
            d.text((bx + cw / 2, (cy0 + cy1) / 2), c, font=fi(26), fill=CREAM_ON, anchor="mm")
        else:
            d.rounded_rectangle([bx, cy0, bx + cw, cy1], radius=16, outline=MUTED, width=3)
            d.text((bx + cw / 2, (cy0 + cy1) / 2), c, font=fi(26, 600), fill=MUTED, anchor="mm")
    return im

CREAM_ON = (247, 241, 232, 255)
MATHS_TYPES.add("gtimeline")
_info_maths_prev2 = info_maths
def info_maths(P, age):
    return info_gtimeline(P, age) if P["type"] == "gtimeline" else _info_maths_prev2(P, age)

# ---------------- added 25 Nov 2026: chess, growth, cross (compounding episode) ----------------
def _fi(sz, w=700): return F(FONTMAP.get("inter", "inter"), sz, w)
def _fa(sz): return F(FONTMAP.get("anton", "anton"), sz)

def info_compound2(P, age):
    t = P["type"]; im = Image.new("RGBA", (CW, CH), PANEL_BG); d = ImageDraw.Draw(im)
    if t == "chess":
        # {"type":"chess","start":0.5,"dur":6}  squares light up 1..64, faster and faster
        st, dur = P.get("start", 0.5), P.get("dur", 6.0); q = max(0.0, min(1.0, (age - st) / dur))
        n = int(round(64 * q ** 1.6)); s = 60; x0 = 20; y0 = (CH - 8 * s) / 2
        for k in range(64):
            r, c = divmod(k, 8); x = x0 + c * s; y = y0 + r * s
            base = DIM if (r + c) % 2 else (DIM[0], DIM[1], DIM[2], 120)
            d.rectangle([x, y, x + s - 2, y + s - 2], fill=(GOLD if k < n else base))
        sq = max(1, n); grains = 2 ** (sq - 1)
        tx = x0 + 8 * s + 40; cx = tx + (CW - tx) / 2
        d.text((cx, 120), f"Petak {sq}", font=_fi(54, 800), fill=FG, anchor="mm")
        _sup(d, cx, 230, "2", str(sq - 1), 140, GOLD)
        txt = f"{grains:,}" if grains < 10 ** 7 else f"{grains:.1e}".replace("e+", " × 10^")
        d.text((cx, 330), txt + " butir", font=_fi(45, 700), fill=FG, anchor="mm")
        if n >= 64:
            d.text((cx, 420), "Jumlah ≈ 18 kuintilion", font=_fi(45, 800), fill=GOLD, anchor="mm")
            d.text((cx, 465), "beras dunia tak cukup", font=_fi(40, 600), fill=MUTED, anchor="mm")
    elif t == "growth":
        # {"type":"growth","years":35,"r":0.06,"morph_at":6,"draw":3,"formula_at":...}
        Y, r = P.get("years", 35), P.get("r", 0.06); st = P.get("start", 0.3)
        dq = max(0.0, min(1.0, (age - st) / P.get("draw", 3.0)))
        m = 0.0 if P.get("morph_at") is None else ease_out(max(0.0, min(1.0, (age - P["morph_at"]) / 1.2)))
        L, R, T, B = 70, 30, 150, 80; W, H = CW - L - R, CH - T - B
        d.line([(L, T), (L, T + H), (L + W, T + H)], fill=MUTED, width=3)
        vmax = (1 + r) ** Y
        def yv(v):
            lin = (v - 1) / (vmax - 1); lg = math.log(v) / math.log(vmax)
            return T + H - H * ((1 - m) * lin + m * lg)
        pts = [(L + W * k / Y, yv((1 + r) ** k)) for k in range(0, int(Y * dq) + 1)]
        if len(pts) > 1: d.line(pts, fill=GOLD, width=10, joint="curve")
        d.text((L + W, T + H + 34), f"{Y} tahun", font=_fi(37, 700), fill=MUTED, anchor="rm")
        d.text((L - 14, T + H), "P", font=_fi(35, 600), fill=MUTED, anchor="rm")
        top = "skala biasa" if m < 0.5 else "skala log"
        d.text((L + 10, T - 6), top, font=_fi(37, 700), fill=MUTED, anchor="ls")
        fy = 60
        if m < 0.5:
            fb = _fa(78); xs = CW / 2 - 200
            d.text((xs, fy), "A = P (1 + r)", font=fb, fill=FG, anchor="lm")
            d.text((xs + text_w(fb, "A = P (1 + r)") + 6, fy - 20), "t", font=_fa(44), fill=FG, anchor="lm")
        else:
            d.text((CW / 2, fy), "ln A = ln P + t · ln(1 + r)", font=_fa(72), fill=FG, anchor="mm")
        if P.get("rule_at") is not None and age > P["rule_at"]:
            q = ease_out((age - P["rule_at"]) / 0.5)
            d.rounded_rectangle([CW - 420, T + 10, CW - 30, T + 110], radius=16, fill=(0, 0, 0, int(90 * q)))
            d.text((CW - 225, T + 60), "berganda: 72 ÷ r", font=_fi(43, 800), fill=GOLD, anchor="mm")
    elif t == "cross":
        # {"type":"cross","C":6000,"r":0.06,"years":15,"start":0.3,"pace":0.35}
        C, r, Y = P.get("C", 6000), P.get("r", 0.06), P.get("years", 15)
        shown = int(max(0, age - P.get("start", 0.3)) / P.get("pace", 0.35))
        L, R, T, B = 70, 30, 60, 80; W, H = CW - L - R, CH - T - B
        b = 0; divs = []
        for k in range(1, Y + 1):
            b = b * (1 + r) + C; divs.append(b * r)      # dividend the balance earns after year k
        vmax = max(max(divs), C) * 1.15; bw = W / Y
        yC = T + H - H * C / vmax
        for k in range(min(shown, Y)):
            v = divs[k]; x = L + k * bw; over = v > C
            d.rectangle([x + 6, T + H - H * v / vmax, x + bw - 6, T + H], fill=(RED if over else FG))
            if (k + 1) % 3 == 0 or k == 0: d.text((x + bw / 2, T + H + 28), str(k + 1), font=_fi(32, 600), fill=MUTED, anchor="mm")
        d.line([(L, yC), (L + W, yC)], fill=MUTED, width=4)
        d.text((L + 6, yC - 26), f"Simpanan setahun RM{C:,}", font=_fi(37, 800), fill=MUTED, anchor="lm")
        d.text((L, T - 24), "Dividen setahun", font=_fi(37, 700), fill=FG, anchor="lm")
        d.text((L + W, T + H + 60), "tahun", font=_fi(32, 600), fill=MUTED, anchor="rm")
        k12 = next((k for k in range(Y) if divs[k] > C), None)
        if k12 is not None and shown > k12:
            x = L + k12 * bw + bw / 2
            d.text((x - 10, T + 55), f"Tahun {k12 + 1}: titik silang", font=_fi(40, 800), fill=RED, anchor="rm")
    elif t == "plan":
        # {"type":"plan","age":25,"stop":40,"cross":37,"end":60,"C":13396,"r":0.06,"draw":4,"start":0.3}
        a0, stop, cr, a1, C, r = P["age"], P["stop"], P["cross"], P["end"], P["C"], P.get("r", 0.06)
        dq = max(0.0, min(1.0, (age - P.get("start", 0.3)) / P.get("draw", 4.0)))
        L, R, T, B = 120, 40, 50, 80; W, H = CW - L - R, CH - T - B
        bal = [0.0]; b = 0
        for k in range(1, a1 - a0 + 1):
            b = b * (1 + r) + (C if a0 + k <= stop else 0); bal.append(b)
        vmax = bal[-1] * 1.05; X = lambda a: L + W * (a - a0) / (a1 - a0); Yv = lambda v: T + H - H * v / vmax
        d.line([(L, T), (L, T + H), (L + W, T + H)], fill=MUTED, width=3)
        n = int((a1 - a0) * dq)
        if P.get("keys"):                        # [[time, age], ...] piecewise reveal
            ks = P["keys"]; ag = ks[0][1] if age <= ks[0][0] else ks[-1][1]
            for (t0, g0), (t1, g1) in zip(ks, ks[1:]):
                if t0 <= age <= t1: ag = g0 + (g1 - g0) * (age - t0) / (t1 - t0)
            n = int(round(ag - a0))
        for k in range(n):
            col = FG if a0 + k + 1 <= stop else GOLD
            d.line([(X(a0 + k), Yv(bal[k])), (X(a0 + k + 1), Yv(bal[k + 1]))], fill=col, width=10)
        for a in (a0, cr, stop, a1):
            d.text((X(a), T + H + 30), str(a), font=_fi(35, 700), fill=MUTED, anchor="mm")
        for a, lab, col, dy in ((cr, "titik silang", RED, 0), (stop, "berhenti tambah", FG, 40)):
            if a - a0 <= n:
                d.ellipse([X(a) - 9, Yv(bal[a - a0]) - 9, X(a) + 9, Yv(bal[a - a0]) + 9], fill=col)
                d.text((X(a) - 14, Yv(bal[a - a0]) - 30 - dy), lab, font=_fi(35, 800), fill=col, anchor="rm" if a == cr else "lm")
        for v in (250000, 500000, 750000, 1000000):
            if v <= vmax: d.text((L - 12, Yv(v)), f"{v // 1000}k" if v < 1e6 else "1j", font=_fi(32, 600), fill=MUTED, anchor="rm")
        if n >= a1 - a0:
            d.text((X(a1) - 30, Yv(bal[-1]) + 10), "RM" + f"{bal[-1] / 1e6:.1f}".rstrip("0").rstrip(".") + " juta", font=_fi(48, 800), fill=GOLD, anchor="rm")
            d.text((X(stop) + 14, T + H - 26), f"simpan RM{C / 12:,.0f}/bln", font=_fi(32, 700), fill=FG, anchor="lm")
    return im

MATHS_TYPES.update({"chess", "growth", "cross", "plan"})
_info_maths_prev3 = info_maths
def info_maths(P, age):
    return info_compound2(P, age) if P["type"] in {"chess", "growth", "cross", "plan"} else _info_maths_prev3(P, age)

# ---------------- added 26 Nov 2026: foil, freqscale, standing, eye (Hantu 19 Hz) ----------------
def info_hantu(P, age):
    t = P["type"]; im = Image.new("RGBA", (CW, CH), PANEL_BG); d = ImageDraw.Draw(im)
    fi = lambda s, w=700: F(FONTMAP.get("inter", "inter"), s, w)
    if t == "foil":
        # {"type":"foil","start":3.0}  bench vice + fencing blade; shakes after start
        on = age >= P.get("start", 1e9); q = max(0.0, min(1.0, (age - P.get("start", 0)) / 0.8)) if on else 0
        vx, vy = 90, 280
        d.rectangle([vx - 60, vy - 80, vx + 60, vy + 80], fill=MUTED)            # vice jaws
        d.rectangle([vx - 70, vy + 70, vx + 70, vy + 110], fill=MUTED)         # base
        L = 700; amp = 70 * q
        for k, a in enumerate((0.25, 0.55, 1.0)):
            ph = math.sin(age * 2 * math.pi * 3.1 + k * 2.0)
            pts = [(vx + 50 + x, vy + amp * ph * (x / L) ** 2) for x in range(0, L + 1, 10)]
            col = (FG[0], FG[1], FG[2], int(255 * (a if q > 0 else (1.0 if k == 2 else 0))))
            if col[3]: d.line(pts, fill=col, width=11)
        if q == 0:
            d.text((vx + 50 + L / 2, vy - 120), "pedang di ragum", font=fi(56), fill=MUTED, anchor="mm")
        else:
            d.text((vx + 50 + L / 2, vy - 140), "bergetar sendiri", font=fi(64, 800), fill=RED, anchor="mm")
            d.text((vx + 50 + L / 2, vy + 170), "tiada siapa sentuh", font=fi(50, 600), fill=MUTED, anchor="mm")
    elif t == "freqscale":
        # {"type":"freqscale","start":0.3,"mark_at":...}
        L, R, Y = 60, 100, 300; W = CW - L - R
        X = lambda f: L + W * (math.log10(f) - 0) / 5.0          # 1 Hz .. 100 kHz
        q = max(0.0, min(1.0, (age - P.get("start", 0.3)) / 1.0))
        d.rectangle([X(20), Y - 60, X(20) + (X(20000) - X(20)) * q, Y + 60], fill=(FG[0], FG[1], FG[2], 70))
        d.rectangle([X(1), Y - 60, X(1) + (X(20) - X(1)) * q, Y + 60], fill=(RED[0], RED[1], RED[2], 70))
        d.line([(L, Y + 60), (L + W, Y + 60)], fill=MUTED, width=3)
        for f, lab in ((1, "1"), (20, "20"), (100, "100"), (1000, "1k"), (20000, "20k"), (100000, "100k")):
            d.line([(X(f), Y + 60), (X(f), Y + 74)], fill=MUTED, width=3)
            d.text((X(f), Y + 100), lab, font=fi(44, 700 if f in (20, 20000) else 500), fill=FG if f in (20, 20000) else MUTED, anchor="mm")
        d.text((L + W, Y + 140), "hertz (Hz)", font=fi(39, 600), fill=MUTED, anchor="rm")
        if q > 0.5:
            d.text(((X(20) + X(20000)) / 2, Y), "boleh didengar", font=fi(56, 800), fill=FG, anchor="mm")
            d.text(((X(1) + X(20)) / 2, Y - 100), "infrabunyi", font=fi(53, 800), fill=RED, anchor="mm")
        if P.get("mark_at") is not None and age >= P["mark_at"]:
            xm = X(18.98)
            d.line([(xm, Y - 80), (xm, Y + 60)], fill=RED, width=6)
            d.text((xm + 12, Y - 190), "kipas: 18.98 Hz", font=fi(56, 800), fill=RED, anchor="lm")
    elif t == "standing":
        # {"type":"standing","start":0.3,"math_at":...}  9 m room, half-wave standing wave
        L, R, T, B = 110, 60, 150, 130; W, H = CW - L - R, CH - T - B; cy = T + H / 2
        d.rectangle([L, T, L + W, T + H], outline=MUTED, width=4)
        # fan at left wall
        fx, fy = L - 40, cy
        for k in range(3):
            a = age * 9 + k * 2.094
            d.line([(fx, fy), (fx + 44 * math.cos(a), fy + 44 * math.sin(a))], fill=FG, width=12)
        d.ellipse([fx - 8, fy - 8, fx + 8, fy + 8], fill=FG)
        q = max(0.0, min(1.0, (age - P.get("start", 0.3)) / 1.0))
        A = (H / 2 - 20) * q
        for k in range(5):
            c = math.cos(age * 2 * math.pi * 0.9 + k * 0.6)
            pts = [(L + x, cy - A * c * math.sin(math.pi * x / W)) for x in range(0, int(W) + 1, 8)]
            d.line(pts, fill=(RED[0], RED[1], RED[2], 255 if k == 0 else 90), width=8 if k == 0 else 4)
        d.line([(L, T + H + 40), (L + W, T + H + 40)], fill=FG, width=3)
        d.text((L + W / 2, T + H + 75), "9 m = ½ panjang gelombang", font=fi(47, 800), fill=FG, anchor="mm")
        if P.get("math_at") is not None and age >= P["math_at"]:
            d.text((L + W / 2, T - 55), "343 ÷ 18.98 ≈ 18 m", font=fi(64, 800), fill=RED, anchor="mm")
    elif t == "eye":
        # {"type":"eye","start":0.3,"ghost_at":...}
        cx, cy, rw, rh = CW * 0.36, CH * 0.42, 240, 145
        q = max(0.0, min(1.0, (age - P.get("start", 0.3)) / 0.8))
        offs = [0] if q == 0 else [-14 * q, -7 * q, 0, 7 * q, 14 * q]
        for k, o in enumerate(offs):
            al = 255 if o == 0 else 70
            d.ellipse([cx + o - rw, cy - rh, cx + o + rw, cy + rh], outline=(FG[0], FG[1], FG[2], al), width=7)
            d.ellipse([cx + o - 90, cy - 90, cx + o + 90, cy + 90], fill=(MUTED[0], MUTED[1], MUTED[2], al))
            d.ellipse([cx + o - 36, cy - 36, cx + o + 36, cy + 36], fill=(FG[0], FG[1], FG[2], al))
        if q > 0:
            d.text((cx, cy + rh + 70), "bola mata bergetar ≈ 18 Hz", font=fi(50, 800), fill=RED, anchor="mm")
        if P.get("ghost_at") is not None and age >= P["ghost_at"]:
            g = min(1.0, (age - P["ghost_at"]) / 1.5); gx, gy = CW * 0.82, CH * 0.45; al = int(110 * g)
            gl = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
            gd.ellipse([gx - 38, gy - 150, gx + 38, gy - 70], fill=(120, 120, 120, al))
            gd.rounded_rectangle([gx - 70, gy - 70, gx + 70, gy + 150], radius=60, fill=(120, 120, 120, al))
            gl = gl.filter(ImageFilter.GaussianBlur(10)); im.alpha_composite(gl)
            d.text((gx, gy - 200), "di hujung mata?", font=fi(44, 700), fill=MUTED, anchor="mm")
    return im

MATHS_TYPES.update({"foil", "freqscale", "standing", "eye"})
_info_maths_prev4 = info_maths
def info_maths(P, age):
    return info_hantu(P, age) if P["type"] in {"foil", "freqscale", "standing", "eye"} else _info_maths_prev4(P, age)

# ---------------- added 30 Nov 2026: quantum episode (rsa, qubits, harvest) ----------------
def info_kuantum(P, age):
    t = P["type"]; im = Image.new("RGBA", (CW, CH), PANEL_BG); d = ImageDraw.Draw(im)
    fi = lambda s, w=700: F(FONTMAP.get("inter", "inter"), s, w)
    fa = lambda s: F(FONTMAP.get("anton", "anton"), s)
    if t == "rsa":
        # {"type":"rsa","mul_at":a,"rev_at":b}  p x q -> N easy (gold), N -> p x q hard (red)
        ma, ra = P.get("mul_at", 0.5), P.get("rev_at", 99)
        q1 = ease_out((age - ma) / 0.8) if age > ma else 0
        y1, y2 = 150, 380
        d.text((160, y1), "p × q", font=fa(92), fill=FG if q1 else MUTED, anchor="mm")
        if q1:
            x0, x1 = 300, 300 + 300 * q1
            d.line([(x0, y1), (x1, y1)], fill=FG, width=10); d.polygon([(x1 + 22, y1), (x1 - 6, y1 - 20), (x1 - 6, y1 + 20)], fill=FG)
            if q1 > 0.95:
                d.text((800, y1), "N", font=fa(110), fill=FG, anchor="mm")
                d.text((450, y1 - 60), "mudah", font=fi(52, 800), fill=FG, anchor="mm")
        if age > ra:
            q2 = ease_out((age - ra) / 0.8)
            d.text((800, y2), "N", font=fa(110), fill=FG, anchor="mm")
            x0, x1 = 660, 660 - 300 * q2
            d.line([(x0, y2), (x1, y2)], fill=RED, width=10); d.polygon([(x1 - 22, y2), (x1 + 6, y2 - 20), (x1 + 6, y2 + 20)], fill=RED)
            if q2 > 0.95:
                d.text((160, y2), "p × q ?", font=fa(92), fill=RED, anchor="mm")
                d.text((510, y2 + 75), "berbilion tahun", font=fi(52, 800), fill=RED, anchor="mm")
    elif t == "qubits":
        # {"type":"qubits","at":[t2012,t2019,t2025],"today_at":t}  log-scale bars, 100 .. 1e9 qubits
        rows = [("2012", 1e9, "1 bilion"), ("2019", 2e7, "20 juta"), ("2025", 1e6, "1 juta")]
        at = P.get("at") or [0.5, 2.0, 3.5]; L, R = 170, CW - 40; lo, hi = 2, 9
        X = lambda v: L + (R - L) * (math.log10(v) - lo) / (hi - lo)
        top, rh = 20, 115
        for i, (yr, v, lab) in enumerate(rows):
            y = top + i * rh + rh / 2; q = ease_out((age - at[i]) / 0.7) if age > at[i] else 0
            d.text((10, y), yr, font=fi(52, 800), fill=FG if q else DIM, anchor="lm")
            d.rounded_rectangle([L, y - 26, R, y + 26], radius=20, fill=DIM)
            if q:
                xe = L + (X(v) - L) * q
                d.rounded_rectangle([L, y - 26, max(L + 40, xe), y + 26], radius=20, fill=FG)
                if q > 0.9:
                    tw = text_w(fi(46, 800), lab)
                    if xe - L > tw + 40: d.text((xe - 18, y), lab, font=fi(46, 800), fill=INK_ON, anchor="rm")
                    else: d.text((xe + 14, y), lab, font=fi(46, 800), fill=FG, anchor="lm")
        ya = top + 3 * rh + 30
        d.line([(L, ya), (R, ya)], fill=MUTED, width=3)
        for v, lab in ((1e2, "100"), (1e3, "1 ribu"), (1e6, "1 juta")):
            d.line([(X(v), ya), (X(v), ya + 12)], fill=MUTED, width=3)
            d.text((X(v), ya + 38), lab, font=fi(38, 700), fill=MUTED, anchor="mm")
        d.line([(R, ya), (R, ya + 12)], fill=MUTED, width=3); d.text((R, ya + 38), "1 bilion", font=fi(38, 700), fill=MUTED, anchor="rm")
        d.text((R, ya + 80), "qubit diperlukan", font=fi(40, 700), fill=MUTED, anchor="rm")
        ta = P.get("today_at")
        if ta is not None and age > ta:
            q = ease_out((age - ta) / 0.6); x0, x1 = X(100), X(1000)
            d.rectangle([x0, top, x0 + (x1 - x0) * q, ya], fill=(RED[0], RED[1], RED[2], 110))
            if q > 0.9: d.text((x1 + 14, ya - 30), "mesin hari ini", font=fi(48, 800), fill=RED, anchor="lm")
    elif t == "harvest":
        # {"type":"harvest","store_at":a,"open_at":b}  locked files go into a vault; +10 years later they open
        sa, oa = P.get("store_at", 0.5), P.get("open_at", 99)
        vx0, vy0, vx1, vy1 = 600, 110, 900, 440
        d.rounded_rectangle([vx0, vy0, vx1, vy1], radius=24, outline=FG, width=6)
        d.text(((vx0 + vx1) / 2, vy0 - 45), "simpanan", font=fi(46, 700), fill=MUTED, anchor="mm")
        opened = age > oa; qo = ease_out((age - oa) / 0.6) if opened else 0
        for k in range(3):
            st = sa + k * 0.5; q = ease_out((age - st) / 0.8) if age > st else 0
            tx, ty = 660 + k * 90, 300
            x = 90 + (tx - 90) * q; y = 160 + k * 110 + (ty - 160 - k * 110) * q
            d.rounded_rectangle([x - 32, y - 10, x + 32, y + 50], radius=8, fill=FG)
            lift = 26 * qo
            d.arc([x - 22, y - 46 - lift, x + 22, y - 2 - lift], 180, 360, fill=FG, width=9)
            d.line([(x - 22, y - 24 - lift), (x - 22, y - 8 if not opened else y - 24 - lift + 10)], fill=FG, width=9)
            d.line([(x + 22, y - 24 - lift), (x + 22, y - 8)], fill=FG, width=9) if not opened else None
        if opened and qo > 0.5:
            d.text((300, 300), "+10 tahun", font=fa(96), fill=RED, anchor="mm")
            d.text((300, 400), "kunci dibuka", font=fi(54, 800), fill=RED, anchor="mm")
        elif age > sa + 1.5:
            d.text((300, 300), "dicuri hari ini", font=fi(56, 800), fill=FG, anchor="mm")
    return im

MATHS_TYPES.update({"rsa", "qubits", "harvest"})
_info_maths_prev5 = info_maths
def info_maths(P, age):
    return info_kuantum(P, age) if P["type"] in {"rsa", "qubits", "harvest"} else _info_maths_prev5(P, age)

# ---------------- added 1 Dec 2026: Sungai Batu furnace episode (thermo, bloom, tuyere, myth) ----------------
def info_relau(P, age):
    t = P["type"]; im = Image.new("RGBA", (CW, CH), PANEL_BG); d = ImageDraw.Draw(im)
    fi = lambda s, w=700: F(FONTMAP.get("inter", "inter"), s, w)
    fa = lambda s: F(FONTMAP.get("anton", "anton"), s)
    q = lambda at, dur=0.7: (ease_out((age - at) / dur) if age > at else 0)
    if t == "thermo":
        # {"type":"thermo","iron_at":a,"furnace_at":b}  scale 0..1600 C
        L, R = 60, CW - 60; X = lambda v: L + (R - L) * v / 1600
        y = 250
        d.rounded_rectangle([L, y - 34, R, y + 34], radius=30, fill=DIM)
        qf = q(P.get("furnace_at", 99), 1.0)
        if qf:
            xe = L + (X(1200) - L) * qf
            d.rounded_rectangle([L, y - 34, max(L + 60, xe), y + 34], radius=30, fill=FG)
            if qf > 0.9:
                d.text((X(1200) + 10, y - 62), "relau ~1,200°C", font=fi(46, 800), fill=FG, anchor="rm")
        qi = q(P.get("iron_at", 99), 0.5)
        if qi:
            xi = X(1538)
            d.line([(xi, y - 90), (xi, y + 90)], fill=RED, width=8)
            d.text((xi, y + 130), "besi cair 1,538°C", font=fi(46, 800), fill=RED, anchor="rm" if xi > CW - 250 else "mm")
        for v in (0, 500, 1000):
            d.text((X(v), y + 60), f"{v:,}", font=fi(34, 600), fill=MUTED, anchor="mm")
        if qf > 0.95 and qi:
            d.text((CW / 2, 70), "tak cukup panas untuk mencair", font=fi(50, 800), fill=RED, anchor="mm")
    elif t == "bloom":
        # {"type":"bloom","at":[ore, co, iron, slag]}
        at = P.get("at") or [0.3, 1.5, 3.0, 4.5]
        def box(x, y, w, h, label, col, qq, sub=None):
            if not qq: return
            a = int(255 * qq)
            d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], radius=22, outline=col + (a,) if len(col) == 3 else col, width=6)
            d.text((x, y - (16 if sub else 0)), label, font=fi(44, 800), fill=col, anchor="mm")
            if sub: d.text((x, y + 30), sub, font=fi(30, 600), fill=MUTED, anchor="mm")
        def arrow(x0, y0, x1, y1, qq, col):
            if not qq: return
            xe, ye = x0 + (x1 - x0) * qq, y0 + (y1 - y0) * qq
            d.line([(x0, y0), (xe, ye)], fill=col, width=8)
            if qq > 0.95:
                ang = math.atan2(y1 - y0, x1 - x0); s = 22
                d.polygon([(x1, y1), (x1 - s * math.cos(ang - 0.5), y1 - s * math.sin(ang - 0.5)), (x1 - s * math.cos(ang + 0.5), y1 - s * math.sin(ang + 0.5))], fill=col)
        box(150, 150, 280, 120, "Bijih besi", FG, q(at[0]), "hematit, magnetit")
        box(150, 340, 280, 120, "Arang", FG, q(at[0]), "karbon")
        arrow(290, 340, 390, 260, q(at[1]), FG); arrow(290, 150, 390, 230, q(at[1]), FG)
        box(480, 245, 170, 100, "Gas CO", RED, q(at[1] + 0.3))
        if q(at[1] + 0.3) > 0.9: d.text((480, 330), "tarik oksigen", font=fi(32, 700), fill=RED, anchor="mm")
        arrow(565, 220, 685, 150, q(at[2]), FG)
        box(815, 140, 260, 120, "Besi span", FG, q(at[2] + 0.3), "pepejal")
        arrow(565, 270, 685, 350, q(at[3]), MUTED)
        box(815, 360, 260, 120, "Sanga", MUTED, q(at[3] + 0.3), "cair, keluar")
    elif t == "tuyere":
        # {"type":"tuyere","dims_at":a,"blow_at":b}
        # furnace (right), clay pipe (middle), bellows (left)
        fx0, fx1, fy0, fy1 = 640, 900, 70, 470
        d.polygon([(fx0 + 30, fy0), (fx1 - 30, fy0), (fx1, fy1), (fx0, fy1)], outline=FG, fill=None, width=8)
        d.text(((fx0 + fx1) / 2, fy0 - 35), "relau", font=fi(40, 700), fill=MUTED, anchor="mm")
        blow = age > P.get("blow_at", 99)
        fl = 1.0 + (0.35 * (0.5 + 0.5 * math.sin(age * 6)) if blow else 0)
        cx, cy = (fx0 + fx1) / 2, fy1 - 70
        for k, (col, r) in enumerate(((RED, 95), (GOLD, 60))):
            rr = r * fl
            d.polygon([(cx - rr * 0.8, cy + 30), (cx, cy - rr * 1.6), (cx + rr * 0.8, cy + 30)], fill=col)
        py = fy1 - 90; px0, px1 = 300, fx0 + 40
        d.rounded_rectangle([px0, py - 26, px1, py + 26], radius=14, fill=(176, 120, 82, 255))
        d.ellipse([px1 - 12, py - 14, px1 + 16, py + 14], fill=PANEL_BG)
        # bellows
        bx0, bx1 = 40, 280; sq = (0.5 + 0.5 * math.sin(age * 6)) if blow else 0
        h = 120 - 50 * sq
        d.polygon([(bx0, py - h), (bx1, py - 26), (bx1, py + 26), (bx0, py + h)], outline=FG, width=6)
        d.text(((bx0 + bx1) / 2, py + 110), "pam angin", font=fi(38, 700), fill=MUTED, anchor="mm")
        d.text(((px0 + px1) / 2, py + 75), "tuyere", font=fi(46, 800), fill=FG, anchor="mm")
        if age > P.get("dims_at", 99):
            qd = q(P["dims_at"], 0.6)
            d.line([(px0, py - 70), (px0 + (px1 - px0) * qd, py - 70)], fill=RED, width=4)
            if qd > 0.9:
                d.text(((px0 + px1) / 2, py - 110), "~27 cm", font=fi(40, 800), fill=RED, anchor="mm")
        if blow:
            for k in range(4):
                x = px0 + ((age * 260 + k * 90) % (px1 - px0))
                d.polygon([(x + 18, py), (x - 6, py - 12), (x - 6, py + 12)], fill=PANEL_BG)
            d.text((cx, fy0 + 60), "suhu naik", font=fi(44, 800), fill=RED, anchor="mm")
    elif t == "myth":
        # {"type":"myth","strike_at":a,"facts_at":[t1,t2,t3,t4]}
        d.text((CW / 2, 80), "2 juta relau?", font=fa(88), fill=FG, anchor="mm")
        qs = q(P.get("strike_at", 99), 0.5)
        if qs:
            tw = text_w(fa(88), "2 juta relau?")
            d.line([(CW / 2 - tw / 2 - 10, 85), (CW / 2 - tw / 2 - 10 + (tw + 20) * qs, 85)], fill=RED, width=12)
        facts = [("2 juta = anggaran tuyere", RED), ("101 tuyere lengkap", FG), ("100,000+ serpihan", FG), ("Relau: 2-3 sisa setiap bengkel", FG)]
        fa_ = P.get("facts_at") or [99] * 4
        for i, (txt, col) in enumerate(facts):
            qq = q(fa_[i], 0.5)
            if qq:
                y = 190 + i * 80 + 20 * (1 - qq)
                d.text((CW / 2, y), txt, font=fi(52, 800), fill=col, anchor="mm")
    return im

MATHS_TYPES.update({"thermo", "bloom", "tuyere", "myth"})
_info_maths_prev6 = info_maths
def info_maths(P, age):
    return info_relau(P, age) if P["type"] in {"thermo", "bloom", "tuyere", "myth"} else _info_maths_prev6(P, age)

# ---------------- added 2 Dec 2026: Pekan Kecil series map (peta) ----------------
_PETA = None
def info_peta(P, age):
    """{"type":"peta","town":"Gunung Semanggol","sub":"Kerian, Perak","lat":5.0,"lon":100.64,"dot_at":0.4}"""
    global _PETA
    if _PETA is None:
        import json as _j
        _PETA = _j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "malaysia_lowres.json")))
    im = Image.new("RGBA", (CW, CH), PANEL_BG); d = ImageDraw.Draw(im)
    fi = lambda s, w=700: F(FONTMAP.get("inter", "inter"), s, w)
    fa = lambda s: F(FONTMAP.get("anton", "anton"), s)
    lon0, lat1, k, x0, y0 = 99.4, 7.0, 82.0, 0, 20
    X = lambda lon: x0 + (lon - lon0) * k
    Y = lambda lat: y0 + (lat1 - lat) * k
    for name, polys in _PETA.items():
        for poly in polys:
            pts = [(X(a), Y(b)) for a, b in poly]
            if name == "Malaysia":
                d.polygon(pts, fill=MUTED, outline=FG, width=4)
            else:
                d.polygon(pts, fill=None, outline=DIM, width=3)
    da = P.get("dot_at", 0.4)
    if age > da:
        q = ease_out((age - da) / 0.6)
        cx, cy = X(P["lon"]), Y(P["lat"])
        pr = 14 + 26 * ((age - da) % 1.4) / 1.4
        a = int(200 * (1 - ((age - da) % 1.4) / 1.4))
        d.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], outline=(RED[0], RED[1], RED[2], a), width=5)
        r = 13 * q
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
        if q > 0.6:
            lx, ly = 470, 170
            town = P.get("town", ""); sz = 76
            while sz > 40 and text_w(fa(sz), town) > CW - lx - 20: sz -= 4
            d.line([(cx + 16, cy), (lx - 16, ly)], fill=RED, width=4)
            d.text((lx, ly), town, font=fa(sz), fill=FG, anchor="lm")
            d.text((lx, ly + 75), P.get("sub", ""), font=fi(46, 700), fill=MUTED, anchor="lm")
    return im

MATHS_TYPES.update({"peta"})
_info_maths_prev7 = info_maths
def info_maths(P, age):
    return info_peta(P, age) if P["type"] == "peta" else _info_maths_prev7(P, age)


# ---------------- added 2 Dec 2026: real photo panel (free-licence, credited) ----------------
_PHOTO_CACHE = {}
def info_photo(P, age):
    """{"type":"photo","file":"photos/c04.jpg","label":"Gunung Semanggol hari ini","credit":"Foto: X, CC0 (Wikimedia Commons)","zoom":[1.0,1.08],"dur":10}"""
    path = os.path.join(P.get("_root", "."), P["file"])
    if path not in _PHOTO_CACHE:
        src = Image.open(path).convert("RGB"); w, h = src.size; r = max(CW * 1.12 / w, CH * 1.12 / h)
        _PHOTO_CACHE[path] = src.resize((int(w * r) + 1, int(h * r) + 1), Image.LANCZOS)
    big = _PHOTO_CACHE[path]; z0, z1 = P.get("zoom", [1.0, 1.08]); t = min(1.0, max(0.0, age / P.get("dur", 10)))
    z = z0 + (z1 - z0) * t; cw, ch = CW / z * (1 / 1.0), CH / z
    cx, cy = big.width / 2, big.height / 2
    box = (int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))
    im = big.crop(box).resize((CW, CH), Image.LANCZOS).convert("RGBA")
    d = ImageDraw.Draw(im)
    if P.get("label"):
        f = F(FONTMAP.get("inter", "inter"), 38, 800); tw = text_w(f, P["label"])
        d.rounded_rectangle([24, 24, 24 + tw + 36, 24 + 62], radius=14, fill=(0, 0, 0, 150))
        d.text((42, 55), P["label"], font=f, fill=(255, 255, 255, 255), anchor="lm")
    if P.get("credit"):
        f = F(FONTMAP.get("inter", "inter"), 22, 600); tw = text_w(f, P["credit"])
        d.rounded_rectangle([CW - tw - 40, CH - 44, CW - 14, CH - 12], radius=8, fill=(0, 0, 0, 140))
        d.text((CW - 27, CH - 28), P["credit"], font=f, fill=(255, 255, 255, 230), anchor="rm")
    return im

MATHS_TYPES.update({"photo"})
_info_maths_prev8 = info_maths
def info_maths(P, age):
    return info_photo(P, age) if P["type"] == "photo" else _info_maths_prev8(P, age)


# ---------------- added 2 Dec 2026: Cukai T20 episode (stack, stairs, kelapa, revenue, hbars, list) ----------------
def info_cukai(P, age):
    t = P["type"]; im = Image.new("RGBA", (CW, CH), PANEL_BG); d = ImageDraw.Draw(im)
    fi = lambda s, w=700: F(FONTMAP.get("inter", "inter"), s, w)
    fa = lambda s: F(FONTMAP.get("anton", "anton"), s)
    q = lambda at, dur=0.7: (ease_out((age - at) / dur) if age > at else 0)
    cols = {"accent": GOLD, "fg": FG, "muted": MUTED, "dim": DIM, "red": RED}
    def fit(s, size, maxw, w=800):
        while size > 22 and text_w(fi(size, w), s) > maxw: size -= 2
        return fi(size, w)
    if t == "stack":
        # {"type":"stack","rows":[{"label":"Cukai pendapatan","parts":[["B40",0.6,"muted","<1%"],...],"at":0.2}],"group":{"row":1,"parts":[0,1],"text":"RM62","at":3}}
        rows = P["rows"]; L, R = 40, CW - 40; rh = 210 if len(rows) > 1 else 300
        y0 = 70 if len(rows) > 1 else 160
        for i, row in enumerate(rows):
            qq = q(row.get("at", 0.2), 1.0)
            if not qq: continue
            y = y0 + i * rh
            d.text((L, y), row["label"], font=fi(40, 800), fill=FG, anchor="lm")
            tot = sum(p[1] for p in row["parts"]); x = L
            for j, part in enumerate(row["parts"]):
                name, v, c = part[0], part[1], part[2] if len(part) > 2 else "fg"
                w = (R - L) * v / tot * qq; col = cols.get(c, FG)
                if w > 1: d.rectangle([x, y + 34, x + w, y + 110], fill=col)
                txt = part[3] if len(part) > 3 else f"{v:g}%"
                if qq > 0.95:
                    if w > 130:
                        d.text((x + w / 2, y + 60), name, font=fi(32, 800), fill=INK_ON, anchor="mm")
                        d.text((x + w / 2, y + 94), txt, font=fi(28, 700), fill=INK_ON, anchor="mm")
                    else:
                        d.text((x + 6, y + 140), f"{name} {txt}", font=fi(28, 700), fill=col, anchor="lm")
                x += w
        g = P.get("group")
        if g and q(g.get("at", 99)):
            qg = q(g["at"], 0.5); row = rows[g["row"]]; tot = sum(p[1] for p in row["parts"])
            a = L + (R - L) * sum(p[1] for p in row["parts"][:g["parts"][0]]) / tot
            b = L + (R - L) * sum(p[1] for p in row["parts"][:g["parts"][-1] + 1]) / tot
            y = y0 + g["row"] * rh + 124
            d.line([(a + 4, y), (a + 4, y + 18), (b - 4, y + 18), (b - 4, y)], fill=RED, width=6)
            d.text(((a + b) / 2, y + 52), g["text"], font=fi(int(40 * (0.6 + 0.4 * qg)), 900), fill=RED, anchor="mm")
    elif t == "stairs":
        # {"type":"stairs","climb_at":0.5,"pace":0.35}  YA2025 resident rates
        bands = [("5k", 0), ("20k", 1), ("35k", 3), ("50k", 6), ("70k", 11), ("100k", 19), ("400k", 25), ("600k", 26), ("2j", 28), ("2j+", 30)]
        n = len(bands); L, R, B, T = 40, CW - 40, 470, 90; sw = (R - L) / n
        k = int(max(0, age - P.get("climb_at", 0.4)) / P.get("pace", 0.35)) + 1
        for i, (lab, rate) in enumerate(bands):
            h = 24 + (B - T - 24) * rate / 30; on = i < k
            d.rectangle([L + i * sw + 3, B - h, L + (i + 1) * sw - 3, B], fill=GOLD if on and i == min(k, n) - 1 else (FG if on else DIM))
            if on: d.text((L + i * sw + sw / 2, B - h - 26), f"{rate}%", font=fi(30, 800), fill=FG, anchor="mm")
            d.text((L + i * sw + sw / 2, B + 26), lab, font=fi(24, 600), fill=MUTED, anchor="mm")
        d.text((L, 36), P.get("title", "Kadar cukai ikut lapisan pendapatan setahun"), font=fi(30, 700), fill=MUTED, anchor="lm")
    elif t == "kelapa":
        # {"type":"kelapa","import_at":a,"zoom_at":b}  donut: 70% local, 30% import, then 98% of the import slice
        cx, cy, r = 240, 280, 190
        ql = q(0.2, 1.0)
        if ql:
            d.pieslice([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * 0.70 * ql, fill=FG)
        qi = q(P.get("import_at", 1.5), 0.8)
        if qi:
            d.pieslice([cx - r, cy - r, cx + r, cy + r], -90 + 252, -90 + 252 + 108 * qi, fill=GOLD)
        d.ellipse([cx - r * 0.5, cy - r * 0.5, cx + r * 0.5, cy + r * 0.5], fill=PANEL_BG if PANEL_BG[3] else (0, 0, 0, 0))
        X0 = 500
        def numlab(y, num, lab, col):
            d.text((X0, y), num, font=fa(80), fill=col, anchor="lm")
            d.text((X0 + text_w(fa(80), num) + 18, y + 6), lab, font=fi(40, 700), fill=col, anchor="lm")
        if ql > 0.9: numlab(95, "70%", "tempatan", FG)
        if qi > 0.9: numlab(205, "30%", "import", GOLD)
        qz = q(P.get("zoom_at", 99), 0.6)
        if qz:
            for j, (txt, col) in enumerate((("98% daripada 30% itu", FG), ("dari Indonesia", FG), ("= kira-kira 29%", RED), ("daripada semua kelapa", RED))):
                d.text((X0, 300 + j * 52), txt, font=fit(txt, 36, CW - X0 - 20, 800), fill=col, anchor="lm")
    elif t == "revenue":
        # {"type":"revenue","t20_at":a}  federal revenue 2025, RM bil
        parts = [("Syarikat", 97, GOLD), ("SST", 56, FG), ("Individu", 45, MUTED), ("Lain-lain", 138, DIM)]
        L, R, y = 40, CW - 40, 200; tot = 336; x = L; qq = q(0.2, 1.4)
        d.text((CW / 2, 70), "Hasil kerajaan persekutuan 2025: RM336 bil", font=fit("Hasil kerajaan persekutuan 2025: RM336 bil", 38, CW - 60), fill=FG, anchor="mm")
        for name, v, c in parts:
            w = (R - L) * v / tot * qq
            if w > 1: d.rectangle([x, y, x + w, y + 110], fill=c)
            if qq > 0.95:
                d.text((x + w / 2, y + 140), name, font=fi(28, 800), fill=FG, anchor="mm")
                d.text((x + w / 2, y + 176), f"RM{v}b", font=fi(28, 700), fill=MUTED, anchor="mm")
            if name == "Individu": xi = x
            x += w
        qt = q(P.get("t20_at", 99), 0.6)
        if qt:
            wt = (R - L) * 40 / tot
            d.rectangle([xi, y - 16, xi + wt, y + 126], outline=RED, width=7)
            d.text((xi + wt / 2, y - 50), "T20 ≈ 12%", font=fi(int(46 * (0.6 + 0.4 * qt)), 900), fill=RED, anchor="mm")
    elif t == "hbars":
        # {"type":"hbars","title":"...","rows":[["label",value,"accent","RM40b"],...],"at":[..]}
        rows = P["rows"]; mx = P.get("max") or max(r[1] for r in rows); at = P.get("at") or [0.2 + 0.5 * i for i in range(len(rows))]
        L, R = 40, CW - 40; top = 110 if P.get("title") else 50; rh = (CH - top - 20) / len(rows)
        if P.get("title"): d.text((CW / 2, 50), P["title"], font=fit(P["title"], 40, CW - 60), fill=FG, anchor="mm")
        for i, r in enumerate(rows):
            qq = q(at[i], 1.0)
            if not qq: continue
            y = top + i * rh; col = cols.get(r[2] if len(r) > 2 else "fg", FG)
            d.text((L, y + 22), r[0], font=fit(r[0], 36, R - L - 200), fill=FG, anchor="lm")
            w = max(8, (R - L - 210) * r[1] / mx * qq)
            d.rectangle([L, y + 50, L + w, y + 50 + min(80, rh - 70)], fill=col)
            val = r[3] if len(r) > 3 else f"{r[1]:g}"
            if qq > 0.9: d.text((L + w + 16, y + 50 + min(80, rh - 70) / 2), val, font=fi(44, 900), fill=col, anchor="lm")
    elif t == "list":
        # {"type":"list","title":"...","rows":[["Gaya hidup","RM2,500","buku, telefon, komputer, internet"],...],"at":[..],"foot":"...","foot_at":x}
        rows = P["rows"]; at = P.get("at") or [0.3 + 0.8 * i for i in range(len(rows))]
        if P.get("title"): d.text((CW / 2, 50), P["title"], font=fit(P["title"], 40, CW - 60), fill=FG, anchor="mm")
        for i, r in enumerate(rows):
            qq = q(at[i], 0.5)
            if not qq: continue
            y = 140 + i * 130 + 12 * (1 - qq)
            d.text((40, y), r[0], font=fi(46, 800), fill=FG, anchor="lm")
            d.text((CW - 40, y), r[1], font=fa(64), fill=GOLD, anchor="rm")
            if len(r) > 2: d.text((40, y + 46), r[2], font=fi(28, 600), fill=MUTED, anchor="lm")
        qf = q(P.get("foot_at", 99), 0.5)
        if qf: d.text((CW / 2, CH - 50), P.get("foot", ""), font=fit(P.get("foot", ""), 38, CW - 60, 900), fill=RED, anchor="mm")
    return im

MATHS_TYPES.update({"stack", "stairs", "kelapa", "revenue", "hbars", "list"})
_info_maths_prev9 = info_maths
def info_maths(P, age):
    return info_cukai(P, age) if P["type"] in {"stack", "stairs", "kelapa", "revenue", "hbars", "list"} else _info_maths_prev9(P, age)


# ---------------- added 3 Dec 2026: Malaysia Terpaling (tree ruler panel; peta with Borneo view) ----------------
def info_tree(P, age):
    """{"type":"tree","h":100.8,"label":"100.8 m","lidar_at":x,"climb_at":x,"climb_dur":6,"lines":[[104,"had ~104 m","band",6,at]]}"""
    im = Image.new("RGBA", (CW, CH), PANEL_BG); d = ImageDraw.Draw(im)
    fi = lambda s, w=700: F(FONTMAP.get("inter", "inter"), s, w)
    fa = lambda s: F(FONTMAP.get("anton", "anton"), s)
    q = lambda at, dur=0.7: (ease_out((age - at) / dur) if age > at else 0)
    top_m = P.get("top", 112); G, T = 505, 30; ppm = (G - T) / top_m
    Ym = lambda m: G - m * ppm
    # ruler
    RX = 110
    d.line([(RX, G), (RX, T)], fill=DIM, width=3)
    for m in range(0, int(top_m) + 1, 20):
        d.line([(RX - 12, Ym(m)), (RX, Ym(m))], fill=DIM, width=3)
        d.text((RX - 20, Ym(m)), f"{m} m", font=fi(24, 600), fill=MUTED, anchor="rm")
    d.line([(RX, G), (CW - 30, G)], fill=DIM, width=3)
    # tree grows in
    h = P.get("h", 100.8) * q(P.get("grow_at", 0.1), 1.6); TX = 330
    if h > 0:
        trunk_top = Ym(min(h, h * 0.76))
        d.polygon([(TX - 16, G), (TX + 16, G), (TX + 7, trunk_top), (TX - 7, trunk_top)], fill=FG)
        d.polygon([(TX - 16, G), (TX - 46, G), (TX - 16, G - 40)], fill=FG)           # buttress roots
        d.polygon([(TX + 16, G), (TX + 46, G), (TX + 16, G - 40)], fill=FG)
        if h > 60:
            ct = Ym(h); cb = Ym(h * 0.72)
            for dx, dy, rx, ry in ((0, 0, 92, 36), (-62, 18, 60, 26), (64, 14, 62, 28), (0, -20, 58, 26)):
                cy = (ct + cb) / 2 + dy
                d.ellipse([TX + dx - rx, cy - ry, TX + dx + rx, cy + ry], fill=GOLD)
            d.line([(TX - 10, cb + 6), (TX - 50, cb - 4)], fill=FG, width=6); d.line([(TX + 10, cb + 6), (TX + 55, cb - 6)], fill=FG, width=6)
    # person for scale (1.7 m)
    px = 470; ph = max(7, 1.7 * ppm)
    d.ellipse([px - 4, G - ph - 8, px + 4, G - ph], fill=MUTED); d.line([(px, G - ph), (px, G)], fill=MUTED, width=4)
    if q(P.get("grow_at", 0.1) + 1.4): d.text((px + 14, G - 12), "manusia 1.7 m", font=fi(22, 600), fill=MUTED, anchor="lm")
    # height label
    qa = q(P.get("label_at", 1.6), 0.5)
    if qa:
        yy = Ym(P.get("h", 100.8)); dy = P.get("label_dy", 0)
        d.line([(TX + 100, yy), (560, yy + dy)], fill=RED, width=4)
        d.text((575, yy + dy), P.get("label", "100.8 m"), font=fa(int(70 * (0.6 + 0.4 * qa))), fill=RED, anchor="lm")
        if P.get("sub"): d.text((578, yy + dy + 58), P["sub"], font=fi(30, 700), fill=FG, anchor="lm")
    # reference lines / band
    for ln in P.get("lines", []):
        m, txt, kind = ln[0], ln[1], ln[2]; at = ln[4] if len(ln) > 4 else 0.5; ql = q(at, 0.6)
        if not ql: continue
        if kind == "band":
            w = ln[3]; a = int(70 * ql)
            band = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
            bd.rectangle([RX + 4, Ym(m + w), CW - 30, Ym(m - w)], fill=(RED[0], RED[1], RED[2], a)); im.alpha_composite(band); d = ImageDraw.Draw(im)
        for x in range(RX + 4, CW - 30, 26): d.line([(x, Ym(m)), (x + 14, Ym(m))], fill=RED, width=3)
        d.text((CW - 34, Ym(m) - 22), txt, font=fi(28, 800), fill=RED, anchor="rm")
    # LiDAR plane sweep
    la = P.get("lidar_at")
    if la is not None and age > la:
        u = min(1.0, (age - la) / 4.0); x = 160 + u * 700; y = T + 8
        d.polygon([(x - 28, y), (x + 28, y), (x + 36, y - 6), (x - 20, y - 6)], fill=FG)
        d.polygon([(x - 6, y - 4), (x + 8, y - 4), (x - 2, y - 22)], fill=FG)
        for k in range(-3, 4):
            d.line([(x, y + 6), (x + k * 22, y + 70)], fill=(RED[0], RED[1], RED[2], 160), width=2)
        if u > 0.15: d.text((CW - 40, T + 130), "LiDAR, 2014", font=fi(30, 800), fill=RED, anchor="rm")
    # climber with measuring tape
    ca = P.get("climb_at")
    if ca is not None and age > ca:
        u = min(1.0, (age - ca) / P.get("climb_dur", 6.0)); hh = P.get("h", 100.8) * ease_out(u)
        cy = Ym(hh); cx = TX + 20
        d.line([(cx + 6, cy), (cx + 6, G)], fill=FG, width=3)          # tape
        d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=FG, outline=INK_ON, width=3)
        d.text((cx + 120, cy), f"{hh:5.1f} m", font=fi(34, 900), fill=RED, anchor="lm")
    return im


_PETA_BN = None
def info_peta2(P, age):
    """peta with "view":"malaysia" (Peninsula + Borneo, Natural Earth 50m); optional "typhoon":at"""
    global _PETA_BN
    if _PETA_BN is None:
        import json as _j
        _PETA_BN = _j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "malaysia_borneo_50m.json")))
    im = Image.new("RGBA", (CW, CH), PANEL_BG); d = ImageDraw.Draw(im)
    fi = lambda s, w=700: F(FONTMAP.get("inter", "inter"), s, w)
    fa = lambda s: F(FONTMAP.get("anton", "anton"), s)
    lon0, lat1, k, x0, y0 = 99.0, 8.6, 45.0, 10, 40
    X = lambda lon: x0 + (lon - lon0) * k
    Y = lambda lat: y0 + (lat1 - lat) * k
    for name, polys in _PETA_BN.items():
        for poly in polys:
            pts = [(X(a), Y(b)) for a, b in poly]
            if name == "Malaysia": d.polygon(pts, fill=MUTED, outline=FG, width=3)
            else: d.polygon(pts, fill=None, outline=DIM, width=2)
    ta = P.get("typhoon")
    if ta is not None and age > ta:
        qq = ease_out((age - ta) / 0.8)
        band = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
        bd.rectangle([0, 0, CW, 36], fill=(RED[0], RED[1], RED[2], int(150 * qq))); im.alpha_composite(band); d = ImageDraw.Draw(im)
        if qq > 0.6: d.text((CW / 2, 18), "laluan taufan: di utara Sabah", font=fi(26, 800), fill=INK_ON, anchor="mm")
    da = P.get("dot_at", 0.4)
    if age > da:
        q = ease_out((age - da) / 0.6); cx, cy = X(P["lon"]), Y(P["lat"])
        pr = 12 + 22 * ((age - da) % 1.4) / 1.4; a = int(200 * (1 - ((age - da) % 1.4) / 1.4))
        d.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], outline=(RED[0], RED[1], RED[2], a), width=5)
        r = 11 * q; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
        if q > 0.6:
            lx, ly = P.get("label_xy", (300, 420))
            d.line([(cx - 14, cy + 6), (lx + text_w(fa(64), P.get("town", "")) + 10, ly)], fill=RED, width=4)
            d.text((lx, ly), P.get("town", ""), font=fa(64), fill=FG, anchor="lm")
            d.text((lx, ly + 62), P.get("sub", ""), font=fi(40, 700), fill=MUTED, anchor="lm")
    return im

MATHS_TYPES.update({"tree"})
_info_maths_prev10 = info_maths
def info_maths(P, age):
    if P["type"] == "tree": return info_tree(P, age)
    if P["type"] == "peta" and P.get("view") == "malaysia": return info_peta2(P, age)
    return _info_maths_prev10(P, age)


# ---------------- added 7 Dec 2026: Han Jun-ho episode (quote, label3, photos) ----------------
def info_hanjunho(P, age):
    t = P["type"]; im = Image.new("RGBA", (CW, CH), PANEL_BG); d = ImageDraw.Draw(im)
    fi = lambda sz, w=700: F(FONTMAP.get("inter", "inter"), sz, w)
    if t == "quote":
        # {"type":"quote","lines":["...","!gold line"],"at":[0.2,1.0,...],"by":"Han Jun-ho, MBC 2011","by_at":0.3}
        L = P["lines"]; at = P.get("at", [0.2 + 0.5 * j for j in range(len(L))])
        d.text((44, 10), "“", font=F(FONTMAP.get("lora", "lora"), 210, 700), fill=fade(GOLD, 0.55))
        sz = P.get("size", 50); fl = lambda s: F(FONTMAP.get("lora", "lora"), s, 700)
        while sz > 30 and max(text_w(fl(sz), s.lstrip("!")) for s in L) > 840: sz -= 2
        gap = sz * 1.32; y0 = 250 - (len(L) - 1) * gap / 2
        for j, s in enumerate(L):
            k = ease_out((age - at[j]) / 0.45)
            if k <= 0: continue
            gold = s.startswith("!"); s = s.lstrip("!")
            d.text((480, y0 + j * gap + 14 * (1 - k)), s, font=fl(sz), fill=fade(GOLD if gold else FG, k), anchor="mm")
        if P.get("by"):
            k = ease_out((age - P.get("by_at", at[0])) / 0.5)
            if k > 0: d.text((480, CH - 52), P["by"], font=fi(28, 600), fill=fade(MUTED, k), anchor="mm")
    elif t == "label3":
        # {"type":"label3","names":["Cina","Melayu","India"],"names_at":0.3,"tags":[["kebersihan",3.4],...],"tag":"Label ikut keturunan","tag_at":7.5}
        xs = (180, 480, 780)
        for j, x in enumerate(xs):
            k = ease_out((age - 0.1 - 0.15 * j) / 0.5)
            if k <= 0: continue
            for m, dx in enumerate((-62, 0, 62)):
                person(d, x + dx, 250 - (14 if m == 1 else 0), 0.62 * (1.08 if m == 1 else 1), fade(FG if m == 1 else MUTED, k))
            if age > P.get("names_at", 0.3) + 0.15 * j:
                d.text((x, 345), P["names"][j], font=fi(38), fill=FG, anchor="mm")
        tags = P.get("tags", [])
        for j, (txt, ta) in enumerate(tags):
            k = back_out(min(1, max(0, (age - ta) / 0.35)))
            if k <= 0: continue
            y = 420 + j * 0 ; x = 480 + (j - (len(tags) - 1) / 2) * 330
            f = fi(int(34 * k) + 1); tw = text_w(f, txt)
            d.rounded_rectangle([x - tw / 2 - 26, y - 30 * k, x + tw / 2 + 26, y + 30 * k], radius=14, fill=RED)
            d.text((x, y), txt, font=f, fill=FG, anchor="mm")
        if P.get("tag") and age > P.get("tag_at", 99):
            k = back_out(min(1, (age - P["tag_at"]) / 0.35)); f = fi(int(46 * k) + 1); tw = text_w(f, P["tag"])
            T = Image.new("RGBA", (int(tw + 90), 110), (0, 0, 0, 0)); td = ImageDraw.Draw(T)
            td.rounded_rectangle([4, 4, T.width - 5, T.height - 5], radius=18, fill=RED, outline=FG, width=5)
            td.text((T.width / 2, T.height / 2), P["tag"], font=f, fill=FG, anchor="mm")
            T = T.rotate(-4, expand=True, resample=Image.BICUBIC); im.alpha_composite(T, (int(480 - T.width / 2), int(200 - T.height / 2)))
    elif t == "photos":
        # {"type":"photos","items":[{"file":..,"label":..,"credit":..,"at":0},...]}  cuts between photos at each "at"
        items = P["items"]; cur = items[0]
        for it in items:
            if age >= it.get("at", 0): cur = it
        nxt = [it.get("at", 0) for it in items if it.get("at", 0) > cur.get("at", 0)]
        dur = (min(nxt) if nxt else cur.get("at", 0) + P.get("last_dur", 6)) - cur.get("at", 0)
        return info_photo(dict(cur, type="photo", _root=P.get("_root", "."), dur=max(1, dur)), age - cur.get("at", 0))
    return im

MATHS_TYPES.update({"quote", "label3", "photos"})
_info_maths_prev11 = info_maths
def info_maths(P, age):
    return info_hanjunho(P, age) if P["type"] in {"quote", "label3", "photos"} else _info_maths_prev11(P, age)


# ---------------- added 8 Dec 2026: Bitcoin kuantum episode ----------------
_THUMB = {}
def info_btc(P, age):
    t = P["type"]; im = Image.new("RGBA", (CW, CH), PANEL_BG); d = ImageDraw.Draw(im)
    fi = lambda s, w=700: F(FONTMAP.get("inter", "inter"), s, w)
    fa = lambda s: F(FONTMAP.get("anton", "anton"), s)
    q = lambda at, dur=0.7: (ease_out((age - at) / dur) if age > at else 0)
    if t == "btcdrop":
        # {"type":"btcdrop","pts":[["Okt 25",126.2],...],"draw":[a,b],"drop_at":c,"note":"..."}  price in USD thousand
        pts = P["pts"]; L, R, T, B = 90, CW - 60, 70, CH - 90; lo, hi = 40, 135
        X = lambda i: L + (R - L) * i / (len(pts) - 1); Y = lambda v: B - (B - T) * (v - lo) / (hi - lo)
        for v in (50, 75, 100, 125):
            d.line([L, Y(v), R, Y(v)], fill=fade(MUTED, 0.25), width=2)
            d.text((L - 12, Y(v)), f"${v}k", font=fi(22, 600), fill=MUTED, anchor="rm")
        a0, a1 = P.get("draw", [0.2, 2.4]); k = min(1, max(0, (age - a0) / (a1 - a0))) * (len(pts) - 1)
        n = int(k)
        xy = [(X(i), Y(pts[i][1])) for i in range(n + 1)]
        if n < len(pts) - 1 and k > n:
            f = k - n; x0, y0 = xy[-1]; x1, y1 = X(n + 1), Y(pts[n + 1][1]); xy.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f))
        if len(xy) > 1: d.line(xy, fill=GOLD, width=7, joint="curve")
        for i in range(min(n + 1, len(pts))):
            x, y = X(i), Y(pts[i][1]); first, last = i == 0, i == len(pts) - 1
            d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=RED if last else GOLD)
            d.text((x, B + 30), pts[i][0], font=fi(20, 600), fill=MUTED, anchor="mm")
            if first or last:
                d.text((x + (14 if first else -14), y - 30), f"${pts[i][1]:g}k", font=fi(34, 900), fill=RED if last else FG, anchor="lm" if first else "rm")
        qd = q(P.get("drop_at", 99), 0.4)
        if qd:
            d.text((R - 10, T + 40), P.get("drop", "-60%"), font=fa(int(110 * (0.6 + 0.4 * back_out(qd)))), fill=RED, anchor="rm")
        if P.get("note"): d.text((CW / 2, CH - 26), P["note"], font=fi(20, 500), fill=MUTED, anchor="mm")
    elif t == "suspects":
        # {"type":"suspects","names":[...],"marks":["ζ","AI","Q"],"at":[..3],"focus":i or -1,"verdicts":[[i,"text","green|gold|red",at],...]}
        names = P["names"]; marks = P.get("marks", ["?"] * 3); at = P.get("at", [0.2, 0.5, 0.8]); fc = P.get("focus", -1)
        cg = {"green": (90, 190, 120, 255), "gold": GOLD, "red": RED}
        for i in range(3):
            k = q(at[i], 0.5)
            if not k: continue
            cx = 170 + i * 310; dim = 1.0 if fc in (-1, i) else 0.35
            d.rounded_rectangle([cx - 135, 70 + 20 * (1 - k), cx + 135, 400], radius=22, outline=fade(FG, k * dim), width=4, fill=fade(PANEL_BG, 1))
            d.text((cx, 190), marks[i], font=fa(110) if len(marks[i]) > 1 else F(FONTMAP.get("lora", "lora"), 140, 700), fill=fade(GOLD, k * dim), anchor="mm")
            d.text((cx, 330), names[i], font=fi(34, 800), fill=fade(FG, k * dim), anchor="mm")
            d.text((cx, 40), f"Suspek {i + 1}", font=fi(24, 700), fill=fade(MUTED, k * dim), anchor="mm")
        for i, txt, c, ta in P.get("verdicts", []):
            k = q(ta, 0.35)
            if not k: continue
            cx = 170 + i * 310; f = fi(int(28 * (0.7 + 0.3 * back_out(k))), 900); tw = text_w(f, txt)
            T = Image.new("RGBA", (int(tw + 40), 64), (0, 0, 0, 0)); td = ImageDraw.Draw(T)
            td.rounded_rectangle([2, 2, T.width - 3, 61], radius=12, fill=cg[c], outline=FG, width=3)
            td.text((T.width / 2, 32), txt, font=f, fill=FG if c != "gold" else (30, 30, 30, 255), anchor="mm")
            T = T.rotate(-6, expand=True, resample=Image.BICUBIC); im.alpha_composite(T, (int(cx - T.width / 2), int(452 - T.height / 2)))
    elif t == "tonton":
        # {"type":"tonton","file":"media frame jpg","title":"Hipotesis Riemann","sub":"video sebelum ini","at":0.2}
        k = q(P.get("at", 0.2), 0.5)
        key = P["file"]
        if key not in _THUMB:
            th = Image.open(os.path.join(P.get("_root", "."), key)).convert("RGBA"); th.thumbnail((270, 470)); _THUMB[key] = th
        th = _THUMB[key]
        if k:
            x0, y0 = 70, int((CH - th.height) / 2 + 30 * (1 - k))
            d.rounded_rectangle([x0 - 6, y0 - 6, x0 + th.width + 6, y0 + th.height + 6], radius=16, fill=GOLD)
            im.alpha_composite(th, (x0, y0))
            tri = [(x0 + th.width / 2 - 30, y0 + th.height / 2 - 40), (x0 + th.width / 2 - 30, y0 + th.height / 2 + 40), (x0 + th.width / 2 + 42, y0 + th.height / 2)]
            d.ellipse([x0 + th.width / 2 - 62, y0 + th.height / 2 - 62, x0 + th.width / 2 + 62, y0 + th.height / 2 + 62], fill=(0, 0, 0, 140))
            d.polygon(tri, fill=FG)
            tx = x0 + th.width + 50
            d.text((tx, 170), P.get("kicker", "Tonton juga"), font=fi(34, 700), fill=fade(MUTED, k), anchor="lm")
            ttl = P["title"].split("|")
            for j, s in enumerate(ttl): d.text((tx, 240 + j * 70), s, font=fi(56, 900), fill=fade(GOLD, k), anchor="lm")
            d.text((tx, 260 + len(ttl) * 70), P.get("sub", "video sebelum ini"), font=fi(30, 600), fill=fade(FG, k), anchor="lm")
    elif t == "ecurve":
        # {"type":"ecurve","fwd_at":a,"rev_at":b}  y^2 = x^3 + 7; private key -> public key easy, back is hard
        ox, oy, sc = 290, 280, 80
        import math as _m
        up, dn = [], []
        x = -1.913
        while x <= 2.6:
            yy = x ** 3 + 7
            if yy >= 0: y = _m.sqrt(yy) / 2.0; up.append((ox + x * sc, oy - y * sc)); dn.append((ox + x * sc, oy + y * sc))
            x += 0.01
        curve = dn[::-1] + up; kc = q(0.1, 1.2); m = int(len(curve) * kc)
        if m > 1: d.line(curve[:m], fill=GOLD, width=6)
        d.line([ox - 260, oy, ox + 280, oy], fill=fade(MUTED, 0.4), width=2)
        d.text((ox, 40), "y² = x³ + 7", font=F(FONTMAP.get("lora", "lora"), 40, 700), fill=FG, anchor="mm")
        d.text((ox, CH - 30), "lengkung eliptik Bitcoin (secp256k1)", font=fi(22, 600), fill=MUTED, anchor="mm")
        bx = 640
        k1 = q(P.get("fwd_at", 1.0), 0.6); k2 = q(P.get("rev_at", 99), 0.6)
        if k1:
            d.rounded_rectangle([bx, 90, bx + 280, 170], radius=14, fill=fade(FG, k1)); d.text((bx + 140, 130), "Kunci rahsia", font=fi(32, 900), fill=PANEL_BG, anchor="mm")
            d.line([bx + 140, 180, bx + 140, 300], fill=fade(GOLD, k1), width=8); d.polygon([(bx + 120, 290), (bx + 160, 290), (bx + 140, 320)], fill=fade(GOLD, k1))
            d.text((bx + 160, 240), "mudah", font=fi(28, 800), fill=fade(GOLD, k1), anchor="lm")
            d.rounded_rectangle([bx, 330, bx + 280, 410], radius=14, fill=fade(GOLD, k1)); d.text((bx + 140, 370), "Kunci awam", font=fi(32, 900), fill=PANEL_BG, anchor="mm")
        if k2:
            d.line([bx - 20, 320, bx - 20, 190], fill=fade(RED, k2), width=8); d.polygon([(bx - 40, 200), (bx, 200), (bx - 20, 170)], fill=fade(RED, k2))
            d.text((bx + 140, 470), "Balik: mustahil hari ini", font=fi(28, 800), fill=fade(FG, k2), anchor="mm")
            d.text((bx + 140, 506), "kuantum: secara teori boleh", font=fi(24, 700), fill=fade(RED, k2), anchor="mm")
    elif t == "keysize":
        # {"type":"keysize","at":[a,b]}  illustration, not to scale
        L = 60; at = P.get("at", [0.3, 1.5])
        rows = [("Saiz kunci yang digunakan", 160, FG, at[0]), ("Saiz di mana serangan AI lebih pantas", 830, RED, at[1])]
        for j, (lab, w, c, ta) in enumerate(rows):
            k = q(ta, 0.9)
            if not k: continue
            y = 120 + j * 190
            d.text((L, y), lab, font=fi(34, 800), fill=FG, anchor="lm")
            d.rectangle([L, y + 40, L + w * k, y + 120], fill=c)
            if j == 1 and k > 0.95: d.text((L + w - 10, y + 80), "...", font=fi(60, 900), fill=FG, anchor="rm")
        d.text((CW / 2, CH - 30), "ilustrasi, bukan skala sebenar", font=fi(22, 500), fill=MUTED, anchor="mm")
    elif t == "streak":
        # {"type":"streak","n":8,"at":a,"pace":p}  red weekly boxes counting up
        n = P.get("n", 8); a = P.get("at", 0.3); pace = P.get("pace", 0.3)
        shown = int(max(0, age - a) / pace) + 1 if age > a else 0
        w = 92; gap = 18; x0 = (CW - (n * w + (n - 1) * gap)) / 2
        for i in range(min(shown, n)):
            x = x0 + i * (w + gap); y = 150 + i * 22
            d.rounded_rectangle([x, y, x + w, y + 150], radius=12, fill=RED)
            d.text((x + w / 2, y + 75), "▼", font=fi(48, 900), fill=FG, anchor="mm")
            d.text((x + w / 2, y + 185), f"M{i + 1}", font=fi(24, 700), fill=MUTED, anchor="mm")
        if shown >= n: d.text((CW / 2, 70), f"{n} minggu turun berturut-turut", font=fi(40, 900), fill=FG, anchor="mm")
    return im

BTC_TYPES = {"btcdrop", "suspects", "tonton", "ecurve", "keysize", "streak"}
MATHS_TYPES.update(BTC_TYPES)
_info_maths_prev12 = info_maths
def info_maths(P, age):
    return info_btc(P, age) if P["type"] in BTC_TYPES else _info_maths_prev12(P, age)


# ---------------- added 9 Dec 2026: Dolar episode (chips, bignum) ----------------
def info_dolar(P, age):
    t = P["type"]; im = Image.new("RGBA", (CW, CH), PANEL_BG); d = ImageDraw.Draw(im)
    fi = lambda s, w=700: F(FONTMAP.get("inter", "inter"), s, w)
    fa = lambda s: F(FONTMAP.get("anton", "anton"), s)
    q = lambda at, dur=0.6: (ease_out((age - at) / dur) if age > at else 0)
    if t == "chips":
        # {"type":"chips","title":"...","items":[["China","on",0.3],["Arab Saudi","off",3.0,"menarik diri"]],"cols":2}
        if P.get("title"): d.text((CW / 2, 52), P["title"], font=fi(36, 800), fill=FG, anchor="mm")
        items = P["items"]; cols = P.get("cols", 2); rows = (len(items) + cols - 1) // cols
        w, h, gx, gy = 400, 84, 40, 26; x0 = (CW - (cols * w + (cols - 1) * gx)) / 2; y0 = 110 + max(0, (4 - rows)) * 30
        for i, it in enumerate(items):
            txt, st, at = it[0], it[1], it[2]; k = q(at, 0.45)
            if not k: continue
            x = x0 + (i % cols) * (w + gx); y = y0 + (i // cols) * (h + gy) + 16 * (1 - k)
            on = st == "on"
            d.rounded_rectangle([x, y, x + w, y + h], radius=20, fill=fade(GOLD if on else DIM, k), outline=fade(FG, k * (0.0 if on else 0.6)), width=3)
            d.text((x + w / 2, y + h / 2), txt, font=fi(36, 900), fill=fade(PANEL_BG if on else MUTED, k), anchor="mm")
            if not on:
                ks = q(at + 0.5, 0.4)
                if ks: d.line([x + 24, y + h / 2, x + 24 + (w - 48) * ks, y + h / 2], fill=RED, width=6)
                if len(it) > 3 and ks: d.text((x + w / 2, y + h + 18), it[3], font=fi(24, 800), fill=RED, anchor="mm")
    elif t == "bignum":
        # {"type":"bignum","num":"675","unit":"tan","sub":"...","at":0.3,"color":"accent|red"}
        k = q(P.get("at", 0.3), 0.5); c = RED if P.get("color") == "red" else GOLD
        if k:
            sc = 0.7 + 0.3 * back_out(k)
            f = fa(int(200 * sc)); num = P["num"]; tw = text_w(f, num)
            fu = fi(int(60 * sc), 900); uw = text_w(fu, " " + P.get("unit", "")) if P.get("unit") else 0
            x = (CW - tw - uw) / 2
            d.text((x, 250), num, font=f, fill=fade(c, k), anchor="lm")
            if uw: d.text((x + tw, 290), " " + P["unit"], font=fu, fill=fade(FG, k), anchor="lm")
            for j, s in enumerate(P.get("sub", "").split("|")):
                d.text((CW / 2, 420 + j * 44), s, font=fi(32, 700), fill=fade(FG if j == 0 else MUTED, k), anchor="mm")
    return im

DOLAR_TYPES = {"chips", "bignum"}
MATHS_TYPES.update(DOLAR_TYPES)
_info_maths_prev13 = info_maths
def info_maths(P, age):
    return info_dolar(P, age) if P["type"] in DOLAR_TYPES else _info_maths_prev13(P, age)
