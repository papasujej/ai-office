import {back,clamp,slab,smooth} from './util.js';
const FONT=slab('"Superclarendon","Rockwell","Georgia",serif'),INK='#1d0d10';
export function fat(g,text,x,y,size,{fill='#fffdf6',max=1e9,align='center',shadow=true}={}){
 g.font=`900 ${size}px ${FONT}`;let w=g.measureText(text).width;if(w>max){size*=max/w;g.font=`900 ${size}px ${FONT}`;w=max}
 g.textAlign=align;g.textBaseline='alphabetic';g.lineJoin='round';if(shadow){g.strokeStyle='rgba(20,6,14,.45)';g.lineWidth=size*.3;g.strokeText(text,x+size*.03,y+size*.07)}
 g.strokeStyle=INK;g.lineWidth=size*.25;g.strokeText(text,x,y);g.fillStyle=fill;g.fillText(text,x,y);return size}
// One pop-in caption at a time, lower-middle, inside the Shorts safe area.
export function caption(g,w,h,cues,t,oy=0){const c=cues.find(c=>t>=c.start&&t<c.end);if(!c)return null;const e=t-c.start,k=e<.13?.72+.28*back(e/.13):1,s=Math.min(w,h)*.088;
 g.save();g.translate(w*.5,h*(h>w?.715:.8)-oy);g.scale(k,k);fat(g,c.text,0,s*.33,s,{max:w*.76});g.restore();return c}
export function label(g,w,h,text,x,y,k,e){const s=Math.min(w,h)*.058,f=back(k),lw=w*.8;g.save();g.font=`900 ${s}px ${FONT}`;
 const tw=Math.min(lw,g.measureText(text).width),lx=clamp(x+(x>w*.5?-1:1)*w*.16,tw/2+w*.08,w*.86-tw/2),ly=clamp(y-h*.13,h*.13,h*.6);
 g.globalAlpha=smooth(k*2);g.strokeStyle=INK;g.lineCap='round';const ax=lx+(x-lx)*.18,ay=ly+s*.55,bx=x,by=y-s*.35,mx=(ax+bx)/2+(by-ay)*.18,my=(ay+by)/2,line=()=>{g.beginPath();g.moveTo(ax,ay);g.quadraticCurveTo(mx,my,ax+(bx-ax)*f,ay+(by-ay)*f);const a=Math.atan2(by-my,bx-mx);for(const q of[-.5,.5]){g.moveTo(bx-Math.cos(a+q)*s*.42,by-Math.sin(a+q)*s*.42);g.lineTo(bx,by)}g.stroke()};
 g.lineWidth=s*.34;line();g.strokeStyle='#ffcf3f';g.lineWidth=s*.15;line();g.translate(lx,ly);g.scale(f,f);g.rotate(-.03);fat(g,text,0,s*.33,s,{max:lw,fill:'#ffe07a'});g.restore()}
export function cover(g,w,h,o){const words=String(o.text||'').toUpperCase().split(/\s+/).filter(Boolean),n=Math.min(4,words.length,Math.max(1,Math.round(words.join(' ').length/9)));let lines=[words.join(' ')],best=1e9;const split=(i,k,rows)=>{if(k===1){const q=[...rows,words.slice(i).join(' ')],m=Math.max(...q.map(x=>x.length))*10-Math.min(...q.map(x=>x.length));if(m<best){best=m;lines=q}return}for(let j=i+1;j<=words.length-k+1;j++)split(j,k-1,[...rows,words.slice(i,j).join(' ')])};split(0,n,[]);
 const top=o.place!=='bottom',gr=g.createLinearGradient(0,top?0:h,0,top?h*.42:h*.55);gr.addColorStop(0,'rgba(18,8,24,.72)');gr.addColorStop(1,'rgba(18,8,24,0)');g.fillStyle=gr;g.fillRect(0,0,w,h);
 const s=Math.min(w*.17,h*.264/lines.length),z=lines.map(l=>{g.font=`900 ${s}px ${FONT}`;return s*Math.min(1,w*.84/g.measureText(l).width)}),step=z.map((q,k)=>k?q*.74+(q+z[k-1])*.16:0),tall=z[0]*.74+step.reduce((a,b)=>a+b,0);
 let y=(top?h*.135:h*.85-tall)+z[0]*.74;g.save();lines.forEach((l,k)=>{y+=step[k];fat(g,l,w*.5,y,z[k],{max:w*.84,fill:k===lines.length-1?'#ffd23f':'#fffdf6'})});g.restore()}
