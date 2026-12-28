// Props for "She Missed Her Train on Purpose": the side of an underground train with sliding doors, two platform speakers, an old tape, a CD case and a letter that is being written.
import * as THREE from 'three';
import {V,glass,shine} from '../kit.js';
import {art,P,M,sheen,dec,disc,part,rgba,dark,light,lerp,smooth,clamp,letters,blotch,INK} from './basics.js';
const PI=Math.PI,{sin,cos,floor,max}=Math,B={wonk:0,vary:.02};
const rect=(x,y,w,h)=>[[x-w/2,y-h/2],[x+w/2,y-h/2],[x+w/2,y+h/2],[x-w/2,y+h/2]];

// Seen from inside: wall panel with windows, a floor, grab poles and two leaves that meet in the middle (closed = 0, open = 1).
function train(k,p){const LEN=13,c=p.color||'#e9e2d0',wn=[1.5,2.82,4.14,5.46].flatMap(x=>[[x,1.42,1.2,.98],[-x,1.42,1.2,.98]]),door=[0,.98,1.32,1.98];
  k.cut(rect(0,1.42,LEN,2.9),.07,P(c),0,0,0,{holes:[door,...wn].map(q=>rect(...q)),...B});
  for(const[x,y,w,h]of wn){for(const s of[-1,1])k.box(.05,h+.1,.05,P('#3f4a63'),x+s*w/2,y,.05,B);for(const s of[-1,1])k.box(w+.1,.05,.05,P('#3f4a63'),x,y+s*h/2,.05,B);k.box(w,h,.006,glass('#cfe6f0',.14),x,y,0,{...B,cast:false});k.pad(w+.2,.5,.16,P('#2f5fa0'),x,.72,.14,{round:.4,...B});k.pad(w+.2,.14,.42,P('#2f5fa0'),x,.42,.3,{round:.4,...B})}
  // door frame, header with a plain line of stops
  for(const s of[-1,1])k.box(.07,2.02,.12,P('#d8342c'),s*.695,1,.02,B);k.box(1.46,.07,.12,P('#d8342c'),0,2.0,.02,B);k.box(LEN,.34,.05,P('#fbf6ea'),0,2.3,.05,B);k.box(LEN,.035,.02,'#33303a',0,2.29,.08,{...B,cast:false});for(let i=-9;i<=9;i++)k.cyl(.035,.035,.02,i===0?'#d8342c':'#ffffff',i*.33,2.29,.09,{rx:PI/2,n:18,...B});
  for(const s of[-1,1]){k.cyl(.02,.02,2.7,sheen('#f0b92e'),s*.86,1.35,.2,{n:16,...B});}
  k.box(LEN,.06,3.2,P('#5d6b86'),0,-.03,1.62,B);k.box(1.4,.012,.12,P('#f2c230'),0,.004,.1,B);k.box(LEN,.06,3.2,P('#f3ecda'),0,2.86,1.62,{...B,cast:false});
  const leaf=s=>part(k,0,0,-.075,()=>{k.cut(rect(0,.98,.665,1.98),.045,P('#d8342c'),0,0,0,{holes:[rect(0,1.24,.5,1.1)],...B});k.box(.5,1.1,.006,glass('#d6ecf5',.13),0,1.24,.02,{...B,cast:false});for(const q of[-1,1])k.box(.02,1.12,.055,P('#f6f0e2'),q*.255,1.24,.02,B);for(const q of[-1,1])k.box(.53,.02,.055,P('#f6f0e2'),0,1.24+q*.555,.02,B);k.box(.02,1.98,.06,'#2b2a33',-s*.33,.98,.02,B)}),A=[-1,1].map(leaf);
  return{anchor:[0,1.2,0],radius:.95,top:2.7,pace:[.8,p.quick||.95],act:(t,o)=>{const u=clamp(o);A.forEach((g,i)=>g.position.x=(i?1:-1)*lerp(.333,1.02,u))}}}

