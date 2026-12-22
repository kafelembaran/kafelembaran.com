import sys,os,json,ctypes,subprocess,time,re,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import shapes as S
HERE=S.HERE;C=ctypes.CDLL('/tmp/lq/liquid.so');fp=np.ctypeslib.ndpointer('f4');f=ctypes.c_float;I=ctypes.c_int
C.colour.argtypes=[np.ctypeslib.ndpointer('u1')]*2+[f]*4;C.blend.argtypes=[fp,fp,fp,f,f,fp,fp,fp,f,f,f,fp,I,I,I,I,f,f,f,f,f];C.render.argtypes=[np.ctypeslib.ndpointer('u1'),I,I,fp,I,I,I]+[f]*14
W,H=1080,1920;TM=json.load(open(HERE+'/timing.json'));WD=TM['words'];TOT=TM['total'];SG=TM['segs']
w=lambda s,n=0:[q[1] for q in WD if re.sub(r'\W','',q[0].lower())==s][n]
TN=w('jeffrey');TE=SG[5][1]+.75
CUES=[(-1,'blob'),(w('tahun')-.35,'2017'),(w('kiriman')-.25,'plane'),(w('dokumen')-.35,'doc'),(w('bingkai')-.3,'frame'),(w('tiga')-.25,'three'),(w('tapi')-.2,'frame'),(w('bukan')-.12,'empty'),(w('kepingan')-.2,'cloth'),(w('sebuah')-.55,'island'),(w('bangunan')-.3,'bld'),(w('kubah')-.25,'dome'),(w('siapa')-.25,'q'),(w('namanya')-.2,'man'),(TE,'logo')]
D=.72
# yaw, pitch, warp per shape
VW={'blob':(0,.1,0),'2017':(.22,.08,0),'plane':(-.1,.05,0),'doc':(.14,.1,.02),'frame':(.1,.08,0),'three':(0,.1,0),'empty':(-.12,.08,0),'cloth':(-.2,.06,.045),'island':(.25,.2,0),'bld':(.1,.15,0),'dome':(-.05,.13,0),'q':(.28,.08,0),'man':(.0,.05,0),'logo':(-.12,.08,0)}
def state(t):
    i=max(k for k,(a,_) in enumerate(CUES) if t>=a);a,n=CUES[i];p=CUES[i-1][1] if i else n;u=(t-a)/D;e=min(max(u,0),1);k=e*e*(3-2*e)
    if u<3: k=k+ (.055*np.sin((u-1)*8.5)*np.exp(-(u-1)*2.6) if u>1 else 0)
    k=min(k,1.05);m=np.sin(np.pi*e)**2 if e<1 else 0
    q=min(max(u/1.6,0),1);q=q*q*(3-2*q);vw=[VW[p][j]*(1-q)+VW[n][j]*q for j in range(3)];return p,n,k,m,u,vw
rg=lambda t,a,b:(lambda x:x*x*(3-2*x))(min(max((t-a)/(b-a),0),1))
def noises():
    X,Y,Z=S.X,S.Y,S.Z;g=lambda a,b,c,d,e:np.sin(a*X+1.7*np.sin(b*Y+d))*np.sin(b*Y+1.3*np.sin(c*Z+e))*np.sin(c*Z+d+1.5*np.sin(a*X));return [np.ascontiguousarray(q.astype('f4')) for q in(g(5,4,5,.3,1),g(4,6,4,2.1,.4),g(6,5,6,4,3))]
def drops(t,m,u,seed):
    r=np.random.default_rng(seed);o=[]
    for i in range(9):   # flung out and pulled back during a morph
        a=r.uniform(0,6.28);R=r.uniform(.55,1.15);s=np.sin(np.pi*min(max((u-.02*i*.6)/1.08,0),1));
        if s>.02:o.append((R*np.cos(a)*s*1.05,.08+R*np.sin(a)*s*.8,r.uniform(-.3,.35)*s,.028+.045*r.random()*s))
    for i in range(3):   # slow drips into the pool
        ph=(t*.55+i*.37)%1;x=[-.33,.08,.4][i]+.12*np.sin(t*.3+i*2);y=-.35-.75*ph**2.2
        if ph<.92:o.append((x,y,.05*np.sin(i*3+t),.03*np.sin(np.pi*min(1,ph*1.3+.1))+.008))
    return np.array(o if o else [(9,9,9,.01)],'f4')
