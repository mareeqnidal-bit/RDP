import * as THREE from 'three';
import { RoundedBoxGeometry } from '../vendor/RoundedBoxGeometry.js';
import { mergeGeometries } from '../vendor/BufferGeometryUtils.js';
export { THREE, mergeGeometries };

export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const lerp=(a,b,k)=>a+(b-a)*k;
export const ss=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x);};
export const back=(a,b,x)=>{x=clamp((x-a)/(b-a));const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2);};
export const hash=(n)=>{let x=Math.imul((n|0)^0x9e3779b9,0x85ebca6b);x^=x>>>13;x=Math.imul(x,0xc2b2ae35);x^=x>>>16;return (x>>>0)/4294967296;};
export const h2=(a,b)=>hash(Math.imul(a|0,73856093)^Math.imul(b|0,19349663));
export const rng=(s)=>{let i=0;return()=>hash(s*7919+(i++)*104729);};
export const wob=(t,s)=>Math.sin(t*1.7+s)*.6+Math.sin(t*2.9+s*2.3)*.4;

// ---- tileable noise
const vn=(x,y,p,s)=>{const xi=Math.floor(x),yi=Math.floor(y),fx=x-xi,fy=y-yi;const m=(a)=>((a%p)+p)%p;
 const u=fx*fx*(3-2*fx),v=fy*fy*(3-2*fy);const g=(a,b)=>h2(m(a)+s*131,m(b)+s*17);
 return lerp(lerp(g(xi,yi),g(xi+1,yi),u),lerp(g(xi,yi+1),g(xi+1,yi+1),u),v);};
export const fbm=(x,y,p,o,s=0)=>{let a=.5,r=0,n=0;for(let i=0;i<o;i++){r+=a*vn(x*p,y*p,p,s+i);n+=a;a*=.5;p*=2;}return r/n;};
// nearest two cells of a tileable voronoi
const voro=(x,y,p,s,jx=1,jy=1)=>{x*=p*jx;y*=p*jy;const px=p*jx,py=p*jy,xi=Math.floor(x),yi=Math.floor(y);let a=9,b=9,id=0;
 for(let j=-1;j<2;j++)for(let i=-1;i<2;i++){const cx=((xi+i)%px+px)%px,cy=((yi+j)%py+py)%py;const dx=xi+i+.15+.7*h2(cx+s*91,cy)-x,dy=yi+j+.15+.7*h2(cx,cy+s*57)-y;const d=Math.sqrt(dx*dx+dy*dy);
 if(d<a){b=a;a=d;id=h2(cx+7,cy+s*3);}else if(d<b)b=d;}return[a,b,id];};

let ANISO=8; export const setAniso=(n)=>ANISO=n;
export function canvasTex(c,srgb=true,rep=true){const t=new THREE.CanvasTexture(c);t.colorSpace=srgb?THREE.SRGBColorSpace:THREE.NoColorSpace;if(rep)t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=ANISO;return t;}
export const mk=(w,h=w)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c;};
// every surface: height first, then colour and bumps from the same drawing
export function surface(N,fn,bump){
 const H=new Float32Array(N*N),C=mk(N),M=mk(N),cx=C.getContext('2d'),mx=M.getContext('2d'),ci=cx.createImageData(N,N),mi=mx.createImageData(N,N),o=[0,0,0,0];
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){fn(x/N,y/N,o);const i=y*N+x;H[i]=o[0];const k=i*4;ci.data[k]=o[1]*255;ci.data[k+1]=o[2]*255;ci.data[k+2]=o[3]*255;ci.data[k+3]=255;}
 for(let y=0;y<N;y++)for(let x=0;x<N;x++){const g=(a,b)=>H[((b+N)%N)*N+((a+N)%N)];const dx=(g(x-1,y)-g(x+1,y))*bump*N/512,dy=(g(x,y+1)-g(x,y-1))*bump*N/512;const l=1/Math.hypot(dx,dy,1),k=(y*N+x)*4;
  mi.data[k]=(dx*l*.5+.5)*255;mi.data[k+1]=(dy*l*.5+.5)*255;mi.data[k+2]=(l*.5+.5)*255;mi.data[k+3]=255;}
 cx.putImageData(ci,0,0);mx.putImageData(mi,0,0);return{map:canvasTex(C),normalMap:canvasTex(M,false),canvas:C};}

