// Hand-held 2D props. Origin is the grip, +x points away from the hand.
import {rgba,light,dark} from './util.js';
const INK='#26130f';
const P=fn=>{const p=new Path2D();fn(p);return p};
const box=(x,y,w,h,r=.01)=>P(p=>p.roundRect(x,y-h/2,w,h,r)),dot=(x,y,r,q=r)=>P(p=>p.ellipse(x,y,r,q,0,0,7));
const I={
 wrench:(d,s)=>{s(box(-.05,0,.27,.045,.02),'#a9b4bd');s(P(p=>{p.arc(.27,0,.07,.62,5.66);p.lineTo(.27,0);p.closePath()}),'#a9b4bd')},
 screwdriver:(d,s)=>{s(box(.07,0,.2,.032),'#d5dde2');s(box(-.06,0,.15,.056,.025),'#e2523e')},
 hammer:(d,s)=>{s(box(-.05,0,.3,.034,.01),'#c98d54');s(box(.21,0,.075,.18,.015),'#8b95a0')},
 bulb:(d,s,g)=>{const q=g.createRadialGradient(.15,0,0,.15,0,.2);q.addColorStop(0,rgba('#ffe28a',.5));q.addColorStop(1,rgba('#ffe28a',0));g.fillStyle=q;g.fillRect(-.1,-.25,.5,.5);s(box(-.01,0,.07,.06,.01),'#98a0a8');s(dot(.14,0,.095,.085),'#fff0b4')},
 book:(d,s)=>{s(box(-.03,.02,.2,.25,.01),'#b8453b');s(box(0,.02,.15,.2,.01),'#f7ecd2',.01)},
 cup:(d,s)=>{s(box(-.01,.04,.13,.15,.02),'#fff4dc');s(box(-.01,.03,.13,.04,0),'#3d9a94',.01)},
 phone:(d,s)=>{s(box(0,.03,.1,.19,.02),'#2f3646');s(box(.015,.035,.07,.13,.005),'#8fe3ef',.01)},
 lantern:(d,s,g)=>{const q=g.createRadialGradient(.08,-.12,0,.08,-.12,.3);q.addColorStop(0,rgba('#ffcf6a',.65));q.addColorStop(1,rgba('#ffcf6a',0));g.fillStyle=q;g.fillRect(-.3,-.5,.8,.8);s(box(.01,-.12,.14,.17,.02),'#ffe08a');s(box(-.005,-.215,.17,.03,.01),'#5b4038');s(box(-.005,-.025,.17,.03,.01),'#5b4038')},
 magnifier:(d,s)=>{s(box(-.04,0,.16,.035,.015),'#8a5a35');s(dot(.21,0,.1),'#cfeef7')},
 map:(d,s)=>{s(box(-.05,.03,.3,.22,.005),'#f0dcae');s(P(p=>{p.moveTo(0,.08);p.lineTo(.08,-.02);p.lineTo(.18,.06)}),null,.018,'#d0443a')},
 coin:(d,s)=>{s(dot(.06,0,.075),'#f3bf3d');s(dot(.06,0,.045),'#ffdf82',.01)},
 key:(d,s)=>{s(box(.05,0,.17,.026,.005),'#f0b93c');s(box(.16,-.03,.022,.055,.002),'#f0b93c');s(P(p=>{p.arc(.02,0,.055,0,7);p.moveTo(.045,0);p.arc(.02,0,.025,0,7,true)}),'#f0b93c')},
 flag:(d,s)=>{s(box(-.05,0,.5,.022,.005),'#8a5a35');s(P(p=>{p.moveTo(.42,0);p.lineTo(.42,.25);p.lineTo(.3,.2);p.lineTo(.18,.25);p.lineTo(.18,0);p.closePath()}),d.accent)},
 flower:(d,s)=>{s(box(0,0,.18,.016,.004),'#4f9a4d');for(let i=0;i<6;i++)s(dot(.22+Math.cos(i)*.05,Math.sin(i)*.05,.036),'#ee7f95',.012);s(dot(.22,0,.03),'#ffd45e',.012)},
 envelope:(d,s)=>{s(box(-.03,.02,.23,.16,.01),'#fff3dc');s(P(p=>{p.moveTo(-.03,.1);p.lineTo(.085,.01);p.lineTo(.2,.1)}),null,.014)},
 bucket:(d,s)=>{s(P(p=>{p.moveTo(0,-.05);p.lineTo(.2,-.05);p.lineTo(.17,-.27);p.lineTo(.03,-.27);p.closePath()}),'#8fa3ad')},
 toolbox:(d,s)=>{s(box(-.12,-.13,.32,.17,.02),'#d9473a');s(box(-.12,-.07,.32,.035,0),'#a82f2c',.012)},
 pencil:(d,s)=>{s(box(-.05,0,.2,.035,.004),'#f3bf3d');s(P(p=>{p.moveTo(.15,.0175);p.lineTo(.2,0);p.lineTo(.15,-.0175);p.closePath()}),'#f6dcb0',.01)}};
export const ITEMS=Object.keys(I);
// These hang or stand straight in the hand; everything else points the way the hand points.
export const HANGS=['cup','phone','lantern','map','envelope','bucket','toolbox','book'];
// Small things are drawn larger and further out, so that a hand never hides what it holds: [size, distance along the grip, lift].
const SHOW={key:[1.8,.05,0],coin:[1.7,.07,0],cup:[1.6,.03,.02],phone:[1.6,.02,.05],pencil:[1.8,.05,0],screwdriver:[1.45,.02,0],book:[1.25,.02,.04],envelope:[1.25,.03,0]};
export function drawItem(g,name,rig){const f=I[name];if(!f)return;const[z,x,y]=SHOW[name]||[1.1,0,0];g.translate(x,y);g.scale(z,z);f(rig.d,(p,c,w=.018,sc=INK)=>{if(c){g.fillStyle=c;g.fill(p)}g.strokeStyle=sc;g.lineWidth=w/z;g.stroke(p)},g)}
