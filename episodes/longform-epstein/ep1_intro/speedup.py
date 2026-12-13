"""Speed up each long-form voice part (atempo, pitch kept) and tighten the pauses between parts.
voice.wav + parts.json from scripts/tts.py -> voice.wav (fast) + parts.json; originals kept as *_slow."""
import json, os, shutil, subprocess, sys, wave
import numpy as np

EP = os.path.dirname(os.path.abspath(__file__))
TEMPO, JEDA = 1.30, 1.4
src_wav, src_parts = os.path.join(EP, "voice.wav"), os.path.join(EP, "parts.json")
if not os.path.exists(os.path.join(EP, "voice_slow.wav")):
    shutil.copy(src_wav, os.path.join(EP, "voice_slow.wav")); shutil.copy(src_parts, os.path.join(EP, "parts_slow.json"))
P = json.load(open(os.path.join(EP, "parts_slow.json")))
w = wave.open(os.path.join(EP, "voice_slow.wav")); sr = w.getframerate(); ch = w.getnchannels()
a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, ch)[:, 0]
gap0 = P.get("jeda_s", 2.2)
out, t, parts = [], 0.0, []
for i, p in enumerate(P["parts"]):
    seg = a[int(t * sr):int((t + p["dur"]) * sr)]; t += p["dur"] + gap0
    raw = subprocess.run(["ffmpeg", "-v", "error", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "-",
                          "-filter:a", f"atempo={TEMPO}", "-f", "s16le", "-"], input=seg.tobytes(), capture_output=True, check=True).stdout
    fast = np.frombuffer(raw, np.int16)
    out.append(fast); parts.append(dict(p, dur=round(len(fast) / sr, 3)))
    if i + 1 < len(P["parts"]): out.append(np.zeros(int(JEDA * sr), np.int16))
y = np.concatenate(out)
with wave.open(src_wav, "wb") as o:
    o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes(y.tobytes())
json.dump(dict(P, jeda_s=JEDA, tempo=TEMPO, parts=parts), open(src_parts, "w"), ensure_ascii=False, indent=1)
print("voice", round(len(y) / sr, 1), "s;", [q["dur"] for q in parts])
