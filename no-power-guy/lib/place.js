import {THREE,clamp,lerp,ss,hash,h2,rng,rbox,prep,tint,tex,canvasTex,mk,mtx,Bin,dress,surface,fbm,mergeGeometries} from './core.js';
// ---- signs, drawn around 0,0, about 170 wide
const poly=(x,p)=>{x.beginPath();p.forEach((q,i)=>i?x.lineTo(...q):x.moveTo(...q));x.closePath();x.fill();};
export const SIGN={
 fire:(x,c='#c8452a')=>{x.fillStyle=c;x.beginPath();x.moveTo(0,-88);x.bezierCurveTo(12,-40,62,-22,56,30);x.bezierCurveTo(52,70,24,84,0,84);x.bezierCurveTo(-30,84,-56,64,-56,26);x.bezierCurveTo(-56,0,-38,-12,-34,-40);x.bezierCurveTo(-18,-28,-14,-16,-14,-4);x.bezierCurveTo(4,-26,6,-56,0,-88);x.fill();x.globalCompositeOperation='destination-out';x.beginPath();x.moveTo(2,18);x.bezierCurveTo(26,38,22,66,0,68);x.bezierCurveTo(-24,66,-22,42,2,18);x.fill();x.globalCompositeOperation='source-over';},
 ice:(x,c='#3f8fb8')=>{x.strokeStyle=c;x.lineWidth=15;x.lineCap='round';for(let i=0;i<6;i++){x.save();x.rotate(i*Math.PI/3);x.beginPath();x.moveTo(0,0);x.lineTo(0,-82);x.moveTo(-24,-70);x.lineTo(0,-46);x.lineTo(24,-70);x.stroke();x.restore();}},
 bolt:(x,c='#7a58b8')=>{x.fillStyle=c;poly(x,[[18,-90],[-48,12],[-6,12],[-22,90],[50,-22],[6,-22],[34,-90]]);},
 fly:(x,c='#4a8590')=>{x.fillStyle=c;for(const s of[-1,1]){x.save();x.scale(s,1);for(let i=0;i<3;i++){x.beginPath();x.moveTo(6,30-i*4+i*6);x.quadraticCurveTo(50,18-i*-16,92-i*20,-46+i*32);x.quadraticCurveTo(76-i*16,34+i*12,8,50+i*8);x.fill();}x.restore();}x.beginPath();x.ellipse(0,38,11,34,0,0,7);x.fill();},
 strong:(x,c='#a8505e')=>{x.fillStyle=c;x.fillRect(-50,-11,100,22);for(const s of[-1,1]){x.beginPath();x.roundRect(s>0?44:-66,-58,22,116,8);x.fill();x.beginPath();x.roundRect(s>0?70:-88,-38,18,76,7);x.fill();}},
 plant:(x,c='#5e8a35')=>{x.strokeStyle=c;x.lineWidth=13;x.lineCap='round';x.beginPath();x.moveTo(0,84);x.quadraticCurveTo(-6,20,0,-20);x.stroke();x.fillStyle=c;for(const [s,y,k] of[[-1,30,1],[1,2,1.05]]){x.beginPath();x.moveTo(0,y);x.bezierCurveTo(s*18*k,y-58*k,s*70*k,y-56*k,s*82*k,y-62*k);x.bezierCurveTo(s*82*k,y-6,s*40*k,y+16,0,y);x.fill();}x.beginPath();x.moveTo(0,-12);x.bezierCurveTo(-30,-42,-12,-74,0,-90);x.bezierCurveTo(12,-74,30,-42,0,-12);x.fill();},
 seven:(x,c='#ffb21a')=>{x.fillStyle=c;x.strokeStyle=c;for(let i=0;i<7;i++){x.save();x.rotate(i*Math.PI*2/7);poly(x,[[-13,-46],[0,-92],[13,-46]]);x.restore();}x.beginPath();x.arc(0,0,36,0,7);x.fill();x.globalCompositeOperation='destination-out';x.beginPath();x.arc(0,0,17,0,7);x.fill();x.globalCompositeOperation='source-over';}
};
export const ORDER=['fire','ice','bolt','seven','fly','strong','plant'];
const GLOW={fire:'#ff6a2a',ice:'#6fd0ff',bolt:'#b48cff',seven:'#ffc23a',fly:'#9fe8e4',strong:'#ff8c98',plant:'#a4e85a'};
export const stonePos=(i)=>{const a=(i-3)*.21;return {x:Math.sin(a)*6.1,z:1.35-Math.cos(a)*6.1,ry:-a};}; // an arc, centre stone at z=-4.75