const S={};
const defs={
 salt:[1024,(u,v,o)=>{const w=.03*(fbm(u,v,6,3,4)-.5);const c=voro(u+w,v+w*1.3,4,3);const e=c[1]-c[0];const r=1-ss(.0,.16,e);const n=fbm(u,v,16,5,1),m=fbm(u,v,4,3,8);
  const gr=ss(.62,.8,fbm(u,v,64,2,5));o[0]=r*.55*(.6+n)+n*.35+gr*.12;const l=.74+r*.16+(n-.5)*.22+(c[2]-.5)*.05;o[1]=l*1.0+m*.015;o[2]=l*.975;o[3]=l*.965+(1-m)*.03;},7],
 paver:[1024,(u,v,o)=>{const row=Math.floor(v*4),f=v*4-row,off=row%2*.17+h2(row,3)*.1;let uu=((u+off)%1+1)%1;const n0=2+(row%2);const col=Math.floor(uu*n0),g=uu*n0-col;const n=fbm(u,v,12,5,2),q=fbm(u,v,40,3,7);
  const ed=Math.min(f/4,(1-f)/4,g/n0,(1-g)/n0)+ (q-.5)*.012;const k=ss(.004,.02,ed);const id=h2(row*7+1,col+5);const pit=ss(.66,.76,q);
  o[0]=k*(.8+id*.12)+n*.22-pit*.12;const crust=(1-k)*ss(.35,.6,n);const l=(.50+id*.12+(n-.5)*.24-pit*.09)*(.6+.4*k);o[1]=lerp(l*1.04,.86,crust*.8);o[2]=lerp(l*.985,.85,crust*.8);o[3]=lerp(l*.94,.86,crust*.8);},6],
 plaster:[1024,(u,v,o)=>{const n=fbm(u,v,5,6,3),q=fbm(u,v,36,3,9),tr=fbm(u*1,v*3%1,8,3,11);const chip=ss(.62,.66,n+.12*(q-.5));const cr=voro(u+.05*n,v+.05*q,3,8);const c=(1-ss(.0,.012,cr[1]-cr[0]))*ss(.5,.6,n);
  o[0]=n*.35+tr*.18+q*.10-chip*.4-c*.4;const l=.86+(n-.5)*.26+(tr-.5)*.12-c*.35;o[1]=lerp(l,.80,chip);o[2]=lerp(l,.76,chip);o[3]=lerp(l,.70,chip);},5],
 wood:[1024,(u,v,o)=>{const p=Math.floor(u*6),f=u*6-p,id=h2(p,9);const g=fbm((u*6+id*3)/6,(v+id)%1*.12,60,3,4),n=fbm(u,v,8,4,p+20);const st=Math.sin((f*9+n*5+id*9)*2.2)*.5+.5;const e=ss(0,.05,Math.min(f,1-f));const nail=(Math.hypot((f-.5)*.166,((v*2)%1)-.08)<.007)?1:0;
  o[0]=e*.7+g*.35+st*.08-nail*.2;const l=(.52+id*.2+(g-.5)*.42+st*.06)*(.45+.55*e)*(1-nail*.6);o[1]=l*1.06;o[2]=l*.93;o[3]=l*.80;},4],
 basalt:[1024,(u,v,o)=>{const n=fbm(u,v,6,6,5),q=fbm(u,v,48,3,2);const c=voro(u+.05*n,v+.04*q,5,12);const chip=ss(.0,.25,c[1]-c[0]);const pit=ss(.68,.76,q);
  o[0]=n*.7+chip*.28-pit*.25+q*.12;const l=.40+(n-.5)*.34-pit*.12+chip*.05;o[1]=l*.97;o[2]=l*1.0;o[3]=l*1.09;},7],
 tile:[1024,(u,v,o)=>{const r=Math.floor(v*6),f=v*6-r;const uu=u*8+(r%2)*.5;const c=Math.floor(uu),g=uu-c;const id=h2(c%8+3,r+8);const n=fbm(u,v,14,4,6);const arch=Math.sqrt(Math.max(0,1-Math.pow(g*2-1,2)));
  o[0]=arch*.9+f*.7+n*.2;const l=(.60+id*.24+(n-.5)*.3)*(.5+.5*arch)*(.7+.3*ss(0,.15,f));o[1]=l;o[2]=l*.97;o[3]=l*.95;},6],
 knit:[512,(u,v,o)=>{const c=u*14,r=v*18;const cf=(c%1),s=Math.abs(cf-.5)*2;const y=(r+ (cf<.5?cf:1-cf)*1.1)%1;const b=Math.sin(y*Math.PI)*Math.sqrt(Math.max(0,1-Math.pow(s*1.6-.8,2)));const n=fbm(u,v,60,2,3);o[0]=b+n*.15;const l=.74+b*.26+(n-.5)*.1;o[1]=o[2]=o[3]=clamp(l);},3],
 weave:[512,(u,v,o)=>{const a=Math.sin(u*Math.PI*2*48),b=Math.sin(v*Math.PI*2*48);const n=fbm(u,v,10,4,3);const w=(a*b)*.5+.5;o[0]=w*.5+n*.8;const l=.86+w*.08+(n-.5)*.2;o[1]=o[2]=o[3]=clamp(l);},1.4],
 hair:[512,(u,v,o)=>{const n=fbm(u,v*.06,64,3,3),m=fbm(u,v*.1,16,3,9);o[0]=n+m*.6;const l=.62+(n-.5)*.7+(m-.5)*.4;o[1]=o[2]=o[3]=clamp(l+.12);},2.5],
 icing:[512,(u,v,o)=>{const n=fbm(u,v*.25,8,4,3),q=fbm(u,v,24,3,2);o[0]=n*.7+q*.2;const l=.92+(n-.5)*.12;o[1]=l;o[2]=l*.98;o[3]=l*.95;},3],
 sponge:[512,(u,v,o)=>{const q=fbm(u,v,30,3,2),n=fbm(u,v,8,3,5);const p=ss(.6,.7,q);o[0]=n*.3-p*.6;const l=.9-p*.25+(n-.5)*.15;o[1]=l;o[2]=l*.80;o[3]=l*.52;},4],
 metal:[512,(u,v,o)=>{const n=fbm(u,v,10,5,3),r=ss(.56,.7,n);o[0]=-r*.3+n*.3;const l=.62+(n-.5)*.15;o[1]=lerp(l,.45,r);o[2]=lerp(l,.27,r);o[3]=lerp(l,.17,r);},3],
};
export const tex=(n)=>S[n]||(S[n]=surface(...defs[n]));

