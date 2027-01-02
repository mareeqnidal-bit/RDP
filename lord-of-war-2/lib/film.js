// Lord of War: the stage, the light and the camera. what happens in each shot is in shots.js
import {THREE,clamp,lerp,ss,back,hash,setAniso,mk,wob} from '../../no-power-guy/lib/core.js';
import {Person} from '../../no-power-guy/lib/people.js';
import * as FX from '../../no-power-guy/lib/fx.js';
import {buildTown,sea,Num,Counter,Rain,Chain,anchor,crab,board,boat,WY} from '../../level-zero/lib/town.js';
import {Titan,DarkKing,twins} from './giants.js';
import {CAST} from './cast.js';
import {makeShots} from './shots.js';
import {warSet} from './war.js';
import {props} from '../../level-zero/lib/props.js';
const V=(x,y,z)=>new THREE.Vector3(x,y,z);
export const W=1080,H=1920;
export async function makeFilm(words,DUR){
 await new FontFace('Lilita','url(/no-power-guy/vendor/lilita-one-latin-400-normal.woff2)').load().then(x=>document.fonts.add(x));
 const R=new THREE.WebGLRenderer({antialias:false,powerPreference:'high-performance',preserveDrawingBuffer:true});R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;R.shadowMap.autoUpdate=false;R.toneMapping=THREE.NoToneMapping;R.outputColorSpace=THREE.LinearSRGBColorSpace;R.setSize(W,H,false);setAniso(Math.min(8,R.capabilities.getMaxAnisotropy()));
 const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(40,W/H,.05,3000);scene.fog=new THREE.FogExp2('#fff',.003);
 const mirT=new THREE.WebGLRenderTarget(W/2,H/2,{type:THREE.HalfFloatType});const town=buildTown(scene);const SEA=sea(scene,mirT.texture);const SK=FX.sky(scene);
 // ---- light
 const C=(c)=>new THREE.Color(c);
 const MOOD={
  day:{sun:'#fff0d6',si:4.9,sk:'#9cc4f4',gr:'#dcb898',hi:1.75,top:'#2f7fdc',hor:'#dff2f4',cl:'#ffffff',sc:'#ffe8b8',fog:'#d8ecf0',fd:.0028,env:.45,ex:.90,dp:'#0f8098',lan:.15,win:0,st:0},
  eve:{sun:'#ffcf96',si:4.9,sk:'#8f9cf0',gr:'#d89a88',hi:1.55,top:'#3a4fb0',hor:'#ffb890',cl:'#ffd0c0',sc:'#ffb070',fog:'#f0b0a0',fd:.0034,env:.40,ex:.95,dp:'#1f5a86',lan:1.6,win:.9,st:0},
  rain:{sun:'#c4d2ea',si:1.5,sk:'#a4b4d4',gr:'#6a7290',hi:2.35,top:'#50607e',hor:'#a4b2c6',cl:'#7484a0',sc:'#000000',fog:'#8f9fb8',fd:.016,env:.5,ex:1.0,dp:'#2c5068',lan:1.4,win:.8,st:0},
  night:{sun:'#a4c0ff',si:3.3,sk:'#5a6cd0',gr:'#3a3568',hi:1.75,top:'#0b1338',hor:'#3f57a8',cl:'#2c3a78',sc:'#6f8cd8',fog:'#2f438a',fd:.0065,env:.42,ex:1.12,dp:'#0b2748',lan:2.6,win:1.3,st:1},
  boss:{sun:'#9cc8ff',si:3.6,sk:'#5a62c8',gr:'#4a3468',hi:1.7,top:'#0e0f34',hor:'#6a4aa0',cl:'#3a2c70',sc:'#6f8cd8',fog:'#46408c',fd:.0065,env:.42,ex:1.14,dp:'#0d2a4c',lan:2.6,win:1.3,st:1},
  gold:{sun:'#ffe0a0',si:5.4,sk:'#90a0f0',gr:'#f0c080',hi:1.8,top:'#3a58b8',hor:'#ffd08a',cl:'#ffe6b8',sc:'#ffd890',fog:'#f4c890',fd:.004,env:.45,ex:.98,dp:'#2a6a8a',lan:1.5,win:.6,st:0},
  fire:{sun:'#ffd0a8',si:2.6,sk:'#8a6a9a',gr:'#94645a',hi:1.9,top:'#1c0a20',hor:'#d8481c',cl:'#5a2030',sc:'#ff7030',fog:'#8a3020',fd:.009,env:.42,ex:1.10,dp:'#3a1a2c',lan:1.6,win:1.0,st:0},
  war:{sun:'#a8bcff',si:3.3,sk:'#5f68c8',gr:'#6a3c50',hi:1.8,top:'#0c1234',hor:'#b04a34',cl:'#4a2c58',sc:'#ff7040',fog:'#5c3050',fd:.0052,env:.42,ex:1.16,dp:'#141c3c',lan:2.4,win:1.3,st:1},
  hell:{sun:'#ffb48c',si:3.3,sk:'#8a5a98',gr:'#7a3434',hi:1.85,top:'#12040e',hor:'#e2501e',cl:'#5a1a22',sc:'#ff8030',fog:'#74261e',fd:.0062,env:.42,ex:1.14,dp:'#2a0e1c',lan:2.0,win:1.2,st:.35},
  dark:{sun:'#9a78ff',si:1.7,sk:'#3c2a78',gr:'#2a1838',hi:1.15,top:'#05020e',hor:'#4a1c74',cl:'#1c0c34',sc:'#8040e0',fog:'#241040',fd:.011,env:.3,ex:1.14,dp:'#0c0824',lan:.5,win:.3,st:.5},
  morn:{sun:'#fff0cc',si:5.1,sk:'#96c4fa',gr:'#e8c49c',hi:1.8,top:'#2f86e4',hor:'#fdeed0',cl:'#fffaf0',sc:'#ffe4a8',fog:'#e8ecdf',fd:.0028,env:.45,ex:.90,dp:'#1290a4',lan:.1,win:0,st:0}};
 for(const k in MOOD)for(const q of['sun','sk','gr','top','hor','cl','sc','fog','dp'])MOOD[k][q]=C(MOOD[k][q]);
 const sun=new THREE.DirectionalLight('#fff',3);sun.castShadow=true;sun.shadow.mapSize.set(4096,4096);sun.shadow.bias=-.0004;sun.shadow.normalBias=.014;scene.add(sun,sun.target);const hemi=new THREE.HemisphereLight('#fff','#fff',1);scene.add(hemi);
 const rim=new THREE.DirectionalLight('#8fb4ff',0);scene.add(rim,rim.target);
 const lamp=new THREE.PointLight('#ffb040',0,9,1.6),lanA=[0,1].map(()=>{const l=new THREE.PointLight('#ffa850',0,7,1.7);scene.add(l);return l;});scene.add(lamp);
 const ENV={};{const s2=new THREE.Scene(),u=FX.sky(s2),f=new THREE.Mesh(new THREE.CircleGeometry(50,20).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({color:'#8a7a70'}));f.position.y=-3;s2.add(f);const pm=new THREE.PMREMGenerator(R);for(const k of['day','eve','rain','night']){const M=MOOD[k];u.top.value.copy(M.top);u.hor.value.copy(M.hor);u.cl.value.copy(M.cl);u.sc.value.copy(M.sc).multiplyScalar(4);u.sd.value.set(-.6,.6,.5);f.material.color.set(k==='night'?'#241f30':'#8a7a70');ENV[k]=pm.fromScene(s2,.02,.1,1000).texture;}ENV.morn=ENV.gold=ENV.day;ENV.boss=ENV.hell=ENV.fire=ENV.war=ENV.dark=ENV.night;}
 let mood={};const setMood=(a,b,k,dir)=>{const A=MOOD[a],B=MOOD[b];const m=(q)=>lerp(A[q],B[q],k),c=(q,o)=>o.copy(A[q]).lerp(B[q],k);c('sun',sun.color);sun.intensity=m('si');c('sk',hemi.color);c('gr',hemi.groundColor);hemi.intensity=m('hi');c('top',SK.top.value);c('hor',SK.hor.value);c('cl',SK.cl.value);c('sc',SK.sc.value);c('fog',scene.fog.color);scene.fog.density=m('fd');SK.hk.value=0;scene.environment=ENV[k<.5?a:b];scene.environmentIntensity=m('env');SK.sd.value.copy(dir);
  const u=SEA.u;u.top.value.copy(SK.top.value);u.hor.value.copy(SK.hor.value);c('dp',u.deep.value);u.sc.value.copy(sun.color).multiplyScalar(.35*m('si')/4);u.sd.value.copy(dir);u.fog.value.copy(scene.fog.color);u.fd.value=scene.fog.density;const L=m('lan');town.M.bulb.emissiveIntensity=L*1.05;town.M.glass.emissiveIntensity=m('win');lanA.forEach(l=>l.intensity=L*1.5);stars.visible=moon.visible=m('st')>.02;starU.k.value=m('st');moon.material.opacity=m('st');mood={lan:L,st:m('st')};return m('ex');};
 // stars and a moon
 const starU={k:{value:1},t:{value:0}};const stars=(()=>{const N=900,p=new Float32Array(N*3);for(let i=0;i<N;i++){const z=.05+hash(i+5)*.95,a=hash(i+900)*6.283,r=Math.sqrt(1-z*z);p.set([r*Math.cos(a),z,r*Math.sin(a)],i*3);}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,3));const m=new THREE.Points(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:starU,vertexShader:'uniform float t;varying float a;void main(){vec4 p=vec4(mat3(viewMatrix)*position*900.,1.);gl_Position=projectionMatrix*p;float h=fract(sin(dot(position.xz,vec2(12.98,78.2)))*43758.5);a=(.25+.75*h*h)*(.75+.25*sin(t*2.+h*40.))*smoothstep(.04,.25,position.y);gl_PointSize=(2.+h*h*h*4.)*SC;}'.replace('SC','1.5'),fragmentShader:'uniform float k;varying float a;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(vec3(.85,.92,1.)*smoothstep(1.,.2,r)*a*k*1.6,1.);}'}));m.frustumCulled=false;m.renderOrder=-9;scene.add(m);return m;})();
 const moon=(()=>{const c=mk(512),x=c.getContext('2d');x.fillStyle='#f2f4ff';x.beginPath();x.arc(256,256,250,0,7);x.fill();x.save();x.clip();for(let i=0;i<16;i++){x.fillStyle='rgba(150,165,215,.34)';x.beginPath();x.arc(60+hash(i)*400,60+hash(i+20)*400,16+hash(i+40)*52,0,7);x.fill();}x.restore();const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;const m=new THREE.Mesh(new THREE.PlaneGeometry(1,1),new THREE.MeshBasicMaterial({map:t,transparent:true,fog:false,depthWrite:false,color:new THREE.Color(1.25,1.25,1.25)}));m.renderOrder=-8;scene.add(m);return m;})();
 // the light that turns on top of the lighthouse
 const beam=[0,1].map(()=>{const g=new THREE.CylinderGeometry(5.5,.35,60,24,1,true);g.translate(0,30,0);g.rotateX(Math.PI/2);const m=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,uniforms:{k:{value:.5}},vertexShader:'varying vec2 q;varying vec3 n,e;void main(){q=uv;n=normalize(normalMatrix*normal);vec4 p=modelViewMatrix*vec4(position,1.);e=normalize(-p.xyz);gl_Position=projectionMatrix*p;}',fragmentShader:'varying vec2 q;varying vec3 n,e;uniform float k;void main(){float f=pow(abs(dot(n,e)),1.5);gl_FragColor=vec4(vec3(1.,.86,.55)*f*pow(1.-q.y,1.6)*k,1.);}'}));m.position.copy(town.LH);m.frustumCulled=false;m.visible=false;m.renderOrder=5;scene.add(m);return m;});
 const beamAt=(ry,k=.5,rx=0)=>{beam.forEach((m,i)=>{m.visible=k>.01;m.rotation.set(rx*(i?-1:1),ry+i*Math.PI,0,'YXZ');m.material.uniforms.k.value=k;});};

 // ---- people and things
 const defs=CAST(),P={};for(const k in defs)P[k]=new Person(defs[k]),scene.add(P[k].root);const all=Object.values(P);
 const titan=new Titan(scene,town.M),king=new DarkKing(scene,town.M),giant={root:{visible:false},reset(){for(const q of[titan,king]){q.reset();q.root.visible=false;}},sway(){}},fl=Array.from({length:54},()=>new FX.Flame(scene)),gl=Array.from({length:7},()=>new FX.Glow(scene)),rg=Array.from({length:6},()=>new FX.Ring(scene)),sp=[2600,1200,1200,900].map(n=>new FX.Specks(scene,n)),rain=new Rain(scene),drips=new Rain(scene,420);drips.u.w.value=.012;drips.u.l.value=.5;
 const TW=twins(scene,titan.root,15),LW=twins(scene,P.lord.root,5);
 const nums=Array.from({length:18},()=>new Num(scene)),counter=new Counter(scene,town.M),chain=new Chain(scene,town.M,90),anc=anchor(town.M),crb=crab(),brd=board(town.M),PR=props(town.M,scene);scene.add(anc,crb,brd);
  const WS=warSet(scene,town.M,cam);town.boats.forEach(b=>b.visible=false);const things=[...WS.list,anc,crb,brd,chain.m,...PR.list];
 // ---- the numbers over the heads
  const SEA0=SEA.M.position.y;let ni=0,own={};const N_=(s,n,p,h,o)=>nums[ni++].set(cam,s,n,p,h,o);
 // o.t0: the moment it pops in, o.v: another number, o.h: size, o.off: moved, o.hide
 const headNum=(name,o={})=>{own[name]=o;};
 const heads=()=>{for(const k in P){const p=P[k];if(!p.root.visible)continue;const o=own[k]||{};if(o.hide)continue;p.root.updateMatrixWorld(true);const q=p.head.getWorldPosition(V());const h=(o.h||.30)*(k==='hero'?1.12:1),top=.55*p.b+.10+h*.62+((p.d.style==='apron'&&k==='baker')?.17:0)+(k==='fisher'?.14:0);let s=1;if(o.t0!=null)s=T<o.t0?0:back(o.t0,o.t0+.2,T);if(o.pulse!=null)s*=1+.45*Math.exp(-Math.max(0,T-o.pulse)*6)*(T>=o.pulse?1:0);q.y+=top+Math.sin(T*2.2+(p.d.seed||0))*.018;if(o.off)q.add(o.off);const v=o.v??0;N_(String(v),v,q,h*s,o);}};

 const G0=0;let T=0;const put=(n,x,z,ry=0,y=0)=>{const p=P[n];p.root.visible=true;p.at(x,G0+y,z,ry);p.leg(0,.0,0,.03);p.leg(1,.0,0,.03);p.arm(0,.04,.07,.12);p.arm(1,.04,.07,.12);if(n==='hero')p.wind(T,.12);return p.breathe(T);};
 const laugh=(p,ph)=>{p.torso.rotation.x=-.08+Math.abs(Math.sin(T*8+ph))*.13;p.neck.rotation.x=-.1+Math.sin(T*8+ph)*.07;return p;};
 const cheer=(p,k,ph=0)=>{const j=Math.max(0,Math.sin(T*7+ph));p.root.position.y+=j*.12*k;p.arm(0,2.7*k+Math.sin(T*9+ph)*.15,.25,.35);p.arm(1,2.6*k-Math.sin(T*9+ph)*.15,.25,.35);p.crouch((1-j)*.18*k);return p;};
 const lookAt=(p,w,k=1,max=1.1)=>{p.root.updateMatrixWorld(true);const l=p.torso.worldToLocal(w.clone()).sub(V(0,2.5*p.b,0));p.look(clamp(Math.atan2(l.x,l.z),-max,max)*k,-clamp(Math.atan2(l.y,Math.hypot(l.x,l.z)),-.7,.75)*k);return p;};
 const c3=(a,b,k)=>V(...a).lerp(V(...b),k);let flash=0,flashC=null;const shake=V();
 const deck=(x,z)=>(Math.abs(x)<4.65&&z>-6.9&&z<3.6)||(Math.abs(x)<1.5&&z<12.0&&z>=3.6);
 const S=makeShots({THREE,V,P,scene,cam,town,SEA,SK,giant,fl,gl,rg,sp,rain,drips,counter,chain,anc,crb,brd,PR,WS,TW,LW,titan,king,put,laugh,cheer,lookAt,c3,headNum,N_,lamp,rim,beamAt,deck,shake,moon,setFlash:(k,c)=>{flash=k;flashC=c;},T:()=>T});
 S.sort((a,b)=>a.s-b.s);S.forEach((q,i)=>q.e=i<S.length-1?S[i+1].s:DUR);

 // ---- finish: shrink, contact shade, glow, tone, colour, corners
 let rt=null,ss_=0;const half=(w,h)=>new THREE.WebGLRenderTarget(w,h,{type:THREE.HalfFloatType,depthBuffer:false});const ao=half(W/2,H/2),b1=half(W/4,H/4),b2=half(W/4,H/4),b3=half(W/16,H/16),b4=half(W/16,H/16);
 const qs=new THREE.Scene(),qc=new THREE.OrthographicCamera(-1,1,1,-1,0,1),qm=new THREE.Mesh(new THREE.PlaneGeometry(2,2));qm.frustumCulled=false;qs.add(qm);const vs='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';const pass=(u,f)=>new THREE.ShaderMaterial({uniforms:u,vertexShader:vs,fragmentShader:'varying vec2 v;'+f,depthTest:false,depthWrite:false});
 const mAO=pass({d:{value:null},nf:{value:new THREE.Vector2()},ph:{value:new THREE.Vector2()}},`uniform sampler2D d;uniform vec2 nf,ph;float L(vec2 q){float z=texture2D(d,q).r;return nf.x*nf.y/(nf.y-z*(nf.y-nf.x));}vec3 Pp(vec2 q){float z=L(q);return vec3((q*2.-1.)*ph*z,-z);}void main(){vec3 p=Pp(v);if(p.z<-60.){gl_FragColor=vec4(1.);return;}vec2 px=vec2(1./540.,1./960.);vec3 a=Pp(v+vec2(px.x,0.))-p,b=p-Pp(v-vec2(px.x,0.)),c=Pp(v+vec2(0.,px.y))-p,e=p-Pp(v-vec2(0.,px.y));vec3 n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(e.z)?c:e));float R=.30;float r=R/(-p.z)/ph.y*.5;r=min(r,.12);float o=0.;float s=fract(sin(dot(floor(gl_FragCoord.xy),vec2(12.9898,78.233)))*43758.5);for(int i=0;i<12;i++){float f=(float(i)+s)/12.;float g=f*r;float t=float(i)*2.4+s*6.283;vec3 q=Pp(v+vec2(cos(t)*g*1.78,sin(t)*g))-p;float l=length(q);o+=max(0.,dot(n,q)/max(l,.001)-.12)*smoothstep(R*1.6,R*.3,l);}gl_FragColor=vec4(clamp(1.-o/12.*2.1,0.,1.));}`);
 const mBr=pass({m:{value:null}},'uniform sampler2D m;void main(){vec3 c=min(texture2D(m,v).rgb,vec3(6.));float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(1.15,2.2,l),1.);}');
 const mBl=pass({m:{value:null},d:{value:new THREE.Vector2()}},'uniform sampler2D m;uniform vec2 d;void main(){vec3 c=texture2D(m,v).rgb*.204;c+=(texture2D(m,v+d*1.407).rgb+texture2D(m,v-d*1.407).rgb)*.304;c+=(texture2D(m,v+d*3.294).rgb+texture2D(m,v-d*3.294).rgb)*.094;gl_FragColor=vec4(c,1.);}');
 const mF=pass({m:{value:null},a:{value:ao.texture},b:{value:b1.texture},g2:{value:b3.texture},ex:{value:1},fl:{value:0},S:{value:1}},`uniform sampler2D m,a,b,g2;uniform float ex,fl,S;
 vec3 neu(vec3 c){const float st=.76,ds=.15;float x=min(c.r,min(c.g,c.b));float o=x<.08?x-6.25*x*x:.04;c-=o;float p=max(c.r,max(c.g,c.b));if(p<st)return c;float d=1.-st;float np=1.-d*d/(p+d-st);c*=np/p;float g=1.-1./(ds*(p-np)+1.);return mix(c,vec3(np),g);}
 vec3 one(vec2 q){return neu(texture2D(m,q).rgb*ex);}
 void main(){vec2 p=vec2(.25/1080.,.25/1920.);vec3 c=S>1.4?(one(v+p)+one(v-p)+one(v+vec2(p.x,-p.y))+one(v+vec2(-p.x,p.y)))*.25:one(v);float o=0.;for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)o+=texture2D(a,v+vec2(i,j)*vec2(1.3/540.,1.3/960.)).r;o/=9.;c*=mix(vec3(.30,.24,.38),vec3(1.),o);
 vec3 g=texture2D(b,v).rgb*.10+texture2D(g2,v).rgb*.13;c=1.-(1.-c)*(1.-min(g,vec3(1.)));c+=fl*vec3(1.,.92,.72);
 float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,1.12);c=max(c,0.);c=pow(c,vec3(1./2.2));c=mix(c,c*c*(3.-2.*c),.16);vec2 q=(v-.5)*vec2(.85,1.);c*=1.-smoothstep(.32,.78,length(q))*.24;c=c*.985+vec3(.013,.011,.022);gl_FragColor=vec4(clamp(c,0.,1.),1.);}`);
 const run=(m,t)=>{qm.material=m;R.setRenderTarget(t);R.render(qs,qc);};

 const out=mk(W,H),ox=out.getContext('2d');
 // ---- captions
 const groups=[];{let g=null;words.forEach((w,i)=>{if(!g||g.l!==w.l||g.w.length>=3||(g.w.join('').length+w.w.length>13)){g={l:w.l,w:[],i:[],s:w.s};groups.push(g);}g.w.push(w.w);g.i.push(i);g.e=w.e;});groups.forEach((g,i)=>{const n=groups[i+1];g.e=Math.min(n?n.s:99,g.e+(n&&n.l===g.l?9:.35));});}
 const caption=(t,shot)=>{const g=groups.find(g=>t>=g.s-.03&&t<g.e-.03);if(!g)return;const pop=back(g.s-.03,g.s+.12,t);let size=118;ox.textBaseline='middle';ox.textAlign='left';ox.lineJoin='round';const f=()=>ox.font=`${size}px Lilita`;f();const up=g.w.map(w=>w.toUpperCase());const W1=()=>up.map(w=>ox.measureText(w).width),gap=()=>size*.27;let ws=W1(),tot=ws.reduce((a,b)=>a+b,0)+gap()*(up.length-1);if(tot>940){size*=940/tot;f();ws=W1();tot=ws.reduce((a,b)=>a+b,0)+gap()*(up.length-1);}
  ox.save();ox.translate(W/2,shot.cap||1450);ox.scale(lerp(.8,1,pop),lerp(.8,1,pop));let x=-tot/2;up.forEach((w,i)=>{const q=words[g.i[i]];const on=t>=q.s-.03&&(i===up.length-1||t<words[g.i[i+1]].s-.03);ox.save();ox.translate(x+ws[i]/2,0);if(on)ox.scale(1.07,1.07);ox.lineWidth=size*.2;ox.strokeStyle='#1a1026';ox.strokeText(w,-ws[i]/2,size*.05);ox.strokeText(w,-ws[i]/2,0);ox.fillStyle=on?'#ffc12e':'#fff';ox.fillText(w,-ws[i]/2,0);ox.restore();x+=ws[i]+gap();});ox.restore();};

 // a mirror of the scene for the water
 const vc=new THREE.PerspectiveCamera(),clip=[new THREE.Plane(V(0,1,0),-WY)];const mirror=()=>{vc.copy(cam);const p=cam.position.clone();p.y=2*WY-p.y;const d=cam.getWorldDirection(V()),u=V(0,1,0).applyQuaternion(cam.quaternion);d.y*=-1;u.y*=-1;vc.position.copy(p);vc.up.copy(u);vc.lookAt(p.clone().add(d));vc.projectionMatrix.copy(cam.projectionMatrix);vc.updateMatrixWorld();SEA.M.visible=false;R.clippingPlanes=clip;R.setRenderTarget(mirT);R.setClearColor(0,1);R.clear();R.render(scene,vc);R.clippingPlanes=[];SEA.M.visible=true;};
 function draw(t,o={}){const sc=o.scale||1;t=clamp(t,0,DUR-.001);const shot=S.find(q=>t>=q.s&&t<q.e)||S[S.length-1];T=t;const a=t-shot.s,u=a/(shot.e-shot.s);
  if(!rt||ss_!==sc){rt?.dispose();rt=new THREE.WebGLRenderTarget(W*sc,H*sc,{type:THREE.HalfFloatType,samples:sc<1.4&&!o.fast?4:0});rt.depthTexture=new THREE.DepthTexture(W*sc,H*sc,THREE.FloatType);ss_=sc;}
  for(const p of all){p.reset();p.root.visible=false;}P.hero.badgeM.emissiveIntensity=0;for(const p of all)p.root.scale.setScalar(1);giant.reset();WS.reset();SEA.M.position.y=SEA0;giant.root.visible=false;for(const q of[...things,...PR.list,drips.m,...fl.map(q=>q.m),...gl.map(q=>q.m),...rg.map(q=>q.m),...sp.map(q=>q.m),rain.m,counter.g,...nums.map(q=>q.g),...beam,...TW,...LW])q.visible=false;for(const q of[...things,...PR.list]){q.scale.setScalar(1);q.rotation.set(0,0,0);}
  lamp.intensity=0;rim.intensity=0;flash=0;flashC=null;shake.set(0,0,0);ni=0;own={};town.loose.forEach(m=>{m.position.copy(m.userData.p);m.rotation.set(0,0,0);m.visible=true;});town.boats.forEach((b,i)=>{b.position.y=WY-.13+Math.sin(T*1.3+i*1.9)*.05*(shot.calm??1);b.rotation.set(Math.sin(T*1.1+i)*.03,b.userData.r,Math.sin(T*1.5+i*2)*.04);});brd.userData.wash(0);
  const [cp,cl,fov,roll]=shot.cam(u,a);if(shot.pull)cp.sub(cl).multiplyScalar(shot.pull).add(cl);cam.position.copy(cp);cam.position.x+=wob(T*.7,1)*.010;cam.position.y+=wob(T*.6,4)*.008;cam.fov=fov;cam.up.set(Math.sin(roll||0),Math.cos(roll||0),0);cam.lookAt(cl);cam.updateProjectionMatrix();cam.updateMatrixWorld();
  const [ma,mb,mk_]=shot.mood?(typeof shot.mood==='string'?[shot.mood,shot.mood,0]:shot.mood(T)):['day','day',0];const dir=(shot.sun||V(-.55,.62,.56)).clone().normalize();const ex=setMood(ma,mb,mk_,dir);const [fx,fz,fr,fy]=shot.f;sun.target.position.set(fx,fy??.8,fz);sun.position.set(fx,fy??.8,fz).addScaledVector(dir,60);const sc2=sun.shadow.camera;sc2.left=sc2.bottom=-fr*1.35;sc2.right=sc2.top=fr*1.35;sc2.near=5;sc2.far=120;sc2.updateProjectionMatrix();SK.t.value=T;starU.t.value=T;const md=(shot.moon||V(-.35,.42,.84)).clone().normalize();
  const u2=SEA.u;u2.t.value=T;u2.rough.value=shot.calm??1;u2.mk.value=shot.mir||0;u2.px.value.set(W*sc,H*sc);u2.ring.value.set(0,0,-1,0);u2.gp.value.w=0;{const b=town.bulbs.slice().sort((p,q)=>p.distanceToSquared(V(fx,1,fz))-q.distanceToSquared(V(fx,1,fz)));lanA.forEach((l,i)=>l.position.copy(b[i]).add(V(-Math.sign(b[i].x)*.12,-.05,.12)));}
  sp.forEach(q=>q.u.px.value=H*sc);shot.act(T,a,u);giant.root.visible&&giant.sway(T);if(shake.lengthSq()){cam.position.add(shake);cam.updateMatrixWorld();}
  moon.position.copy(cam.position).addScaledVector(md,800);moon.quaternion.copy(cam.quaternion);moon.scale.setScalar(shot.moonS||95);
  R.shadowMap.needsUpdate=true;if(u2.mk.value>0)mirror();R.setRenderTarget(rt);R.setClearColor(0,1);R.clear();R.render(scene,cam);
  mAO.uniforms.d.value=rt.depthTexture;mAO.uniforms.nf.value.set(cam.near,cam.far);const th=Math.tan(fov*Math.PI/360);mAO.uniforms.ph.value.set(th*W/H,th);run(mAO,ao);
  mBr.uniforms.m.value=rt.texture;run(mBr,b1);mBl.uniforms.m.value=b1.texture;mBl.uniforms.d.value.set(4/W,0);run(mBl,b2);mBl.uniforms.m.value=b2.texture;mBl.uniforms.d.value.set(0,4/H);run(mBl,b1);mBl.uniforms.m.value=b1.texture;mBl.uniforms.d.value.set(16/W,0);run(mBl,b4);mBl.uniforms.m.value=b4.texture;mBl.uniforms.d.value.set(0,16/H);run(mBl,b3);mBl.uniforms.m.value=b3.texture;mBl.uniforms.d.value.set(24/W,0);run(mBl,b4);mBl.uniforms.m.value=b4.texture;mBl.uniforms.d.value.set(0,24/H);run(mBl,b3);
  mF.uniforms.m.value=rt.texture;mF.uniforms.ex.value=ex;mF.uniforms.fl.value=flash;mF.uniforms.S.value=sc;run(mF,null);ox.drawImage(R.domElement,0,0,W,H);if(o.captions!==false)caption(t,shot);return shot.n;}
 return{draw,canvas:out,DUR,shots:S,R,scene,P};
}
