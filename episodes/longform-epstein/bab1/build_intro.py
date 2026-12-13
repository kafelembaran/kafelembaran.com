"""Intro shots (parts 0-3) for Fail Arkib Epstein bab 1: one image per noun, switched on the
spoken word. Replaces the part 0-3 shots in episode.json and keeps the rest."""
import json, os
EP = os.path.dirname(os.path.abspath(__file__)) + "/"
WC = lambda a, l: f"Foto: {a}, {l}, Wikimedia Commons"
T = lambda part, at, *lines: {"part": part, "at": at, "card": "type", "lines": list(lines)}
TT = lambda part, at, text, sub="", size=120: {"part": part, "at": at, "card": "title", "text": text, "sub": sub, "size": size}
PH = lambda part, at, f, label, credit, word=None: dict({"part": part, "at": at, "photo": "photos/" + f, "label": label, "credit": credit}, **({"word": word} if word else {}))
PE = lambda part, at, name, role, tag="", gender="m", word=None: dict({"part": part, "at": at, "card": "person", "name": name, "role": role, "tag": tag,
        "gender": gender, "menace": name in ("Jeffrey Epstein", "Steven Hoffenberg")}, **({"word": word} if word else {}))
I = [
    T(0, "Awal tahun", "AWAL 2017"),
    dict(PH(0, "Tiga bingkai", "keep_frame.jpg", "Bingkai gambar (gambar hiasan)", WC("Jeldris", "CC BY-SA 3.0")), fit="contain"),
    PH(0, "Tiga bingkai", "keep_cargo.jpg", "Pesawat kargo British Airways (gambar hiasan)", WC("Piotr Pasula", "CC BY-SA 3.0"), word="kargo"),
    PH(0, "Tiga bingkai", "keep_jeddah.jpg", "Jeddah, Arab Saudi", WC("Nick-D", "CC BY-SA 4.0"), word="Arab"),
    T(0, "Dalam dokumen", "Dokumen penghantaran:", "", "\"bingkai gambar\""),
    TT(0, "Tapi di dalamnya", "Tapi di dalamnya, bukan gambar.", "", 80),
    PH(0, "Di dalamnya, kepingan", "keep_kiswah.jpg", "Kiswah, pintu Kaabah", WC("Abdullah Shakoor", "CC0")),
    PH(0, "Kain hitam", "keep_kiswah2.jpg", "Sulaman emas pada kiswah", WC("Abdullah Shakoor", "CC0")),
    PH(0, "Kain hitam", "keep_kaabah.jpg", "Kaabah, Masjidil Haram, Makkah", WC("omar_chatriwala", "CC BY 2.0"), word="Kaabah"),
    PH(0, "Kain yang setiap", "keep_jemaah.jpg", "Jemaah di Masjidil Haram", WC("Al Jazeera English", "CC BY-SA 2.0"), word="jemaah"),
    T(0, "Nilai dalam invois", "Nilai dalam invois:", "", "US$10,980"),
    PE(1, "Penghantaran itu", "Ahli perniagaan", ["Wanita, Emiriah Arab Bersatu", "Menguruskan penghantaran, 2017"], gender="f"),
    PH(1, "Penghantaran itu", "keep_dubai.jpg", "Dubai, Emiriah Arab Bersatu (gambar hiasan)", WC("Joi Ito", "CC BY 2.0"), word="Emiriah"),
    PE(1, "Penghantaran itu", "Seorang kenalan", ["Arab Saudi"], word="kenalan"),
    T(1, "E-mel mereka", "Dalam e-mel:", "", "Bagaimana mereka mengenalinya?", "Tidak dinyatakan.", "", "Kenapa kain itu dihantar?", "Tidak dinyatakan."),
    T(1, "Penerimanya", "Penerima:", "", "pesalah seks yang disabitkan", "di mahkamah (2008)"),
    PH(1, "Penerimanya", "keep_gavel.jpg", "Mahkamah (gambar hiasan)", WC("Joe Gratz", "CC0"), word="mahkamah"),
    PE(1, "Namanya Jeffrey", "Jeffrey Epstein", ["Ahli kewangan, New York", "1953 - 2019"], "Disabitkan, 2008 (Florida)"),
    T(2, "Kita tahu", "JANUARI 2026"),
    PH(2, "Kita tahu", "keep_doj.jpg", "Jabatan Kehakiman Amerika, Washington DC", WC("Gunnar Klack", "CC BY-SA 4.0"), word="Jabatan"),
    PH(2, "Kita tahu", "keep_boxes.jpg", "Kotak dokumen arkib (gambar hiasan)", WC("The National Archives UK", "CC BY 3.0"), word="berjuta"),
    PH(2, "Fail itu penuh", "keep_shelves.jpg", "Fail arkib (gambar hiasan)", WC("Smallison", "CC BY-SA 4.0")),
    PH(2, "Ahli politik", "keep_capitol.jpg", "Capitol, Washington DC (gambar hiasan)", WC("Diego Delso", "CC BY-SA 3.0")),
    PH(2, "Bilionair", "keep_jet.jpg", "Jet peribadi (gambar hiasan)", WC("Highway-99", "CC BY-SA 4.0")),
    PH(2, "Saintis", "keep_lab.jpg", "Makmal (gambar hiasan)", WC("Tweenk", "CC BY 3.0")),
    PH(2, "Kerabat diraja", "keep_crown.jpg", "Mahkota (gambar hiasan)", WC("Dennis G. Jarvis", "CC BY-SA 2.0")),
    TT(2, "Tapi berada", "Berada dalam fail", "tidak bermakna bersalah.", 90),
    {"part": 2, "at": "Dalam siri ini", "card": "levels", "rows": [["DISABITKAN", "oleh mahkamah"], ["DITUDUH", "dakwaan, belum dibuktikan"], ["DISEBUT", "nama dalam fail, itu sahaja"]]},
    TT(3, "Soalan sebenar", "Bukan siapa kawan Epstein.", "", 80),
    T(3, "Soalannya", "Bagaimana dia dilindungi", "begitu lama?", "", "Bagaimana, akhirnya,", "dia dibongkar?"),
    TT(3, "Untuk menjawabnya", "Kembali ke permulaan.", "", 80),
    PH(3, "Untuk menjawabnya", "keep_chalkboard.jpg", "Papan hitam (gambar hiasan)", WC("thepatrick", "CC BY 2.0"), word="guru"),
]
E = json.load(open(EP + "episode.json"))
E["shots"] = [s for s in E["shots"] if s["part"] > 3] + I
# who's who: a highlight line, a link to someone known, and the legal status (three levels)
PEOPLE = {
    "Jeffrey Epstein": {"highlight": "Guru tanpa ijazah. Pengurus wang bilionair."},
    "Donald Barr": {"highlight": "Guru besar sekolah elit Manhattan",
                    "role": ["Sekolah Dalton, 1964 - 1974", "Bapa William Barr, Peguam Negara AS", "(1991 - 1993, 2019 - 2020)"]},
    "Alan \"Ace\" Greenberg": {"highlight": "Bos Wall Street yang juga ahli silap mata",
                    "role": ["Ketua eksekutif Bear Stearns, 1978 - 1993", "Juara bridge. Mentor Jimmy Cayne."]},
    "Jimmy Cayne": {"highlight": "Juara bridge yang menjadi bos Wall Street",
                    "role": ["Ketua eksekutif Bear Stearns, 1993 - 2008", "Memimpin bank itu hingga runtuh, 2008"]},
    "Steven Hoffenberg": {"highlight": "Dalang skim Ponzi Towers Financial",
                    "role": ["Pemilik akhbar New York Post, Jan - Mac 1993"], "tag": "Disabitkan: penipuan Towers Financial"},
    "Leslie Wexner": {"highlight": "Pemilik empayar pakaian dalam wanita, Victoria's Secret",
                    "role": ["Pengasas L Brands. Bilionair, Ohio."],
                    "tag": "Tidak pernah didakwa jenayah. Dinamakan dalam saman sivil mangsa (2026), dinafikan."},
    "Ahli perniagaan": {"highlight": "Perantara penghantaran kiswah"},
    "Seorang kenalan": {"highlight": "Rakan dalam penghantaran"},
}
for s in E["shots"]:
    if s.get("card") != "person": continue
    s.update(PEOPLE.get(s["name"], {}))
    if s["name"] == "Jeffrey Epstein": s["eye"] = "red"   # his trademark in every Fail Arkib video
for s in E["shots"]:
    if s.get("card") == "title" and s.get("text") == "BAB SATU": s["sub"] = "Asal usul"
E["title"] = "Fail Arkib: Asal Usul Jeffrey Epstein (Bab 1)"
E["youtube_title"] = "Fail Arkib: Asal Usul Jeffrey Epstein | Dari Guru Fizik ke Wall Street (Bab 1)"
json.dump(E, open(EP + "episode.json", "w"), ensure_ascii=False, indent=1)
print(len(E["shots"]), "shots")
