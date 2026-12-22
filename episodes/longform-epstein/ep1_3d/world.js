import * as THREE from 'three';
const W=1080,H=1920,TM=window.TIMING,S=TM.segs,TOTAL=TM.total;
const r=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(W,H);r.setPixelRatio(1);
r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFSoftShadowMap;r.toneMapping=THREE.ACESFilmicToneMapping;r.toneMappingExposure=1.25;
let sd=7;const R=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
const M=(c,o={})=>new THREE.MeshStandardMaterial({color:c,roughness:.85,flatShading:true,...o});
const add=(g,geo,m,p=[0,0,0],rot=[0,0,0],s=[1,1,1])=>{const q=new THREE.Mesh(geo,m);q.position.set(...p);q.rotation.set(...rot);q.scale.set(...s);q.castShadow=q.receiveShadow=true;g.add(q);return q};
const box=(a,b,c)=>new THREE.BoxGeometry(a,b,c),cyl=(a,b,h,n=14)=>new THREE.CylinderGeometry(a,b,h,n),ico=(a,d=1)=>new THREE.IcosahedronGeometry(a,d);
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ss=(x)=>{x=cl(x);return x*x*(3-2*x)},lp=(a,b,t)=>a+(b-a)*t,rg=(t,a,b)=>ss((t-a)/(b-a));
const tex=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t};
const glow=(col,s)=>{const t=tex(128,128,(c)=>{const g=c.createRadialGradient(64,64,0,64,64,64);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.25,'rgba(255,255,255,.45)');g.addColorStop(1,'rgba(255,255,255,0)');c.fillStyle=g;c.fillRect(0,0,128,128)});const q=new THREE.Sprite(new THREE.SpriteMaterial({map:t,color:col,blending:THREE.AdditiveBlending,depthWrite:false,transparent:true,fog:false}));q.scale.set(s,s,1);return q};
function sky(sc,top,bot,fogD){const t=tex(8,512,(c)=>{const g=c.createLinearGradient(0,0,0,512);g.addColorStop(0,top);g.addColorStop(1,bot);c.fillStyle=g;c.fillRect(0,0,8,512)});sc.background=t;sc.fog=new THREE.Fog(new THREE.Color(bot),fogD[0],fogD[1])}
function sun(sc,col,i,p,ext){const l=new THREE.DirectionalLight(col,i);l.position.set(...p);l.castShadow=true;l.shadow.mapSize.set(2048,2048);const c=l.shadow.camera;c.left=-ext;c.right=ext;c.top=ext;c.bottom=-ext;c.near=1;c.far=250;l.shadow.bias=-.0006;l.shadow.normalBias=.05;l.shadow.radius=5;sc.add(l,l.target);return l}
function person(col,skin=0x8a6248,hat=null){const g=new THREE.Group();const m=M(col,{flatShading:false});add(g,cyl(.2,.32,1.05,16),m,[0,.72,0]);add(g,new THREE.SphereGeometry(.2,16,12),m,[0,1.24,0],[0,0,0],[1.1,.7,1]);add(g,cyl(.085,.1,.5,10),m,[-.29,.95,0],[0,0,-.22]);add(g,cyl(.085,.1,.5,10),m,[.29,.95,0],[0,0,.22]);add(g,cyl(.1,.11,.35,10),M(0x1a1a1e),[-.12,.17,0]);add(g,cyl(.1,.11,.35,10),M(0x1a1a1e),[.12,.17,0]);add(g,new THREE.SphereGeometry(.2,18,14),M(skin,{flatShading:false}),[0,1.55,0]);if(hat)add(g,new THREE.SphereGeometry(.215,16,8,0,6.3,0,1.5),M(hat),[0,1.58,0]);return g}
function palm(g,x,y,z,s=1){const q=new THREE.Group();const h=2.4+R();add(q,cyl(.08,.14,h,7),M(0x5a4433),[0,h/2,0],[0,0,.06]);for(let i=0;i<8;i++){const a=i/8*6.283+R()*.3;const l=add(q,new THREE.ConeGeometry(.22,1.6,4),M(0x2f5a3a),[Math.cos(a)*.68,h-.12,Math.sin(a)*.68]);l.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),new THREE.Vector3(Math.cos(a),-.35,Math.sin(a)).normalize());l.scale.set(1,1,.35)}q.position.set(x,y,z);q.scale.setScalar(s);g.add(q)}
function plane(){const g=new THREE.Group(),w=M(0xdfe3e6,{roughness:.45,flatShading:false}),d=M(0x39434c),red=M(0xa8301f,{roughness:.5});
 add(g,cyl(1,1,9,28),w,[0,0,0],[Math.PI/2,0,0]);add(g,new THREE.SphereGeometry(1,28,18),w,[0,0,4.5],[0,0,0],[1,1,1.7]);add(g,new THREE.ConeGeometry(1,4,28),w,[0,.18,-6.4],[-Math.PI/2+.06,0,0]);
 add(g,cyl(1.012,1.012,9,28,1),red,[0,-.02,0],[Math.PI/2,0,0],[1,1,.12]);
 const ws=new THREE.Shape();ws.moveTo(0,1.6);ws.lineTo(8.2,-2.2);ws.lineTo(8.2,-3.1);ws.lineTo(0,-1.5);const we=new THREE.ExtrudeGeometry(ws,{depth:.16,bevelEnabled:false});
 for(const s of[1,-1]){const q=add(g,we,w,[s*.5,-.35,.4],[Math.PI/2,s*.07,0],[s,1,1]);q.material=w.clone();q.material.side=THREE.DoubleSide;for(const x of[2.9,5.3]){add(g,cyl(.42,.34,1.5,18),d,[s*x,-.95,1.5-x*.42],[Math.PI/2,0,0]);add(g,cyl(.44,.44,.2,18),red,[s*x,-.95,2.25-x*.42],[Math.PI/2,0,0])}
  const ts=new THREE.Shape();ts.moveTo(0,.8);ts.lineTo(3,-.8);ts.lineTo(3,-1.4);ts.lineTo(0,-.7);const q2=add(g,new THREE.ExtrudeGeometry(ts,{depth:.1,bevelEnabled:false}),w.clone(),[s*.2,.4,-7],[Math.PI/2,0,0],[s,1,1]);q2.material.side=THREE.DoubleSide}
 const f=new THREE.Shape();f.moveTo(1.4,0);f.lineTo(-1.1,3.1);f.lineTo(-2,3.1);f.lineTo(-1.2,0);add(g,new THREE.ExtrudeGeometry(f,{depth:.14,bevelEnabled:false}),red,[.07,.7,-6.6],[0,-Math.PI/2,0]);
 add(g,box(1.0,.24,.5),M(0x10151a,{roughness:.2}),[0,.5,5.5],[.62,0,0]);
 const L=glow(0xff4030,2.2);L.position.set(8.6,-.1,-2);const L2=glow(0x60ffb0,2.2);L2.position.set(-8.6,-.1,-2);const L3=glow(0xffe9c0,2.6);L3.position.set(0,-1.0,6.6);g.add(L,L2,L3);return g}