// Loudspeaker on a wall bracket: old with a brass rim, or new in white and silver. open = it speaks: rings of sound leave the grille.
function speaker(k,p){const nu=p.kind==='new',body=nu?P('#e8ebee'):P('#5f7f78'),rim=nu?P('#7f8894'):sheen('#d9a53a'),R=.2;
  const g=k.group(0,.26,.12,0);g.rotation.x=.2;k.into(g,()=>{
    {k.cyl(R+.045,R*.72,.2,body,0,0,-.02,{rx:PI/2,n:48,...B});k.ring(R+.025,.026,rim,0,0,.085,{n:48,m:12,...B});disc(k,R+.01,P(nu?'#454b58':'#3a3236'),0,0,.084);if(nu)k.ball(.016,shine('#5ae08a',1.3),.17,-.17,.1,{n:12,...B,cast:false});
      for(const[r,n]of[[0,1],[.045,7],[.09,13],[.135,20],[.178,26]])for(let i=0;i<n;i++){const a=i/n*2*PI;k.cyl(.0105,.0105,.006,'#120d12',cos(a)*r,sin(a)*r,.089,{rx:PI/2,n:10,...B,cast:false});k.ring(.0125,.0022,'#9a8a80',cos(a)*r,sin(a)*r,.091,{n:12,m:5,...B,cast:false})}
      for(const a of[.8,2.35,3.95,5.5])k.cyl(.012,.012,.02,'#8a6410',cos(a)*(R+.025),sin(a)*(R+.025),.108,{rx:PI/2,n:10,...B})}});
  k.box(.09,.3,.05,P('#4a4250'),0,.26,-.03,B);k.bar([0,.26,-.02],[0,.26,.06],.03,'#4a4250',B);k.bar([0,.46,-.03],[0,1.1,-.03],.012,'#4a4250',B);
  const col=p.rings||(nu?'#8fd0ff':'#ffd36a'),W=[0,1,2].map(()=>{const m=new THREE.Mesh(new THREE.RingGeometry(.94,1,56),new THREE.MeshBasicMaterial({color:col,transparent:true,opacity:0,depthWrite:false,side:THREE.DoubleSide}));m.userData.live=true;m.position.set(0,.26,.25);m.rotation.x=.2;k.g.add(m);return m});
  return{anchor:[0,.26,.12],radius:.27,top:.55,state:p.state||'closed',pace:[.15,.35],act:(t,o)=>W.forEach((m,i)=>{const u=((t*.85+i/3)%1+1)%1;m.scale.setScalar(.2+u*.42);m.position.z=.24+u*.12;m.material.opacity=.85*clamp(o)*smooth(u*6)*(1-u)**1.2;m.visible=m.material.opacity>.01})}}

// Reel of tape in its flat box, tilted toward the lens. open = the reel turns.
function tape(k,p){const G=k.group(0,.32,0,0);G.rotation.x=-.28;k.into(G,()=>{k.box(.5,.5,.05,P('#c8a468'),0,0,-.03,B);k.box(.46,.46,.02,P('#efe0bc'),0,0,-.002,B);dec(k,.4,.07,art('tapelabel'+(p.text||''),512,90,(g,w,h)=>{g.fillStyle='#fbf5e6';g.fillRect(0,0,w,h);letters(g,p.text||'MIND THE GAP',w/2,h/2,w*.9,h*.74,{font:'block',fill:'#c8342c',lines:1})}),0,-.29,.02);k.box(.44,.1,.02,P('#c8a468'),0,-.29,.005,B)});
  const r=part(k,0,0,.02,()=>{k.cyl(.205,.205,.016,P('#5a3a2c'),0,0,0,{rx:PI/2,n:48,...B});for(const q of[.13,.155,.18])k.ring(q,.0016,'#7a5440',0,0,.009,{n:48,m:4,...B});const s=new THREE.Shape();s.absarc(0,0,.215,0,2*PI);for(let i=0;i<3;i++){const h=new THREE.Path();h.absarc(cos(i*2.094+.5)*.12,sin(i*2.094+.5)*.12,.062,0,2*PI);s.holes.push(h)}k.put(new THREE.ExtrudeGeometry(s,{depth:.008,bevelEnabled:false,curveSegments:40}),M('#c9ced6'),0,0,.012,{...B});k.cyl(.04,.04,.03,P('#d8342c'),0,0,.02,{rx:PI/2,n:24,...B});for(let i=0;i<3;i++)k.box(.012,.03,.034,'#2b2a33',cos(i*2.094)*.026,sin(i*2.094)*.026,.02,{rz:i*2.094+PI/2,...B})},G);
  return{anchor:[0,.3,.03],radius:.32,top:.58,grip:[0,.03,0],act:(t,o)=>{r.rotation.z=-t*2.4*clamp(o)}}}

