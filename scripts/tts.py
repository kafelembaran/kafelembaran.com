#!/usr/bin/env python3
"""Generate voice.wav for an episode from its tts_script.txt with Gemini TTS (one block).
Usage: GEMINI_API_KEY=... python3 scripts/tts.py episodes/<episode-dir> [...]
Writes voice.wav and tts_result.json (status, model, voice, error text; never the key) next to the script."""
import re, subprocess, shutil, time
import base64, json, os, sys, urllib.request, urllib.error, urllib.parse

API = "https://generativelanguage.googleapis.com/v1beta"
KEY = os.environ.get("GEMINI_API_KEY", "")
MODELS = ["gemini-3.8-flash-tts", "gemini-3.1-flash-tts-preview", "gemini-3.8-flash-lite-tts"]
WANT_VOICE, FALLBACK_VOICE = "enzo", "Achird"   # Achird = "Friendly" in the prebuilt list


def call(method, url, body=None):
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"x-goog-api-key": KEY, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        txt = e.read().decode(errors="replace")
        try: return e.code, json.loads(txt)
        except Exception: return e.code, {"raw": txt[:2000]}
    except Exception as e:
        return 0, {"raw": repr(e)[:500]}


def find_voice():
    """Look for a voice called Enzo in the extended library. Returns (voice id or None, notes)."""
    notes, token, seen = {}, None, 0
    for _ in range(40):
        url = f"{API}/voices?page_size=200" + (f"&page_token={urllib.parse.quote(token)}" if token else "")
        code, js = call("GET", url)
        if code != 200:
            notes["voices_error"] = {"http": code, "body": str(js)[:600]}; return None, notes
        items = next((v for v in js.values() if isinstance(v, list)), [])
        seen += len(items)
        if not notes.get("sample") and items: notes["sample"] = items[:2]
        for it in items:
            if isinstance(it, dict) and str(it.get("language_code", "")).lower().startswith(("ms", "id")):
                notes.setdefault("malay_voices", []).append(it)
            if WANT_VOICE in json.dumps(it).lower():
                notes.setdefault("matches", []).append(it)
        token = js.get("next_page_token") or js.get("nextPageToken")
        if not token: break
    notes["voices_seen"] = seen
    for it in notes.get("matches", []):
        if isinstance(it, dict):
            for k in ("voice", "name", "id", "voice_id", "voiceName"):
                if isinstance(it.get(k), str): return it[k].split("/")[-1], notes
        elif isinstance(it, str): return it, notes
    return None, notes


def pick_malay(notes):
    """Male, low/medium pitch Standard Malay voice, storyteller/companion persona preferred."""
    vs = [v for v in notes.get("malay_voices", []) if str(v.get("language_code", "")).lower().startswith("ms")]
    def score(v):
        sc = 0
        if v.get("gender") == "male": sc += 4
        if v.get("pitch") in ("low", "medium", "lower-middle"): sc += 2
        p = (str(v.get("persona", "")) + " " + str(v.get("description", ""))).lower()
        if any(k in p for k in ("storyteller", "narrator", "companion", "friendly", "warm", "calm")): sc += 2
        return sc
    vs.sort(key=score, reverse=True)
    return vs[0]["id"] if vs else None


def parse(path):
    style, lines, body = "", open(path, encoding="utf-8").read().splitlines(), []
    on = False
    for ln in lines:
        if ln.startswith("STYLE:"): style = ln[6:].strip()
        elif ln.startswith("VOICE:"): globals()["SCRIPT_VOICE"] = ln[6:].strip()
        elif ln.startswith("LONGFORM:"): globals()["SCRIPT_LONGFORM"] = ln[9:].strip().lower() in ("yes", "true", "1")
        elif ln.startswith("STRICT:"): globals()["SCRIPT_STRICT"] = ln[7:].strip().lower() in ("yes", "true", "1")
        elif "--- paste below ---" in ln: on = True
        elif on: body.append(ln)
    return style, "\n".join(body).strip()


def synth(text, style, voice, model):
    body = {"model": model,
            "input": [{"type": "user_input", "content": [{"type": "text", "text": text,
                       "annotations": [{"type": "speech_metadata", "style": style}]}]}],
            "response_format": {"type": "audio"},
            "generation_config": {"speech_config": [{"voice": voice}]}}
    code, js = call("POST", f"{API}/interactions", body)
    if code != 200: return None, {"http": code, "body": str(js)[:1200]}
    data = None
    for st in js.get("steps", []):
        if st.get("type") == "model_output":
            for c in st.get("content", []):
                if c.get("type") == "audio" and c.get("data"): data = c["data"]
    if not data: return None, {"http": 200, "body": "no audio in response: " + str(js)[:800]}
    return base64.b64decode(data), None


DEFAULT_VOICE = "auto-ms"     # override per script with "VOICE: enzo" or a voice id
MAX_SECONDS = 178.0           # Shorts / Reels limit is 180 s


def _dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return float(out or 0)


