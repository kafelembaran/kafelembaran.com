"""Fail Arkib Epstein, Episod 1 intro (v2): shot list with a source on screen for every claim.
Shots are keyed to the start of a script line ("at") and optionally to a spoken word ("word")."""
import json, os
EP = os.path.dirname(os.path.abspath(__file__)) + "/"
WC = lambda a, l: f"Foto: {a}, {l}, Wikimedia Commons"
def T(part, at, *lines, src=None, word=None):
    return _x({"part": part, "at": at, "card": "type", "lines": list(lines)}, src, word)
def TT(part, at, text, sub="", size=120, src=None, word=None):
    return _x({"part": part, "at": at, "card": "title", "text": text, "sub": sub, "size": size}, src, word)
def Q(part, at, text, who, src=None, word=None):
    return _x({"part": part, "at": at, "card": "quote", "text": text, "who": who}, src, word)
def PH(part, at, f, label, credit, src=None, word=None, fit=None):
    d = _x({"part": part, "at": at, "photo": "photos/" + f, "label": label, "credit": credit}, src, word)
    if fit: d["fit"] = fit
    return d
def PE(part, at, name, role, tag="", gender="m", highlight="", src=None, word=None, eye=None):
    d = _x({"part": part, "at": at, "card": "person", "name": name, "role": role, "tag": tag, "gender": gender,
            "highlight": highlight, "menace": False}, src, word)
    if eye: d["eye"] = eye
    return d
def _x(d, src, word):
    if src: d["src"] = src
    if word: d["word"] = word
    return d

S_RNS = "Religion News Service (3 Feb 2026); Middle East Eye; fail DOJ, Feb-Mac 2017"
S_EMAIL = "E-mel pengirim, 22 Mac 2017 (fail DOJ), dipetik Religion News Service"
S_MEE = "Middle East Eye (Feb 2026), e-mel dalam fail DOJ"
S_NYT = "The New York Times (Apr 2026), berdasarkan fail DOJ"
S_PLEA = "Mahkamah negeri Florida, Jun 2008"
S_DOJ = "Jabatan Kehakiman AS, 30 Jan 2026 (Epstein Files Transparency Act)"
S_FBI = "Memo FBI Los Angeles, Okt 2020 (fail DOJ); Al Jazeera; Times of Israel"
S_COHEN = "Yossi Cohen kepada The Free Press, dipetik Fox News (15 Feb 2026)"
S_PL = "Reuters (3 Feb 2026); Pejabat Perdana Menteri Poland"
S_KR = "Reuters, 5 Feb 2026"
S_OPR = "Laporan OPR Jabatan Kehakiman AS (Nov 2020), nota kaki hlm. 169"

