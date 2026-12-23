import * as THREE from 'three';
import {hash,clamp,smooth} from './util.js';
const tex={};
function shape(name){if(tex[name])return tex[name];const c=document.createElement('canvas');c.width=c.height=128;const g=c.getContext('2d');g.translate(64,64);g.lineJoin='round';
 if(name==='puff'){g.fillStyle='#fff';g.beginPath();for(let i=0;i<7;i++){const a=i/7*6.283;g.moveTo(Math.cos(a)*24+26,Math.sin(a)*24);g.arc(Math.cos(a)*24,Math.sin(a)*24,26,0,7)}g.strokeStyle='#26130f';g.lineWidth=11;g.stroke();g.fill();g.fillStyle='#fff';g.beginPath();g.arc(0,0,32,0,7);g.fill();g.fillStyle='rgba(120,90,130,.28)';g.beginPath();g.arc(8,18,28,0,7);g.fill()}
 if(name==='star'){g.beginPath();g.moveTo(0,-58);g.quadraticCurveTo(0,0,58,0);g.quadraticCurveTo(0,0,0,58);g.quadraticCurveTo(0,0,-58,0);g.quadraticCurveTo(0,0,0,-58);g.fillStyle='#fff';g.fill()}
 if(name==='dot'){const q=g.createRadialGradient(0,0,0,0,0,62);q.addColorStop(0,'#fff');q.addColorStop(.25,'rgba(255,255,255,.75)');q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(-64,-64,128,128)}
 if(name==='streak'){const q=g.createLinearGradient(-60,0,60,0);q.addColorStop(0,'rgba(255,255,255,0)');q.addColorStop(1,'#fff');g.fillStyle=q;g.beginPath();g.ellipse(0,0,60,9,0,0,7);g.fill()}
 if(name==='leaf'){g.fillStyle='#fff';g.strokeStyle='#26130f';g.lineWidth=7;g.beginPath();g.moveTo(-50,0);g.quadraticCurveTo(0,-40,50,0);g.quadraticCurveTo(0,40,-50,0);g.fill();g.stroke()}
 if(name==='flake'){g.fillStyle='#fff';g.beginPath();g.arc(0,0,36,0,7);g.fill()}
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return tex[name]=t}
const cloud=(tx,n,add)=>{const m=new THREE.InstancedMesh(new THREE.PlaneGeometry(1,1),new THREE.MeshBasicMaterial({map:shape(tx),transparent:true,depthWrite:false,blending:add?THREE.AdditiveBlending:THREE.NormalBlending,fog:!add}),n);m.layers.set(2);m.frustumCulled=false;m.renderOrder=3;for(let i=0;i<n;i++)m.setColorAt(i,new THREE.Color('#fff'));return m};
const AMB={ //  texture, count, additive, fn(i,t) -> [x,y,z,scale,rot,color,bright]
 fireflies:['dot',34,1,(i,t)=>{const h=k=>hash(i,k),on=Math.max(0,Math.sin(t*(.7+h(4))+h(5)*20))**6;return[(h(1)-.5)*9+Math.sin(t*.4+i)*.5,.2+h(2)*2+Math.sin(t*.6+i*2)*.2,1.8+h(3)*6,.066*on+.001,0,'#d8ff6a',2.8]}],
 dust:['dot',46,1,(i,t)=>[(hash(i,1)-.5)*5+Math.sin(t*.2+i)*.3,(hash(i,2)*3+t*.05)%3,(hash(i,3)-.4)*4,.02+.02*hash(i,4),0,'#ffe2a8',.7]],
 snow:['flake',150,0,(i,t)=>{const s=.6+hash(i,5)*.6;return[(hash(i,1)-.5)*12+Math.sin(t+i)*.3,5-((hash(i,2)*5.4+t*s)%5.4),(hash(i,3)-.35)*9,.03+.035*hash(i,4),0,'#ffffff',1]}],
 rain:['streak',210,0,(i,t)=>[(hash(i,1)-.5)*11,5-((hash(i,2)*5.6+t*9)%5.6),(hash(i,3)-.35)*8,.34,-1.45,'#bcd4f0',1]],
 leaves:['leaf',22,0,(i,t)=>{const s=.35+hash(i,5)*.4;return[((hash(i,1)*10+t*.8)%10)-5,3.6-((hash(i,2)*3.8+t*s)%3.8),(hash(i,3)-.3)*6,.1+.05*hash(i,4),t*2+i,['#e2733a','#f3bf3d','#b8453b'][i%3],1]}],
 embers:['dot',40,1,(i,t)=>{const p=(hash(i,2)+t*.3)%1;return[(hash(i,1)-.5)*2+Math.sin(t*2+i)*.2*p,p*2.6,(hash(i,3)-.5)*2,.05*(1-p),0,'#ff9a3a',2.4]}],
 bubbles:['flake',26,0,(i,t)=>{const p=(hash(i,2)+t*.16)%1;return[(hash(i,1)-.5)*4+Math.sin(t*2+i)*.1,p*3,(hash(i,3)-.4)*3,.05+.05*hash(i,4),0,'#d5f2f8',1]}]};
