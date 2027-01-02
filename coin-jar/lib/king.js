// the Dark King: the rock giant's bones in black stone, with a crown, a cape, spikes and burning eyes
import {THREE,clamp,lerp,ss,hash,prep,tint,rbox,mergeGeometries} from '../../no-power-guy/lib/core.js';
import {Giant} from '../../level-zero/lib/giant.js';
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
export class King extends Giant{constructor(scene,TM){super(scene,TM);const rock=this.M.rock;rock.color.setRGB(1.25,1.25,1.25);
 const a=new THREE.Color('#3c3358'),b=new THREE.Color('#6b5a94'),hot=new THREE.Color('#9a3f9e');
 this.root.traverse(o=>{if(!o.isMesh||o.material!==rock)return;const c=o.geometry.attributes.color,q=new THREE.Color();for(let i=0;i<c.count;i++){const r=c.getX(i),g=c.getY(i),bl=c.getZ(i),moss=clamp((g-bl)*2.2),l=clamp((r+g+bl)/2.0);q.copy(a).lerp(b,l*.9).lerp(hot,moss*.45);c.setXYZ(i,q.r,q.g,q.b);}});
 // the sea things go away: kelp, barnacles, the old mast
 for(const q of this.kelp)q.visible=false;for(const p of[this.torso,this.head,...this.el])for(const c of p.children)if(c.isMesh&&c.material!==rock&&c.material.roughness===.8&&c.material.vertexColors)c.visible=false;
 for(const c of this.torso.children)if(!c.isMesh&&Math.abs(c.position.x+3.1)<.01)c.visible=false;
 this.eyeM.color.set('#200408');this.eyeM.emissive.set('#ff2a3c');
 const gold=new THREE.MeshStandardMaterial({color:'#e8b040',metalness:.75,roughness:.32,envMapIntensity:1.6}),gem=new THREE.MeshStandardMaterial({color:'#ff2050',emissive:'#ff1040',emissiveIntensity:.9,roughness:.15}),horn=new THREE.MeshStandardMaterial({color:'#2a2240',roughness:.45,envMapIntensity:1.1});
 const mesh=(p,g,m)=>{const q=new THREE.Mesh(g,m);q.castShadow=q.receiveShadow=true;p.add(q);return q;};
 const C=this.crown=new THREE.Group();C.position.set(0,3.75,0);this.head.add(C);for(const s of[-1,1]){mesh(C,rbox(4.7,.75,.42,.1,1,3),gold).position.set(0,.25,s*2.0);mesh(C,rbox(.42,.75,4.4,.1,1,3),gold).position.set(s*2.15,.25,0);}
 const spike=(x,z,h)=>{const g=new THREE.ConeGeometry(.58,h,4,1);g.rotateY(Math.PI/4);const q=mesh(C,g,gold);q.position.set(x,.55+h/2,z);q.scale.z=.7;const s=mesh(C,new THREE.SphereGeometry(.2,14,10),gold);s.position.set(x,.62+h,z);};
 for(let i=0;i<5;i++)for(const s of[-1,1])spike(-2.1+i*1.05,s*2.0,i%2?1.5:i===2?2.6:2.0);for(const s of[-1,1])for(let i=0;i<3;i++)spike(s*2.15,-1+i,1.6);
 for(let i=0;i<3;i++){const q=mesh(C,new THREE.OctahedronGeometry(i===1?.36:.24),gem);q.position.set((i-1)*1.3,.25,2.24);q.scale.z=.5;}
 for(const s of[-1,1])for(let i=0;i<4;i++){const h=2.6-i*.4,g=new THREE.ConeGeometry(.45,h,7);g.translate(0,h/2,0);const q=mesh(this.sh[s>0?1:0],g,horn);q.position.set(s*(.1+i*.38),1.0-i*.18,-.5+(i%2)*.7);q.rotation.z=-s*(.15+i*.3);}
 for(const s of[-1,1]){const g=new THREE.TorusGeometry(1.5,.34,10,20,2.2);const q=mesh(this.head,g,horn);q.position.set(s*2.4,2.2,.2);q.rotation.set(0,s>0?0:Math.PI,-.9);}
 // the cape
 {const g=new THREE.PlaneGeometry(10,15,24,24);const p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=7.5-p.getY(i);const k=y/15;p.setXYZ(i,x*(.78+.35*k),7.0-y*(1+.07*Math.sin(x*4.2)*(k>.95?1:0)),-2.4-1.2*k-Math.cos(x*1.9)*.38*k);}g.computeVertexNormals();const m=new THREE.Mesh(tint(prep(g,5,7),'#7a1838',.05),TM.cloth.clone());m.material.side=THREE.DoubleSide;m.castShadow=true;this.torso.add(m);this.cape=m;}
 // glowing cracks in the chest
 this.scar=new THREE.MeshBasicMaterial({color:new THREE.Color(1.7,.12,.55),fog:false});const line=(L,w)=>{for(let i=1;i<L.length;i++){const [a,b]=L[i-1],[c,d]=L[i];const q=new THREE.Mesh(rbox(w*(1-.5*i/L.length),Math.hypot(c-a,d-b)+.05,.05,.02,1,1),this.scar);q.position.set((a+c)/2,(b+d)/2,2.62);q.rotation.z=Math.atan2(-(c-a),d-b);this.torso.add(q);}};line([[0,4.0],[-.5,4.7],[-1.1,4.6],[-1.6,5.3],[-2.3,5.5]],.17);line([[0,4.0],[.6,4.5],[1.0,5.2],[1.8,5.1],[2.3,5.7]],.17);line([[0,4.0],[-.4,3.3],[-1.2,3.1],[-1.5,2.5]],.15);line([[0,4.0],[.5,3.4],[.4,2.8],[1.1,2.3]],.15);line([[1.0,5.2],[.8,5.8]],.10);line([[-1.2,3.1],[-1.9,3.3]],.10);
 // the frost, and the tooth that gets knocked out
 const ice=new THREE.MeshStandardMaterial({color:'#c8efff',roughness:.08,emissive:'#4aa8e0',emissiveIntensity:.35,transparent:true,opacity:.86,envMapIntensity:1.8,flatShading:true});this.frost=new THREE.Group();this.head.add(this.frost);for(let i=0;i<26;i++){const h=.6+hash(i)*1.3,g=new THREE.ConeGeometry(.17+hash(i+4)*.17,h,6);g.rotateX(Math.PI);g.translate(0,-h/2,0);const q=new THREE.Mesh(g,ice);q.position.set((hash(i+8)-.5)*4.4,i<14?2.2:.75,2.25+hash(i+7)*.3);this.frost.add(q);}for(let i=0;i<8;i++){const q=new THREE.Mesh(new THREE.IcosahedronGeometry(.6+hash(i+40)*.6,0),ice);q.position.set((hash(i+50)-.5)*4.4,3.3+hash(i+20)*.7,1.6);q.scale.z=.6;this.frost.add(q);}
 this.teeth=this.head.children.filter(c=>c.isMesh&&Math.abs(c.position.z-1.62)<.001&&Math.abs(c.position.y-.36)<.001);
 this.rock0=rock.color.clone();this.rockM=rock;this.reset();}
 reset(){super.reset();if(!this.rock0)return;this.root.scale.setScalar(1);this.frost.visible=false;this.rockM.color.copy(this.rock0);this.teeth.forEach(t=>t.visible=true);this.crown.position.set(0,3.75,0);this.crown.rotation.set(0,0,0);this.cape.visible=true;this.head.scale.set(1,1,1);this.eyeM.emissiveIntensity=2.2;this.eyeM.emissive.set('#ff2a3c');}
 // a wide mouth lifts the head, or the jaw would sink into the chest
 mouth(k){this.jaw.rotation.x=k*.46;if(!this.hole){this.hole=this.head.children.find(c=>c.isMesh&&c.material.color&&c.material.color.getHexString()==='2a1224');this.holeM=this.hole.material=new THREE.MeshStandardMaterial({color:'#1a0420',roughness:1,emissive:'#8a10c0',emissiveIntensity:0});this.hy=this.head.position.y;}const w=Math.max(0,k-.35);this.head.position.y=this.hy+w*1.9;this.jaw.position.y=.55-w*.55;this.hole.scale.y=1+w*1.3;this.hole.position.y=.45-w*.75;this.holeM.emissiveIntensity=w*.9;return this;}
 ice(k){this.frost.visible=k>.01;this.frost.scale.setScalar(1);this.frost.children.forEach((q,i)=>q.scale.setScalar(clamp(k*1.6-hash(i)*.6)));this.rockM.color.copy(this.rock0).lerp(new THREE.Color(2.0,3.2,4.4),k*.7);}
 face(){this.root.updateMatrixWorld(true);return this.head.localToWorld(V(0,1.3,2.4));}
}
