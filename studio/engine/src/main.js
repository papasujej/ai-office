// The page the renderer talks to: load a film, show any moment of it, check a shot, draw a character sheet, stream frames.
import * as THREE from 'three';
import {Stage,getSet,freeSet} from './world.js';
import {Post} from './post.js';
import {caption,cover} from './text.js';
import {SETS} from './sets/index.js';
import {PROPS,makeProp} from './props/index.js';
import {LIGHTS} from './light.js';
import {SURFACES,PRINTS,FONTS,signCanvas} from './paint.js';
import {AMBIENT,BURSTS} from './fx.js';
import {VERBS} from './actor.js';
import {MOODS} from './moves.js';
import {SIZES,ANGLES,DRIFTS,TRANSITIONS} from './camera.js';
import {act,rick,LOOK_NAMES,OUTFIT_NAMES,HAT_NAMES,HAIR_NAMES,PATTERN_NAMES,MARK_NAMES,AGE_NAMES,FOOTWEAR_NAMES} from './rick.js';
import {clamp,smooth,gpu,warm} from './util.js';
const canvas=document.getElementById('stage'),r=new THREE.WebGLRenderer({canvas,antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});
r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFSoftShadowMap;r.outputColorSpace=THREE.LinearSRGBColorSpace;r.setPixelRatio(1);gpu.r=r;
const post=new Post(r),hc=document.createElement('canvas'),hg=hc.getContext('2d'),ht=new THREE.CanvasTexture(hc);ht.colorSpace=THREE.NoColorSpace;
let film=null,live=new Map(),W=540,H=960,SS=1,errors=[];
addEventListener('error',e=>errors.push(String(e.message)));addEventListener('unhandledrejection',e=>errors.push(String(e.reason?.stack||e.reason).slice(0,500)));canvas.addEventListener('webglcontextlost',()=>errors.push('WebGL context lost'));
const MODE={dissolve:1,wipe:2,iris:3},BLEND={dissolve:.45,wipe:.42,iris:.5};
const stage=(i,keep)=>{let s=live.get(i);if(!s){for(const[k,q]of live)if(!keep.includes(k)){q.free();live.delete(k)}s=new Stage(film.shots[i],film);live.set(i,s)}return s};
const ACTS=['walk','run','sneak','enter','exit','face','look','say','shout','point','reach','grab','put','give','throw','slam','knock','press','push','pull','bonk','sit','stand','fall','faint','lie','getup','turn_away','turn_back','spin','pop','hide',...Object.keys(VERBS)];
const D=window.DirectorTimeline={
 get duration(){return film?.duration||0},get scene(){return film},get errors(){return errors.concat(r.info.programs?.filter(p=>p.diagnostics&&!p.diagnostics.runnable).map(p=>p.diagnostics.programLog)||[])},
 gpu(){const g=r.getContext(),e=g.getExtension('WEBGL_debug_renderer_info');return e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):'unknown'},
 vocabulary(only){const r3=v=>v.toArray().map(x=>+x.toFixed(2)),sets={};for(const n of only||Object.keys(SETS)){const s=getSet(n);sets[n]={doc:SETS[n].doc||'',indoor:!!SETS[n].indoor,signs:SETS[n].signs||{},states:Object.fromEntries(Object.entries(SETS[n].states||{}).map(([k,v])=>[k,v.split(' ')])),marks:Object.fromEntries(Object.entries(s.marks).map(([k,m])=>[k,{at:r3(m.p),...(m.yaw?{yaw:m.yaw}:{}),...(m.seat?{seat:m.seat}:{})}])),props:Object.fromEntries(Object.entries(s.props).map(([k,p])=>[k,{type:p.type,at:r3(p.world()),radius:+p.radius.toFixed(2)}]))};freeSet(s)}
  return{sets,lights:Object.keys(LIGHTS),props:Object.fromEntries(Object.entries(PROPS).map(([n,d])=>{const p=makeProp('x',n);return[n,{doc:d.doc||'',radius:+p.radius.toFixed(2),top:p.top}]})),acts:[...new Set(ACTS)],faces:LOOK_NAMES,moods:Object.keys(MOODS),fx:AMBIENT,bursts:BURSTS,camera:{sizes:Object.keys(SIZES),angles:Object.keys(ANGLES),drifts:DRIFTS,transitions:TRANSITIONS},surfaces:SURFACES,prints:PRINTS,fonts:Object.keys(FONTS),outfits:{outfit:OUTFIT_NAMES,hat:HAT_NAMES,hairStyle:HAIR_NAMES,pattern:PATTERN_NAMES,mark:MARK_NAMES,age:AGE_NAMES,footwear:FOOTWEAR_NAMES,streak:'colour',scarf:'colour',gloves:'colour'}}},
 size(w,h,ss=1){W=w;H=h;SS=ss;r.setSize(w,h,false);post.size(w,h,ss);hc.width=w;hc.height=h;ht.dispose();ht.needsUpdate=true;warm(ht);for(const s of live.values())s.prep=false},
 load(f){film=f;film.warn=[];for(const s of live.values())s.free();live=new Map();errors=[];return f.duration},
 get warnings(){return film?.warn||[]},
 setTime(t,o={}){if(!film)return;t=clamp(t,0,film.duration-1e-4);let i=film.shots.findIndex(s=>t>=s.start-1e-6&&t<s.end-1e-6);if(i<0)i=film.shots.length-1;const s=film.shots[i],lt=t-s.start,mode=MODE[s.in?.kind],len=s.in?.for||BLEND[s.in?.kind]||0,mixing=i>0&&mode&&lt<len,abs=q=>q.offset??q.start;let mix=null;
  if(mixing){const p=film.shots[i-1],P=stage(i-1,[i-1,i]),q=P.update(p.end-p.start+lt,W,H,abs(p)+p.end-p.start+lt);post.render(q,{seed:Math.round(lt*12)%7,toOld:1});mix={mode,k:s.in.kind==='dissolve'?smooth(lt/len):lt/len,dir:s.in.dir||1}}
  const st=stage(i,mixing?[i-1,i]:[i]),q=st.update(lt,W,H,abs(s)+lt);let hud=null;if(o.cover||o.captions&&film.cues?.length){hg.setTransform(1,0,0,1,0,0);hg.clearRect(0,0,W,H);hud=ht;if(o.cover)cover(hg,W,H,o.cover);else caption(hg,W,H,film.cues,t);ht.needsUpdate=true}
  post.render(q,{hud,flip:o.flip?1:0,seed:Math.round(lt*12)%7,mix});D.current=st;return st},
 // What the camera really sees at given moments: people cropped, hidden or tiny, blocked lens, flat or dark picture.
 report(i,times){const s=film.shots[i],out=[],px=new Uint8Array(4),ray=new THREE.Raycaster(),buf=new Uint8Array(W*H*4),g=r.getContext();for(const lt of times){const S=D.setTime(s.start+lt),c=S.cam,row={t:+lt.toFixed(2),cast:{},seen:0};
   for(const a of Object.values(S.actors)){const q=a.at(lt,c),dot=(n)=>{const p=q.R[n];if(!p)return null;const v=new THREE.Vector3(p[0]*.00225,-p[1]*.00225,.02).applyMatrix4(q.M);const behind=v.clone().sub(c.position).dot(c.getWorldDirection(new THREE.Vector3()))<.1;v.project(c);return[(v.x+1)/2,(1-v.y)/2,behind]};const h=dot('head'),b=dot('hip')||h,cr=dot('crown')||h;if(!q.vis||!h)continue;const inside=p=>!p[2]&&p[0]>0&&p[0]<1&&p[1]>0&&p[1]<1;let seen=false;if(inside(h))for(const[dx,dy]of[[0,0],[.02,0],[-.02,0],[0,.012]]){r.readRenderTargetPixels(post.g,Math.floor(clamp(h[0]+dx,0,.999)*post.W),Math.floor(clamp(1-h[1]-dy,0,.999)*post.H),1,1,px);if(px[3]>90&&px[3]<170)seen=true}
    row.cast[a.id]={head:h.slice(0,2).map(v=>+v.toFixed(3)),top:+cr[1].toFixed(3),in:inside(h),seen,tall:+Math.abs(b[1]-cr[1]).toFixed(3),...(a.c.extra?{extra:1}:{})};if(seen)row.seen++}
   // things a camera key names: inside the picture, how large, and not behind a person or a wall
   for(const n of new Set(S.path.keys.flatMap(k=>k.on))){const P=S.props[n];if(!P||!P.g.visible)continue;const w=S.seen(n,lt);if(!w)continue;const dist=w.distanceTo(c.position),v=w.clone().project(c),front=w.clone().sub(c.position).dot(c.getWorldDirection(new THREE.Vector3()))>.1,x=(v.x+1)/2,y=(1-v.y)/2,rad=P.radius*(P.g.scale.x||1),tall=rad/(dist*Math.tan(c.fov*Math.PI/360));let seen=front&&x>0&&x<1&&y>0&&y<1;
    if(seen){r.readRenderTargetPixels(post.g,Math.floor(clamp(x,0,.999)*post.W),Math.floor(clamp(1-y,0,.999)*post.H),1,1,px);if(px[3]>90&&px[3]<170&&Object.values(S.actors).some(a=>a.at(lt,c).p.distanceTo(c.position)<dist-.15))seen=false}
    if(seen){ray.set(c.position,w.clone().sub(c.position).normalize());ray.layers.set(0);ray.far=Math.max(.1,dist-rad*1.1);if(ray.intersectObject(S.scene,true).some(h=>{if(!h.object.visible||h.object.isInstancedMesh||h.object.material?.transparent)return false;for(let o=h.object;o;o=o.parent)if(o===P.g)return false;return true}))seen=false}
    (row.things??={})[n]={at:[+x.toFixed(3),+y.toFixed(3)],seen,tall:+tall.toFixed(3)}}
   // the way counts as clear up to the nearest person the key names: in a group the camera looks at a point behind them
   const q=S.state.pose,dir=q.look.clone().sub(q.pos),near=(S.path.keys.findLast(k=>k.t<=lt+1e-6)||S.path.keys[0]).on.map(n=>S.actors[n]).filter(Boolean).map(a=>a.at(lt,c).p.distanceTo(q.pos)-.3),dist=Math.max(.2,Math.min(dir.length(),...near));ray.set(q.pos,dir.normalize());ray.layers.set(0);ray.far=dist;const hit=ray.intersectObject(S.scene,true).find(h=>h.object.visible&&!h.object.isInstancedMesh);row.clear=+((hit?hit.distance:dist)/dist).toFixed(2);const box=S.set.box;if(box)row.wall=S.set.walls.some(w=>w.containsPoint(q.pos));
   g.readPixels(0,0,W,H,g.RGBA,g.UNSIGNED_BYTE,buf);let L=0,n=0,sd=0,hue=new Array(12).fill(0);for(let k=0;k<buf.length;k+=4*37){const a=buf[k],b=buf[k+1],d=buf[k+2],l=(.3*a+.59*b+.11*d)/255,mx=Math.max(a,b,d),mn=Math.min(a,b,d);L+=l;sd+=l*l;n++;if(mx-mn>46){let h=mx===a?(b-d)/(mx-mn):mx===b?2+(d-a)/(mx-mn):4+(a-b)/(mx-mn);hue[Math.floor(((h+6)%6)*2)]++}}row.bright=+(L/n).toFixed(3);row.contrast=+Math.sqrt(sd/n-(L/n)**2).toFixed(3);row.hues=hue.filter(v=>v>n*.03).length;row.size=+q.need.toFixed(2);out.push(row)}return out},
 // The gaps a still never shows, counted from the plan without drawing: a named face behind something held, a face cut by the frame, a smeared face.
 audit(i,step=.1){const s=film.shots[i],S=stage(i,[i]),n=Math.floor((s.end-s.start)/step),o={n:0,cover:0,cut:0,slice:0,smear:0,at:[]};let last=null;for(let j=0;j<n;j++){const t=j*step+.02,Q=S.update(t,W,H,t),c=S.cam,ab=S.path.about(t),V=(x,y,z)=>new THREE.Vector3(x,y,z),scr=v=>{v.project(c);return[(v.x+1)/2,(1-v.y)/2,v.z]};o.n++;const bad=new Set(),boxes=[],still=!S.path.keys.some((k,i)=>i&&t>k.t&&t<k.t+k.move*.9)&&t>.25&&t<s.end-s.start-.2;
   for(const p of S.extra){if(!p.g.visible||!(S.pacts[p.def.id]||[]).some(a=>a.do==='held'&&a.t<=t))continue;const b=S.sizeOf(p),z=p.g.scale;p.g.updateWorldMatrix(true,false);let x0=9,x1=-9,y0=9,y1=-9;for(const x of[b.min.x,b.max.x])for(const y of[b.min.y,b.max.y])for(const w of[b.min.z,b.max.z]){const q=scr(V(x/z.x,y/z.y,w/z.z).applyMatrix4(p.g.matrixWorld));x0=Math.min(x0,q[0]);x1=Math.max(x1,q[0]);y0=Math.min(y0,q[1]);y1=Math.max(y1,q[1])}boxes.push([x0,x1,y0,y1,p.def.id])}
   const now={};for(const a of Object.values(S.actors)){const q=a.at(t,c);if(!q.vis||!q.R.head)continue;const e=(dx,dy)=>scr(V((q.R.head[0]+dx)*.00225,-(q.R.head[1]+dy)*.00225,.02).applyMatrix4(q.M)),h=e(0,0),r=Math.abs(e(70,0)[0]-h[0]),ry=Math.abs(e(0,70)[1]-h[1]);if(h[2]>1)continue;now[a.id]=h;const on=ab.has(a.id),inx=h[0]+r>0&&h[0]-r<1&&h[1]+ry>0&&h[1]-ry<1,whole=h[0]-r>-.02&&h[0]+r<1.02&&h[1]-ry>-.02&&h[1]+ry<1.02;if(still&&on&&!whole)bad.add('cut');if(still&&!on&&!a.c.extra&&inx&&!whole)bad.add('slice');
    if(inx)for(const b of boxes){const w=Math.max(0,Math.min(b[1],h[0]+r)-Math.max(b[0],h[0]-r)),v=Math.max(0,Math.min(b[3],h[1]+ry)-Math.max(b[2],h[1]-ry));if(w*v>.16*4*r*ry)bad.add('cover')}
    const p0=V((q.R.head[0])*.00225,-q.R.head[1]*.00225,.02).applyMatrix4(q.M).applyMatrix4(Q.prev),mv=Math.hypot((p0.x+1)/2-h[0],(1-p0.y)/2-h[1])*Q.look.mb,mx=Math.min(.1,Math.max(.035,.045*Q.look.mb+.01));if(on&&inx&&Math.min(mv,mx)>.028)bad.add('smear')}
   for(const b of bad){o[b]++;if(o.at.length<40)o.at.push([+(s.start+t).toFixed(1),b])}}return o},
 // Character design sheet: turnaround, faces and poses.
 async sheet(def,name){const c=document.createElement('canvas');c.width=1600;c.height=1000;const g=c.getContext('2d');g.fillStyle='#efe2c6';g.fillRect(0,0,1600,1000);g.fillStyle='#d9c39a';g.fillRect(0,850,1600,150);const put=(x,y,k,o)=>{g.save();g.translate(x,y);g.scale(k,k);act(g,def,{expr:'neutral',L:'hang',R:'hang',weight:1.1,...o});g.restore()};
  put(170,880,1.05,{expr:'smile',R:'hip'});put(450,880,1.05,{turn:.8,side:1,expr:'think'});put(720,880,1.05,{back:true});const hd=act(document.createElement('canvas').getContext('2d'),def,{}).head[1];['shock','laugh','angry','sad','smirk','scared','think','cry'].forEach((f,i)=>{g.save();g.beginPath();const x=960+(i%4)*165,y=170+Math.floor(i/4)*200;g.arc(x,y,78,0,7);g.fillStyle='#fff8e8';g.fill();g.clip();put(x,y-hd*.72,.72,{expr:f,turn:i%2?.3:-.3});g.restore()});
  put(1010,900,.62,{L:'up',R:'up',expr:'grin'});put(1240,900,.62,{R:'point',L:'hip',expr:'determined',turn:.6});put(1460,900,.62,{L:'hip',R:'hip',expr:'smugsmile'});g.fillStyle='#2a1a1a';g.textAlign='left';g.font='64px "Lilita One"';g.fillText(name||'',48,92);await D.send(g.getImageData(0,0,1600,1000).data)},
 // Frames leave over one local socket. At most two are in flight, so drawing overlaps encoding without piling up memory.
 connect(url){return new Promise((ok,no)=>{ws=new WebSocket(url);ws.binaryType='arraybuffer';ws.onopen=()=>ok(true);ws.onerror=()=>no(Error('Frame socket failed'));ws.onmessage=()=>{flight--;wake?.()}})},
 async send(b){while(flight>1)await new Promise(k=>wake=k);flight++;ws.send(b)},
 async frame(t,o={}){D.setTime(t,{...o,flip:true});const g=r.getContext(),b=B&&B.length===W*H*4?B:B=new Uint8Array(W*H*4);g.readPixels(0,0,W,H,g.RGBA,g.UNSIGNED_BYTE,b);const e=g.getError();if(e)errors.push('WebGL error '+e);await D.send(b)},
 async run(t0,n,fps){for(let i=0;i<n;i++)await D.frame(t0+(i+.02)/fps)},
 async flush(){while(flight>0)await new Promise(k=>wake=k)},
 async strip(t,h0,h1){if(!C||C.width!==W||C.height!==h1-h0){C=document.createElement('canvas');C.width=W;C.height=h1-h0}const g=C.getContext('2d',{willReadFrequently:true});g.clearRect(0,0,C.width,C.height);caption(g,W,H,film.cues,t,h0);await D.send(g.getImageData(0,0,C.width,C.height).data)}};
let ws=null,flight=0,wake=null,B=null,C=null;
D.size(W,H,1);await document.fonts.load('60px "Lilita One"');await document.fonts.ready;window.engineReady=true;