// Clear CD case, tilted toward the lens. open = lid up with the disc floating down into it, closed = lid shut over the disc.
function cdCase(k,p){const s=.36,G=k.group(0,.21,0,0);G.rotation.x=-.28;
  const discMat=art('cdface',768,768,(g,w,h)=>{const c=w/2,q=g.createConicGradient(.4,c,c);['#e9eef4','#bfe3f6','#e6d2f2','#f7efc6','#eef3f7','#c3ecd8','#d8d2f4','#f8dcd0','#e9eef4'].forEach((x,i,a)=>q.addColorStop(i/(a.length-1),x));g.fillStyle=q;g.fillRect(0,0,w,h);g.strokeStyle='rgba(90,100,130,.16)';g.lineWidth=2;for(let r=130;r<c;r+=16){g.beginPath();g.arc(c,c,r,0,7);g.stroke()}letters(g,p.text||'ONE COPY',c,h*.76,w*.44,h*.1,{font:'script',fill:'#2b3f7a',lines:1})});
  k.into(G,()=>{k.pad(s+.03,s,.026,P('#3a3f4c'),0,0,-.02,{round:.06,...B});k.box(.028,s-.01,.034,P('#59606e'),-s/2+.0,0,-.012,B);k.cyl(.155,.155,.004,P('#2c303a'),.012,0,-.005,{rx:PI/2,n:48,...B})});
  const d=part(k,.012,0,.004,()=>{const q=new THREE.Shape();q.absarc(0,0,.148,0,2*PI);const h=new THREE.Path();h.absarc(0,0,.02,0,2*PI);q.holes.push(h);const e=new THREE.ShapeGeometry(q,56),u=e.attributes.uv,v=e.attributes.position;for(let i=0;i<u.count;i++)u.setXY(i,v.getX(i)/.296+.5,v.getY(i)/.296+.5);k.put(e,discMat,0,0,.002,{...B,vary:0});k.ring(.148,.0025,'#aab6c6',0,0,.001,{n:56,m:6,...B});k.ring(.03,.004,'#c9d3de',0,0,.003,{n:30,m:6,...B})},G);
  const lid=part(k,-s/2-.01,0,.02,()=>{const w=s+.02;k.box(w,s,.005,glass('#dff0fa',.2),w/2,0,.0,{...B,cast:false});for(const q of[-1,1])k.box(w,.012,.014,glass('#ffffff',.6),w/2,q*(s/2-.006),0,{...B,cast:false});k.box(.012,s,.014,glass('#ffffff',.6),w-.006,0,0,{...B,cast:false});for(const[x,q]of[[.1,.045],[.17,.02]])k.box(q,s*.94,.002,glass('#ffffff',.3),x,0,.004,{rz:-.32,...B,cast:false,s:[1,.86,1]})},G);
  return{anchor:[0,.21,.02],radius:.24,top:.42,state:p.state||'closed',grip:[0,.03,0],pace:[.6,.5],act:(t,o)=>{const u=clamp(o);lid.rotation.y=-1.95*u;d.position.z=.004+.13*smooth((u-.35)/.65);d.rotation.z=-.5+1.2*u;d.rotation.x=.18*u}}}

