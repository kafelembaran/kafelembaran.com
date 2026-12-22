# liquid shapes as signed distance grids (pool surface is y=-1)
import numpy as np, os
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt as edt, map_coordinates
HERE=os.path.dirname(os.path.abspath(__file__));h=.0125;ox,oy,oz=-1.4,-1.2,-.95;nx,ny,nz=225,200,153
Z,Y,X=np.meshgrid(oz+h*np.arange(nz),oy+h*np.arange(ny),ox+h*np.arange(nx),indexing='ij');X=X.astype('f4');Y=Y.astype('f4');Z=Z.astype('f4')
L=lambda *a:np.sqrt(sum(q*q for q in a))
def rb(x,y,z,a,b,c,r=.03):
    p,q,s=abs(x)-a+r,abs(y)-b+r,abs(z)-c+r;return L(np.maximum(p,0),np.maximum(q,0),np.maximum(s,0))+np.minimum(np.maximum(p,np.maximum(q,s)),0)-r
def ell(x,y,z,a,b,c):
    k0=L(x/a,y/b,z/c);k1=L(x/a**2,y/b**2,z/c**2);return k0*(k0-1)/(k1+1e-6)
def cap(x,y,z,A,B,r0,r1=None):
    r1=r0 if r1 is None else r1;ba=[b-a for a,b in zip(A,B)];pa=[x-A[0],y-A[1],z-A[2]];t=np.clip(sum(p*q for p,q in zip(pa,ba))/sum(q*q for q in ba),0,1);return L(*[p-q*t for p,q in zip(pa,ba)])-(r0+(r1-r0)*t)
def cyl(x,y,z,r,hh,e=.02):
    d=L(x,z)-r+e;q=abs(y)-hh+e;return np.minimum(np.maximum(d,q),0)+L(np.maximum(d,0),np.maximum(q,0))-e
def sm(a,b,k=.06):
    q=np.maximum(k-abs(a-b),0)/k;return np.minimum(a,b)-q*q*k*.25
def sx(a,b,k=.02):return -sm(-a,-b,k)
def rot(x,y,z,yaw=0,pit=0,rol=0):
    c,s=np.cos(yaw),np.sin(yaw);x,z=c*x-s*z,s*x+c*z;c,s=np.cos(pit),np.sin(pit);y,z=c*y-s*z,s*y+c*z;c,s=np.cos(rol),np.sin(rol);return c*x-s*y,s*x+c*y,z
PX=300 # px per unit
def m2(draw):  # 2D mask -> 2D sdf sampled at grid X,Y (x -1.4..1.4, y -1.2..1.3)
    im=Image.new('L',(840,780),0);draw(ImageDraw.Draw(im),lambda x,y:(420+x*PX,390-y*PX));a=np.array(im)>127
    d=np.where(a,-edt(a),edt(~a))/PX;yy,xx=np.meshgrid(oy+h*np.arange(ny),ox+h*np.arange(nx),indexing='ij');return map_coordinates(d,[390-yy*PX,420+xx*PX],order=1,mode='nearest').astype('f4')[None]
def extr(d2,z,t,r=.04):
    p=d2+r;q=abs(z)-t+r;return np.minimum(np.maximum(p,q),0)+L(np.maximum(p,0),np.maximum(q,0))-r
F=lambda n:ImageFont.truetype(HERE+'/../../../video/fonts/Anton.ttf',n)
def text(rows,t=.13,r=.055):
    def dr(d,P):
        for s,y,n in rows:d.text(P(0,y),s,font=F(n),fill=255,anchor='mm')
    return extr(m2(dr),Z,t,r)
