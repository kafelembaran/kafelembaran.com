"""Fail Arkib long-form renderer (16:9, 1920x1080, YouTube).

Slow documentary look: black typewriter cards, slow pans over archive photos (desaturated, grain,
vignette), subtitles, a quiet synthesized drone. Voice comes from the long-form TTS mode
(voice.wav + parts.json). Shots are keyed to the line of the script where they start.

    python3 video/longform.py episodes/longform-epstein/bab1            # full render
    python3 video/longform.py episodes/longform-epstein/bab1 --stills   # a few stills only
"""
import json, os, re, subprocess, sys, wave, difflib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 24
ROOT = os.path.dirname(os.path.abspath(__file__))
F_SERIF = os.path.join(ROOT, "fonts", "Lora-Variable.ttf")
F_SANS = os.path.join(ROOT, "fonts", "Inter.ttf")
F_MONO = "/usr/share/texmf/fonts/opentype/public/lm/lmmono10-regular.otf"
PAPER = (236, 230, 214)
RED = (178, 52, 40)
XFADE = 0.7
TAIL = 9.0           # seconds after the voice for the end card


def font(path, size, wght=None):
    f = ImageFont.truetype(path, size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f


# ---------------------------------------------------------------- timing
def norm(t): return re.sub(r"[^a-z0-9 ]", "", t.lower().replace("-", " "))


def whisper_words(wav):
    from faster_whisper import WhisperModel
    import scipy.signal as ss
    w = wave.open(wav); sr, ch = w.getframerate(), w.getnchannels()
    a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    if ch > 1: a = a.reshape(-1, ch).mean(1)
    a = ss.resample_poly(a, 16000, sr).astype(np.float32)
    m = WhisperModel("/tmp/wmodel/whisper-small", compute_type="int8")
    segs, _ = m.transcribe(a, language="ms", beam_size=5, word_timestamps=True)
    return [(x.word.strip(), x.start, x.end) for s in segs for x in s.words]


def _syll(w):
    w = w.lower()
    if re.search(r"\d", w): return 3
    return max(1, len(re.findall(r"[aeiou]+", w)))


def pause_words_v1(ep_dir):
    """Offline timing (no speech model): sentence breaks from the pauses in each voice part,
    words spread inside each sentence by syllable count. Returns [(word, start, end)]."""
    P = json.load(open(os.path.join(ep_dir, "parts.json")))
    w = wave.open(os.path.join(ep_dir, "voice.wav")); sr = w.getframerate()
    a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    if w.getnchannels() > 1: a = a.reshape(-1, w.getnchannels()).mean(1)
    hop = int(sr * 0.02)
    rms = np.sqrt(np.convolve(a ** 2, np.ones(hop) / hop, mode="same"))[::hop]
    out, t = [], 0.0
    for p in P["parts"]:
        f0, f1 = int(t / 0.02), int((t + p["dur"]) / 0.02)
        r = rms[f0:f1]; thr = 0.07 * np.percentile(r, 95)
        loud = np.where(r > thr)[0]
        s0, s1 = (loud[0], loud[-1]) if len(loud) else (0, len(r) - 1)
        quiet = r < thr; gaps, k = [], s0
        while k < s1:
            if quiet[k]:
                j = k
                while j < s1 and quiet[j]: j += 1
                if (j - k) * 0.02 >= 0.16: gaps.append((k, j))
                k = j
            else: k += 1
        sents = sentences(p["text"]); n = len(sents)
        # pick one pause per sentence break: near where syllable counts put it, longer pauses preferred
        syl_s = [sum(_syll(x) for x in s.split()) for s in sents]; tot_s = sum(syl_s)
        exp = [s0 + (s1 - s0) * sum(syl_s[:i + 1]) / tot_s for i in range(n - 1)]
        cut, prev = [], -1
        for e in exp:
            opts = [g for g in gaps if g[0] > prev]
            if not opts: break
            g = min(opts, key=lambda g: abs((g[0] + g[1]) / 2 - e) * 0.02 - 1.5 * (g[1] - g[0]) * 0.02)
            cut.append(g); prev = g[1]
        spans = []
        if len(cut) == n - 1:
            edges = [s0] + [x for g in cut for x in g] + [s1]
            spans = [(edges[2 * i], edges[2 * i + 1]) for i in range(n)]
        else:                                   # not enough pauses: split by syllables
            syl = [sum(_syll(x) for x in s.split()) for s in sents]; acc = s0
            for q in syl:
                d = (s1 - s0) * q / sum(syl); spans.append((acc, acc + d)); acc += d
        for s, (b0, b1) in zip(sents, spans):
            ws = s.split(); syl = [_syll(x) for x in ws]; tot = sum(syl); acc = 0
            for x, q in zip(ws, syl):
                st = t + (b0 + (b1 - b0) * acc / tot) * 0.02; acc += q
                out.append((x, round(st, 3), round(t + (b0 + (b1 - b0) * acc / tot) * 0.02, 3)))
        t += p["dur"] + P["jeda_s"]
    return out


def pause_words(ep_dir):
    """Offline timing (no speech model). For each voice part: find the real pauses, then match
    them all at once (dynamic programming) to word boundaries, preferring sentence ends, then
    commas / ellipses / colons, and keeping the speaking rate even between pauses. Words inside
    each stretch of speech are spread by syllable count. Returns [(word, start, end)]."""
    P = json.load(open(os.path.join(ep_dir, "parts.json")))
    w = wave.open(os.path.join(ep_dir, "voice.wav")); sr = w.getframerate()
    a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    if w.getnchannels() > 1: a = a.reshape(-1, w.getnchannels()).mean(1)
    H = 0.01; hop = int(sr * H)
    rms = np.sqrt(np.convolve(a ** 2, np.ones(hop * 2) / (hop * 2), mode="same"))[::hop]
    out, t = [], 0.0
    for p in P["parts"]:
        f0, f1 = int(t / H), int((t + p["dur"]) / H)
        r = rms[f0:f1]; thr = 0.07 * np.percentile(r, 95)
        loud = np.where(r > thr)[0]
        s0, s1 = (loud[0], loud[-1]) if len(loud) else (0, len(r) - 1)
        quiet = r < thr; gaps, k = [], s0
        while k < s1:
            if quiet[k]:
                j = k
                while j < s1 and quiet[j]: j += 1
                if (j - k) * H >= 0.15: gaps.append((k * H, j * H))
                k = j
            else: k += 1
        ws = [x for s in sentences(p["text"]) for x in s.split()]
        syl = [_syll(x) for x in ws]; W = len(ws); cum = np.concatenate([[0], np.cumsum(syl)])
        def bpen(i):            # cost of a pause after word i
            x = ws[i]
            if re.search(r'[.?!]["\']?$', x) and not x.endswith('...'): return 0.0
            if x.endswith('...') or re.search(r'[,:;]["\']?$', x): return 0.15
            return 2.5
        def miss(i):            # cost of NO pause after word i
            x = ws[i]
            if re.search(r'[.?!]["\']?$', x): return 0.6
            if re.search(r'[,:;]["\']?$', x): return 0.1
            return 0.0
        speech = (s1 - s0) * H - sum(g1 - g0 for g0, g1 in gaps)
        rate = cum[-1] / max(speech, 1e-3)                     # syllables per second
        def seg(i0, i1, d):                                    # words i0..i1-1 spoken in d seconds
            q = cum[i1] - cum[i0]; de = q / rate
            return ((d - de) / (0.22 * de + 0.25)) ** 2 + sum(miss(i) for i in range(i0, i1 - 1))
        G = len(gaps); INF = 1e18
        # nodes: (gap g assigned after word b); start node = (-1, 0)
        best = {(-1, 0): (0.0, None)}
        prevs = [(-1, 0)]
        for g in range(G):
            g0, g1 = gaps[g]; opt = (g1 - g0) < 0.25           # short gaps may be inside a word
            for b in range(1, W):
                cands = []
                for (pg, pb) in prevs:
                    if pb >= b or b - pb > 45: continue
                    skipped = range(pg + 1, g)
                    if any((gaps[s][1] - gaps[s][0]) >= 0.25 for s in skipped): continue
                    st = s0 * H if pg < 0 else gaps[pg][1]
                    d = g0 - st - sum(gaps[s][1] - gaps[s][0] for s in skipped)
                    c = best[(pg, pb)][0] + seg(pb, b, d) + bpen(b - 1) + 0.4 * len(skipped)
                    cands.append((c, (pg, pb)))
                if cands: best[(g, b)] = min(cands)
            newn = [n for n in best if n[0] == g]
            prevs = [n for n in prevs if n[0] >= g - 3] + newn   # allow skipping up to 3 short gaps
        ends = []
        for (pg, pb), (c, _) in best.items():
            skipped = range(pg + 1, G)
            if any((gaps[s][1] - gaps[s][0]) >= 0.25 for s in skipped) or W - pb > 45 and pg >= 0: continue
            st = s0 * H if pg < 0 else gaps[pg][1]
            d = s1 * H - st - sum(gaps[s][1] - gaps[s][0] for s in skipped)
            ends.append((c + seg(pb, W, d) + 0.4 * len(skipped), (pg, pb)))
        node = min(ends)[1] if ends else (-1, 0)
        chain = []
        while node is not None and node != (-1, 0):
            chain.append(node); node = best[node][1]
        chain.reverse()
        # stretches of speech: (first word, last word+1, start s, end s)
        bounds = [(0, s0 * H)] + [(b, gaps[g][1]) for g, b in chain]
        ends_t = [gaps[g][0] for g, b in chain] + [s1 * H]
        for (b0, st), (b1, _), en in zip(bounds, bounds[1:] + [(W, None)], ends_t):
            tot = cum[b1] - cum[b0]; acc = 0
            for i in range(b0, b1):
                x0 = st + (en - st) * acc / tot; acc += syl[i]
                out.append((ws[i], round(t + x0, 3), round(t + st + (en - st) * acc / tot, 3)))
        t += p["dur"] + P["jeda_s"]
    return out


def sentences(part_text):
    out = []
    for ln in part_text.splitlines():
        ln = ln.strip()
        if ln: out += [x for x in re.split(r'(?<=[.?!:])\s+(?=[A-Z"])', ln) if x.strip()]
    return out


def timeline(ep_dir):
    P = json.load(open(os.path.join(ep_dir, "parts.json")))
    cache = os.path.join(ep_dir, "words.json")
    if os.path.exists(cache) and os.path.getmtime(cache) > os.path.getmtime(os.path.join(ep_dir, "voice.wav")):
        words = json.load(open(cache))
    else:
        try:
            words = whisper_words(os.path.join(ep_dir, "voice.wav"))
        except Exception as e:                  # no speech model here: time from the pauses instead
            print("speech model unavailable (%s); timing from pauses" % type(e).__name__)
            words = pause_words(ep_dir)
        json.dump(words, open(cache, "w"))
    t, rows = 0.0, []
    for i, p in enumerate(P["parts"]):
        start, end = t, t + p["dur"]
        sents = sentences(p["text"])
        inwin = [k for k, w in enumerate(words) if start - 0.3 <= w[1] < end + 0.3]
        times, j = [], 0
        for s in sents:
            toks = norm(s).split()[:3]; best = (0, None)
            for k in inwin[j:]:
                cand = " ".join(norm(words[k + q][0]) for q in range(3) if k + q < len(words))
                r = difflib.SequenceMatcher(None, " ".join(toks), cand).ratio()
                if r > best[0]: best = (r, k)
            if best[0] > 0.72:
                times.append(words[best[1]][1]); j = inwin.index(best[1]) + 1
            else:
                times.append(None)
        # fill misses by word-count interpolation inside the part
        wc = [len(s.split()) for s in sents]
        known = [(0, start)] + [(k, x) for k, x in enumerate(times) if x is not None] + [(len(sents), end)]
        for k in range(len(sents)):
            if times[k] is None:
                a = max(q for q in known if q[0] <= k); b = min(q for q in known if q[0] > k)
                wa, wb = sum(wc[:a[0]]), sum(wc[:b[0]])
                times[k] = a[1] + (b[1] - a[1]) * (sum(wc[:k]) - wa) / max(1, wb - wa)
        times[0] = min(times[0], start + 0.25)
        for k, s in enumerate(sents):
            rows.append({"part": i, "text": s, "t0": times[k], "t1": times[k + 1] if k + 1 < len(sents) else end + 0.15})
        t = end + P["jeda_s"]
    return rows, t - P["jeda_s"]


# ---------------------------------------------------------------- drawing
def wrap(d, text, f, maxw):
    out, cur = [], ""
    for w in text.split():
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=f) <= maxw: cur = trial
        else: out.append(cur); cur = w
    if cur: out.append(cur)
    return out