def finish_audio(ep):
    """Keep the raw take as voice_raw.wav, shorten long pauses, and speed up (max 6%) only if over 178 s."""
    if not shutil.which("ffmpeg"): return {"skipped": "no ffmpeg"}
    raw, out = os.path.join(ep, "voice_raw.wav"), os.path.join(ep, "voice.wav")
    shutil.copyfile(out, raw)
    tight = "silenceremove=stop_periods=-1:stop_duration=0.55:stop_threshold=-45dB:stop_silence=0.45"
    tmp = out + ".tmp.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", tight, tmp], check=True)
    d = _dur(tmp); tempo = 1.0
    if d > MAX_SECONDS:
        tempo = min(1.06, d / MAX_SECONDS)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", f"atempo={tempo:.4f}", out], check=True)
        os.remove(tmp)
    else:
        os.replace(tmp, out)
    return {"raw_s": round(_dur(raw), 1), "final_s": round(_dur(out), 1), "tempo": round(tempo, 4)}


JEDA_SECONDS = 2.2
LONGFORM_PAUSE_S = 12          # seconds between part calls            # long-form: silence put in at each "(jeda)" line


def longform(ep, text, style, voices):
    """Long-form (YouTube, no 3-minute cap): one TTS call per part between "(jeda)" lines,
    each part's own long gaps trimmed gently, joined with a fixed silence. No speed-up."""
    parts = [p.strip() for p in re.split(r"^\s*\(jeda\)\s*$", text, flags=re.M) if p.strip()]
    pdir = os.path.join(ep, "parts"); os.makedirs(pdir, exist_ok=True)
    log, files = [], []
    for i, part in enumerate(parts):
        wav = None
        if i: time.sleep(LONGFORM_PAUSE_S)      # pace the calls: avoid the per-minute rate limit
        for voice in voices:
            for model in MODELS:
                for attempt in range(4):        # on a rate limit, wait and retry the SAME model (same sound)
                    wav, err = synth(part, style, voice, model)
                    log.append({"part": i, "model": model, "voice": voice, "ok": wav is not None, "error": err})
                    if wav or not err or err.get("http") != 429: break
                    time.sleep(45)
                if wav: break
            if wav: break
        if not wav: return {"status": "failed", "attempts": log}
        raw = os.path.join(pdir, f"p{i:02d}_raw.wav"); out = os.path.join(pdir, f"p{i:02d}.wav")
        open(raw, "wb").write(wav)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                        "silenceremove=stop_periods=-1:stop_duration=1.3:stop_threshold=-45dB:stop_silence=0.9,aresample=24000",
                        "-ac", "1", out], check=True)
        files.append(out)
    gap = os.path.join(pdir, "gap.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", str(JEDA_SECONDS), gap], check=True)
    seq = []
    for i, f in enumerate(files): seq += ([gap] if i else []) + [f]
    lst = os.path.join(pdir, "list.txt"); open(lst, "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in seq))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, os.path.join(ep, "voice.wav")], check=True)
    durs = [round(_dur(f), 3) for f in files]
    json.dump({"jeda_s": JEDA_SECONDS, "parts": [{"text": t, "dur": d} for t, d in zip(parts, durs)]},
              open(os.path.join(ep, "parts.json"), "w"), ensure_ascii=False, indent=1)
    return {"status": "ok", "parts": len(parts), "final_s": round(_dur(os.path.join(ep, "voice.wav")), 1), "attempts": log}


def main():
    if not KEY: sys.exit("GEMINI_API_KEY is not set")
    enzo, notes = find_voice()
    for ep in sys.argv[1:]:
        script = os.path.join(ep, "tts_script.txt")
        style, text = parse(script)
        res = {"episode": ep, "words": len(text.split()), "voice_lookup": notes, "attempts": []}
        done = False
        sv = globals().pop("SCRIPT_VOICE", None)
        sv = sv or DEFAULT_VOICE            # channel default: native Malay voice (no pelat r)
        first = pick_malay(notes) if sv == "auto-ms" else (enzo if sv.lower() == "enzo" else sv)
        res["voice_wanted"] = sv
        if globals().pop("SCRIPT_LONGFORM", False):
            res.update(longform(ep, text, style, [v for v in (first, enzo, FALLBACK_VOICE) if v]))
            json.dump(res, open(os.path.join(ep, "tts_result.json"), "w"), ensure_ascii=False, indent=1)
            print(ep, res["status"], "longform", res.get("parts"), res.get("final_s")); continue
        os.makedirs("docs", exist_ok=True)
        json.dump(notes.get("malay_voices", []), open("docs/tts_voices_malay.json", "w"), ensure_ascii=False, indent=1)
        strict = globals().pop("SCRIPT_STRICT", False)   # STRICT: yes -> requested voice on the top model only, never a fallback
        for voice in ([first] if strict else [v for v in (first, enzo, FALLBACK_VOICE) if v]):
            for model in (MODELS[:1] if strict else MODELS):
                wav, err = synth(text, style, voice, model)
                res["attempts"].append({"model": model, "voice": voice, "ok": wav is not None, "error": err})
                if wav:
                    open(os.path.join(ep, "voice.wav"), "wb").write(wav)
                    res["post"] = finish_audio(ep)
                    res.update(status="ok", model=model, voice=voice, bytes=len(wav)); done = True; break
            if done: break
        if not done: res["status"] = "failed"
        json.dump(res, open(os.path.join(ep, "tts_result.json"), "w"), ensure_ascii=False, indent=1)
        print(ep, res["status"], res.get("model"), res.get("voice"))


if __name__ == "__main__":
    main()
