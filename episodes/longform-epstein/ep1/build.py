"""Fail Arkib Epstein, Episod 1 (full): intro shots (parts 0-6, from ep1_intro) + body shots (parts 7-19).
Every claim carries a source ("src", shown bottom-left). Board cards grow the connection chart."""
import json, os
EP = os.path.dirname(os.path.abspath(__file__)) + "/"
WC = lambda a, l: f"Foto: {a}, {l}, Wikimedia Commons"

def _x(d, src=None, word=None, **kw):
    if src: d["src"] = src
    if word: d["word"] = word
    d.update(kw); return d
def T(part, at, *lines, src=None, word=None): return _x({"part": part, "at": at, "card": "type", "lines": list(lines)}, src, word)
def TT(part, at, text, sub="", size=110, src=None, word=None): return _x({"part": part, "at": at, "card": "title", "text": text, "sub": sub, "size": size}, src, word)
def Q(part, at, text, who, src=None, word=None): return _x({"part": part, "at": at, "card": "quote", "text": text, "who": who}, src, word)
def PH(part, at, f, label, credit, src=None, word=None, **kw): return _x({"part": part, "at": at, "photo": "photos/" + f, "label": label, "credit": credit}, src, word, **kw)
def PE(part, at, name, role, highlight="", tag="", gender="m", eye=None, src=None, word=None):
    d = {"part": part, "at": at, "card": "person", "name": name, "role": role, "highlight": highlight, "tag": tag, "gender": gender,
         "menace": eye == "white"}
    if eye: d["eye"] = eye
    return _x(d, src, word)

# ---- connection board: nodes appear as the story reaches them
NODES = {
    "kiswah":  {"name": "Dua pengirim kiswah", "sub": "2017", "ang": 90, "status": "s"},
    "barr":    {"name": "Donald Barr", "sub": "Dalton, 1974?", "ang": 200, "status": "s", "edge": "dashed"},
    "green":   {"name": "Ace Greenberg", "sub": "Bear Stearns, 1976", "ang": 245, "status": "s"},
    "cayne":   {"name": "Jimmy Cayne", "sub": "Bear Stearns", "ang": 292, "status": "s"},
    "leese":   {"name": "Douglas Leese", "sub": "Mentor, 1980-an", "ang": 160, "status": "s"},
    "hoff":    {"name": "Steven Hoffenberg", "sub": "Towers, 1987 - disabitkan", "ang": 125, "status": "d"},
    "meister": {"name": "Robert Meister", "sub": "Memperkenalkan", "ang": 335, "status": "s", "edge": "dashed"},
    "levin":   {"name": "Harold Levin", "sub": "Memberi amaran", "ang": 15, "status": "s", "edge": "dashed"},
    "wexner":  {"name": "Leslie Wexner", "sub": "Victoria's Secret, 1986", "ang": 52, "status": "s"},
}
def BOARD(part, at, keys, new=(), word=None, edges=None, title="PAPAN SIASATAN"):
    nodes = []
    for k in keys:
        n = dict(NODES[k])
        if edges and k in edges: n.update(edges[k])
        nodes.append(n)
    return _x({"part": part, "at": at, "card": "board", "title": title, "nodes": nodes, "new": [NODES[k]["name"] for k in new]}, None, word)

