// ferrofluid renderer: one SDF grid per frame, sphere-traced. gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC
#include <math.h>
#include <stdint.h>
typedef struct{float x,y,z;}V;
static inline V v(float a,float b,float c){V r={a,b,c};return r;}
static inline V add(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V sub(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V mul(V a,float s){return v(a.x*s,a.y*s,a.z*s);} static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V nrm(V a){return mul(a,1.f/sqrtf(dot(a,a)+1e-12f));}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);} static inline float mx(float a,float b,float t){return a+(b-a)*t;}
static inline float smin(float a,float b,float k){float h=k-fabsf(a-b);if(h<0)h=0;return (a<b?a:b)-h*h*.25f/k;}
static const float*G;static int NX,NY,NZ;static float SEA,OX,OY,OZ,HH,T,WA;static V EX,EY,EZ,CAM;
#define P0 (-1.0f)
void blend(float*o,const float*a,const float*b,float k,float puff,const float*n1,const float*n2,const float*n3,float c1,float c2,float c3,const float*dr,int nd,int nx,int ny,int nz,float ox,float oy,float oz,float h,float pool){
#pragma omp parallel for schedule(static)
 for(int z=0;z<nz;z++)for(int y=0;y<ny;y++){long i0=((long)z*ny+y)*nx;
  for(int x=0;x<nx;x++){long i=i0+x;o[i]=a[i]*(1-k)+b[i]*k-puff+c1*n1[i]+c2*n2[i]+c3*n3[i];}
  float py=oy+y*h,pz=oz+z*h;
  for(int d=0;d<nd;d++){float dx,dy=py-dr[d*4+1],dz=pz-dr[d*4+2],r=dr[d*4+3];float q=dy*dy+dz*dz;if(q>(r+.4f)*(r+.4f))continue;for(int x=0;x<nx;x++){dx=ox+x*h-dr[d*4];float s=sqrtf(dx*dx+q)-r;o[i0+x]=smin(o[i0+x],s,.13f);}}
  float pd=py-P0;if(pd<1.f)for(int x=0;x<nx;x++)o[i0+x]=smin(o[i0+x],pd,pool);
 }}
static inline float samp(V p){float wz=WA*sinf(p.x*4.2f+T*3.1f+p.y*1.3f)*ss(.75f,-.6f,p.y);float x=(p.x-OX)/HH,y=(p.y-OY)/HH,z=(p.z+wz-OZ)/HH;
 x=cl(x,0,NX-1.01f);y=cl(y,0,NY-1.01f);z=cl(z,0,NZ-1.01f);int i=x,j=y,k=z;float a=x-i,b=y-j,c=z-k;const float*g=G+((long)k*NY+j)*NX+i;long Y=NX,Z=(long)NX*NY;
 float p0=mx(mx(g[0],g[1],a),mx(g[Y],g[Y+1],a),b),p1=mx(mx(g[Z],g[Z+1],a),mx(g[Z+Y],g[Z+Y+1],a),b);return mx(p0,p1,c);}
static inline void bs(float f,float*w,float*d){float g=1-f;w[0]=g*g*g/6;w[1]=(3*f*f*f-6*f*f+4)/6;w[2]=(3*g*g*g-6*g*g+4)/6;w[3]=f*f*f/6;d[0]=-g*g/2;d[1]=(3*f*f-4*f)/2;d[2]=-(3*g*g-4*g)/2;d[3]=f*f/2;}
static V grad(V p){float e=ss(.75f,-.6f,p.y),ph=p.x*4.2f+T*3.1f+p.y*1.3f;float wz=WA*sinf(ph)*e;float x=(p.x-OX)/HH,y=(p.y-OY)/HH,z=(p.z+wz-OZ)/HH;x=cl(x,1,NX-3.01f);y=cl(y,1,NY-3.01f);z=cl(z,1,NZ-3.01f);int i=x,j=y,k=z;float wx[4],dx[4],wy[4],dy[4],wz_[4],dz[4];bs(x-i,wx,dx);bs(y-j,wy,dy);bs(z-k,wz_,dz);V g={0,0,0};
 for(int c=0;c<4;c++)for(int b=0;b<4;b++){const float*q=G+((long)(k-1+c)*NY+(j-1+b))*NX+i-1;float s=0,t=0;for(int a=0;a<4;a++){s+=q[a]*wx[a];t+=q[a]*dx[a];}g.x+=t*wy[b]*wz_[c];g.y+=s*dy[b]*wz_[c];g.z+=s*wy[b]*dz[c];}
 g.x+=g.z*WA*4.2f*cosf(ph)*e;return nrm(g);}