/* ---- scene A: desert airfield ---- */
const A=new THREE.Scene();sky(A,'#0c1524','#c06a3c',[60,230]);
A.add(new THREE.HemisphereLight(0x7d94c0,0x6a4630,1.1));sun(A,0xffb070,3.4,[-45,24,60],55);
{const g=new THREE.PlaneGeometry(420,420,90,90);g.rotateX(-Math.PI/2);const p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i),d=ss((Math.abs(x)-16)/40);p.setY(i,d*(4+5*Math.sin(x*.07+z*.03)+3*Math.sin(z*.09-x*.04)+R()*1.2))}g.computeVertexNormals();const q=add(A,g,M(0xb98556),[0,-.05,0]);q.castShadow=false;
 const rw=add(A,box(15,.1,360),M(0x33373d),[0,0,0]);rw.castShadow=false;for(let z=-170;z<170;z+=11)add(A,box(.5,.02,5),M(0xe9e3d2),[0,.07,z]);
 for(let z=-150;z<150;z+=9)for(const s of[-7.9,7.9]){add(A,ico(.16),new THREE.MeshBasicMaterial({color:0xffd890}),[s,.25,z]);const l=glow(0xffb050,1.0);l.position.set(s,.55,z);A.add(l)}
 for(let i=0;i<9;i++)palm(A,(12+R()*9),0,-40+i*13,1.5);
 for(const[x,z,h]of[[-19,-22,5],[-24,-10,8],[-20,4,4],[22,18,5],[27,30,9]]){add(A,box(8,h,9),M(0xd9c4a0),[x,h/2,z]);for(let k=0;k<4;k++)add(A,box(.9,.9,.05),new THREE.MeshBasicMaterial({color:0xffc870}),[x-2.7+k*1.8,h*.6,z+4.53])}
 add(A,cyl(1.2,1.5,14,12),M(0xe0cfae),[21,7,2]);add(A,cyl(2.6,1.8,2.4,12),M(0x20303a,{roughness:.2}),[21,15,2]);}
