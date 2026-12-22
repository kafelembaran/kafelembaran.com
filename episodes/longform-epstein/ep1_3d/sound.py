import sys,json,wave,numpy as np,scipy.signal as ss
sys.path.insert(0,'../../../video')
T=json.load(open('timing.json'));sr=48000;TOT=T['total'];n=int(TOT*sr);t=np.arange(n)/sr;rng=np.random.default_rng(5)
w=wave.open('voice.wav');v=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768;v=ss.resample_poly(v,sr,w.getframerate())
V=np.zeros(n);V[:min(n,len(v))]=v[:n];V*=10**(-3/20)/np.abs(V).max()
S=T['segs'];at=lambda s:next(q[1] for q in T['words'] if q[0].lower().startswith(s))
T1,T2,T3,T4=S[1][0]-.2,S[2][0]-.2,S[3][0]-.15,S[4][0]-.25;TN=at('jeffrey')
noise=lambda lo,hi:(lambda q:q/np.abs(q).max())(ss.sosfilt(ss.butter(2,[lo,hi],'band',fs=sr,output='sos'),rng.standard_normal(n)))
def env(*p):return np.interp(t,[a for a,_ in p],[b for _,b in p])
m=sum(a*np.sin(2*np.pi*f*t+.4*np.sin(2*np.pi*.11*t+f)) for f,a in((55,.5),(82.4,.3),(110,.17),(164.8,.06)))*env((0,.5),(T4,.75),(TN-.12,1.0),(TN-.05,.15),(TN+.4,.9),(TOT-1.2,.8),(TOT,0))
m=m/np.abs(m).max()*.085
# engine, room tone, sea
m+=noise(60,420)*env((0,.03),(3,.12),(T1-1,.26),(T1,.05),(T1+.3,0))+noise(70,260)*env((T2-.2,0),(T2+.3,.12),(T3-.2,.09),(T3+.4,0))
m+=noise(250,1400)*env((T2,0),(T3,.03),(T4,.03),(TN-.1,.008),(TOT,.008))*(.65+.35*np.sin(2*np.pi*.17*t))
def put(y,a,g):
    i=int(a*sr);y=y[:max(0,n-i)];m[i:i+len(y)]+=g*y
def thud(f=70,d=.5):
    q=np.arange(int(d*sr))/sr;y=np.sin(2*np.pi*(f*q+18*(1-np.exp(-q*30))/30))*np.exp(-q*11);k=rng.standard_normal(len(q))*np.exp(-q*60);return y+.35*ss.lfilter(*ss.butter(2,1800/(sr/2)),k)
o=at('tapi')-.05
for d,g in((0,.5),(.75,.34),(1.05,.34)):put(thud(),o+d+.72,g)
q=np.arange(int(2.6*sr))/sr;boom=np.sin(2*np.pi*(38*q+14*(1-np.exp(-q*9))/9*4))*np.exp(-q*1.9);put(boom,TN+.02,.5)
for a in(T1,T2,T3,T4):
    q=np.arange(int(.5*sr))/sr;y=ss.lfilter(*ss.butter(2,900/(sr/2)),rng.standard_normal(len(q)))*np.sin(np.pi*q/.5)**2;put(y/np.abs(y).max(),a-.25,.09)
sp=ss.lfilter([.0006],[1,-.9994],np.abs(V));duck=1-.45*np.clip(sp/.06,0,1)
y=np.tanh((V+m*duck)*1.05);y*=10**(-1.5/20)/np.abs(y).max();
c=wave.open('/tmp/w3/mix.wav','wb');c.setnchannels(1);c.setsampwidth(2);c.setframerate(sr);c.writeframes((y*32767).astype(np.int16).tobytes());c.close()
sp_=V[np.abs(V)>.02];print('voice rms',20*np.log10(np.sqrt((sp_**2).mean())),'bed rms',20*np.log10(np.sqrt(((m*duck)**2).mean())))
