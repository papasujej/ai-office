// Weather, floating life and bursts. Every particle is a small real 3D object that gets the same ink outline as the set; only light and mist are soft.
import * as THREE from 'three';
import {FLAT2,toon} from './paint.js';
import {paintGeo} from './kit.js';
import {hash,clamp,smooth,seedOf,lerp} from './util.js';
const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z),TAU=Math.PI*2,geos={},wrap=(a,c,s)=>c+((a-c+s/2)%s+s)%s-s/2;
const poly=(pts,d=.12)=>{const g=new THREE.ExtrudeGeometry(new THREE.Shape(pts.map(p=>new THREE.Vector2(...p))),{depth:d,bevelEnabled:true,bevelThickness:.03,bevelSize:.03,bevelSegments:1,curveSegments:6});g.translate(0,0,-d/2);return g};
const starPts=(n,a,b)=>Array.from({length:n*2},(_,i)=>{const r=i%2?b:a,t=i/n*Math.PI+Math.PI/2;return[Math.cos(t)*r,Math.sin(t)*r]});
const GEO={ // unit-size shapes
 ball:()=>new THREE.SphereGeometry(.5,12,8),chip:()=>new THREE.BoxGeometry(1,.62,.06),shard:()=>new THREE.TetrahedronGeometry(.6),coin:()=>new THREE.CylinderGeometry(.5,.5,.13,18).rotateX(Math.PI/2),drop:()=>new THREE.SphereGeometry(.4,8,6).scale(.62,1.5,.62),stick:()=>new THREE.CylinderGeometry(.03,.03,1,5),flake:()=>new THREE.IcosahedronGeometry(.5,0),
 puff:()=>{const g=new THREE.IcosahedronGeometry(.5,2),p=g.attributes.position;for(let i=0;i<p.count;i++){const k=1+.17*Math.sin(p.getX(i)*13+1)*Math.cos(p.getY(i)*11)+.1*Math.sin(p.getZ(i)*15);p.setXYZ(i,p.getX(i)*k,p.getY(i)*k,p.getZ(i)*k)}g.computeVertexNormals();return g},
 leaf:()=>{const g=new THREE.SphereGeometry(.5,8,6);g.scale(1,.12,.5);return g},paper:()=>{const g=new THREE.PlaneGeometry(1,1.3,4,1),p=g.attributes.position;for(let i=0;i<p.count;i++)p.setZ(i,.12*Math.sin(p.getX(i)*4));g.computeVertexNormals();return g},bill:()=>{const g=new THREE.PlaneGeometry(1,.46,5,1),p=g.attributes.position;for(let i=0;i<p.count;i++)p.setZ(i,.1*Math.sin(p.getX(i)*5));g.computeVertexNormals();return g},
 star:()=>poly(starPts(5,.5,.23)),spark:()=>poly(starPts(4,.5,.1),.05),bird:()=>{const s=.5;return poly([[0,0],[-s*.5,.2],[-s,.1],[-s*.55,.09],[0,-.12],[s*.55,.09],[s,.1],[s*.5,.2]],.05)},bang:()=>{const a=poly([[-.12,.5],[.12,.5],[.07,-.12],[-.07,-.12]]),b=new THREE.SphereGeometry(.1,10,8).translate(0,-.34,0).toNonIndexed();return join([a,b])},
 heart:()=>{const s=new THREE.Shape();s.moveTo(0,-.45);s.bezierCurveTo(-.75,.05,-.4,.62,0,.24);s.bezierCurveTo(.4,.62,.75,.05,0,-.45);const g=new THREE.ExtrudeGeometry(s,{depth:.12,bevelEnabled:true,bevelThickness:.04,bevelSize:.04,bevelSegments:2});g.translate(0,0,-.06);return g},
 what:()=>{const t=new THREE.TorusGeometry(.2,.075,8,20,Math.PI*1.35).rotateZ(-Math.PI*.42).translate(0,.26,0).toNonIndexed(),s=new THREE.CylinderGeometry(.07,.07,.2,10).translate(.03,-.05,0).toNonIndexed(),d=new THREE.SphereGeometry(.09,10,8).translate(.03,-.32,0).toNonIndexed();return join([t,s,d])},
 note:()=>{const a=new THREE.SphereGeometry(.17,12,8).scale(1.2,.85,.7).translate(-.12,-.34,0).toNonIndexed(),b=new THREE.BoxGeometry(.06,.75,.06).translate(.06,.02,0).toNonIndexed(),c=new THREE.BoxGeometry(.3,.12,.06).rotateZ(-.5).translate(.18,.3,0).toNonIndexed();return join([a,b,c])},zed:()=>poly([[-.36,.42],[.36,.42],[.36,.26],[-.06,-.26],[.36,-.26],[.36,-.42],[-.36,-.42],[-.36,-.26],[.06,.26],[-.36,.26]])};
