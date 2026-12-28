// The places of "She Missed Her Train on Purpose": an underground platform seen from inside a train, and a kitchen table beside a sound archive.
// Plain enamel signs only: no transport company's badge, map or lettering is drawn.
import * as THREE from 'three';
import {shine} from '../kit.js';
import {P,W,M,dec,art,rgba,letters} from '../props/basics.js';
import {room,win,sunPatch,table,mug,deskLamp,at} from './indoor_public.js';
const PI=Math.PI,{sin,cos}=Math,B={wonk:0,cast:false};
const tiles=(a,b,line)=>art('tubetile'+a+b,512,512,(g,w,h,r)=>{g.fillStyle=line;g.fillRect(0,0,w,h);const n=4,m=8;for(let j=0;j<m;j++)for(let i=-1;i<n;i++){const s=w/n,q=h/m;g.fillStyle=r()<.5?a:b;g.fillRect(i*s+(j%2)*s/2+3,j*q+3,s-6,q-6);g.fillStyle='rgba(255,255,255,.28)';g.fillRect(i*s+(j%2)*s/2+8,j*q+7,s-18,6)}},{repeat:true});
const slabs=(a,b)=>art('tubefloor'+a,512,512,(g,w,h,r)=>{for(let i=0;i<2;i++)for(let j=0;j<2;j++){g.fillStyle=(i+j)%2?a:b;g.fillRect(i*w/2,j*h/2,w/2,h/2)}g.strokeStyle='rgba(60,50,60,.25)';g.lineWidth=5;g.strokeRect(0,0,w/2,h/2);g.strokeRect(w/2,h/2,w/2,h/2);for(let i=0;i<300;i++){g.fillStyle=rgba(r()<.5?'#ffffff':'#4a4250',.14);g.fillRect(r()*w,r()*h,3+r()*4,3)}},{repeat:true});
const plate=(k,text,x,y,z,w,h,{bg='#1f3f7a',ink='#ffffff',font='block',lines=1,rim='#f4ead6'}={})=>{k.box(w+.05,h+.05,.03,P(rim),x,y,z,{wonk:0});dec(k,w,h,art('tubesign'+text+bg+w,1024,Math.round(1024*h/w),(c,a,b)=>{c.fillStyle=bg;c.fillRect(0,0,a,b);letters(c,text,a/2,b/2,a*.9,b*.7,{font,fill:ink,lines})}),x,y,z+.018)};
const poster=(k,key,x,y,z,w,h,draw)=>{k.box(w+.08,h+.08,.03,P('#4a4250'),x,y,z,{wonk:0});dec(k,w,h,art('tubeposter'+key,512,Math.round(512*h/w),draw),x,y,z+.018)};