export const AMBIENT=Object.keys(AMB);
const BURST={ // count, texture, additive, life, fn(i,e) -> offset, scale, rot, colour, bright
 sparks:[34,'streak',1,.75,(i,e)=>{const a=hash(i,1)*6.28,v=1+hash(i,2)*2.2,x=Math.cos(a)*v*e,y=Math.sin(a)*v*e+.8*e-3*e*e,p=e/.75;return[x,y,.05+hash(i,3)*.2,.16*(1-p),Math.atan2(Math.sin(a)*v+.8-6*e,Math.cos(a)*v),'#ffd060',3.2]}],
 zap:[18,'streak',1,.35,(i,e)=>{const a=hash(i,1)*6.28+Math.floor(e*24)*1.7;return[Math.cos(a)*.16,Math.sin(a)*.16,.08,.26*(e<.3?1:0),a,'#a8e8ff',3.4]}],
 smoke:[14,'puff',0,1.9,(i,e)=>{const d=hash(i,1)*.5,q=clamp((e-d)/1.35);return[(hash(i,2)-.5)*.35+Math.sin(i+e*2)*.08,q*1.15,(hash(i,3)-.5)*.2,q<=0||q>=1?0:.4*Math.sin(q*3.14)**.6,i,'#8a8296',1]}],
 puff:[10,'puff',0,.6,(i,e)=>{const a=i/10*6.28,q=e/.6;return[Math.cos(a)*.42*Math.sqrt(q),Math.abs(Math.sin(a))*.22*q,Math.sin(a)*.2,.27*(1-q)**.7,i,'#fff3dc',1]}],
 sparkle:[12,'star',1,1.2,(i,e)=>{const a=hash(i,1)*6.28,r=.15+hash(i,2)*.42,q=clamp((e-hash(i,3)*.5)/.65);return[Math.cos(a)*r,Math.sin(a)*r+.1*e,.1,.2*Math.sin(q*3.14),0,'#ffe38a',2.4]}],
 confetti:[70,'flake',0,2.4,(i,e)=>{const a=hash(i,1)*6.28,v=1+hash(i,2)*2;return[Math.cos(a)*v*.5*(1-Math.exp(-e*2)),(1.6+hash(i,3)*1.6)*(1-Math.exp(-e*2.4))-e*e*.45,Math.sin(a)*.5,.075*(e<2?1:(2.4-e)/.4)*Math.abs(Math.cos(e*7+i)),i,['#e2533e','#f3bf3d','#3d9a94','#fff3dc','#8a6ad0'][i%5],1]}],
 splash:[24,'flake',0,.9,(i,e)=>{const a=hash(i,1)*6.28,v=.6+hash(i,2);return[Math.cos(a)*v*e,(1.6+hash(i,3)*1.6)*e-4.4*e*e,Math.sin(a)*v*e*.5,.085*(1-e/.9),0,'#a8dcf0',1]}],
 flash:[1,'dot',1,.32,(i,e)=>[0,0,.2,2.4*(1-e/.32),0,'#fff2c8',2.4]]};
export const BURSTS=Object.keys(BURST);
const Q=new THREE.Quaternion(),Z=new THREE.Vector3(0,0,1),M=new THREE.Matrix4(),C=new THREE.Color(),VV=new THREE.Vector3(),SS=new THREE.Vector3();
function fill(m,i,cam,x,y,z,s,rot,col,br,sy=1){Q.setFromAxisAngle(Z,rot||0).premultiply(cam.quaternion);M.compose(VV.set(x,y,z),Q,SS.set(s,s*sy,s));m.setMatrixAt(i,M);m.setColorAt(i,C.set(col).multiplyScalar(br))}
export class Fx{
 constructor(scene,ambient,bursts){this.scene=scene;this.a=ambient.filter(n=>AMB[n]).map(n=>{const c=AMB[n],m=cloud(c[0],c[1],c[2]);scene.add(m);return[c,m]});this.b=bursts.filter(b=>BURST[b.do]).map(b=>{const c=BURST[b.do],m=cloud(c[1],c[0],c[2]);scene.add(m);return[c,m,b]})}
 update(t,abs,cam,target){for(const[c,m]of this.a){for(let i=0;i<c[1];i++){const[x,y,z,s,r,col,br]=c[3](i,abs+20);const near=smooth((Math.hypot(x-cam.position.x,y-cam.position.y,z-cam.position.z)-1.4)/2.6);fill(m,i,cam,x,y,z,s*(c[2]?Math.max(.001,near):1),r,col,br)}m.instanceMatrix.needsUpdate=m.instanceColor.needsUpdate=true}
  for(const[c,m,b]of this.b){const e=t-b.t;m.visible=e>=0&&e<c[3];if(!m.visible)continue;const p=target(b.target,b.t)||VV.set(0,1,0).clone(),k=b.amount||1;
   const rt=new THREE.Vector3(1,0,0).applyQuaternion(cam.quaternion),fw=new THREE.Vector3(0,0,1).applyQuaternion(cam.quaternion);
   for(let i=0;i<c[0];i++){const[x,y,z,s,r,col,br]=c[4](i,e);fill(m,i,cam,p.x+(rt.x*x+fw.x*z)*k,p.y+y*k,p.z+(rt.z*x+fw.z*z)*k,s*k,r,b.color||col,br)}m.instanceMatrix.needsUpdate=m.instanceColor.needsUpdate=true}}
 free(){for(const x of[...this.a.map(q=>q[1]),...this.b.map(q=>q[1])]){this.scene.remove(x);x.geometry.dispose();x.material.dispose();x.dispose()}}}