# ---- sources
S_FWD = "The Forward (Jul 2019); Fox News (2019)"
S_LAF = "The Daily Beast (2019), memetik buku Filthy Rich"
S_COOP = "The Daily Beast (2019); laporan Lembaga Cooper Union (Dis 2013)"
S_NYU = "WSN, akhbar NYU (Mei 2026): surat & transkrip NYU dalam fail DOJ"
S_DAL = "NPR (Jul 2019); The Daily Beast (2019)"
S_BARR = "NPR (Jul 2019); The Daily Beast (2019), memetik akhbar sekolah Daltonian"
S_NYT25 = "The New York Times Magazine (16 Dis 2025)"
S_PSD = "New York Magazine (2002); Miami Herald (2019)"
S_FIRED = "Peter Branch kepada The New York Times (2019), dipetik NPR"
S_FORM = "WSN (Mei 2026), borang Bear Stearns 1976 dalam fail DOJ; The Daily Californian"
S_BEAR = "New York Magazine (2002); Business Insider (2025)"
S_EXIT = "Vanity Fair (2003); Bloomberg (2025)"
S_LOAN = "Bloomberg (2025), berdasarkan e-mel Epstein"
S_HOFF = "Washington Post (2019); Quartz (2019); NPR (2022)"
S_DROP = "Washington Post (2019)"
S_AFF = "Afidavit Hoffenberg, 2018 (fail DOJ, EFTA00796003)"
S_DENY = "Philadelphia Inquirer (2019); Quartz (2019)"
S_POA = "The New York Times (Jul 2019); Axios (Feb 2026)"
S_AGE = "Talking Points Memo (2019); Puck (Okt 2024)"
S_LET = "Surat Wexner kepada Yayasan Wexner (Ogos 2019)"
S_STOCK = "ABC News (2019), berdasarkan rekod SEC"
S_HOUSE = "Forbes (2025); Business Insider (2019)"
S_JET = "Bloomberg (2019)"
S_FEES = "Bloomberg (2019), akaun diperoleh The New York Times"
S_CALL = "Nota tulisan tangan DOJ, Ogos 2007 (fail DOJ); ABC News (Feb 2026)"
S_MEMO = "Memo pendakwa raya 2019 (fail DOJ), dipetik ABC News & CNN (Feb 2026)"
S_HOT = "The Hill; The Daily Beast (20 Feb 2026); video deposisi Jawatankuasa Pengawasan Dewan"
S_DEPO = "Kenyataan Wexner kepada Jawatankuasa Pengawasan Dewan, 18 Feb 2026"
S_PB = "The New York Times (2026); Polis Palm Beach"