function join(list){const n=list.reduce((a,g)=>a+g.attributes.position.count,0),p=new Float32Array(n*3),q=new Float32Array(n*3);let o=0;for(let g of list){if(g.index)g=g.toNonIndexed();p.set(g.attributes.position.array,o*3);q.set(g.attributes.normal.array,o*3);o+=g.attributes.position.count}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('normal',new THREE.BufferAttribute(q,3));return g}
const geo=n=>geos[n]??=paintGeo(GEO[n]());
const pick=(a,i)=>a[i%a.length],PAPER=['#f7efdc','#efe3c6','#fffaf0'],CONF=['#e2533e','#f3bf3d','#3d9a94','#fff3dc','#8a6ad0','#4a8ad8'];
// kind: solid (inked, lit) | light (additive, no ink) | mist (soft, no ink)
// Moving air: fn(i,t,c) -> [x,y,z, size|[sx,sy,sz], rx,ry,rz, colour]. c is the point the camera looks at, so weather fills the picture but stays fixed in the world.
const AIR={
 dust:{g:'ball',n:46,kind:'light',fn:(i,t,c)=>[wrap(hash(i,1)*6+Math.sin(t*.3+i)*.3+t*.06,c.x,6),wrap(hash(i,2)*3.4+t*.05,c.y,3.4),wrap(hash(i,3)*5,c.z,5),.009+.012*hash(i,4),0,0,0,'#ffe2a8']},
 fireflies:{g:'ball',n:30,kind:'light',fn:(i,t)=>{const on=Math.max(0,Math.sin(t*(.7+hash(i,4))+hash(i,5)*20))**4;return[(hash(i,1)-.5)*11+Math.sin(t*.5+i)*.6,.3+hash(i,2)*2.4+Math.sin(t*.7+i*2)*.25,2-hash(i,3)*7,.05*on+.001,0,0,0,'#e4ff7a']}},
 rain:{g:'stick',n:320,kind:'mist',a:.55,fn:(i,t,c)=>[wrap(hash(i,1)*14-t*.7,c.x,14),wrap(hash(i,2)*8-t*(12+3*hash(i,5)),2.8,8),wrap(hash(i,3)*12,c.z,12),[.2,.3+.25*hash(i,6),.2],0,0,-.06,'#e4f0ff']},
 snow:{g:'flake',n:260,kind:'solid',fn:(i,t,c)=>[wrap(hash(i,1)*14+Math.sin(t*.9+i)*.4,c.x,14),wrap(hash(i,2)*8-t*(.7+.7*hash(i,5)),2.8,8),wrap(hash(i,3)*12,c.z,12),.03+.035*hash(i,4),t+i,t*.7,0,'#ffffff']},
 leaves:{g:'leaf',n:34,kind:'solid',fn:(i,t,c)=>[wrap(hash(i,1)*12+t*(.9+hash(i,6)),c.x,12),wrap(hash(i,2)*5-t*(.4+.4*hash(i,5))+Math.sin(t*2+i)*.12,2,5),wrap(hash(i,3)*8,c.z,8),.1+.06*hash(i,4),t*2.2+i,t*1.4,Math.sin(t*3+i),pick(['#e2733a','#f3bf3d','#b8453b','#c98a3a'],i)]},
 petals:{g:'leaf',n:40,kind:'solid',fn:(i,t,c)=>[wrap(hash(i,1)*12+t*.6,c.x,12),wrap(hash(i,2)*5-t*(.35+.3*hash(i,5)),2,5),wrap(hash(i,3)*8,c.z,8),.075,t*1.8+i,t*1.1,Math.sin(t*2+i),pick(['#ffc4d4','#ff9fbb','#fff0f2'],i)]},
 tumble:{g:'paper',n:7,kind:'solid',fn:(i,t,c)=>{const x=wrap(hash(i,1)*16+t*(1.1+hash(i,2)),c.x,16);return[x,.12+Math.abs(Math.sin(t*2.6+i*2))*.4*hash(i,3),wrap(hash(i,4)*7,c.z,7),.2,t*3+i,i,t*4,pick(PAPER,i)]}},
 embers:{g:'shard',n:44,kind:'light',fn:(i,t)=>{const p=(hash(i,2)+t*.28)%1;return[(hash(i,1)-.5)*3+Math.sin(t*2+i)*.25*p,p*3,(hash(i,3)-.5)*3,.04*(1-p),t*3,i,0,'#ff9a3a']}},
 bubbles:{g:'ball',n:26,kind:'mist',a:.5,fn:(i,t)=>{const p=(hash(i,2)+t*.16)%1;return[(hash(i,1)-.5)*4+Math.sin(t*2+i)*.1,p*3,(hash(i,3)-.4)*3,.07+.07*hash(i,4),0,0,0,'#d5f2f8']}},
 steam:{g:'puff',n:9,kind:'mist',a:.42,fn:(i,t)=>{const p=(hash(i,2)+t*.34)%1;return[(hash(i,1)-.5)*.14+Math.sin(t*1.7+i)*.07*p*2,p*.8,(hash(i,3)-.5)*.1,(.05+.2*p)*Math.sin(Math.PI*p)**.5,i,t*.3,0,'#ffffff']}},
 smoke:{g:'puff',n:12,kind:'solid',fn:(i,t)=>{const p=(hash(i,2)+t*.17)%1;return[(hash(i,1)-.5)*.2+p*.9+Math.sin(t+i)*.08,p*2.6,(hash(i,3)-.5)*.2,(.14+.6*p)*Math.sin(Math.PI*p)**.45,i,t*.2,0,pick(['#cfc6c4','#b8aeb0','#e2dad4'],i)]}},
 birds:{g:'bird',n:7,kind:'solid',fn:(i,t)=>{const x=((hash(i,1)*30+t*(1.6+hash(i,2)))%30)-15;return[x,5.2+hash(i,3)*2.6+Math.sin(t*1.3+i)*.2,-9-hash(i,4)*9,[.55,.55*(.35+.9*Math.abs(Math.sin(t*(7+hash(i,5)*3)+i))),.55],0,0,0,pick(['#3a3340','#574a58'],i)]}},
 pigeons:{g:'bird',n:9,kind:'solid',fn:(i,t)=>{const a=t*(.5+.2*hash(i,2))+i*.7,r=3+hash(i,1)*3;return[Math.cos(a)*r,3+hash(i,3)*1.6+Math.sin(t*2+i)*.2,-3+Math.sin(a)*r*.6,[.42,.42*(.35+.9*Math.abs(Math.sin(t*9+i))),.42],0,0,.1,pick(['#8c93a4','#6f7688','#c9c4c0'],i)]}},
 butterflies:{g:'bird',n:6,kind:'solid',fn:(i,t)=>[(hash(i,1)-.5)*7+Math.sin(t*.8+i)*.7,.7+hash(i,2)*1.1+Math.sin(t*2.4+i*2)*.2,1-hash(i,3)*3,[.16*(.3+Math.abs(Math.sin(t*8+i))),.16,.16],-.7,0,Math.sin(t+i)*.4,pick(['#f3a23d','#5aa0e0','#f4e06a'],i)]},
 cash_rain:{g:'bill',n:80,kind:'solid',fn:(i,t,c)=>[wrap(hash(i,1)*9+Math.sin(t*1.5+i)*.3,c.x,9),wrap(hash(i,2)*6-t*(.8+.5*hash(i,5)),2.4,6),wrap(hash(i,3)*7,c.z,7),.24,Math.sin(t*2+i)*1.2,t*1.3+i,Math.sin(t*3+i)*.6,pick(['#8fbf7f','#a9d094','#79ab6c'],i)]},
 confetti_rain:{g:'chip',n:150,kind:'solid',fn:(i,t,c)=>[wrap(hash(i,1)*10+Math.sin(t*2+i)*.25,c.x,10),wrap(hash(i,2)*6-t*(1+.6*hash(i,5)),2.4,6),wrap(hash(i,3)*7,c.z,7),.075,t*5+i,t*3,i,pick(CONF,i)]}};
