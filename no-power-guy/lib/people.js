import {THREE,clamp,lerp,ss,hash,h2,rng,rbox,prep,tint,tex,canvasTex,mk,mergeGeometries,fbm} from './core.js';
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
const shade=(c,k)=>{const q=new THREE.Color(c);const h={};q.getHSL(h);q.setHSL(h.h,h.s,clamp(h.l*k));return '#'+q.getHexString();};

// ---------- clothes: one sheet per person, painted flat, sizes in blocks
function sheet(o,U){const c=mk(8*U,4*U),x=c.getContext('2d');x.scale(U,U);
 const {top,pants,shoe='#3a3230',skin,style='jumper',trim=shade(top,.7),sleeve=1.45}=o;
 x.fillStyle=skin;x.fillRect(0,0,8,4);
 const cloth=(X,Y,w,h,col,t='weave')=>{x.save();x.beginPath();x.rect(X,Y,w,h);x.clip();x.fillStyle=col;x.fillRect(X,Y,w,h);x.globalCompositeOperation='multiply';x.globalAlpha=.85;const T=tex(t).canvas,k=t==='knit'?1.0:1.6;for(let a=X;a<X+w;a+=k)for(let b=Y;b<Y+h;b+=k)x.drawImage(T,a,b,k,k);x.restore();
  let g=x.createLinearGradient(X,0,X+w,0);g.addColorStop(0,'rgba(20,10,40,.28)');g.addColorStop(.13,'rgba(20,10,40,0)');g.addColorStop(.87,'rgba(20,10,40,0)');g.addColorStop(1,'rgba(20,10,40,.28)');x.fillStyle=g;x.fillRect(X,Y,w,h);
  g=x.createLinearGradient(0,Y,0,Y+h);g.addColorStop(.6,'rgba(20,10,40,0)');g.addColorStop(1,'rgba(20,10,40,.25)');x.fillStyle=g;x.fillRect(X,Y,w,h);};
 const crease=(a,b,c2,d,e,f)=>{x.lineCap='round';x.lineWidth=.035;x.strokeStyle='rgba(20,8,35,.34)';x.beginPath();x.moveTo(a,b);x.quadraticCurveTo(c2,d,e,f);x.stroke();x.lineWidth=.022;x.strokeStyle='rgba(255,255,255,.26)';x.beginPath();x.moveTo(a,b+.035);x.quadraticCurveTo(c2,d+.035,e,f+.035);x.stroke();};
 const stitch=(a,b,c2,d,col='rgba(255,255,255,.55)')=>{x.lineWidth=.018;x.strokeStyle='rgba(20,8,35,.35)';x.beginPath();x.moveTo(a,b+.03);x.lineTo(c2,d+.03);x.stroke();x.strokeStyle=col;x.setLineDash([.06,.04]);x.beginPath();x.moveTo(a,b);x.lineTo(c2,d);x.stroke();x.setLineDash([]);};
 const T=style==='jumper'?'knit':'weave';
 for(const [X,w] of [[0,2],[2,2],[4,1]]){cloth(X,0,w,2,top,T);x.fillStyle=trim;x.globalAlpha=.8;x.fillRect(X,1.8,w,.2);x.globalAlpha=1;for(let i=0;i<w*14&&style==='jumper';i++){x.fillStyle='rgba(0,0,0,.2)';x.fillRect(X+i/14,1.8,.022,.2);}
  stitch(X,1.77,X+w,1.77);crease(X+.05,1.55,X+w*.3,1.7,X+w*.55,1.58);crease(X+w*.55,1.68,X+w*.8,1.72,X+w*.97,1.6);crease(X+.05,.35,X+.2,.5,X+.18,.7);if(w>1)crease(X+w-.05,.35,X+w-.2,.5,X+w-.18,.72);}
 cloth(5,0,2,1,top,T);
 // neck
 x.fillStyle=trim;x.beginPath();x.ellipse(1,0,.48,.3,0,0,7);x.fill();x.fillStyle=skin;x.beginPath();x.ellipse(1,-.03,.38,.22,0,0,7);x.fill();
 if(style==='jacket'){x.fillStyle='rgba(20,8,35,.5)';x.fillRect(.98,.2,.04,1.8);stitch(.9,.25,.9,1.8);stitch(1.1,.25,1.1,1.8);x.fillStyle='#d8c890';for(let i=0;i<4;i++){x.beginPath();x.arc(1.05,.45+i*.38,.05,0,7);x.fill();}
  for(const a of [.2,1.25]){x.fillStyle='rgba(255,255,255,.08)';x.fillRect(a,1.05,.55,.5);x.strokeStyle='rgba(20,8,35,.4)';x.lineWidth=.03;x.strokeRect(a,1.05,.55,.5);stitch(a+.05,1.1,a+.5,1.1);}}
 if(style==='apron'||style==='dungarees'){const a=style==='apron'?'#ece4d2':pants;for(const X of [0]){cloth(X+.3,.62,1.4,1.38,a);stitch(.36,.69,1.64,.69);stitch(.36,.69,.36,2);stitch(1.64,.69,1.64,2);x.strokeStyle=a;x.lineWidth=.2;x.beginPath();x.moveTo(.42,.68);x.lineTo(.42,0);x.moveTo(1.58,.68);x.lineTo(1.58,0);x.stroke();x.fillStyle='#d9b45a';for(const b of[.42,1.58]){x.beginPath();x.arc(b,.68,.07,0,7);x.fill();}
   x.strokeStyle='rgba(20,8,35,.4)';x.lineWidth=.03;x.strokeRect(.68,1.05,.64,.5);stitch(.72,1.11,1.28,1.11);
   x.lineWidth=.2;x.strokeStyle=a;x.beginPath();x.moveTo(2.4,0);x.lineTo(3.5,1.5);x.moveTo(3.6,0);x.lineTo(2.5,1.5);x.stroke();if(style==='dungarees'){cloth(2,1.4,2,.6,a);cloth(4,1.4,1,.6,a);stitch(2,1.45,4,1.45);}}}
 if(style==='stripe')for(const X of[0,2,4])for(let i=0;i<4;i++){x.fillStyle=trim;x.globalAlpha=.75;x.fillRect(X,.4+i*.36,X===4?1:2,.15);x.globalAlpha=1;}
 // arms
 for(const X of[0,1]){cloth(X,2,1,sleeve,top,T);if(style==='stripe')for(let i=0;i<3;i++){x.fillStyle=trim;x.globalAlpha=.75;x.fillRect(X,2.35+i*.36,1,.15);x.globalAlpha=1;}
  x.fillStyle=trim;x.fillRect(X,2+sleeve-.14,1,.14);stitch(X,2+sleeve-.17,X+1,2+sleeve-.17);x.fillStyle='rgba(60,20,20,.28)';x.fillRect(X,2+sleeve,1,.05);
  crease(X+.08,2.88,X+.4,3.0,X+.9,2.9);crease(X+.2,3.08,X+.5,3.14,X+.95,3.04);crease(X+.05,2.2,X+.3,2.32,X+.5,2.24);}
 // legs
 for(const X of[2,3]){cloth(X,2,1,1.62,pants);stitch(X,3.53,X+1,3.53);crease(X+.05,2.95,X+.4,3.08,X+.9,2.96);crease(X+.2,3.14,X+.6,3.2,X+.95,3.1);crease(X+.05,2.12,X+.35,2.3,X+.6,2.2);if(X===3){x.fillStyle='rgba(20,8,35,.25)';x.fillRect(3.48,2,.03,1.55);stitch(3.44,2,3.44,3.5);}
  x.fillStyle=shoe;x.fillRect(X,3.6,1,.4);x.fillStyle='#e9e2d4';x.fillRect(X,3.88,1,.12);x.fillStyle='rgba(0,0,0,.3)';x.fillRect(X,3.6,1,.035);if(X===2){x.fillStyle='#eee5d5';for(let i=0;i<2;i++)x.fillRect(2.25,3.69+i*.08,.5,.035);}}
 x.fillStyle=pants;x.fillRect(7,2,1,1);x.fillStyle='#4a4038';x.fillRect(6,2,1,1);
 if(o.patch){x.save();x.translate(1.52,1.36);x.rotate(.12);x.fillStyle=o.patch;x.fillRect(-.24,-.22,.48,.44);x.strokeStyle='#2e2438';x.lineWidth=.03;x.setLineDash([.07,.05]);x.strokeRect(-.2,-.18,.4,.36);x.restore();x.setLineDash([]);}
 const t=canvasTex(c,true,false);return t;}
