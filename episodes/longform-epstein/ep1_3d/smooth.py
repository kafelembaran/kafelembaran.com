# world.js (v1, low-poly) -> world2.js (v2, smooth models, textures, soft light)
s=open('world.js').read()
def r(a,b,all=False):
    global s
    assert a in s,a[:90]
    s=s.replace(a,b) if all else s.replace(a,b,1)
def cut(a,b,new):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
r("import * as THREE from 'three';","""import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {mergeGeometries,mergeVertices} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';""")
r("THREE.PCFSoftShadowMap","THREE.PCFShadowMap")
r("roughness:.85,flatShading:true","roughness:.8,flatShading:false")
r("const box=(a,b,c)=>new THREE.BoxGeometry(a,b,c),cyl=(a,b,h,n=14)=>new THREE.CylinderGeometry(a,b,h,n)","const box=(a,b,c,q)=>new RoundedBoxGeometry(a,b,c,4,q??Math.min(Math.min(a,b,c)*.3,.14)),cyl=(a,b,h,n=14)=>new THREE.CylinderGeometry(a,b,h,Math.max(n,36))")
r("ico=(a,d=1)=>new THREE.IcosahedronGeometry(a,d)","ico=(a,d=1)=>new THREE.SphereGeometry(a,20,14)")
r("const glow=","""const envT=(()=>{const p=new THREE.PMREMGenerator(r);const t=p.fromScene(new RoomEnvironment(),.04).texture;return t})();
// smooth value noise
const hsh=(i,j)=>{const q=Math.sin(i*127.1+j*311.7)*43758.5453;return q-Math.floor(q)};
const vn=(a,b)=>{const i=Math.floor(a),j=Math.floor(b),u=ss(a-i),v=ss(b-j);return lp(lp(hsh(i,j),hsh(i+1,j),u),lp(hsh(i,j+1),hsh(i+1,j+1),u),v)};
const fbm=(a,b,o=4)=>{let q=0,k=.5;for(let i=0;i<o;i++){q+=k*vn(a,b);a=a*2.03+7;b=b*2.03+3;k*=.5}return q};
const rep=(t,a,b)=>{t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(a,b);return t};
const grainT=(lo,hi,sc,w=512)=>tex(w,w,(c)=>{const d=c.createImageData(w,w);for(let y=0;y<w;y++)for(let q=0;q<w;q++){const m=(a,b)=>fbm(a*sc,b*sc,5),fx=q/w,fy=y/w,v=lp(lp(m(fx,fy),m(fx+1,fy),1-ss(fx)),lp(m(fx,fy+1),m(fx+1,fy+1),1-ss(fx)),1-ss(fy));const g=lp(lo,hi,cl(v*1.1));const i=(y*w+q)*4;d.data[i]=d.data[i+1]=d.data[i+2]=g;d.data[i+3]=255}c.putImageData(d,0,0)});
const noiseT=grainT(120,255,9);noiseT.colorSpace=THREE.NoColorSpace;const fineT=grainT(90,255,34);fineT.colorSpace=THREE.NoColorSpace;
const wood=(base,planks)=>tex(512,768,(c,w,h)=>{const col=new THREE.Color(base);const pw=w/planks;const d=c.createImageData(w,h);for(let y=0;y<h;y++)for(let q=0;q<w;q++){const k=Math.floor(q/pw),e=(q%pw)/pw,n=fbm(q*.09+k*31,y*.006+k*17,4),g=fbm(q*.5+k*9,y*.018,3);let v=.62+.5*n+.22*g+(hsh(k,3)-.5)*.16;if(e<.02||e>.98)v*=.38;const i=(y*w+q)*4;d.data[i]=cl(col.r**.4545*v)*255;d.data[i+1]=cl(col.g**.4545*v)*255;d.data[i+2]=cl(col.b**.4545*v)*255;d.data[i+3]=255}c.putImageData(d,0,0)});
const glow=""")
# people: capsules
cut("function person(","function palm(","""function person(col,skin=0x8a6248,hat=null){const g=new THREE.Group(),m=M(col),cap=(a,h)=>new THREE.CapsuleGeometry(a,h,8,20);add(g,cap(.24,.5),m,[0,.98,0],[0,0,0],[1.05,1,.75]);for(const s of[-1,1]){add(g,cap(.075,.42),m,[s*.29,.98,.03],[-.12,0,s*.1]);add(g,cap(.1,.5),M(0x1a1c22),[s*.12,.36,0])}add(g,cyl(.07,.08,.12),M(skin),[0,1.42,0]);add(g,new THREE.SphereGeometry(.17,28,20),M(skin),[0,1.6,0],[0,0,0],[.9,1.12,1]);if(hat)add(g,new THREE.SphereGeometry(.195,28,14,0,6.3,0,1.45),M(hat,{roughness:.4}),[0,1.63,0]);return g}
""")
cut("function palm(","function plane(","""const frondT=tex(128,512,(c,w,h)=>{c.clearRect(0,0,w,h);c.strokeStyle='#6f8a4a';c.lineWidth=5;c.beginPath();c.moveTo(w/2,h);c.lineTo(w/2,8);c.stroke();for(let i=0;i<46;i++){const y=h-14-i*10.6,l=Math.sin(Math.PI*Math.pow(i/46,.7))*60+5;for(const s of[-1,1]){c.fillStyle=i%2?'#3d7a45':'#2f6a3b';c.beginPath();c.moveTo(w/2,y);c.quadraticCurveTo(w/2+s*l*.6,y-16,w/2+s*l,y-20);c.quadraticCurveTo(w/2+s*l*.5,y-5,w/2,y+5);c.fill()}}});
const frondG=(()=>{const g=new THREE.PlaneGeometry(.75,2.1,6,14);g.translate(0,1.05,0);const p=g.attributes.position;for(let i=0;i<p.count;i++){const q=p.getX(i),y=p.getY(i),u=y/2.1;p.setXYZ(i,q,.55*Math.sin(u*2.5)-u*u*.75-Math.abs(q)*.35,y*.93)}g.computeVertexNormals();return g})();
const frondM=new THREE.MeshStandardMaterial({map:frondT,alphaTest:.45,side:THREE.DoubleSide,roughness:.75}),trunkM=M(0x7a614a,{bumpMap:rep(noiseT.clone(),1,8),bumpScale:2});
function palm(g,x,y,z,s=1){const q=new THREE.Group(),h=2.5+R(),b=.25+R()*.45;const cu=new THREE.QuadraticBezierCurve3(new THREE.Vector3(0,0,0),new THREE.Vector3(0,h*.55,0),new THREE.Vector3(b,h,0));const tg=new THREE.TubeGeometry(cu,18,.1,12);{const p=tg.attributes.position;for(let i=0;i<p.count;i++){const u=p.getY(i)/h,c=cu.getPoint(cl(u));const k=lp(1.45,.8,cl(u));p.setX(i,c.x+(p.getX(i)-c.x)*k);p.setZ(i,p.getZ(i)*k)}tg.computeVertexNormals()}add(q,tg,trunkM);for(let i=0;i<13;i++){const f=add(q,frondG,frondM,[b,h-.04,0],[(R()-.5)*.5,i/13*6.283+R()*.3,0]);f.scale.setScalar(.8+R()*.25)}q.position.set(x,y,z);q.rotation.y=R()*6;q.scale.setScalar(s);g.add(q)}
""")
# aircraft
cut("function plane(","/* ---- scene A","""function plane(){const g=new THREE.Group();
 const pr=[[0,6.55],[.3,6.48],[.55,6.25],[.76,5.85],[.9,5.35],[.98,4.7],[1,4],[1,2],[1,0],[1,-2],[1,-3.8],[.95,-5],[.82,-6.1],[.62,-7.1],[.38,-8],[.16,-8.6],[0,-8.75]];
 const cv3=new THREE.SplineCurve(pr.map(([a,b])=>new THREE.Vector2(a,b)));const pts=cv3.getSpacedPoints(110).map(p=>new THREE.Vector2(Math.max(0,p.x),p.y));
 const fg=new THREE.LatheGeometry(pts,64);{const p=fg.attributes.position,uv=fg.attributes.uv;for(let i=0;i<p.count;i++){const z=p.getY(i),a=p.getX(i),b=p.getZ(i);const an=Math.atan2(b,a);uv.setXY(i,an/6.2832+.5,(z+8.75)/15.3)}}
 fg.rotateX(Math.PI/2);{const p=fg.attributes.position;for(let i=0;i<p.count;i++){const z=p.getZ(i);if(z<-3.8)p.setY(i,p.getY(i)+Math.pow((-3.8-z)/5,1.5)*.62)}fg.computeVertexNormals()}
 const w=M(0xe4e7ea,{roughness:.34,metalness:.1}),d=M(0x4b545c,{roughness:.4,metalness:.5}),red=M(0xa8301f,{roughness:.4}),dk=M(0x0a0d10,{roughness:.15,metalness:.3});
 add(g,fg,w);
 for(const s of[-1,1])for(let k=0;k<3;k++){const a=.2+k*.27,zz=5.72-k*.17,rr=.8+k*.042;add(g,box(.24,.17,.02,.01),dk,[s*Math.sin(a)*rr,.05+Math.cos(a)*rr*.72,zz],[-.62,s*a*.95,0])}
 for(const s of[-1,1])add(g,box(.02,.09,9.4,.008),red,[s*1.0,.02,-.2]);
 for(const s of[-1,1])add(g,box(.02,1.05,1.25,.01),M(0xcfd4d8,{roughness:.4}),[s*.985,.12,3.1]);
 const wing=(sp,cr,ct,sw,th)=>{const N=26,K=20,P=[],I=[];for(let i=0;i<=N;i++){const u=i/N,c=lp(cr,ct,u)*(u>.96?lp(1,.55,(u-.96)/.04):1),z0=-sw*u;for(let k=0;k<=K;k++){const a=k/K*6.2832,cx=.5*Math.cos(a),y=.5*th*c*Math.sin(a)*(1-.55*(.5-cx)*(1)) ;P.push(sp*u,y+u*u*sp*.055,z0+cx*c)}}for(let i=0;i<N;i++)for(let k=0;k<K;k++){const a=i*(K+1)+k,b=a+K+1;I.push(a,b,a+1,b,b+1,a+1)}const G=new THREE.BufferGeometry();G.setAttribute('position',new THREE.Float32BufferAttribute(P,3));G.setIndex(I);G.computeVertexNormals();return G};
 const wm=w.clone();wm.side=THREE.DoubleSide;const rm=red.clone();rm.side=THREE.DoubleSide;const wg=wing(8.6,3.1,1.0,3.9,.13),tg=wing(3.3,1.6,.7,1.6,.1);
 const en=new THREE.LatheGeometry([[.3,.95],[.4,.98],[.45,.85],[.47,.5],[.45,-.1],[.36,-.7],[.26,-.95],[.12,-1.25],[0,-1.4]].map(([a,b])=>new THREE.Vector2(a,b)),40);en.rotateX(Math.PI/2);
 for(const s of[1,-1]){add(g,wg,wm,[s*.7,-.42,.5],[0,0,0],[s,1,1]);add(g,tg,wm,[s*.15,.72,-7.2],[0,0,0],[s,1,1]);
  for(const x of[3.1,5.6]){const z=2.15-x*.46,y=-.98+x*x*.006;const em=d.clone();em.side=THREE.DoubleSide;add(g,en,em,[s*x,y,z]);add(g,new THREE.TorusGeometry(.4,.055,14,40),M(0xc9ced2,{metalness:.7,roughness:.25}),[s*x,y,z+.93]);add(g,new THREE.CircleGeometry(.38,32),dk,[s*x,y,z+.7]);add(g,new THREE.ConeGeometry(.12,.3,20),d,[s*x,y,z+.82],[Math.PI/2,0,0]);add(g,box(.1,.5,1.3,.04),w,[s*x,y+.5,z-.35])}}
 const fin=add(g,wing(3.2,2.5,1.1,2.1,.1),rm,[0,.75,-6.6],[0,0,Math.PI/2]);
 const L=glow(0xff4030,1.5);L.position.set(9.3,.05,-3.3);const L2=glow(0x60ffb0,1.5);L2.position.set(-9.3,.05,-3.3);const L3=glow(0xffe9c0,2.2);L3.position.set(0,-1.15,5.6);g.add(L,L2,L3);return g}

""")
# desert
r("PlaneGeometry(420,420,90,90)","PlaneGeometry(420,420,240,240)"); r("+R()*1.2))}","+5*fbm(x*.045,z*.045,3)))}")
r("M(0xb98556),[0,-.05,0]","M(0xc08a58,{bumpMap:rep(fineT.clone(),60,60),bumpScale:1.6,roughness:.95}),[0,-.05,0]")
r("M(0x33373d),[0,0,0])","M(0x3a3e44,{bumpMap:rep(fineT.clone(),6,120),bumpScale:1.2}),[0,0,0])")
r("add(A,box(.9,.9,.05)","add(A,box(.9,1.2,.05)")
# warehouse
r("M(0x4b4f52),[0,-.1,0]","M(0x6a6f72,{map:rep(noiseT.clone(),5,5),bumpMap:rep(fineT.clone(),14,14),bumpScale:.8,roughness:.62}),[0,-.1,0]")
r("M([0x5c452e,0x6d5437,0x4a3a2a][i%3])","crM[i%3]"); r("M([0x5c452e,0x775d3e][k%2])","crM[k%2]")
r("const B=new THREE.Scene();","const crM=[0x8a6a44,0xa07c50,0x6f553a].map(c=>new THREE.MeshStandardMaterial({map:wood(c,5),roughness:.85}));\nconst B=new THREE.Scene();")
r("for(let i=0;i<6;i++){c.fillStyle=i%2?'#8f6a40':'#a37c4e';c.fillRect(i*w/6,0,w/6-4,h)}c.fillStyle='#5e4426';c.fillRect(0,0,w,46);c.fillRect(0,h-46,w,46);","c.drawImage(wood(0xb98d58,6).image,0,0);for(const y of[0,h-58]){c.save();c.beginPath();c.rect(0,y,w,58);c.clip();c.translate(0,y+58);c.rotate(-Math.PI/2);c.drawImage(wood(0x9a7244,1).image,0,0,58,w);c.restore();c.fillStyle='rgba(0,0,0,.35)';c.fillRect(0,y?y-5:58,w,5);for(let k=0;k<6;k++){c.fillStyle='#2b241c';c.beginPath();c.arc(w/12+k*w/6,y+29,5,0,7);c.fill()}}c.shadowColor='rgba(0,0,0,.5)';c.shadowBlur=10;")
r("g=new THREE.Group(),m=M(0x80603a),w=1.5","g=new THREE.Group(),m=new THREE.MeshStandardMaterial({map:wood(0xa57d4c,3),roughness:.85}),w=1.5")
r("bumpScale:0","bumpScale:0") if "bumpScale:0" in s else None
# island
r("PlaneGeometry(700,700,110,110)","PlaneGeometry(700,700,200,200)")
r("M(0x10384e,{roughness:.32,metalness:.15})","M(0x0e3a55,{roughness:.2,metalness:.25,bumpMap:seaN,bumpScale:5})")
r("const seaG=","const seaN=rep(noiseT.clone(),46,46);const seaG=")
r("p.needsUpdate=true;","const nn=seaG.attributes.normal;for(let i=0;i<p.count;i++){const a=seaB[i*3],b=seaB[i*3+2],c1=.0672*Math.cos(a*.21+t*1.1),c2=.26*Math.cos(b*.27-t*.9+a*.06);const nx=-c1-c2*.06,nz=-c2*.27,q=1/Math.hypot(nx,1,nz);nn.setXYZ(i,nx*q,q,nz*q)}nn.needsUpdate=true;p.needsUpdate=true;seaN.offset.set(t*.012,t*.02);")
r("PlaneGeometry(70,70,95,95)","PlaneGeometry(70,70,260,260)")
r("const x=p.getX(i)+(R()-.5)*.35,z=p.getZ(i)+(R()-.5)*.35,h=ht(x,z);","const x=p.getX(i),z=p.getZ(i),b0=ht(x,z),fl=ss((Math.hypot(x-3,z-2)-6)/3),h=b0+fl*(fbm(x*.55,z*.55,4)-.45)*1.1*ss((b0+1)/1.6);")
r("c.set(h<.75?0xd8c08e:h<2.1?0x6f675c:h<3?0x4f6b46:0x3f6b43);c.offsetHSL(0,0,(R()-.5)*.04);","{const q=h+(fbm(x*.9,z*.9,3)-.45)*1.3;c.set(0xe0c894).lerp(c2_.set(0x857a6a),ss((q-.7)/.5)).lerp(c2_.set(0x5d7a4a),ss((q-1.7)/.8)).lerp(c2_.set(0x3f6d42),ss((q-2.9)/1.2));c.multiplyScalar(.82+.36*fbm(x*2.6,z*2.6,2))}")
r("const c=new THREE.Color();for(","const c=new THREE.Color(),c2_=new THREE.Color();for(")
r("M(0xffffff,{vertexColors:true})","M(0xffffff,{vertexColors:true,bumpMap:rep(fineT.clone(),9,9),bumpScale:3,roughness:.95})")
cut("for(let i=0,n=0;i<900","[[-3.5,-1.5]","""{const vs=[];for(let k=0;k<4;k++){const L=[];for(let q=0;q<4;q++){let g=new THREE.IcosahedronGeometry(1,9);g.deleteAttribute('uv');g.deleteAttribute('normal');g=mergeVertices(g,1e-4);const p=g.attributes.position,o=k*13+q*5;for(let i=0;i<p.count;i++){const a=p.getX(i),b=p.getY(i),c=p.getZ(i);const n=.84+.32*vn(a*2.6+o,b*2.6+c*1.7)+.2*vn(a*7+o,b*7+c*6)+.1*vn(a*15+c*11,b*15+o);p.setXYZ(i,a*n,b*n,c*n)}const sc=q?.5+R()*.22:.78;g.scale(sc,sc*.88,sc);if(q){const a=q*2.1+R();g.translate(Math.cos(a)*.62,-.12+R()*.34,Math.sin(a)*.62)}g.computeVertexNormals();const cl2=[];const pp=g.attributes.position;for(let i=0;i<pp.count;i++){const h=cl(.42+.45*(pp.getY(i)+.5)+.35*(vn(pp.getX(i)*9+o,pp.getZ(i)*9+pp.getY(i)*8)-.5),.18,1.1);cl2.push(h,h,h*.92)}g.setAttribute('color',new THREE.Float32BufferAttribute(cl2,3));L.push(g)}vs.push(mergeGeometries(L))}
 const pl=[[],[],[],[]];for(let i=0,n=0;i<1400&&n<185;i++){const x=(R()-.5)*46,z=(R()-.5)*38,h=ht(x,z);if(h<2.2||Math.hypot(x-3,z-2)<8.8||(z>7&&Math.abs(x-3)<6&&R()<.6))continue;pl[n%4].push([x,h,z,.75+R()*.8,R()*6]);n++}
 const D=new THREE.Object3D();pl.forEach((L,k)=>{const im=new THREE.InstancedMesh(vs[k],M(0xffffff,{vertexColors:true,roughness:.9}),L.length);L.forEach(([x,h,z,s,a],i)=>{D.position.set(x,h+s*.5,z);D.rotation.set(0,a,0);D.scale.set(s,s*(.85+hsh(i,k)*.3),s);D.updateMatrix();im.setMatrixAt(i,D.matrix);im.setColorAt(i,new THREE.Color([0x4a9a5e,0x5aa862,0x3f8552,0x6a9a50][(i+k)%4]))});im.castShadow=im.receiveShadow=true;im.frustumCulled=false;C.add(im)})}
""")
# building: plaster, arches, columns
r("c.fillRect(0,i*h/8,w,h/8)}});","c.fillRect(0,i*h/8,w,h/8)}c.globalAlpha=.16;c.globalCompositeOperation='multiply';c.drawImage(noiseT.image,0,0,w,h)});const arch=(w,h)=>{const q=new THREE.Shape();q.moveTo(-w/2,0);q.lineTo(w/2,0);q.lineTo(w/2,h-w/2);q.absarc(0,h-w/2,w/2,0,Math.PI,false);q.lineTo(-w/2,0);return q},arE=(w,h,d,b=.03)=>new THREE.ExtrudeGeometry(arch(w,h),{depth:d,bevelEnabled:true,bevelSize:b,bevelThickness:b,bevelSegments:4,curveSegments:28});")
r("add(C,box(1.4,2.4,.1),M(0x3a2417),[3,6.4,4.03]);for(const x of[1.2,4.8])add(C,box(.75,1.3,.08),winM,[x,7.2,4.03])}","""const tr=M(0xf4efe2);add(C,arE(1.75,2.85,.12),tr,[3,5.2,3.98]);add(C,arE(1.35,2.6,.1,.01),new THREE.MeshStandardMaterial({map:rep(wood(0x6a3f22,4),.7,.4),roughness:.6}),[3,5.2,4.06]);
 for(const x of[1.15,4.85]){add(C,arE(1.0,1.75,.1),tr,[x,6.35,3.98]);add(C,arE(.7,1.5,.06,.005),winM,[x,6.45,4.07]);add(C,box(.05,1.45,.05),tr,[x,7.15,4.18]);add(C,box(.7,.05,.05),tr,[x,7.0,4.18])}
 for(const x of[.32,5.68]){add(C,cyl(.2,.22,3.7),tr,[x,7.05,4.1]);add(C,box(.6,.2,.6),tr,[x,5.3,4.1]);add(C,box(.56,.2,.56),tr,[x,8.95,4.1])}
 for(let k=0;k<3;k++)add(C,box(2.4-k*.1,.1,.5),tr,[3,5.24-k*.02,4.55+k*.32]);
 add(C,new THREE.TorusGeometry(1.95,.09,14,60),gd,[3,9.93,1.4],[Math.PI/2,0,0]);add(C,new THREE.SphereGeometry(.17,24,16),gd,[3,11.78,1.4]);}""")
