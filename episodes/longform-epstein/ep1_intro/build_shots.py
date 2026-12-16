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
S_REV = "The New York Times (Jul 2019); Forbes (2019)"
S_BOOK = "Buku alamat Epstein, didedahkan Gawker (Jan 2015)"
S_WARD = "The Daily Beast (Vicky Ward, Jul 2019), memetik satu sumber tanpa nama"
S_ACO25 = "Transkrip temu bual Acosta, Jawatankuasa Pengawasan Dewan AS (Sep 2025)"
S_OPR = "Laporan OPR Jabatan Kehakiman AS (Nov 2020), nota kaki hlm. 169"

I = [
    # 0: the shipment
    T(0, "Awal tahun", "AWAL 2017", src=S_RNS),
    PH(0, "Awal tahun", "keep_cargo.jpg", "Pesawat kargo British Airways (gambar hiasan)", WC("Piotr Pasula", "CC BY-SA 3.0"), word="kargo"),
    PH(0, "Awal tahun", "keep_jeddah.jpg", "Jeddah, Arab Saudi", WC("Nick-D", "CC BY-SA 4.0"), word="Arab"),
    PH(0, "Dalam dokumen", "keep_frame.jpg", "Bingkai gambar (gambar hiasan)", WC("Jeldris", "CC BY-SA 3.0"), fit="contain"),
    T(0, "Tiga keping", "Dokumen penghantaran:", "", "\"picture frames\"  x 3", src=S_RNS),
    TT(0, "Tapi yang ada", "Tapi bukan gambar.", "", 80),
    PH(0, "Ia kepingan", "keep_kaabah.jpg", "Kaabah, Masjidil Haram, Makkah", WC("omar_chatriwala", "CC BY 2.0"), src=S_NYT),
    PH(0, "Satu lagi", "keep_kiswah.jpg", "Kiswah, pintu Kaabah", WC("Abdullah Shakoor", "CC0")),
    PH(0, "Satu lagi", "keep_kiswah2.jpg", "Sulaman emas pada kiswah", WC("Abdullah Shakoor", "CC0"), word="hitam"),
    Q(0, "Dalam e-mel,", "\"...disentuh oleh sekurang-kurangnya 10 juta orang Islam.\"", "E-mel pengirim kepada pejabat Epstein, 2017", src=S_EMAIL),
    PH(0, "Dalam e-mel,", "keep_jemaah.jpg", "Jemaah di Masjidil Haram", WC("Al Jazeera English", "CC BY-SA 2.0"), word="Islam"),
    T(0, "Nilai dalam invois", "Nilai dalam invois:", "", "US$10,980", src=S_RNS),
    # 1: who sent it, where it went, who received it
    PE(1, "Yang uruskan", "Ahli perniagaan", ["Wanita, Emiriah Arab Bersatu", "Menguruskan penghantaran, 2017"], gender="f",
       highlight="Perantara penghantaran kiswah", tag="Tidak didakwa. Tidak dinamakan dalam siri ini.", src=S_MEE),
    PH(1, "Yang uruskan", "keep_dubai.jpg", "Dubai, Emiriah Arab Bersatu (gambar hiasan)", WC("Joi Ito", "CC BY 2.0"), word="Emiriah"),
    PE(1, "Yang uruskan", "Seorang kenalan", ["Arab Saudi"], highlight="Rakan dalam penghantaran", word="kenalan"),
    PH(1, "Kargo ni dihantar", "ISLAND", "Little Saint James, Kepulauan Virgin AS", "ISLAND_CREDIT", src=S_NYT),
    PH(1, "Atas pulau tu", "keep_mosque.jpg", "Bangunan di Little Saint James (gambar arkib FBI, 2019)", "Foto: FBI, domain awam, Wikimedia Commons"),
    T(1, "Tuan pulau tu panggil", "Epstein memanggilnya:", "", "\"masjid\""),
    Q(1, "Pembantunya pun", "\"We are receiving 3 pieces from the Kaaba.\"", "Pembantu Epstein kepada ejen kastam, 2017", src=S_NYT),
    TT(1, "Siapa tuan pulau", "Siapa tuan pulau ni?", "", 96),
    T(1, "Seorang pengurus wang", "Pengurus wang, New York.", "", "Kaya raya.", src=S_REV),
    PH(1, "Ada rumah agam", "keep_straus.jpg", "9 East 71st Street, Manhattan (gambar kini)", WC("Jim.henderson", "CC BY-SA 4.0"), src=S_REV),
    PH(1, "Ada rumah agam", "keep_ranch.jpg", "Tanah tinggi New Mexico (gambar hiasan)", "Foto: US National Park Service, domain awam, Wikimedia Commons", word="ladang", src=S_REV),
    PH(1, "Ada rumah agam", "keep_jet.jpg", "Jet peribadi (gambar hiasan)", WC("Highway-99", "CC BY-SA 4.0"), word="jet", src=S_REV),
    PH(1, "Buku telefonnya", "keep_rolodex.jpg", "Fail kad alamat (gambar hiasan)", WC("Asurnipal", "CC BY-SA 4.0"), src=S_BOOK),
    T(1, "Buku telefonnya", "Buku alamat:", "", "nama orang-orang berkuasa", word="nama", src=S_BOOK),
    PH(1, "Dan masa kain", "keep_gavel.jpg", "Mahkamah (gambar hiasan)", WC("Joe Gratz", "CC0"), src=S_PLEA),
    PH(1, "Pada dua ribu lapan", "keep_pbcourt.jpg", "Mahkamah Palm Beach County, Florida (gambar kini)", WC("Michael Rivera", "CC BY-SA 4.0"), src=S_PLEA),
    T(1, "Pada dua ribu lapan", "JUN 2008, FLORIDA", "", "Mengaku bersalah:", "mendapatkan budak bawah umur", "untuk pelacuran.", word="mengaku", src=S_PLEA),
    TT(1, "Namanya", "Namanya...", "", 110),
    PE(1, "Jeffrey Epstein", "Jeffrey Epstein", ["Ahli kewangan, New York", "1953 - 2019"], "Disabitkan, 2008 (Florida)",
       highlight="Guru tanpa ijazah. Pengurus wang bilionair.", eye="red", src=S_PLEA),
    # 2: the files, three levels
    T(2, "Pada Januari", "30 JANUARI 2026", src=S_DOJ),
    PH(2, "Pada Januari", "keep_doj.jpg", "Jabatan Kehakiman Amerika, Washington DC", WC("Gunnar Klack", "CC BY-SA 4.0"), word="Jabatan"),
    PH(2, "Pada Januari", "keep_boxes.jpg", "Kotak dokumen arkib (gambar hiasan)", WC("The National Archives UK", "CC BY 3.0"), word="berjuta"),
    PH(2, "Dalam fail tu ada", "keep_shelves.jpg", "Fail arkib (gambar hiasan)", WC("Smallison", "CC BY-SA 4.0")),
    PH(2, "Ahli politik", "keep_capitol.jpg", "Capitol, Washington DC (gambar hiasan)", WC("Diego Delso", "CC BY-SA 3.0")),
    PH(2, "Ahli politik", "keep_jet.jpg", "Jet peribadi (gambar hiasan)", WC("Highway-99", "CC BY-SA 4.0"), word="bilionair"),
    PH(2, "Ahli politik", "keep_lab.jpg", "Makmal (gambar hiasan)", WC("Tweenk", "CC BY 3.0"), word="saintis"),
    PH(2, "Ahli politik", "keep_crown.jpg", "Mahkota (gambar hiasan)", WC("Dennis G. Jarvis", "CC BY-SA 2.0"), word="kerabat"),
    TT(2, "Tapi ada nama", "Ada nama dalam fail", "tidak bermakna bersalah.", 90),
    {"part": 2, "at": "Jadi dalam siri", "card": "levels",
     "rows": [["DISABITKAN", "oleh mahkamah"], ["DITUDUH", "dakwaan, belum dibuktikan"], ["DISEBUT", "nama dalam fail, itu sahaja"]]},
    # 3: who was he? spy, predator, asset
    TT(3, "Jadi, siapa sebenarnya", "Siapakah sebenarnya Jeffrey Epstein?", "", 96),
    T(3, "Ada yang kata dia pemangsa", "PEMANGSA?"),
    T(3, "Ada yang kata dia pengintip", "PEMANGSA?", "PENGINTIP?"),
    T(3, "Ada juga yang", "PEMANGSA?", "PENGINTIP?", "ASET NEGARA?"),
    Q(3, "Dalam fail tu, seorang", "\"CHS became convinced Epstein was a co-opted Mossad Agent.\"", "Pemberi maklumat FBI, memo Okt 2020", src=S_FBI),
    T(3, "Tapi itu dakwaan", "DAKWAAN SATU SUMBER.", "", "Tidak pernah disahkan.", src=S_FBI),
    Q(3, "Bekas ketua", "\"Bukan ejen. Bukan operatif. Bukan apa-apa.\"", "Yossi Cohen, bekas ketua Mossad, Feb 2026", src=S_COHEN),
    dict(PH(3, "Di Poland", "POLAND", "Pejabat Perdana Menteri, Warsaw, Poland", "POLAND_CREDIT", src=S_PL), fit="contain"),
    T(3, "Di Poland", "3 Feb 2026:", "Poland tubuh pasukan khas.", "", "Kaitan dengan perisikan Rusia?", word="pasukan", src=S_PL),
    PH(3, "Kremlin tolak", "KREMLIN", "Kremlin, Moscow", "KREMLIN_CREDIT", src=S_KR),
    T(3, "Pendakwa raya yang", "Pejabat Peguam AS, Florida, 2007:", "perjanjian tanpa pendakwaan.", src=S_OPR),
    PE(3, "Pendakwa raya yang", "Alex Acosta", ["Peguam AS, Florida Selatan, 2007", "Setiausaha Buruh Trump, 2017-2019"],
       tag="Tidak pernah didakwa. Menafikan Epstein aset perisikan.", highlight="Pendakwa raya di sebalik perjanjian ringan", word="Acosta,", src=S_OPR),
    Q(3, "Pada dua ribu sembilan belas", "\"I was told Epstein 'belonged to intelligence' and to leave it alone.\"",
      "Didakwa diucapkan Acosta, menurut satu sumber tanpa nama", word="kononnya", src=S_WARD),
    TT(3, "Tapi cerita ni", "Satu sumber tanpa nama.", "Tidak pernah disahkan.", 90, src=S_WARD),
    Q(3, "Acosta sendiri", "Aset perisikan? \"The answer is no.\"", "Alex Acosta, kepada penyiasat DOJ (OPR, 2020)", src=S_OPR),
    T(3, "Di depan penyiasat", "Sep 2025, Jawatankuasa Pengawasan Dewan:", "tiada agensi perisikan pernah", "hubungi pejabatnya pasal Epstein.", src=S_ACO25),
    TT(3, "Yang mahkamah sahkan", "Disahkan mahkamah:", "pesalah seks (Florida, 2008)", 100, src=S_PLEA),
    PH(3, "Yang lain, kita", "keep_shelves.jpg", "Fail arkib (gambar hiasan)", WC("Smallison", "CC BY-SA 4.0"), src=S_DOJ),
    # 4: the real question
    TT(4, "Tapi siri ni", "Bukan untuk siapa dia bekerja.", "", 80),
    T(4, "Yang kita nak tahu", "Macam mana dia dilindungi", "begitu lama?", "", "Macam mana akhirnya", "dia terbongkar?"),
    TT(4, "Untuk faham", "Kembali ke permulaan.", "", 80),
    PH(4, "Dari seorang budak", "BROOKLYN", "Coney Island, Brooklyn (poskad, c. 1940)", "BROOKLYN_CREDIT"),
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
    if key in ("ISLAND", "POLAND", "KREMLIN", "BROOKLYN", "RANCH", "BOOK", "COURT"):
        if key not in C: continue
        s["photo"] = "photos/" + C[key]["file"]; s["credit"] = C[key]["credit"]
    keep.append(s)
E["shots"] = keep
json.dump(E, open(EP + "episode.json", "w"), ensure_ascii=False, indent=1)
print(len(E["shots"]), "shots")