const R={ // side order: +x -x top bottom front back ; [x,y,w,h] in blocks, y down
 torso:[[4,0,1,2],[4,0,1,2],[5,0,2,1],[7,2,1,1],[0,0,2,2],[2,0,2,2]],
 armU:[[1,2,1,1],[1,2,1,1],[5,0,1,1],[5,0,1,1],[0,2,1,1],[0,2,1,1]],
 armL:[[1,3,1,1],[1,3,1,1],[5,0,1,1],[6,1,1,1],[0,3,1,1],[0,3,1,1]],
 legU:[[3,2,1,1],[3,2,1,1],[7,2,1,1],[7,2,1,1],[2,2,1,1],[2,2,1,1]],
 legL:[[3,3,1,1],[3,3,1,1],[7,2,1,1],[6,2,1,1],[2,3,1,1],[2,3,1,1]]};
function part(w,h,d,kind,b){const g=rbox(w*b,h*b,d*b,.055*b,.5,2);const p=g.attributes.position,N=p.count,per=N/6,uv=g.attributes.uv,u1=uv.clone();
 for(let i=0;i<N;i++){const s=Math.floor(i/per),x=p.getX(i)/(w*b)+.5,y=p.getY(i)/(h*b)+.5,z=p.getZ(i)/(d*b)+.5;let u,v;
  if(s===0){u=1-z;v=y;}else if(s===1){u=z;v=y;}else if(s<=3){u=x;v=z;}else if(s===4){u=x;v=y;}else{u=1-x;v=y;}
  const r=R[kind][s];uv.setXY(i,(r[0]+.012+u*(r[2]-.024))/8,1-(r[1]+.012+(1-v)*(r[3]-.024))/4);}
 g.setAttribute('uv1',u1);tint(g,'#fff');return g;}
const geoCache={};const G=(b)=>geoCache[b]||(geoCache[b]={torso:part(2,2,1,'torso',b),armU:part(.985,1.06,.985,'armU',b),armL:part(.97,1.06,.97,'armL',b),legU:part(.985,1.06,.985,'legU',b),legL:part(.975,1.06,.975,'legL',b),head:headGeo(b)});
const HR=.625,HH=1.1;
function headGeo(b){const pts=[];const r=.13;const n=6;pts.push(new THREE.Vector2(.0001,-HH/2));for(let i=0;i<=n;i++){const a=-Math.PI/2+i/n*Math.PI/2;pts.push(new THREE.Vector2(HR-r+Math.cos(a)*r,-HH/2+r+Math.sin(a)*r));}for(let i=0;i<=n;i++){const a=i/n*Math.PI/2;pts.push(new THREE.Vector2(HR-r+Math.cos(a)*r,HH/2-r+Math.sin(a)*r));}pts.push(new THREE.Vector2(.0001,HH/2));
 const g=prep(new THREE.LatheGeometry(pts,40),3,2);g.scale(b,b,b);return tint(g,'#fff');}