static inline float hs(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffffff)/16777216.f;}
static float vn(V p){float fx=floorf(p.x),fy=floorf(p.y),fz=floorf(p.z);int i=fx,j=fy,k=fz;float a=p.x-fx,b=p.y-fy,c=p.z-fz;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
 #define H(q,r,s) hs(i+q,j+r,k+s)
 return mx(mx(mx(H(0,0,0),H(1,0,0),a),mx(H(0,1,0),H(1,1,0),a),b),mx(mx(H(0,0,1),H(1,0,1),a),mx(H(0,1,1),H(1,1,1),a),b),c);}
static float fbm(V p){return .55f*vn(p)+.28f*vn(add(mul(p,2.1f),v(7,3,1)))+.14f*vn(add(mul(p,4.3f),v(1,9,4)));}
static inline float sb(float az,float el,float a0,float e0,float w,float h,float s){return ss(w+s,w-s*.3f,fabsf(az-a0))*ss(h+s,h-s*.3f,fabsf(el-e0));}
static V env(V r){float cx=dot(r,EX),cy=r.y,cz=dot(r,EZ);float az=atan2f(cx,cz)*57.3f,el=asinf(cl(cy,-1,1))*57.3f;V c={.012f,.004f,.005f};float t;
 t=sb(az,el,-58,14,9,44,7);c=add(c,mul(v(1,.93f,.88f),5.2f*t)); t=sb(az,el,-88,8,4,50,5);c=add(c,mul(v(1,.9f,.85f),1.6f*t));
 t=sb(az,el,62,6,15,50,12);c=add(c,mul(v(1,.035f,.018f),6.5f*t)); t=ss(48,80,el);c=add(c,mul(v(1,.82f,.76f),1.5f*t));
 t=ss(118,165,fabsf(az))*ss(70,10,fabsf(el));c=add(c,mul(v(1,.03f,.02f),.55f*t)); t=ss(-8,-60,el);c=add(c,mul(v(.5f,.012f,.01f),.22f*t));
 t=sb(az,el,8,38,26,5,6);c=add(c,mul(v(1,.88f,.82f),.9f*t));if(SEA>0){float rd=c.x-c.y;if(rd>0){V k=v(c.y+rd*.10f,c.y+rd*.26f,c.z+rd*.42f);c=add(mul(c,1-SEA),mul(k,SEA));}}return c;}
static int box(V o,V d,float*a,float*b){float t0=0,t1=1e9;float lo[3]={OX+HH,OY+HH,OZ+HH},hi[3]={OX+(NX-2)*HH,OY+(NY-2)*HH,OZ+(NZ-2)*HH},oo[3]={o.x,o.y,o.z},dd[3]={d.x,d.y,d.z};for(int i=0;i<3;i++){float q=1/(fabsf(dd[i])<1e-7f?1e-7f:dd[i]);float x=(lo[i]-oo[i])*q,y=(hi[i]-oo[i])*q;if(x>y){float s=x;x=y;y=s;}if(x>t0)t0=x;if(y<t1)t1=y;}*a=t0;*b=t1;return t1>t0;}
// returns 0 miss,1 grid,2 pool plane; md=min(dist/t)
static int trace(V o,V d,float*tt,int n,float*md,float*mt){float a,b,tp=d.y<-1e-5f?(P0-o.y)/d.y:1e9;if(tp<0)tp=1e9;*md=1e9;if(box(o,d,&a,&b)&&a<tp){float t=a;for(int i=0;i<n&&t<b;i++){float s=samp(add(o,mul(d,t)));if(s<.0012f*(1+.2f*t)){*tt=t;return 1;}if(s/t<*md){*md=s/t;*mt=t;}t+=s*.82f+.0006f;}}
 if(tp<1e8f){*tt=tp;return 2;}return 0;}
static V bg0(float sx,float sy){float r=sx*sx*.9f+(sy-.05f)*(sy-.05f)*.42f;float g=expf(-r*1.15f);return v(.030f*g+.0035f,.0016f*g+.0028f,.0026f*g+.0034f);}
static V bg(float sx,float sy){V c=bg0(sx,sy);float r=sx*sx*.9f+(sy-.05f)*(sy-.05f)*.42f,g=expf(-r*1.15f);V s=v(.002f+.002f*g,.004f+.014f*g,.007f+.026f*g);return add(mul(c,1-SEA),mul(s,SEA));}
static float GL;
// colour volumes: 5 bytes per voxel r,g,b,weight,metal ; A = previous shape, B = current shape
static const uint8_t*CA,*CB;static float KC,RV,RM;
void colour(const uint8_t*a,const uint8_t*b,float kc,float rv,float rm,float sea){CA=a;CB=b;KC=kc;RV=rv;RM=rm;SEA=sea;}
static void csamp(const uint8_t*c,V p,float*o){float wz=WA*sinf(p.x*4.2f+T*3.1f+p.y*1.3f)*ss(.75f,-.6f,p.y);float x=cl((p.x-OX)/HH,0,NX-1.01f),y=cl((p.y-OY)/HH,0,NY-1.01f),z=cl((p.z+wz-OZ)/HH,0,NZ-1.01f);int i=x,j=y,k=z;float a=x-i,b=y-j,d=z-k;for(int q=0;q<5;q++)o[q]=0;
 for(int n=0;n<8;n++){int u=n&1,v_=n>>1&1,w=n>>2;float g=(u?a:1-a)*(v_?b:1-b)*(w?d:1-d)/255.f;const uint8_t*s=c+5*(((long)(k+w)*NY+j+v_)*NX+i+u);for(int q=0;q<5;q++)o[q]+=g*s[q];}}