const tube_platform={indoor:true,dof:1,doc:'Underground railway platform, seen across the track: tiled wall, bench (mark bench, a seat), station name, orange train board, curved ceiling. The track lies in front, z .5 to 3.4; a tube_train stands at [0,0,.5]. Marks: bench, middle, left, right, speaker (on the wall above the bench). Indoor.',signs:{main:'EMBANKMENT',date:'NEXT TRAIN 1 MIN',gap:'MIND THE GAP'},
 build(k,S){const L=30,Z=-1.9;S.sun=[-2.4,4.2,3.6];
  // platform, yellow line, edge, painted words, track
  k.box(L,.9,2.35,slabs('#d9cdbd','#cbbdae'),0,-.45,Z+1.175,{tile:1.1,wonk:0});k.box(L,.012,.1,'#f2c230',0,.006,-.02,B);k.box(L,.1,.2,P('#f6f0e2'),0,-.045,.36,{wonk:0});
  dec(k,1.9,.2,art('tubegap'+S.sign('gap','MIND THE GAP'),1024,108,(g,w,h)=>{g.clearRect(0,0,w,h);g.fillStyle='#cbbdae';g.fillRect(0,0,w,h);letters(g,S.sign('gap','MIND THE GAP'),w/2,h/2,w*.96,h*.8,{font:'block',fill:'#ffffff',lines:1})}),0,.008,.15,{rx:-PI/2,cast:false});
  k.plane(L,6,P('#4a4048'),0,-.9,3.3,{cast:false});for(const z of[1.2,2.6]){k.box(L,.12,.07,M('#a8b0b8'),0,-.8,z,B)}for(let i=0;i<40;i++)k.box(.2,.05,2.2,'#3a3038',-12+i*.62,-.87,1.9,B);
  // wall: tiles, a green band, skirting; the ceiling curves over from the wall
  k.box(L,2.3,.16,tiles('#fbf3df','#f3e8cf','#cdbf9f'),0,1.15,Z-.08,{tile:.9,wonk:0});for(const[y,h,c]of[[.09,.18,'#2f5d50'],[1.98,.13,'#2f6f5a'],[2.09,.03,'#e2b04a']])k.box(L,h,.03,P(c),0,y,Z+.015,B);
  const g=new THREE.PlaneGeometry(L,3.6,1,24),p=g.attributes.position,R=2.3;for(let i=0;i<p.count;i++){const a=(p.getY(i)/3.6+.5)*PI*.6;p.setY(i,2.3+R*sin(a)*.62);p.setZ(i,Z+R*(1-cos(a)))}g.computeVertexNormals();k.put(g,P('#efe2c8',{both:true}),0,0,0,{cast:false,wonk:0,vary:0,both:true});
  for(let i=-4;i<=4;i++){const x=i*3+1.4;for(let j=0;j<7;j++){const a=j/7*PI*.56,b=(j+1)/7*PI*.56,q=t=>[x,2.3+R*sin(t)*.62-.03,Z+R*(1-cos(t))+.02];k.bar(q(a),q(b),.035,'#2f6f5a',B)}}
  for(let i=-3;i<=3;i++){k.box(1.7,.05,.16,shine('#fff4d2',1.15),i*3,3.28,Z+1.02,B);k.box(1.8,.05,.24,'#7a6f78',i*3,3.32,Z+1.02,B)}
  // station name, posters, orange train board
  plate(k,S.sign('main','EMBANKMENT'),-.5,1.62,Z+.02,1.5,.27);for(const x of[-5.2,5.2])plate(k,S.sign('main','EMBANKMENT'),x,1.62,Z+.02,1.5,.27);
  poster(k,'tea',-2.05,1.22,Z+.02,.78,1.1,(c,w,h)=>{c.fillStyle='#e8705a';c.fillRect(0,0,w,h);c.fillStyle='#fbf3df';c.beginPath();c.arc(w/2,h*.44,w*.34,0,7);c.fill();c.fillStyle='#2f5d50';c.fillRect(w*.32,h*.38,w*.32,h*.16);c.beginPath();c.arc(w*.48,h*.54,w*.16,0,PI);c.fill();c.lineWidth=16;c.strokeStyle='#2f5d50';c.beginPath();c.arc(w*.67,h*.45,w*.075,0,7);c.stroke();letters(c,'TEA HELPS',w/2,h*.83,w*.84,h*.15,{font:'slab',fill:'#fbf3df',lines:1})});
  poster(k,'brolly',1.55,1.22,Z+.02,.78,1.1,(c,w,h)=>{c.fillStyle='#4f8fc8';c.fillRect(0,0,w,h);c.fillStyle='#f6c65a';c.beginPath();c.arc(w/2,h*.46,w*.33,PI,0);c.fill();c.lineWidth=14;c.strokeStyle='#33303a';c.beginPath();c.moveTo(w/2,h*.2);c.lineTo(w/2,h*.64);c.arc(w*.56,h*.64,w*.06,PI,0,true);c.stroke();letters(c,'LOST: ONE BROLLY',w/2,h*.84,w*.84,h*.18,{font:'slab',fill:'#fbf3df',lines:2})});
  const D=S.sign('date','NEXT TRAIN 1 MIN');k.box(1.42,.34,.12,P('#2a2630'),-.5,2.42,Z+.62,{wonk:0});dec(k,1.34,.27,art('tubeled'+D,1024,206,(c,w,h)=>{c.fillStyle='#17131a';c.fillRect(0,0,w,h);letters(c,D,w/2,h/2,w*.92,h*.66,{font:'block',fill:'#ffae2e',lines:1});c.fillStyle='rgba(23,19,26,.5)';for(let x=0;x<w;x+=9)c.fillRect(x,0,2.4,h);for(let y=0;y<h;y+=9)c.fillRect(0,y,w,2.4)},{glow:true}),-.5,2.42,Z+.685);for(const s of[-.6,.6])k.bar([-.5+s,2.58,Z+.62],[-.5+s,3.05,Z+.62],.014,'#4a4250',B);
  // bench: three moulded seats on a rail
  at(k,-.5,0,Z+.44,0,()=>{k.box(1.75,.05,.08,M('#8d939c'),0,.36,-.02,{wonk:0});for(const s of[-.7,.7]){k.box(.06,.36,.06,M('#8d939c'),s,.18,-.02,{wonk:0});k.box(.12,.03,.34,M('#8d939c'),s,.015,-.02,{wonk:0})}for(const x of[-.57,0,.57]){k.pad(.52,.06,.44,P('#2f6f8a'),x,.42,0,{round:.5});k.pad(.5,.36,.05,P('#2f6f8a'),x,.68,-.23,{round:.35,rx:-.12})}});
  for(const x of[-6,5.2])k.box(1.6,.44,.4,P('#2f6f8a'),x,.22,Z+.4,{wonk:0});
  const m=S.mark;m('bench',-.5,0,Z+.5,{seat:.45});m('middle',0,0,-.6);m('left',-1.5,0,-.6);m('right',1.4,0,-.6);m('back',.9,0,-1.3);m('a',-.5,0,-.7);m('b',.5,0,-.7);m('c',-1.6,0,-1.2);m('d',1.6,0,-1.2);m('speaker',.42,1.74,Z+.06);m('near',0,0,-.3);m('far',2.6,0,-1.2);m('enter_left',-3.6,0,-.5);m('enter_right',3.6,0,-.5);for(let i=0;i<6;i++)m('crowd'+(i+1),(i<3?-3.6:1.5)+i*.55,0,-1.1);
  S.wall(-15,-1,Z-1,15,2.3,Z);S.bounds(-6,.12,Z+.3,6,3.1,3.6)}};