// ---------- hair: locks that lie along the skull
const sp=(v,e)=>Math.sign(v)*Math.pow(Math.abs(v),e);
const skull=(ph,az,k)=>{const s=sp(Math.sin(ph),.42),c=sp(Math.cos(ph),.42);return V(Math.sin(az)*s*(HR+.05)*k,c*(HH/2+.05)*k,Math.cos(az)*s*(HR+.05)*k);};
function lock(az,p0,p1,w,lift,seed,k=1.03,drop=0){const S=7,Q=8,pos=[],uv=[],idx=[];const r=rng(seed);const sw=(r()-.5)*.35;
 for(let i=0;i<=S;i++){const s=i/S;const A=az+sw*s*s;let ph=lerp(p0,p1,s);const c=skull(ph,A,k+lift*s*s+.03*Math.sin(s*3.1));c.y-=drop*s*s;const n=V(Math.sin(A),.0,Math.cos(A)).multiplyScalar(Math.sin(ph)).add(V(0,Math.cos(ph),0)).normalize();const side=V(Math.cos(A),0,-Math.sin(A));
  const taper=lerp(1,.34,s*s)*(s>.93?.55:1)*(i===0?.7:1);const W=w*.5*taper,Th=.085*lerp(1,.6,s)*(i===S||i===0?.4:1);
  for(let q=0;q<=Q;q++){const a=q/Q*Math.PI*2;const v=c.clone().addScaledVector(side,Math.cos(a)*W).addScaledVector(n,Math.sin(a)*Th);pos.push(v.x,v.y,v.z);uv.push(q/Q*.35+seed*.13,s*.5);}}
 for(let i=0;i<S;i++)for(let q=0;q<Q;q++){const a=i*(Q+1)+q,b=a+Q+1;idx.push(a,b,a+1,b,b+1,a+1);}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();
 // make sure it's not inside out
 const P=g.attributes.position,Nn=g.attributes.normal;const m=Math.floor(S/2)*(Q+1)+2;const c0=skull(lerp(p0,p1,.45),az,k);if(V().fromBufferAttribute(Nn,m).dot(V().fromBufferAttribute(P,m).sub(c0))<0){const I=g.index.array;for(let i=0;i<I.length;i+=3){const t=I[i];I[i]=I[i+1];I[i+1]=t;}g.computeVertexNormals();}
 return g;}
function hair(style,cols,b,seed){const L=[],r=rng(seed);const add=(g,c)=>{L.push(tint(prep(g),c));};const col=()=>cols[Math.floor(r()*cols.length)];
 const messy=style==='messy'?1:style==='long'?.25:style==='short'?.35:.4;const hat=style==='under';
 // cap
 {const A=40,B=12,pos=[],uv=[],idx=[];for(let i=0;i<=B;i++)for(let j=0;j<=A;j++){const az=j/A*Math.PI*2-Math.PI;const fr=ss(1.35,.95,Math.abs(az));const end=lerp(style==='long'?2.15:1.62+.3*ss(1.7,2.6,Math.abs(az)),1.02,fr);const v=skull(.001+i/B*end,az,1.0);pos.push(v.x,v.y,v.z);uv.push(j/A*3,i/B);}
  for(let i=0;i<B;i++)for(let j=0;j<A;j++){const a=i*(A+1)+j,c=a+A+1;idx.push(a,c,a+1,c,c+1,a+1);}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();add(g,cols[0]);}
 const lift=()=>.02+messy*(.04+r()*.09);
 if(!hat){const t=new THREE.SphereGeometry(.24,16,8);t.scale(1,.3,1);t.translate(0,(HH/2+.05)*1.075,0);add(t,cols[1]||cols[0]);for(let i=0;i<5;i++)add(lock(i/5*6.283+r()*.4,.05,.85,.5,lift(),r()*99|0,1.09),col());
 for(let i=0;i<8;i++)add(lock(i/8*6.283+.2+r()*.25,.4,1.15,.48,lift(),r()*99|0,1.07),col());}
 for(let i=0;i<12;i++){const az=i/12*6.283+(r()-.5)*.2;const f=Math.abs(((az+Math.PI)%6.283)-Math.PI);if(f<1.0)continue;add(lock(az,.8,1.5+r()*.2,.42,lift(),r()*99|0,1.045),col());}
 if(style==='long')for(let i=0;i<15;i++){const az=1.12+i/14*(6.283-2.24);add(lock(az,1.0,2.25,.40,.05,r()*99|0,1.07,.75+r()*.18),col());}
 else for(let i=0;i<13;i++){const az=1.1+i/12*(6.283-2.2)+(r()-.5)*.1;add(lock(az,1.15,1.6+r()*.12+.18*ss(1.6,2.6,Math.abs(((az+Math.PI)%6.283)-Math.PI)),.36,lift()*.8,r()*99|0,1.035),col());}
 // fringe, stops above the brows
 const F=style==='bun'?6:7;for(let i=0;i<F;i++){const az=(i/(F-1)-.5)*1.95;add(lock(az+(style==='bun'?0:.05),hat?.95:.62,1.21+(r()-.5)*.1,.36,.01+messy*.05,r()*99|0,1.06),col());}
 if(style==='bun'){const g=new THREE.SphereGeometry(.34,18,14);g.scale(1,.85,1);g.translate(0,HH/2+.26,-.22);add(g,cols[1]||cols[0]);const t=new THREE.TorusGeometry(.2,.06,8,20);t.rotateX(1.3);t.translate(0,HH/2+.07,-.18);add(t,'#e5e0d2');}
 if(style==='tails')for(const s of[-1,1]){for(let i=0;i<5;i++){const g=lock(s*1.7+(i-2)*.16,1.1,2.2,.34,.32,i+7,1.15,.55);add(g,col());}}
 const g=mergeGeometries(L.map(g=>{for(const k of Object.keys(g.attributes))if(!['position','normal','uv','color','edge'].includes(k))g.deleteAttribute(k);return g;}));g.scale(b,b,b);return g;}