// One-off effects: fn(i,e,L,a) with e seconds since the start, L its length; offsets from the target.
const out=(e,k)=>1-Math.exp(-e*k),B=(g,n,L,fn,o={})=>({g,n,L,fn,kind:'solid',...o}),dir=(i,k=0)=>{const a=hash(i,1+k)*TAU,b=(hash(i,2+k)-.35)*2;return[Math.cos(a),b,Math.sin(a)]};
const BURST={
 sparks:B('shard',36,.8,(i,e,L)=>{const d=dir(i),v=1.4+hash(i,3)*2.4;return[d[0]*v*e,(d[1]*v+1.4)*e-4*e*e,d[2]*v*e*.7,.055*(1-e/L),e*9,i,0,pick(['#ffd060','#fff2b0','#ff9a3a'],i)]},{kind:'light'}),
 poof:B('puff',16,.75,(i,e,L)=>{const a=i/16*TAU,k=out(e,7);return[Math.cos(a)*.55*k*(.7+.5*hash(i,3)),(.1+.4*hash(i,4))*k,Math.sin(a)*.4*k,.36*(1-smooth(e/L))*(.6+.6*hash(i,5)),i,e*2,0,pick(['#fff3dc','#efe0c8','#ffffff'],i)]}),
 dust_puff:B('puff',12,.7,(i,e,L)=>{const a=i/12*TAU,k=out(e,6);return[Math.cos(a)*.7*k,.08+.16*hash(i,4)*k,Math.sin(a)*.35*k,.26*(1-smooth(e/L))*(.5+.6*hash(i,5)),i,e,0,pick(['#d9bf94','#c9a87a','#ead6b2'],i)]}),
 smoke_burst:B('puff',20,2,(i,e,L)=>{const d=hash(i,1)*.7,q=clamp((e-d)/(L-d));return[(hash(i,2)-.5)*.5+Math.sin(i+e*2)*.1,q*1.9,(hash(i,3)-.5)*.3,q<=0||q>=1?0:.5*Math.sin(q*Math.PI)**.6,i,e*.5,0,pick(['#8a8296','#a59dac','#6f6880'],i)]}),
 explode:B('puff',46,1.5,(i,e,L)=>{const d=dir(i),k=out(e,6)*(1.1+hash(i,3)*1.2),hot=i%3===0;return[d[0]*k,Math.max(-.3,d[1]*k*.8+.5*e),d[2]*k*.7,(.3+.45*hash(i,5))*(1-smooth(e/L))*(hot?1:1.25),i,e*2,0,e<.35?pick(['#ffe07a','#ff9a3a','#fff6d0'],i):e<.7&&hot?'#ff7a2a':pick(['#6a5a64','#8a7a80','#4a4048'],i)]},{hit:1}),
 debris:B('chip',26,1.3,(i,e,L)=>{const d=dir(i),v=1.6+hash(i,3)*2.4,y=(1.4+hash(i,4)*2.6)*e-4.6*e*e;return[d[0]*v*e,Math.max(-.6,y),d[2]*v*e*.7,(.1+.12*hash(i,5))*(e>L-.2?(L-e)/.2:1),e*8+i,e*6,i,pick(['#a5734a','#c79a6a','#7a5236','#d8c4a0'],i)]}),
 confetti:B('chip',110,2.6,(i,e,L)=>{const d=dir(i),v=1+hash(i,3)*2;return[d[0]*v*.75*out(e,2.4),(1.7+hash(i,4)*2)*out(e,3)-e*e*.42,d[2]*v*.5*out(e,2.4),.085*(e>L-.3?(L-e)/.3:1),e*7+i,e*5,i,pick(CONF,i)]}),
 coins:B('coin',30,1.5,(i,e,L)=>{const d=dir(i),v=.5+hash(i,3)*1.3,y=(2+hash(i,4)*1.8)*e-4.7*e*e;return[d[0]*v*e,Math.max(-.5,y),d[2]*v*e*.7,.12*(e>L-.2?(L-e)/.2:1),e*9+i,e*7,0,pick(['#ffcf3f','#f0b22c','#ffe07a'],i)]}),
 cash:B('bill',40,2.6,(i,e,L)=>{const d=dir(i),v=.8+hash(i,3)*1.6;return[d[0]*v*.8*out(e,2),(1.4+hash(i,4)*1.6)*out(e,2.6)-e*e*.3,d[2]*v*.6*out(e,2),.24*(e>L-.25?(L-e)/.25:1),Math.sin(e*4+i)*1.2,e*2+i,Math.sin(e*5+i)*.8,pick(['#8fbf7f','#a9d094','#79ab6c'],i)]}),
 papers:B('paper',26,2.4,(i,e,L)=>{const d=dir(i),v=.8+hash(i,3)*1.5;return[d[0]*v*.9*out(e,2),(1.3+hash(i,4)*1.5)*out(e,2.6)-e*e*.32,d[2]*v*.6*out(e,2),.2*(e>L-.25?(L-e)/.25:1),Math.sin(e*3+i),e*2+i,Math.sin(e*4+i)*.8,pick(PAPER,i)]}),
 splash:B('drop',34,1,(i,e,L)=>{const d=dir(i),v=.6+hash(i,3)*1.4;return[d[0]*v*e,(2+hash(i,4)*1.8)*e-4.8*e*e,d[2]*v*e*.6,.13*(1-e/L),0,0,-d[0]*e,pick(['#8fd0ea','#c4ecf8','#5fb0d8'],i)]}),
 stars:B('star',6,1.6,(i,e,L)=>{const a=e*4.4+i/6*TAU;return[Math.cos(a)*.36,.12*Math.sin(a*2),Math.sin(a)*.2,.14*smooth(e/.12)*smooth((L-e)/.25),0,a,0,'#ffd84a']}),
 sparkle:B('spark',12,1.1,(i,e)=>{const d=dir(i),q=clamp((e-hash(i,3)*.5)/.6);return[d[0]*.42,d[1]*.34+.12*e,d[2]*.2+.12,.2*Math.sin(q*Math.PI),0,0,e*2,'#fff2a0']},{kind:'light'}),
 hearts:B('heart',7,1.6,(i,e,L)=>{const d=hash(i,3)*.5,q=clamp((e-d)/(L-d));return[(hash(i,1)-.5)*.8+Math.sin(e*4+i)*.06,q*1,.1,.2*Math.sin(q*Math.PI)**.5,0,Math.sin(e*3+i)*.5,0,pick(['#ff5a6e','#ff8a9a'],i)]}),
 question:B('what',1,1.3,(i,e,L)=>[0,.12*out(e,6)+.03*Math.sin(e*6),.08,.52*(1+.25*Math.sin(Math.min(1,e/.25)*Math.PI))*smooth(e/.1)*smooth((L-e)/.15),0,Math.sin(e*3)*.35,Math.sin(e*4)*.12,'#ffd84a'],{over:1}),
 exclaim:B('bang',1,1,(i,e,L)=>[0,.12*out(e,8),.08,.6*(1+.35*Math.sin(Math.min(1,e/.22)*Math.PI))*smooth(e/.07)*smooth((L-e)/.12),0,Math.sin(e*5)*.25,Math.sin(e*30)*.08*Math.exp(-e*5),'#ff4a3a'],{over:1}),
 notes:B('note',6,2,(i,e,L)=>{const d=i*.24,q=clamp((e-d)/(L-d));return[(hash(i,1)-.5)*1+Math.sin(e*3+i)*.1,q*.9,.1,.24*Math.sin(q*Math.PI)**.5,0,Math.sin(e*3)*.5,Math.sin(e*4+i)*.25,pick(CONF,i)]},{over:1}),
 zzz:B('zed',4,2.4,(i,e,L)=>{const q=clamp((e-i*.45)/(L-i*.45));return[.12+q*.4,q*.8,.1,(.1+.14*q)*Math.sin(q*Math.PI)**.5*1.3,0,0,Math.sin(e*2+i)*.2,'#cfe0ff']},{over:1}),
 tears:B('drop',16,1.4,(i,e,L)=>{const s=i%2?1:-1,q=(e*1.7+hash(i,2))%1;return[s*(.1+.42*q),.06+.28*q-1*q*q,.12,.075*(1-q*.4)*smooth(e/.1)*smooth((L-e)/.2),0,0,s*.5,'#8fd8f5']}),
 sweat:B('drop',4,1.1,(i,e,L)=>{const s=i%2?1:-1,k=out(e,6);return[s*(.24+.18*k*(1+i*.12)),.16+.12*k-.5*e*e+i*.03,.1,.085*smooth((L-e)/.2),0,0,s*.7,'#a8e2f8']}),
 anger:B('spark',4,1,(i,e,L)=>{const a=i/4*TAU+.4;return[.3+Math.cos(a)*.08,.24+Math.sin(a)*.08,.12,.17*(1+.2*Math.sin(e*18))*smooth((L-e)/.15),0,0,a,'#ff3a2a']}),
 lines:B('stick',18,.45,(i,e,L)=>{const a=i/18*TAU+hash(i,1)*.2,r=.5+1.1*out(e,9);return[Math.cos(a)*r,Math.sin(a)*r,.05,[1.4,.34*(1-e/L)*(.6+.7*hash(i,2)),1.4],0,0,a-Math.PI/2,'#fffaf0']},{over:1}),
 bolt:B('shard',14,.4,(i,e,L)=>{const f=Math.floor(e*26);return[(hash(i,f)-.5)*.5,(hash(i,f+9)-.5)*.6,.1,.14*(e<L-.05?1:0),i,f,0,pick(['#bfeaff','#ffffff'],i)]},{kind:'light'}),
 fire:B('puff',26,2.4,(i,e,L)=>{const q=(hash(i,2)+e*1.3)%1;return[(hash(i,1)-.5)*.5*(1-q*.6)+Math.sin(e*7+i)*.05,q*1,(hash(i,3)-.5)*.3,.34*(1-q)*smooth(e/.25)*smooth((L-e)/.3),i,e*3,0,q<.3?'#fff0a0':q<.6?'#ffb03a':'#f0602a']}),
 flash:{L:.01,n:0}};