def blob():return ell(X,Y+.05,Z,.42,.42,.42)
def plane():
    x,y,z=rot(X,Y-.12,Z,-.95,.2,.16);x,y,z=x/1.12,y/1.12,z/1.12
    f=cap(x,y,z,(0,0,.62),(0,0,-.35),.125);f=sm(f,cap(x,y,z,(0,0,-.3),(0,.06,-.95),.12,.035),.08);f=sm(f,ell(x,y+.005,z-.68,.12,.115,.2),.05)
    ax=abs(x);u=np.clip(ax/.98,0,1);zc=.12-.52*u;ch=.19*(1-u)+.055*u;w=L(np.maximum(ax-.98,0),np.maximum(abs(z-zc)-ch+.02,0),np.maximum(abs(y+.045-.07*u)-.012*(1-u)-.004,0))-.02
    u2=np.clip(ax/.36,0,1);w2=L(np.maximum(ax-.36,0),np.maximum(abs(z+.8+.2*u2)-.09+.045*u2,0),np.maximum(abs(y-.06)-.004,0))-.02
    u3=np.clip((y-.05)/.36,0,1);fn=L(np.maximum(y-.41,0)+np.maximum(-y,0),np.maximum(abs(z+.74+.24*u3)-.12+.055*u3,0),np.maximum(ax-.004,0))-.02
    d=sm(sm(sm(f,w,.07),w2,.04),fn,.04)
    for a,b in((.33,.12),(.62,-.04)):d=sm(d,cap(ax,y,z,(a,-.13,b+.12),(a,-.125,b-.09),.058,.042),.03)
    return d*1.12*.9
def sheet(z):return Z+.05*np.sin(2.2*X+1)+z
def doc():
    x,y,z=rot(X,Y-.1,Z,.3,-.08,-.06);z=z+.05*np.sin(2.4*x+.6)-.05*y*y
    def o(d,P):d.polygon([P(-.6,-.8),P(.6,-.8),P(.6,.55),P(.35,.8),P(-.6,.8)],fill=255)
    base=extr(m2(o),z,.045,.03)
    def l(d,P):
        d.rectangle([P(-.45,.62),P(.12,.5)],fill=255)
        for i,w in enumerate((.9,.82,.9,.6,.9,.74)):y0=.34-i*.13;d.rectangle([P(-.45,y0),P(-.45+w,y0-.05)],fill=255)
        c=P(.3,-.58);d.ellipse([c[0]-42,c[1]-42,c[0]+42,c[1]+42],outline=255,width=13)
    return sm(base,extr(m2(l),z-.045,.028,.012),.02)
def frame_(x,y,z,s=1,pic=True):
    x,y,z=x/s,y/s,z/s;ring=np.maximum(rb(x,y,z,.62,.78,.075,.045),-rb(x,y,z,.46,.62,1,.02));d=sm(ring,L(np.maximum(abs(abs(x)-.0)-.55,0)*0+L(np.maximum(abs(x)-.54,0),0*x)*0+99*np.ones_like(x)),.01)
    bead=np.maximum(rb(x,y,z-.06,.56,.72,.045,.04),-rb(x,y,z,.51,.67,1,.02));d=sm(d,bead,.02)
    if pic:
        d=sm(d,rb(x,y,z+.03,.5,.66,.025,.01),.02);mt=np.maximum(np.maximum(y+.62-(.62-1.35*abs(x+.12)),y+.62-10),-(y+.6));tr=np.maximum((y-(.12-1.15*abs(x+.13)))*.65,-(y+.6));tr=np.minimum(tr,np.maximum((y-(-.12-1.1*abs(x-.24)))*.67,-(y+.6)));tr=np.maximum(tr,abs(x)-.45);d=sm(d,np.maximum(tr,abs(z)-.05),.03);d=sm(d,ell(x-.2,y-.36,z,.11,.11,.06),.02)
    return d*s
def frame(pic=True):
    x,y,z=rot(X,Y-.1,Z,-.28,0,0);return frame_(x,y,z,1.02,pic)
def three():
    d=None
    for cx,cy,cz,a in((-.86,-.02,-.12,.5),(.86,-.02,-.12,-.5),(0,.14,.16,0)):
        x,y,z=rot(X-cx,Y-cy,Z-cz,-a,0,0);q=frame_(x,y,z,.6);d=q if d is None else np.minimum(d,q)
    return d