// ---------- faces: one flat drawing
const LOOK={ // bl/br: brow height, ba: brow angle (+ = worried), lid: upper lid, low: lower lid, m: mouth
 calm:{bh:0,ba:0,lid:.12,low:0,m:'smile',mw:.17},happy:{bh:.05,ba:.05,lid:.05,low:.22,m:'open',mw:.25},laugh:{bh:.06,ba:.1,lid:.42,low:.42,m:'big',mw:.3},sad:{bh:.055,ba:.6,lid:.2,low:0,m:'frown',mw:.17},
 worried:{bh:.07,ba:.3,lid:.05,low:0,m:'wobble',mw:.17},shock:{bh:.13,ba:.12,lid:-.05,low:-.02,m:'o',mw:.12},scared:{bh:.12,ba:.36,lid:-.05,low:.05,m:'grit',mw:.24},brave:{bh:-.05,ba:-.32,lid:.2,low:.12,m:'flat',mw:.16},effort:{bh:-.06,ba:-.36,lid:.3,low:.25,m:'grit',mw:.24},smirk:{bh:.02,ba:-.08,lid:.24,low:.12,m:'smirk',mw:.2},awe:{bh:.12,ba:.12,lid:-.04,low:0,m:'gasp',mw:.16},chew:{bh:.04,ba:.05,lid:.3,low:.35,m:'chew',mw:.16},cry:{bh:.07,ba:.6,lid:.5,low:.35,m:'wail',mw:.2},flatlook:{bh:-.01,ba:0,lid:.36,low:.1,m:'flat',mw:.15},blow:{bh:.08,ba:.1,lid:.3,low:.1,m:'pucker',mw:.07}};
