"""Episod 1 voice: intro (ep1_intro voice.wav + parts.json, already in sections) + body takes ep1_a..ep1_e
(each one TTS call, voice_raw.wav untouched) split at their blank-line section breaks.
Writes ep1/voice.wav + parts.json for video/longform.py.  --fake: stand-in noise track to test anchors."""
import json, os, re, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
JEDA, SR = 1.4, 24000
FAKE = "--fake" in sys.argv


def body_sections(folder):
    txt = open(os.path.join(folder, "tts_script.txt"), encoding="utf-8").read().split("--- paste below ---", 1)[1]
    return [s.strip() for s in re.split(r"\n\s*\n", txt) if s.strip()]


def load(path):
    w = wave.open(path); sr = w.getframerate(); ch = w.getnchannels()
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, ch)[:, 0]
    assert sr == SR, (path, sr)
    return a


def split_take(folder, secs):
    a = load(os.path.join(folder, "voice_raw.wav")).astype(np.float32)
    hop = int(SR * 0.02)
    rms = np.sqrt(np.convolve(a ** 2, np.ones(hop) / hop, mode="same"))[::hop]
    quiet = 20 * np.log10(rms / 32768 + 1e-9) < -42
    pauses, i = [], 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]: j += 1
            if (j - i) * 0.02 >= 0.35: pauses.append((i * 0.02, j * 0.02))
            i = j
        else: i += 1
    sp = np.nonzero(~quiet)[0]; t0, t1 = sp[0] * 0.02, sp[-1] * 0.02 + 0.02
    syl = [len(re.findall(r"[aeiouAEIOU]+", s)) for s in secs]
    cuts = []
    for k in range(1, len(secs)):
        exp = t0 + (t1 - t0) * sum(syl[:k]) / sum(syl)
        cand = [(abs((p0 + p1) / 2 - exp) - 3.0 * (p1 - p0), (p0, p1)) for p0, p1 in pauses if not cuts or p0 > cuts[-1][1]]
        cuts.append(min(cand)[1])
    fix = os.path.join(folder, "cuts_fix.json")
    if os.path.exists(fix):
        for k, v in json.load(open(fix)).items(): cuts[int(k) - 1] = tuple(v)
    edges = [t0] + [x for c in cuts for x in c] + [t1]
    print(os.path.basename(folder), "cuts", [round(c[0], 1) for c in cuts])
    return [a[int(max(0, edges[2 * k] - 0.05) * SR):int((edges[2 * k + 1] + 0.15) * SR)].astype(np.int16) for k in range(len(secs))]


def fake_take(secs):
    rng = np.random.default_rng(1); out = []
    for s in secs:
        segs = []
        for sent in re.split(r"(?<=[.?!:])\s+", s.replace("\n", " ")):
            n = max(1, len(re.findall(r"[aeiouAEIOU]+", sent)))
            segs += [(rng.standard_normal(int(SR * n * 0.16)) * 3000).astype(np.int16), np.zeros(int(SR * 0.5), np.int16)]
        out.append(np.concatenate(segs))
    return out


# intro sections from ep1_intro
I = json.load(open(os.path.join(ROOT, "ep1_intro", "parts.json")))
ia = load(os.path.join(ROOT, "ep1_intro", "voice.wav"))
parts, audio, t = [], [], 0.0
for p in I["parts"]:
    audio.append(ia[int(t * SR):int((t + p["dur"]) * SR)]); parts.append(p["text"]); t += p["dur"] + I["jeda_s"]
for k in "abcde":
    f = os.path.join(ROOT, "ep1_" + k); secs = body_sections(f)
    takes = fake_take(secs) if FAKE else split_take(f, secs)
    audio += takes; parts += secs
out, P = [], []
for i, (txt, seg) in enumerate(zip(parts, audio)):
    out.append(seg); P.append({"text": txt, "dur": round(len(seg) / SR, 3)})
    if i + 1 < len(parts): out.append(np.zeros(int(JEDA * SR), np.int16))
y = np.concatenate(out)
with wave.open(os.path.join(HERE, "voice.wav"), "wb") as o:
    o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes(y.tobytes())
json.dump({"jeda_s": JEDA, "tempo": 1.0, "fake": FAKE, "parts": P}, open(os.path.join(HERE, "parts.json"), "w"), ensure_ascii=False, indent=1)
print(len(P), "parts,", round(len(y) / SR / 60, 2), "min", "(FAKE)" if FAKE else "")
