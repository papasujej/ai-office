// Church things: the red folding fan (abaniko), a crystal chandelier on its chain, and the gilded altar the church sets share.
import * as THREE from 'three';
import {shine,glow,tex} from '../kit.js';
import {art,P,W,sheen,put,part,rgba,dark,light,mix,smooth,clamp,blotch} from './basics.js';
const PI=Math.PI,TAU=PI*2,sin=Math.sin,cos=Math.cos,D=PI/180,GOLD='#e6b23c';
// Folding fan. The pivot is the origin, so it stays in the hand while the leaf opens and shuts.
// p.aim: where the shut fan points, in degrees from straight up, clockwise as seen from the front (0 up, 90 to the right, 150 down).
function abaniko(k,p){
  const c=p.color||'#d3222e',n=13,R=.4,r=.15,aim=-(p.aim||0)*D,span=(p.span||156)*D,mat=art('abaniko'+c,1024,384,(g,w,h,q)=>{
    g.fillStyle=c;g.fillRect(0,0,w,h);blotch(g,w,q,[light(c,.16),dark(c,.18)],18,90);
    g.fillStyle='#f7c84c';g.fillRect(0,0,w,h*.09);g.fillStyle=rgba('#fff3d8',.9);g.fillRect(0,h*.13,w,h*.025);g.fillStyle=dark(c,.4);g.fillRect(0,h*.93,w,h*.07);
    for(let i=0;i<6;i++){const x=w*(i+.5)/6,y=h*(i%2?.5:.42),s=h*.13;g.strokeStyle='#f7c84c';g.lineWidth=7;g.beginPath();g.moveTo(x-w*.06,h*.72);g.quadraticCurveTo(x,h*.86,x+w*.06,h*.68);g.stroke();for(let j=0;j<5;j++){const a=j/5*TAU-PI/2;g.fillStyle='#fff6e8';g.beginPath();g.ellipse(x+cos(a)*s*.62,y+sin(a)*s*.62,s*.5,s*.32,a,0,7);g.fill()}g.fillStyle='#f7c84c';g.beginPath();g.arc(x,y,s*.27,0,7);g.fill()}
  });
  const N=(n-1)*2,geo=new THREE.BufferGeometry(),pos=new Float32Array((N+1)*6),uv=[],ix=[];
  for(let i=0;i<=N;i++)for(let j=0;j<2;j++){uv.push(i/N,j);if(i<N&&!j){const a=i*2;ix.push(a,a+2,a+1,a+1,a+2,a+3)}}
  geo.setAttribute('position',new THREE.BufferAttribute(pos,3));geo.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));geo.setIndex(ix);
  const root=k.group(0,0,0,0,{live:true});let leaf;const sticks=[];
  k.into(root,()=>{leaf=put(k,geo,mat,0,0,0,{live:true,vary:0});leaf.frustumCulled=false;
    for(let i=0;i<n;i++){const end=i===0||i===n-1;sticks.push(part(k,0,0,0,()=>{k.box(end?.044:.02,end?R+.01:R-.02,.007,end?P(dark(c,.08)):W('#c98a4c'),0,R/2,0,{wonk:0});if(end)k.box(.012,R*.5,.004,sheen(GOLD),0,R*.55,.005,{wonk:0})}))}
    k.cyl(.02,.02,.05,sheen(GOLD),0,.012,0,{rx:PI/2,n:14});k.rope([[0,0,.01],[.02,-.05,.015],[.005,-.1,.02]],.006,sheen(GOLD),{seg:8});k.cone(.022,.07,'#f7c84c',.005,-.135,.02,{n:8});});
  const pose=o=>{const e=clamp(o,0,1.06),s=span*(.035+.965*e);for(let i=0;i<=N;i++){const a=aim+s*(.5-i/N),z=.012*(i%2?1:-1)*(1-.55*e)+(1-e)*.03*(i/N-.5);for(let j=0;j<2;j++){const q=j?R:r,m=(i*2+j)*3;pos[m]=sin(-a)*q;pos[m+1]=cos(a)*q;pos[m+2]=z}}geo.attributes.position.needsUpdate=true;geo.computeVertexNormals();sticks.forEach((g,i)=>{g.rotation.z=aim+s*(.5-i/(n-1));g.position.z=-.012+(1-e)*.05*(i/(n-1)-.5)})};
  pose(0);const tip=[sin(-aim)*R*.62,cos(aim)*R*.62,0];
  return{anchor:tip,grip:[0,.02,0],radius:.3,top:.4,state:p.state||'on',act:(t,o)=>pose(o)}}