export function buildPlace(scene){
 const M={};const std=(n,o={},d={})=>dress(new THREE.MeshStandardMaterial({map:tex(n).map,normalMap:tex(n).normalMap,vertexColors:true,roughness:1,...o}),d);
 M.salt=std('salt',{roughness:.72,normalScale:new THREE.Vector2(.9,.9)},{wear:.05,macro:.05});
 M.paver=std('paver',{roughness:.82},{wear:.2,macro:.12});
 M.plaster=std('plaster',{roughness:.97},{wear:.25,macro:.08,dirt:.35});
 M.wood=std('wood',{roughness:.75},{wear:.34,macro:.08,dirt:.15});
 M.basalt=std('basalt',{roughness:.85},{wear:.34,macro:.1,dirt:.0});
 M.tile=std('tile',{roughness:.8},{wear:.2,macro:.12});
 M.cloth=std('weave',{side:THREE.DoubleSide},{wear:.1,macro:.05});
 M.metal=std('metal',{metalness:.55,roughness:.5},{wear:.3,macro:.05});
 M.glass=dress(new THREE.MeshStandardMaterial({color:'#2f4a55',roughness:.08,metalness:.6,envMapIntensity:1.6,vertexColors:true}),{wear:0,macro:0});
 M.leaf=std('weave',{roughness:.7,side:THREE.DoubleSide},{wear:.1,macro:.1});
 const B=new Bin(M);const box=(m,w,h,d,x,y,z,ry=0,c='#fff',o={})=>B.add(m,rbox(w,h,d,o.r??.02,o.tile??1.2,o.seg??2),mtx(x,y,z,o.rx||0,ry,o.rz||0),c,o.vary??.14);
 // ground
 {const g=new THREE.PlaneGeometry(1600,1600,1,1).rotateX(-Math.PI/2);const u=g.attributes.uv;for(let i=0;i<u.count;i++)u.setXY(i,u.getX(i)*1600/3.4,u.getY(i)*1600/3.4);g.setAttribute('edge',new THREE.BufferAttribute(new Float32Array(g.attributes.position.count),1));B.add('salt',g,mtx(0,-.02,0),'#f1e9e2',0);}
 // plaza: a round of old pavers with a kerb
 {const g=new THREE.CircleGeometry(6.6,72).rotateX(-Math.PI/2);const p=g.attributes.position,u=g.attributes.uv;for(let i=0;i<u.count;i++)u.setXY(i,p.getX(i)/2,-p.getZ(i)/2);g.setAttribute('edge',new THREE.BufferAttribute(new Float32Array(p.count),1));B.add('paver',g,mtx(0,.03,-.6),'#f0e2d4',0);
  for(let i=0;i<64;i++){if(i%64>12&&i%64<20)continue;const a=i/64*6.283;box('basalt',.6,.17,.26,Math.cos(a)*6.68,.05,-.6+Math.sin(a)*6.68,-a+Math.PI/2,'#c9c4c0',{r:.045,tile:1.5,vary:.4,rz:(hash(i)-.5)*.02});}}
 // salt blown on to the plaza
 for(let i=0;i<34;i++){const a=hash(i+70)*6.283,r=3.8+hash(i+90)*3;const g=new THREE.SphereGeometry(.3+hash(i)*.5,14,8);g.scale(1.3,.06+hash(i+5)*.06,.7);B.add('salt',prep(g,1,.6),mtx(Math.cos(a)*r,.02,-.6+Math.sin(a)*r,0,a),'#fbf4ee',.05);}
 // the seven stones
 const signs=[];
 for(let i=0;i<7;i++){const s=stonePos(i),r=rng(i+3),lean=(r()-.5)*.03;const g=rbox(1.02,2.55,.46,.06,1.7,3);const p=g.attributes.position;for(let k=0;k<p.count;k++){const y=p.getY(k)/1.275,x=p.getX(k);const tp=y>0?1-.13*y*y:1;p.setX(k,x*tp+(y>.8?(x>0?-.03:.02)*r.length:0));if(y>.9)p.setY(k,p.getY(k)+x*(hash(i)-.5)*.22);}
  B.add('basalt',g,mtx(s.x,1.5,s.z,lean,s.ry,lean),i===3?'#fff6ea':'#ece4e2',.12);box('basalt',1.34,.3,.8,s.x,.14,s.z,s.ry,'#b7b0ac',{r:.05,tile:1.7});box('salt',1.6,.1,1.05,s.x,.04,s.z,s.ry+.03,'#efe6de',{r:.045,tile:2});
  const c=mk(512),x=c.getContext('2d');x.translate(256,256);x.scale(2.35,2.35);SIGN[ORDER[i]](x,'#fff');
  const m=new THREE.MeshStandardMaterial({color:'#15131c',emissive:GLOW[ORDER[i]],emissiveIntensity:0,alphaMap:canvasTex(c,false,false),transparent:true,roughness:.8,polygonOffset:true,polygonOffsetFactor:-2});
  const q=new THREE.Mesh(new THREE.PlaneGeometry(.72,.72),m);const o=new THREE.Vector3(0,.42,.236).applyMatrix4(mtx(s.x,1.5,s.z,lean,s.ry,lean));q.position.copy(o);q.rotation.set(lean,s.ry,lean,'YXZ');q.receiveShadow=true;scene.add(q);signs.push(m);
  if(i===3)q.visible=false,m.userData.mesh=q;}
 // houses
 const house=(x,z,ry,w,h,d,col,sh,roof,o={})=>{const T=mtx(x,0,z,0,ry);const put=(m,W,H,D,px,py,pz,c='#fff',q={})=>B.add(m,rbox(W,H,D,q.r??.025,q.tile??1.3,q.seg??2),new THREE.Matrix4().multiplyMatrices(T,mtx(px,py,pz,q.rx||0,q.ry||0,q.rz||0)),c,q.vary??.14);
  put('plaster',w,h,d,0,h/2,0,col,{r:.06,tile:2.6,vary:.05});put('basalt',w+.1,.42,d+.1,0,.2,0,'#bdb6b0',{r:.05,tile:1.7});
  const win=(px,py,ww,wh,i)=>{const f=d/2;put('glass',ww,wh,.03,px,py,f+.0,'#fff',{r:.004,vary:0});for(const s of[-1,1]){put('wood',.09,wh+.16,.13,px+s*(ww/2+.03),py,f+.04,'#d9cdbb');put('wood',ww+.2,.09,.13,px,py+s*(wh/2+.03),f+.04,'#d9cdbb');}put('wood',.045,wh,.06,px,py,f+.03,'#d9cdbb');put('wood',ww,.04,.06,px,py+.1,f+.03,'#d9cdbb');put('basalt',ww+.34,.08,.26,px,py-wh/2-.1,f+.1,'#d5cec6',{r:.025});
   for(const s of[-1,1]){const op=.12+h2(i,s+3)*.5;put('wood',ww/2+.05,wh+.1,.05,px+s*(ww/2+.08+Math.cos(op)*(ww/4+.02)),py,f+.08+Math.sin(op)*(ww/4),h2(i,7)<.2?'#c98a5a':sh,{ry:-s*op,tile:.9});}
   if(h2(i,11)<.5){put('wood',ww,.16,.2,px,py-wh/2+.05,f+.2,'#8a6a4a');for(let k=0;k<7;k++){const g=new THREE.SphereGeometry(.06+h2(i,k)*.05,8,6);B.add('leaf',prep(g),new THREE.Matrix4().multiplyMatrices(T,mtx(px+(k-3)*ww/7,py-wh/2+.17+h2(k,i)*.05,f+.2)),k%3===1?'#c98a96':'#8a9a5a',.4);}}};
  const n=Math.max(1,Math.round(w/1.7)),fl=h>4.2?2:1;for(let a=0;a<fl;a++)for(let i=0;i<n;i++){const px=(i-(n-1)/2)*w/n;if(a===0&&i===(o.door??0)){put('wood',.98,2.0,.08,px,1.22,d/2+.02,sh,{tile:1});for(const s of[-1,1])put('wood',.13,2.2,.18,px+s*.56,1.25,d/2+.05,'#c9bba6');put('wood',1.25,.15,.2,px,2.32,d/2+.05,'#c9bba6');put('basalt',1.4,.2,.6,px,.1,d/2+.25,'#cfc8c0',{r:.04});put('metal',.05,.05,.1,px+.34,1.2,d/2+.09,'#e9d08a');put('metal',.16,.2,.16,px+.85,2.1,d/2+.18,'#5a5048');put('metal',.05,.05,.22,px+.85,2.25,d/2+.1,'#5a5048');}else win(px,1.75+a*2.35,.78,1.0,i+a*5+Math.round(x*7));}
  // roof: two leaning sheets of tiles, a gutter and a dark gap under the edge
  const rs=Math.atan2(h*.0+1.15,d/2+.3),L=Math.hypot(d/2+.42,1.25);for(const s of[-1,1]){put('tile',w+.6,.14,L,0,h+.55,s*(d/4+.12),roof,{rx:s*rs,tile:1.5,r:.04,vary:.06});put('wood',w+.56,.1,.12,0,h+.0,s*(d/2+.36),'#8a7a66');const g=new THREE.CylinderGeometry(.06,.06,w+.6,8).rotateZ(Math.PI/2);B.add('metal',prep(g,.3,2),new THREE.Matrix4().multiplyMatrices(T,mtx(0,h+.0,s*(d/2+.47))),'#8f9a98');}
  const gb=new THREE.BufferGeometry();const hh=1.12;const vs=[];for(const s of[-1,1]){const X=s*(w/2-.0),a=[X,h-.05,-d/2],b=[X,h-.05,d/2],c=[X,h+hh,0];vs.push(...(s>0?[...b,...a,...c]:[...a,...b,...c]));}gb.setAttribute('position',new THREE.Float32BufferAttribute(vs,3));gb.setAttribute('uv',new THREE.Float32BufferAttribute([0,0,1,0,.5,.5,0,0,1,0,.5,.5],2));gb.computeVertexNormals();gb.setAttribute('edge',new THREE.BufferAttribute(new Float32Array(6),1));B.add('plaster',gb,T,col,.05);
  put('tile',w+.62,.13,.3,0,h+1.2,0,roof,{r:.06,tile:1.5});put('plaster',.5,1.3,.5,w*.28,h+1.2,-d*.18,'#d8cfc4',{r:.04,tile:2});put('basalt',.62,.12,.62,w*.28,h+1.88,-d*.18,'#b7b0ac');};
 const te='#8fb3b0',co='#d99b88',oc='#d6bd8c',wh='#e8e0d6',bl='#8fa3b8';
 house(-4.6,-9.6,.16,4.6,3.1,3.6,te,'#557f86','#a86a58',{door:1});house(.6,-10.6,-.02,4.4,5.4,3.8,co,'#6b8f8c','#8a6a64',{door:0});house(5.6,-9.3,-.2,4.4,3.0,3.4,oc,'#a8604c','#96655a',{door:2});
 house(-9.8,-5.4,.85,4.6,5.2,3.6,wh,'#4f7a80','#9a6456',{door:1});house(10.2,-5.0,-.95,4.6,5.0,3.6,bl,'#c98a5a','#a06a5a',{door:0});
 house(-11.2,1.2,1.5,4.4,3.0,3.4,oc,'#5c7f93','#8f5f55',{door:1});house(11.6,1.4,-1.52,4.4,3.0,3.4,te,'#a8604c','#a86a58',{door:1});
 house(-3.4,-16,.1,5,5.6,4,bl,'#6b8f8c','#8a6a64');house(6.4,-16,-.1,5,6.2,4,wh,'#557f86','#a06a5a');
 // salt cones and a rail with carts, out on the flat
 const cone=(x,z,r,h,s)=>{const g=new THREE.ConeGeometry(r,h,36,9);const p=g.attributes.position;for(let i=0;i<p.count;i++){const a=Math.atan2(p.getZ(i),p.getX(i)),y=p.getY(i)/h+.5;const k=1+(fbm(a/6.283+.5,y*.7,6,3,s)-.5)*.35*(1-y*.6);p.setX(i,p.getX(i)*k);p.setZ(i,p.getZ(i)*k);p.setY(i,p.getY(i)-(y>.99?h*.06:0));}g.computeVertexNormals();B.add('salt',prep(g,r*1.8,h*.4),mtx(x,h/2-.05,z),'#fffaf4',.04);};
 [[-6.5,12,1.6,1.7],[-9.6,15,2.1,2.2],[-4.2,17,1.8,1.9],[7,13.5,1.8,1.9],[10.5,17,2.2,2.3],[4.6,21,2,2.1],[-13,24,2.4,2.5],[14,27,2.6,2.7],[-2,33,2.4,2.5],[8,38,2.6,2.6],[-9,42,2.6,2.6]].forEach((c,i)=>cone(...c,i));
 for(let i=0;i<46;i++)box('wood',1.3,.09,.2,1.9+(hash(i)-.5)*.08,.0,6.6+i*.8,(hash(i+4)-.5)*.1,'#b09a80',{vary:.4});for(const s of[-1,1])box('metal',.07,.1,37,1.9+s*.42,.08,24.8,0,'#c9b8a8',{tile:.8});
 // posts with bunting around the plaza
 const posts=[[-6.3,-2.6],[-6.1,2.5],[-3.1,5.6],[4.5,5.0],[6.5,1.4],[6.2,-3.2]];posts.forEach(([x,z],i)=>{const rz=(hash(i+31)-.5)*.04;box('wood',.13,3.9,.13,x,1.95,z,hash(i),'#a58a6c',{rz,r:.02});box('basalt',.42,.24,.42,x,.1,z,hash(i),'#b7b0ac',{r:.05});box('wood',.5,.08,.08,x,3.55,z,.6*i,'#a58a6c');});
 const rope=(a,b,sag,n,seed)=>{const f=(k)=>new THREE.Vector3(lerp(a[0],b[0],k),lerp(a[1],b[1],k)-sag*4*k*(1-k),lerp(a[2],b[2],k));const cv=new THREE.CatmullRomCurve3([0,.2,.4,.6,.8,1].map(f));B.add('cloth',prep(new THREE.TubeGeometry(cv,30,.012,5),20,1),null,'#8a7a66',0);const ry=Math.atan2(b[0]-a[0],b[2]-a[2])-Math.PI/2;const cs=['#e8e0d6','#8fb3b0','#d99b88','#c9b8d0','#e8e0d6','#a8b98c'];for(let i=0;i<n;i++){const p=f((i+.5)/n);const s=new THREE.Shape();s.moveTo(-.15,0);s.lineTo(.15,0);s.lineTo(0,-.36);const g=new THREE.ShapeGeometry(s,4);B.add('cloth',prep(g,3,3),mtx(p.x,p.y,p.z,(hash(i+seed)-.5)*.7,ry,(hash(i*3+seed)-.5)*.16),cs[(i+seed)%6],.1);}};
 rope([-6.3,3.6,-2.6],[.2,4.6,-8.6],.5,13,1);rope([6.2,3.6,-3.2],[.2,4.6,-8.6],.5,13,2);rope([-6.1,3.6,2.5],[-6.3,3.6,-2.6],.4,9,3);rope([6.5,3.6,1.4],[6.2,3.6,-3.2],.4,8,4);rope([-3.1,3.6,5.6],[-6.1,3.6,2.5],.4,8,5);rope([4.5,3.6,5],[6.5,3.6,1.4],.4,8,6);rope([-3.1,3.6,5.6],[4.5,3.6,5],.6,14,7);
 // things people left out
 const crate=(x,z,ry,s=.55,y=0)=>{for(let k=0;k<3;k++)for(const [a,b] of[[0,1],[0,-1],[1,0],[-1,0]])box('wood',a?.035:s,s/3-.02,a?s:.035,x+Math.cos(ry)*a*s/2+Math.sin(ry)*b*s/2,y+s/6+k*s/3+.03,z-Math.sin(ry)*a*s/2+Math.cos(ry)*b*s/2,ry,'#b5946c',{vary:.4,r:.012});};
 crate(-5.2,-3.2,.3);crate(-5.35,-2.45,-.2,.5);crate(-5.25,-2.95,.5,.45,.57);crate(5.3,-2.6,.2);crate(5.0,3.2,.7,.6);
 for(const [x,z,c] of[[5.65,-1.9,'#e4d9c6'],[5.3,-1.75,'#d8c9b2'],[-4.9,3.4,'#e4d9c6'],[-5.4,3.1,'#cdbfa6'],[-5.6,-1.5,'#e4d9c6']]){const g=new THREE.SphereGeometry(.27,16,12);g.scale(1,1.15,.8);B.add('cloth',prep(g,3,2),mtx(x,.3,z,0,x),c,.1);const q=new THREE.CylinderGeometry(.1,.05,.14,10);B.add('cloth',prep(q,1,.4),mtx(x,.64,z),c,.1);}
 for(const [x,z] of[[-5.7,-3.9],[5.9,-4.0],[5.6,2.6]]){const g=new THREE.CylinderGeometry(.27,.24,.72,18,1);B.add('wood',prep(g,1.4,.7),mtx(x,.38,z),'#a0805c');for(const y of[.15,.6]){const t=new THREE.TorusGeometry(.268,.02,6,22).rotateX(Math.PI/2);B.add('metal',prep(t),mtx(x,y,z),'#8f8a84');}const s=new THREE.SphereGeometry(.25,14,8);s.scale(1,.4,1);B.add('salt',prep(s),mtx(x,.74,z),'#fffaf4');}
 for(const [x,z,k] of[[-2.35,-5.7,1],[2.6,-5.6,1.2],[-4.0,-4.75,.8],[4.3,-4.6,.9]])for(let i=0;i<11;i++){const a=i*2.4,l=(.22+hash(i)*.2)*k;const g=new THREE.ConeGeometry(.045,l,5);g.translate(0,l/2,0);B.add('leaf',prep(g),mtx(x+Math.cos(a)*.08,.05,z+Math.sin(a)*.08,Math.cos(a)*.6,0,-Math.sin(a)*.6),'#8fa06a',.4);}
 for(let i=0;i<60;i++){const a=hash(i+200)*6.283,r=1.8+hash(i+300)*4.6;box('salt',.05+hash(i)*.07,.04,.05+hash(i+9)*.05,Math.cos(a)*r,.045,-.6+Math.sin(a)*r,a,'#fbf4ee',{r:.012,seg:1});}
 // wind pump
 {const X=-7.2,Z=-12.4;for(const [a,b] of[[-1,-1],[1,-1],[1,1],[-1,1]])box('wood',.16,9,.16,X+a*.55,4.5,Z+b*.55,0,'#9a8468',{rx:-b*.07,rz:a*.07});for(let i=0;i<5;i++){box('wood',1.8-i*.22,.1,.1,X,1.4+i*1.6,Z+.75-i*.11,0,'#a58a6c');}
  const g=[];for(let i=0;i<12;i++){const f=rbox(.34,1.35,.03,.01,1);f.translate(0,1.05,0);f.applyMatrix4(mtx(0,0,0,0,.5,0));f.applyMatrix4(mtx(0,0,0,0,0,i/12*6.283));g.push(tint(f,i%4===1?'#d99b88':'#d9d4ca'));}const w=new THREE.Mesh(mergeGeometries(g),M.metal);w.position.set(X,9.2,Z+.8);w.castShadow=true;scene.add(w);scene.userData.wheel=w;}
 // far hills
 for(let i=0;i<26;i++){const a=i/26*6.283+.1,r=260+hash(i)*120;if(Math.abs(Math.sin(a))>.8&&Math.sin(a)>0&&i%2)continue;const h=18+hash(i+8)*34;const g=new THREE.ConeGeometry(60+hash(i+3)*60,h,9,4);const p=g.attributes.position;for(let k=0;k<p.count;k++){p.setX(k,p.getX(k)*(1+(h2(k,i)-.5)*.35));p.setY(k,p.getY(k)+(h2(i,k)-.5)*h*.14);}g.computeVertexNormals();B.add('basalt',prep(g,20,6),mtx(Math.cos(a)*r,h/2-3,Math.sin(a)*r),'#d0b8b0',.1);}
 const ms=B.done(scene);ms.salt.castShadow=false;ms.basalt.castShadow=true;return{signs,M,ms};}