def cloth():
    x,y=X,Y-.05;f=.085*np.sin(x*9+.8*np.sin(y*2))*(.35+.65*np.clip((.8-y)/1.4,0,1));z=Z-f
    def o(d,P):
        a=[P(-.68+.02*np.sin(k),.8) for k in(0,)]+[P(.68,.8)];b=[P(.68-1.36*i/40,-.78-.05*np.sin(i*.9)) for i in range(41)];d.polygon(a+b,fill=255)
    base=extr(m2(o)+.0,z,.04,.03)*.72
    def orn(d,P):
        def rc(a,b,w=6):d.rectangle([P(-a,b[1]),P(a,b[0])],outline=255,width=w)
        rc(.6,(-.68,.76),9);rc(.52,(.42,.62),7);rc(.52,(-.56,-.36),7)
        def st(cx,cy,r,w):
            for k in(0,np.pi/4):d.line([P(cx+r*np.cos(k+i*np.pi/2),cy+r*np.sin(k+i*np.pi/2)) for i in range(5)],fill=255,width=w,joint='curve')
        for i in range(6):st(-.42+i*.168,.52,.07,5);st(-.42+i*.168,-.46,.07,5)
        st(0,.05,.3,11);st(0,.05,.17,9);c=P(0,.05);d.ellipse([c[0]-17,c[1]-17,c[0]+17,c[1]+17],fill=255)
    return sm(base,extr(m2(orn),z-.04,.032,.012)*.72,.018)
def island():
    r=L(X/1.12,Z/.78);n=.05*np.sin(5*X+1)*np.cos(6*Z)+.03*np.sin(11*X)*np.sin(9*Z+2);d=(Y-(-1.06+.36*np.clip(1-r**2.6,-1,1)+n))*.72;d=sm(d,L(np.maximum(r-1,0),Y+1.05)*.7-.02,.05)
    def palm(d,px,pz,H,b,s=1):
        y0=-.72;pts=[(px+b*(i/8)**2,y0+(H-y0)*i/8,pz) for i in range(9)]
        for i in range(8):d=sm(d,cap(X,Y,Z,pts[i],pts[i+1],.05-.0025*i,.0475-.0025*i),.03)
        tx,ty,tz=pts[-1];lv=None
        for k in range(8):
            a=k*np.pi/4+.25;c,q=np.cos(a),np.sin(a);R=.44*s;u=(X-tx)*c+(Z-tz)*q;w=-(X-tx)*q+(Z-tz)*c;t=np.clip(u/R,0,1);yy=ty+.17*np.sin(t*2.7)*s-.17*t*t*s;l=L(np.maximum(-u,0)+np.maximum(u-R,0),np.maximum(abs(w)-.075*np.sin(np.pi*np.clip(t*.9+.07,0,1)),0),Y-yy+abs(w)*.5)*.72-.02;lv=l if lv is None else np.minimum(lv,l)
        d=sm(d,lv,.03)
        for a in(0,2.1,4.2):d=sm(d,ell(X-tx-.055*np.cos(a),Y-ty+.05,Z-tz-.055*np.sin(a),.045,.045,.045),.015)
        return d
    d=palm(d,-.12,.05,.5,.22,1.15);return palm(d,.42,-.12,.12,.16,.85)
