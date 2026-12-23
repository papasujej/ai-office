// Procedural hand-painted textures: brush blotches, wavering ink contour lines, worn edges. No image files.
import * as THREE from 'three';
import {rng,rgba,dark,light,mix,lerp} from './util.js';
const cache=new Map(),INK='#2a1420';
function board(size,seed,draw){
 const c=document.createElement('canvas');c.width=c.height=size;const g=c.getContext('2d');
 g.lineCap='round';g.lineJoin='round';draw(g,size,rng(seed));return c}
// Draw at wrapped offsets so the tile repeats without a seam.
function wrap(g,s,fn){for(const x of[-s,0,s])for(const y of[-s,0,s]){g.save();g.translate(x,y);fn();g.restore()}}
function blotch(g,s,r,cols,n,big,flat=1){for(let i=0;i<n;i++){const x=r()*s,y=r()*s,w=big*(.35+r()*.8),h=w*flat*(.5+r()*.6),c=cols[Math.floor(r()*cols.length)],a=r()*3,al=.05+r()*.11;
 wrap(g,s,()=>{g.fillStyle=rgba(c,al);g.beginPath();g.ellipse(x,y,w,h,flat<1?0:a,0,7);g.fill()})}}
function waver(g,s,r,y,amp,width,col,alpha=1,x0=0,x1=s,dash=0){
 // integer harmonics keep horizontal lines seamless
 const p=r()*6.3,q=r()*6.3,a=1+Math.floor(r()*2),b=3+Math.floor(r()*3);g.strokeStyle=rgba(col,alpha);
 let on=true;g.beginPath();
 for(let x=x0;x<=x1;x+=8){const t=x/s*6.2832,yy=y+Math.sin(t*a+p)*amp+Math.sin(t*b+q)*amp*.45;
  if(dash&&r()<dash){on=!on;if(on)g.moveTo(x,yy);continue}
  g.lineWidth=width;on&&(x===x0?g.moveTo(x,yy):g.lineTo(x,yy))}
 g.stroke()}
