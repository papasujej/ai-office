// A quiet animal ward seen from the floor, for "Who's Pushing This Turtle's Wheelchair?": the same room in winter and in spring.
import * as THREE from 'three';
import {P,W,dec,part,art,rgba,letters} from '../props/basics.js';
import {room,win,sunPatch,table} from './indoor_public.js';
const PI=Math.PI,{sin,cos}=Math;
const lino=(a,b)=>art('lino'+a+b,512,512,(g,w,h,r)=>{for(let i=0;i<2;i++)for(let j=0;j<2;j++){g.fillStyle=(i+j)%2?a:b;g.fillRect(i*w/2,j*h/2,w/2,h/2)}for(let i=0;i<260;i++){g.fillStyle=rgba(r()<.5?'#ffffff':'#3a5a58',.16);g.fillRect(r()*w,r()*h,3+r()*5,3)}},{repeat:true});
const TEAL='#4f9a94',SHELL='#f3dfae';
// Snow or spring behind a low window whose middle is at cx; Z = where the back wall stands.
function weather(k,cx,Z,spring){
  k.put(new THREE.PlaneGeometry(9,8),new THREE.MeshBasicMaterial({color:spring?'#a9dcf2':'#c3d6ea'}),cx,2.6,Z-5.2,{cast:false,vary:0,wonk:0});k.plane(9,6,P(spring?'#86bd52':'#f3f7fb'),cx,-.02,Z-3.1,{cast:false});
  for(const[x,z,s]of[[-1.15,-2.3,1],[1.35,-2.9,1.2],[2.6,-2.1,.9]]){const c=spring?'#7a5236':'#6a5a58',X=cx+x,W=Z+z;k.cyl(.07*s,.11*s,1.9*s,c,X,.9*s,W,{n:10,wonk:0});
   for(let i=0;i<7;i++){const a=i*2.4,y=(.9+i*.15)*s,l=(.62-i*.05)*s,q=[X+cos(a)*l,y+.42*s,W+sin(a)*l*.5];k.bar([X,y,W],q,.024*s,c);if(!spring)k.ball(.05*s,'#ffffff',q[0],q[1],q[2],{s:[1.6,.7,1],n:8,cast:false})}
   if(spring)for(let i=0;i<9;i++){const a=i*2.1,l=.5*s*(i%3+1)/3;k.ball(.33*s,['#8fce58','#79bd48','#f4b8cf'][i%3],X+cos(a)*l,(1.55+.13*(i%4))*s,W+sin(a)*l*.6,{n:14,cast:false})}}
  if(!spring){for(const x of[-1.6,.4,2.1])k.ball(.55,'#ffffff',cx+x,-.1,Z-1.4,{s:[1.6,.55,1],n:18,cast:false});const D=[];for(let i=0;i<40;i++)D.push(part(k,0,0,0,()=>k.ball(.022,'#ffffff',0,0,0,{n:6,cast:false})));k.tick(t=>D.forEach((d,i)=>{const h=2.4,y=(i*.619*h+h*9-t*(.32+.1*(i%3)))%h;d.position.set(cx-1.9+(i*.377%1)*4.2+.08*sin(t+i),y,Z-.6-(i*.713%1)*1.2)}))}
  else for(let i=0;i<14;i++)k.ball(.045,['#f7d24a','#f27aa0','#ffffff'][i%3],cx-1.5+i*.26,.22+.06*(i%3),Z-.45-.1*(i%4),{n:10,cast:false});
  sunPatch(k,cx-.1,Z+2.45,2.5,1.5,{skew:.5})}
const WIN=[.25,.98,2.5,1.25],shelfOf=(k,cx,Z)=>{k.box(.9,.5,.4,W('#b9804a',3),cx-2.25,.25,Z+.35,{wonk:0});for(let i=0;i<3;i++)k.pad(.5,.08,.3,['#f6c65a','#e8705a','#fbf5e6'][i],cx-2.25,.54+i*.082,Z+.35,{round:.5});
  k.cyl(.17,.14,.09,P('#4f8fc8'),cx+2.2,.045,Z+1.1,{n:24});k.cyl(.15,.15,.01,'#a8dcf0',cx+2.2,.086,Z+1.1,{n:24,cast:false})};
