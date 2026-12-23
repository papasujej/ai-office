// Painted 3D locations. Each returns marks (places to stand), built-in props (things to touch) and a camera box.
import * as THREE from 'three';
import {Kit,V,texture as T,flat,lamp,sign} from './kit.js';
import {makeProp} from './props.js';
const B=Math.PI;
const std={left:[-.75,0,.1],center:[0,0,.1],right:[.75,0,.1],far_left:[-1.7,0,-.1],far_right:[1.7,0,-.1],back:[0,0,-.6],front:[0,0,.9]};
const SKY={
 night:{top:'#141a4a',low:'#4a3a7a',stars:1,cloud:'#3a3c74',clouds:10},dusk:{top:'#3a2f78',low:'#f08a5a',stars:.25,cloud:'#d8627a'},day:{top:'#2f7fd8',low:'#bfe2f0',cloud:'#fff8ea'},dawn:{top:'#5a7fc8',low:'#ffc890',cloud:'#ffd9b8'},
 storm:{top:'#1c2238',low:'#5a6680',cloud:'#46506a',clouds:26},space:{top:'#07061a',low:'#1d1540',stars:2.6},warm:{top:'#3a2f58',low:'#b07a58',cloud:'#8a5a6a'},cool:{top:'#1a3048',low:'#4a7a8a',cloud:'#3a5a70'}};
//                 hemi sky, hemi ground, amt, key colour, amt, key direction, fog, density, exposure, character tint, tint level
export const LIGHTS={
 night:{sky:SKY.night,hemi:['#6a78d6','#4a3a6c',1.5],key:['#8ea6ff',1.25,[-3,5,5]],fog:['#2f2d68',.026],exp:1.12,tint:'#8f94dc',lvl:.62,moon:1},
 dusk:{sky:SKY.dusk,hemi:['#c98ac0','#5a3050',1.3],key:['#ff9f63',2.1,[-5,3,3]],fog:['#b8607a',.022],exp:1.05,tint:'#e8b0a8',lvl:.84},
 day:{sky:SKY.day,hemi:['#cfe2ff','#b09a94',1.75],key:['#fff6e6',2.9,[-4,7,5]],fog:['#b8d8ea',.012],exp:.98,tint:'#fff6e8',lvl:1},
 dawn:{sky:SKY.dawn,hemi:['#d8c8f0','#a8705a',1.5],key:['#ffd09a',2.5,[5,3.4,4]],fog:['#f0c0a0',.02],exp:1,tint:'#fff0dc',lvl:.95},
 storm:{sky:SKY.storm,hemi:['#8a9ac0','#3a3a50',1.2],key:['#b8c8e8',1.2,[3,6,3]],fog:['#4a5670',.04],exp:1.05,tint:'#b8c4dc',lvl:.72},
 space:{sky:SKY.space,hemi:['#5a5ab0','#3a2a5a',.8],key:['#fff2dc',3,[-5,5,4]],fog:['#120e2c',.004],exp:1,tint:'#f0ecff',lvl:.94},
 warm:{sky:SKY.warm,hemi:['#ffd9a8','#6a3a3a',1.25],key:['#ffcf90',1.9,[-3,5,5]],fog:['#7a4a48',.012],exp:1.05,tint:'#ffeccc',lvl:.94},
 cool:{sky:SKY.cool,hemi:['#a8d8e8','#3a4a5a',1.3],key:['#dff4ff',1.8,[3,6,4]],fog:['#3a6070',.014],exp:1.03,tint:'#e4f4f8',lvl:.92}};