B = [
    # 7 Sea Gate
    T(7, "Brooklyn, New York, tahun", "BROOKLYN, 1950-AN", src=S_FWD),
    PH(7, "Di hujung barat", "keep_seagate.jpg", "Coney Island dari udara; Sea Gate di hujung barat (gambar kini)", WC("Psychocadet", "CC BY-SA 3.0"), src=S_FWD),
    PH(7, "Situlah Jeffrey", "keep_coney.jpg", "Coney Island (poskad, c. 1940)", "Poskad c. 1940, koleksi Steve Shook, CC BY 2.0, Wikimedia Commons"),
    T(7, "Ayahnya kerja", "Bapa: penjaga taman,", "Jabatan Taman Bandar New York", "", "Ibu: pembantu sekolah", src=S_FWD),
    TT(7, "Tapi anak sulung", "Lain macam bila bab nombor.", "", 90),
    T(7, "Dia lompat", "Sekolah Tinggi Lafayette", "", "Lompat 2 kelas.", "Tamat 1969. Umur 16.", src=S_LAF),
    # 8 Cooper Union, NYU
    PH(8, "Lepas tu dia masuk", "keep_cooper.jpg", "Cooper Union, New York (ukiran lama, gambar arkib)", "Foto: Valentine's Manual, Pettit-Field, domain awam, Wikimedia Commons", src=S_COOP),
    T(8, "Empat puluh tahun", "Mark Epstein (adik)", "Pengerusi Lembaga Pemegang Amanah", "Cooper Union, 2009 - 2013", src=S_COOP),
    PH(8, "Kemudian dia ke", "keep_nyu.jpg", "Washington Square, Universiti New York (gambar kini)", WC("Yair-haklai", "CC BY-SA 4.0"), src=S_NYU),
    T(8, "Surat rasmi", "Surat NYU, Mac 1976:", "\"non-degree student, Department of Music\"", "", "Transkrip NYU:", "\"Mathematics\"", src=S_NYU),
    T(8, "Satu benda", "Tiada ijazah.", "", "1975: NYU menyaman Epstein", "- cek yuran tidak laku.", src=S_NYU),
    # 9 Dalton
    T(9, "Tahun sembilan belas tujuh", "MANHATTAN, 1974"),
    PH(9, "Di sekolah swasta", "keep_dalton.jpg", "Sekolah Dalton, East 89th Street, Manhattan (gambar kini)", "Foto: Jim.henderson, CC0, Wikimedia Commons", src=S_DAL),
    TT(9, "Cikgu ni", "Umur 21. Tanpa ijazah.", "", 90, src=S_DAL),
    PE(9, "Banyak laporan", "Donald Barr", ["Guru besar Dalton, 1964 - 1974", "Bapa William Barr, Peguam Negara AS", "(1991 - 1993, 2019 - 2020)"],
       highlight="Guru besar sekolah elit Manhattan", tag="Tidak pernah dituduh apa-apa berkaitan Epstein.", src=S_BARR),
    T(9, "Ikut rekod sekolah", "Kontrak Barr tamat:  30 Jun 1974", "Epstein mula bertugas: 1 Julai 1974", src=S_BARR),
    TT(9, "Ini yang kita", "Cerita paling kerap diulang...", "...belum tentu paling tepat.", 90),
    BOARD(9, "Cerita yang paling", ["kiswah", "barr"], new=["barr"]),
    # 10 the gallery, Greenberg
    PH(10, "Awal tahun", "keep_gallery.jpg", "Galeri seni, New York (gambar hiasan, 1933)", "Foto: Thomas Harlan Ellett, domain awam, Wikimedia Commons", src=S_NYT25),
    PE(10, "Ayah ni telefon", "Alan \"Ace\" Greenberg", ["Ketua eksekutif Bear Stearns, 1978 - 1993", "Juara bridge. Mengupah Jimmy Cayne, 1969."],
       highlight="Bos Wall Street yang juga ahli silap mata", src="The New York Times (Dis 2025); obituari NYT (Jul 2014)"),
    Q(10, "Dia kata, budak", "\"...wasting his time at Dalton.\"", "Bapa pelajar Dalton kepada Greenberg, 1976", src=S_NYT25),
    T(10, "Greenberg memang", "P.S.D.", "", "Poor. Smart.", "Desperate to be rich.", src=S_PSD),
    T(10, "Tahun yang sama", "Jun 1976: Dalton memberhentikan Epstein.", "", "\"...didn't come up to snuff.\"", src=S_FIRED),
    PH(10, "Jadi dia pun", "keep_water55.jpg", "55 Water Street, pejabat Bear Stearns pada 1976 (gambar kini)", WC("Kidfly182", "CC BY-SA 4.0"), src=S_NYT25),
    # 11 the job form
    PH(11, "Masa isi borang", "keep_pen.jpg", "Borang dan dokumen (gambar hiasan)", WC("Blogtrepreneur", "CC BY 2.0"), src=S_FORM),
    T(11, "Dia kata dia ada", "Ijazah sarjana, NYU ........ TIDAK BENAR", src=S_FORM),
    T(11, "Dia kata dia pernah", "Ijazah sarjana, NYU ........ TIDAK BENAR", "Pensyarah, UC Berkeley ..... TIDAK BENAR", src=S_FORM),
    T(11, "Dia kata dia tak", "Ijazah sarjana, NYU ........ TIDAK BENAR", "Pensyarah, UC Berkeley ..... TIDAK BENAR", "Tiada saman ............... NYU sedang menyaman", src=S_FORM),
    TT(11, "Tapi mereka maafkan", "Mereka maafkan dia.", "", 100, src=S_NYT25),
    TT(11, "Dan ini bukan", "Kali pertama dia dimaafkan.", "1976", 90),
    # 12 Bear Stearns years and exit
    PH(12, "Di Bear Stearns", "keep_amex.jpg", "Bursa Saham Amerika, 86 Trinity Place (gambar kini)", "Foto: Noroton, domain awam, Wikimedia Commons", src=S_BEAR),
    PH(12, "Lepas tu dia dipindahkan", "keep_nyse.jpg", "Lantai dagangan (gambar hiasan)", "Foto: Carol M. Highsmith, Library of Congress, domain awam", src=S_BEAR),
    T(12, "Pada sembilan belas lapan puluh", "1980: rakan kongsi terhad, Bear Stearns", "", "Umur 27. Tanpa ijazah.", src="Business Insider (2025); Fortune (2019)"),
    TT(12, "Tapi tak lama", "Kemudian, dia keluar.", "", 90),
    PH(12, "Sebelas Mac", "keep_seagram.jpg", "Bangunan Seagram, New York (gambar kini)", WC("Epicgenius", "CC BY-SA 4.0"), src=S_EXIT),
    PH(12, "Suruhanjaya Sekuriti", "keep_sec.jpg", "Ibu pejabat SEC, Washington DC (gambar kini)", WC("David (dbking)", "CC BY 2.0")),
    T(12, "Keesokan harinya", "12 MAC 1981", "Epstein meletak jawatan.", src=S_EXIT),
    T(12, "Bloomberg melaporkan", "Pinjaman kepada seorang kawan:", "US$15,000", "untuk membeli saham.", src=S_LOAN),
    PE(12, "Jimmy Cayne", "Jimmy Cayne", ["Ketua eksekutif Bear Stearns, 1993 - 2008", "Pemain bridge bertaraf juara"],
       highlight="Juara bridge yang menjadi bos Wall Street", src="Vanity Fair (2003)"),
    Q(12, "Tapi macam yang", "\"...a cloud hanging over him.\"", "Bloomberg, 2025", src=S_LOAN),
    BOARD(12, "Tapi macam yang", ["kiswah", "barr", "green", "cayne"], new=["green", "cayne"], word="awan"),
    # 13 the missing years
    T(13, "Ogos sembilan belas lapan puluh satu, Epstein", "OGOS 1981", "Intercontinental Assets Group", src=S_NYT25),
    TT(13, "Dia gelar diri", "\"Pemburu harta\"", "bounty hunter", 110, src=S_NYT25),
    PH(13, "New York Times kata", "keep_cayman.jpg", "George Town, Kepulauan Cayman (gambar hiasan)", WC("Roger Wollstadt", "CC BY-SA 2.0"), src=S_NYT25),
    PE(13, "Masa ni juga", "Douglas Leese", ["Kontraktor pertahanan Britain", "Mentor Epstein, awal 1980-an"],
       highlight="Mentor yang kemudian memecatnya", word="Leese", src=S_NYT25),
    PH(13, "Ada juga seorang pelabur", "keep_oil.jpg", "Pam minyak (gambar hiasan)", WC("Rjcastillo", "CC BY-SA 3.0"), word="minyak", src=S_NYT25),
    T(13, "Pelabur tu saman", "Pelaburan: US$450,000", "Pulangan: hampir tiada", "Keputusan: Epstein menang (isu teknikal)", src=S_NYT25),
    # 14 Hoffenberg
    PE(14, "Sembilan belas lapan puluh tujuh, Leese", "Steven Hoffenberg", ["Ketua Towers Financial", "Mengendalikan New York Post seketika, 1993"],
       highlight="Dalang skim Ponzi Towers Financial", tag="DISABITKAN: penipuan sekuriti (1997)", eye="white", src=S_HOFF),
    PH(14, "Hoffenberg ambil", "keep_villard.jpg", "Villard Houses, Manhattan: pejabat Towers Financial (gambar kini)", WC("Beyond My Ken", "CC BY-SA 4.0"), src=S_HOFF),
    T(14, "Hoffenberg ambil", "Perunding: US$25,000 sebulan", word="bayaran", src=S_HOFF),
    PH(14, "Enam tahun kemudian", "keep_cert.jpg", "Sijil pelaburan lama (gambar hiasan)", WC("Robertversteeg", "CC BY-SA 4.0"), src=S_HOFF),
    T(14, "Lebih empat ratus", "1993: Towers Financial runtuh", "> US$450 juta wang pelabur lenyap", src=S_HOFF),
    T(14, "Hoffenberg mengaku bersalah", "1997: Hoffenberg dipenjara 20 tahun.", src=S_HOFF),
    PH(14, "Epstein pula?", "keep_court.jpg", "Mahkamah persekutuan, Manhattan (gambar hiasan)", WC("Ken Lund", "CC BY-SA 2.0"), src=S_DROP),
    T(14, "Washington Post melaporkan", "Awal 1994: nama Epstein digugurkan", "daripada kes kerajaan.", "", "Tidak pernah didakwa.", src=S_DROP),
    Q(14, "Bertahun-tahun kemudian", "\"Epstein assisted in preparing and drafting the... offering memoranda...\"", "Afidavit Hoffenberg, 2018 - DAKWAAN", src=S_AFF),
    T(14, "Peguam Epstein nafikan", "Peguam Epstein: tidak benar.", "Saman ditarik balik, 2018.", "Tidak pernah diuji di mahkamah.", src=S_DENY),
    BOARD(14, "Saman tu ditarik", ["kiswah", "barr", "green", "cayne", "leese", "hoff"], new=["leese", "hoff"]),
    # 15 Wexner
    PH(15, "Sekitar pertengahan", "keep_palmbeach.jpg", "Palm Beach, Florida (gambar arkib)", "Foto: Library of Congress, domain awam", src=S_NYT25),
    PE(15, "Sekitar pertengahan", "Robert Meister", ["Eksekutif insurans", "Kawan Leslie Wexner"], highlight="Lelaki di kerusi sebelah", word="Meister", src=S_NYT25),
    PE(15, "Meister ada seorang", "Leslie Wexner", ["Pengasas The Limited / L Brands", "Bilionair, Ohio"],
       highlight="Pemilik empayar pakaian dalam wanita, Victoria's Secret", tag="Tidak pernah didakwa jenayah. Menafikan mengetahui jenayah Epstein.",
       src=S_NYT25),
    PH(15, "Bilionair, tuan punya", "keep_vs.jpg", "Kedai Victoria's Secret (gambar hiasan)", WC("FASTILY", "CC BY-SA 3.0")),
    PH(15, "Meister kenalkan", "keep_columbus.jpg", "Columbus, Ohio: pangkalan empayar Wexner (gambar kini)", WC("GabboT", "CC BY-SA 2.0")),
    PE(15, "Penasihat kewangan", "Harold Levin", ["Penasihat kewangan Wexner, 1980-an"], highlight="Lelaki yang memberi amaran pertama", src=S_NYT25),
    Q(15, "Kata dia, ada", "\"I smell a rat... I don't trust him.\"", "Harold Levin kepada Wexner", src=S_NYT25),
    TT(15, "Tapi Wexner tak", "Amaran pertama.", "Diabaikan.", 110, src=S_NYT25),
    T(15, "Beberapa penasihat lain", "Amaran demi amaran.", "", "Seorang ahli lembaga pengarah", "mengupah penyiasat persendirian.", src=S_NYT25),
    BOARD(15, "Wexner tetap pilih", ["kiswah", "barr", "green", "cayne", "leese", "hoff", "meister", "levin", "wexner"], new=["meister", "levin", "wexner"]),
    # 16 the power of attorney
    T(16, "Julai sembilan belas", "JULAI 1991", src=S_POA),
    PH(16, "Bahagian ni penting", "keep_pen.jpg", "Dokumen undang-undang (gambar hiasan)", WC("Blogtrepreneur", "CC BY 2.0"), src=S_POA),
    T(16, "Wexner tandatangan", "SURAT KUASA WAKIL", "3 muka surat", word="tiga", src=S_POA),
    TT(16, "Apa benda surat", "Apa itu surat kuasa wakil?", "", 90),
    T(16, "Dia tandatangan, kira", "Tandatangan dia", "= tandatangan anda."),
    PH(16, "Di Malaysia", "keep_kampung.jpg", "Rumah kampung dan sawah (gambar hiasan)", WC("CEphoto, Uwe Aranas", "CC BY-SA 3.0")),
    T(16, "Satu urusan", "1 urusan.", "1 tanah."),
    PH(16, "Sekarang cuba ingat", "keep_kiswah.jpg", "Kiswah, pintu Kaabah", "Foto: Abdullah Shakoor, CC0, Wikimedia Commons"),
    PH(16, "Bayangkan ada orang", "keep_cargo.jpg", "Pesawat kargo (gambar hiasan)", WC("Piotr Pasula", "CC BY-SA 3.0")),
    T(16, "Invois kiswah tu", "Invois kiswah ....... US$10,980", "", "Kuasa Wexner ........ TANPA HAD", src="Religion News Service (Feb 2026); The New York Times (Jul 2019)"),
    Q(16, "Dokumen tu bagi", "\"...full power and authority to do and perform every act necessary...\"", "Surat kuasa wakil Wexner, Julai 1991", src=S_POA),
    T(16, "Dia boleh tandatangan", "Menandatangani cek.", "Mengupah pekerja.", "Meminjam wang.", "Membeli & menjual harta.", src=S_POA),
    Q(16, "Maksudnya, saya", "\"Essentially what this means is, I can sign your name to anything.\"", "Pakar harta pusaka, kepada The New York Times", src="The New York Times (Jul 2019)"),
    T(16, "Masa tu Wexner baru", "Wexner: 53 tahun. Sihat.", src=S_AGE),
    T(16, "Kuasa macam ni", "Biasanya diberi kepada:", "keluarga, atau peguam.", src="Puck (Okt 2024)"),
    Q(16, "Tapi kemudian, Wexner", "\"...as is common in that context.\"", "Surat Wexner, Ogos 2019", src=S_LET),
    BOARD(16, "Tujuh belas tahun", ["kiswah", "barr", "green", "cayne", "leese", "hoff", "meister", "levin", "wexner"], new=["wexner"],
          edges={"wexner": {"edge": "power", "edge_label": "Kuasa wakil, 1991"}}),
    # 17 what moved
    T(17, "Kuasa tu kekal", "1991 - 2007", "16 tahun.", src=S_POA),
    PH(17, "Sepanjang tempoh tu", "keep_nyse.jpg", "Lantai dagangan (gambar hiasan)", "Foto: Carol M. Highsmith, Library of Congress, domain awam"),
    T(17, "Sepanjang tempoh tu", "Saham amanah keluarga Wexner dijual:", "> US$1.3 bilion", word="satu", src=S_STOCK),
    PH(17, "Ada sebuah rumah", "keep_straus.jpg", "9 East 71st Street, Manhattan (gambar kini)", WC("Jim.henderson", "CC BY-SA 4.0"), src=S_HOUSE),
    T(17, "Pada dua ribu sebelas, rumah", "1989: Wexner membeli, US$13.2 juta", "2011: dipindah kepada syarikat Epstein", "Harga: US$0", src=S_HOUSE),
    PH(17, "Ada sebuah Boeing", "keep_b727.jpg", "Boeing 727 peribadi (gambar hiasan)", WC("Kev Cook", "CC BY 4.0"), src=S_JET),
    PH(17, "Dan sebuah estet", "keep_newalbany.jpg", "New Albany, Ohio (gambar hiasan)", WC("Lisa Hinson", "CC BY-SA 4.0")),
    T(17, "Ikut kiraan", "Rumah agam + jet + estet:", "~ US$100 juta", src=S_POA),
    T(17, "Dari dua ribu tiga", "2003 - 2006:", "Yuran kepada syarikat Epstein: US$208 juta", src=S_FEES),
    # 18 2007
    T(18, "Ogos dua ribu tujuh", "OGOS 2007", src=S_CALL),
    PH(18, "Masa Epstein tengah", "keep_doj.jpg", "Jabatan Kehakiman Amerika, Washington DC", WC("Gunnar Klack", "CC BY-SA 4.0")),
    Q(18, "Ikut nota", "\"...very advanced in age and has no interaction with his 'money manager'.\"", "Peguam Wexner, menurut nota DOJ, Ogos 2007", src=S_CALL),
    T(18, "Padahal masa tu", "Wexner: 69 tahun.", "Masih mengetuai syarikatnya.", src=S_CALL),
    T(18, "Beberapa bulan kemudian", "Didakwa diseleweng:", "\"several hundred million dollars\"", src=S_MEMO),
    T(18, "Mereka tarik balik", "Kuasa wakil ...... DIBATALKAN", "Laporan polis .... TIADA", "Penyelesaian ..... SECARA SENYAP", src=S_MEMO),
    BOARD(18, "Sebaliknya, peguam mereka", ["kiswah", "barr", "green", "cayne", "leese", "hoff", "meister", "levin", "wexner"], new=["wexner"],
          edges={"wexner": {"edge": "cut", "edge_label": "Dibatalkan, 2007"}}),
    T(18, "Menjelang Januari", "Jan 2008:", "US$100 juta dipulangkan.", src=S_MEMO),
    PH(18, "Pada dua ribu dua puluh enam, depan", "keep_capitol.jpg", "Kongres Amerika (gambar hiasan)", WC("Diego Delso", "CC BY-SA 3.0"), src=S_DEPO),
    Q(18, "Pada dua ribu dua puluh enam, depan", "\"...duped by a world-class con man.\"", "Leslie Wexner, 18 Feb 2026", word="ditipu", src=S_DEPO),
    T(18, "Dalam deposisi hampir", "18 Feb 2026:", "deposisi hampir 5 jam.", src=S_HOT),
    PE(18, "Peguamnya, Michael", "Michael Levy", ["Peguam Leslie Wexner"], highlight="Bisikan yang tertangkap mikrofon", word="Michael", src=S_HOT),
    Q(18, "Peguamnya, Michael", "\"I will f--- kill you if you answer another question with more than five words.\"",
      "Michael Levy kepada Wexner, dalam nada gurau", word="saya", src=S_HOT),
    TT(18, "Dua-dua ketawa", "Dua-dua ketawa.", "Wexner: \"OK.\"", 90, src=S_HOT),
    # 19 ending
    TT(19, "Jadi, siapa Jeffrey", "Siapakah Jeffrey Epstein?", "", 100),
    TT(19, "Yang kita jumpa", "Seorang lelaki yang menipu...", "...dan terus dimaafkan.", 90),
    T(19, "Bear Stearns maafkan", "1976   Bear Stearns memaafkan borang palsu."),
    T(19, "Pelabur minyak", "1976   Bear Stearns memaafkan borang palsu.", "1980an Pelabur minyak kalah atas isu teknikal."),
    T(19, "Nama dia digugurkan", "1976   Bear Stearns memaafkan borang palsu.", "1980an Pelabur minyak kalah atas isu teknikal.", "1994   Nama digugurkan daripada kes Towers."),
    T(19, "Wexner dapat amaran", "1976   Bear Stearns memaafkan borang palsu.", "1980an Pelabur minyak kalah atas isu teknikal.", "1994   Nama digugurkan daripada kes Towers.", "2007   Wexner tidak membuat laporan polis."),
    BOARD(19, "Setiap kali", ["kiswah", "barr", "green", "cayne", "leese", "hoff", "meister", "levin", "wexner"],
          edges={"wexner": {"edge": "cut", "edge_label": "Kuasa wakil 1991 - 2007"}}, title="PAPAN SIASATAN: EPISOD 1"),
    PH(19, "Sampailah dua ribu lima", "keep_pbaerial.jpg", "Palm Beach, Florida (gambar arkib)", "Foto: Library of Congress, domain awam", src=S_PB),
    TT(19, "Dan kali ni", "Kali ni, mereka tak nak diam.", "Episod 2: Palm Beach", 90),
]

