"""Ep1 v9 shot list: v8 shots re-tied to the restructured script (16 parts) + fallout + bridge shots."""
import json,os,sys
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+"/../../../video"); import longform as L
P=json.load(open(H+"/parts.json"))["parts"]; old=json.load(open(H+"/../ep1/episode.json"))
S=[L.sentences(p["text"]) for p in P]
M={0:[0],1:[0],2:[1],3:[2],4:[2],5:[3],6:[4],7:[5],8:[5],9:[6],10:[7],11:[7],12:[8],13:[9],14:[10],15:[11],16:[12,11],17:[13],18:[14],19:[15]}
R={(1,"Kargo ni dihantar"):"Destinasinya",(1,"Pembantunya pun"):"Pembantunya tulis",(1,"Ada rumah agam"):"Rumah agam di Manhattan",(2,"Pada Januari"):"Berjuta-juta muka",
(2,"Tapi ada nama"):"Ada nama dalam fail",(2,"Jadi dalam siri"):"Kita asingkan",(3,"Pendakwa raya yang"):"Alex Acosta, pendakwa",(3,"Ada satu lagi cerita"):"Alex Acosta, pendakwa",
(4,"Tapi siri ni"):"Jadi siri ni",(4,"Yang kita nak tahu"):"Macam mana orang",(4,"Untuk faham"):"Untuk jawab tu",(8,"Satu benda"):"Yang pasti",(9,"Tahun sembilan belas tujuh"):"Manhattan, sembilan",
(9,"Cikgu ni"):"Cikgu yang tak ada",(9,"Ini yang kita"):"Dalam kisah Epstein",(9,"Cerita yang paling"):"Ingat ni",(10,"Awal tahun"):"Awal sembilan belas",(10,"Awal tahun sembilan belas"):"Awal sembilan belas",
(10,"Dia kata, budak"):"Kata dia, budak",(10,"Jadi dia pun"):"Jadi, seorang cikgu",(11,"Dan ini bukan"):"Ini bukan kali",(12,"Sebelas Mac"):"Syarikat Seagram",(15,"Tapi Wexner tak"):"Wexner tak dengar",
(16,"Julai sembilan belas"):"Dan pada Julai",(16,"Sekarang cuba ingat"):"Sekarang, ingat balik",(16,"Dokumen tu bagi"):"Ia bagi Epstein",(16,"Dia boleh tandatangan"):"Tandatangan cek",
(17,"Kuasa tu kekal"):"Dan kuasa tu",(17,"Ada sebuah rumah"):"Ingat rumah agam",(18,"Pada dua ribu dua puluh enam, depan"):"Hampir dua puluh tahun",(2,"Macam mana"):"Kita tahu"}
DROP={(3,"Yang lain, kita"),(12,"Tapi tak lama"),(1,"Namanya")}
def tie(s):
    k=(s["part"],s["at"])
    if k in DROP: return None
    at=R.get(k,s["at"])
    if s.get("word")=="ditipu": at="Dia kata dia ditipu"
    for n in M[s["part"]]:
        if any(x.startswith(at) for x in S[n]): return dict(s,part=n,at=at)
    sys.exit(f"no anchor {k} -> {at}")
shots=[]
for s in old["shots"]:
    t=tie(s)
    if not t: continue
    if s["at"]=="Pada Januari":
        if s.get("word")=="berjuta": t.pop("word")
        elif not s.get("word"): t["word"]="Januari"
    if s["at"]=="Pendakwa raya yang":
        if s.get("card")=="person": t.pop("word",None)
        else: t["word"]="perjanjian"
    if t.get("name")=="Leslie Wexner": t["tag"]="Tidak pernah didakwa. Menafikan tahu."
    if t["at"]=="Ada nama dalam fail": t["src"]="Jabatan Kehakiman AS, 30 Jan 2026 (Epstein Files Transparency Act)"
    shots.append(t)
def X(d,src,word):
    if src:d["src"]=src
    if word:d["word"]=word
    shots.append(d)