const plate=(k,text,x,y,z,w=.62,h=.3,ink='#3f7f7a')=>{k.box(w+.04,h+.04,.02,P(ink),x,y,z,{wonk:0});dec(k,w,h,art('wardsign'+text+ink,512,Math.round(512*h/w),(c,a,b)=>{c.fillStyle='#fbf5e6';c.fillRect(0,0,a,b);letters(c,text,a/2,b/2,a*.86,b*.72,{font:'block',fill:ink,lines:text.length>9?2:1})}),x,y,z+.013)};
const make=spring=>({indoor:true,dof:1,doc:`Animal ward at floor level, ${spring?'spring: green leaves and blossom':'winter: snow and bare branches'} outside a low window. Marks: middle, left, right, back. Indoor.`,signs:{main:'QUIET PLEASE'},
 build(k,S){const X=2.9,Z=-2.3;S.sun=[-2.2,3.4,2.6];
  const g=room(k,S,{x0:-X,x1:X,z0:Z,z1:5.4,h:3,floor:lino('#cfe2d6','#b6d2c8'),floorTile:.9,mat:P(SHELL),tile:2,wain:.3,wainCol:TEAL,rail:'#fbf5e6',skirt:'#3f7f7a',cornice:false,ceil:P('#f2ead6'),back:{holes:[WIN]}});
  k.into(g.back,()=>win(k,WIN,{cols:2,rows:1,trim:'#fbf5e6'}));weather(k,0,Z,spring);shelfOf(k,0,Z);plate(k,S.sign('main','QUIET PLEASE'),2.25,1.55,Z+.02);
  const m=S.mark;m('middle',0,0,.5);m('left',-1,0,.5);m('right',1,0,.5);m('back',0,0,-.6);m('a',-.9,0,-.2);m('b',.9,0,-.2);m('c',-1.9,0,-.6);m('d',1.9,0,-.6);m('near',0,0,1.6);m('far',0,0,-1.4);m('enter_left',-2.6,0,1);m('enter_right',2.6,0,1);for(let i=0;i<6;i++)m('crowd'+(i+1),-2.3+i*.9,0,-1.5)}});