static V shade(V p,V n,V d,int pool,int depth);
static V poolc(V p,V d,int depth){float r=sqrtf(p.x*p.x+p.z*p.z)+1e-3f;float am=.05f*expf(-r*.42f)+.008f;float w=am*cosf(r*9.f-T*4.2f)+ .02f*(vn(v(p.x*2.2f+T*.35f,T*.3f,p.z*2.2f))-.5f)+.012f*(vn(v(p.x*6+4,T*.5f,p.z*6))-.5f);float w2=.02f*(vn(v(p.x*2.2f+9,T*.3f,p.z*2.2f-T*.3f))-.5f);V n=nrm(v(w*p.x/r+w2,1,w*p.z/r+w2));V c=shade(p,n,d,1,depth);float g=expf(-r*r*.10f);c.x+=.006f*g*(1-SEA);c.z+=.010f*g*SEA;c.y+=.006f*g*SEA;return c;}
static V shade(V p,V n,V d,int pool,int depth){float nv=cl(-dot(n,d),0,1);V r=sub(d,mul(n,2*dot(d,n)));if(pool&&r.y<.01f)r.y=.01f;r=nrm(r);float ao=1;if(!pool){float s=0;for(int i=1;i<=4;i++){float h=.045f*i;s+=(h-samp(add(p,mul(n,h))))/i;}ao=cl(1-2.2f*s,.12f,1);}
 V q=mul(p,1.75f);float w=vn(add(mul(q,1.2f),v(0,-T*.35f,T*.18f)));float w2=vn(add(mul(q,1.2f),v(5,T*.22f,-T*.2f)));float f=fbm(v(q.x+1.9f*w,q.y+1.9f*w2-T*.16f,q.z+1.2f*w));
 float m=pool?ss(.60f,.72f,f)*.16f:ss(.565f,.66f,f);float vein=pool?0:expf(-powf((f-.555f)*46,2));
 float cw=0,cm=0;V cc={0,0,0};if(!pool){float A[5],B[5];csamp(CB,p,B);float ed=.16f*(f-.4f)*4;float sw=ss(0,.22f,RV*2.7f-(.85f-p.y)-ed+.0f);float swm=ss(0,.16f,RM*1.4f-(.75f-p.y)-ed);float wb=B[3]*mx(sw,swm,ss(.3f,.7f,B[4]))*KC;csamp(CA,p,A);float wa=A[3]*(1-KC);cw=wa+wb;if(cw>1e-3f){float ia=wa/cw,ib=wb/cw;cc=v(A[0]*ia+B[0]*ib,A[1]*ia+B[1]*ib,A[2]*ia+B[2]*ib);cc=v(cc.x*cc.x,cc.y*cc.y,cc.z*cc.z);cm=A[4]*ia+B[4]*ib;}cw=cl(cw,0,1)*(1-.13f*m)*ss(P0+.035f,P0+.11f,p.y);}
 float F0=mx(.10f,.17f,m);F0=mx(F0,mx(.085f,.72f,cm),cw);float F=F0+(1-F0)*powf(1-nv,5);V e=env(r);if(!pool){float rd=e.x-(e.y>e.z?e.y:e.z);if(rd>0)e.x-=rd*cw*mx(.90f,.45f,cm);e=mul(e,mx(1,mx(.60f,1.f,cm),cw));}
 if(pool&&depth==0){float t,md,mt;V o=add(p,v(0,.012f,0));float a,b;(void)a;(void)b;if(trace(o,r,&t,46,&md,&mt)==1){V h=add(o,mul(r,t));e=shade(h,grad(h),r,0,1);}}
 V L=nrm(add(add(mul(EX,-.55f),v(0,.75f,0)),mul(EZ,.55f)));float df=cl(dot(n,L)*.6f+.4f,0,1);
 V al=v(mx(.006f,.52f,m)+.25f*vein,mx(.003f,.006f,m)+.012f*vein,mx(.004f,.008f,m)+.008f*vein);
 {float sh=.10f+.90f*df*df;V k=mul(v(cc.x*(.55f+.45f*cc.x),cc.y*(.55f+.45f*cc.y),cc.z*(.55f+.45f*cc.z)),mx(.74f,.40f,cm)*(1-.45f*vein)*sh/(df+.05f));al=add(mul(al,1-cw),mul(k,cw));}if(!pool&&SEA>0){float lo=(1-ss(P0+.05f,P0+.16f,p.y))*SEA;al=add(mul(al,1-lo),mul(v(.002f,.030f,.052f),lo));e=add(mul(e,1-lo),mul(v(e.x*.35f+e.z*.3f,e.y*.8f+e.x*.10f,e.z*.9f+e.x*.17f),lo));}if(pool){V s=v(.002f,.030f,.052f);al=add(mul(al,1-SEA),mul(s,SEA));e=add(mul(e,1-SEA),mul(v(e.x*.35f+e.z*.3f,e.y*.8f+e.x*.10f,e.z*.9f+e.x*.17f),SEA));}
 V sp=v(1,mx(1,.42f,m),mx(1,.38f,m));{V k=v(mx(1,1.1f,cm),mx(1,.72f,cm),mx(1,.26f,cm));sp=add(mul(sp,1-cw),mul(k,cw));}float so=mx(ao,1,.25f);
 V c=v(al.x*df*ao+e.x*F*sp.x*so,al.y*df*ao+e.y*F*sp.y*so,al.z*df*ao+e.z*F*sp.z*so);
 float rim=powf(1-nv,3);c.x+=.24f*rim*ao*(pool?0:1)*(1-.85f*cw)*(1-.8f*SEA);c.y+=.006f*rim;c.z+=.008f*rim;return c;}