def T(p,at,*l,src=None,word=None): X({"part":p,"at":at,"card":"type","lines":list(l)},src,word)
def TT(p,at,t,sub="",size=100,src=None,word=None): X({"part":p,"at":at,"card":"title","text":t,"sub":sub,"size":size},src,word)
def PE(p,at,n,role,hl,tag,src=None,word=None): X({"part":p,"at":at,"card":"person","name":n,"role":role,"highlight":hl,"tag":tag,"gender":"m","menace":False},src,word)
def PH(p,at,f,word=None,src=None):
    o=next(s for s in old["shots"] if s.get("photo","").endswith(f)); X({"part":p,"at":at,"photo":o["photo"],"label":o["label"],"credit":o["credit"]},src,word)
A="Al Jazeera (24 Feb 2026); NBC News (Feb 2026); ABC News Australia (22 Dis 2026)"; MD="Al Jazeera (24 Feb 2026); LBC (Ogos 2026)"
SU="NBC News; CNBC (Feb 2026)"; MA="Thomas Massie, Dewan Perwakilan AS, dipetik Rolling Stone (24 Feb 2026)"; LU="E-mel dalam fail DOJ; Bloomberg (31 Jan 2026); The Irish Times (10 Feb 2026)"
PH(1,"Kita tahu","keep_shelves.jpg")
TT(1,"Dan bila fail tu","Kesannya besar...","...tapi kebanyakannya di luar Amerika.",110,src="NPR (14 Feb 2026); Al Jazeera (24 Feb 2026)")
PE(1,"Di Britain, bekas","Bekas Putera Andrew",["Andrew Mountbatten-Windsor","Ditangkap 19 Feb 2026"],"Dilucutkan gelaran diraja","Belum didakwa. Menafikan salah laku.",src=A)
PE(1,"Beberapa hari kemudian, giliran","Peter Mandelson",["Bekas duta Britain ke Amerika","Ditangkap 23 Feb 2026"],"Dipecat sebagai duta","Belum didakwa. Menafikan salah laku.",src=MD)
PE(1,"Di Norway","Thorbjørn Jagland",["Bekas Perdana Menteri Norway"],"Didakwa: rasuah berat","Menafikan tuduhan.",src="AP, dipetik NBC News (Feb 2026)")
PE(1,"Di Perancis","Jack Lang",["Bekas Menteri Kebudayaan Perancis"],"Disiasat. Letak jawatan.","Kata tuduhan tak berasas.",src="NBC News (Feb 2026)")
PE(1,"Bekas presiden Universiti","Larry Summers",["Bekas presiden Universiti Harvard"],"Berundur daripada mengajar","Tidak didakwa. Menafikan salah laku.",src=SU)
T(1,"Pengerusi Hyatt","HYATT ........... pengerusi berundur","DP WORLD ........ pengerusi diganti","GOLDMAN SACHS ... ketua guaman letak jawatan",src=SU)
TT(1,"Ahli Kongres Thomas","24+","letak jawatan di seluruh dunia (kiraan Thomas Massie)",170,src=MA)
PE(1,"Di Amerika, nama","Howard Lutnick",["Setiausaha Perdagangan Amerika"],"Dakwa putus hubungan sejak 2005","Tidak pernah dituduh buat salah.",src=LU)
PH(1,"Tapi e-mel dalam","keep_island.jpg",src=LU)
T(1,"Lutnick akui","DISEMBER 2012","Makan tengah hari bersama keluarga,","Little Saint James.","","Lutnick mengakui lawatan itu.",src=LU)
TT(1,"Tapi kata Massie","0","ditangkap di Amerika, kata Massie",220,src=MA,word="belum")
T(2,"Pemangsa.","PEMANGSA?","PENGINTIP?","ASET NEGARA?")
PH(5,"Tapi masa saman","keep_dalton.jpg")
TT(7,"Simpan ayat","Simpan ayat ni.","",100)
T(8,"Kemudian, sebelas","11 MAC 1981")
T(9,"Awan hitam","Mac 1981:  keluar dari Bear Stearns","Ogos 1981: buka syarikat sendiri")
T(9,"Dipecat atas","Leese ......... DIPECAT","Pelabur ....... DISAMAN","Epstein ....... TERUS NAIK")
PH(10,"Leese juga","keep_villard.jpg")
TT(10,"Sekali lagi","Sekali lagi, terlepas.","",100)
TT(10,"Dan masa Towers","Pelanggan yang jauh lebih besar.","",90)
PH(10,"Pelanggan yang bermula","keep_jet.jpg")
PH(13,"Sebahagian daripada","keep_straus.jpg")
TT(13,"Sebahagian daripada","Amaran yang tak didengar.","",90,word="bilionair")
TT(14,"Kita lompat","2007","Saat kuasa itu ditarik balik.",170)
TT(14,"Tiada laporan","Tiada laporan polis.","",100)
T(6,"Ayah kepada William","William Barr (anak)","Peguam Negara Amerika:","1991 - 1993","2019 - 2020",src="NPR (Jul 2019); The Daily Beast (2019)")
TT(6,"Kebetulan yang","Kebetulan?","",110)
PH(7,"Kat situ","keep_dalton.jpg",word="Dalton")
PH(8,"Itu mungkin","keep_sec.jpg")
T(9,"Dia kesan duit","Duit keluarga Sepanyol,","dikesan di Kepulauan Cayman.")
T(9,"Tapi akhirnya Leese","Leese memecat Epstein.","","Dituduh guna kad syarikat untuk","tiket kapal terbang dan hotel mewah.",src="The New York Times Magazine (16 Dis 2025)")
TT(12,"Di sisi undang","Andalah yang buat semua tu.","",90)
Y=lambda p,at,y,word=None:dict(part=p,at=at,year=y,**({"word":word} if word else {}))
yrs=[]
for y in old["years"]:
    if (y["part"],y["at"]) in {(8,"Satu benda"),(12,"Sebelas Mac"),(17,"Ada sebuah rumah")}: continue
    yrs.append(tie(y))
