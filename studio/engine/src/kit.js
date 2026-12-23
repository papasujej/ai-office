import * as THREE from 'three';
import {rng,PATTERNS,lightLevel,smooth,back,clamp} from './util.js';
import {texture,flat,sign} from './paint.js';
export {texture,flat,sign};
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);export {V};
export function fitUV(geo,w,h,d,tile=2){const u=geo.attributes.uv,s=[[d,h],[d,h],[w,d],[w,d],[w,h],[w,h]];
 for(let f=0;f<6;f++)for(let i=0;i<4;i++){const k=f*4+i;u.setXY(k,u.getX(k)*s[f][0]/tile,u.getY(k)*s[f][1]/tile)}return geo}
// Slightly crooked building blocks: hand-built sets, never machine-straight.
export class Kit{
 constructor(seed,parent){this.r=rng(seed);this.g=parent||new THREE.Group()}
 put(geo,mat,x=0,y=0,z=0,o={}){const m=new THREE.Mesh(geo,typeof mat==='string'?flat(mat):mat);m.position.set(x,y,z);const w=(o.wonk??.012);m.rotation.set((o.rx||0)+(this.r()-.5)*w*.4,(o.ry||0)+(this.r()-.5)*w,(o.rz||0)+(this.r()-.5)*w);m.castShadow=o.cast!==false;m.receiveShadow=true;(o.to||this.g).add(m);return m}
 box(w,h,d,mat,x,y,z,o={}){return this.put(fitUV(new THREE.BoxGeometry(w,h,d),w,h,d,o.tile||2),mat,x,y,z,o)}
 cyl(a,b,h,mat,x,y,z,o={}){return this.put(new THREE.CylinderGeometry(a,b,h,o.n||18),mat,x,y,z,o)}
 ball(r,mat,x,y,z,o={}){const m=this.put(new THREE.IcosahedronGeometry(r,o.n??3),mat,x,y,z,o);if(o.s)m.scale.set(...o.s);return m}
 lathe(pts,mat,x,y,z,o={}){return this.put(new THREE.LatheGeometry(pts.map(p=>new THREE.Vector2(...p)),o.n||22),mat,x,y,z,o)}
 lump(r,mat,x,y,z,o={}){const g=new THREE.IcosahedronGeometry(r,o.n??2),p=g.attributes.position,s=this.r()*9;for(let i=0;i<p.count;i++){const a=p.getX(i),b=p.getY(i),c=p.getZ(i),k=1+(o.rough??.16)*(Math.sin(a*5/r+s)*Math.cos(c*4/r-s)+.5*Math.sin(b*7/r+s*2));p.setXYZ(i,a*k,b*k*(o.flat??1),c*k)}g.computeVertexNormals();return this.put(g,mat,x,y,z,o)}
 plane(w,d,mat,x,y,z,o={}){const g=new THREE.PlaneGeometry(w,d,o.seg||1,o.seg||1),u=g.attributes.uv;for(let i=0;i<u.count;i++)u.setXY(i,u.getX(i)*w/(o.tile||2),u.getY(i)*d/(o.tile||2));if(o.bump){const p=g.attributes.position;for(let i=0;i<p.count;i++)p.setZ(i,o.bump(p.getX(i),p.getY(i)));g.computeVertexNormals()}return this.put(g,mat,x,y,z,{rx:-Math.PI/2,wonk:0,cast:false,...o})}
 rope(pts,r,mat,o={}){return this.put(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p=>V(...p))),24,r,7),mat,0,0,0,{wonk:0,...o})}}