I = json.load(open(EP + "../ep1_intro/episode.json"))
E = {"slug": "fail-arkib-epstein-episod-1", "title": "Siapakah Jeffrey Epstein? Pemangsa, Pengintip atau Aset Negara? | Fail Arkib Ep. 1",
     "youtube_title": "Siapakah Jeffrey Epstein? Pemangsa, Pengintip atau Aset Negara? | Fail Arkib Ep. 1",
     "shots": I["shots"] + B, "sources": {},
     "end": {"card": "title", "text": "Seterusnya", "sub": "Episod 2: Palm Beach", "size": 110}}
E["year_ticks"] = [1953, 1969, 1974, 1976, 1981, 1987, 1991, 2005, 2008, 2017, 2026]
Y = lambda part, at, year, word=None: dict(part=part, at=at, year=year, **({"word": word} if word else {}))
E["years"] = [
    Y(0, "Awal tahun", 2017),
    Y(1, "Dan masa kain", 2008, word="disabitkan"),
    Y(2, "Macam mana", 2026),
    Y(3, "Dalam fail tu, seorang", 2020),
    Y(3, "Bekas ketua", 2026),
    Y(3, "Ada satu lagi cerita", 2007),
    Y(3, "Pada dua ribu sembilan belas", 2019),
    Y(3, "Di depan penyiasat", 2025),
    Y(3, "Yang mahkamah sahkan", 2008),
    Y(4, "Untuk faham", 1953),
    Y(5, "FAIL ARKIB", None),
    Y(7, "Brooklyn, New York", 1953),
    Y(7, "Dia lompat", 1969),
    Y(8, "Kemudian dia ke", 1971),
    Y(8, "Satu benda", 1975, word="Pada"),
    Y(9, "Tahun sembilan belas tujuh", 1974),
    Y(10, "Awal tahun sembilan belas", 1976),
    Y(12, "Pada sembilan belas lapan puluh, dia", 1980),
    Y(12, "Sebelas Mac", 1981),
    Y(14, "Sembilan belas lapan puluh tujuh", 1987),
    Y(14, "Enam tahun kemudian", 1993),
    Y(14, "Washington Post melaporkan", 1994),
    Y(14, "Bertahun-tahun kemudian", 2018),
    Y(15, "Sekitar pertengahan", 1986),
    Y(16, "Julai sembilan belas", 1991),
    Y(17, "Ada sebuah rumah", 1989),
    Y(17, "Pada dua ribu sebelas, rumah", 2011),
    Y(17, "Ada sebuah Boeing", 1991),
    Y(17, "Dari dua ribu tiga", 2003),
    Y(18, "Ogos dua ribu tujuh", 2007),
    Y(18, "Menjelang Januari", 2008),
    Y(18, "Pada dua ribu dua puluh enam, depan", 2026),
    Y(19, "Jadi, siapa Jeffrey", None),
    Y(19, "Sampailah dua ribu lima", 2005),
]
json.dump(E, open(EP + "episode.json", "w"), ensure_ascii=False, indent=1)
print(len(E["shots"]), "shots")