yrs+=[Y(1,"Dia pernah kata",2005),Y(1,"Tapi e-mel dalam",2012),Y(1,"Tapi kata Massie",2026),Y(5,"Pada sembilan belas tujuh puluh lima",1975),Y(8,"Kemudian, sebelas",1981),
 Y(9,"Ogos sembilan belas",1981),Y(13,"Wexner beli rumah",1989),Y(14,"Kita lompat",2007)]
E=dict(old,shots=shots,years=yrs,slug="fail-arkib-epstein-episod-1-v9")
json.dump(E,open(H+"/episode.json","w"),ensure_ascii=False,indent=1)
rows,vend=L.timeline(H); W=json.load(open(H+"/words.json")); ts=[]
for s in shots+yrs:
    r=next((r for r in rows if r["part"]==s["part"] and r["text"].startswith(s["at"])),None)
    if not r: print("MISSING",s["part"],s["at"]); continue
    t=r["t0"]
    if s.get("word"):
        k=L.norm(s["word"]).replace(" ",""); h=[w for w in W if r["t0"]-.2<=w[1]<r["t1"]+.6 and L.norm(w[0]).replace(" ","").startswith(k)]
        if not h: print("NOWORD",s["at"],s["word"]); continue
        t=h[0][1]
    if "year" not in s: ts.append((t,s["part"],s["at"],s.get("word"),s.get("name") or s.get("text") or s.get("label") or s.get("lines") or s["card"]))
ts.sort(key=lambda x:x[0]); print(len(ts),"shots, voice ends",round(vend,1))
for a,b in zip(ts,ts[1:]+[(vend,)]):
    d=b[0]-a[0]
    if d<1.4 or d>10: print("LONG " if d>10 else "SHORT",round(d,1),"at",round(a[0],1),a[1:4],str(a[4])[:60])