const K={
 planks(g,s,r,c,o){const n=o.n||5,h=s/n;
  for(let i=0;i<n;i++){const b=mix(c,r()<.5?dark(c,.16):light(c,.16),r());g.fillStyle=b;g.fillRect(0,i*h,s,h+1);
   const gr=g.createLinearGradient(0,i*h,0,i*h+h);gr.addColorStop(0,rgba(light(b,.5),.24));gr.addColorStop(.3,rgba(b,0));gr.addColorStop(1,rgba(dark(b,.7),.26));g.fillStyle=gr;g.fillRect(0,i*h,s,h);
   for(let k=0;k<4;k++)waver(g,s,r,i*h+h*(.18+.2*k),2.4,1.6+r()*1.5,dark(c,.55),.2+r()*.24,0,s,.05);
   for(let k=0;k<2;k++)waver(g,s,r,i*h+h*r(),2,3+r()*4,light(c,.5),.12,0,s,.06)}
  for(let i=0;i<n;i++){waver(g,s,r,i*h+1,.8,o.line||5,INK,.86);waver(g,s,r,i*h+7,.8,2.5,light(c,.6),.22)
   if(o.joints!==0){const x=(.15+r()*.7)*s;g.strokeStyle=rgba(INK,.8);g.lineWidth=4;g.beginPath();g.moveTo(x,i*h);g.lineTo(x+2,i*h+h);g.stroke();
    for(const d of[-13,13])for(const q of[.24,.76]){g.fillStyle=rgba(INK,.7);g.beginPath();g.arc(x+d,i*h+h*q,3.2,0,7);g.fill()}}}},
 plaster(g,s,r,c){g.fillStyle=c;g.fillRect(0,0,s,s);blotch(g,s,r,[light(c,.4),dark(c,.3),mix(c,'#c98a5a',.25)],80,s*.16);
  for(let i=0;i<9;i++)waver(g,s,r,r()*s,9,1.6,dark(c,.5),.16,0,s,.16)},
 grass(g,s,r,c){g.fillStyle=c;g.fillRect(0,0,s,s);blotch(g,s,r,[light(c,.3),dark(c,.45),mix(c,'#3d8f8a',.35)],70,s*.13,.6);
  for(let i=0;i<620;i++){const x=r()*s,y=r()*s,h=12+r()*22,l=(r()-.5)*14,cc=r()<.45?light(c,.35):dark(c,.42),a=.25+r()*.4,w=1.8+r()*2.6;wrap(g,s,()=>{g.strokeStyle=rgba(cc,a);g.lineWidth=w;g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x+l*.3,y-h*.6,x+l,y-h);g.stroke()})}
  for(let i=0;i<46;i++){const x=r()*s,y=r()*s;wrap(g,s,()=>{g.strokeStyle=rgba(INK,.5);g.lineWidth=2.2;for(const d of[-6,0,6]){g.beginPath();g.moveTo(x+d*.4,y);g.quadraticCurveTo(x+d*.6,y-9,x+d*1.5,y-17);g.stroke()}})}},
 dirt(g,s,r,c){g.fillStyle=c;g.fillRect(0,0,s,s);blotch(g,s,r,[light(c,.35),dark(c,.4),mix(c,'#8a4a6a',.3)],90,s*.14,.55);
  for(let i=0;i<70;i++){const x=r()*s,y=r()*s,w=4+r()*13,cc=r()<.5?light(c,.4):dark(c,.25);wrap(g,s,()=>{g.beginPath();g.ellipse(x,y,w,w*.66,r()*.01,0,7);g.fillStyle=rgba(cc,.85);g.fill();g.strokeStyle=rgba(INK,.6);g.lineWidth=2;g.stroke()})}
  for(let i=0;i<10;i++)waver(g,s,r,r()*s,8,2,dark(c,.6),.3,0,s,.14)},
 strata(g,s,r,c){g.fillStyle=c;g.fillRect(0,0,s,s);let y=0;while(y<s){const h=16+r()*46,b=mix(c,[dark(c,.42),light(c,.42),mix(c,'#ffb057',.5),mix(c,'#7a2458',.5)][Math.floor(r()*4)],.35+r()*.5);g.fillStyle=b;g.fillRect(0,y,s,h);y+=h}
  y=0;while(y<s){waver(g,s,r,y,7,1.5+r()*4,INK,.3+r()*.5,0,s,.03);if(r()<.4)waver(g,s,r,y+7,7,4,light(c,.6),.25,0,s,.05);y+=9+r()*26}},
 brick(g,s,r,c){const rows=8,h=s/rows,w=s/4;g.fillStyle=dark(c,.45);g.fillRect(0,0,s,s);
  for(let i=0;i<rows;i++)for(let k=-1;k<5;k++){const x=k*w+(i%2)*w/2,b=mix(c,r()<.5?dark(c,.3):light(c,.3),r());wrap(g,s,()=>{g.fillStyle=b;g.beginPath();g.roundRect(x+4,i*h+4,w-8,h-8,6);g.fill();g.strokeStyle=rgba(INK,.75);g.lineWidth=2.6;g.stroke()});}
  blotch(g,s,r,[light(c,.4),dark(c,.5)],30,s*.15)},
 shingle(g,s,r,c){const rows=8,h=s/rows,w=s/6;g.fillStyle=dark(c,.3);g.fillRect(0,0,s,s);
  for(let i=rows-1;i>=0;i--)for(let k=-1;k<7;k++){const x=k*w+(i%2)*w/2,b=mix(c,r()<.5?dark(c,.35):light(c,.22),r());wrap(g,s,()=>{g.fillStyle=b;g.beginPath();g.roundRect(x+2,i*h,w-4,h+8,[0,0,14,14]);g.fill();g.strokeStyle=rgba(INK,.8);g.lineWidth=3;g.stroke()})}},
 metal(g,s,r,c){const gr=g.createLinearGradient(0,0,s,s);gr.addColorStop(0,light(c,.32));gr.addColorStop(.45,c);gr.addColorStop(1,dark(c,.35));g.fillStyle=gr;g.fillRect(0,0,s,s);blotch(g,s,r,[light(c,.5),dark(c,.4)],26,s*.14);
  for(let i=0;i<12;i++){const x=r()*s,y=r()*s,l=20+r()*70;g.strokeStyle=rgba(r()<.5?light(c,.7):dark(c,.6),.35);g.lineWidth=2;g.beginPath();g.moveTo(x,y);g.lineTo(x+l,y-l*.5);g.stroke()}},
 paint(g,s,r,c){g.fillStyle=c;g.fillRect(0,0,s,s);blotch(g,s,r,[light(c,.35),dark(c,.3)],34,s*.2);
  for(let i=0;i<14;i++)waver(g,s,r,r()*s,5,5+r()*8,r()<.5?light(c,.4):dark(c,.35),.1,0,s,.09)},
 leaves(g,s,r,c){g.fillStyle=dark(c,.4);g.fillRect(0,0,s,s);for(let i=0;i<150;i++){const x=r()*s,y=r()*s,w=16+r()*26,b=mix(c,i<60?dark(c,.45):light(c,.35),r());wrap(g,s,()=>{g.fillStyle=b;g.beginPath();g.arc(x,y,w,0,7);g.fill();g.strokeStyle=rgba(INK,.55);g.lineWidth=2.6;g.beginPath();g.arc(x,y,w,3.5,5.9);g.stroke()})}},
 water(g,s,r,c){g.fillStyle=c;g.fillRect(0,0,s,s);blotch(g,s,r,[light(c,.35),dark(c,.4)],50,s*.18,.3);for(let i=0;i<34;i++)waver(g,s,r,r()*s,7,2+r()*5,r()<.55?light(c,.65):dark(c,.55),.3,0,s,.13)},
 // Whole-planet map for a sphere: painted sea, inked continents, pale caps.
 earth(g,s,r,c){K.water(g,s,r,c);for(const[x,y,w,h]of[[.16,.36,.1,.13],[.24,.62,.055,.14],[.5,.4,.08,.15],[.56,.3,.13,.08],[.72,.36,.13,.12],[.83,.66,.07,.055],[.4,.25,.04,.03]]){const n=22,p=r()*9;g.beginPath();for(let i=0;i<=n;i++){const a=i/n*6.2832,k=1+.2*Math.sin(a*3+p)+.12*Math.sin(a*5+p*2)+.06*Math.sin(a*9);g[i?'lineTo':'moveTo']((x+Math.cos(a)*w*k)*s,(y+Math.sin(a)*h*k)*s)}g.closePath();g.fillStyle='#5fa35c';g.fill();g.save();g.clip();blotch(g,s,r,['#8fc26a','#3f7d53','#d8c07a'],26,s*.07);g.restore();g.strokeStyle=rgba(INK,.85);g.lineWidth=7;g.stroke()}
  g.fillStyle='#f4f1e6';for(const y of[0,s*.94])g.fillRect(0,y,s,s*.06)},
 tiles(g,s,r,c,o){const n=o.n||4,h=s/n;for(let i=0;i<n;i++)for(let k=0;k<n;k++){g.fillStyle=mix((i+k)%2?c:(o.alt||light(c,.3)),dark(c,.4),r()*.16);g.fillRect(k*h,i*h,h,h)}
  blotch(g,s,r,[light(c,.4),dark(c,.4)],24,s*.16);for(let i=0;i<n;i++){waver(g,s,r,i*h,.8,4,INK,.6);g.save();g.translate(s,0);g.rotate(Math.PI/2);waver(g,s,r,i*h,.8,4,INK,.6);g.restore()}},
 stripes(g,s,r,c,o){const n=o.n||8,w=s/n;for(let i=0;i<n;i++){g.fillStyle=i%2?c:(o.alt||light(c,.3));g.fillRect(i*w,0,w+1,s)}blotch(g,s,r,[light(c,.3),dark(c,.3)],30,s*.15);for(let i=0;i<n;i++){g.strokeStyle=rgba(INK,.22);g.lineWidth=2;g.beginPath();g.moveTo(i*w,0);g.lineTo(i*w,s);g.stroke()}}};