// Chandelier. Origin = the hook in the ceiling, so it swings from there; p.len = down to the lowest ornament.
export function chandelier(k,p){
  const L=p.len||2.4,G=sheen(p.color||GOLD),y=-L,s=p.size||1,bulb=shine('#fff2c0',1.5),lit=[];
  k.lathe([[0,0],[.16,0],[.12,-.05],[.03,-.09],[0,-.09]],G,0,0,0,{n:18});
  const top=y+1.12*s,links=Math.max(2,Math.round((L-1.12*s)/.13));for(let i=0;i<links;i++)k.ring(.04,.012,G,0,-.08-(-top-.08)*(i+.5)/links,0,{ry:i%2?PI/2:0,n:12,m:5,s:[.75,1.3,1],wonk:0});
  k.lathe([[0,.02],[.04,.05],[.075,.14],[.045,.2],[.07,.3],[.13,.42],[.12,.5],[.05,.58],[.045,.76],[.09,.84],[.04,.94],[.02,1.12],[0,1.12]].map(([a,b])=>[a*s,b*s]),G,0,y,0,{n:22});
  k.ball(.055*s,shine('#dff4ff',.9),0,y+.005,0,{n:12,s:[1,1.25,1]});
  for(const[n,R,h,q]of[[8,.62,.34,0],[5,.34,.74,.3]]){k.ring(R*.62*s,.014*s,G,0,y+(h+.02)*s,0,{rx:PI/2,n:36,m:6});
    for(let i=0;i<n;i++){const a=i/n*TAU+q,c=cos(a),d=sin(a),X=R*s;k.rope([[c*.06*s,y+h*s,d*.06*s],[c*X*.45,y+(h-.12)*s,d*X*.45],[c*X*.9,y+(h-.06)*s,d*X*.9],[c*X,y+(h+.06)*s,d*X]],.017*s,G,{seg:12});
      k.lathe([[0,0],[.055,0],[.075,.03],[.03,.04],[0,.04]].map(([u,v])=>[u*s,v*s]),G,c*X,y+(h+.06)*s,d*X,{n:12});k.cyl(.021*s,.021*s,.13*s,'#fff6e0',c*X,y+(h+.16)*s,d*X,{n:10});lit.push(k.ball(.034*s,bulb,c*X,y+(h+.26)*s,d*X,{n:10,s:[.8,1.45,.8],live:true}));
      const b=(i+1)/n*TAU+q;k.rope([[c*X,y+(h+.04)*s,d*X],[cos((a+b)/2)*X*.8,y+(h-.13)*s,sin((a+b)/2)*X*.8],[cos(b)*X,y+(h+.04)*s,sin(b)*X]],.009*s,shine('#dff4ff',.75),{seg:10});k.put(new THREE.OctahedronGeometry(.035*s,0),shine('#dff4ff',.95),c*X,y+(h-.04)*s,d*X,{s:[.7,1.5,.7]})}}
  return{anchor:[0,y+.38*s,0],radius:.72*s,top:null,state:p.state||'on',lit,light:p.dark?null:{color:'#ffd890',power:p.power??5,range:p.range||6,halo:1.7*s,off:[0,.05,0]}}}
