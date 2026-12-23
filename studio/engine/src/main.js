import * as THREE from 'three';
import {Stage} from './stage.js';
import {Post} from './post.js';
import {caption,label,cover} from './letters.js';
import {SETS,LIGHTS,buildSet} from './sets.js';
import {PROPS,makeProp} from './props.js';
import {FACES,Rig,rest,faceOf,DIMS,REGION} from './toon.js';
import {texture} from './paint.js';
import {ITEMS} from './items.js';
import {AMBIENT,BURSTS} from './fx.js';
import {PATTERNS,slab,plain,gpu,warm} from './util.js';
const canvas=document.getElementById('stage'),r=new THREE.WebGLRenderer({canvas,antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFSoftShadowMap;r.outputColorSpace=THREE.LinearSRGBColorSpace;r.setPixelRatio(1);gpu.r=r;
const post=new Post(r),hc=document.createElement('canvas'),hg=hc.getContext('2d'),ht=new THREE.CanvasTexture(hc);ht.colorSpace=THREE.NoColorSpace;
let scene=null,stage=null,at=-1,W=540,H=960,SS=1,errors=[];
addEventListener('error',e=>errors.push(String(e.message)));addEventListener('unhandledrejection',e=>errors.push(String(e.reason)));canvas.addEventListener('webglcontextlost',()=>errors.push('WebGL context lost'));
const D=window.DirectorTimeline={
 get duration(){return scene?.duration||0},get errors(){return errors.concat(r.info.programs?.filter(p=>p.diagnostics&&!p.diagnostics.runnable).map(p=>p.diagnostics.programLog)||[])},get scene(){return scene},
 gpu(){const g=r.getContext(),e=g.getExtension('WEBGL_debug_renderer_info');return e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):'unknown'},
 vocabulary(){return{sets:Object.fromEntries(SETS.map(n=>{const s=buildSet(n);for(const p of Object.values(s.props))p.apply(0,[],()=>null);s.g.updateMatrixWorld(true);const r3=v=>v.map(x=>+x.toFixed(2));return[n,{marks:Object.fromEntries(Object.entries(s.marks).map(([k,v])=>[k,r3(v)])),props:Object.fromEntries(Object.entries(s.props).map(([k,p])=>[k,{type:p.type,at:r3(p.world().toArray()),radius:+p.radius.toFixed(2)}]))}]})),lights:Object.keys(LIGHTS),props:PROPS,kinds:Object.fromEntries(PROPS.map(n=>{const p=makeProp('x',n);return[n,{anchor:p.anchor.toArray().map(x=>+x.toFixed(2)),radius:p.radius}]})),items:ITEMS,faces:FACES,fx:AMBIENT,bursts:BURSTS,patterns:Object.fromEntries(Object.entries(PATTERNS).map(([k,p])=>[k,{seconds:+p.seq.reduce((a,b)=>a+b,0).toFixed(2),repeats:p.loop,seq:p.seq}]))}},
 size(w,h,ss=1){W=w;H=h;SS=ss;r.setSize(w,h,false);post.size(w,h,ss);hc.width=w;hc.height=h;ht.dispose();ht.needsUpdate=true;warm(ht);if(stage){stage.prep=false}},
 load(s){scene=s;if(stage){stage.free();stage=null}at=-1;errors=[];return s.duration},
 setTime(t,o={}){
  if(!scene)return;t=Math.max(0,Math.min(t,scene.duration-1e-4));let i=scene.shots.findIndex(s=>t>=s.start-1e-6&&t<s.end-1e-6);if(i<0)i=scene.shots.length-1;const s=scene.shots[i];
  if(i!==at){stage?.free();stage=new Stage(s,scene.cast);at=i}
  const lt=t-s.start,q=stage.update(lt,W,H,(s.offset??s.start)+lt);let hud=null;
  const paint=()=>{if(!hud){hg.setTransform(1,0,0,1,0,0);hg.clearRect(0,0,W,H);hud=ht}};
  for(const a of stage.labels){const e=lt-a.t,d=a.for||1.8;if(e<0||e>d)continue;const p=stage.screen(a.target,lt,W,H);if(p){paint();label(hg,W,H,a.text,p[0],p[1],Math.min(e/.2,(d-e)/.12),e)}}
  if(o.cover){paint();cover(hg,W,H,o.cover)}if(o.captions&&scene.cues?.length){paint();caption(hg,W,H,scene.cues,t)}
  if(hud)ht.needsUpdate=true;post.render(stage.scene,stage.cam,{...q,hud,flip:o.flip?1:0,seed:Math.round(lt*12)%7,cards:b=>stage.cards(b)})},
 // Storyboard check: is every figure in frame, uncropped and not hidden behind scenery?
 report(i,times){const s=scene.shots[i],out=[];for(const lt of times){D.setTime(s.start+lt);const b=stage.boxes(lt),px=new Uint8Array(4),row={t:lt,cast:{},focus:{},reach:{},clear:{}};for(const a of Object.values(stage.actors))if(a.gap!==null)row.reach[a.id]=+a.gap.toFixed(3);
   for(const id in b){const q=b[id],w=q.x1-q.x0,h=q.y1-q.y0,ix=Math.max(0,Math.min(1,q.x1)-Math.max(0,q.x0)),iy=Math.max(0,Math.min(1,q.y1)-Math.max(0,q.y0));let seen=false;if(!q.behind&&q.head[0]>0&&q.head[0]<1&&q.head[1]>0&&q.head[1]<1){for(const[dx,dy]of[[0,0],[-.02,0],[.02,0],[0,.015]]){r.readRenderTargetPixels(post.g,Math.floor(Math.min(.999,Math.max(0,q.head[0]+dx))*post.W),Math.floor((1-Math.min(.999,Math.max(.001,q.head[1]+dy)))*post.H),1,1,px);if(px[3]>90&&px[3]<170&&Math.round(px[0]/255*16)===q.id)seen=true}}
    let vis=0,all=0;for(const[x,y]of q.body){if(q.behind||x<=0||x>=1||y<=0||y>=1)continue;all++;r.readRenderTargetPixels(post.g,Math.floor(x*post.W),Math.floor((1-y)*post.H),1,1,px);if(px[3]>90&&px[3]<170&&Math.round(px[0]/255*16)===q.id)vis++}
    row.cast[id]={box:[q.x0,q.y0,q.x1,q.y1].map(v=>+v.toFixed(3)),inside:+(ix*iy/Math.max(1e-6,w*h)).toFixed(3),head:seen,body:all?+(vis/all).toFixed(2):null,shown:q.shown}}
   for(const n of[].concat(s.camera.on||[])){if(b[n])continue;const p=stage.target(n,lt,stage.cam,false);if(p){const far=p.distanceTo(stage.cam.position);p.project(stage.cam);const x=(p.x+1)/2,y=(1-p.y)/2;row.focus[n]=[+x.toFixed(3),+y.toFixed(3)];if(stage.props[n]){let c=stage.blockers(n);if(x>0&&x<1&&y>0&&y<1){r.readRenderTargetPixels(post.g,Math.floor(x*post.W),Math.floor((1-y)*post.H),1,1,px);const who=Math.round(px[0]/255*16);if(px[3]>90&&px[3]<170&&Object.values(b).some(q=>q.id===who&&q.depth<far-.05))c=Math.min(c,.3)}row.clear[n]=+c.toFixed(2)}}}
   row.lit=Object.fromEntries([...Object.values(stage.props).filter(p=>p.light&&p.g.visible).map(p=>[p.id,+(p.lv??1).toFixed(2)]),...Object.values(stage.actors).filter(a=>a.point).map(a=>[a.id,+a.glowAt(lt).toFixed(2)])]);const far=stage.view(lt,W/H).dist,ray=stage.blockers();row.near=+ray(Math.max(.4,far*.42)).toFixed(2);row.front=+ray(Math.max(.4,far*.8),true).toFixed(2);out.push(row)}return out},
 // Reusable model sheet: turnaround, proportions, palette and expressions for one character.
 async sheet(def,name){const c=document.createElement('canvas');c.width=1600;c.height=1000;const g=c.getContext('2d'),rig=new Rig(def),bug=def.species==='bug';g.fillStyle=g.createPattern(texture('plaster','#e9d9b4').map.image,'repeat');g.fillRect(0,0,1600,1000);
  const put=(fn,x,y,ppu,crop)=>{const k=document.createElement('canvas');k.width=Math.ceil((REGION.x1-REGION.x0)*ppu);k.height=Math.ceil((REGION.y1-REGION.y0)*ppu);const s=rest(def);s.rim={side:-1,k:.3,color:'#fff2d0'};s.glow=bug?.8:0;s.wing=.8;fn(s);rig.draw(k.getContext('2d'),s,ppu);g.save();if(crop){g.beginPath();g.arc(x,y,crop,0,7);g.fillStyle='rgba(255,250,236,.75)';g.fill();g.clip()}const cy=bug?.55:DIMS[def.species].leg+DIMS[def.species].bh+DIMS[def.species].hh*.5;g.drawImage(k,x+REGION.x0*ppu,crop?y+(cy-REGION.y1)*ppu:y-REGION.y1*ppu);g.restore()};
  g.strokeStyle='rgba(38,19,15,.35)';g.lineWidth=3;g.beginPath();g.moveTo(40,800);g.lineTo(860,800);g.stroke();
  [[0,'front'],[.75,'front'],[.2,'back']].forEach(([t,v],i)=>put(s=>{s.turn=t;s.view=v},160+i*270,800,bug?400:370));
  FACES.forEach((f,i)=>put(s=>{s.face=faceOf(f);s.turn=.15},975+(i%4)*165,120+Math.floor(i/4)*178,bug?180:160,62));
  g.font='600 20px '+plain('"Avenir Next",sans-serif');g.textAlign='center';g.fillStyle='#26130f';FACES.forEach((f,i)=>g.fillText(f,975+(i%4)*165,206+Math.floor(i/4)*178));
  g.textAlign='left';g.font='900 54px '+slab('"Superclarendon","Rockwell",serif');g.fillText(name||'',50,90);['head','body','accent','limb','hairColor','hatColor'].forEach((k,i)=>{if(!def[k])return;g.fillStyle=def[k];g.strokeStyle='#26130f';g.lineWidth=4;g.beginPath();g.roundRect(920+i*108,810,84,84,12);g.fill();g.stroke();g.fillStyle='#26130f';g.font='600 16px '+plain('"Avenir Next",sans-serif');g.fillText(k.replace('Color',''),922+i*108,922)});
  await D.send(g.getImageData(0,0,1600,1000).data)},
 // Frames leave over one local socket. At most two are in flight, so rendering overlaps encoding without piling up memory.
 connect(url){return new Promise((ok,no)=>{ws=new WebSocket(url);ws.binaryType='arraybuffer';ws.onopen=()=>ok(true);ws.onerror=()=>no(Error('Frame socket failed'));ws.onmessage=()=>{flight--;wake?.()}})},
 async send(b){while(flight>1)await new Promise(k=>wake=k);flight++;ws.send(b)},
 async frame(t,o={}){D.setTime(t,{...o,flip:true});const g=r.getContext(),b=buf(W*H*4);g.readPixels(0,0,W,H,g.RGBA,g.UNSIGNED_BYTE,b);const e=g.getError();if(e)errors.push('WebGL error '+e);await D.send(b)},
 async run(t0,n,fps){for(let i=0;i<n;i++)await D.frame(t0+(i+.02)/fps)},
 async flush(){while(flight>0)await new Promise(k=>wake=k)},
 async strip(t,h0,h1){const c=strip(W,h1-h0),g=c.getContext('2d',{willReadFrequently:true});g.clearRect(0,0,c.width,c.height);g.save();caption(g,W,H,scene.cues,t,h0);g.restore();await D.send(g.getImageData(0,0,c.width,c.height).data)}};
let ws=null,flight=0,wake=null,B=null;const buf=n=>B&&B.length===n?B:B=new Uint8Array(n);let C=null;const strip=(w,h)=>{if(!C||C.width!==w||C.height!==h){C=document.createElement('canvas');C.width=w;C.height=h}return C};
D.size(W,H,1);await document.fonts.ready;window.engineReady=true;