export function texture(kind,color,opt={}){
 const key=JSON.stringify([kind,color,opt]);
 if(!cache.has(key)){const c=board(opt.size||1024,key,(g,s,r)=>(K[kind]||K.paint)(g,s,r,color,opt)),t=new THREE.CanvasTexture(c);
  t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;if(opt.turn){t.center.set(.5,.5);t.rotation=Math.PI/2}
  cache.set(key,new THREE.MeshLambertMaterial({map:t,side:opt.both?THREE.DoubleSide:THREE.FrontSide}))}
 return cache.get(key)}
export function flat(color,o={}){const key='flat'+JSON.stringify([color,o]);if(!cache.has(key))cache.set(key,new THREE.MeshLambertMaterial({color,...o}));return cache.get(key)}
export function sign(text,bg='#f3e3bd',ink='#3a1a1e',w=1024,h=512){
 const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d'),r=rng(text+bg);g.fillStyle=bg;g.fillRect(0,0,w,h);blotch(g,w,r,[light(bg,.5),dark(bg,.3)],30,w*.13);
 g.strokeStyle=ink;g.lineWidth=h*.025;g.strokeRect(h*.06,h*.06,w-h*.12,h-h*.12);
 const words=String(text).toUpperCase().split(/\s+/).filter(Boolean),lines=[];const per=Math.max(1,Math.ceil(words.length/Math.min(3,Math.ceil(words.join(' ').length/13))));for(let i=0;i<words.length;i+=per)lines.push(words.slice(i,i+per).join(' '));
 let f=h*.62/Math.max(1,lines.length*.9);g.font=`900 ${f}px "Superclarendon","Rockwell","Georgia"`;const m=Math.max(1,...lines.map(l=>g.measureText(l).width));f*=Math.min(1,w*.82/m);
 g.font=`900 ${f}px "Superclarendon","Rockwell","Georgia"`;g.textAlign='center';g.textBaseline='middle';g.fillStyle=ink;lines.forEach((l,i)=>g.fillText(l,w/2,h/2+(i-(lines.length-1)/2)*f*1.06));
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return new THREE.MeshLambertMaterial({map:t})}
export function sky(o){
 const c=document.createElement('canvas');c.width=2048;c.height=1024;const g=c.getContext('2d'),r=rng(JSON.stringify(o));
 const gr=g.createLinearGradient(0,0,0,1024);gr.addColorStop(0,o.top);gr.addColorStop(.36,mix(o.top,o.low,.45));gr.addColorStop(.53,o.low);gr.addColorStop(1,o.low);g.fillStyle=gr;g.fillRect(0,0,2048,1024);
 for(let i=0;i<150;i++){const y=r()*560,x=r()*2048,w=120+r()*300,cc=r()<.5?light(o.top,.14):dark(o.top,.16);for(const d of[-2048,0,2048]){g.fillStyle=rgba(cc,.055);g.beginPath();g.ellipse(x+d,y,w,w*.17,(r()-.5)*.02,0,7);g.fill()}}
 if(o.stars)for(let i=0;i<700*o.stars;i++){const x=r()*2048,y=r()*r()*530,q=.5+r()*1.5;g.fillStyle=rgba('#fff4cf',.35+r()*.6);g.beginPath();g.arc(x,y,q,0,7);g.fill();if(r()<.06){g.strokeStyle=rgba('#fff4cf',.6);g.lineWidth=1.4;g.beginPath();g.moveTo(x-7,y);g.lineTo(x+7,y);g.moveTo(x,y-7);g.lineTo(x,y+7);g.stroke()}}
 if(o.cloud)for(let i=0;i<(o.clouds||16);i++){const x=r()*2048,y=190+r()*280,w=50+r()*120,n=8+Math.floor(r()*8),pts=[];for(let k=0;k<n;k++)pts.push([(k/n-.5)*2*w,(r()-.75)*w*.2,w*(.1+r()*.16)]);
  for(const d of[-2048,0,2048]){for(const[px,py,q]of pts){g.fillStyle=rgba(dark(o.cloud,.18),.5);g.beginPath();g.ellipse(x+d+px,y+py+q*.3,q*1.5,q*.7,0,0,7);g.fill()}for(const[px,py,q]of pts){g.fillStyle=rgba(o.cloud,.62);g.beginPath();g.ellipse(x+d+px,y+py,q*1.45,q*.62,0,0,7);g.fill()}}}
 const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t}