I = [
    # 0: the shipment
    T(0, "Awal tahun", "AWAL 2017", src=S_RNS),
    PH(0, "Tiga bingkai", "keep_frame.jpg", "Bingkai gambar (gambar hiasan)", WC("Jeldris", "CC BY-SA 3.0"), fit="contain"),
    PH(0, "Tiga bingkai", "keep_cargo.jpg", "Pesawat kargo British Airways (gambar hiasan)", WC("Piotr Pasula", "CC BY-SA 3.0"), word="kargo"),
    PH(0, "Tiga bingkai", "keep_jeddah.jpg", "Jeddah, Arab Saudi", WC("Nick-D", "CC BY-SA 4.0"), word="Arab"),
    T(0, "Dalam dokumen", "Dokumen penghantaran:", "", "\"picture frames\"", src=S_RNS),
    TT(0, "Tapi di dalamnya", "Tapi di dalamnya, bukan gambar.", "", 80),
    PH(0, "Di dalamnya, kepingan", "keep_kaabah.jpg", "Kaabah, Masjidil Haram, Makkah", WC("omar_chatriwala", "CC BY 2.0"), src=S_NYT),
    PH(0, "Satu lagi", "keep_kiswah.jpg", "Kiswah, pintu Kaabah", WC("Abdullah Shakoor", "CC0")),
    PH(0, "Satu lagi", "keep_kiswah2.jpg", "Sulaman emas pada kiswah", WC("Abdullah Shakoor", "CC0"), word="hitam"),
    Q(0, "Dalam e-melnya", "\"...disentuh oleh sekurang-kurangnya 10 juta orang Islam.\"", "E-mel pengirim kepada pejabat Epstein, 2017", src=S_EMAIL),
    PH(0, "Dalam e-melnya", "keep_jemaah.jpg", "Jemaah di Masjidil Haram", WC("Al Jazeera English", "CC BY-SA 2.0"), word="Islam"),
    T(0, "Nilai dalam invois", "Nilai dalam invois:", "", "US$10,980", src=S_RNS),
    # 1: who sent it, where it went, who received it
    PE(1, "Penghantaran itu", "Ahli perniagaan", ["Wanita, Emiriah Arab Bersatu", "Menguruskan penghantaran, 2017"], gender="f",
       highlight="Perantara penghantaran kiswah", tag="Tidak didakwa. Tidak dinamakan dalam siri ini.", src=S_MEE),
    PH(1, "Penghantaran itu", "keep_dubai.jpg", "Dubai, Emiriah Arab Bersatu (gambar hiasan)", WC("Joi Ito", "CC BY 2.0"), word="Emiriah"),
    PE(1, "Penghantaran itu", "Seorang kenalan", ["Arab Saudi"], highlight="Rakan dalam penghantaran", word="kenalan"),
    PH(1, "Destinasinya", "ISLAND", "Little Saint James, Kepulauan Virgin AS", "ISLAND_CREDIT", src=S_NYT),
    PH(1, "Di atas pulau", "keep_mosque.jpg", "Bangunan di Little Saint James (gambar arkib FBI, 2019)", "Foto: FBI, domain awam, Wikimedia Commons"),
    T(1, "Pemilik pulau itu memanggilnya", "Epstein memanggilnya:", "", "\"masjid\""),
    Q(1, "Pembantunya menulis", "\"We are receiving 3 pieces from the Kaaba.\"", "Pembantu Epstein kepada ejen kastam, 2017", src=S_NYT),
    T(1, "Pemilik pulau itu, ketika", "Pemilik pulau:", "", "pesalah seks yang disabitkan", "di mahkamah (2008)", src=S_PLEA),
    PH(1, "Pemilik pulau itu, ketika", "keep_gavel.jpg", "Mahkamah (gambar hiasan)", WC("Joe Gratz", "CC0"), word="mahkamah"),
    PE(1, "Namanya Jeffrey", "Jeffrey Epstein", ["Ahli kewangan, New York", "1953 - 2019"], "Disabitkan, 2008 (Florida)",
       highlight="Guru tanpa ijazah. Pengurus wang bilionair.", eye="red", src=S_PLEA),
    # 2: the files, three levels
    T(2, "Kita tahu", "30 JANUARI 2026", src=S_DOJ),
    PH(2, "Kita tahu", "keep_doj.jpg", "Jabatan Kehakiman Amerika, Washington DC", WC("Gunnar Klack", "CC BY-SA 4.0"), word="Jabatan"),
    PH(2, "Kita tahu", "keep_boxes.jpg", "Kotak dokumen arkib (gambar hiasan)", WC("The National Archives UK", "CC BY 3.0"), word="berjuta"),
    PH(2, "Fail itu penuh", "keep_shelves.jpg", "Fail arkib (gambar hiasan)", WC("Smallison", "CC BY-SA 4.0")),
    PH(2, "Ahli politik", "keep_capitol.jpg", "Capitol, Washington DC (gambar hiasan)", WC("Diego Delso", "CC BY-SA 3.0")),
    PH(2, "Bilionair", "keep_jet.jpg", "Jet peribadi (gambar hiasan)", WC("Highway-99", "CC BY-SA 4.0")),
    PH(2, "Saintis", "keep_lab.jpg", "Makmal (gambar hiasan)", WC("Tweenk", "CC BY 3.0")),
    PH(2, "Kerabat", "keep_crown.jpg", "Mahkota (gambar hiasan)", WC("Dennis G. Jarvis", "CC BY-SA 2.0")),
    TT(2, "Tapi berada", "Berada dalam fail", "tidak bermakna bersalah.", 90),
    {"part": 2, "at": "Dalam siri ini", "card": "levels",
     "rows": [["DISABITKAN", "oleh mahkamah"], ["DITUDUH", "dakwaan, belum dibuktikan"], ["DISEBUT", "nama dalam fail, itu sahaja"]]},
    # 3: who was he? spy, predator, asset
    TT(3, "Jadi", "Siapakah sebenarnya Jeffrey Epstein?", "", 96),
    T(3, "Seorang pemangsa", "PEMANGSA?"),
    T(3, "Seorang pengintip", "PEMANGSA?", "PENGINTIP?"),
    T(3, "Atau aset", "PEMANGSA?", "PENGINTIP?", "ASET NEGARA?"),
    Q(3, "Dalam fail itu", "\"CHS became convinced Epstein was a co-opted Mossad Agent.\"", "Pemberi maklumat FBI, memo Okt 2020", src=S_FBI),
    T(3, "Tetapi itu dakwaan", "DAKWAAN SATU SUMBER.", "", "Tidak pernah disahkan.", src=S_FBI),
    Q(3, "Bekas ketua", "\"Bukan ejen. Bukan operatif. Bukan apa-apa.\"", "Yossi Cohen, bekas ketua Mossad, Feb 2026", src=S_COHEN),
    dict(PH(3, "Perdana Menteri Poland", "POLAND", "Pejabat Perdana Menteri, Warsaw, Poland", "POLAND_CREDIT", src=S_PL), fit="contain"),
    T(3, "Perdana Menteri Poland", "3 Feb 2026:", "Poland tubuh pasukan khas.", "", "Kaitan dengan perisikan Rusia?", word="pasukan", src=S_PL),
    PH(3, "Kremlin menolaknya", "KREMLIN", "Kremlin, Moscow", "KREMLIN_CREDIT", src=S_KR),
    T(3, "Dan pendakwa raya", "Pejabat Peguam AS, Florida, 2007:", "perjanjian tanpa pendakwaan.", src=S_OPR),
    Q(3, "Dan pendakwa raya", "Aset perisikan? \"The answer is no.\"", "Pendakwa raya kes Epstein, kepada penyiasat DOJ", word="ditanya", src=S_OPR),
    TT(3, "Yang disahkan", "Disahkan mahkamah:", "pesalah seks (Florida, 2008)", 100, src=S_PLEA),
    PH(3, "Selebihnya", "keep_shelves.jpg", "Fail arkib (gambar hiasan)", WC("Smallison", "CC BY-SA 4.0"), src=S_DOJ),
    # 4: the real question
    TT(4, "Tetapi soalan sebenar", "Bukan untuk siapa dia bekerja.", "", 80),
    T(4, "Soalannya", "Bagaimana dia dilindungi", "begitu lama?", "", "Bagaimana, akhirnya,", "dia dibongkar?"),
    TT(4, "Untuk menjawabnya", "Kembali ke permulaan.", "", 80),
    PH(4, "Kepada seorang budak", "BROOKLYN", "Coney Island, Brooklyn (poskad, c. 1940)", "BROOKLYN_CREDIT"),
    # 5-6: titles
    TT(5, "FAIL ARKIB", "FAIL ARKIB", "Epstein", 150),
    TT(6, "EPISOD SATU", "EPISOD SATU", "Siapakah Jeffrey Epstein?", 130),
]
E = {"slug": "fail-arkib-epstein-ep1-intro", "title": "Fail Arkib: Epstein, Episod 1 (intro)", "shots": I,
     "end": {"card": "title", "text": "Bersambung", "sub": "Episod 1", "size": 110},
     "sources": {}}
# fill the photos chosen from candidates (see choose.json), drop any still missing
C = json.load(open(EP + "choose.json")) if os.path.exists(EP + "choose.json") else {}
keep = []
for s in E["shots"]:
    ph = s.get("photo", "")
    key = ph.split("/")[-1]
    if key in ("ISLAND", "POLAND", "KREMLIN", "BROOKLYN"):
        if key not in C: continue
        s["photo"] = "photos/" + C[key]["file"]; s["credit"] = C[key]["credit"]
    keep.append(s)
E["shots"] = keep
json.dump(E, open(EP + "episode.json", "w"), ensure_ascii=False, indent=1)
print(len(E["shots"]), "shots")