const apl=plane();A.add(apl);

/* ---- scene B: warehouse crates ---- */
const B=new THREE.Scene();B.background=new THREE.Color(0x0a0c0e);B.fog=new THREE.Fog(0x0a0c0e,14,34);
B.add(new THREE.HemisphereLight(0x5a708a,0x2a1c12,.75));
{const fl=add(B,box(60,.2,60),M(0x4b4f52),[0,-.1,0]);for(let i=-7;i<8;i++)add(B,box(.04,.012,60),M(0x33373a),[i*2.4,.006,0]);add(B,box(60,20,.3),M(0x2e3a40),[0,10,-9]);
 for(let i=0;i<26;i++){const s=.8+R()*1.3;const lay=Math.floor(R()*3);add(B,box(s,s,s),M([0x5c452e,0x6d5437,0x4a3a2a][i%3]),[(i%2?1:-1)*(4.3+R()*4),s/2+lay*.0,-7+R()*5],[0,R()*.6,0])}
 for(const x of[-5.8,5.8])for(let y=1.8;y<8;y+=2.1){add(B,box(4.4,.12,1.8),M(0x7a3b22),[x,y,-7.4]);for(let k=0;k<3;k++)add(B,box(.9,.9,.9),M([0x5c452e,0x775d3e][k%2]),[x-1.3+k*1.3,y+.52,-7.4],[0,R()*.4,0])}}
const spot=new THREE.SpotLight(0xffdca8,420,30,.62,.55,1.7);spot.position.set(1.5,11,5);spot.target.position.set(0,1,0);spot.castShadow=true;spot.shadow.mapSize.set(2048,2048);spot.shadow.bias=-.0008;spot.shadow.normalBias=.03;spot.shadow.radius=5;B.add(spot,spot.target);
const rl=new THREE.PointLight(0xc03020,40,16);rl.position.set(-5,4,-4);B.add(rl);
// original geometric gold ornament: deliberately no script or scripture
const cloth=tex(512,768,(c,w,h)=>{c.fillStyle='#08080a';c.fillRect(0,0,w,h);c.strokeStyle='#17171b';c.lineWidth=2;for(let y=0;y<h;y+=22)for(let x=(y/22%2)*18;x<w;x+=36){c.beginPath();c.moveTo(x,y);c.lineTo(x+18,y+11);c.lineTo(x,y+22);c.stroke()}
 const gd='#d9a93c',g2='#8c6620';c.strokeStyle=gd;c.lineWidth=7;c.strokeRect(26,26,w-52,h-52);c.lineWidth=2;c.strokeRect(42,42,w-84,h-84);
 const star=(x,y,q)=>{c.save();c.translate(x,y);for(let k=0;k<2;k++){c.rotate(Math.PI/4*k);c.strokeRect(-q,-q,2*q,2*q)}c.restore();c.beginPath();c.arc(x,y,q*.55,0,7);c.stroke();c.fillStyle=g2;c.beginPath();c.arc(x,y,q*.25,0,7);c.fill()};
 c.lineWidth=4;for(let i=0;i<5;i++)star(92+i*82,190,27);for(let i=0;i<5;i++)star(92+i*82,h-150,27);c.lineWidth=5;c.strokeRect(54,142,w-108,96);c.strokeRect(54,h-198,w-108,96);star(w/2,h/2+10,88);c.lineWidth=3;star(w/2,h/2+10,58)});
