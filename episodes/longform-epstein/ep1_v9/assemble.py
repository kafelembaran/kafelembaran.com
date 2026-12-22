"""Ep1 v9: six raw takes -> 16 sections (acts + title cards), 0.7 s apart -> voice.wav + parts.json"""
import os,sys,json,wave,tempfile,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(H); sys.path.insert(0,H+"/../../../video")
import longform as L
JEDA=0.7; MAXP=0.95; SR=24000
def db(x,hop): n=len(x)//hop; return 20*np.log10(np.sqrt((x[:n*hop].reshape(n,hop)**2).mean(1))/32768+1e-9)
def wr(p,y):
    with wave.open(p,"wb") as o: o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes(np.clip(y,-32767,32767).astype(np.int16).tobytes())
def tidy(x):
    hop=SR//100; on=np.nonzero(db(x,hop)>-46)[0]; x=x[max(0,on[0]*hop-int(.10*SR)):(on[-1]+1)*hop+int(.22*SR)]
    q=db(x,hop)<-44; keep=np.ones(len(x),bool); i=0
    while i<len(q):
        j=i
        while j<len(q) and q[j]: j+=1
        if (j-i)/100>MAXP: c=int(((j-i)/100-MAXP)*SR); m=(i+j)//2*hop; keep[m-c//2:m-c//2+c]=False
        i=max(j,i+1)
    x=x[keep].copy(); f=int(.008*SR); e=int(.03*SR); x[:f]*=np.linspace(0,1,f); x[-e:]*=np.linspace(1,0,e); return x
segs=[];P=[]
for g in range(1,7):
    d=f"{R}/ep1_v9_{g}"; w=wave.open(d+"/voice_raw.wav"); assert w.getframerate()==SR
    x=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,w.getnchannels())[:,0].astype(np.float32)
    dd=db(x,240); lv=20*np.log10(np.sqrt(np.mean(10**(dd[dd>-45]/10)))); x*=10**((-20-lv)/20)
    secs=[s.strip() for s in open(d+"/tts_script.txt").read().split("--- paste below ---")[1].strip().split("\n\n") if s.strip()]
    T=tempfile.mkdtemp(); wr(T+"/voice.wav",x); json.dump({"jeda_s":0,"parts":[{"text":"\n".join(secs),"dur":len(x)/SR}]},open(T+"/parts.json","w"))
    W=L.pause_words(T); n=0; cut=[0.0]
    for s in secs[:-1]:
        n+=sum(len(z.split()) for z in L.sentences(s)); a,b=W[n-1],W[n]; cut.append((a[2]+b[1])/2)
        print(f"take {g}: ...{W[n-2][0]} {a[0]} |{b[1]-a[2]:.2f}s| {b[0]} {W[n+1][0]}  @{cut[-1]:.1f}")
    cut.append(len(x)/SR)
    for s,a,b in zip(secs,cut,cut[1:]): y=tidy(x[int(a*SR):int(b*SR)]); segs.append(y); P.append({"text":s,"dur":round(len(y)/SR,3)})
pk=max(np.abs(s).max() for s in segs); k=min(1,.95*32767/pk); out=[]
for i,s in enumerate(segs):
    m=int(round(P[i]["dur"]*SR)); s=np.pad(s,(0,max(0,m-len(s))))[:m]; out.append(s*k)
    if i<len(segs)-1: out.append(np.zeros(int(JEDA*SR)))
y=np.concatenate(out); wr(H+"/voice.wav",y); json.dump({"jeda_s":JEDA,"parts":P},open(H+"/parts.json","w"),ensure_ascii=False,indent=1)
print(len(P),"parts",round(len(y)/SR,1),"s")