export const AMBIENT=Object.keys(AIR),BURSTS=Object.keys(BURST);
const Q=new THREE.Quaternion(),E=new THREE.Euler(),M=new THREE.Matrix4(),P=V(),S3=V(),C=new THREE.Color(),mats={};
const mat=(kind,a)=>mats[kind+a]??=kind==='solid'?FLAT2:new THREE.MeshBasicMaterial({color:'#fff',transparent:true,depthWrite:false,opacity:a??1,blending:kind==='light'?THREE.AdditiveBlending:THREE.NormalBlending,fog:kind!=='light',side:THREE.DoubleSide});
class Cloud{constructor(scene,d){this.d=d;const m=this.m=new THREE.InstancedMesh(geo(d.g),mat(d.kind,d.a),d.n);m.frustumCulled=false;m.castShadow=d.kind==='solid'&&d.n<60;for(let i=0;i<d.n;i++)m.setColorAt(i,C.set('#fff'));if(d.kind!=='solid')m.layers.set(2);if(d.over)m.castShadow=false;scene.add(m)}
 set(i,q,o,s=1,col){const[x,y,z,z0,rx,ry,rz,c]=q;E.set(rx||0,ry||0,rz||0);const k=Array.isArray(z0)?z0:[z0,z0,z0];M.compose(P.set(x*s+o.x,y*s+o.y,z*s+o.z),Q.setFromEuler(E),S3.set(...k.map(v=>Math.max(1e-5,v*s))));this.m.setMatrixAt(i,M);this.m.setColorAt(i,C.set(col?(Array.isArray(col)?col[i%col.length]:col):c||'#ffffff'))}
 done(){this.m.instanceMatrix.needsUpdate=true;this.m.instanceColor.needsUpdate=true}
 free(){this.m.removeFromParent();this.m.dispose()}}