function hills(k,cols,z,y=-.6,n=7,r=5){for(let i=0;i<n;i++)k.lump(r*(.6+k.r()*.6),T('grass',cols[i%cols.length]),(i-(n-1)/2)*r*1.25,y-r*.35,z+k.r()*3,{flat:.5,rough:.05,n:3,cast:false})}
function fence(k,x0,x1,z,y,col='#efe1c4'){for(let x=x0;x<=x1;x+=.3){const p=k.box(.17,.86+k.r()*.06,.045,T('planks',col,{joints:0}),x,y+.43,z,{wonk:.05,tile:1.4})}for(const h of[.26,.62])k.box(x1-x0+.2,.09,.05,T('planks',col),(x0+x1)/2,y+h,z-.05)}
function builtin(o,k,id,type,pos,ry=0,opt={}){const p=makeProp(id,type,opt);p.g.position.set(...pos);p.g.rotation.y=ry;k.g.add(p.g);o.props[id]=p;return p}
function room(k0,o,{wall,floor,wainscot,w=5.4,d=14,h=3.5,floorKind='planks',wallKind='plaster',beams}){
 const k={r:k0.r,g:k0.g,plane:(...a)=>k0.plane(...a),box:(...a)=>{const m=k0.box(...a);m.castShadow=false;return m}};
 k.plane(w+2,d+3,T(floorKind,floor),0,0,6,{tile:2});k.box(w,h,.12,T(wallKind,wall),0,h/2,-1.56,{tile:2.4,wonk:0});for(const q of[-1,1])k.box(.12,h,d+2,T(wallKind,wall),q*w/2,h/2,6,{tile:2.4,wonk:0});k.box(w,.12,d+2,T('planks',beams||'#7a4b32'),0,h,6,{wonk:0});
 for(const x of[-1.7,0,1.7])k.box(.17,.2,d+2,T('planks',beams||'#6a3f2c'),x,h-.14,6);
 if(wainscot){k.box(w,.92,.05,T('planks',wainscot,{turn:1,n:7,joints:0}),0,.46,-1.48,{tile:2});k.box(w,.07,.1,T('planks',wainscot),0,.95,-1.46)}k.box(w,.13,.08,T('planks',beams||'#5c3828'),0,.065,-1.46);
 o.box=[[-2.3,.18,-.9],[2.4,3.1,9]];o.indoor=true}