r("SphereGeometry(1.85,30,18,0,6.3,0,1.57)","SphereGeometry(1.85,64,36,0,6.2832,0,1.5708)")
# boat
r("add(b,box(1.6,.7,4.4),M(0xe8e6df),[0,.4,0]);","{const q=new THREE.Shape();q.moveTo(-.7,-2);q.lineTo(.7,-2);q.quadraticCurveTo(.95,.6,0,2.5);q.quadraticCurveTo(-.95,.6,-.7,-2);add(b,new THREE.ExtrudeGeometry(q,{depth:.45,bevelEnabled:true,bevelSize:.14,bevelThickness:.14,bevelSegments:6,curveSegments:24}),M(0xf0eee8,{roughness:.35}),[0,.75,0],[Math.PI/2,0,0])}")
# owner: tailored figure
cut("const own=new THREE.Group();","const sh=new THREE.Shape()","""const own=new THREE.Group();{const k=new THREE.MeshStandardMaterial({color:0x020203,roughness:.95}),V=(a)=>a.map(([p,q])=>new THREE.Vector2(p,q));
 const jac=new THREE.LatheGeometry(new THREE.SplineCurve(V([[.27,.66],[.285,.78],[.262,1.0],[.265,1.15],[.31,1.38],[.345,1.53],[.325,1.64],[.22,1.72],[.115,1.77],[.09,1.82],[.088,1.93]])).getPoints(60),56);add(own,jac,k,[0,0,0],[0,0,0],[1,1,.68]);
 const tube=(P,a,b)=>{const c=new THREE.CatmullRomCurve3(P.map(q=>new THREE.Vector3(...q))),N=30,g=new THREE.TubeGeometry(c,N,1,22),p=g.attributes.position;for(let i=0;i<=N;i++){const o=c.getPointAt(i/N),rr=lp(a,b,i/N)*(i==0||i==N?.6:1);for(let j=0;j<=22;j++){const q=i*23+j;p.setXYZ(q,o.x+(p.getX(q)-o.x)*rr,o.y+(p.getY(q)-o.y)*rr,o.z+(p.getZ(q)-o.z)*rr)}}g.computeVertexNormals();return g};
 for(const s of[1,-1]){add(own,tube([[s*.29,1.6,0],[s*.385,1.42,0],[s*.415,1.18,-.01],[s*.41,.98,.03],[s*.395,.8,.07]],.098,.062),k);add(own,new THREE.SphereGeometry(.105,24,18),k,[s*.3,1.585,0]);add(own,new THREE.SphereGeometry(.058,20,14),k,[s*.393,.74,.08],[0,0,0],[.8,1.35,1]);add(own,tube([[s*.115,.85,0],[s*.13,.5,.01],[s*.135,.1,0]],.135,.092),k);add(own,new THREE.CapsuleGeometry(.07,.17,8,18),k,[s*.14,.06,.07],[Math.PI/2,0,s*-.12])}
 const hd=new THREE.SphereGeometry(.2,48,36),p=hd.attributes.position;for(let i=0;i<p.count;i++){let q=p.getX(i),y=p.getY(i),z=p.getZ(i);const u=cl(-y/.2),w=lp(1,.66,u*u);q*=.86*w;z*=lp(1,.84,u);y*=1.24;if(z>0&&y>-.02&&y<.05)z*=1.01;p.setXYZ(i,q,y,z)}hd.computeVertexNormals();add(own,hd,k,[0,2.09,.015]);for(const s of[1,-1])add(own,new THREE.SphereGeometry(.04,16,12),k,[s*.172,2.08,0],[0,0,0],[.45,1.15,.8]);
 """)