export class Fx{
 constructor(scene,air,acts,S){this.S=S;this.air=[];this.bursts=[];for(const a of air){const o=typeof a==='string'?{kind:a}:a,d=AIR[o.kind];if(!d)throw Error('Unknown effect: '+o.kind);this.air.push([new Cloud(scene,{...d,n:Math.min(500,Math.round(d.n*(o.amount||1)))}),o,d])}
  for(const a of acts){if(a.do==='flash')continue;const d=BURST[a.do];if(!d)throw Error('Unknown effect: '+a.do);const L=a.for||d.L;this.bursts.push([new Cloud(scene,{...d,n:Math.min(300,Math.round(d.n*(a.n||1)))}),a,d,L]);if(d.hit)S.hits.push({t:a.t,a:1.6})}}
 update(t,abs,cam){const c=this.S.path.at(t).look,z=V();for(const[k,o,d]of this.air){const p=o.at?this.S.point(o.at,t)||z:z,fixed=!!o.at;for(let i=0;i<k.d.n;i++)k.set(i,d.fn(i,abs,c),fixed?p:z,o.size||1,o.color);k.done()}
  for(const[k,a,d,L]of this.bursts){const e=t-a.t,on=e>=0&&e<L;k.m.visible=on;if(!on)continue;const p=(a.follow===false?this.S.point(a.at,a.t):this.S.point(a.at,t))||V(0,1,0);if(d.over){const who=this.S.actors[a.at];p.y+=who?.38*who.size:.35;p.add(cam.position.clone().sub(p).setY(0).normalize().multiplyScalar(.1))}const sd=seedOf(a.do+a.t)%97;for(let i=0;i<k.d.n;i++)k.set(i,d.fn(i+sd*0,e,L,a),p,a.size||1,a.color);k.done()}}
 free(){for(const[k]of[...this.air,...this.bursts])k.free()}}
