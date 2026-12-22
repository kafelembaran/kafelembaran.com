import json,wave,re,numpy as np,scipy.signal as ss
T=json.load(open('timing.json'));sr=48000;TOT=T['total'];n=int(TOT*sr);t=np.arange(n)/sr;rng=np.random.default_rng(8)
w=wave.open('voice.wav');v=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768;v=ss.resample_poly(v,sr,w.getframerate());V=np.zeros(n);V[:min(n,len(v))]=v[:n];V*=10**(-3/20)/np.abs(V).max()
at=lambda s,k=0:[q[1] for q in T['words'] if re.sub(r'\W','',q[0].lower())==s][k]
TN=at('jeffrey');TE=T['segs'][5][1]+.75
C=[at('tahun')-.35,at('kiriman')-.25,at('dokumen')-.35,at('bingkai')-.3,at('tiga')-.25,at('tapi')-.2,at('bukan')-.12,at('kepingan')-.2,at('sebuah')-.55,at('bangunan')-.3,at('kubah')-.25,at('siapa')-.25,at('namanya')-.2,TE]
env=lambda *p:np.interp(t,[a for a,_ in p],[b for _,b in p])
m=sum(a*np.sin(2*np.pi*f*t+.5*np.sin(2*np.pi*.09*t+f)) for f,a in((41.2,.5),(55,.4),(82.4,.22),(87.3,.1),(164.8,.04)))*env((0,.5),(TN-3.5,.7),(TN-.12,1),(TN-.05,.1),(TN+.4,.95),(TOT-1.2,.8),(TOT,0));m=m/np.abs(m).max()*.09
def put(y,a,g):
    i=max(0,int(a*sr));y=y[:max(0,n-i)];m[i:i+len(y)]+=g*y
def bub(f,d,up=1.9):   # one bubble: rising resonant blip
    q=np.arange(int(d*sr))/sr;fr=f*(1+(up-1)*(q/d)**1.6);return np.sin(2*np.pi*np.cumsum(fr)/sr)*np.exp(-q*5/d)*np.minimum(1,q/.004)
def swish(d=.85):      # thick liquid pull: moving band of noise
    k=int(d*sr);x=rng.standard_normal(k);o=np.zeros(k);N=12
    for i in range(N):
        c=260+900*np.sin(np.pi*(i+.5)/N);a=i*k//N;w_=np.zeros(k);s=k//N;lo,hi=max(0,a-s),min(k,a+2*s);w_[lo:hi]=np.hanning(hi-lo);o+=ss.sosfilt(ss.butter(2,[c*.7,c*1.4],'band',fs=sr,output='sos'),x)*w_
    return o/np.abs(o).max()*np.sin(np.pi*np.arange(k)/k)**.8
for j,c in enumerate(C):
    put(swish(),c-.1,.13);put(bub(95,.34,.6),c+.02,.17)
    for i in range(7):put(bub(rng.uniform(190,620),rng.uniform(.05,.13),rng.uniform(1.4,2.4)),c+.08+.6*rng.random(),rng.uniform(.03,.075))
for i in range(3):       # drips match the falling drops on screen
    k=0
    while True:
        a=(k+.92-i*.37)/.55;k+=1
        if a>TOT-.5:break
        if a>.2:put(bub(rng.uniform(700,1100),.09,1.8),a,.028)
q=np.arange(int(2.6*sr))/sr;put(np.sin(2*np.pi*(38*q+6*(1-np.exp(-q*9))))*np.exp(-q*1.9),TN+.02,.5)
sp=ss.lfilter([.0006],[1,-.9994],np.abs(V));y=(V+m*(1-.4*np.clip(sp/.06,0,1)))*2.1
g=np.abs(y);pk=ss.lfilter([1-np.exp(-1/(sr*.06))],[1,-np.exp(-1/(sr*.06))],g);y=np.tanh(y*.95)*.84
c=wave.open('/tmp/lq/mix.wav','wb');c.setnchannels(1);c.setsampwidth(2);c.setframerate(sr);c.writeframes((y*32767).astype(np.int16).tobytes());c.close()