def bld(dome):
    x,y,z=rot(X,Y,Z,.42);b=rb(x,y+.62,z,.62,.5,.5,.03);s=.028*np.clip(np.sin((y+.12)*2*np.pi/.2)*4,-1,1);b=b-.014*(s/.028);d=sm(b,rb(x,y+.1,z,.72,.05,.6,.03),.02);d=sm(d,rb(x,y+1.02,z,.86,.07,.74,.03),.02)
    for a in(-.62,.62):d=sm(d,cyl(x-a,y+.58,z-.52,.06,.46),.02)
    ar=lambda cx,w,y0,H:np.minimum(rb(x-cx,y-(y0+H/2),z*0,w,H/2,1,.005),L(x-cx,y-(y0+H))-w)
    a=ar(0,.17,-1,.45);d=sm(d,extr(a-.04,z-.5,.045,.015),.015);d=sx(d,-extr(a,z-.55,.12,.01),.02)
    for cx in(-.38,.38):a=ar(cx,.085,-.66,.2);d=sm(d,extr(a-.03,z-.5,.04,.012),.012);d=sx(d,-extr(a,z-.55,.1,.01),.015)
    if dome:
        d=sm(d,cyl(x,y+.02,z,.44,.07),.02);d=sm(d,np.maximum(ell(x,y-.04,z,.42,.44,.42),-(y-.02)),.03);d=sm(d,cap(x,y,z,(0,.46,0),(0,.66,0),.03,.008),.03);d=sm(d,ell(x,y-.54,z,.045,.045,.045),.02)
    return d*.93
def man():
    ax=abs(X);z=Z-.02;hd=ell(X,Y-.5,z,.225,.3,.255);jaw=ell(X,Y-.35,z-.04,.165,.17,.18);d=sm(hd,jaw,.09);d=sm(d,ell(ax-.225,Y-.46,z+.01,.03,.07,.045),.02);d=sm(d,ell(X,Y-.43,z-.25,.03,.06,.045),.05)
    d=sm(d,cap(X,Y,z,(0,.28,-.02),(0,.0,-.03),.115,.135),.06)
    b=cap(ax,Y,z,(.0,-.12,0),(.52,-.24,-.02),.17,.15);b=sm(b,cap(ax,Y,z,(.56,-.28,-.02),(.68,-1.1,.02),.145,.13),.08);b=sm(b,ell(X,Y+.75,z,.56,.72,.3),.12);d=sm(d,b,.07)
    # collar, lapels, tie as relief on the chest: follow the surface by offsetting the body field
    def v_(dw,P):
        dw.polygon([P(-.17,.06),P(-.02,-.62),P(.02,-.62),P(.17,.06)],fill=255)
    def t_(dw,P):dw.polygon([P(-.045,.02),P(.045,.02),P(.03,-.07),P(.075,-.46),P(0,-.57),P(-.075,-.46),P(-.03,-.07)],fill=255)
    def l_(dw,P):
        for s in(-1,1):dw.polygon([P(s*.17,.08),P(s*.3,-.12),P(s*.23,-.2),P(s*.27,-.25),P(s*.03,-.66),P(s*.02,-.6)],fill=255)
    fr=(Z<0)*9.
    d=sx(d,-np.maximum(np.maximum(m2(v_),-(d+.03))+fr,-9),.012);d=sm(d,np.maximum(np.maximum(m2(l_),d-.028),-(d+.05))+fr,.012);d=sm(d,np.maximum(np.maximum(m2(t_),d-.03),-(d+.06))+fr,.012);return d*.9
ALL={'blob':blob,'2017':lambda:text([('2017',.1,330)]),'plane':plane,'doc':doc,'frame':frame,'three':three,'empty':lambda:frame(False),'cloth':cloth,'island':island,'bld':lambda:bld(False),'dome':lambda:bld(True),'q':lambda:text([('?',.12,560)],.17,.07),'man':man,'logo':lambda:text([('FAIL',.45,270),('ARKIB',-.38,270)],.13,.05)}
def fin(v):return np.clip(np.broadcast_to(v,(nz,ny,nx)),-1,1.5).astype('f4').copy(order='C')
def src(n):
    import inspect;f=ALL[n];s=inspect.getsource(f)
    for k in('frame_','bld','frame','extr','m2','text'):
        if k+'(' in s and k!=f.__name__:s+=inspect.getsource(globals()[k])
    return s

# ---------------- colours: (rgb 0-1, weight, metal) per voxel
WHITE=(.93,.94,.95);GOLD=(.98,.74,.22);DK=(.10,.11,.13);RED=(.80,.07,.05)
def vol(w=1.):
    c=np.zeros((nz,ny,nx,5),'f4');c[...,3]=w;return c