// a loaded salt cart
export function cart(M){const B=new Bin(M),g=new THREE.Group();const box=(m,w,h,d,x,y,z,c,o={})=>B.add(m,rbox(w,h,d,o.r??.02,1.1),mtx(x,y,z,o.rx||0,0,o.rz||0),c,.25);for(const s of[-1,1]){for(let k=0;k<3;k++){box('wood',1.9,.2,.07,0,.18+k*.215,s*.52,'#a88460',{rx:s*.12});box('wood',.07,.2,1.05,s*.93,.18+k*.215,0,'#a88460');}for(const q of[-1,1])box('metal',.06,.72,.04,q*.6,.38,s*.58,'#8f8a84',{rx:s*.12});}
 box('wood',1.95,.12,1.1,0,.03,0,'#8a6a4a');for(const s of[-1,1])for(const q of[-1,1]){const t=new THREE.CylinderGeometry(.24,.24,.1,22).rotateX(Math.PI/2);B.add('metal',prep(t),mtx(s*.55,-.12,q*.48),'#9a948c');const u=new THREE.CylinderGeometry(.07,.07,.16,12).rotateX(Math.PI/2);B.add('metal',prep(u),mtx(s*.55,-.12,q*.5),'#d8b070');}
 const s=new THREE.SphereGeometry(.8,30,14,0,6.283,0,1.57);const p=s.attributes.position;for(let i=0;i<p.count;i++){const k=1+(h2(i%31,3)-.5)*.12;p.setXYZ(i,p.getX(i)*1.12*k,p.getY(i)*.75,p.getZ(i)*.62*k);}s.computeVertexNormals();B.add('salt',prep(s,2,1),mtx(0,.66,0),'#fffaf4');B.done(g);return g;}

