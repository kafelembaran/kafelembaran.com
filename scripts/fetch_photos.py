#!/usr/bin/env python3
"""Find free-licence photos for an episode and save them with credits.
Reads episodes/<ep>/photo_queries.txt (one search per line), searches Wikimedia Commons and Openverse,
keeps only licences that allow commercial use AND modification (CC0, Public Domain, CC BY, CC BY-SA),
downloads up to N images per query into episodes/<ep>/photos/, and writes photos/candidates.json
with title, author, licence, licence URL and source page for every file (needed for the on-screen/caption credit)."""
import json, os, re, sys, time, urllib.parse, urllib.request

UA = "KafeLembaranBot/1.0 (https://kafelembaran.com; educational shorts) python-urllib"
PER_QUERY = int(os.environ.get("PER_QUERY", "6"))
OK = re.compile(r"^(cc0|cc[- ]?zero|public domain|pd\b|pdm|cc[- ]by([- ]sa)?[- ]?\d(\.\d)?)", re.I)
BAD = re.compile(r"\b(nc|nd)\b|non-?commercial|no ?deriv", re.I)
strip = lambda s: re.sub(r"<[^>]+>", "", s or "").strip()


def get(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    return data if binary else json.loads(data.decode())


def licence_ok(name):
    name = (name or "").strip()
    return bool(OK.search(name)) and not BAD.search(name)


def commons(q):
    url = ("https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search"
           "&gsrnamespace=6&gsrlimit=30&prop=imageinfo&iiprop=url|extmetadata|size|mime&iiurlwidth=1600&gsrsearch="
           + urllib.parse.quote(q))
    out = []
    for p in (get(url).get("query", {}).get("pages", {}) or {}).values():
        ii = (p.get("imageinfo") or [{}])[0]; m = ii.get("extmetadata", {})
        if ii.get("mime") not in ("image/jpeg", "image/png"): continue
        lic = m.get("LicenseShortName", {}).get("value", "")
        out.append({"src": "Wikimedia Commons", "title": p.get("title", ""), "query": q,
                    "author": strip(m.get("Artist", {}).get("value", "")), "licence": lic,
                    "licence_url": m.get("LicenseUrl", {}).get("value", ""),
                    "page": ii.get("descriptionurl", ""), "url": ii.get("thumburl") or ii.get("url"),
                    "desc": strip(m.get("ImageDescription", {}).get("value", ""))[:300],
                    "date": strip(m.get("DateTimeOriginal", {}).get("value", ""))[:40],
                    "w": ii.get("width"), "h": ii.get("height"), "ok": licence_ok(lic)})
    return out


def openverse(q):
    url = ("https://api.openverse.org/v1/images/?page_size=20&license_type=commercial,modification&q="
           + urllib.parse.quote(q))
    out = []
    for r in get(url).get("results", []):
        lic = f"{r.get('license','')} {r.get('license_version','')}".strip()
        lic = "CC0" if r.get("license") == "cc0" else ("Public domain" if r.get("license") == "pdm" else "CC " + lic.upper().replace("CC ", ""))
        out.append({"src": "Openverse/" + (r.get("source") or r.get("provider") or ""), "title": r.get("title", ""), "query": q,
                    "author": r.get("creator") or "", "licence": lic, "licence_url": r.get("license_url", ""),
                    "page": r.get("foreign_landing_url", ""), "url": r.get("url", ""), "desc": "", "date": "",
                    "w": r.get("width"), "h": r.get("height"),
                    "ok": r.get("license") in ("cc0", "pdm", "by", "by-sa")})
    return out


def main(ep):
    qf = os.path.join(ep, "photo_queries.txt")
    queries = [l.strip() for l in open(qf, encoding="utf-8") if l.strip() and not l.startswith("#")]
    od = os.path.join(ep, "photos"); os.makedirs(od, exist_ok=True)
    cands, seen, n = [], set(), 0
    for q in queries:
        found = []
        for fn in (commons, openverse):
            try: found += fn(q)
            except Exception as e: cands.append({"query": q, "error": f"{fn.__name__}: {e!r}"[:300]})
        kept = 0
        for c in found:
            if not c.get("ok") or not c.get("url") or c["page"] in seen: continue
            if c.get("w") and c.get("h") and c["w"] < 800: continue
            seen.add(c["page"]); n += 1
            fname = f"c{n:02d}.jpg"
            try:
                open(os.path.join(od, fname), "wb").write(get(c["url"], binary=True)); c["file"] = fname
            except Exception as e:
                c["error"] = repr(e)[:200]
            cands.append(c); kept += 1; time.sleep(0.3)
            if kept >= PER_QUERY: break
    json.dump(cands, open(os.path.join(od, "candidates.json"), "w"), ensure_ascii=False, indent=1)
    print(ep, n, "candidates")


if __name__ == "__main__":
    for ep in sys.argv[1:]: main(ep)