// wear on edges, slow light/dark over a surface, dirt near the floor
export function dress(m,{wear=.33,macro=.11,dirt=0}={}){
 m.onBeforeCompile=(s)=>{
  s.vertexShader='attribute float edge;varying float vEdge;varying vec3 vWP;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvEdge=edge;vWP=(modelMatrix*vec4(position,1.)).xyz;');
  s.fragmentShader='varying float vEdge;varying vec3 vWP;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
  float lm=dot(diffuseColor.rgb,vec3(.33))/max(.05,dot(vColor.rgb,vec3(.33)));
  float br=.5+.5*sin(vWP.x*9.1+sin(vWP.y*13.)*1.7+vWP.z*11.3);
  float ew=smoothstep(.25,.9,vEdge)*(.35+.65*smoothstep(.2,.8,br*.6+lm*.5));
  diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*(1.+${(wear*1.6).toFixed(2)})+${(wear*.1).toFixed(3)},ew);
  float mc=sin(vWP.x*.83+1.7*sin(vWP.z*.61+vWP.y*.5))*.6+sin(vWP.z*1.37+vWP.y*1.1+sin(vWP.x*1.9))*.4;
  diffuseColor.rgb*=1.+${macro.toFixed(2)}*mc;
  diffuseColor.rgb*=1.-${dirt.toFixed(2)}*(1.-smoothstep(.0,.55,vWP.y+.12*br));`);};
 m.customProgramCacheKey=()=>'d'+wear+macro+dirt;return m;}

export function rbox(w,h,d,r=.02,tile=1,seg=2){
 const g=new RoundedBoxGeometry(w,h,d,seg,r);g.clearGroups();
 const p=g.attributes.position,n=g.attributes.normal,uv=g.attributes.uv,N=p.count,per=N/6,ed=new Float32Array(N);const ou=hash(Math.round((w*31+h*17+d*7)*1000));
 for(let i=0;i<N;i++){const s=Math.floor(i/per),x=p.getX(i),y=p.getY(i),z=p.getZ(i);let a,b;
  if(s===0){a=-z;b=y;}else if(s===1){a=z;b=y;}else if(s===2){a=x;b=-z;}else if(s===3){a=x;b=z;}else if(s===4){a=x;b=y;}else{a=-x;b=y;}
  uv.setXY(i,a/tile+ou,b/tile+ou*.7);const m=Math.max(Math.abs(n.getX(i)),Math.abs(n.getY(i)),Math.abs(n.getZ(i)));ed[i]=clamp((1-m)/.29);}
 g.setAttribute('edge',new THREE.BufferAttribute(ed,1));return g;}
export function prep(g,tileU=1,tileV=tileU){g=g.index?g.toNonIndexed():g;const N=g.attributes.position.count;if(!g.attributes.edge)g.setAttribute('edge',new THREE.BufferAttribute(new Float32Array(N),1));
 if(tileU!==1||tileV!==1){const u=g.attributes.uv;for(let i=0;i<N;i++)u.setXY(i,u.getX(i)*tileU,u.getY(i)*tileV);}return g;}
export function tint(g,c,vary=0,seed=1){const N=g.attributes.position.count,a=new Float32Array(N*3),k=new THREE.Color(c);const f=1+(hash(seed)-.5)*vary;for(let i=0;i<N;i++){a[i*3]=k.r*f;a[i*3+1]=k.g*f;a[i*3+2]=k.b*f;}g.setAttribute('color',new THREE.BufferAttribute(a,3));return g;}
export const mtx=(x=0,y=0,z=0,rx=0,ry=0,rz=0,s=1)=>new THREE.Matrix4().compose(new THREE.Vector3(x,y,z),new THREE.Quaternion().setFromEuler(new THREE.Euler(rx,ry,rz,'YXZ')),typeof s==='number'?new THREE.Vector3(s,s,s):new THREE.Vector3(...s));

// collects boxes per material, then merges: a whole town in a dozen draws
export class Bin{constructor(mats){this.m=mats;this.g={};this.n=0;}
 add(mat,geo,m,color='#fff',vary=.14){geo=prep(geo);tint(geo,color,vary,++this.n);if(m)geo.applyMatrix4(m);for(const k of Object.keys(geo.attributes))if(!['position','normal','uv','color','edge'].includes(k))geo.deleteAttribute(k);(this.g[mat]=this.g[mat]||[]).push(geo);}
 done(parent){const out={};for(const k in this.g){const M=new THREE.Mesh(mergeGeometries(this.g[k]),this.m[k]);M.castShadow=M.receiveShadow=true;M.name=k;parent.add(M);out[k]=M;}return out;}}