// the birthday cake on its table. two pieces: the NO strip and the rest
export function cake(M){const g=new THREE.Group();const B=new Bin(M);B.add('wood',rbox(1.05,.07,.72,.02,1),mtx(0,.62,0),'#c0a07a');for(const a of[-1,1])for(const b of[-1,1])B.add('wood',rbox(.08,.6,.08,.015,1),mtx(a*.44,.3,b*.28),'#a58a6c');
 B.add('cloth',rbox(.92,.012,.8,.005,.4),mtx(0,.662,0),'#8fb3b0',0);B.add('cloth',rbox(.92,.2,.01,.004,.4),mtx(0,.565,.4),'#8fb3b0',0);B.add('cloth',rbox(.86,.022,.62,.01,.6),mtx(0,.678,0),'#f4eee4',0);B.done(g);
 const ic=dress(new THREE.MeshStandardMaterial({map:tex('icing').map,normalMap:tex('icing').normalMap,vertexColors:true,roughness:.5}),{wear:.05,macro:.02}),spg=dress(new THREE.MeshStandardMaterial({map:tex('sponge').map,normalMap:tex('sponge').normalMap,vertexColors:true}),{wear:.05,macro:.02});
 const m2={icing:ic,sponge:spg,metal:M.metal};
 // a slab of cake, w wide with its middle at cx of a whole slab .76 wide, so the writing can be cut through
 const ink=[];const piece=(d,lines,front,bk,w=.76,cx=0)=>{const q=new THREE.Group(),b=new Bin(m2);b.add('sponge',rbox(w,.06,d-.006,.008,.3),mtx(0,.03,0),'#fff',0);b.add('icing',rbox(w-.004,.02,d-.006,.006,.3),mtx(0,.068,0),'#e88a94',0);b.add('sponge',rbox(w,.055,d-.006,.008,.3),mtx(0,.105,0),'#fff',0);b.add('icing',rbox(w,.04,d,.012,.4),mtx(0,.145,0),'#fdf6ee',0);
  const full=w>.7;for(const s of[-1,1])if(full||s===Math.sign(cx))b.add('icing',rbox(.02,.15,d,.008,.4),mtx(s*(w/2+.002),.075,0),'#fdf6ee',0);if(front)b.add('icing',rbox(w+.02,.15,.02,.008,.4),mtx(0,.075,d/2-.008),'#fdf6ee',0);if(bk)b.add('icing',rbox(w+.02,.15,.02,.008,.4),mtx(0,.075,-d/2+.008),'#fdf6ee',0);
  const blob=(x,z,k)=>{const e=new THREE.SphereGeometry(.026,12,9);e.scale(1,.9,1);b.add('icing',prep(e),mtx(x,.168,z),k?'#8fc4c0':'#f2a8ae',.05);};const n=Math.round(d/.052);for(let i=0;i<n;i++)for(const s of[-1,1])if(full||s===Math.sign(cx))blob(s*(w/2-.018),(i+.5)/n*d-d/2,i%2);const N=Math.round(w/.052);for(let i=1;i<N;i++){if(front)blob(-w/2+i*w/N,d/2-.026,i%2);if(bk)blob(-w/2+i*w/N,-d/2+.026,i%2);}
  b.done(q);const TW=.76,td=d-(front?.06:.01),c=mk(1520,Math.round(1520*td/TW)),x=c.getContext('2d');x.textAlign='center';x.textBaseline='middle';x.lineJoin='round';lines.forEach(([t,yy,s])=>{x.font=`${s}px Lilita`;x.save();x.translate(760,yy*c.height);x.rotate(-.02);x.lineWidth=s*.13;x.strokeStyle='#a83a3c';x.strokeText(t,0,6);x.fillStyle='#d9484c';x.fillText(t,0,0);x.lineWidth=s*.022;x.strokeStyle='rgba(255,210,200,.8)';x.strokeText(t,-3,-5);x.restore();});
  const tx=canvasTex(c,true,false);tx.repeat.x=w/TW;tx.offset.x=(cx-w/2+TW/2)/TW;const t=new THREE.Mesh(new THREE.PlaneGeometry(w,td).rotateX(-Math.PI/2),new THREE.MeshStandardMaterial({map:tx,transparent:true,roughness:.35,polygonOffset:true,polygonOffsetFactor:-2}));t.receiveShadow=true;t.position.set(0,.1665,front?-.022:bk?.004:0);q.add(t);ink.push(t);q.position.x=cx;return q;};
 const A=new THREE.Group(),a1=piece(.21,[['NO',.54,330]],false,true,.38,-.19),a2=piece(.21,[['NO',.54,330]],false,true,.38,.19);A.add(a1,a2);const C=piece(.4,[['POWER',.27,350],['GUY',.73,350]],true,false);A.position.set(0,.69,-.2);C.position.set(0,.69,.105);g.add(A,C);g.userData={ink,no:A,bite:a2,rest:C};
 // candle: a one and a three
 const cd=new THREE.Group();const cm=new THREE.MeshStandardMaterial({color:'#7fb2c6',roughness:.4});const cb=(w,h,x,y,ry=0)=>{const m=new THREE.Mesh(rbox(w,h,.022,.007,1),cm);m.position.set(x,y,0);m.rotation.z=ry;m.castShadow=true;cd.add(m);};cb(.024,.13,-.06,.085);cb(.024,.05,-.072,.135,-.8);for(const y of[.028,.085,.142])cb(.07,.024,.035,y);cb(.024,.13,.066,.085);
 cd.userData.tips=[new THREE.Vector3(-.06,.165,0),new THREE.Vector3(.045,.168,0)];cd.position.set(.27,.165,0);cd.scale.setScalar(1.25);A.add(cd);g.userData.candle=cd;return g;}