def put(c,mask,rgb,w=1.,m=0.):
    c[np.broadcast_to(mask,c.shape[:3])]=(*rgb,w,m)
def c_none():return vol(0)
def c_plane():
    x,y,z=rot(X,Y-.12,Z,-.95,.2,.16);x,y,z=x/1.12,y/1.12,z/1.12;ax=abs(x);c=vol();put(c,True,WHITE)
    put(c,(abs(y+.004)<.017)&(ax>.06)&(ax<.16)&(z<.6)&(z>-.62),RED);put(c,(y>.085)&(z<-.52)&(ax<.07),RED)
    for a,b in((.33,.12),(.62,-.04)):put(c,cap(ax,y,z,(a,-.13,b+.14),(a,-.125,b-.1),.062,.05)<.012,(.20,.24,.30))
    put(c,(z>.66)&(z<.765)&(y>.045)&(y<.1),(.03,.05,.08));return c
def c_doc():
    x,y,z=rot(X,Y-.1,Z,.3,-.08,-.06);c=vol();put(c,True,(.95,.89,.74))
    def l(d,P):
        d.rectangle([P(-.45,.62),P(.12,.5)],fill=255)
        for i,w in enumerate((.9,.82,.9,.6,.9,.74)):y0=.34-i*.13;d.rectangle([P(-.45,y0),P(-.45+w,y0-.05)],fill=255)
    g=lambda q:np.broadcast_to(q,(nz,ny,nx))
    # masks were cut on the grid plane, so test them in the same plane
    put(c,(g(m2(l))<.006)&(z>-.0),(.09,.08,.09));put(c,(abs(L(X-.3,Y+.58)-.12)<.036)&(z>-.0),RED);return c
def fcol(c,x,y,z,s,own):
    x,y,z=x/s,y/s,z/s;put(c,own,GOLD,1,1);ins=own&(abs(x)<.475)&(abs(y)<.635)&(z>-.12);put(c,ins,(.38,.68,.90))
    t1=(y<(.12-1.15*abs(x+.13)));t2=(y<(-.12-1.1*abs(x-.24)));put(c,ins&t2,(.30,.58,.30));put(c,ins&t1,(.16,.42,.26));put(c,ins&(L(x-.2,y-.36)<.125),(1,.80,.18))
def c_frame(pic=True):
    c=vol();x,y,z=rot(X,Y-.1,Z,-.28,0,0)
    if pic:fcol(c,x,y,z,1.02,np.ones_like(X,bool))
    else:put(c,True,GOLD,1,1)
    return c
def c_three():
    c=vol()
    for cx,cy,cz,a in((-.86,-.02,-.12,.5),(.86,-.02,-.12,-.5),(0,.14,.16,0)):
        x,y,z=rot(X-cx,Y-cy,Z-cz,-a,0,0);fcol(c,x,y,z,.6,(X<-.43) if cx<0 else (X>.43) if cx>0 else abs(X)<=.43)
    return c
def c_cloth():
    c=vol();put(c,True,(.055,.055,.065));f=.085*np.sin(X*9+.8*np.sin((Y-.05)*2))*(.35+.65*np.clip((.8-(Y-.05))/1.4,0,1));z=Z-f
    def orn(d,P):
        def rc(a,b,w=6):d.rectangle([P(-a,b[1]),P(a,b[0])],outline=255,width=w)
        rc(.6,(-.68,.76),9);rc(.52,(.42,.62),7);rc(.52,(-.56,-.36),7)
        def st(cx,cy,r,w):
            for k in(0,np.pi/4):d.line([P(cx+r*np.cos(k+i*np.pi/2),cy+r*np.sin(k+i*np.pi/2)) for i in range(5)],fill=255,width=w,joint='curve')
        for i in range(6):st(-.42+i*.168,.52,.07,5);st(-.42+i*.168,-.46,.07,5)
        st(0,.05,.3,11);st(0,.05,.17,9);q=P(0,.05);d.ellipse([q[0]-17,q[1]-17,q[0]+17,q[1]+17],fill=255)
    put(c,(np.broadcast_to(m2(orn),(nz,ny,nx))<.007)&(z>.02),GOLD,1,1);return c