// Handwriting that is being written: open = the pen fills the page. Only the greeting can be read.
function writing(k,p){const w=.62,h=.5,G=k.group(0,.3,0,0);G.rotation.x=-.42;
  k.into(G,()=>{k.box(w+.05,h+.05,.014,P('#7a4a34'),0,0,-.014,B);dec(k,w,h,art('letterhome'+(p.text||''),1024,826,(g,a,b,r)=>{g.fillStyle='#fdf6e2';g.fillRect(0,0,a,b);blotch(g,a,r,['#f6eacb','#fffdf4'],14,120,.5);letters(g,p.text||'Dear Underground,',a*.36,b*.16,a*.58,b*.15,{font:'script',fill:'#2b3f7a',lines:1})}),0,0,.001)});
  const rows=[.075,-.005,-.085,-.165].map((y,j)=>{const n=150,A=[],I=[],x0=-.265,x1=j===3?.02:.265,pts=[];for(let i=0;i<=n;i++){const u=i/n,X=lerp(x0,x1,u),gap=sin(u*(23-j*2)+j)>.82;pts.push([X+.004*sin(u*150),y+.011*sin(u*150+j)*(.6+.4*sin(u*37+j*2))+(sin(u*61+j)>.93?.018:0),gap])}pts.forEach(([X,Y],i)=>{A.push(X,Y-.0024,.004,X,Y+.0024,.004);if(i<n&&!pts[i][2]){const a=i*2;I.push(a,a+1,a+2,a+1,a+3,a+2)}});
    const e=new THREE.BufferGeometry();e.setAttribute('position',new THREE.Float32BufferAttribute(A,3));e.setIndex(I);const m=new THREE.Mesh(e,new THREE.MeshBasicMaterial({color:'#2b3f7a',side:THREE.DoubleSide}));m.userData.live=true;m.frustumCulled=false;G.add(m);return{pts,set:u=>{const c=floor(clamp(u)*I.length/3)*3;m.visible=c>0;e.setDrawRange(0,c)}}});
  const pen=part(k,0,0,.004,()=>{k.cone(.011,.04,sheen('#e2b04a'),0,.02,0,{rx:PI,n:14,...B});k.cyl(.017,.012,.09,P('#1f2f5a'),0,.085,0,{n:18,...B});k.cyl(.018,.018,.012,sheen('#e2b04a'),0,.135,0,{n:18,...B});k.cyl(.015,.018,.2,P('#1f2f5a'),0,.24,0,{n:18,...B});k.ball(.016,sheen('#e2b04a'),0,.34,0,{n:14,...B})},G);
  return{anchor:[0,.3,.01],radius:.36,top:.56,state:p.state||'closed',pace:[p.seconds||1.9,.2],act:(t,o)=>{const u=clamp(o)*rows.length;rows.forEach((r,j)=>r.set(u-j));const j=Math.min(rows.length-1,floor(u)),q=rows[j].pts,a=q[Math.min(q.length-1,floor((u-j)*(q.length-1)))];pen.position.set(a[0],a[1],.005);pen.rotation.set(.85,0,-.6+.05*sin(t*15)*(u>0&&u<rows.length?1:0))}}}

export default{
 tube_train:{doc:'one side of an underground train as seen from inside, doors in the middle at x 0; put it at [0,0,.5] in tube_platform; state open = doors open, act close shuts them, act slide to [-24,0,.5] with for 3 leaves, act slide_in amount 26 with for 2 arrives',build:train},
 platform_speaker:{doc:'loudspeaker on a wall; p.kind old (green, brass rim) or new (white, silver rim); open = it speaks (rings of sound, p.rings their colour), close = silent',build:speaker},
 tape_box:{doc:'reel of tape in its flat box; p.text on the label; open = the reel turns',build:tape},
 cd_case:{doc:'clear CD case with a disc; state open = lid up, act close shuts it over the disc; p.text on the disc',build:cdCase},
 letter_writing:{doc:'letter on a writing board; open = the pen writes it (p.seconds, 1.9); p.text = greeting, the only words that can be read',build:writing}};