static inline float tm(float x){x*=1.15f;x=(x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f);return powf(cl(x,0,1),1/2.2f);}
void render(uint8_t*out,int W,int H,const float*g,int nx,int ny,int nz,float ox,float oy,float oz,float h,float t,float yaw,float pitch,float dist,float cy,float warp,float glow,float ex,float ey,float ez){
 G=g;NX=nx;NY=ny;NZ=nz;OX=ox;OY=oy;OZ=oz;HH=h;T=t;WA=warp;GL=glow;V f=nrm(v(-sinf(yaw)*cosf(pitch),-sinf(pitch),-cosf(yaw)*cosf(pitch)));EZ=mul(f,-1);EX=nrm(v(EZ.z,0,-EZ.x));EY=v(EZ.y*EX.z-EZ.z*EX.y,EZ.z*EX.x-EZ.x*EX.z,EZ.x*EX.y-EZ.y*EX.x);CAM=add(v(0,cy,0),mul(EZ,dist));
 float fl=dist/1.32f;/* half width 1.32 at origin */ V e=sub(v(ex,ey,ez),CAM);float ed=-dot(e,EZ),esx=dot(e,EX)/ed*fl,esy=dot(e,EY)/ed*fl;float px=2.f/W/fl;
#pragma omp parallel for schedule(dynamic,8)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){float sx=(2*(x+.5f)-W)/W,sy=(H-2*(y+.5f))/W;V d=nrm(add(add(mul(EX,sx/fl),mul(EY,sy/fl)),mul(EZ,-1)));V c;float tt,md,mt;int k=trace(CAM,d,&tt,90,&md,&mt);V B=bg(sx,sy);
  if(k==1){V p=add(CAM,mul(d,tt));if(p.y<P0+.02f&&samp(add(p,v(0,.12f,0)))>.105f)c=poolc(p,d,0);else c=shade(p,grad(p),d,0,0);float far=ss(5,11,tt);c=add(mul(c,1-far),mul(B,far));}
  else{if(k==2){V p=add(CAM,mul(d,tt));c=poolc(p,d,0);float far=ss(5.2f,10,tt);c=add(mul(c,1-far),mul(B,far));}else c=B;
   if(md<px){float a=.5f*(1-md/px);V p=add(CAM,mul(d,mt));V q=shade(p,grad(p),d,0,0);c=add(mul(c,1-a),mul(q,a));}}
  if(GL>0){float dx=sx-esx,dy=sy-esy;float g1=expf(-(dx*dx*260+dy*dy*2600)),g2=expf(-(dx*dx+dy*dy)*60),g3=expf(-(dx*dx*900+dy*dy*9000));c.x+=GL*(2.6f*g1+.34f*g2+3*g3);c.y+=GL*(.10f*g1+.008f*g2+2.0f*g3);c.z+=GL*(.05f*g1+.006f*g2+1.7f*g3);}
  float vg=1-.42f*ss(.75f,1.95f,sqrtf(sx*sx*1.5f+sy*sy));uint8_t*o=out+3*((long)y*W+x);float n=(hs(x,y,(int)(t*30))-.5f)*1.6f;o[0]=cl(tm(c.x*vg)*255+n,0,255);o[1]=cl(tm(c.y*vg)*255+n,0,255);o[2]=cl(tm(c.z*vg)*255+n,0,255);}
}
