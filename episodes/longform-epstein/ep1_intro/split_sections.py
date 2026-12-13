"""One-call take (voice_raw.wav, untouched delivery) -> sections for the long-form renderer.
Finds the pause at each blank-line section break (the longest pause near where the syllable count
says the break should be), cuts there, and joins the sections with a fixed silence. No speed change."""
import json, os, re, wave
import numpy as np

EP = os.path.dirname(os.path.abspath(__file__))
JEDA = 1.4
body = open(os.path.join(EP, "tts_script.txt"), encoding="utf-8").read().split("--- paste below ---", 1)[1]
secs = [s.strip() for s in re.split(r"\n\s*\n", body) if s.strip()]
syl = [len(re.findall(r"[aeiouAEIOU]+", s)) for s in secs]

w = wave.open(os.path.join(EP, "voice_raw.wav")); sr = w.getframerate(); ch = w.getnchannels()
a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, ch)[:, 0].astype(np.float32)
hop = int(sr * 0.02)
rms = np.sqrt(np.convolve(a ** 2, np.ones(hop) / hop, mode="same"))[::hop]
db = 20 * np.log10(rms / 32768 + 1e-9)
quiet = db < -42
# runs of quiet frames -> pauses (start s, end s)
pauses, i = [], 0
while i < len(quiet):
    if quiet[i]:
        j = i
        while j < len(quiet) and quiet[j]: j += 1
        if (j - i) * 0.02 >= 0.35: pauses.append((i * 0.02, j * 0.02))
        i = j
    else: i += 1
speech = [k for k in range(len(quiet)) if not quiet[k]]
t0, t1 = speech[0] * 0.02, speech[-1] * 0.02 + 0.02
cuts, used = [], set()
for k in range(1, len(secs)):
    exp = t0 + (t1 - t0) * sum(syl[:k]) / sum(syl)
    cand = [(abs((p0 + p1) / 2 - exp) - 3.0 * (p1 - p0), n) for n, (p0, p1) in enumerate(pauses)
            if n not in used and (not cuts or p0 > cuts[-1][1])]
    _, n = min(cand); used.add(n); cuts.append(pauses[n])
fix = os.path.join(EP, "cuts_fix.json")          # manual override: {"5": [p0, p1], ...} = pause before section k
if os.path.exists(fix):
    for k, v in json.load(open(fix)).items(): cuts[int(k) - 1] = tuple(v)
edges = [t0] + [x for c in cuts for x in c] + [t1]
out, parts = [], []
for k, s in enumerate(secs):
    b0, b1 = edges[2 * k], edges[2 * k + 1]
    seg = a[int(max(0, b0 - 0.05) * sr):int((b1 + 0.15) * sr)].astype(np.int16)
    out.append(seg); parts.append({"text": s, "dur": round(len(seg) / sr, 3)})
    if k + 1 < len(secs): out.append(np.zeros(int(JEDA * sr), np.int16))
y = np.concatenate(out)
with wave.open(os.path.join(EP, "voice.wav"), "wb") as o:
    o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes(y.tobytes())
json.dump({"jeda_s": JEDA, "tempo": 1.0, "source": "voice_raw.wav (one call)", "parts": parts},
          open(os.path.join(EP, "parts.json"), "w"), ensure_ascii=False, indent=1)
print("sections", len(secs), "cut at", [round(c[0], 1) for c in cuts], "->", round(len(y) / sr, 1), "s")
for p in parts: print(round(p["dur"], 1), p["text"][:50].replace("\n", " "))