const crates=[];
const label=tex(512,768,(c,w,h)=>{c.fillStyle='#9a7448';c.fillRect(0,0,w,h);for(let i=0;i<6;i++){c.fillStyle=i%2?'#8f6a40':'#a37c4e';c.fillRect(i*w/6,0,w/6-4,h)}c.fillStyle='#5e4426';c.fillRect(0,0,w,46);c.fillRect(0,h-46,w,46);c.save();c.translate(w/2,h/2-60);c.fillStyle='#efe6d0';c.fillRect(-190,-120,380,290);c.fillStyle='#b23428';c.fillRect(-190,-120,380,50);c.fillStyle='#fff';c.font='700 32px Inter';c.textAlign='center';c.fillText('KARGO UDARA',0,-84);c.fillStyle='#1b1a18';c.font='400 64px Anton';c.fillText('BINGKAI',0,20);c.fillText('GAMBAR',0,96);c.font='700 26px Inter';c.fillText('3 KEPING',0,146);c.restore()});
[[-1.75,-.9,.2],[0,.7,0],[1.75,-.9,-.2]].forEach(([x,z,a],i)=>{const g=new THREE.Group(),m=M(0x80603a),w=1.5,h=2.3,d=.62;add(g,box(w,.08,d),m,[0,.04,0]);add(g,box(w,.08,d),m,[0,h,0]);add(g,box(.08,h,d),m,[-w/2,h/2,0]);add(g,box(.08,h,d),m,[w/2,h/2,0]);add(g,box(w,h,.06),M(0x3c2c1a),[0,h/2,-d/2]);
 add(g,box(w-.2,h-.22,.06),M(0xc39a45,{metalness:.55,roughness:.4}),[0,h/2,.05]);const cp=add(g,new THREE.PlaneGeometry(w-.34,h-.36),new THREE.MeshStandardMaterial({map:cloth,roughness:.7,emissiveMap:cloth,emissive:0xffffff,emissiveIntensity:0}),[0,h/2,.086]);
 const piv=new THREE.Group();piv.position.set(0,.04,d/2+.02);const fm=new THREE.MeshStandardMaterial({map:label,roughness:.9});add(piv,box(w+.06,h+.04,.06),[m,m,m,m,fm,m],[0,h/2,0]);g.add(piv);g.position.set(x,0,z);g.rotation.y=a;B.add(g);crates.push({g,piv,cp})});
const wk=person(0x2d4a5a,0x9a6f50,0xd0902c);wk.position.set(-2.75,0,1.5);wk.rotation.y=1.0;wk.scale.setScalar(1.1);B.add(wk);const wk2=person(0x4a4238,0x7a553c,0xd0902c);wk2.position.set(2.85,0,1.2);wk2.rotation.y=-.9;wk2.scale.setScalar(1.1);B.add(wk2);