// A kitchen table and a sound archive next to each other, for one sentence that goes from one to the other.
const letter_archive={indoor:true,dof:1,doc:'Two places side by side: a kitchen table in the evening on the left (mark table, person home behind it) and a sound archive with shelves of tape boxes on the right (mark counter, person archive behind it). A thin wall stands between them. Indoor.',signs:{main:'SOUND ARCHIVE'},
 build(k,S){const X=3.9,Z=-1.9,WN=[-2.35,1.55,1.25,1.15];S.sun=[-2.2,3.4,2.6];
  const g=room(k,S,{x0:-X,x1:X,z0:Z,z1:4.6,h:3,floor:W('#b98458',7),floorTile:1.6,mat:P('#e9c98f'),tile:2,wain:.3,wainCol:'#9a6a48',rail:'#fbf0d8',skirt:'#6f4a34',cornice:false,ceil:P('#f2e4c8'),back:{holes:[WN]}});
  k.into(g.back,()=>win(k,WN,{cols:2,rows:2,trim:'#fbf0d8',curtain:'#c8584a'}));k.put(new THREE.PlaneGeometry(6,5),new THREE.MeshBasicMaterial({color:'#4a5f9a'}),-2.35,2,Z-2.4,{cast:false,vary:0,wonk:0});for(let i=0;i<4;i++){const x=-4+i*1.05;k.box(1,1.9+.2*(i%2),.4,P(['#5a4a72','#6a5480','#524a78','#64507a'][i]),x,.95,Z-1.8,B);for(const[a,b]of[[-.22,1.3],[.22,1.3],[-.22,.8]])k.box(.2,.26,.02,shine('#ffd98a',1),x+a,b+.1,Z-1.59,B)}
  k.box(.14,3,1.9,P('#fbf0d8'),0,1.5,Z+.95,{wonk:0});
  // kitchen: shelf with cups, table
  k.box(.95,.05,.24,W('#a5703f',2),-.75,1.75,Z+.14,{wonk:0});for(let i=0;i<4;i++)mug(k,-1.08+i*.22,1.775,Z+.15,['#e8705a','#4f8fc8','#f6c65a','#5fa88a'][i]);
  table(k,-2,.0,1.9,.8,.74,{color:'#b9804a'});mug(k,-1.32,.74,.12,'#4f8fc8');deskLamp(k,-2.72,.74,-.12);
  // archive: shelves of boxes with labels, counter
  k.box(3.7,2.72,.03,P('#8fb0aa'),1.98,1.64,Z+.02,B);for(let r=0;r<5;r++){k.box(3.3,.045,.36,M('#8d939c'),2.05,.55+r*.46,Z+.24,{wonk:0});let x=.48,i=0;while(x<3.55){const w=.1+.05*((i*7+r*3)%3),h=.3+.03*((i+r)%3),c=['#d8b070','#c8584a','#e9d9b0','#4f7f9a','#8a6a9a','#6f9f78'][(i*5+r*2)%6];if((i+r)%9!==4){k.box(w,h,.27,P(c),x+w/2,.573+r*.46+h/2,Z+.25,{wonk:.01});k.box(w*.7,.1,.004,'#fbf5e6',x+w/2,.573+r*.46+h*.6,Z+.388,B)}x+=w+.012;i++}}
  for(const x of[.38,3.72])k.box(.05,2.75,.38,M('#8d939c'),x,1.38,Z+.24,{wonk:0});plate(k,S.sign('main','SOUND ARCHIVE'),2.05,2.83,Z+.45,1.7,.24,{bg:'#2f5d50'});
  table(k,2,.0,2.3,.8,.74,{color:'#c9ced2'});
  const m=S.mark;m('table',-2,.74,.08);m('counter',2,.74,.08);m('home',-2.45,0,-.68);m('archive',1.5,0,-.68);m('a',-2.45,0,-.68);m('b',1.5,0,-.68);m('c',-1.2,0,-.75);m('d',2.7,0,-.75);m('near',0,0,1.8);m('far',2,0,-1.2);m('enter_left',-3.5,0,1.3);m('enter_right',3.5,0,1.3);for(let i=0;i<6;i++)m('crowd'+(i+1),-3.2+i*1.1,0,-1.2)}};
export default{tube_platform,letter_archive};
