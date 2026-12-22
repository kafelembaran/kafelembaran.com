# cuts approved Ep.1 narration into the snippet; writes voice.wav + timing.json
import json,wave,numpy as np,re
W=json.load(open('../ep1_v9/words.json')); w=wave.open('../ep1_v9/voice.wav'); sr=w.getframerate(); ch=w.getnchannels()
x=np.frombuffer(w.readframes(int(sr*100)),np.int16).reshape(-1,ch).mean(1)
def find(a,t0):
    return next(i for i,q in enumerate(W) if q[1]>=t0-.05 and re.sub(r'\W','',q[0].lower())==a)
SEG=[('awal',0,'syarikat',.35),('dalam',6,'kaabah',.55),('destinasinya',42,'caribbean',.35),('atas',46,'masjid',.6),('siapa',59,'ni',.75),('namanya',84,'epstein',0)]
out=[np.zeros(int(.5*sr))];T=.5;words=[];segs=[]
for a,t0,b,gap in SEG:
    i=find(a,t0); j=next(k for k in range(i,len(W)) if re.sub(r'\W','',W[k][0].lower())==b)
    s=max(0,W[i][1]-.06); nxt=W[j+1][1]; e=min(W[j][2]+.22,nxt-.03)
    c=x[int(s*sr):int(e*sr)].copy(); f=int(.03*sr); c[:f]*=np.linspace(0,1,f); c[-f:]*=np.linspace(1,0,f)
    segs.append([round(T,3),round(T+len(c)/sr,3)])
    words+=[[q[0],round(q[1]-s+T,3),round(q[2]-s+T,3),len(segs)-1] for q in W[i:j+1]]
    out+=[c,np.zeros(int(gap*sr))]; T+=len(c)/sr+int(gap*sr)/sr
v=np.concatenate(out); o=wave.open('voice.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(sr);o.writeframes(v.astype(np.int16).tobytes());o.close()
json.dump({'segs':segs,'words':words,'voice_end':round(T,3),'total':round(T+4.0,2)},open('timing.json','w'),ensure_ascii=False)
print(segs,T)
for q in words: print(q[0],q[1],end=' | ')