FT=HERE+'/../../../video/fonts/';A=lambda n:ImageFont.truetype(FT+'Anton.ttf',n)
def N(n,wg):
    q=ImageFont.truetype(FT+'Inter.ttf',n);q.set_variation_by_axes([32,wg][-len(q.get_variation_axes()):] if len(q.get_variation_axes())>1 else [wg]);return q
def layer(fn):
    im=Image.new('RGBA',(W,H),(0,0,0,0));fn(ImageDraw.Draw(im));al=im.split()[3];sh=al.filter(ImageFilter.GaussianBlur(9)).point(lambda v:int(v*.8));b=Image.new('RGBA',(W,H),(0,0,0,0));b.putalpha(sh);b.alpha_composite(im);x0,y0,x1,y1=b.getbbox();a=np.array(b.crop((x0,y0,x1,y1)),'f4');return (x0,y0,a[...,:3],a[...,3:]/255)
def over(fr,l,k):
    if k<=.003:return
    x,y,c,a=l;h,wd=a.shape[:2];r=fr[y:y+h,x:x+wd];q=a*k;r[:]=(r*(1-q)+c*q+.5).astype('u1')
def layers():
    Lr=[]
    def bd(d):d.rectangle((80,190,342,244),fill=(200,40,30));d.text((211,218),'FAIL ARKIB',font=A(37),fill='white',anchor='mm');d.text((1000,218),'Ilustrasi 3D',font=N(27,500),fill=(255,255,255,190),anchor='rm')
    Lr.append((layer(bd),0,99))
    src=lambda s:(lambda d:d.text((80,1660),'Sumber: '+s,font=N(27,500),fill=(255,255,255,190),anchor='ls'))
    for s,a,b in(('Religion News Service; Middle East Eye',.4,SG[1][0]+4.9),('Religion News Service; The New York Times',w('ia')-.1,SG[1][1]+.3),('The New York Times (Apr 2026)',SG[2][0],SG[3][1]+.3),('rekod mahkamah negeri Florida, Jun 2008',TN,TE)):Lr.append((layer(src(s)),a,b))
    def nm(d):d.text((80,250),'JEFFREY',font=A(120),fill=(245,240,226),anchor='lt') if 0 else None;d.text((540,330),'JEFFREY EPSTEIN',font=A(132),fill=(245,240,226),anchor='mm');d.text((540,436),'Disabitkan di mahkamah Florida, 2008',font=N(40,600),fill=(255,205,60),anchor='mm')
    Lr.append((layer(nm),TN,TE))
    def ed(d):d.text((540,1420),'Siapakah Jeffrey Epstein?',font=N(58,700),fill='white',anchor='mm');d.rectangle((200,1475,880,1585),fill=(200,40,30));d.text((540,1532),'TONTON EPISOD 1',font=A(62),fill='white',anchor='mm')
    Lr.append((layer(ed),TE+.5,99))
    cp=[];cur=None
    for q,a,b,g in WD:
        tx=' '.join(cur['w']) if cur else ''
        if not cur or cur['g']!=g or q in('Jeffrey','bukan') or len(tx)+1+len(q)>36 or re.search(r'[a-z][.?]$',tx,re.I) or (tx.endswith(',') and len(tx)>14):cur={'g':g,'w':[],'a':a};cp.append(cur)
        cur['w'].append(q);cur['b']=b
    ft=N(52,700)
    for i,c in enumerate(cp):
        e=min(c['b']+.45,cp[i+1]['a']-.05 if i+1<len(cp) else 99);tx=' '.join(c['w'])
        def f_(d,tx=tx):m=d.textlength(tx,font=ft);d.rectangle((540-m/2-22,1426,540+m/2+22,1500),fill=(0,0,0,165));d.text((540,1463),tx,font=ft,fill='white',anchor='mm')
        Lr.append((layer(f_),c['a']-.05,-e))   # negative end = hard cut
    return Lr
