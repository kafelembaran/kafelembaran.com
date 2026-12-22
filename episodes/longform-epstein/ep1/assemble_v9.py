"""Ep1 v9 voice: six raw takes (ep1_v9_1..6) -> voice_v9.wav. Long pauses squeezed, takes level-matched, 0.7 s joins."""
import os, wave, json, numpy as np
H=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(H); GAP=0.7; MAXP=0.95
def load(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,w.getnchannels())[:,0]; return a.astype(np.float32),w.getframerate()
def db(x,hop): n=len(x)//hop; return 20*np.log10(np.sqrt((x[:n*hop].reshape(n,hop)**2).mean(1))/32768+1e-9)
out=[]; meta=[]; t=0
for g in range(1,7):
    x,SR=load(f"{R}/ep1_v9_{g}/voice_raw.wav"); hop=SR//100
    d=db(x,hop); sp=d>-45; lvl=20*np.log10(np.sqrt(np.mean(10**(d[sp]/10)))); x=x*10**((-20-lvl)/20)
    d=db(x,hop); on=np.nonzero(d>-46)[0]; clipped=on[0]<=1
    x=x[max(0,on[0]*hop-int(.10*SR)):(on[-1]+1)*hop+int(.25*SR)]
    q=db(x,hop)<-44; keep=np.ones(len(x),bool); i=0; n=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            L=(j-i)/100
            if L>MAXP:
                c=int((L-MAXP)*SR); m=(i+j)//2*hop; keep[m-c//2:m-c//2+c]=False; n+=1
            i=j
        else: i+=1
    x=x[keep]; f=int(.008*SR); x[:f]*=np.linspace(0,1,f); e=int(.03*SR); x[-e:]*=np.linspace(1,0,e)
    pk=np.abs(x).max(); meta.append({"take":g,"start":round(t,2),"dur":round(len(x)/SR,2)})
    print(g,"start %.1f dur %.1f level %.1f peak %.2f squeezed %d starts-hot %s"%(t,len(x)/SR,lvl,pk/32768,n,clipped))
    out.append(x); t+=len(x)/SR
    if g<6: out.append(np.zeros(int(GAP*SR),np.float32)); t+=GAP
y=np.concatenate(out); y*=min(1,0.95*32768/np.abs(y).max())
q=db(y,hop)<-44; run=mx=0
for v in q: run=run+1 if v else 0; mx=max(mx,run)
print("total %.1f s = %d:%02d, longest silence %.2f s"%(t,t//60,t%60,mx/100))
with wave.open(H+"/voice_v9.wav","wb") as o: o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes(y.astype(np.int16).tobytes())
json.dump(meta,open(H+"/takes_v9.json","w"))