/* ---- scene C: the island ---- */
const C=new THREE.Scene();sky(C,'#050a16','#27506a',[70,330]);
const hemi=new THREE.HemisphereLight(0x7fa6d0,0x20303a,.95);C.add(hemi);const moon=sun(C,0xbfd6ff,2.5,[-50,62,-34],46);
const seaG=new THREE.PlaneGeometry(700,700,110,110);seaG.rotateX(-Math.PI/2);const seaB=seaG.attributes.position.array.slice();const sea=new THREE.Mesh(seaG,M(0x10384e,{roughness:.32,metalness:.15}));sea.receiveShadow=true;C.add(sea);
const ht=(x,z)=>{const d=Math.hypot(x*.82,z*1.12),a=Math.atan2(z,x),R0=21+2.6*Math.sin(a*3+1)+1.7*Math.sin(a*5);const k=cl(1-d/R0,-.5,1);let h=k>0?Math.pow(k,.55)*5.6:k*14;h+=k>.1?.7*Math.sin(x*.42)*Math.cos(z*.36):0;const f=ss((9-Math.hypot(x-3,z-2))/4);return lp(h,4.7,f)};
{const g=new THREE.PlaneGeometry(70,70,95,95);g.rotateX(-Math.PI/2);const p=g.attributes.position,col=[];const c=new THREE.Color();for(let i=0;i<p.count;i++){const x=p.getX(i)+(R()-.5)*.35,z=p.getZ(i)+(R()-.5)*.35,h=ht(x,z);p.setXYZ(i,x,h,z);c.set(h<.75?0xd8c08e:h<2.1?0x6f675c:h<3?0x4f6b46:0x3f6b43);c.offsetHSL(0,0,(R()-.5)*.04);col.push(c.r,c.g,c.b)}g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));g.computeVertexNormals();add(C,g,M(0xffffff,{vertexColors:true}))}
for(let i=0,n=0;i<900&&n<150;i++){const x=(R()-.5)*46,z=(R()-.5)*38,h=ht(x,z);if(h<2.3||Math.hypot(x-3,z-2)<8.6)continue;n++;const s=.7+R()*.85;add(C,ico(s,1),M([0x2f6a44,0x3b7a4a,0x285a40][n%3]),[x,h+s*.55,z],[R()*3,R()*3,0],[1,.85,1])}
[[-3.5,-1.5],[9.6,-1.5],[-3.6,6],[9.8,6.2],[-10,12],[13,11],[4,14.6],[-14,5]].forEach(([x,z])=>palm(C,x,ht(x,z)-.1,z,1.15));
const winM=new THREE.MeshBasicMaterial({color:0xff9a35});
const stripe=tex(512,256,(c,w,h)=>{for(let i=0;i<8;i++){c.fillStyle=i%2?'#eef1ee':'#1f63c0';c.fillRect(0,i*h/8,w,h/8)}});
add(C,box(12,.35,11),M(0xcfc6b2),[3,4.82,2]);add(C,box(9.4,.3,8.6),M(0xb23b2c),[3,5.05,2]);
{const m=new THREE.MeshStandardMaterial({map:stripe,roughness:.8});add(C,box(5.6,4,5.2),m,[3,7.2,1.4]);add(C,box(6,.3,5.6),M(0xf1eee4),[3,9.3,1.4]);const gd=M(0xe0a92e,{metalness:.65,roughness:.3,flatShading:false,emissive:0x5a3a05,emissiveIntensity:.6});add(C,cyl(1.95,1.95,.5,28),M(0xf1eee4),[3,9.65,1.4]);add(C,new THREE.SphereGeometry(1.85,30,18,0,6.3,0,1.57),gd,[3,9.88,1.4]);add(C,new THREE.ConeGeometry(.12,.8,10),gd,[3,12.05,1.4]);
 add(C,box(1.4,2.4,.1),M(0x3a2417),[3,6.4,4.03]);for(const x of[1.2,4.8])add(C,box(.75,1.3,.08),winM,[x,7.2,4.03])}
