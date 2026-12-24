import {tex,signMat,printMat,shine,V} from '../kit.js';
import {storefront,boardwalk,porch,fence,tree,bush,bunting,lampPost,litter,awning} from '../arch.js';
export default {
 mainstreet:{doc:'Old main street, 1890s: false-front shops, boardwalk, bank, barber, general store, water tower. Outdoor.',signs:{main:'FIRST BANK',left:'BARBER',right:'GENERAL STORE',far:'HOTEL'},
  build(k,S){k.plane(70,46,tex('ruts','#d3b088'),0,0,2,{tile:5,seg:40,bump:(x,z)=>Math.abs(x)>26||z<-4?0:.03*Math.sin(x*1.3)*Math.cos(z*1.7)});k.plane(160,90,tex('grass','#a9b061'),0,-.03,-40,{tile:6});
   boardwalk(k,-14.5,14.5,-2.1,1.5);const row=[[-11,'BAKERY','#e0b25a','peak',4,'#3f7f7a'],[-6.4,S.sign('left','BARBER'),'#5f9a94','arch',3.9,'#c8463a'],[-1,S.sign('main','FIRST BANK'),'#c4644a','step',5.2,null],[5,S.sign('right','GENERAL STORE'),'#e8cf9a','flat',5,'#4a7a4a'],[10.8,S.sign('far','HOTEL'),'#8a93b8','step',5,'#b5563a']];
   const doors=[];row.forEach(([x,t,c,s,w,a],i)=>{const o=storefront(k,x,-3,{w,h:i===2?4.6:3.7+(i%2)*.4,color:c,shape:s,sign:t,awning:a,style:i===2?'brick':i===3?'planks':'siding',sub:i===2?'SAFE SINCE 1871':undefined,signBg:['#f2e4c4','#f6efe0','#3a4a3a','#7a2f2a','#f2e4c4'][i],signInk:['#5a2420','#a3362c','#f0c65a','#f6e6c0','#2f3f6a'][i],upper:i===2?3:2,door:['#7a3f34','#a3362c','#4a2f22','#3f6a4a','#5a3a2a'][i],curtain:i===4?'#e8b0a0':undefined});doors.push(o.door)});S.door=doors[2];
   for(const[x,s]of[[-2.9,1],[.9,1]]){k.cyl(.17,.2,2.5,tex('stone','#e6dcc4'),x,1.38,-2.55);k.box(.5,.14,.5,'#efe6d0',x,2.68,-2.55);k.box(.5,.14,.5,'#efe6d0',x,.2,-2.55)}k.box(4.6,.2,1,'#efe6d0',-1,2.84,-2.6);k.cut([[-2.4,0],[2.4,0],[0,.75]],.3,'#e6dcc4',-1,2.94,-2.5);k.cyl(.3,.3,.06,'#e2b04a',-1,3.18,-2.31,{rx:Math.PI/2});
   // barber pole turns
   const pole=k.group(-8.05,1.4,-2.35,0,{live:true});k.into(pole,()=>{k.cyl(.09,.09,.8,tex('stripes','#c8463a',{n:4}),0,0,0,{rz:0});k.ball(.12,'#e2b04a',0,.47,0);k.ball(.12,'#e2b04a',0,-.47,0)});k.tick(t=>pole.rotation.y=t*2.4);
   // street furniture, near and far
   for(const[x,z,n]of[[3.3,-1.75,2],[7.2,-1.7,3],[-9.2,-1.7,2],[-4.3,-1.75,1]])for(let i=0;i<n;i++){k.lathe([[0,0],[.21,0],[.28,.2],[.29,.36],[.27,.54],[.21,.72],[0,.7]],tex('planks','#9a6638'),x+i*.55,.13,z+k.rnd(-.12,.12));for(const y of[.13,.5])k.ring(.285,.014,'#4b4550',x+i*.55,.13+y+.08,z,{rx:Math.PI/2})}
   for(const[x,z,s]of[[6,-1.7,.55],[6.5,-1.75,.45],[6.2,-1.7,.4],[-10.3,-1.6,.5]]){k.box(s,s,s,tex('planks','#b98a55'),x,.13+s/2,z,{tile:.7,ry:k.rnd(-.3,.3)})}for(let i=0;i<14;i++)k.ball(.085,k.pick(['#d8462f','#e8842f','#a9c04a']),6+k.rnd(-.2,.25),.73+k.rnd(0,.05),-1.7+k.rnd(-.16,.16));
   k.box(1.5,.07,.4,tex('planks','#8a5f3b'),-6.4,.6,-1.75);for(const x of[-7,-5.8])k.box(.09,.48,.36,'#6b4a30',x,.36,-1.75);
   for(const x of[-3.6,2.6]){k.bar([x-.8,.95,-.75],[x+.8,.95,-.75],.045,tex('planks','#8a5f3b'));for(const s of[-.7,.7])k.bar([x+s,0,-.75],[x+s,1,-.75],.05,'#7a5236')}k.box(1.5,.36,.5,tex('planks','#8f6a45'),2.6,.2,-.2,{tile:1});k.box(1.36,.03,.38,tex('water','#6fb4cc'),2.6,.37,-.2);
   k.card(.5,.7,printMat('wanted',{}),-2.25,1.45,-2.86);k.card(.42,.58,printMat('news',{text:'BANK SAYS TRUST US'}),1.02,1.5,-2.86,{rz:.05});
   bunting(k,[-8.4,3.7,-2.6],[-1,4.9,-2.3],.6);bunting(k,[-1,4.9,-2.3],[7.6,3.6,-2.6],.6);lampPost(k,-3.9,-.95);lampPost(k,8,-.95);
   // water tower, church, hills
   k.cyl(1.2,1.2,1.7,tex('planks','#a5734a',{turn:1}),-15.5,5.6,-9);k.cone(1.45,.9,tex('shingle','#7a5a50'),-15.5,6.9,-9);for(const[a,b]of[[-1,-1],[1,-1],[-1,1],[1,1]])k.bar([-15.5+a*1.3,0,-9+b*1.3],[-15.5+a*.8,4.8,-9+b*.8],.1,'#7a5236',{square:true});k.box(2.6,5,3,tex('siding','#efe6d2'),14.8,2.5,-12);k.cone(1.9,3.6,tex('shingle','#6b5a6a'),14.8,8.6,-12,{n:4,ry:.785});k.box(1.7,2,1.7,tex('siding','#efe6d2'),14.8,5.9,-12);
   for(let i=0;i<9;i++)k.lump(9+k.rnd(0,5),tex('grass',k.pick(['#8aa05a','#9cab62','#7f9a62'])),-46+i*11.5,-3.5,-46-k.rnd(0,8),{flat:.62,rough:.1,n:3});for(const[x,z]of[[-19,-6],[18.6,-6],[-21,-14],[21,-15],[-9,-15],[3,-16],[9,-14]])tree(k,x,z,{s:k.rnd(1.2,1.9),color:k.pick(['#6a9a48','#7faa50','#5f8f4a'])});
   fence(k,-20,-14.6,-1.6);fence(k,14.8,20,-1.6);for(const x of[-17,-15.4,15.6,18])bush(k,x,-2.4,1.2);litter(k,34,9,{z:3,keep:[],stones:170,tufts:150});
   // near things that slide past the lens
   fence(k,-13,-5.2,6.6,{h:1.05});fence(k,5.6,13,6.6,{h:1.05});bush(k,-7,7.1,1.3);bush(k,8,7.2,1.5);k.lathe([[0,0],[.23,0],[.3,.2],[.32,.38],[.3,.56],[.23,.76],[0,.73]],tex('planks','#8f5c34'),-4.4,0,5.4);
   S.prop('door_sign','paper',.05,1.1,-2.8,0,{text:'BACK IN FIVE'});
   const m=S.mark;m('a',-1.05,0,.5);m('b',.15,0,.62);m('c',-2.3,0,.35);m('d',1.35,0,.85);m('door',-1,.14,-2.2);m('step',-1,.14,-1.6);m('street',-.2,0,2.4);m('near',-1.6,0,3.7);m('far',5,.14,-1.7);m('bench',-6.4,.14,-1.7,{seat:.5});m('enter_left',-9,0,1);m('enter_right',9,0,1);[[-.42,.14,-1.45],[.98,.14,-1.7],[-1.95,.14,-1.55],[2.35,.14,-1.45],[-3.3,.14,-1.75],[3.6,.14,-1.6],[-4.5,.14,-1.5],[5,.14,-1.7]].forEach((p,i)=>m('crowd'+(i+1),...p,{yaw:p[0]<0?18:-18}));
   S.wall(-14,0,-7,13.5,4.6,-2.9);S.bounds(-24,.15,-2.3,24,16,24)}}};