let halo;
function haloMap(){if(!halo){const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d'),q=g.createRadialGradient(128,128,0,128,128,128);q.addColorStop(0,'rgba(255,255,255,1)');q.addColorStop(.16,'rgba(255,255,255,.5)');q.addColorStop(.45,'rgba(255,255,255,.14)');q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(0,0,256,256);halo=new THREE.CanvasTexture(c)}return halo}
export function glow(color,size){const s=new THREE.Sprite(new THREE.SpriteMaterial({map:haloMap(),color,blending:THREE.AdditiveBlending,depthWrite:false,transparent:true}));s.scale.setScalar(size);s.layers.set(2);return s}
// A prop knows its anchor (where hands and eyes aim), its radius (how the camera frames it) and how to show its state.
export class Prop{
 constructor(id,k,o={}){this.id=id;this.g=k.g;this.anchor=V(...(o.anchor||[0,.3,0]));this.radius=o.radius||.4;this.state=o.state||'on';this.lit=o.lit;this.part=o.part||null;this.home=null;
  if(o.light){const l=o.light;this.light={color:new THREE.Color(l.color),power:l.power,range:l.range||4};this.point=new THREE.PointLight(l.color,0,l.range||4,1.6);this.point.position.copy(this.anchor).add(V(...(l.off||[0,0,.12])));this.g.add(this.point);this.halo=glow(l.color,l.halo||1.5);this.halo.position.copy(this.anchor).add(V(...(l.off||[0,0,.1])));this.g.add(this.halo)}}
 world(){return this.g.localToWorld(this.anchor.clone())}
 level(name,e){return name==='on'||name==='steady'?1:name==='off'?0:lightLevel(name==='flicker'?'broken':name,e)??1}
 apply(t,acts,targets){
  if(!this.home)this.home={p:this.g.position.clone(),r:this.g.rotation.clone(),s:this.g.scale.clone()};
  const g=this.g,h=this.home;g.position.copy(h.p);g.rotation.copy(h.r);g.scale.copy(h.s);if(this.at)g.position.copy(g.parent?g.parent.worldToLocal(this.at.clone()):this.at);
  const si=acts.find(a=>a.do==='slide_in_left'||a.do==='slide_in_right');if(si)g.position.x+=(si.do==='slide_in_left'?-1:1)*1.6*(1-smooth(clamp((t-si.t)/(si.for||1.2))));let lv=this.level(this.state,t),open=this.state==='open'?1:0,vis=this.state==='hidden'?0:1,after=this.state;
  for(const a of acts){const e=t-a.t;if(e<0)continue;const d=a.for||.6;switch(a.do){
   case'on':case'steady':case'off':lv=this.level(a.do,e)*1+0;after=a.do;if(a.do!=='off')lv=smooth(e/.06)*(1+.7*Math.exp(-e*7));break;
   case'flicker':case'blink':{const nm=a.do==='flicker'?'flicker':a.pattern||'slow',q=nm==='flicker'?lightLevel('broken',e):lightLevel(nm,e);if((a.for&&e>a.for)||q===null)lv=this.level(after,t);else lv=q;break}
   case'shake':if(e<d){g.rotation.z+=Math.sin(e*52)*.07*(1-e/d);g.position.x+=Math.sin(e*61)*.025*(1-e/d)}break;
   case'spin':{const m=this.part||g,k=a.for?Math.min(e,d):e;(m.userData.r0??=m.rotation.clone());if(m!==g)m.rotation.copy(m.userData.r0);m.rotation[this.part?'z':'y']+=k*5;break}
   case'move':{const q=targets(a.to);if(q){const p=g.parent.worldToLocal(q.clone());g.position.lerp(p,smooth(e/d));g.position.y+=Math.sin(Math.PI*Math.min(1,e/d))*(a.arc??.25)}break}
   case'pop':g.scale.multiplyScalar(Math.max(.001,back(e/.32)));vis=1;break;case'hide':vis=e<.16?1-e/.16:0;break;
   case'fall':{const k=Math.min(1,e/d);g.rotation.z+=1.45*k*k;break}case'tilt':g.rotation.z+=.32*smooth(e/d);break;
   case'grow':g.scale.multiplyScalar(1+.6*smooth(e/d));break;case'rise':g.position.y+=(a.amount||1.4)*smooth(e/d);break;case'launch':g.position.y+=9*Math.min(1,e/Math.max(d,1))**2.4;break;
   case'open':open=smooth(e/.4);break;case'close':open=1-smooth(e/.3);break;
   case'bounce':{const k=1+.16*Math.sin(e*17)*Math.exp(-e*5);g.scale.y*=k;g.scale.x*=2-k;break}}}
  g.visible=vis>.01;if(vis<1)g.scale.multiplyScalar(Math.max(.001,vis));if(this.act)this.act(t,open,lv);this.lv=lv;
  if(this.lit)for(const m of this.lit){m.material.emissiveIntensity=(m.userData.e||2.4)*lv;if(this.light){const c=m.userData.tint??=m.material.color.clone();m.material.color.copy(c).lerp(DULL,.82*(1-Math.min(1,lv*2)))}}
  if(this.light){this.point.intensity=this.light.power*lv;this.halo.material.opacity=Math.min(1,.62*lv);this.halo.visible=lv>.02}}}
const DULL=new THREE.Color('#4a4358');
export function lamp(color,e=2.4){return new THREE.MeshLambertMaterial({color:new THREE.Color(color).multiplyScalar(.55),emissive:color,emissiveIntensity:e})}