function drawFace(x,N,d,l,gx,gy,blink,glow,cry){x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,N,N);x.translate(N/2,N/2);x.scale(N/1.36,-N/1.0);
 const {iris,brow,skin}=d;const line='#241720';
 // cheeks
 for(const s of[-1,1]){const g=x.createRadialGradient(s*.43,-.2,0,s*.43,-.2,.13);g.addColorStop(0,'rgba(235,80,70,.26)');g.addColorStop(1,'rgba(235,80,70,0)');x.fillStyle=g;x.fillRect(s*.43-.14,-.34,.28,.28);
  if(d.freck)for(let i=0;i<5;i++){x.fillStyle='rgba(120,55,25,.5)';x.beginPath();x.arc(s*(.33+h2(i,2)*.16),-.16-h2(i,5)*.08,.011,0,7);x.fill();}}
 for(const s of[-1,1]){const ex=s*.265,ey=-.03,w=.115*(d.eyeW||1),h=.165*(d.eyeH||1);const lid=Math.max(l.lid,blink),low=blink>.5?Math.max(l.low,.3*blink):l.low;const top=ey+h*(1-lid*1.75),bot=ey-h*(1-low*1.2);
  if(top-bot<.03){x.strokeStyle=line;x.lineWidth=.035;x.lineCap='round';x.beginPath();const yy=ey-h*.2;x.moveTo(ex-w,yy+(l.m==='big'?-.03:.02));x.quadraticCurveTo(ex,yy+(l.m==='big'?.075:-.045),ex+w,yy+(l.m==='big'?-.03:.02));x.stroke();}
  else{x.save();x.beginPath();x.rect(ex-.3,bot,.6,top-bot);x.clip();x.beginPath();x.ellipse(ex,ey,w,h,0,0,7);x.fillStyle='#fbfaf6';x.fill();x.clip();
   const ix=ex+gx*w*.48,iy=ey+gy*h*.42;x.fillStyle=glow>.5?'#ffb51e':iris;x.beginPath();x.ellipse(ix,iy,.079,.108,0,0,7);x.fill();x.fillStyle=glow>.5?'#fff2b0':'rgba(255,255,255,.18)';x.beginPath();x.ellipse(ix,iy-.045,.052,.05,0,0,7);x.fill();
   x.fillStyle=glow>.5?'#fffbe6':'#120c14';x.beginPath();x.ellipse(ix,iy,.043,.064,0,0,7);x.fill();x.fillStyle='#fff';x.beginPath();x.ellipse(ix+.03,iy+.05,.02,.026,0,0,7);x.fill();
   x.fillStyle='rgba(40,20,50,.22)';x.fillRect(ex-w,top-.035,2*w,.04);x.restore();
   x.strokeStyle=line;x.lineWidth=.03;x.lineCap='round';x.beginPath();for(let i=0;i<=12;i++){const a=Math.PI*(i/12);const px=ex+Math.cos(a)*w*1.02,py=Math.min(top,ey+Math.sin(a)*h*1.02);i?x.lineTo(px,py):x.moveTo(px,py);}x.stroke();
   if(d.lash){x.lineWidth=.022;x.beginPath();x.moveTo(ex+s*w,Math.min(top,ey+.03));x.lineTo(ex+s*(w+.05),Math.min(top,ey+.03)+.045);x.stroke();}}
  // brow
  x.save();x.translate(ex,ey+.255+l.bh+(s>0?(l.m==='smirk'?.045:0):0));x.rotate(-s*l.ba);x.fillStyle=brow;const bw=.135,bt=.026*(d.browT||1);x.beginPath();x.moveTo(-bw,-bt);x.quadraticCurveTo(0,bt*1.6,bw,-bt);x.lineTo(bw,bt*.6);x.quadraticCurveTo(0,bt*3.4,-bw,bt*.6);x.closePath();x.fill();x.restore();}
 // mouth
 const my=-.265,w=l.mw;x.strokeStyle='#3a1a1e';x.lineWidth=.027;x.lineCap='round';x.lineJoin='round';const arc=(k)=>{x.beginPath();x.moveTo(-w,my+k*.35);x.quadraticCurveTo(0,my-k,w,my+k*.35);x.stroke();};
 const open=(H,W)=>{x.save();x.beginPath();x.moveTo(-W,my+.05);x.quadraticCurveTo(0,my+.075,W,my+.05);x.quadraticCurveTo(W*.9,my-H,0,my-H);x.quadraticCurveTo(-W*.9,my-H,-W,my+.05);x.closePath();x.fillStyle='#5a1822';x.fill();x.clip();x.fillStyle='#fff';x.fillRect(-W,my+.012,2*W,.06);x.fillStyle='#e8606a';x.beginPath();x.ellipse(0,my-H,W*.6,H*.45,0,0,7);x.fill();x.restore();x.stroke();};
 if(l.m==='smile')arc(.05);else if(l.m==='frown')arc(-.055);else if(l.m==='flat'){x.beginPath();x.moveTo(-w,my);x.lineTo(w,my+.012);x.stroke();}else if(l.m==='smirk'){x.beginPath();x.moveTo(-w*.8,my-.015);x.quadraticCurveTo(w*.5,my-.05,w,my+.06);x.stroke();}
 else if(l.m==='wobble'){x.beginPath();x.moveTo(-w,my-.02);x.quadraticCurveTo(-w*.5,my+.05,0,my);x.quadraticCurveTo(w*.5,my-.05,w,my-.01);x.stroke();}
 else if(l.m==='wail'){x.fillStyle='#5a1822';x.beginPath();x.moveTo(-w,my-.1);x.quadraticCurveTo(-w*.8,my+.07,0,my+.07);x.quadraticCurveTo(w*.8,my+.07,w,my-.1);x.quadraticCurveTo(0,my-.045,-w,my-.1);x.closePath();x.fill();x.stroke();}
 else if(l.m==='open')open(.1,w);else if(l.m==='big')open(.15,w);
 else if(l.m==='o'||l.m==='gasp'||l.m==='pucker'){x.fillStyle='#4a1420';x.beginPath();x.ellipse(0,my-.01,w*.75,l.m==='pucker'?.045:.1,0,0,7);x.fill();x.stroke();}
 else if(l.m==='grit'){x.fillStyle='#fff';x.beginPath();x.roundRect(-w,my-.055,2*w,.11,.04);x.fill();x.stroke();x.lineWidth=.014;x.beginPath();x.moveTo(-w,my);x.lineTo(w,my);for(let i=-2;i<3;i++){x.moveTo(i*w*.36,my-.05);x.lineTo(i*w*.36,my+.05);}x.stroke();}
 else if(l.m==='chew'){x.beginPath();x.ellipse(.02,my,w*.7,.03,0.1,3.0,6.4);x.stroke();x.fillStyle='#fff6e2';x.beginPath();x.arc(.15,my+.03,.025,0,7);x.arc(-.1,my-.05,.018,0,7);x.fill();}
 if(cry>0){for(const s of[-1,1]){x.fillStyle='rgba(150,215,255,.85)';x.beginPath();x.ellipse(s*.3,-.19-cry*.08,.03,.045,0,0,7);x.fill();x.fillStyle='#fff';x.beginPath();x.arc(s*.3+.01,-.18-cry*.08,.01,0,7);x.fill();}}
}