def c_island():
    c=vol();n=.03*np.sin(9*X+2)*np.sin(11*Z);put(c,True,(.90,.78,.52));put(c,Y+.6*n>-.85,(.22,.48,.24));pass
    for px,pz,H,b,s in((-.12,.05,.5,.22,1.15),(.42,-.12,.12,.16,.85)):
        y0=-.72;pts=[(px+b*(i/8)**2,y0+(H-y0)*i/8,pz) for i in range(9)];tx,ty,tz=pts[-1];cr=(L(X-tx,Y-ty,Z-tz)<.62*s)&(Y>ty-.4*s)&(Y>-.62);put(c,cr,(.16,.56,.24))
        tr=np.minimum.reduce([cap(X,Y,Z,pts[i],pts[i+1],.045) for i in range(8)]);put(c,(tr<.02)&(Y<ty-.03)&(Y>-.8),(.52,.34,.20))
        for a in(0,2.1,4.2):put(c,L(X-tx-.055*np.cos(a),Y-ty+.05,Z-tz-.055*np.sin(a))<.055,(.36,.20,.10))
    return c
def c_bld(dome):
    x,y,z=rot(X,Y,Z,.42);c=vol();put(c,True,WHITE);put(c,(np.sin((y+.12)*2*np.pi/.2)<0)&(y<-.15)&(y>-.96)&(abs(x)<.65)&(abs(z)<.535),(.12,.42,.95))
    for a in(-.62,.62):put(c,(L(x-a,z-.52)<.085)&(y>-1),WHITE)
    ar=lambda cx,w,y0,H:np.minimum(rb(x-cx,y-(y0+H/2),z*0,w,H/2,1,.005),L(x-cx,y-(y0+H))-w)
    a=ar(0,.17,-1,.45);put(c,(a<.045)&(z>.44)&(z<.62),WHITE);put(c,(a<.002)&(z>.36)&(z<.62),(.50,.28,.14))
    for cx in(-.38,.38):a=ar(cx,.085,-.66,.2);put(c,(a<.035)&(z>.44)&(z<.62),WHITE);put(c,(a<.002)&(z>.36)&(z<.62),(1,.72,.24))
    put(c,y<-.945,(.72,.66,.56),.85)
    if dome:put(c,(y>.045)&(L(x,z)<.5),GOLD,1,1)
    return c
def c_man():
    c=vol();put(c,True,(.03,.03,.035),.62);g=lambda q:np.broadcast_to(q,(nz,ny,nx));F_=Z>.05
    def v_(dw,P):dw.polygon([P(-.15,.09),P(-.02,-.6),P(.02,-.6),P(.15,.09)],fill=255)
    def t_(dw,P):dw.polygon([P(-.045,.03),P(.045,.03),P(.03,-.07),P(.075,-.46),P(0,-.57),P(-.075,-.46),P(-.03,-.07)],fill=255)
    def l_(dw,P):
        for s in(-1,1):dw.polygon([P(s*.17,.08),P(s*.3,-.12),P(s*.23,-.2),P(s*.27,-.25),P(s*.03,-.66),P(s*.02,-.6)],fill=255)
    put(c,(g(m2(v_))<0)&F_,(.94,.94,.93));put(c,(g(m2(l_))<.004)&F_,(.03,.03,.035),.85);put(c,(g(m2(t_))<.004)&F_,(.90,.05,.04));return c
CALL={'plane':c_plane,'doc':c_doc,'frame':c_frame,'three':c_three,'empty':lambda:c_frame(False),'cloth':c_cloth,'island':c_island,'bld':lambda:c_bld(False),'dome':lambda:c_bld(True),'man':c_man}
def cfin(c):
    from scipy.ndimage import gaussian_filter
    for i in range(5):c[...,i]=gaussian_filter(c[...,i],.95)
    return (np.clip(c,0,1)*255+.5).astype('u1').copy(order='C')