def rgba_text_block(lines, f, fill, spacing=1.35, align="left", maxw=1500, shadow=False):
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    L = []
    for ln in lines:
        L += wrap(d, ln, f, maxw) if ln else [""]
    lh = int(f.size * spacing)
    w = int(max([d.textlength(x, font=f) for x in L] + [1])) + 20
    im = Image.new("RGBA", (w, lh * len(L) + 20), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    for k, x in enumerate(L):
        xx = 10 if align == "left" else (w - d.textlength(x, font=f)) / 2
        if shadow:
            for ox, oy in ((2, 2), (0, 3), (3, 0)): dd.text((xx + ox, 10 + k * lh + oy), x, font=f, fill=(0, 0, 0, 200))
        dd.text((xx, 10 + k * lh), x, font=f, fill=fill)
    return im


def blend(fr, im, x, y, alpha=1.0):
    """Alpha-blend an RGBA PIL image onto a uint8 BGR frame, region only."""
    a = np.asarray(im)
    h, w = a.shape[:2]
    x0, y0 = max(0, int(x)), max(0, int(y)); x1, y1 = min(W, int(x) + w), min(H, int(y) + h)
    if x1 <= x0 or y1 <= y0: return
    src = a[y0 - int(y):y1 - int(y), x0 - int(x):x1 - int(x)]
    al = (src[:, :, 3:4].astype(np.float32) / 255.0) * alpha
    roi = fr[y0:y1, x0:x1].astype(np.float32)
    rgb = src[:, :, 2::-1].astype(np.float32)
    fr[y0:y1, x0:x1] = (roi * (1 - al) + rgb * al).astype(np.uint8)


class Photo:
    def __init__(self, path, fit="cover"):
        im = cv2.imread(path)
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        g3 = cv2.cvtColor(g, cv2.COLOR_GRAY2BGR)
        im = cv2.addWeighted(im, 0.22, g3, 0.78, 0)                    # mostly desaturated
        lut = np.clip((np.arange(256) - 12) * 1.08, 0, 255).astype(np.uint8)
        im = cv2.LUT(im, lut)
        tint = np.array([0.92, 0.98, 1.04])                              # faint warm tint (BGR)
        im = np.clip(im * tint, 0, 255).astype(np.uint8)
        h, w = im.shape[:2]
        if fit == "contain":                     # whole object visible, on black
            s = min(W * 0.86 / w, H * 0.86 / h)
            small = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
            im = np.zeros((int(H * 1.12), int(W * 1.12), 3), np.uint8)
            y0, x0 = (im.shape[0] - small.shape[0]) // 2, (im.shape[1] - small.shape[1]) // 2
            im[y0:y0 + small.shape[0], x0:x0 + small.shape[1]] = small
            self.im = im; return
        s = max(W * 1.12 / w, H * 1.12 / h)
        self.im = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)

    def frame(self, u, seed):
        """u in 0..1 through the shot: slow zoom and drift."""
        h, w = self.im.shape[:2]
        z = 1.0 + 0.07 * u
        dx = (1 if seed % 2 else -1) * 0.03 * W * (u - 0.5)
        dy = (1 if seed % 3 else -1) * 0.015 * H * (u - 0.5)
        M = np.float32([[z, 0, W / 2 - z * w / 2 + dx], [0, z, H / 2 - z * h / 2 + dy]])
        return cv2.warpAffine(self.im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


class LazyPhoto:
    """Loads its picture on first use; only the last 4 pictures stay in memory."""
    live = []
    def __init__(self, path, fit): self.a = (path, fit); self.p = None
    def frame(self, u, seed):
        if self.p is None:
            self.p = Photo(*self.a); LazyPhoto.live.append(self)
            if len(LazyPhoto.live) > 4: LazyPhoto.live.pop(0).p = None
        return self.p.frame(u, seed)


class Card:
    """Black card. kind: type (typewriter lines), title (big serif), quote, levels."""
    def __init__(self, spec):
        self.s = spec; k = spec["card"]
        if k == "type":
            f = font(F_MONO, 50)
            self.lines = spec["lines"]; self.f = f
            self.full = rgba_text_block(self.lines, f, PAPER + (255,), maxw=1500)
        elif k == "title":
            ft = font(F_SERIF, spec.get("size", 120), 600); fs = font(F_MONO, 44)
            a = rgba_text_block([spec["text"]], ft, PAPER + (255,), align="center", maxw=1700, spacing=1.2)
            b = rgba_text_block([spec.get("sub", "")], fs, (200, 190, 170, 255), align="center", maxw=1600) if spec.get("sub") else None
            self.parts = [a, b]
        elif k == "quote":
            fq = font(F_SERIF, 66, 400); fs = font(F_MONO, 40)
            self.parts = [rgba_text_block([spec["text"]], fq, PAPER + (255,), align="center", maxw=1500, spacing=1.3),
                          rgba_text_block(["- " + spec["who"]], fs, (200, 190, 170, 255), align="center", maxw=1500)]
        elif k == "person":
            sys.path.insert(0, ROOT); import silhouette2
            self.sil = silhouette2.person_panel(spec.get("gender", "m"), spec.get("menace", False), spec.get("eye"))
            fn = font(F_SERIF, 92, 600); fr_ = font(F_MONO, 40); ft = font(F_MONO, 36)
            self.name = rgba_text_block([spec["name"]], fn, PAPER + (255,), maxw=1100, spacing=1.15)
            fh = font(F_SERIF, 46, 500)
            self.hl = rgba_text_block([spec["highlight"]], fh, (232, 170, 120, 255), maxw=1050, spacing=1.2) if spec.get("highlight") else None
            self.role = rgba_text_block(spec.get("role", []), fr_, (205, 196, 176, 255), maxw=1100, spacing=1.4)
            self.tag = rgba_text_block([spec["tag"]], ft, (230, 120, 100, 255), maxw=1100) if spec.get("tag") else None
        elif k == "board":
            fnm = font(F_SERIF, 34, 600); fsb = font(F_MONO, 24); fc = font(F_SERIF, 40, 600)
            self.nodes = []
            for n in spec["nodes"]:
                im_n = rgba_text_block([n["name"]], fnm, PAPER + (255,), maxw=330)
                im_s = rgba_text_block([n.get("sub", "")], fsb, (200, 190, 170, 255), maxw=330) if n.get("sub") else None
                self.nodes.append((n, im_n, im_s))
            self.center = rgba_text_block(["JEFFREY", "EPSTEIN"], fc, PAPER + (255,), align="center", maxw=300, spacing=1.05)
            self.title = rgba_text_block([spec.get("title", "")], font(F_MONO, 30), (190, 180, 160, 255), maxw=1500) if spec.get("title") else None
        elif k == "levels":
            fh = font(F_MONO, 56); fs = font(F_MONO, 38)
            self.rows = [(rgba_text_block([a], fh, PAPER + (255,), maxw=700), rgba_text_block([b], fs, (190, 180, 160, 255), maxw=900))
                         for a, b in spec["rows"]]

    def draw(self, fr, age):
        k = self.s["card"]
        if k == "type":
            # typewriter: reveal characters over ~1.6 s
            total = sum(len(x) for x in self.lines); n = int(min(1, age / max(0.8, min(1.8, 0.02 * total))) * total)
            shown, left = [], n
            for x in self.lines:
                shown.append(x[:max(0, left)]); left -= len(x)
            im = rgba_text_block(shown, self.f, PAPER + (255,), maxw=1500)
            blend(fr, im, (W - self.full.width) / 2, (H - self.full.height) / 2 - 40)
        elif k in ("title", "quote"):
            a, b = self.parts
            al = min(1, age / 1.0)
            tot = a.height + (b.height + 30 if b else 0)
            y = (H - tot) / 2 - 40
            blend(fr, a, (W - a.width) / 2, y, al)
            if b: blend(fr, b, (W - b.width) / 2, y + a.height + 30, min(1, max(0, (age - 0.8) / 1.0)))
        elif k == "person":
            al = min(1, age / 0.9)
            blend(fr, self.sil, 140, 200, al)
            x = 790; y = 330
            blend(fr, self.name, x, y, al); y += self.name.height + 4
            if self.hl: blend(fr, self.hl, x, y, min(1, max(0, (age - 0.3) / 0.8))); y += self.hl.height + 6
            cv2.line(fr, (x + 10, int(y)), (x + 900, int(y)), tuple(int(c * al * 0.5) for c in PAPER[::-1]), 2); y += 25
            blend(fr, self.role, x, y, min(1, max(0, (age - 0.5) / 0.8))); y += self.role.height + 15
            if self.tag: blend(fr, self.tag, x, y, min(1, max(0, (age - 1.0) / 0.8)))
        elif k == "board":
            self.draw_board(fr, age)
        elif k == "levels":
            y = 260
            for r, (a, b) in enumerate(self.rows):
                al = min(1, max(0, (age - r * 1.2) / 0.8))
                blend(fr, a, 260, y, al); blend(fr, b, 860, y + 10, al)
                cv2.line(fr, (270, int(y + 100)), (1660, int(y + 100)), tuple(int(c * al * 0.35) for c in PAPER[::-1]), 1)
                y += 180


def _dashed(fr, p0, p1, col, th, dash=16):
    p0, p1 = np.array(p0, float), np.array(p1, float); L = np.linalg.norm(p1 - p0)
    if L < 1: return
    d = (p1 - p0) / L
    for t in np.arange(0, L, dash * 2):
        a_ = p0 + d * t; b_ = p0 + d * min(L, t + dash)
        cv2.line(fr, tuple(int(v) for v in a_), tuple(int(v) for v in b_), col, th, cv2.LINE_AA)


def _board(self, fr, age):
    """Connection board: Epstein in the centre, one box per person on an ellipse.
    node: name, sub, ang (deg, 0 = right, 90 = down), status d/t/s, edge solid/dashed/power/cut."""
    cx, cy, rx, ry = 960, 465, 650, 290
    new = set(self.s.get("new", []))
    COL = {"d": (90, 120, 230), "t": (110, 170, 230), "s": (150, 150, 150)}      # BGR: coral, amber, grey
    if self.title: blend(fr, self.title, (W - self.title.width) / 2, 40, min(1, age / 0.8))
    boxes = []
    for n, im_n, im_s in self.nodes:
        a_ = np.radians(n["ang"]); x = cx + rx * np.cos(a_); y = cy + ry * np.sin(a_)
        w = max(im_n.width, im_s.width if im_s else 0) + 36; h = im_n.height + (im_s.height + 6 if im_s else 0) + 26
        al = min(1, max(0, (age - 0.6) / 0.9)) if n["name"] in new else 1.0
        boxes.append((n, im_n, im_s, x, y, w, h, al))
    for n, im_n, im_s, x, y, w, h, al in boxes:           # edges first
        if al <= 0: continue
        e = n.get("edge", "solid"); grow = min(1, max(0, (age - 0.3) / 1.0)) if n["name"] in new else 1.0
        ex, ey = cx + (x - cx) * grow, cy + (y - cy) * grow
        if e == "power":
            col = tuple(int(c * al) for c in (60, 60, 220)); cv2.line(fr, (cx, cy), (int(ex), int(ey)), col, 7, cv2.LINE_AA)
        elif e == "cut":
            col = tuple(int(c * al) for c in (60, 60, 200)); _dashed(fr, (cx, cy), (ex, ey), col, 4, 10)
        elif e == "dashed":
            col = tuple(int(c * al) for c in (170, 170, 170)); _dashed(fr, (cx, cy), (ex, ey), col, 2)
        else:
            col = tuple(int(c * al) for c in (170, 170, 170)); cv2.line(fr, (cx, cy), (int(ex), int(ey)), col, 2, cv2.LINE_AA)
    cv2.circle(fr, (cx, cy), 118, (25, 25, 60), -1, cv2.LINE_AA); cv2.circle(fr, (cx, cy), 118, (60, 60, 220), 3, cv2.LINE_AA)
    blend(fr, self.center, cx - self.center.width / 2, cy - self.center.height / 2)
    for n, im_n, im_s, x, y, w, h, al in boxes:
        if al <= 0: continue
        x0, y0 = int(x - w / 2), int(y - h / 2)
        sub = fr[max(0, y0):y0 + h, max(0, x0):x0 + w]; sub[:] = (sub * (1 - al) + np.array([18, 18, 20]) * al).astype(np.uint8)
        col = tuple(int(c * al) for c in COL.get(n.get("status", "s"), COL["s"]))
        cv2.rectangle(fr, (x0, y0), (x0 + w, y0 + h), col, 3 if n["name"] in new else 2, cv2.LINE_AA)
        blend(fr, im_n, x0 + 18, y0 + 12, al)
        if im_s: blend(fr, im_s, x0 + 18, y0 + 18 + im_n.height, al)
    for n, im_n, im_s, x, y, w, h, al in boxes:           # edge labels, clear of the centre circle
        grow = min(1, max(0, (age - 0.3) / 1.0)) if n["name"] in new else 1.0
        if al <= 0 or not n.get("edge_label") or grow < 1: continue
        lab = rgba_text_block([n["edge_label"]], font(F_MONO, 24), (235, 150, 140, 255), maxw=400, shadow=True)
        lx, ly = cx + (x - cx) * 0.5, cy + (y - cy) * 0.5
        bx = int(lx - lab.width - 4 if x >= cx else lx + 4); by = int(ly + 10)
        sub = fr[by - 4:by + lab.height + 4, bx - 8:bx + lab.width + 8]; sub[:] = (sub * (1 - 0.9 * al) + np.array([14, 14, 16]) * 0.9 * al).astype(np.uint8)
        blend(fr, lab, bx, by, al)


Card.draw_board = _board


def make_overlays():
    rng = np.random.default_rng(7)
    grain = [cv2.GaussianBlur(rng.integers(0, 255, (H // 2, W // 2), dtype=np.uint8), (0, 0), 0.6) for _ in range(6)]
    grain = [cv2.cvtColor(cv2.resize(g, (W, H)), cv2.COLOR_GRAY2BGR) for g in grain]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    vig = np.clip(1.0 - 0.55 * np.clip(r - 0.45, 0, None) ** 1.4, 0.35, 1.0)
    vig = cv2.cvtColor((vig * 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)
    return grain, vig


# ---------------------------------------------------------------- audio
def drone(seconds, gaps, sr=48000):
    t = np.arange(int(seconds * sr)) / sr
    y = np.zeros_like(t)
    for f0, a, lf in ((55.0, 0.5, 0.031), (82.4, 0.28, 0.022), (110.0, 0.16, 0.017), (164.8, 0.07, 0.013)):
        y += a * (0.6 + 0.4 * np.sin(2 * np.pi * lf * t + f0)) * np.sin(2 * np.pi * f0 * t + 0.3 * np.sin(2 * np.pi * 0.07 * t))
    rng = np.random.default_rng(3)
    n = rng.standard_normal(len(t))
    import scipy.signal as ss
    b, a_ = ss.butter(2, 300 / (sr / 2)); n = ss.lfilter(b, a_, n)
    y += 0.25 * n / (np.abs(n).max() + 1e-9)
    env = np.full_like(t, 0.55)
    for g0, g1 in gaps:                                    # swell a little during each pause
        m = (t >= g0 - 0.3) & (t <= g1 + 0.6)
        env[m] = 1.0
    env = ss.lfilter([0.0005], [1, -0.9995], env) / 1.0
    fade = np.minimum(1, np.minimum(t / 4.0, (seconds - t) / 5.0))
    y = y * env * fade
    y = y / (np.abs(y).max() + 1e-9) * 10 ** (-20 / 20)
    return (y * 32767).astype(np.int16), sr


# ---------------------------------------------------------------- render
def build(ep_dir, stills=False, span=None):
    E = json.load(open(os.path.join(ep_dir, "episode.json")))
    rows, vend = timeline(ep_dir)
    total = vend + TAIL
    # shots: each starts at the start time of the line whose text begins with "at"
    shots = []
    for sh in E["shots"]:
        r = next((r for r in rows if r["part"] == sh["part"] and r["text"].startswith(sh["at"])), None)
        if r is None: sys.exit("shot anchor not found: %s / %s" % (sh["part"], sh["at"]))
        t0 = r["t0"] - 0.25
        if sh.get("word"):                       # switch mid-sentence, when this word is spoken
            WW = json.load(open(os.path.join(ep_dir, "words.json")))
            key = norm(sh["word"]).replace(" ", "")
            cand = [w for w in WW if r["t0"] - 0.2 <= w[1] < r["t1"] + 0.6]
            hit = next((w for w in cand if norm(w[0]).replace(" ", "").startswith(key)), None) or \
                  next((w for w in cand if key[:4] in norm(w[0]).replace(" ", "")), None)
            if hit is None: sys.exit("word anchor not found: %s / %s" % (sh["at"], sh["word"]))
            t0 = hit[1] - 0.12
        shots.append(dict(sh, t0=t0))
    # running year bar: {"part", "at", "word"?, "year"} entries; year None hides the bar
    yrs = []
    for y in E.get("years", []):
        r = next((r for r in rows if r["part"] == y["part"] and r["text"].startswith(y["at"])), None)
        if r is None: sys.exit("year anchor not found: %s / %s" % (y["part"], y["at"]))
        t0 = r["t0"]
        if y.get("word"):
            WW = json.load(open(os.path.join(ep_dir, "words.json"))); key = norm(y["word"]).replace(" ", "")
            hit = next((w for w in WW if r["t0"] - 0.2 <= w[1] < r["t1"] + 0.6 and norm(w[0]).replace(" ", "").startswith(key)), None)
            if hit is None: sys.exit("year word not found: %s / %s" % (y["at"], y["word"]))
            t0 = hit[1]
        yrs.append((t0, y["year"]))
    yrs.sort()
    shots.append(dict(E["end"], t0=vend + 0.6))
    shots.sort(key=lambda s: s["t0"])
    for k, s in enumerate(shots): s["t1"] = shots[k + 1]["t0"] if k + 1 < len(shots) else total
    for s in shots:
        s["obj"] = LazyPhoto(os.path.join(ep_dir, s["photo"]), s.get("fit", "cover")) if "photo" in s else Card(s)
    # subtitles: pre-render; split long lines into chunks by word count
    fsub = font(F_SANS, 42)
    subs = []
    for r in rows:
        words = r["text"].split(); chunks = []
        while words:
            take = len(words) if len(words) <= 16 else min(14, len(words) // 2 + 1)
            chunks.append(" ".join(words[:take])); words = words[take:]
        tot = sum(len(c.split()) for c in chunks); t = r["t0"]
        for c in chunks:
            d = (r["t1"] - r["t0"]) * len(c.split()) / tot
            subs.append((t, t + d - 0.05, rgba_text_block([c], fsub, (245, 245, 240, 255), align="center", maxw=1500, shadow=True)))
            t += d
    flab = font(F_SANS, 30); fcred = font(F_SANS, 22); fsrc = font(F_SANS, 24)
    for s in shots:
        s["lab"] = rgba_text_block([s["label"]], flab, (235, 228, 210, 255), maxw=1300, shadow=True) if s.get("label") else None
        s["ot"] = rgba_text_block([s["overlay_title"]], font(F_SERIF, 96, 600), PAPER + (255,), align="center", maxw=1700) if s.get("overlay_title") else None
        s["cred"] = rgba_text_block([s["credit"]], fcred, (200, 195, 180, 230), maxw=1200, shadow=True) if s.get("credit") else None
    srcs = {int(k): rgba_text_block(["Sumber: " + v], fsrc, (190, 185, 170, 230), maxw=1150, shadow=True) for k, v in E.get("sources", {}).items()}
    # per-claim sources: a shot's "src" stays on screen until the next shot with a src, or the part ends
    cur, lastp, cache = None, None, {}
    for s in shots:
        if s.get("part") != lastp: cur, lastp = None, s.get("part")
        if s.get("src"): cur = s["src"]
        if cur and cur not in cache:
            cache[cur] = rgba_text_block(["Sumber: " + cur], fsrc, (190, 185, 170, 230), maxw=1150, shadow=True)
        s["srcim"] = cache.get(cur) if cur else None
    part_of = lambda t: max([r["part"] for r in rows if r["t0"] <= t] or [0])
    grain, vig = make_overlays()

    def shot_frame(s, t):
        age = t - s["t0"]
        if "photo" in s:
            fr = s["obj"].frame(min(1, age / max(1, s["t1"] - s["t0"])), int(s["t0"] * 10))
            if s.get("overlay_title"):
                fr[:] = (fr * 0.45).astype(np.uint8)
                blend(fr, s["ot"], (W - s["ot"].width) / 2, H / 2 - s["ot"].height / 2 - 60, min(1, max(0, (age - 0.6) / 1.2)))
            if s["lab"]:
                LY = 92 if E.get("year_ticks") else 40
                y1 = LY + 10 + s["lab"].height
                fr[LY:y1, 40:80 + s["lab"].width] = (fr[LY:y1, 40:80 + s["lab"].width] * 0.4).astype(np.uint8)
                blend(fr, s["lab"], 60, LY + 5, min(1, age / 0.8))
            fr[H - 66:H] = (fr[H - 66:H] * 0.5).astype(np.uint8)
            if s["cred"]: blend(fr, s["cred"], W - s["cred"].width - 40, H - 52)
        else:
            fr = np.zeros((H, W, 3), np.uint8); s["obj"].draw(fr, age)
            if s.get("photo_end"): pass
        return fr

    TICKS = E.get("year_ticks", [])
    BX0, BX1, BY = 230, 1690, 30
    tick_x = {yv: BX0 + (BX1 - BX0) * i / max(1, len(TICKS) - 1) for i, yv in enumerate(TICKS)}
    fty = font(F_SANS, 19); ftc = font(F_SANS, 26, 700)
    tick_im = {yv: rgba_text_block([str(yv)], fty, (170, 165, 150, 255), align="center") for yv in TICKS}
    def year_x(yv):
        if yv <= TICKS[0]: return tick_x[TICKS[0]]
        if yv >= TICKS[-1]: return tick_x[TICKS[-1]]
        for a, b in zip(TICKS, TICKS[1:]):
            if a <= yv <= b: return tick_x[a] + (tick_x[b] - tick_x[a]) * (yv - a) / max(1, b - a)
    cur_im = {}
    def draw_bar(fr, t):
        if not TICKS or not yrs or t >= vend: return
        past = [(t0, yv) for t0, yv in yrs if t0 <= t]
        if not past or past[-1][1] is None: return
        t0, yv = past[-1]
        prev = next((p for p in reversed(past[:-1]) if p[1] is not None), None)
        x_new = year_x(yv)
        if prev is not None and t - t0 < 0.9:
            u = (t - t0) / 0.9; u = u * u * (3 - 2 * u)
            x = year_x(prev[1]) + (x_new - year_x(prev[1])) * u
        else: x = x_new
        fade = 1.0
        if prev is None or (past[-2][1] is None if len(past) > 1 else True): fade = min(1, (t - t0) / 0.6)
        fr[0:78] = (fr[0:78] * (1 - 0.55 * fade)).astype(np.uint8)
        cv2.line(fr, (BX0, BY), (BX1, BY), (95, 95, 100), 2, cv2.LINE_AA)
        for tv, tx in tick_x.items():
            cv2.line(fr, (int(tx), BY - 6), (int(tx), BY + 6), (120, 120, 125), 2, cv2.LINE_AA)
            if abs(tx - x) > 62: blend(fr, tick_im[tv], tx - tick_im[tv].width / 2, BY + 12, 0.85 * fade)
        cv2.line(fr, (BX0, BY), (int(x), BY), (60, 60, 200), 3, cv2.LINE_AA)
        cv2.circle(fr, (int(x), BY), 13, (40, 40, 120), -1, cv2.LINE_AA)
        cv2.circle(fr, (int(x), BY), 8, (70, 70, 235), -1, cv2.LINE_AA)
        if yv not in cur_im: cur_im[yv] = rgba_text_block([str(yv)], ftc, (245, 110, 100, 255), align="center", shadow=True)
        im = cur_im[yv]; blend(fr, im, x - im.width / 2, BY + 10, fade)

    def frame_at(t):
        cur = [s for s in shots if s["t0"] <= t < s["t1"]]
        s = cur[0] if cur else shots[-1]
        fr = shot_frame(s, t)
        k = shots.index(s)
        if k and t - s["t0"] < XFADE:                                   # crossfade from previous shot
            prev = shot_frame(shots[k - 1], t)
            a = (t - s["t0"]) / XFADE
            fr = cv2.addWeighted(prev, 1 - a, fr, a, 0)
        fr = cv2.multiply(fr, vig, scale=1 / 255)
        fr = cv2.addWeighted(fr, 0.93, grain[int(t * FPS) % len(grain)], 0.07, 0)
        if t < vend:
            p = part_of(t)
            if s.get("srcim") is not None:
                im = s["srcim"]; fr[H - 66:H, 0:80 + im.width] = (fr[H - 66:H, 0:80 + im.width] * 0.6).astype(np.uint8)
                blend(fr, im, 40, H - 56)
            elif p in srcs: blend(fr, srcs[p], 40, H - 56)
        for a0, a1, im in subs:
            if a0 <= t < a1:
                x, y = int((W - im.width) / 2), int(H - 200 - (im.height - 60))
                fr[y + 4:y + im.height - 2, max(0, x - 20):min(W, x + im.width + 20)] = (fr[y + 4:y + im.height - 2, max(0, x - 20):min(W, x + im.width + 20)] * 0.5).astype(np.uint8)
                blend(fr, im, x, y); break
        if s.get("card") != "board": draw_bar(fr, t)
        if t < 0.8: fr = (fr * (t / 0.8)).astype(np.uint8)
        if t > total - 2.0: fr = (fr * max(0, (total - t) / 2.0)).astype(np.uint8)
        return fr

    out_dir = os.path.join(ep_dir, "out"); os.makedirs(out_dir, exist_ok=True)
    if stills:
        for s in shots:
            t = min(s["t1"] - 0.1, s["t0"] + 2.5)
            cv2.imwrite(os.path.join(out_dir, "still_%06.1f.jpg" % t), frame_at(t), [cv2.IMWRITE_JPEG_QUALITY, 80])
        return
    # audio: voice + drone
    gaps = []
    t = 0.0
    P = json.load(open(os.path.join(ep_dir, "parts.json")))
    for p in P["parts"]:
        t += p["dur"]; gaps.append((t, t + P["jeda_s"])); t += P["jeda_s"]
    d, sr = drone(total, gaps)
    dpath = os.path.join(out_dir, "drone.wav")
    with wave.open(dpath, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(d.tobytes())
    vid = os.path.join(out_dir, "video_only%s.mp4" % (("_" + os.environ["LF_SEG"].split("/")[0]) if os.environ.get("LF_SEG") else ""))
    ff = None if os.environ.get("LF_MUX") else subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-vf", "hqdn3d=3:3:0:0", "-c:v", "libx264", "-preset", "veryfast", "-crf", "25", "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    T0, T1 = 0.0, total
    if span:
        a, b = span; Pp = json.load(open(os.path.join(ep_dir, "parts.json")))
        st, t = [], 0.0
        for p in Pp["parts"]: st.append(t); t += p["dur"] + Pp["jeda_s"]
        T0 = st[a]; T1 = (st[b + 1] if b + 1 < len(st) else total)
    n = int((T1 - T0) * FPS) if ff else 0; i0 = 0      # LF_MUX: video_only.mp4 already joined, add audio only
    seg = os.environ.get("LF_SEG")                      # "k/m": render only the k-th of m frame ranges to video_only_k.mp4
    if seg: k_, m_ = map(int, seg.split("/")); i0, n = n * k_ // m_, n * (k_ + 1) // m_
    for i in range(i0, n):
        ff.stdin.write(frame_at(T0 + i / FPS).tobytes())
        if i % (FPS * 30) == 0: print("frame", i, "/", n, flush=True)
    if ff: ff.stdin.close(); ff.wait()
    if seg: return
    final = os.path.join(out_dir, E["slug"] + (f"-parts{span[0]}-{span[1]}" if span else "") + ".mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", os.path.join(ep_dir, "voice.wav"), "-i", dpath,
                    "-filter_complex", "[1:a]aresample=48000,adelay=0|0,apad[v];[2:a]volume=1.0[d];[v][d]amix=inputs=2:duration=longest:normalize=0,"
                    "atrim=%.2f:%.2f,asetpts=PTS-STARTPTS,afade=t=out:st=%.2f:d=1.2,loudnorm=I=-16:TP=-1.5:LRA=11[a]" % (T0, T1, max(0, T1 - T0 - 1.2)),
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", final], check=True)
    print(json.dumps({"video": final, "length": round(total, 1)}))


if __name__ == "__main__":
    sp = next((a.split("=")[1] for a in sys.argv if a.startswith("--parts=")), None)
    build(sys.argv[1], stills="--stills" in sys.argv, span=tuple(int(x) for x in sp.split("-")) if sp else None)