class R:
    def __init__(s):
        import hashlib
        s.SH={}
        for nm,fn in S.ALL.items():
            pth=f"/tmp/lq/{nm}_{hashlib.md5((nm+S.src(nm)).encode()).hexdigest()[:12]}.npy"
            if not os.path.exists(pth):np.save(pth,S.fin(fn()))
            s.SH[nm]=np.load(pth)
        z=np.zeros((S.nz,S.ny,S.nx,5),'u1');s.CO={}
        sig=hashlib.md5(open(HERE+'/shapes.py').read().encode()).hexdigest()[:12]
        for nm in S.ALL:
            if nm not in S.CALL:s.CO[nm]=z;continue
            pth=f'/tmp/lq/col_{nm}_{sig}.npy'
            if not os.path.exists(pth):np.save(pth,S.cfin(S.CALL[nm]()))
            s.CO[nm]=np.load(pth)
        s.N=noises();s.g=np.empty((S.nz,S.ny,S.nx),'f4');s.L=layers()
    def frame(s,t):
        p,n,k,m,u,(yw,pt,wa)=state(t);i=[c[1] for c in CUES];am=.0035+.05*m+(.009*np.exp(-max(u-1,0)*3) if u<4 else 0);q=[am*np.sin(t*a+b) for a,b in((2.3,0),(1.9,2),(2.9,4))]
        dr=drops(t,m,u,int(max(k_ for k_,(a,_) in enumerate(CUES) if t>=a)));C.blend(s.g,s.SH[p],s.SH[n],k,.085*m,*s.N,*q,dr,len(dr),S.nx,S.ny,S.nz,S.ox,S.oy,S.oz,S.h,.16)
        fr=np.empty((H,W,3),'u1');gl=rg(t,TN,TN+.18)*(1-rg(t,TE,TE+.15))*(1+.08*np.sin(t*5));yaw=yw+.1*np.sin(t*.55)
        # a named colour arrives on its word; an obvious colour arrives with the shape
        a0=max(a for a,_ in CUES if t>=a);kc=rg(u,.3,.85);rv=rm=rg(t,a0+.2,a0+1.05)
        if n=='bld':rv=rg(t,w('berjalur')+.1,w('putih')+.35);rm=0
        if n=='dome':rv=1.;kc=rg(u,.0,.05);rm=rg(t,w('warna')-.05,w('emas')+.35)
        sea=rg(t,w('laut')-1.2,w('laut')+.5)*(1-rg(t,w('siapa')-.25,w('siapa')+.7));C.colour(s.CO[p],s.CO[n],kc,rv,rm,sea)
        zoom=5.6-.35*rg(t,TN-.1,TN+1.2)*(1-rg(t,TE,TE+.6));C.render(fr,W,H,s.g,S.nx,S.ny,S.nz,S.ox,S.oy,S.oz,S.h,t,yaw,pt+.05,zoom,-.12,wa,gl,.085,.52,.27)
        for l,a,b in s.L:
            if b<0:over(fr,l,1. if a<=t<-b else 0)
            else:over(fr,l,rg(t,a,a+.3)*(1-rg(t,b-.25,b)))
        fd=max(1-rg(t,0,.3),rg(t,TOT-.35,TOT))
        return fr if fd<=0 else (fr*(1-fd)).astype('u1')
if __name__=='__main__':
    t0=time.time();r=R();print('init',round(time.time()-t0,1),[(round(a,2),b) for a,b in CUES],flush=True)
    if sys.argv[1]=='still':
        for a in sys.argv[2:]:
            t0=time.time();q=r.frame(float(a));print(a,round(time.time()-t0,2));Image.fromarray(q).save(f'/tmp/w3/s{a}.jpg',quality=93)
    else:
        o='/tmp/lq/video.mp4';ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','/tmp/lq/tmp.mp4'],stdin=subprocess.PIPE)
        for i in range(int(TOT*30)):ff.stdin.write(r.frame(i/30).tobytes())
        ff.stdin.close();assert ff.wait()==0;os.rename('/tmp/lq/tmp.mp4',o);print('done')