const lamp=new THREE.PointLight(0xffdcb4,60,17,1.7);lamp.position.set(3,7.4,7);C.add(lamp);
for(const[x,z]of[[-1,5.6],[7,5.6],[-1,-1.8],[7,-1.8]]){add(C,cyl(.06,.08,1.5,8),M(0x222222),[x,5.8,z]);const l=glow(0xffc070,2.1);l.position.set(x,6.7,z);C.add(l)}
{const jz=24;add(C,box(1.6,.2,12),M(0x6b5238),[-3,.75,jz-3]);const b=new THREE.Group();add(b,box(1.6,.7,4.4),M(0xe8e6df),[0,.4,0]);add(b,box(1.1,.7,1.6),M(0x24353f),[0,1,-.3]);b.position.set(-.6,.1,jz);C.add(b)}
{const n=500,p=[];for(let i=0;i<n;i++){const a=R()*6.283,e=.06+R()*1.2;p.push(280*Math.cos(a)*Math.cos(e),280*Math.sin(e),280*Math.sin(a)*Math.cos(e))}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));C.add(new THREE.Points(g,new THREE.PointsMaterial({color:0xcfe0ff,size:1.7,sizeAttenuation:false,fog:false})))}
const cpl=plane();cpl.scale.setScalar(.5);C.add(cpl);
// owner: faceless figure, no likeness; red eye = Fail Arkib mark for Epstein only
const own=new THREE.Group();{const k=new THREE.MeshStandardMaterial({color:0x010102,roughness:1});add(own,cyl(.24,.33,1.0,24),k,[0,1.15,0]);add(own,new THREE.SphereGeometry(.3,24,16),k,[0,1.62,0],[0,0,0],[1.25,.5,.85]);for(const s of[1,-1]){add(own,cyl(.095,.085,.85,14),k,[s*.37,1.22,0],[0,0,s*.09]);add(own,cyl(.13,.11,.75,14),k,[s*.13,.38,0])}add(own,cyl(.09,.1,.2,14),k,[0,1.82,0]);add(own,new THREE.SphereGeometry(.21,28,20),k,[0,2.05,0],[0,0,0],[.92,1.18,1]);
 const sh=new THREE.Shape();sh.moveTo(-.1,0);sh.lineTo(.1,0);sh.lineTo(0,-.42);add(own,new THREE.ShapeGeometry(sh),new THREE.MeshBasicMaterial({color:0xcfcac0}),[0,1.72,.3]);const ti=new THREE.Shape();ti.moveTo(-.03,0);ti.lineTo(.03,0);ti.lineTo(.05,-.42);ti.lineTo(0,-.5);ti.lineTo(-.05,-.42);add(own,new THREE.ShapeGeometry(ti),new THREE.MeshBasicMaterial({color:0xc4200f}),[0,1.71,.305])}
own.position.set(3,5.0,7.0);C.add(own);const eye=glow(0xff2010,.55),eyc=glow(0xffb0a0,.13);eye.position.set(.075,2.04,.24);eyc.position.copy(eye.position);own.add(eye,eyc);
const redK=new THREE.PointLight(0xff2a14,0,14,1.6);redK.position.set(3,7.0,5.3);C.add(redK);const rimR=new THREE.PointLight(0xff3018,0,5,1.5);rimR.position.set(3.9,7.6,6.2);C.add(rimR);

