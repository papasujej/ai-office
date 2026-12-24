// One continuous flight per scene. A key says what to look at, how large, and from where; the path between keys is a quick eased move followed by a
// slow drift, so the picture never stands still. Every position is kept inside the set and in front of walls (rule 51).
import * as THREE from 'three';
import {clamp,lerp,smooth,glide,outExpo,outCubic,inCubic,noise,D2R} from './util.js';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
// Height of the picture in metres at the subject. An adult is about 1.45 m tall with a head of 0.45 m.
export const SIZES={macro:0,face:1.8,mid:2.6,full:3.4,wide:5.6,aerial:12};
const LENS={macro:30,face:32,mid:36,full:40,wide:48,aerial:46},HEAD={macro:.45,face:.41,mid:.37,full:.36,wide:.4,aerial:.44},APERTURE={macro:2.1,face:1.5,mid:1.15,full:.8,wide:.42,aerial:.5};
export const ANGLES={front:[0,7],left:[-30,8],right:[30,8],side_left:[-64,4],side_right:[64,4],low:[-10,-10],low_left:[-28,-9],low_right:[28,-9],high:[10,26],high_left:[-30,24],high_right:[30,24],top:[6,66],behind:[168,14],over_left:[148,14],over_right:[-148,14]};
export const DRIFTS=['push','pull','left','right','rise','sink','orbit_left','orbit_right','follow'];
export const TRANSITIONS=['cut','dissolve','whip','wipe','push','iris'];
const DODGES=[[0,0],[14,0],[-14,0],[0,12],[28,0],[-28,0],[20,14],[-20,14],[44,6],[-44,6],[0,26]];
export class CameraPath{
 constructor(shot,S){this.S=S;this.T=shot.end-shot.start;this.shot=shot;const ks=(shot.camera?.length?shot.camera:[{t:0,on:Object.keys(S.actors).slice(0,1),size:'full'}]).slice().sort((a,b)=>a.t-b.t);
  this.keys=ks.map((k,i)=>({move:.45,drift:'push',size:'mid',from:'front',...k,on:[].concat(k.on||[]),roll:k.roll??((i%2?-1:1)*(1+i%3*.6)),i,free:1}));this.keys[0].t=Math.min(0,this.keys[0].t);
  this.big=this.keys.some(k=>k.size==='wide'||k.size==='aerial')}
 // Settle every key once: how far back the camera may go before a wall, and the nearest angle from which nothing stands in front of the subjects.
 settle(asp){this.asp=asp;for(const k of this.keys){k.free=1;k.dodge=[0,0];const end=this.keys[k.i+1]?.t??this.T,ts=[Math.min(k.t+k.move*.8,end),(k.t+end)/2,end].map(t=>clamp(t,0,this.T));if(k.t<=0)ts[0]=0;
   const wall=()=>{k.free=1;let f=1;for(const t of ts){const q=this.frame(k,t);f=Math.min(f,this.S.clear(q.look,q.pos))}k.free=f};
   let best=null;for(const d of DODGES){k.dodge=d;wall();const hid=ts.reduce((a,t)=>{const q=this.frame(k,t);return a+this.S.hidden(q,k.on,t,asp)},0)/ts.length,cost=hid*3+(Math.abs(d[0])+d[1])*.006+(1-k.free)*.5;if(!best||cost<best[0]-1e-6)best=[cost,d,k.free];if(d===DODGES[0]&&hid<.02)break}
   k.dodge=best[1];k.free=best[2]}}
 frame(k,t){const S=this.S,asp=this.asp,subs=k.on.map(n=>S.subject(n,t)).filter(Boolean);if(!subs.length)subs.push({p:V(0,.7,0),h:0,u:.6,yaw:0});const tau=t-k.t,[a0,e0]=ANGLES[k.from]||ANGLES.front;let az=a0+(subs[0].yaw||0)+(k.turn||0)+(k.dodge?.[0]||0),el=e0+(k.lift||0)+(k.dodge?.[1]||0),z=1,sx=k.shift||0,roll=k.roll;
  const sd=Math.sign(roll||1),swing=k.size==='macro'?4:k.size==='aerial'||k.size==='wide'?5:7.5; // the swing is what gives parallax: near and far slide past each other
  switch(k.drift){case'push':z=1.06*Math.exp(-.07*tau);az+=sd*swing*(tau-.6);break;case'pull':z=.93*Math.exp(.08*tau);az+=sd*swing*(tau-.6);break;case'left':az-=9*tau-5;z=1.03-.03*tau;break;case'right':az+=9*tau-5;z=1.03-.03*tau;break;case'rise':el+=5*tau-2.5;az+=sd*4*(tau-.6);z=1+.02*tau;break;case'sink':el-=4.2*tau-2.5;az+=sd*4*(tau-.6);break;case'orbit_left':az-=15*tau-11;break;case'orbit_right':az+=15*tau-11;break;default:z=1.02-.02*tau}
  roll+=Math.sign(k.roll||1)*.45*tau;az+=noise(t*.7,3+k.i)*.7;el+=noise(t*.8,9+k.i)*.45;roll+=noise(t*.6,5)*.4;
  const A=az*D2R,E=clamp(el,-16,86)*D2R,right=V(Math.cos(A),0,-Math.sin(A)),xs=[],ys=[],c=V();
  for(const s of subs){const x=s.p.dot(right),w=s.w??s.u;xs.push(x-w,x+w);if(s.h)ys.push(s.p.y+(k.size==='face'||k.size==='mid'?s.h*.45:0),s.p.y+s.h);else ys.push(s.p.y-s.u,s.p.y+s.u);c.add(s.p)}c.multiplyScalar(1/subs.length);
  const people=subs.filter(s=>s.h),W=Math.max(...xs)-Math.min(...xs),H=Math.max(...ys)-Math.min(...ys);let need=k.size==='macro'?Math.max(...subs.map(s=>s.h?1.15:s.u*4.4)):SIZES[k.size]||2.6;if(k.size==='macro')need=Math.max(need,H*1.5);
  need=Math.max(need,(W+(k.size==='macro'?.1:subs.length>1?.34:0))/asp*(k.size==='macro'?1.05:1),H*(k.size==='macro'?1.4:1.3))*(k.zoom||1)*z;
  const fov=(k.lens||LENS[k.size]||38)+(S.set.indoor?6:0),d0=need/2/Math.tan(fov*D2R/2),mid=(Math.max(...xs)+Math.min(...xs))/2,look=c.clone().add(right.clone().multiplyScalar(mid-c.dot(right)));
  if(people.length&&k.size!=='macro'){const hy=people.reduce((a,s)=>a+s.p.y+s.h*.84,0)/people.length,only=people.length===subs.length;const hd=Math.min(.47,HEAD[k.size]+.09*clamp(need/(SIZES[k.size]||need)-1))+(k.size==='wide'||k.size==='full'?.05*clamp(-e0/9):0);look.y=only||k.size!=='mid'&&k.size!=='face'?hy-(.5-hd)*need:(Math.max(...ys)+Math.min(...ys))/2-.03*need}else look.y=(Math.max(...ys)+Math.min(...ys))/2-.045*need;
  look.add(right.clone().multiplyScalar(sx*need*asp));const dir=V(Math.sin(A)*Math.cos(E),Math.sin(E),Math.cos(A)*Math.cos(E)),pos=look.clone().addScaledVector(dir,d0*k.free),b=S.set.box;if(b)pos.clamp(b[0],b[1]);const fl=S.floor(pos)+clamp(need*.1,.14,.7);if(pos.y<fl)pos.y=fl;
  const d=Math.max(.25,pos.distanceTo(look)),f=clamp(2*Math.atan(need/2/d)/D2R,14,S.set.indoor?78:70);return{pos,look,fov:f,roll,need,focus:Math.max(.2,pos.distanceTo(c)),ap:(k.blur??APERTURE[k.size]??1)*(S.set.dof??1)}}
 // Swing around the subject instead of cutting straight through it.
 blend(a,b,w){const look=a.look.clone().lerp(b.look,w),A=a.pos.clone().sub(a.look),B=b.pos.clone().sub(b.look),la=A.length(),lb=B.length();A.divideScalar(la);B.divideScalar(lb);const dot=clamp(A.dot(B),-1,1),th=Math.acos(dot);let D;if(th<1e-3)D=B.clone();else if(th>3.05){D=A.clone().lerp(B,w).add(V(0,.5*Math.sin(Math.PI*w),0)).normalize()}else D=A.clone().multiplyScalar(Math.sin((1-w)*th)/Math.sin(th)).add(B.clone().multiplyScalar(Math.sin(w*th)/Math.sin(th)));
  const l=Math.exp(lerp(Math.log(la),Math.log(lb),w)),pos=look.clone().addScaledVector(D,l),bx=this.S.set.box;if(bx)pos.clamp(bx[0],bx[1]);const fl=this.S.floor(pos)+.14;if(pos.y<fl)pos.y=fl;const side=Math.sign(b.look.x-a.look.x||1);return{pos,look,fov:lerp(a.fov,b.fov,w),roll:lerp(a.roll,b.roll,w)+Math.sin(Math.PI*w)*2.2*side,need:lerp(a.need,b.need,w),focus:lerp(a.focus,b.focus,w),ap:lerp(a.ap,b.ap,w)}}
 at(t){const K=this.keys,T=this.T;let i=0;for(let j=1;j<K.length;j++)if(t>=K[j].t+K[j].move)i=j;let q=this.frame(K[i],t);for(let j=i+1;j<K.length&&t>K[j].t;j++)q=this.blend(q,this.frame(K[j],t),glide((t-K[j].t)/K[j].move));
  const I=this.shot.in||{},O=this.shot.out||{},spin=a=>{const d=q.pos.clone().sub(q.look);d.applyAxisAngle(V(0,1,0),a*D2R);q.look=q.pos.clone().sub(d)};
  if(I.kind==='whip'&&t<.4)spin((1-outExpo(t/.36))*58*(I.dir||1));if(O.kind==='whip'&&t>T-.2)spin(-inCubic((t-T+.2)/.2)*52*(O.dir||1));
  if(I.kind==='push'&&t<.5){const k=lerp(.36,1,outCubic(t/.5));q.pos.lerpVectors(q.look,q.pos,k)}if(O.kind==='push'&&t>T-.3){const k=1-.72*inCubic((t-T+.3)/.3);q.pos.lerpVectors(q.look,q.pos,k)}
  for(const h of this.S.hits){const e=t-h.t;if(e>=0&&e<.42){const a=h.a*(1-e/.42)**2;q.look.y+=Math.sin(e*70)*.045*a*q.need/3;q.look.x+=Math.sin(e*57+1)*.03*a*q.need/3;q.roll+=Math.sin(e*63)*1.1*a}}
  return q}}