// Robed figure in carved wood: no real saint and no likeness, only a silhouette with a halo.
export function saint(k,x,y,z,s,c='#b9824a',robe='#3f6f9a'){k.lathe([[0,0],[.2,0],[.19,.1],[.13,.5],[.15,.66],[.1,.76],[.04,.8],[0,.8]].map(([a,b])=>[a*s,b*s]),robe,x,y,z,{n:16,s:[1,1,.75]});k.ball(.085*s,c,x,y+.88*s,z,{n:14});k.ring(.15*s,.013*s,sheen(GOLD),x,y+.9*s,z-.03*s,{n:26,m:5});for(const q of[-1,1])k.rope([[x+q*.13*s,y+.62*s,z],[x+q*.15*s,y+.46*s,z+.09*s],[x+q*.02*s,y+.5*s,z+.16*s]],.032*s,robe,{seg:8})}
// The gilded retablo, H metres high from y0. Three storeys of niches between turned columns.
export function retablo(k,x,y0,z,o={}){
  const g=k.group(x,y0,z,o.ry||0),w=o.w||4.6,G=sheen(GOLD),G2=tex('paint','#d9a032'),RD='#8f2f2c',GR='#2f6a5c';
  k.into(g,()=>{k.box(w+.4,.5,.9,tex('marble','#e9dcc4'),0,.25,.1);k.box(w,7.2,.25,G2,0,3.8,-.2);
    const niche=(X,Y,W0,Hh,robe)=>{const sh=[];for(let i=0;i<=12;i++){const a=PI*i/12;sh.push([cos(a)*W0/2,Hh-W0/2+sin(a)*W0/2])}sh.push([-W0/2,0],[W0/2,0]);k.cut(sh,.03,RD,X,Y,-.055);k.ring(W0/2,.045,G,X,Y+Hh-W0/2,0,{arc:PI,n:22,m:7});for(const q of[-1,1])k.bar([X+q*W0/2,Y,0],[X+q*W0/2,Y+Hh-W0/2,0],.045,G);k.box(W0+.2,.08,.26,G,X,Y-.03,.05);saint(k,X,Y+.03,.06,(Hh-.25)/1.02,'#b9824a',robe)};
    [[.75,2.05],[3.05,2.0],[5.3,1.45]].forEach(([Y,h],r)=>{const S=r<2?w:w*.62,cols=r<2?[-.5,-.19,.19,.5]:[-.5,.5];for(const q of cols){const X=q*S;k.lathe([[0,0],[.12,0],[.12,.08],[.075,.12],[.1,h*.3],[.07,h*.55],[.09,h*.82],[.07,h*.88],[.14,h*.95],[.14,h],[0,h]],G,X,Y,.12,{n:16});for(let i=0;i<9;i++){const a=i*1.1;k.ball(.028,i%3?G:'#4f8a5a',X+cos(a)*.1,Y+.25+i*(h-.5)/9,.12+Math.abs(sin(a))*.1,{n:7})}}
      k.box(S+.4,.12,.42,G,0,Y+h+.07,.08);k.box(S+.24,.07,.34,RD,0,Y+h-.02,.06);for(let i=0;i<Math.round(S/.24);i++)k.ball(.045,G,-S/2+.12+i*.24,Y+h-.02,.24,{n:8});
      if(r<2){niche(0,Y+.12,1.15,h-.25,r?'#7a2f52':'#3f6f9a');for(const q of[-1,1])niche(q*S*.345,Y+.12,.86,h-.45,q<0?GR:'#9a5a2c')}else niche(0,Y+.1,1.05,h-.2,'#e9dcc4')});
    k.ring(.42,.06,G,0,7.25,0,{n:30});for(let i=0;i<16;i++){const a=i/16*TAU;k.cone(.05,.42,G,cos(a)*.7,7.25+sin(a)*.7,0,{rz:a-PI/2,n:6})}k.ball(.26,shine('#ffe08a',1.1),0,7.25,.02,{n:18,s:[1,1,.4]});for(const q of[-1,1])k.cut([[0,0],[.7,0],[.62,.5],[.35,.62],[.28,1.0],[0,1.35]],.14,G,q*w*.31,5.32,-.02,{ry:q<0?PI:0,bevel:.02})});return g}
export default{
  abaniko:{doc:'red folding fan (abaniko) with white flowers; state on = shut, state open = open; act open / close snaps it; act tilt turns it (amount in radians, minus = clockwise); p.aim = where it points in degrees from up, clockwise (0 up, 150 down); p.color. Hold it in a hand: at "who.R"',build:abaniko},
  chandelier:{doc:'gilded chandelier with crystal drops on a chain; hangs from its own origin (put it at ceiling height); p.len = metres down to the lowest ornament, p.size; acts swing, on, off, flicker',build:chandelier},
};