/* ---- 2D layer ---- */
const cv=document.createElement('canvas');cv.width=W;cv.height=H;const x=cv.getContext('2d');
const vg=document.createElement('canvas');vg.width=W;vg.height=H;{const c=vg.getContext('2d');let g=c.createRadialGradient(W/2,H*.48,500,W/2,H*.48,1200);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,.72)');c.fillStyle=g;c.fillRect(0,0,W,H);g=c.createLinearGradient(0,0,0,620);g.addColorStop(0,'rgba(0,0,0,.55)');g.addColorStop(1,'rgba(0,0,0,0)');c.fillStyle=g;c.fillRect(0,0,W,620);g=c.createLinearGradient(0,1250,0,H);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,.7)');c.fillStyle=g;c.fillRect(0,1250,W,H-1250)}
const wt=(s,n=0)=>TM.words.filter(q=>q[0].toLowerCase().replace(/\W/g,'')===s)[n][1];
const cap=[];{let cur=null;for(const[w,a,b,g]of TM.words){if(!cur||cur.g!==g||w==='Jeffrey'||cur.w.join(' ').length+1+w.length>36||/[a-z][.?]$/i.test(cur.w[cur.w.length-1])||(/,$/.test(cur.w[cur.w.length-1])&&cur.w.join(' ').length>14)){cur={g,w:[],a};cap.push(cur)}cur.w.push(w);cur.b=b}for(let i=0;i<cap.length;i++)cap[i].e=Math.min(cap[i].b+.45,i+1<cap.length?cap[i+1].a:1e9)}
function txt(s,px,py,f,col,al='left',a=1){x.save();x.globalAlpha=a;x.font=f;x.textAlign=al;x.shadowColor='rgba(0,0,0,.75)';x.shadowBlur=18;x.shadowOffsetY=4;x.fillStyle=col;x.fillText(s,px,py);x.restore()}
function head(t,a,b,big,sub,src){const k=Math.min(rg(t,a,a+.35),1-rg(t,b-.3,b));if(k<=0)return;const dy=(1-rg(t,a,a+.45))*28;txt(big,80,370+dy,'400 '+(big.length>16?92:116)+'px Anton','#f5f0e2','left',k);if(sub)txt(sub,84,434+dy,'600 40px Inter','#ffcd3c','left',k);if(src)txt('Sumber: '+src,80,1660,'500 27px Inter','rgba(255,255,255,.72)','left',k)}
const T1=S[1][0]-.2,T2=S[2][0]-.2,T3=S[3][0]-.15,T4=S[4][0]-.25,T5=wt('namanya')-.05,TN=wt('jeffrey'),TE=S[5][1]+.75;
const cam=new THREE.PerspectiveCamera(42,W/H,.1,600);
window.marks={T1,T2,T3,T4,T5,TN,TE,TOTAL};
window.frame=(t)=>{let sc;
 if(t<T1){sc=A;const u=t/T1,z=-62+110*Math.pow(u,1.45),l=ss((u-.45)/.55);apl.position.set(0,1.75+l*l*12,z);apl.rotation.x=-.17*ss((u-.38)/.3);cam.fov=46;cam.position.set(lp(-15,-12.5,u),lp(3.4,2.6,u),lp(-14,24,u));cam.lookAt(0,lp(2.5,11.5,l*l),z+2)}
 else if(t<T2){sc=B;const a=T1,o=wt('tapi')-.05,u=(t-a)/(T2-a),k=ss(u);crates.forEach((c,i)=>{const s=o+[.75,0,1.05][i],q=cl((t-s)/.75);const e=q<1?q*q:1;const bn=q>=1?Math.exp(-(t-s-.75)*7)*Math.abs(Math.sin((t-s-.75)*13))*.09:0;c.piv.rotation.x=(Math.PI/2-.03)*(e-bn);c.cp.material.emissiveIntensity=.5*rg(t,s+.3,s+1.3)});cam.fov=44;const d=lp(11.2,6.3,rg(t,a+.5,T2-.3));cam.position.set(lp(-1.8,.7,k),lp(3.5,2.1,k),d);cam.lookAt(0,lp(1.6,1.25,k),0)}
 else{sc=C;const p=seaG.attributes.position;for(let i=0;i<p.count;i++){const a=seaB[i*3],b=seaB[i*3+2];p.array[i*3+1]=.32*Math.sin(a*.21+t*1.1)+.26*Math.sin(b*.27-t*.9+a*.06)}p.needsUpdate=true;
  own.visible=t>=T4;winM.color.setHex(0xff9a35);cpl.visible=t<T3;eye.visible=eyc.visible=false;redK.intensity=rimR.intensity=0;moon.intensity=2.5;hemi.intensity=.95;lamp.intensity=60;lamp.position.set(3,7.4,7);
  if(t<T3){const u=(t-T2)/(T3-T2),k=ss(u*.9);cpl.position.set(lp(-9,4,u),lp(29,24,u),lp(74,20,u));cpl.rotation.set(.07,Math.PI-.18,.1*Math.sin(u*3));cam.fov=48;cam.position.set(lp(-14,-6,u),lp(35,28,u),lp(98,60,k));cam.lookAt(lp(-2,2,u),lp(12,6,u),lp(18,2,u))}
  else if(t<T4){const u=(t-T3)/(T4-T3),k=ss(u),a=lp(.75,-.42,k),d=lp(34,19.5,ss(u*1.15));cam.fov=44;cam.position.set(3+Math.sin(a)*d,lp(19,8.6,k),2+Math.cos(a)*d);cam.lookAt(3,lp(6.6,9.4,k),1.5)}
  else{const u=(t-T4)/(TOTAL-T4),n=rg(t,TN-.1,TN+.35);cam.fov=42;const d=lp(8.2,5.4,ss(u*1.35));cam.position.set(3+lp(1.6,.25,ss(u*1.3)),lp(5.5,5.7,ss(u*1.3)),7+d);cam.lookAt(3,lp(8.1,7.35,ss(u*1.35)),5);lamp.position.set(3,8.6,5.2);own.rotation.y=lp(3.0,.12,rg(t,T5-.55,TN+.1));moon.intensity=lp(1.3,.18,n);hemi.intensity=lp(.45,.1,n);winM.color.setHex(0xff9a35).lerp(new THREE.Color(0x3a0a04),n);lamp.intensity=lp(12,.25,n);redK.intensity=17*n;rimR.intensity=5*n;const on=rg(t,TN+.05,TN+.22);eye.visible=eyc.visible=on>0;const pl=1+.08*Math.sin(t*5);eye.material.opacity=on;eyc.material.opacity=on;eye.scale.set(.5*on*pl,.2*on*pl,1);eyc.scale.set(.2*on,.05*on,1)}}
 cam.updateProjectionMatrix();r.render(sc,cam);x.globalAlpha=1;x.drawImage(r.domElement,0,0);x.drawImage(vg,0,0);
 x.fillStyle='#c8281e';x.fillRect(80,190,262,54);txt('FAIL ARKIB',211,232,'400 37px Anton','#fff','center');txt('Ilustrasi 3D',1000,228,'500 27px Inter','rgba(255,255,255,.75)','right');
 head(t,.35,T1,'AWAL 2017','Arab Saudi ke Amerika Syarikat','Religion News Service; Middle East Eye');
 const o=wt('tapi');head(t,T1+.1,o,'"BINGKAI GAMBAR"','Tulisan dalam dokumen kargo','Religion News Service; Middle East Eye');head(t,wt('kepingan')-.1,T2,'KAIN DARI KAABAH','Tiga keping','Religion News Service; The New York Times');
 head(t,T2+.1,T3,'PULAU PERSENDIRIAN','Laut Caribbean','The New York Times (Apr 2026)');head(t,T3+.15,wt('tuan')-.05,'ATAS PULAU TU','Berjalur biru putih, kubah emas','The New York Times (Apr 2026)');head(t,wt('masjid')-.15,T4,'"MASJID"','Panggilan tuan pulau tu sendiri','The New York Times (Apr 2026)');
 head(t,T4+.1,T5,'SIAPA TUAN PULAU?','','');
 const nk=rg(t,TN,TN+.25)*(1-rg(t,TE,TE+.3));if(nk>0){txt('JEFFREY',80,390,'400 150px Anton','#f5f0e2','left',nk);txt('EPSTEIN',80,548,'400 150px Anton','#ffcd3c','left',nk);txt('Disabitkan di mahkamah Florida, 2008',84,618,'600 38px Inter','#fff','left',nk);txt('Sumber: rekod mahkamah negeri Florida, Jun 2008',80,1660,'500 27px Inter','rgba(255,255,255,.72)','left',nk)}
 const ek=rg(t,TE+.2,TE+.55);if(ek>0){txt('Tonton cerita penuh',80,370,'600 48px Inter','#fff','left',ek);txt('SIAPAKAH',80,500,'400 118px Anton','#f5f0e2','left',ek);txt('JEFFREY EPSTEIN?',80,632,'400 118px Anton','#ffcd3c','left',ek);x.globalAlpha=ek;x.fillStyle='#c8281e';x.fillRect(80,1420,920,130);txt('EPISOD 1  |  KAFE LEMBARAN',540,1508,'400 62px Anton','#fff','center',ek)}
 const c=cap.find(q=>t>=q.a-.05&&t<q.e);if(c&&t<TE){x.font='700 52px Inter';const s=c.w.join(' ');const ws=s.split(' ');const L=[''];for(const q of ws){const n=(L[L.length-1]+' '+q).trim();if(x.measureText(n).width>920)L.push(q);else L[L.length-1]=n}L.forEach((l,i)=>{const y=1480+i*74,m=x.measureText(l).width;x.fillStyle='rgba(0,0,0,.62)';x.fillRect(540-m/2-22,y-54,m+44,74);x.fillStyle='#fff';x.textAlign='center';x.fillText(l,540,y);x.textAlign='left'})}
 const f=Math.max(1-rg(t,0,.35),rg(t,TOTAL-.35,TOTAL));if(f>0){x.globalAlpha=f;x.fillStyle='#000';x.fillRect(0,0,W,H);x.globalAlpha=1}
 return cv.toDataURL('image/jpeg',.93)};
window.ready=document.fonts.load('400 40px Anton').then(()=>document.fonts.load('700 40px Inter')).then(()=>{label.needsUpdate=true;return 1});
