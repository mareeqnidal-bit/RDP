// the Dark Dragon: dark scales, black wings, red eyes. front is +z, feet on y=0, about 10 tall before scaling
import {THREE,clamp,lerp,ss,hash,rbox,prep,tint,canvasTex,mk,mergeGeometries} from '../../no-power-guy/lib/core.js';
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
export class Dragon{constructor(scene){const root=this.root=new THREE.Group();scene.add(root);const G=(p,x=0,y=0,z=0)=>{const q=new THREE.Group();q.position.set(x,y,z);p.add(q);return q;};
 // scales: rows of overlapping shields
 const S=(()=>{const c=mk(512),x=c.getContext('2d');x.fillStyle='#8a8a8a';x.fillRect(0,0,512,512);for(let r=-1;r<9;r++)for(let i=-1;i<9;i++){const X=i*64+(r&1?32:0),Y=r*64;const g=x.createLinearGradient(0,Y-10,0,Y+84);g.addColorStop(0,'#686868');g.addColorStop(.8,'#f0f0f0');g.addColorStop(1,'#ffffff');x.fillStyle=g;x.strokeStyle='#2c2c2c';x.lineWidth=5;x.beginPath();x.moveTo(X,Y-20);x.lineTo(X,Y+30);x.quadraticCurveTo(X+6,Y+66,X+32,Y+84);x.quadraticCurveTo(X+58,Y+66,X+64,Y+30);x.lineTo(X+64,Y-20);x.fill();x.stroke();}return[canvasTex(c,true),canvasTex(c,false)];})();
 const skin=this.skin=new THREE.MeshStandardMaterial({map:S[0],bumpMap:S[1],bumpScale:2.4,vertexColors:true,roughness:.5,envMapIntensity:1.2,color:new THREE.Color(1.9,1.9,1.9)}),plain=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.5,envMapIntensity:1.1}),horn=this.horn=new THREE.MeshStandardMaterial({color:'#d8c8b0',roughness:.45}),claw=horn,tooth=new THREE.MeshStandardMaterial({color:'#fff4dc',roughness:.4});
 const mesh=(p,g,m,x=0,y=0,z=0)=>{const q=new THREE.Mesh(g,m);q.position.set(x,y,z);q.castShadow=q.receiveShadow=true;p.add(q);return q;};
 const a=new THREE.Color('#33264f'),b=new THREE.Color('#5d4a8c');let sd=1;
 const block=(p,w,h,d,x,y,z,r=.28,m=skin,col)=>{const g=prep(rbox(w,h,d,Math.min(w,h,d)*r,.9,4));const n=g.attributes.normal,P=g.attributes.position,c=new Float32Array(P.count*3),q=new THREE.Color(),f=.9+hash(sd++)*.2;for(let i=0;i<P.count;i++){if(col)q.set(col);else q.copy(a).lerp(b,clamp(.35+n.getY(i)*.6));q.multiplyScalar(f);c.set([q.r,q.g,q.b],i*3);}g.setAttribute('color',new THREE.BufferAttribute(c,3));return mesh(p,g,m,x,y,z);};
 const spike=(p,x,y,z,h,r,rx=0,rz=0,m=horn)=>{const g=new THREE.ConeGeometry(r,h,5);g.translate(0,h/2,0);const q=mesh(p,g,m,x,y,z);q.rotation.set(rx,0,rz);return q;};
 // body
 const B=this.body=G(root,0,3.4,0);this.trunk=G(B);block(this.trunk,3.7,3.5,3.7,0,.1,.9);block(this.trunk,3.3,3.1,3.4,0,-.05,-1.7);for(let i=0;i<4;i++)spike(this.trunk,0,1.55,1.4-i*1.35,1.35-.1*i,.42,-.35);
 const Y=this.belly=G(B,0,-.3,1.2);for(let i=0;i<5;i++)block(Y,2.9-Math.abs(i-2)*.22,.86,.9,0,1.25-i*.66,1.25-Math.abs(i-1.6)*.09,.38,plain,i%2?'#b0506a':'#c25f74');
 const tum=new THREE.SphereGeometry(1,30,22);this.tum=mesh(B,tint(prep(tum,4,3),'#c25f74',0),plain,0,-.5,1.3);this.tum.visible=false;
 // neck, each piece leans a little more
 this.nk=[];let q=G(B,0,1.2,1.7);for(let i=0;i<3;i++){this.nk.push(q);block(q,2.1-i*.2,1.75,2.1-i*.2,0,.65,0);block(q,1.25-i*.1,1.5,.3,0,.6,1.0-i*.08,.4,plain,'#b0506a');spike(q,0,.9,-.95+i*.08,1.1,.34,-1.0);q=G(q,0,1.3,0);}
 const H=this.head=G(q,0,.1,0);this.skull=G(H);
 block(H,3.5,2.1,2.7,0,1.25,.1,.2);block(H,2.5,1.05,2.3,0,.72,2.2,.3);block(H,1.6,.4,1.2,0,1.32,2.45,.4);for(const s of[-1,1]){const n=mesh(H,new THREE.SphereGeometry(.2,14,10),new THREE.MeshStandardMaterial({color:'#12081c',roughness:1}),s*.62,1.1,3.28);n.scale.set(1,.8,.5);block(H,.7,1.0,1.2,s*1.62,.45,.55,.3);
  // horns in three pieces, and fins at the cheeks
  let h=G(H,s*1.15,2.2,-.5);h.rotation.set(-.55,0,-s*.42);for(let i=0;i<4;i++){const g=new THREE.CylinderGeometry(.40-i*.1-.1+(i===3?-.0:.0),.42-i*.1,.95,9);g.translate(0,.46,0);mesh(h,g,horn);h=G(h,0,.88,0);h.rotation.set(-.30,0,s*.16);}
  for(let i=0;i<3;i++)spike(H,s*1.75,1.5-i*.55,-.5,1.3-i*.25,.3,-.6,-s*(1.15+i*.35),plain===horn?horn:skin);}
 this.skin2=skin;H.traverse(o=>{if(o.isMesh&&o.material===skin&&!o.geometry.attributes.color)o.geometry=tint(prep(o.geometry),'#8a3050',0);});
 this.brow=[-1,1].map(s=>{const g=G(H,s*.98,2.02,1.52);block(g,1.55,.46,.62,0,0,0,.25);return g;});
 this.eyeM=new THREE.MeshStandardMaterial({color:'#200408',emissive:'#ff1c28',emissiveIntensity:2.2,roughness:.3});this.eyes=[-1,1].map(s=>{const g=G(H,s*.98,1.52,1.40);mesh(g,new THREE.BoxGeometry(1.3,.92,.2),new THREE.MeshStandardMaterial({color:'#0c0612',roughness:1}),0,0,-.05);const e=mesh(g,rbox(1.02,.70,.3,.16,1,4),this.eyeM,0,0,.06);const p=mesh(g,rbox(.17,.56,.1,.07,1,3),new THREE.MeshStandardMaterial({color:'#0a0206',roughness:.4}),0,0,.2);const h=mesh(g,rbox(.11,.13,.04,.02,1,2),new THREE.MeshBasicMaterial({color:'#fff'}),.1,.15,.25);return{g,e,p,h};});
 // mouth: inside, tongue, teeth, jaw
 this.holeM=new THREE.MeshStandardMaterial({color:'#4a0a20',roughness:1,emissive:'#ff5a10',emissiveIntensity:0});this.hole=mesh(H,new THREE.BoxGeometry(2.1,.5,2.6),this.holeM,0,.2,1.5);this.hole.castShadow=false;const back_=mesh(H,new THREE.BoxGeometry(2.3,2.6,.3),this.holeM,0,-.9,.35);this.throat=back_;back_.visible=false;
 const J=this.jaw=G(H,0,.12,-.1);block(J,2.3,.55,3.5,0,-.30,1.75,.3);block(J,2.5,.8,1.4,0,-.25,.5,.3);this.tongue=mesh(J,rbox(1.1,.16,2.5,.07,1,3),new THREE.MeshStandardMaterial({color:'#ff6a80',roughness:.35}),0,.06,1.8);spike(J,0,-.5,3.1,.7,.25,2.6,0);
 const tt=(p,x,y,z,h,up)=>{const g=new THREE.ConeGeometry(.17,h,4);g.rotateY(.785);if(!up)g.rotateX(Math.PI);mesh(p,g,tooth,x,y,z);};for(let i=0;i<5;i++)tt(H,-.9+i*.45,.06,3.15,i===0||i===4?.72:.42,0);for(const s of[-1,1])for(let i=0;i<4;i++){tt(H,s*1.05,.06,2.7-i*.5,.44,0);tt(J,s*.95,.14,2.5-i*.5,.36,1);}for(let i=0;i<4;i++)tt(J,-.66+i*.44,.14,3.15,.44,1);
 // legs
 this.leg=[];for(const [x,y,z,f] of[[-1.75,-.5,1.5,1],[1.75,-.5,1.5,1],[-1.75,-.7,-1.9,0],[1.75,-.7,-1.9,0]]){const l=G(B,x,y,z);block(l,f?1.2:1.5,f?2.4:2.3,f?1.4:2.3,0,-.6,0);const k=G(l,0,-1.7,f?0:.1);block(k,1.0,1.5,1.1,0,-.25,0);block(k,1.5,.66,1.9,0,-.88,.45,.3);for(let i=0;i<3;i++)spike(k,(i-1)*.46,-1.0,1.25,.62,.18,1.75);this.leg.push({l,k,f});}
 // tail
 this.tl=[];q=G(B,0,-.1,-3.1);for(let i=0;i<7;i++){this.tl.push(q);const w=1.8-i*.22;block(q,w,w,1.75,0,0,-.65);if(i<6)spike(q,0,w*.45,-.6,.9-i*.08,.28,-.5);q=G(q,0,0,-1.35);}{const s=new THREE.Shape();s.moveTo(0,0);s.lineTo(1.0,.7);s.lineTo(0,2.3);s.lineTo(-1.0,.7);s.closePath();const g=new THREE.ExtrudeGeometry(s,{depth:.2,bevelEnabled:true,bevelSize:.06,bevelThickness:.06,bevelSegments:2});g.rotateX(-Math.PI/2);mesh(q,tint(prep(g),'#8a2048',0),plain);}
 // wings: an inner and an outer panel
 const mem=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.62,side:THREE.DoubleSide,emissive:'#3a0616',emissiveIntensity:.35});const pan=(pts,s)=>{const h=new THREE.Shape();pts.forEach((p,i)=>{if(!i)h.moveTo(p[0]*s,p[1]);else if(p.length>2)h.quadraticCurveTo(p[2]*s,p[3],p[0]*s,p[1]);else h.lineTo(p[0]*s,p[1]);});return tint(prep(new THREE.ExtrudeGeometry(h,{depth:.06,bevelEnabled:false,curveSegments:8})),'#4a1236',0);};
 const bone=(p,x0,y0,x1,y1,r0,r1)=>{const L=Math.hypot(x1-x0,y1-y0);const g=new THREE.CylinderGeometry(r1,r0,L,8);g.translate(0,L/2,0);const m=mesh(p,tint(prep(g,1,3),'#4a3a74',0),skin,x0,y0,.03);m.rotation.z=-Math.atan2(x1-x0,y1-y0);mesh(p,tint(prep(new THREE.SphereGeometry(r1*1.25,10,8)),'#5d4a8c',0),skin,x1,y1,.03);};
 this.wing=[-1,1].map(s=>{const w=G(B,s*1.5,1.2,-.1);mesh(w,pan([[0,0],[4.0,2.2],[3.6,-2.2],[0,-2.0,1.7,-.7]],s),mem);bone(w,0,0,s*4.0,2.2,.36,.27);bone(w,s*4,2.2,s*3.6,-2.2,.16,.06);const o=G(w,s*4.0,2.2,0);mesh(o,pan([[0,0],[5.2,1.2],[4.2,-2.4,4.1,-.5],[2.0,-4.2,2.6,-2.3],[-.4,-4.4,.7,-3.2]],s),mem);bone(o,0,0,s*5.2,1.2,.26,.07);bone(o,0,0,s*4.2,-2.4,.18,.06);bone(o,0,0,s*2.0,-4.2,.16,.06);spike(o,0,.1,0,1.1,.22,0,s*.2);return{w,o,s};});
 this.reset();root.visible=false;}
 reset(){const z=(q)=>q.rotation.set(0,0,0);[this.root,this.body,this.head,this.jaw,...this.nk,...this.tl,...this.leg.flatMap(l=>[l.l,l.k])].forEach(z);this.root.scale.setScalar(1);this.body.position.set(0,3.4,0);this.eyeM.emissiveIntensity=2.2;this.head.scale.setScalar(1);this.skin.color.setRGB(1.9,1.9,1.9);this.fat(0);this.neck(.5,-.1,-.15);this.mouth(0);this.brows(0,-.25);this.gaze(0,0);this.look(0,0);this.wings(.1,.15);this.pitch(-.25);this.tail(0,0);}
 at(x,y,z,ry=0,s=.55){this.root.visible=true;this.root.position.set(x,y,z);this.root.rotation.set(0,ry,0,'YXZ');this.root.scale.setScalar(s);return this;}
 pitch(a){this.body.rotation.x=a;this.leg.forEach(l=>l.l.rotation.x=-a);this.p=a;return this.aim();}
 neck(a,b,c,y=0){this.nk.forEach((q,i)=>q.rotation.set([a,b,c][i],y/3,0));this.n=a+b+c;this.ny=y;return this.aim();}
 look(ry,rx=0,rz=0){this.l=[ry,rx,rz];return this.aim();}
 aim(){if(this.l)this.head.rotation.set(this.l[1]-(this.n||0)-(this.p||0),this.l[0]-(this.ny||0),this.l[2],'XYZ');return this;}
 mouth(k){this.jaw.rotation.x=k*.78;this.throat.visible=k>.12;this.throat.scale.y=clamp(k*1.1,.1,1.2);this.throat.position.y=-.9*clamp(k*1.1,.1,1.2)+.35;return this;}
 glow(k){this.holeM.emissiveIntensity=k;return this;}
 brows(d,a){this.brow.forEach((q,i)=>{const s=i?1:-1;q.position.y=2.02+d;q.rotation.z=-s*a;});return this;}
 gaze(x,y,bl=0){const B_=Array.isArray(bl)?bl:[bl,bl];this.eyes.forEach((e,i)=>{const b=B_[i];e.p.position.set(x*.3,y*.1,.2);e.h.position.set(x*.3+.13,y*.1+.16,.25);e.e.scale.y=e.p.scale.y=Math.max(.06,1-b);e.p.visible=e.h.visible=b<.75;});return this;}
 wings(up,sp,fl=0){for(const {w,o,s} of this.wing){w.rotation.set(0,s*(1-sp)*1.15,s*up,'YXZ');o.rotation.set(0,s*(1-sp)*1.1,s*(fl-(1-sp)*.9),'YXZ');}return this;}
 tail(x,y){this.tl.forEach((q,i)=>q.rotation.set(x*(i?1:.6),y,0));return this;}
 legs(f,h=f){this.leg.forEach(l=>{const a=l.f?f:h;l.l.rotation.x=-(this.p||0)+a;l.k.rotation.x=a*.6;});return this;}
 fat(k){this.fk=k;this.trunk.scale.set(1+k*.4,1+k*.2,1+k*.08);this.tum.visible=k>.02;this.tum.scale.set(1.75+k*1.75,1.6+k*1.15,1.5+k*1.5);this.tum.position.set(0,-.35-k*.3,1.75);this.belly.visible=k<.25;return this;}
 sway(t){this.tl.forEach((q,i)=>{q.rotation.y+=Math.sin(t*1.6-i*.5)*.07;});return this;}
 W(q,x,y,z){this.root.updateMatrixWorld(true);return q.localToWorld(V(x,y,z));}
 face(){return this.W(this.head,0,1.1,2.0);}
 maw(){return this.W(this.head,0,0,2.6);}
 nose(){return this.W(this.head,0,1.2,3.4);}
}