r("[0,1.72,.3])","[0,1.725,.222],[-.1,0,0])"); r("[0,1.71,.305])}","[0,1.715,.232],[-.1,0,0]);for(const s of[1,-1]){const q=new THREE.Shape();q.moveTo(s*.02,-.44);q.lineTo(s*.1,.0);q.lineTo(s*.17,-.1);q.lineTo(s*.12,-.16);q.lineTo(s*.03,-.45);add(own,new THREE.ShapeGeometry(q),new THREE.MeshBasicMaterial({color:0x0b0b0d,side:THREE.DoubleSide}),[0,1.72,.236],[-.1,0,0])}}")
r("ti.lineTo(.05,-.42);ti.lineTo(0,-.5);ti.lineTo(-.05,-.42)","ti.lineTo(.018,-.06);ti.lineTo(.045,-.4);ti.lineTo(0,-.47);ti.lineTo(-.045,-.4);ti.lineTo(-.018,-.06)")
r("eye.position.set(.075,2.04,.24)","eye.position.set(.07,2.11,.225)")
r("eye.scale.set(.5*on*pl,.2*on*pl,1);eyc.scale.set(.2*on,.05*on,1)","eye.scale.set(.42*on*pl,.17*on*pl,1);eyc.scale.set(.15*on,.04*on,1)")
# environment light + soft bloom
r("/* ---- 2D layer ---- */","[[A,.35],[B,.16],[C,.22]].forEach(([q,k])=>{q.environment=envT;q.environmentIntensity=k});\n/* ---- 2D layer ---- */\nconst bl=document.createElement('canvas');bl.width=270;bl.height=480;const bx=bl.getContext('2d');")
r("x.globalAlpha=1;x.drawImage(r.domElement,0,0);","if(sc===C)C.environmentIntensity=t>=T4?lp(.1,.03,rg(t,TN-.1,TN+.35)):.22;x.globalAlpha=1;x.drawImage(r.domElement,0,0);bx.filter='brightness(.8) contrast(1.9) blur(7px)';bx.drawImage(r.domElement,0,0,270,480);x.save();x.globalCompositeOperation='screen';x.globalAlpha=.3;x.imageSmoothingQuality='high';x.drawImage(bl,0,0,W,H);x.restore();")
s=s.replace("r.render(sc,cam);if(sc===C)","r.render(sc,cam);if(sc===C)")
open('world2.js','w').write(s)
# ---- second pass: mood, blocking palm, livery, speed ----
r(",[4,14.6]","")
r("add(g,box(.02,.09,9.4,.008),red,[s*1.0,.02,-.2])","add(g,box(.06,.1,8.0,.01),red,[s*.99,.02,.1])")
cut(" for(const s of[-1,1])add(g,box(.02,1.05,1.25,.01)"," const wing=","")
r("toneMappingExposure=1.25","toneMappingExposure=1.12")
r("[0x4a9a5e,0x5aa862,0x3f8552,0x6a9a50]","[0x3b7050,0x47794f,0x33604a,0x55764a]")
r("moon.intensity=2.5;hemi.intensity=.95;lamp.intensity=60","moon.intensity=1.7;hemi.intensity=.5;lamp.intensity=42")
r("t>=T4?lp(.1,.03,rg(t,TN-.1,TN+.35)):.22","t>=T4?lp(.07,.012,rg(t,TN-.1,TN+.35)):.12")
r("moon.intensity=lp(1.3,.18,n);hemi.intensity=lp(.45,.1,n)","moon.intensity=lp(.8,.1,n);hemi.intensity=lp(.25,.04,n)")
r("lamp.intensity=lp(12,.25,n)","lamp.intensity=lp(8,.05,n)")
r("redK.intensity=17*n","redK.intensity=9*n;redK.color.setHex(0xff1606)")
r("PointsMaterial(","PointsMaterial(")
r("x.globalAlpha=.3;x.imageSmoothing","x.globalAlpha=.2;x.imageSmoothing")
r("im.frustumCulled=false;C.add(im)","im.frustumCulled=false;C.add(im);forest.push(im)")
r("const C=new THREE.Scene();","const forest=[];let shKey='';const C=new THREE.Scene();")
r("own.visible=t>=T4;","{const k=t>=T4?'o'+Math.round(t*30):'i';moon.shadow.autoUpdate=false;if(k!==shKey){moon.shadow.needsUpdate=true;shKey=k}forest.forEach(q=>q.visible=t<T4);sea.visible=t<T4}own.visible=t>=T4;")
s=s.replace("sc=C;const p=seaG.attributes.position;for(let i=0;i<p.count;i++)","sc=C;const p=seaG.attributes.position;if(t<T4)for(let i=0;i<p.count;i++)",1)
open('world2.js','w').write(s)
# ---- third pass ----
r("[.31,1.38],[.345,1.53],[.325,1.64],[.22,1.72],[.115,1.77]","[.31,1.36],[.355,1.5],[.365,1.585],[.32,1.665],[.2,1.725],[.11,1.77]")
r("add(own,new THREE.SphereGeometry(.105,24,18),k,[s*.3,1.585,0]);","")
r("[[s*.29,1.6,0],[s*.385,1.42,0],[s*.415,1.18,-.01],[s*.41,.98,.03],[s*.395,.8,.07]],.098,.062)","[[s*.24,1.6,0],[s*.335,1.53,0],[s*.385,1.36,0],[s*.405,1.14,-.005],[s*.4,.96,.03],[s*.385,.8,.07]],.1,.062)")
r("*(i==0||i==N?.6:1)","*(i==0?.6:1)")
r("SphereGeometry(.058,20,14),k,[s*.393,.74,.08],[0,0,0],[.8,1.35,1]","SphereGeometry(.064,24,18),k,[s*.384,.765,.075],[0,0,0],[.8,1.5,1]")
r("own.add(eye,eyc);","own.add(eye,eyc);eye.material.depthTest=eyc.material.depthTest=false;")
r(" for(const s of[-1,1])add(g,box(.06,.1,8.0,.01),red,[s*.99,.02,.1]);\n","")
r("new THREE.LatheGeometry(pts,64)","new THREE.LatheGeometry(pts,180)")
r("fg.computeVertexNormals()}","fg.computeVertexNormals();const co=[];for(let i=0;i<p.count;i++){const y=p.getY(i),z=p.getZ(i),b=z>-4.6&&z<4.6&&y<-.02&&y>-.14;co.push(...(b?[.55,.035,.02]:[1,1,1]))}fg.setAttribute('color',new THREE.Float32BufferAttribute(co,3))}")
r("add(g,fg,w);","add(g,fg,M(0xe4e7ea,{roughness:.34,metalness:.1,vertexColors:true}));")
r("w==='Jeffrey'||","w==='Jeffrey'||w==='bukan'||")
open('world2.js','w').write(s)
r("[0,1.725,.222],[-.1,0,0]","[0,1.735,.25],[.07,0,0]"); r("[0,1.715,.232],[-.1,0,0]","[0,1.725,.258],[.07,0,0]"); r("[0,1.72,.236],[-.1,0,0]","[0,1.73,.262],[.07,0,0]")
r("r.render(sc,cam);if(sc===C)C.environmentIntensity=t>=T4?lp(.07,.012,rg(t,TN-.1,TN+.35)):.12;","if(sc===C)C.environmentIntensity=t>=T4?lp(.07,.012,rg(t,TN-.1,TN+.35)):.12;r.render(sc,cam);")
open('world2.js','w').write(s)
r("[0,1.735,.25],[.07,0,0]","[0,1.735,.285],[.03,0,0]"); r("[0,1.725,.258],[.07,0,0]","[0,1.725,.291],[.03,0,0]"); r("[0,1.73,.262],[.07,0,0]","[0,1.73,.294],[.03,0,0]")
r("eye.position.set(.07,2.11,.225)","eye.position.set(.07,2.07,.225)")
open('world2.js','w').write(s)