const S={
 porch(k,o){
  const wall=T('planks','#7f8fc0',{n:7,joints:0}),trim=T('paint','#f1ddb8'),deck=T('planks','#a8714a',{n:6});
  k.plane(60,60,T('grass','#3f7a4e'),0,-.36,10,{tile:3,seg:40,bump:(x,y)=>Math.max(0,Math.hypot(x,y+4)-14)*.05*Math.sin(x*.3+y*.2)});
  k.box(6.4,3.4,.16,wall,0,1.55,-1.08,{tile:1.9,wonk:0});k.box(6.4,.4,.12,T('brick','#8d5a50'),0,-.2,-1.02);
  k.box(6.2,.12,2.4,deck,0,-.06,.1,{tile:2.2,wonk:0});k.box(6.2,.26,.08,T('planks','#7d4f36'),0,-.24,1.27);
  for(const x of[-2.95,-1.35,2.05,2.95]){k.box(.15,2.75,.15,trim,x,1.38,1.15);k.box(.25,.12,.25,trim,x,.06,1.15);k.box(.25,.12,.25,trim,x,2.62,1.15)}
  for(const[a,b]of[[-2.95,-1.35],[2.05,2.95]]){k.box(b-a,.08,.11,trim,(a+b)/2,.72,1.15);k.box(b-a,.06,.08,trim,(a+b)/2,.14,1.15);for(let x=a+.17;x<b-.08;x+=.17)k.box(.05,.56,.05,trim,x,.42,1.15)}
  k.box(6.6,.2,.22,trim,0,2.75,1.15);k.box(7,.1,2.7,T('planks','#7a5548'),0,2.92,.15,{rx:.1});k.box(7.2,.1,2.9,T('shingle','#7a4058'),0,3.06,.2,{rx:.1});for(const x of[-2,-.7,.7,2])k.box(.1,.14,2.4,T('planks','#8a604a'),x,2.8,.1);
  for(let i=0;i<2;i++)k.box(1.9,.15,.34,T('planks','#96623f'),.35,-.14-i*.15,1.45+i*.32);
  for(let i=0;i<6;i++)k.lump(.4,T('dirt','#b5a390'),.35+(k.r()-.5)*.35,-.38,2.5+i*.8,{flat:.16,rough:.08});
  k.box(.8,.025,.46,T('stripes','#b5533c',{n:10,alt:'#e8c07a'}),-.72,.012,-.5,{tile:.8});
  fence(k,-7,-.7,6.6,-.36);fence(k,1.4,7.4,6.6,-.36);
  for(const[x,z,s]of[[-4.6,8.4,1.5],[4.9,9.2,1.75],[-9,11,2],[9.4,7,1.6],[0,15,2],[-5,16,2.2],[6,17,2.2]]){const t=makeProp('t','tree',{color:'#2f6a58',seed:x,scale:s});t.g.position.set(x,-.4,z);k.g.add(t.g)}
  for(const x of[-2.6,-1.9,2.55])for(const z of[1.75]){const b=makeProp('b','bush',{color:'#3a7a5c',seed:x,scale:.9});b.g.position.set(x,-.36,z);k.g.add(b.g)}
  hills(k,['#2f5a5c','#3a6a5a'],26,-1,9,7);
  builtin(o,k,'door','door',[-.72,0,-.97]);builtin(o,k,'lamp','lamp',[1,1.63,-1]);builtin(o,k,'switch','switch',[.2,.74,-1]);builtin(o,k,'window','window',[2,1.38,-.98]);builtin(o,k,'crate','crate',[1.1,0,-.56],.12);
  builtin(o,k,'chair','chair',[-2.1,0,-.35],.45,{color:'#8d5a3f'});builtin(o,k,'plant','plant',[1.72,0,-.72]);builtin(o,k,'mailbox','mailbox',[1.35,-.36,5.6],.4);
  Object.assign(o.marks,{door:[-.72,0,-.35],by_switch:[.58,0,-.42],on_crate:[1.1,.52,-.52],under_lamp:[.78,0,.05],step:[.35,0,.95],yard:[.4,-.36,3.1],yard_left:[-1.3,-.36,3.4],rail:[2.4,0,.85],railing_top:[2.4,.78,1.15],near_lamp:[.4,1.5,-.5],over_yard:[.7,1.2,2.6]});
  o.box=[[-3.4,-.12,-.78],[3.6,3.6,9.5]]},
 workshop(k,o){room(k,o,{wall:'#b98a62',floor:'#8f5e40',wainscot:'#6f4a3a',wallKind:'planks'});
  k.box(2.3,.09,.66,T('planks','#c08a50'),-.95,.78,-1.1);for(const x of[-2,.1])k.box(.1,.76,.5,T('planks','#8a5730'),x,.38,-1.1);k.box(1.5,.95,.05,T('planks','#cfa56a'),-.95,1.72,-1.47,{tile:1.2});
  for(const[x,c,a]of[[-1.5,'#d9473a',.1],[-1.2,'#8b95a0',-.1],[-.9,'#e0a23b',.05],[-.6,'#4e8c8a',.2],[-.4,'#8b95a0',0]]){k.box(.045,.36,.03,T('planks',c),x,1.7,-1.42,{rz:a});k.box(.15,.07,.04,T('metal','#8b95a0'),x+Math.sin(-a)*.2,1.9,-1.41,{rz:a})}
  for(let i=0;i<3;i++){k.box(1.35,.05,.27,T('planks','#8a5730'),1.72,1.15+i*.52,-1.33);for(let j=0;j<4;j++){const h=.14+k.r()*.22;k.cyl(.08,.085,h,T('metal',['#c9503a','#3d8a86','#d9a04a','#6a5a8a'][(i+j)%4]),1.25+j*.3,1.18+i*.52+h/2,-1.32)}}
  builtin(o,k,'window','window',[.45,1.85,-1.48],0,{color:'#8fb8ff'});builtin(o,k,'machine','machine',[1.75,0,-.95],-.25);builtin(o,k,'toolcrate','crate',[-2.05,0,-.35],.3);builtin(o,k,'lantern','lantern',[-1.75,.83,-1.05]);builtin(o,k,'gear','gear',[.02,.83,-1.15],.2,{scale:.6});
  Object.assign(o.marks,{bench:[-.85,0,-.5],machine:[1.1,0,-.4]});o.props.bench_top=null;delete o.props.bench_top},
 kitchen(k,o){room(k,o,{wall:'#e9c98f',floor:'#c96a4e',floorKind:'tiles',wainscot:'#4f8f8a',beams:'#8a5a3c'});
  k.box(2.6,.86,.62,T('planks','#3f7f86',{turn:1,joints:0}),-.95,.43,-1.13);k.box(2.7,.08,.7,T('plaster','#f3e3c4'),-.95,.9,-1.1);for(const x of[-1.9,-1.3,-.7,-.1]){k.box(.5,.62,.03,T('paint','#4f9a9a'),x+.02,.46,-.81);k.ball(.025,T('metal','#e6b34a'),x+.2,.62,-.78)}
  k.box(.86,.96,.66,T('metal','#e2dccd'),1.05,.48,-1.12);k.box(.6,.42,.03,'#2a2432',1.05,.42,-.78);for(let i=0;i<4;i++)k.cyl(.04,.04,.04,'#c9503a',.76+i*.19,.82,-.77,{rx:B/2});k.lathe([[0,0],[.2,0],[.22,.2],[.2,.22]],T('metal','#cf6d3a'),.95,.98,-1.1);
  k.box(2.1,.05,.26,T('planks','#8a5a3c'),-1.1,1.86,-1.34);for(let j=0;j<7;j++)k.lathe([[0,0],[.08,0],[.1,.1],[.085,.18],[0,.18]],T('paint',['#e2533e','#f3bf3d','#3d9a94','#fff3dc'][j%4]),-1.95+j*.28,1.89,-1.33);
  k.box(.8,1.9,.7,T('metal','#d9584a'),2.05,.95,-1.08);k.box(.03,.5,.04,'#efe9dc',1.74,1.25,-.71);builtin(o,k,'window','window',[.35,1.85,-1.48],0,{color:'#ffd890'});builtin(o,k,'table','table',[-.2,0,.95],0,{scale:.92});builtin(o,k,'clock','clock',[1.25,2.1,-1.45]);
  Object.assign(o.marks,{counter:[-.9,0,-.5],stove:[1.05,0,-.45],table_left:[-1.15,0,.7],table_right:[.8,0,.7],on_table:[-.2,.7,.95]})},
 bedroom(k,o){room(k,o,{wall:'#6f78b0',floor:'#8a5a4a',wainscot:'#4a4a80',beams:'#4c3a58'});
  k.box(1.5,.36,2.1,T('planks','#7a4b3a'),-1.55,.2,-.35);k.box(1.42,.24,2,T('paint','#f3e8d4'),-1.55,.46,-.35);k.box(1.5,.2,1.35,T('stripes','#d9584a',{alt:'#f0a35a'}),-1.55,.54,.02);k.box(.95,.2,.42,T('paint','#fff6e2'),-1.55,.66,-1.08);k.box(1.56,1.05,.1,T('planks','#7a4b3a'),-1.55,.62,-1.42);
  k.box(1.9,.02,1.3,T('stripes','#3d8a86',{n:10,alt:'#e8c07a'}),.45,.012,.4,{tile:1});k.box(.55,.6,.45,T('planks','#8a5a3c'),-.42,.3,-1.2);builtin(o,k,'lamp','lantern',[-.42,.61,-1.2]);builtin(o,k,'window','window',[.7,1.8,-1.48],0,{color:'#7f9cff'});builtin(o,k,'books','book',[1.9,0,-1.1]);builtin(o,k,'clock','clock',[-1.55,2.05,-1.45]);
  Object.assign(o.marks,{bed:[-1.55,.6,-.2],bedside:[-.35,0,-.5],by_window:[.75,0,-.85]})},
 lab(k,o){room(k,o,{wall:'#7fb0ae',floor:'#d8d2c0',floorKind:'tiles',wainscot:'#4a7a80',beams:'#3f5a66'});
  k.box(3,.08,.7,T('plaster','#f0ead8'),-.7,.86,-1.1);k.box(2.9,.82,.55,T('metal','#5a8f98'),-.7,.42,-1.13);['#ff8a5a','#7fe0c8','#ffcf3f','#c98af0'].forEach((c,i)=>{const m=lamp(c,.5);k.lathe([[0,0],[.13,0],[.13,.04],[.045,.2],[.045,.32],[.06,.33]],m,-1.85+i*.42,.9,-1.05,{cast:false})});
  k.box(1.7,1,.05,T('paint','#2f5a52'),-.9,1.9,-1.46);for(let i=0;i<4;i++)k.box(.4+k.r()*.7,.025,.01,'#e8f0dc',-1.15+k.r()*.3,2.2-i*.2,-1.43);builtin(o,k,'machine','machine',[1.7,0,-.95],-.2);builtin(o,k,'globe','globe',[.45,.9,-1.05],0,{scale:.8});builtin(o,k,'button','button',[.75,0,.05],0,{scale:.9});
  Object.assign(o.marks,{bench:[-.9,0,-.45],machine:[1.1,0,-.35]})},
 street(k,o){k.plane(40,26,T('dirt','#6a6478'),0,0,12.6,{tile:3});k.box(40,.14,1.8,T('tiles','#b0a090',{alt:'#a39384'}),0,-.01,-.7,{tile:2.4,wonk:0});
  const cs=['#c2604a','#d9a860','#6a9aa0','#a8707a','#cf8a5a'];for(let i=0;i<9;i++){const w=2.3,x=(i-4)*2.35,h=3.6+k.r()*2.6,c=cs[i%5];k.box(w,h,2.2,T(i%2?'brick':'plaster',c),x,h/2,-2.75);k.box(w+.16,.2,2.3,T('paint','#f1ddb8'),x,h,-2.7);
   for(let y=2;y<h-.6;y+=1.15)for(const q of[-.5,.5]){const on=k.r()<.55;k.box(.56,.76,.06,on?lamp('#ffc870',.8):flat('#3a4668'),x+q,y+.2,-1.64,{cast:false});k.box(.7,.08,.12,T('paint','#f1ddb8'),x+q,y-.22,-1.6)}
   k.box(1.5,1.2,.06,i%3?lamp('#ffd890',.5):flat('#46607a'),x+.2,.95,-1.63);const a=k.box(1.9,.07,.75,T('stripes',cs[(i+2)%5],{alt:'#fff3dc',turn:0}),x+.1,1.78,-1.32,{rx:.42,tile:1.3})}
  for(let i=0;i<8;i++)k.box(.8,.012,.14,T('paint','#efe1c4'),(i-4)*1.9,.008,2.6);
  builtin(o,k,'street_lamp','street_lamp',[1.35,.06,-.25]);builtin(o,k,'bench','bench',[-1.55,.06,-.9]);builtin(o,k,'mailbox','mailbox',[2.35,.06,-.5]);Object.assign(o.marks,{road:[0,0,1.6],under_lamp:[1,.06,-.1],bench:[-1.5,.06,-.35]});for(const m of['left','center','right','far_left','far_right','back'])o.marks[m]=[o.marks[m][0],.06,o.marks[m][2]-.2];o.box=[[-8,.15,-1],[8,6,10]]},
 meadow(k,o){k.plane(70,70,T('grass','#6fa24e'),0,0,0,{tile:3,seg:50,bump:(x,y)=>Math.max(0,Math.hypot(x,y)-5)*.05*(Math.sin(x*.35)+Math.cos(y*.3))});hills(k,['#5a944e','#7fae5a','#4a8458'],-15,-.4,8,6);
  for(const[x,z,s]of[[-3.6,-4,1.3],[4.1,-5.2,1.5],[-7,-9,1.8],[7.5,-10,2]]){const t=makeProp('t','tree',{seed:x,scale:s,color:'#4f9358'});t.g.position.set(x,0,z);k.g.add(t.g)}
  for(let i=0;i<46;i++){const x=(k.r()-.5)*11,z=(k.r()-.6)*8;if(Math.abs(x)<1.3&&z>-.8)continue;k.cyl(.009,.012,.24,'#3f7a4a',x,.12,z);k.ball(.05,flat(['#f3bf3d','#fff3dc','#e97a8a','#b98af0'][i%4]),x,.25,z,{n:1})}
  builtin(o,k,'rock','rock',[-1.7,0,-.9]);builtin(o,k,'bush','bush',[1.9,0,-1.3]);o.marks.on_rock=[-1.7,.52,-.9];o.box=[[-9,.15,-3],[9,6,11]]},
 desert(k,o){k.plane(90,90,T('dirt','#e09a5a'),0,0,0,{tile:4,seg:40,bump:(x,y)=>Math.max(0,Math.hypot(x,y)-10)*.012*(1+Math.sin(x*.2+y*.12))});
  for(const[x,z,w,h]of[[-8,-14,5,6],[6,-17,6,7.5],[-17,-20,7,8],[15,-15,5,5],[0,-28,8,6]]){k.cyl(w*.42,w*.56,h,T('strata','#c9503a'),x,h/2-.3,z,{n:9});k.cyl(w*.62,w*.85,h*.35,T('strata','#d9713f'),x,h*.14,z,{n:9})}
  for(const[x,z,s]of[[-2.8,-2.6,1.2],[3.4,-3.4,1.4],[-6,-5,1]]){const c=makeProp('c','cactus',{scale:s,seed:x});c.g.position.set(x,0,z);k.g.add(c.g)}
  builtin(o,k,'rock','rock',[1.7,0,-.7],.4,{color:'#c97a55'});builtin(o,k,'cactus','cactus',[-1.75,0,-1]);o.box=[[-9,.15,-3],[9,6,11]]},
 moon(k,o){k.plane(80,80,T('dirt','#a9a4b8'),0,0,0,{tile:4,seg:60,bump:(x,y)=>{let h=0;for(const[a,b,r]of[[-4,5,2],[5,7,2.6],[-9,12,3.5],[8,-4,2],[2,14,3]]){const d=Math.hypot(x-a,y-b)/r;h+=d<1?-.5*(1-d*d):d<1.35?.3*(1.35-d):0}return h}});
  for(let i=0;i<16;i++)k.lump(.15+k.r()*.4,T('strata','#9a92ac'),(k.r()-.5)*15,.05,-2-k.r()*9,{flat:.7});k.put(new THREE.SphereGeometry(2.6,48,30),T('earth','#3a86c8'),4.4,8.4,-22,{cast:false,ry:-1.1,rz:.3});
  builtin(o,k,'rocket','rocket',[1.9,.32,-1.9]);builtin(o,k,'flag','sign',[-1.8,0,-1.1],.2,{text:'MOON'});builtin(o,k,'rock','rock',[-.9,0,-1.8],0,{color:'#9a92ac'});o.box=[[-8,.15,-1.2],[8,6,11]]},
 ship(k,o){const deck=T('planks','#c08a54',{n:7}),hull=T('planks','#2f6f74',{n:4,joints:0});const w=k.plane(90,90,T('water','#2f78b8'),0,-1.3,0,{tile:5});o.tick=t=>{k.g.rotation.z=Math.sin(t*1.1)*.022;w.position.x=Math.sin(t*.7)*.5};
  k.box(5.4,.12,6,deck,0,-.06,.2,{tile:2.4,wonk:0});for(const q of[-1,1]){k.box(.14,.72,6,hull,q*2.7,.3,.2);k.box(.24,.09,6,T('planks','#8a5730'),q*2.7,.7,.2)}k.box(5.4,.72,.14,hull,0,.3,-2.75);k.box(5.6,.09,.24,T('planks','#8a5730'),0,.7,-2.75);
  k.cyl(.13,.16,6,T('planks','#8a5730',{turn:1}),-1.1,3,-1.7);k.cyl(.06,.06,3.4,T('planks','#8a5730'),-1.1,3.5,-1.6,{rz:B/2});k.put(new THREE.PlaneGeometry(3,2.1,12,8).translate(0,0,0),T('stripes','#cf4b3a',{alt:'#fff3dc',both:1}),-1.1,2.45,-1.5,{wonk:.02});for(const x of[-2.6,.6])k.rope([[x,.7,-1],[x*.6-.4,2.4,-1.3],[-1.1,4.6,-1.7]],.018,'#7a5a3a');
  const wh=new THREE.Group();wh.position.set(1.25,.85,-1.2);k.g.add(wh);k.put(new THREE.TorusGeometry(.4,.045,8,26),T('planks','#8a5730'),0,0,0,{to:wh});for(let i=0;i<4;i++)k.box(1.06,.045,.045,T('planks','#a8683c'),0,0,0,{to:wh,rz:i*B/4});k.box(.16,.85,.16,T('planks','#8a5730'),1.25,.42,-1.32);
  builtin(o,k,'barrel','barrel',[-1.95,0,-1.1]);builtin(o,k,'crate','crate',[2.05,0,-.4],.2);builtin(o,k,'lantern','lantern',[2.05,.54,-.4]);Object.assign(o.marks,{wheel:[1.2,0,-.65],rail:[-2.2,0,.4]});o.box=[[-2.5,.2,-1.4],[2.5,5,10]]},
 stage(k,o){k.plane(40,40,T('plaster','#d98a5a'),0,0,0,{tile:4});k.box(40,14,.1,T('plaster','#3d8a8a'),0,6,-4.2,{tile:5,wonk:0});k.cyl(1.9,2,.16,T('planks','#c98a50'),0,.0,-.2,{n:40});o.marks=Object.fromEntries(Object.entries(std).map(([n,p])=>[n,[p[0],Math.hypot(p[0],p[2]+.2)<1.8?.08:0,p[2]]]));o.box=[[-7,.15,-1.5],[7,6,11]]}};
export const SETS=Object.keys(S);
export function buildSet(name){const k=new Kit('set-'+name),o={name,g:k.g,marks:structuredClone(std),props:{},box:[[-5,.15,-1],[5,5,10]],tick:null,indoor:false};S[name](k,o);return o}