// Three places side by side, so that one sentence can go from one to the next: the ward floor in winter, the vet's desk, and a home in Denmark.
const two_desks={indoor:true,dof:1,doc:'Three places side by side for one sentence that travels: ward floor in winter on the far left (mark ward), a vet\'s desk (mark desk_a, person a behind it) and a home desk in Denmark (mark desk_b, person b behind it). A thin wall stands between the two desks; things can fly past its front edge. Indoor.',signs:{main:'MARYLAND ZOO',place:'DENMARK'},
 build(k,S){const x0=-10,x1=3.6,Z=-2.3,mid=(x0+x1)/2,DK=[1.75-mid,1.5,1.5,1.25],WD=[-7+WIN[0]-mid,...WIN.slice(1)];S.sun=[-2.2,3.4,2.6];
  const g=room(k,S,{x0,x1,z0:Z,z1:5.4,h:3,floor:lino('#cfe2d6','#b6d2c8'),floorTile:.9,mat:P(SHELL),tile:2,wain:.3,wainCol:TEAL,rail:'#fbf5e6',skirt:'#3f7f7a',cornice:false,ceil:P('#f2ead6'),back:{holes:[WD,DK]}});
  k.into(g.back,()=>{win(k,WD,{cols:2,rows:1,trim:'#fbf5e6'});win(k,DK,{cols:2,rows:2,trim:'#ffffff'})});weather(k,-7,Z,false);shelfOf(k,-7,Z);
  // walls between the places
  for(const[x,z]of[[-4.1,.3],[-.05,-.35]])k.box(.14,3,z-Z,P('#fbf5e6'),x,1.5,(z+Z)/2,{wonk:0});
  // the vet's corner: teal wall, shelf with bottles, plate
  k.box(3.8,2.7,.02,P('#a9d8cf'),-2.08,1.65,Z+.02,{wonk:0,cast:false});plate(k,S.sign('main','MARYLAND ZOO'),-2.8,1.72,Z+.04,1.0,.44,'#2f6f6a');k.box(1.3,.05,.26,W('#b9804a',2),-1.05,1.62,Z+.16,{wonk:0});for(let i=0;i<6;i++){const c=['#e8705a','#f6c65a','#4f8fc8','#fbf5e6','#7dbb6a','#8a6ab8'][i];k.cyl(.055,.06,.2+.04*(i%3),P(c),-1.58+i*.21,1.745+.02*(i%3),Z+.16,{n:16,wonk:0});k.cyl(.035,.035,.04,'#fbf5e6',-1.58+i*.21,1.87+.04*(i%3),Z+.16,{n:12,wonk:0})}
  // Denmark: yellow wall round the window, wooden floor, row of coloured houses outside, small flag
  const B={wonk:0,cast:false},yw=P('#f6cf62');k.box(1.0,2.7,.02,yw,.5,1.65,Z+.02,B);k.box(1.1,2.7,.02,yw,3.06,1.65,Z+.02,B);k.box(1.5,.57,.02,yw,1.75,.585,Z+.02,B);k.box(1.5,.87,.02,yw,1.75,2.56,Z+.02,B);k.plane(3.6,7.6,W('#c98f56',8),1.82,.006,1.5,{cast:false});
  k.put(new THREE.PlaneGeometry(7,6),new THREE.MeshBasicMaterial({color:'#bfe0f0'}),1.75,2.6,Z-4,{cast:false,vary:0,wonk:0});for(let i=0;i<5;i++){const x=.1+i*.86,h=1.9+.25*(i%2);k.box(.84,h,.5,P(['#d8492f','#f0b53a','#3f7fb0','#e88a5a','#6aa06a'][i]),x,h/2,Z-2.6,B);k.cone(.62,.5,'#8a4030',x,h+.25,Z-2.6,{n:4,ry:PI/4,cast:false,wonk:0});for(const a of[-.2,.2])for(const y of[.9,1.45])k.box(.2,.28,.02,'#fdf6e0',x+a,y,Z-2.34,B)}
  plate(k,S.sign('place','DENMARK'),1.5,1.93,Z+.22,.86,.3,'#c8242c');
  k.cyl(.012,.012,.62,'#fbf5e6',2.42,1.05,-.1,{n:10,wonk:0});k.cyl(.06,.07,.03,'#fbf5e6',2.42,.755,-.1,{n:18,wonk:0});k.box(.36,.24,.012,P('#c8242c'),2.23,1.22,-.1,B);k.box(.36,.045,.016,'#ffffff',2.23,1.22,-.1,B);k.box(.045,.24,.016,'#ffffff',2.29,1.22,-.1,B);
  // two desks
  table(k,-2,.0,1.9,.8,.74,{color:'#b9804a'});table(k,1.85,.0,2.5,.8,.74,{color:'#e8dcc0'});
  const m=S.mark;m('ward',-7,0,.5);m('desk_a',-2,.74,.05);m('desk_b',1.7,.74,.05);m('a',-2.62,0,-.72);m('b',1.98,0,-.72);m('c',-1.3,0,-.75);m('d',.95,0,-.75);m('near',-1.4,0,1.8);m('far',-2,0,-1.5);m('enter_left',-3.7,0,1.4);m('enter_right',3.2,0,1.4);for(let i=0;i<6;i++)m('crowd'+(i+1),-3.6+i*.5,0,-1.6)}};
export default{turtle_ward:make(false),turtle_ward_spring:make(true),two_desks};