let clothN,hairM,skinN;
export class Person{
 constructor(d){this.d=d;const b=this.b=d.b||.25;const g=G(b);this.root=new THREE.Group();
  const map=sheet(d,d.res||160);const nm=tex(d.style==='jumper'?'knit':'weave').normalMap.clone();nm.channel=1;nm.needsUpdate=true;if(d.style==='jumper')nm.repeat.set(2,2);
  const m=this.mat=new THREE.MeshStandardMaterial({map,normalMap:nm,normalScale:new THREE.Vector2(.45,.45),roughness:.93,envMapIntensity:.6});
  this.skinM=new THREE.MeshStandardMaterial({color:d.skin,roughness:.62,envMapIntensity:.6});
  const mesh=(geo,mat,p,x=0,y=0,z=0)=>{const M=new THREE.Mesh(geo,mat);M.position.set(x,y,z);M.castShadow=M.receiveShadow=true;p.add(M);return M;};this.mesh=mesh;
  const grp=(p,x=0,y=0,z=0)=>{const q=new THREE.Group();q.position.set(x,y,z);p.add(q);return q;};this.grp=grp;
  this.hip=grp(this.root,0,2*b,0);this.torso=grp(this.hip);mesh(g.torso,m,this.torso,0,b,0);
  this.neck=grp(this.torso,0,2*b,0);this.head=grp(this.neck,0,(HH/2-.02)*b,0);mesh(g.head,this.skinM,this.head);
  this.sh=[],this.el=[],this.hp=[],this.kn=[];
  for(const s of[-1,1]){const a=grp(this.torso,s*1.5*b,1.74*b,0);mesh(g.armU,m,a,0,-.25*b,0);const e=grp(a,0,-.75*b,0);mesh(g.armL,m,e,0,-.5*b,0);this.sh.push(a);this.el.push(e);
   const h=grp(this.hip,s*.5*b,0,0);mesh(g.legU,m,h,0,-.5*b,0);const k=grp(h,0,-b,0);mesh(g.legL,m,k,0,-.5*b,0);this.hp.push(h);this.kn.push(k);}
  this.hairMat=new THREE.MeshStandardMaterial({vertexColors:true,map:tex('hair').map,normalMap:tex('hair').normalMap,normalScale:new THREE.Vector2(.5,.5),roughness:.62,side:THREE.DoubleSide,envMapIntensity:.7});
  if(d.hair!=='none')mesh(hair(d.hair,d.hairCols,b,d.seed||3),this.hairMat,this.head);
  // face
  const N=this.N=d.faceN||512;const c=mk(N);this.fx=c.getContext('2d');this.ft=canvasTex(c,true,false);this.ft.anisotropy=8;const ang=1.36/(HR+.006);
  const fg=new THREE.CylinderGeometry((HR+.006)*b,(HR+.006)*b,.86*b,32,1,true,-ang/2,ang);// face sheet keeps to the straight side of the drum
  const fu=fg.attributes.uv;for(let i=0;i<fu.count;i++)fu.setY(i,.07+fu.getY(i)*.86);
  this.fm=new THREE.MeshStandardMaterial({map:this.ft,transparent:true,roughness:.6,envMapIntensity:.4,emissive:'#ffb020',emissiveIntensity:0,polygonOffset:true,polygonOffsetFactor:-1});const F=mesh(fg,this.fm,this.head);F.castShadow=false;this.key='';
  if(d.extra)d.extra(this,b);
  this.reset();}
 reset(){this.hip.position.set(0,2*this.b,0);for(const o of[this.hip,this.torso,this.neck,this.head,...this.sh,...this.el,...this.hp,...this.kn])o.rotation.set(0,0,0);this.root.rotation.set(0,0,0);this.root.position.set(0,0,0);this.root.visible=true;}
 at(x,y,z,ry=0){this.root.position.set(x,y,z);this.root.rotation.y=ry;return this;}
 // f: forward swing, o: outward, e: elbow bend, t: twist
 arm(i,f,o=0,e=0,t=0){const s=i?1:-1;this.sh[i].rotation.set(-f,t*s,s*o,'XZY');this.el[i].rotation.set(-e,0,0);return this;}
 leg(i,f,k=0,o=0){const s=i?1:-1;this.hp[i].rotation.set(-f,0,s*o);this.kn[i].rotation.set(k,0,0);return this;}
 crouch(k){const b=this.b;const a=k*1.15;this.leg(0,a,a*1.9);this.leg(1,a,a*1.9);this.hip.position.y=2*b-(2-Math.cos(a)-Math.cos(a*.9))*b;this.hip.position.z=-(Math.sin(a)-Math.sin(a*.9))*b;return this;}
 // the hand's middle goes to a world point; pole says which way the elbow points (torso space)
 reach(i,w,pole=[0,-1,-.4]){this.root.updateMatrixWorld(true);const b=this.b,T=this.torso.worldToLocal(w.clone()).sub(this.sh[i].position);const A=.75*b,B=.82*b;const D=T.length(),d=clamp(D,.2*b,(A+B)*.999);this.short=Math.max(0,D-(A+B));
  const dir=T.clone().normalize();const P=V(...pole);if(!i)P.x*=-1;P.addScaledVector(dir,-P.dot(dir)).normalize();const ca=(A*A+d*d-B*B)/(2*A*d),aa=Math.acos(clamp(ca,-1,1));const E=dir.clone().multiplyScalar(Math.cos(aa)*A).addScaledVector(P,Math.sin(aa)*A);
  const y=E.clone().normalize().negate();const fore=dir.clone().multiplyScalar(d).sub(E).normalize();let z=P.clone().negate();z.addScaledVector(y,-z.dot(y));if(z.lengthSq()<1e-6)z=fore.clone();z.normalize();const x=V().crossVectors(y,z);this.sh[i].quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x,y,z));
  const lf=fore.applyQuaternion(this.sh[i].quaternion.clone().invert());this.el[i].quaternion.setFromUnitVectors(V(0,-1,0),lf);return this;}
 hand(i){this.root.updateMatrixWorld(true);return this.el[i].localToWorld(V(0,-.85*this.b,0));}
 look(ry,rx=0,rz=0){this.neck.rotation.set(rx,ry,rz,'YXZ');return this;}
 walk(ph,amt=1){const b=this.b,a=ph*Math.PI*2;for(const i of[0,1]){const p=a+i*Math.PI,sw=Math.sin(p);this.leg(i,sw*.45*amt,Math.max(0,Math.cos(p))*.75*amt);this.arm(i,-sw*.55*amt,.05,.25*amt);}this.hip.position.y=2*b-Math.abs(Math.sin(a))*.07*b*amt*1.6;this.torso.rotation.y=Math.sin(a)*.08*amt;return this;}
 breathe(t){const s=(this.d.seed||1)*1.7;this.torso.rotation.x+=Math.sin(t*2+s)*.012;this.neck.rotation.z+=Math.sin(t*1.3+s)*.025;return this;}
 face(name,gx=0,gy=0,t=0,o={}){let bl=0;const s=(this.d.seed||1)*.77;const c=(t+s)%2.7;if(c<.13&&!o.noblink)bl=1;if(o.blink!=null)bl=o.blink;const g=o.glow||0,cry=o.cry||0;gx=Math.round(clamp(gx,-1,1)*12)/12;gy=Math.round(clamp(gy,-1,1)*12)/12;const k=[name,gx,gy,bl.toFixed(1),g>.5,cry.toFixed(1)].join();if(k!==this.key){this.key=k;drawFace(this.fx,this.N,this.d.f,LOOK[name],gx,gy,bl,g,cry);this.ft.needsUpdate=true;}return this;}
}

// ---------- who's who
const F=(iris,brow,o={})=>({iris,brow,...o});
const band=(p,b,col)=>{const g=tint(prep(new THREE.TorusGeometry((HR+.075)*b,.07*b,8,40).rotateX(Math.PI/2),6,1),col);p.mesh(g,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.9,normalMap:tex('knit').normalMap}),p.head,0,.27*b,0);};
const badge=(p,b,draw)=>{const c=mk(256),x=c.getContext('2d');x.translate(128,128);x.fillStyle='#ece5d4';x.beginPath();x.arc(0,0,122,0,7);x.fill();x.strokeStyle='#8d7c5c';x.lineWidth=12;x.beginPath();x.arc(0,0,114,0,7);x.stroke();if(draw){x.save();x.scale(1.15,1.15);draw(x);x.restore();}
 const g=new THREE.CylinderGeometry(.27*b,.27*b,.09*b,28);g.rotateX(Math.PI/2);p.badgeSide=p.mesh(g,new THREE.MeshStandardMaterial({color:'#b09c74',roughness:.4,metalness:.5}),p.torso,-.52*b,1.38*b,.52*b);
 p.badgeM=new THREE.MeshStandardMaterial({map:canvasTex(c,true,false),roughness:.5,emissive:'#ffb424',emissiveIntensity:0});const f=p.mesh(new THREE.CircleGeometry(.255*b,28),p.badgeM,p.torso,-.52*b,1.38*b,.572*b);f.castShadow=false;};
export const DEF=(SY)=>({
 hero:{b:.245,res:320,faceN:1024,seed:3,skin:'#d9a27a',top:'#f2a413',trim:'#c9760c',pants:'#4b5570',shoe:'#7d4a35',patch:'#5c7f93',hair:'messy',hairCols:['#4a2d20','#5e3a28','#704831'],f:F('#6a4526','#33201a',{browT:1.35,freck:1}),
  extra(p,b){badge(p,b,null);const m=new THREE.MeshStandardMaterial({vertexColors:true,map:tex('knit').map,normalMap:tex('knit').normalMap,roughness:.95});p.scarfM=m;
   const wrap=[];for(const [y,r,rx] of[[-.03,.66,.05],[-.17,.76,.2]]){const g=new THREE.TorusGeometry(r*b,.145*b,12,40).rotateX(Math.PI/2+rx);g.scale(1.06,1,.98);g.translate(0,y*b,.02*b);wrap.push(tint(prep(g,14,2),'#ffb21a'));}p.mesh(mergeGeometries(wrap),m,p.neckBase=p.grp(p.torso,0,2*b,0));
   p.tail=[];let par=p.grp(p.torso,-.55*b,1.96*b,-.6*b);p.tailRoot=par;for(let i=0;i<6;i++){const g=rbox(.62*b,.44*b,.15*b,.05*b,.25);tint(g,i===4?'#fff0cf':'#ffb21a');p.mesh(g,m,par,0,-.2*b,0);p.tail.push(par);par=p.grp(par,0,-.39*b,0);}
   p.wind=(t,k)=>{p.tail.forEach((q,i)=>{q.rotation.x=(i?0:.12)+k*(i?.22:.9)+Math.sin(t*(3+k*5)-i*.9)*(.05+.17*k);q.rotation.z=(i?0:.12)+Math.sin(t*2.3-i*.7)*(.03+.08*k);});};}},
 fire:{b:.25,seed:5,skin:'#8a5638',top:'#b5452e',trim:'#7d2a1f',pants:'#3c3b48',shoe:'#d9d0c0',style:'jacket',hair:'tails',hairCols:['#1f1518','#2b1c1e','#38242a'],f:F('#4a2a18','#1c1214',{lash:1}),extra:(p,b)=>badge(p,b,SY.fire)},
 ice:{b:.262,seed:8,skin:'#f0cdb2',top:'#7fb2c6',trim:'#e8eef0',pants:'#55606e',shoe:'#30475a',style:'stripe',hair:'short',hairCols:['#d9c9a0','#c7b488','#e6dab6'],f:F('#3f86b0','#b39a68',{eyeH:.95}),extra:(p,b)=>{badge(p,b,SY.ice);const g=[];for(const s of[-1,1]){const q=new THREE.TorusGeometry(.17*b,.024*b,8,26);q.translate(s*.265*b,-.03*b,(HR-.0)*b);g.push(prep(q));}p.mesh(mergeGeometries(g),new THREE.MeshStandardMaterial({color:'#273a48',roughness:.4}),p.head);}},
 bolt:{b:.24,seed:11,skin:'#c58a62',top:'#6b5a8e',trim:'#443762',pants:'#8a7a5e',shoe:'#c9b98c',style:'dungarees',hair:'bun',hairCols:['#7a3420','#8c4027','#63281a'],f:F('#4d7a3a','#5a2718',{lash:1,freck:1}),extra:(p,b)=>badge(p,b,SY.bolt)},
 fly:{b:.255,seed:14,skin:'#5e3a28',top:'#dcd6c8',trim:'#6d8f98',pants:'#48606a',shoe:'#a84f38',style:'jumper',hair:'under',hairCols:['#17110f','#211815','#2b1f1a'],f:F('#5a3a1e','#140e0c',{eyeW:1.05}),extra:(p,b)=>{badge(p,b,SY.fly);const g=[];const cap=new THREE.SphereGeometry((HR+.15)*b,30,14,0,6.283,0,Math.PI/2);cap.scale(1,.68,1);cap.translate(0,.23*b,0);g.push(tint(prep(cap,3,2),'#7a5236'));for(const s of[-1,1]){const f=rbox(.14*b,.62*b,.46*b,.06*b,.3);f.translate(s*(HR+.1)*b,-.08*b,-.02*b);g.push(tint(f,'#6b4630'));const q=new THREE.CylinderGeometry(.2*b,.2*b,.12*b,20).rotateX(Math.PI/2);q.translate(s*.26*b,.47*b,(HR+.02)*b);g.push(tint(prep(q),'#caa24e'));}p.mesh(mergeGeometries(g.map(q=>{q.deleteAttribute('uv1');return q;})),new THREE.MeshStandardMaterial({vertexColors:true,roughness:.6,normalMap:tex('weave').normalMap,side:THREE.DoubleSide}),p.head);const l=[];for(const s of[-1,1]){const q=new THREE.CylinderGeometry(.145*b,.145*b,.14*b,20).rotateX(Math.PI/2);q.translate(s*.26*b,.47*b,(HR+.03)*b);l.push(prep(q));}p.mesh(mergeGeometries(l),new THREE.MeshStandardMaterial({color:'#6fb0bd',roughness:.12,metalness:.3}),p.head);}},
 strong:{b:.225,seed:17,skin:'#e3b08a',top:'#c98a96',trim:'#8f5563',pants:'#5a4a56',shoe:'#e0d6c6',style:'stripe',sleeve:.8,hair:'short',hairCols:['#23202c','#2d2938','#383344'],f:F('#54402e','#1f1b26',{browT:1.6}),extra:(p,b)=>{badge(p,b,SY.strong);band(p,b,'#e9e2d2');}},
 plant:{b:.268,seed:21,skin:'#a86f4a',top:'#6f8a4a',trim:'#48602c',pants:'#7a5a40',shoe:'#4a3526',style:'jacket',hair:'messy',hairCols:['#8a4a22','#a05a2a','#74401d'],f:F('#5a7a30','#6a3517',{freck:1}),extra:(p,b)=>badge(p,b,SY.plant)},
 baker:{b:.325,seed:24,skin:'#e6b896',top:'#8fa6a8',trim:'#6c8486',pants:'#5a5048',style:'apron',hair:'under',hairCols:['#8a8078','#9c9288','#787068'],f:F('#5b6f7a','#6e645c',{browT:1.8}),extra:(p,b)=>{const g=[tint(prep(new THREE.CylinderGeometry(.72*b,.72*b,.36*b,30),4,1),'#f2ecdf')];for(let i=0;i<9;i++){const q=new THREE.SphereGeometry(.34*b,12,10);const a=i/8*6.283,r=i<8?.5:0;q.translate(Math.cos(a)*r*b,.36*b,Math.sin(a)*r*b);g.push(tint(prep(q),'#f4eee2'));}const M=mergeGeometries(g);M.translate(0,.57*b,0);p.mesh(M,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.95,normalMap:tex('weave').normalMap}),p.head);}},
 gran:{b:.29,seed:27,skin:'#b98260',top:'#7c4a5e',trim:'#c9a878',pants:'#4d4450',style:'jumper',hair:'bun',hairCols:['#cfcac4','#bdb7b0','#dedad4'],f:F('#5a4632','#a8a29a',{lash:1,eyeH:.85})},
 miner:{b:.335,seed:31,skin:'#7a4a30',top:'#5f7f86',trim:'#3f5a60',pants:'#8b8172',style:'dungarees',hair:'short',hairCols:['#1b1514','#261d1b','#312623'],f:F('#3e2a1a','#171110',{browT:1.8})},
 mum:{b:.31,seed:35,skin:'#d79c74',top:'#a9b8a0',trim:'#73846a',pants:'#5b5f78',style:'jacket',hair:'long',hairCols:['#432a20','#523426','#38221a'],f:F('#5b4026','#3a241a',{lash:1})},
 kidA:{b:.21,seed:38,skin:'#f1cdb0',top:'#8c9fc0',trim:'#5e7196',pants:'#6a5a4a',style:'stripe',hair:'long',hairCols:['#c26a30','#d37b3d','#a95826'],f:F('#4a8060','#a0521f',{lash:1,freck:1})},
 kidB:{b:.235,seed:42,skin:'#6b4229',top:'#a8b9a4',trim:'#6b7d68',pants:'#46405a',style:'jumper',hair:'short',hairCols:['#120e10','#1d1719','#2a2224'],f:F('#3f2a18','#100c0c',{})}
});
