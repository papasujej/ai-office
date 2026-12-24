// ToonRig: flat, ink-outlined 2D comic figures drawn as vectors every frame, then placed as cards inside the painted 3D set.
import {clamp,lerp,smooth,back,rgba,dark,light,mix,noise,hash,WIN,slab} from './util.js';
import {drawItem,HANGS} from './items.js';
export const INK='#26130f';const FONT=slab('"Superclarendon","Rockwell"');
export const REGION={x0:-1.35,x1:1.35,y0:-.16,y1:1.86};
export const DIMS={
 human:{leg:.36,bw:.35,bh:.39,hw:.52,hh:.5,arm:.46},
 robot:{leg:.17,bw:.42,bh:.35,hw:.62,hh:.47,arm:.48},
 animal:{leg:.21,bw:.38,bh:.36,hw:.58,hh:.49,arm:.42},
 bug:{leg:0,bw:.3,bh:.4,hw:.4,hh:.36,arm:.2}};
//            open lid cheek browY tilt brow curve width gape teeth arc pupil
const F={
 neutral:   [1,  .1, 0,   0,   0,   .6, .18, .1, 0,  0, 0, 1],
 happy:     [1,  0,  .28, .02, 0,   .5, .75, .15,.12,1, 0, 1.05],
 joy:       [1,  0,  0,   .05, 0,   .8, 1,   .2, .55,1, 1, 1],
 calm:      [1,  .3, .1,  0,   0,   .3, .45, .11,0,  0, 0, 1],
 curious:   [1.12,0, 0,   .06, -.12,1,  .1,  .06,.1, 0, 0, 1.1],
 surprised: [1.32,0, 0,   .1,  0,   1,  0,   .08,.62,0, 0, .72],
 worried:   [1.08,0, 0,   .05, .38, 1,  -.5, .12,.04,1, 0, .82],
 sad:       [.95,.28,0,   .02, .42, 1,  -.7, .11,0,  0, 0, 1],
 angry:     [.95,.3, .15, -.05,-.5, 1.2,-.55,.14,.1, 1, 0, .9],
 determined:[.92,.26,.2,  -.04,-.36,1.15,-.12,.11,0, 0, 0, 1],
 smug:      [.95,.42,.1,  .02, -.1, 1,  .5,  .12,0,  0, 0, 1],
 deadpan:   [.95,.46,0,   0,   0,   .9, 0,   .12,0,  0, 0, .95],
 tired:     [.9, .58,.12, 0,   .2,  .8, -.22,.1, 0,  0, 0, .95],
 asleep:    [.05,1,  0,   0,   .1,  .5, .1,  .07,.12,0, 0, 1],
 wonder:    [1.24,0, .06, .09, .1,  .9, .55, .1, .3, 0, 0, 1.3],
 love:      [1.15,0, .25, .06, .14, .7, .85, .13,.12,0, 0, 1.35]};
export const FACES=Object.keys(F);
export const faceOf=n=>(F[n]||F.neutral).slice();
export const mixFace=(a,b,k)=>a.map((v,i)=>lerp(v,b[i],k));
const DEF={species:'human',head:'#fbf0dc',body:'#3f9c96',accent:'#ee8b3a',limb:'#3a211c',legs:'',hair:'none',hairColor:'#4a2a1c',hat:'none',hatColor:'#33557d',outfit:'shirt',extra:'none',ears:'cat',eyes:'dot'};
export function rest(def){const d=DIMS[def.species];return{turn:.2,view:'front',lean:0,squash:1,tilt:0,hy:0,gx:0,gy:0,face:faceOf('neutral'),mouth:0,blink:0,wing:0,glow:0,sit:0,
 hl:[-(d.bw/2+.1),d.leg+.1],hr:[d.bw/2+.1,d.leg+.1],fl:[-d.bw*.24,0],fr:[d.bw*.24,0],item:null,itemHand:'r',itemAngle:0,gag:null,gk:0,ge:0,rim:{side:-1,k:0,color:'#ffd08a'}}}
const P=fn=>{const p=new Path2D();fn(p);return p};
const blob=(x,y,w,h,r)=>P(p=>p.roundRect(x-w/2,y-h/2,w,h,r));
const oval=(x,y,w,h=w,a=0)=>P(p=>p.ellipse(x,y,w,h,a,0,7));
export class Rig{
 constructor(def){this.d={...DEF,...def};this.dim=DIMS[this.d.species];}
 line(g,p,w=.02,c=INK){g.strokeStyle=c;g.lineWidth=w;g.stroke(p)}
 solid(g,p,fill,s,o={}){
  g.fillStyle=fill;g.fill(p);g.save();g.clip(p);
  const big=new Path2D();big.rect(-4,-4,8,8);const m=new DOMMatrix().translate(s.rim.side*(o.sh??.05),o.sv??.045);big.addPath(p,m);
  g.fillStyle=rgba('#3a1446',o.shade??.2);g.fill(big,'evenodd');
  if(s.rim.k>.02){const rp=new Path2D();rp.rect(-4,-4,8,8);rp.addPath(p,new DOMMatrix().translate(-s.rim.side*.026,-.012));g.fillStyle=rgba(s.rim.color,clamp(s.rim.k)*.85);g.fill(rp,'evenodd')}
  o.inside&&o.inside();g.restore();if(o.line!==0)this.line(g,p,o.line||.026)}
 limb(g,a,b,len,bend,w,core,out=0){
  const dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy)||.001,slack=Math.sqrt(Math.max(0,len*len-d*d))*.62,nx=-dy/d*bend,ny=dx/d*bend;
  const p=P(p=>{p.moveTo(...a);out?p.bezierCurveTo(a[0]+out*1.15,a[1]+(b[1]-a[1])*.18,b[0]*.55+a[0]*.45+out*1.1,a[1]+(b[1]-a[1])*.86,...b):p.quadraticCurveTo((a[0]+b[0])/2+nx*slack,(a[1]+b[1])/2+ny*slack,...b)});
  const thin=clamp(len/d,.62,1);this.line(g,p,(w+.03)*thin,INK);this.line(g,p,w*thin,core);
  if(this.d.species==='robot'){g.setLineDash([.012,.034]);this.line(g,p,w*thin*.94,rgba(INK,.42));g.setLineDash([])}
  if(out)return Math.PI/2-out*.6;const ex=b[0]-((a[0]+b[0])/2+nx*slack),ey=b[1]-((a[1]+b[1])/2+ny*slack);return Math.atan2(ey,ex)}
 hand(g,p,a,s){const c=this.d.species==='robot'?this.d.accent:this.d.head;g.save();g.translate(...p);g.rotate(a);
  if(this.d.species==='robot'){this.solid(g,oval(0,0,.043),c,s,{line:.02,shade:.12});
   for(const q of[-1,1]){const f=P(k=>{k.moveTo(.02,q*.02);k.quadraticCurveTo(.075,q*.062,.108,q*.018)});this.line(g,f,.048,INK);this.line(g,f,.024,c)}}
  else{this.solid(g,oval(.012,0,.046,.04),c,s,{line:.019,shade:.1});const th=P(k=>{k.moveTo(.005,.03);k.lineTo(.03,.058)});this.line(g,th,.034,INK);this.line(g,th,.014,c)}
  g.restore()}
 foot(g,p,s,dir){const c=this.d.species==='robot'?this.d.accent:dark(this.d.accent,.45),q=dir<0?-1:1,m=.45+.55*Math.abs(dir),x=p[0],y=p[1];
  this.solid(g,P(k=>{k.moveTo(x-q*.05,y);k.lineTo(x-q*.046,y+.05);k.quadraticCurveTo(x+q*.02*m,y+.088,x+q*.1*m,y+.034);k.quadraticCurveTo(x+q*.115*m,y,x+q*.08*m,y);k.closePath()}),c,s,{line:.02,shade:.12})}
 eye(g,x,y,r,s,side){
  const f=s.face,open=clamp(f[0]*(1-s.blink),.03,1.4),rob=this.d.species!=='human'||this.d.eyes==='round',R=r*(rob?1:.62);
  if(f[10]>.5&&s.blink<.5){this.line(g,P(p=>{p.moveTo(x-R*.85,y-R*.15);p.quadraticCurveTo(x,y+R*1.05,x+R*.85,y-R*.15)}),.024);return}
  if(open<.16){this.line(g,P(p=>{p.moveTo(x-R*.85,y);p.quadraticCurveTo(x,y-R*.34,x+R*.85,y)}),.022);return}
  const gx=clamp(s.gx,-1,1),gy=clamp(s.gy,-1,1);
  if(rob){
   const w=R*.92,h=R*Math.min(1.25,open),e=oval(x,y,w,h);g.fillStyle='#fffaf0';g.fill(e);g.save();g.clip(e);
   const px=x+gx*w*.44,py=y+gy*h*.42,pr=R*.46*f[11];g.fillStyle=INK;g.beginPath();g.ellipse(px,py,pr,pr*1.12,0,0,7);g.fill();
   g.fillStyle='#fff';g.beginPath();g.arc(px-pr*.32,py+pr*.4,pr*.34,0,7);g.fill();
   const lid=f[1],ch=f[2],lc=this.lid||dark(this.d.head,.14);
   if(lid>.01){const yy=y+h-lid*h*2,tl=f[4]*side*.35*w;g.fillStyle=lc;g.beginPath();g.moveTo(x-w*1.2,yy+tl);g.lineTo(x+w*1.2,yy-tl);g.lineTo(x+w*1.3,y+h*1.3);g.lineTo(x-w*1.3,y+h*1.3);g.fill();this.line(g,P(p=>{p.moveTo(x-w*1.2,yy+tl);p.lineTo(x+w*1.2,yy-tl)}),.015)}
   if(ch>.01){g.fillStyle=lc;g.beginPath();g.ellipse(x,y-h*(1.62-ch*1.3),w*1.25,h*.72,0,0,7);g.fill();this.line(g,oval(x,y-h*(1.62-ch*1.3),w*1.25,h*.72),.012)}
   g.restore();this.line(g,e,.02)}
  else{const px=x+gx*R*.42,py=y+gy*R*.36,h=R*.86*Math.min(1.3,open);g.save();const lid=f[1];
   if(lid>.12){g.beginPath();g.rect(x-1,y-2,2,2+h-lid*h*1.7);g.clip()}g.fillStyle=INK;g.beginPath();g.ellipse(px,py,R*.56*Math.sqrt(f[11]),h,0,0,7);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(px-R*.15,py+h*.36,R*.17,0,7);g.fill();g.restore();
   if(lid>.12){const yy=y+h-lid*h*1.7;this.line(g,P(p=>{p.moveTo(x-R*.95,yy);p.lineTo(x+R*.95,yy)}),.017)}}
 }
 mouth(g,x,y,s,scale=1){
  const f=s.face,gape=Math.max(f[8],s.mouth*.72),w=f[7]*scale*(1-.18*s.mouth),c=f[6]*.075*scale;
  if(gape<.07){this.line(g,P(p=>{p.moveTo(x-w,y+c*.5);p.quadraticCurveTo(x,y-c*1.5,x+w,y+c*.5)}),.021);return}
  const h=gape*.15*scale,m=P(p=>{p.moveTo(x-w,y+c*.6);p.quadraticCurveTo(x,y+c*.1+h*.35*(f[6]<.2?1.6:.2),x+w,y+c*.6);p.quadraticCurveTo(x+w*.8,y-h*1.5-c*.6,x,y-h*1.55-c*.6);p.quadraticCurveTo(x-w*.8,y-h*1.5-c*.6,x-w,y+c*.6)});
  g.fillStyle='#5a1420';g.fill(m);g.save();g.clip(m);if(f[9]>.5){g.fillStyle='#fffaf0';g.fillRect(x-w,y+c*.2-h*.28,w*2,h)}g.fillStyle='#e2656a';g.beginPath();g.ellipse(x,y-h*1.65-c*.5,w*.6,h*.66,0,0,7);g.fill();g.restore();this.line(g,m,.019)}
 brow(g,x,y,w,s,side){const f=s.face,rob=this.d.species==='robot';if(f[5]<.2||f[10]>.5&&rob)return;const t=-f[4]*side*w*1.5,yy=rob?Math.min(y+f[3]*.42,this.dim.hh*.262):y+f[3]*1.1;this.line(g,P(p=>{p.moveTo(x-w,yy+t*-.5);p.quadraticCurveTo(x,yy+.012,x+w,yy+t*.5)}),.02*Math.min(1.35,f[5]+.25),this.d.species==='robot'?INK:dark(this.d.hairColor,.35))}
 hat(g,w,h,s){const c=this.d.hatColor,t=h/2;switch(this.d.hat){
  case'cap':this.solid(g,P(p=>{p.moveTo(-w*.47,t*.36);p.quadraticCurveTo(-w*.44,t*1.42,.02,t*1.4);p.quadraticCurveTo(w*.46,t*1.38,w*.47,t*.42);p.closePath()}),c,s);this.solid(g,P(p=>{const q=s.turn<0?-1:1;p.moveTo(q*w*.05,t*.5);p.quadraticCurveTo(q*w*.75,t*.62,q*w*.82,t*.34);p.quadraticCurveTo(q*w*.4,t*.28,q*w*.05,t*.36);p.closePath()}),dark(c,.25),s);break;
  case'beanie':this.solid(g,P(p=>{p.moveTo(-w*.5,t*.4);p.quadraticCurveTo(-w*.42,t*1.62,0,t*1.6);p.quadraticCurveTo(w*.42,t*1.62,w*.5,t*.4);p.closePath()}),c,s);this.solid(g,blob(0,t*.45,w*1.03,.09,.04),light(c,.3),s);this.solid(g,oval(0,t*1.66,.055),light(c,.4),s);break;
  case'top_hat':this.solid(g,blob(0,t*1.45,w*.62,h*.72,.03),c,s);this.solid(g,blob(0,t*.88,w*.63,.06,.01),this.d.accent,s,{line:.014});this.solid(g,oval(0,t*.74,w*.56,.05),c,s);break;
  case'bowler':this.solid(g,P(p=>{p.moveTo(-w*.4,t*.72);p.quadraticCurveTo(-w*.4,t*1.68,0,t*1.68);p.quadraticCurveTo(w*.4,t*1.68,w*.4,t*.72);p.closePath()}),c,s);this.solid(g,oval(0,t*.7,w*.58,.05),dark(c,.2),s);break;
  case'chef':for(const x of[-.3,.3,0])this.solid(g,oval(x*w,t*1.7,w*.25,h*.25),'#fffaf0',s,{shade:.12});this.solid(g,blob(0,t*1.05,w*.76,h*.36,.02),'#fffaf0',s,{shade:.12});break;
  case'hardhat':this.solid(g,P(p=>{p.moveTo(-w*.5,t*.52);p.quadraticCurveTo(-w*.46,t*1.56,0,t*1.54);p.quadraticCurveTo(w*.46,t*1.56,w*.5,t*.52);p.closePath()}),c,s);this.solid(g,blob(0,t*.52,w*1.18,.055,.03),light(c,.2),s);this.solid(g,blob(0,t*1.2,.09,h*.36,.03),light(c,.25),s,{line:.014});break;
  case'captain':this.solid(g,P(p=>{p.moveTo(-w*.62,t*.72);p.quadraticCurveTo(0,t*2.15,w*.62,t*.72);p.quadraticCurveTo(0,t*.95,-w*.62,t*.72)}),c,s);this.solid(g,oval(0,t*1.12,.05),this.d.accent,s,{line:.014});break;
  case'crown':this.solid(g,P(p=>{p.moveTo(-w*.36,t*.72);p.lineTo(-w*.42,t*1.42);p.lineTo(-w*.17,t*1.1);p.lineTo(0,t*1.56);p.lineTo(w*.17,t*1.1);p.lineTo(w*.42,t*1.42);p.lineTo(w*.36,t*.72);p.closePath()}),'#f3bf3d',s);break;
  case'wizard':this.solid(g,P(p=>{p.moveTo(-w*.42,t*.75);p.quadraticCurveTo(-w*.05,t*1.6,w*.16,t*2.3);p.quadraticCurveTo(w*.2,t*1.4,w*.42,t*.75);p.closePath()}),c,s);this.solid(g,oval(0,t*.74,w*.62,.05),dark(c,.2),s);break;
  case'headlamp':this.solid(g,blob(0,t*.62,w*1.01,.055,.02),c,s,{line:.016});this.solid(g,oval(s.turn*w*.2,t*.66,.06),'#fff2b8',s);break}}
 hair(g,w,h,s,behind){const c=this.d.hairColor,t=h/2,st=this.d.hair,bk=s.view==='back';
  if(behind){if(st==='long')this.solid(g,blob(0,-t*.45,w*1.12,h*1.35,.16),c,s);if(st==='curly')for(let i=0;i<9;i++){const a=i/8*Math.PI;this.solid(g,oval(Math.cos(a)*w*.5,Math.sin(a)*t+.02,.1),c,s,{line:.02})}if(st==='bun')this.solid(g,oval(0,t*1.22,.11),c,s);return}
  if(st==='none')return;
  if(bk){this.solid(g,P(p=>p.ellipse(0,.015,w*.52,t*1.05,0,0,7)),c,s);for(const x of[-.3,-.1,.12,.32])this.line(g,P(p=>{p.moveTo(x*w,t*.7);p.quadraticCurveTo(x*w*1.3,0,x*w*1.05,-t*.6)}),.011,rgba(INK,.55));return}
  const tx=s.turn*w*.12;
  if(st==='bald')for(const q of[-1,1])this.solid(g,oval(q*w*.49,t*.05,.05,.09),c,s,{line:.018});
  else this.solid(g,P(p=>{p.moveTo(-w*.515,-t*.02);p.quadraticCurveTo(-w*.54,t*1.12,0,t*1.12);p.quadraticCurveTo(w*.54,t*1.12,w*.515,-t*.02);
   if(st==='messy'){const n=6;for(let i=1;i<=n;i++){const x=w*.515-(w*1.03)*i/n;p.lineTo(x+w*.1+tx,t*(i%2?.62:.3));p.lineTo(x+(i===n?0:.0),t*(i===n?-.02:.52))}}
   else{p.quadraticCurveTo(w*.42,t*.5,w*.12+tx,t*.56);p.quadraticCurveTo(-w*.4,t*.62,-w*.515,-t*.02)}p.closePath()}),c,s)}
 body(g,s,d){const w=d.bw,h=d.bh,c=this.d.body,ac=this.d.accent,y=h/2,tx=s.turn*w*.16,bk=s.view==='back';let p;
  if(this.d.species==='robot'){p=P(q=>q.roundRect(-w/2,0,w,h,[.1,.1,.07,.07]));
   this.solid(g,p,c,s,{inside:()=>{g.fillStyle=rgba('#fff',.2);g.fillRect(-w*.42,h*.1,w*.07,h*.8)}});
   if(!bk){this.solid(g,blob(tx,y*.98,w*.56,h*.46,.035),light(c,.42),s,{line:.016,shade:.1});this.solid(g,oval(tx-w*.13,y*1.06,.033),ac,s,{line:.013,shade:.05});for(const k of[0,1,2])this.line(g,P(q=>{q.moveTo(tx+.015,y*1.2-k*.034);q.lineTo(tx+w*.2,y*1.2-k*.034)}),.012)}
   else{for(const k of[0,1,2])this.line(g,P(q=>{q.moveTo(-w*.22,y*1.25-k*.05);q.lineTo(w*.22,y*1.25-k*.05)}),.014)}
   for(const x of[-.4,.4])this.solid(g,oval(x*w,h*.1,.012),dark(c,.4),s,{line:.008});return}
  const dress=this.d.outfit==='dress'||this.d.outfit==='robe';
  p=P(q=>{q.moveTo(-w*.38,h*.96);q.quadraticCurveTo(0,h*1.08,w*.38,h*.96);q.quadraticCurveTo(w*(dress?.62:.54),h*.4,w*(dress?.68:.46),dress?-.12:.02);q.quadraticCurveTo(0,dress?-.17:-.05,-w*(dress?.68:.46),dress?-.12:.02);q.quadraticCurveTo(-w*(dress?.62:.54),h*.4,-w*.38,h*.96)});
  this.solid(g,p,c,s,{inside:()=>{const o=this.d.outfit;
   if(o==='stripes'){g.fillStyle=ac;for(let i=0;i<4;i++)g.fillRect(-w,h*(.08+.26*i),2*w,h*.12)}
   if(bk)return;
   if(o==='overalls'){g.fillStyle=ac;g.fillRect(-w,-.1,2*w,h*.56);g.fillRect(tx-w*.24,h*.4,w*.48,h*.3);this.line(g,P(q=>{q.rect(tx-w*.24,h*.44,w*.48,h*.28);q.moveTo(tx-w*.2,h*.7);q.lineTo(tx-w*.3,h);q.moveTo(tx+w*.2,h*.7);q.lineTo(tx+w*.3,h)}),.015)}
   if(o==='apron'){g.fillStyle='#fffaf0';g.beginPath();g.roundRect(tx-w*.32,-.1,w*.64,h*.86,.03);g.fill();this.line(g,P(q=>q.roundRect(tx-w*.32,-.1,w*.64,h*.86,.03)),.015)}
   if(['jacket','coat','suit','robe'].includes(o)){g.fillStyle=o==='suit'?'#fffaf0':ac;g.beginPath();g.moveTo(tx-w*.16,h*1.1);g.lineTo(tx,h*(o==='suit'?.42:.1));g.lineTo(tx+w*.16,h*1.1);g.fill();this.line(g,P(q=>{q.moveTo(tx-w*.16,h*1.1);q.lineTo(tx,h*(o==='suit'?.42:.1));q.lineTo(tx+w*.16,h*1.1);q.moveTo(tx,h*.42);q.lineTo(tx,-.1)}),.015);if(o==='suit'){g.fillStyle=ac;g.beginPath();g.moveTo(tx-.02,h*.95);g.lineTo(tx+.02,h*.95);g.lineTo(tx+.03,h*.6);g.lineTo(tx,h*.5);g.lineTo(tx-.03,h*.6);g.fill()}}
   if(o==='vest'||o==='coat')for(const k of[.2,.4,.6]){g.fillStyle='#f3bf3d';g.beginPath();g.arc(tx+.03,h*k,.013,0,7);g.fill();this.line(g,oval(tx+.03,h*k,.013),.008)}
   if(o==='shirt')this.line(g,P(q=>{q.moveTo(tx-w*.13,h*1.04);q.quadraticCurveTo(tx,h*.84,tx+w*.13,h*1.04)}),.015)}});
  if(this.d.species==='animal'&&!bk&&this.d.outfit==='none'){g.fillStyle=light(this.d.head,.55);g.beginPath();g.ellipse(tx,h*.45,w*.27,h*.36,0,0,7);g.fill()}
  if(this.d.extra==='scarf'){this.solid(g,blob(0,h*.98,w*.92,.085,.04),ac,s,{line:.02});this.solid(g,blob(w*.22,h*.74,.09,.2,.02),ac,s,{line:.02})}
  if(this.d.extra==='bowtie'&&!bk)this.solid(g,P(q=>{q.moveTo(tx,h*.93);q.lineTo(tx-.075,h*.99);q.lineTo(tx-.075,h*.86);q.lineTo(tx+.075,h*.99);q.lineTo(tx+.075,h*.86);q.closePath()}),ac,s,{line:.015})}
 head(g,s,d){const w=d.hw,h=d.hh,t=h/2,bk=s.view==='back',c=this.d.head,k=s.turn,fx=k*w*.17,sp=this.d.species;g.save();
  if(sp==='robot'){
   const an=P(p=>{p.moveTo(0,t*.95);p.quadraticCurveTo(.01-s.lean*.12,t*1.25,.02-s.lean*.3+(s.sway||0),t*1.52)});this.line(g,an,.034,INK);this.line(g,an,.012,'#8d8a8a');
   const ax=.02-s.lean*.3+(s.sway||0),ay=t*1.56;if(s.glow>.02){const q=g.createRadialGradient(ax,ay,0,ax,ay,.17);q.addColorStop(0,rgba(this.d.accent,.8*s.glow));q.addColorStop(1,rgba(this.d.accent,0));g.fillStyle=q;g.fillRect(ax-.2,ay-.2,.4,.4)}
   this.solid(g,oval(ax,ay,.045),mix(dark(this.d.accent,.2),'#ffe9a0',s.glow),s,{line:.02,shade:.1});
   for(const q of[-1,1])this.solid(g,blob(q*w*.52,0,.075,.17,.03),this.d.accent,s,{line:.02});
   this.solid(g,P(p=>p.roundRect(-w/2,-t,w,h,[.11,.11,.16,.16])),this.d.body,s);
   if(!bk){const face=P(p=>p.roundRect(fx-w*.39,-t*.7,w*.78,h*.72,.105));this.lid=dark(c,.1);this.solid(g,face,c,s,{line:.02,shade:.1,sh:.03,sv:-.03});
    const sep=w*.185;for(const q of[-1,1]){const x=fx*1.25+q*sep*(1-Math.abs(k)*.12);this.eye(g,x,t*.12,.088,s,q);this.brow(g,x,t*.12+.104,.058,s,q)}
    this.mouth(g,fx*1.3,-t*.4,s,.8)}
   else{this.solid(g,blob(0,0,w*.5,h*.4,.04),dark(this.d.body,.12),s,{line:.016});for(const y of[-.05,0,.05])this.line(g,P(p=>{p.moveTo(-w*.17,y);p.lineTo(w*.17,y)}),.014)}
   g.restore();g.save();this.hat(g,w,h,s);g.restore();return}
  if(sp==='animal'){const e=this.d.ears;for(const q of[-1,1]){let p;
    if(e==='bunny')p=oval(q*w*.24,t*1.62,.065,.25,-q*.14);else if(e==='bear'||e==='mouse')p=oval(q*w*.4,t*.86,e==='mouse'?.15:.1);else if(e==='dog')p=P(z=>z.ellipse(q*w*.5,t*.18,.075,.19,q*.24,0,7));else p=P(z=>{z.moveTo(q*w*.46,t*.45);z.lineTo(q*w*.42,t*1.42);z.lineTo(q*w*.08,t*.92);z.closePath()});
    this.solid(g,p,e==='dog'?dark(c,.35):c,s,{line:.024});if(!bk&&e!=='dog'){g.save();g.translate(0,-.012);g.fillStyle='#eaa39a';if(e==='bunny')g.fill(oval(q*w*.24,t*1.56,.03,.17,-q*.14));else if(e==='bear'||e==='mouse')g.fill(oval(q*w*.4,t*.86,e==='mouse'?.09:.05));else g.fill(P(z=>{z.moveTo(q*w*.41,t*.68);z.lineTo(q*w*.38,t*1.16);z.lineTo(q*w*.18,t*.92);z.closePath()}));g.restore()}}}
  else this.hair(g,w,h,s,true);
  const skull=P(p=>{p.moveTo(-w/2,0);p.bezierCurveTo(-w*.52,t*.72,-w*.3,t*1.02,0,t*1.01);p.bezierCurveTo(w*.3,t*1.02,w*.52,t*.72,w/2,0);p.bezierCurveTo(w*.49,-t*.72,w*.27,-t*1.02,0,-t);p.bezierCurveTo(-w*.27,-t*1.02,-w*.49,-t*.72,-w/2,0)});
  this.solid(g,skull,c,s,{shade:.16});
  if(!bk){this.lid=dark(c,.12);
   if(s.face[6]>.4){g.fillStyle=rgba('#f08a78',.32);for(const q of[-1,1]){g.beginPath();g.ellipse(fx*1.2+q*w*.3,-t*.26,.052,.034,0,0,7);g.fill()}}
   if(sp==='animal'){g.fillStyle=light(c,.55);g.beginPath();g.ellipse(fx*1.5,-t*.36,w*.23,t*.33,0,0,7);g.fill();this.solid(g,P(p=>p.ellipse(fx*1.7,-t*.14,.042,.03,0,0,7)),'#5a2a2c',s,{line:.01,shade:0})}
   const sep=w*(sp==='animal'?.2:.165);for(const q of[-1,1]){const x=fx*1.15+q*sep*(1-Math.abs(k)*.15);this.eye(g,x,t*.16,sp==='animal'?.072:.074,s,q);this.brow(g,x,t*.16+.105,.052,s,q)}
   this.mouth(g,fx*1.4,-t*(sp==='animal'?.5:.42),s,sp==='animal'?.72:.86);
   if(this.d.extra==='glasses')for(const q of[-1,1]){const x=fx*1.15+q*sep;this.line(g,oval(x,t*.16,.095),.02);g.fillStyle=rgba('#cfeaff',.18);g.fill(oval(x,t*.16,.095));this.line(g,P(p=>{p.moveTo(x+q*.095,t*.2);p.lineTo(q*w*.49,t*.26)}),.015)}
   if(this.d.extra==='moustache')this.solid(g,P(p=>{const x=fx*1.4,y=-t*.22;p.moveTo(x,y+.03);p.quadraticCurveTo(x+.1,y+.05,x+.17,y-.03);p.quadraticCurveTo(x+.08,y-.05,x,y-.015);p.quadraticCurveTo(x-.08,y-.05,x-.17,y-.03);p.quadraticCurveTo(x-.1,y+.05,x,y+.03)}),this.d.hairColor,s,{line:.014});
   if(this.d.extra==='beard')this.solid(g,P(p=>{p.moveTo(-w*.47,-t*.18);p.quadraticCurveTo(-w*.3,-t*.3,fx*1.4,-t*.24);p.quadraticCurveTo(w*.3,-t*.3,w*.47,-t*.18);p.quadraticCurveTo(w*.34,-t*1.55,0,-t*1.5);p.quadraticCurveTo(-w*.34,-t*1.55,-w*.47,-t*.18)}),this.d.hairColor,s,{line:.02})}
  if(this.d.extra==='beard'&&!bk)this.mouth(g,fx*1.4,-t*.46,s,.75);
  if(sp!=='animal')this.hair(g,w,h,s,false);else if(bk&&this.d.hair!=='none')this.hair(g,w,h,s,false);
  this.hat(g,w,h,s);g.restore()}
 bug(g,s){ // glow-tailed insect, always airborne
  const d=this.dim,k=s.glow,c=this.d.body,gl=this.d.accent;g.save();g.translate(0,.55);g.rotate(-s.lean*.6);
  const q=g.createRadialGradient(0,-.3,0,0,-.3,.62);q.addColorStop(0,rgba(gl,.75*k));q.addColorStop(.35,rgba(gl,.3*k));q.addColorStop(1,rgba(gl,0));g.fillStyle=q;g.fillRect(-.8,-1,1.6,1.4);
  for(const z of[-1,1]){g.save();g.translate(z*.09,.05);g.rotate(z*(-.5+s.wing*.75));const p=oval(z*.26,.09,.28,.12,z*.3);g.fillStyle=rgba('#dff4ff',.5);g.fill(p);this.line(g,p,.018);this.line(g,P(m=>{m.moveTo(0,0);m.lineTo(z*.44,.13)}),.01,rgba(INK,.5));g.restore()}
  const tail=P(p=>p.ellipse(0,-.27,.165,.215,0,0,7));this.solid(g,tail,mix(dark(gl,.55),light(gl,.5),k),s,{shade:.18*(1-k)});
  for(const y of[-.18,-.29,-.38])this.line(g,P(p=>{p.moveTo(-.14,y);p.quadraticCurveTo(0,y-.05,.14,y)}),.013,rgba(INK,.55));
  if(k>.35){const q=clamp((k-.35)/.4);g.save();g.translate(0,-.29);for(let i=0;i<5;i++){const a=Math.PI*(1.5+(i-2)*.23),x=Math.cos(a),y=Math.sin(a),r0=.3,r1=.3+.16*q*(i%2?.72:1),ray=P(m=>{m.moveTo(x*r0,y*r0);m.lineTo(x*r1,y*r1)});g.lineCap='round';this.line(g,ray,.062);this.line(g,ray,.034,light(gl,.45))}g.restore()}
  this.solid(g,P(p=>p.ellipse(0,-.04,.135,.13,0,0,7)),c,s);
  for(const z of[-1,1]){const p=P(m=>{m.moveTo(z*.05,.36);m.quadraticCurveTo(z*.08,.5,z*.17,.52)});this.line(g,p,.018);this.solid(g,oval(z*.18,.52,.022),gl,s,{line:.012})}
  g.translate(0,.19);g.rotate(s.tilt);this.solid(g,oval(0,0,.21,.185),this.d.head,s,{shade:.14});this.lid=dark(this.d.head,.12);
  const fx=s.turn*.05;for(const z of[-1,1]){this.eye(g,fx+z*.085,.02,.076,s,z);this.brow(g,fx+z*.085,.125,.045,s,z)}this.mouth(g,fx,-.095,s,.55);g.restore()}
 gag(g,s,ppu){const k=back(s.gk),e=s.ge;g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,g.canvas.width,g.canvas.height);g.setTransform(ppu,0,0,ppu,g.canvas.width/2,g.canvas.height*.62);g.scale(k,k);g.lineCap='round';g.lineJoin='round';
  // Windows may round letter widths to whole pixels, which would be zero at this tiny font size, so there the letters are set 100 times larger and scaled down.
  const txt=(t,c,z=.36)=>{const q=WIN?100:1;g.font=`900 ${z*q}px ${FONT}`;g.textAlign='center';g.lineJoin='round';g.lineWidth=.07*q;g.strokeStyle=INK;g.rotate(.1+Math.sin(e*7)*.05);if(WIN)g.scale(1/q,1/q);g.strokeText(t,0,0);g.fillStyle=c;g.fillText(t,0,0)};
  switch(s.gag){case'exclaim':txt('!','#ffcf3f',.42);break;case'question':txt('?','#7fd6e8',.42);break;case'zzz':g.translate(0,-(e*.12%.3));txt('z','#cfe3ff',.26);break;case'dots':txt('...','#fff6e2',.34);break;
   case'note':txt('♪','#ffcf3f',.36);break;
   case'sweat':{g.translate(0,(e*.35%.24));const p=P(p=>{p.moveTo(0,-.09);p.quadraticCurveTo(.075,.02,0,.055);p.quadraticCurveTo(-.075,.02,0,-.09)});g.fillStyle='#9fdcf2';g.fill(p);this.line(g,p,.018);break}
   case'heart':{const z=1+Math.sin(e*9)*.09;g.scale(z,z);const p=P(p=>{p.moveTo(0,.12);p.bezierCurveTo(-.24,-.04,-.12,-.2,0,-.08);p.bezierCurveTo(.12,-.2,.24,-.04,0,.12)});g.fillStyle='#ee5562';g.fill(p);this.line(g,p,.024);break}
   case'idea':{const p=P(p=>{p.arc(0,-.1,.11,2.3,7.1);p.lineTo(.05,.04);p.lineTo(-.05,.04);p.closePath()});g.fillStyle='#ffe07a';g.fill(p);this.line(g,p,.022);for(let i=0;i<5;i++){const a=-Math.PI*(i+.5)/5;this.line(g,P(q=>{q.moveTo(Math.cos(a)*.17,-.1+Math.sin(a)*.17);q.lineTo(Math.cos(a)*.24,-.1+Math.sin(a)*.24)}),.02,'#ffcf3f')}break}
   case'anger':{for(const[a,b]of[[1,1],[-1,1],[1,-1],[-1,-1]])this.line(g,P(p=>{p.moveTo(a*.03,b*.11);p.quadraticCurveTo(a*.035,b*.035,a*.11,b*.03)}),.034,'#e2433d');break}
   case'sparkle':for(const[x,y,z]of[[0,-.05,.13],[.16,-.2,.07],[-.13,-.22,.06]]){const q=z*(1+Math.sin(e*8+x*20)*.25),p=P(p=>{p.moveTo(x,y-q);p.quadraticCurveTo(x,y,x+q,y);p.quadraticCurveTo(x,y,x,y+q);p.quadraticCurveTo(x,y,x-q,y);p.quadraticCurveTo(x,y,x,y-q)});g.fillStyle='#ffe07a';g.fill(p);this.line(g,p,.014)}break}
  g.restore()}
 draw(g,s,ppu){
  g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,g.canvas.width,g.canvas.height);g.setTransform(ppu,0,0,-ppu,-REGION.x0*ppu,REGION.y1*ppu);g.lineCap='round';g.lineJoin='round';
  if(this.d.species==='bug'){this.bug(g,s);s.top=[.2,1.02];return}
  const d=this.dim,sq=s.squash,wd=1/Math.sqrt(sq),hip=[0,(d.leg*(1-s.sit*.72))*sq],cl=Math.cos(s.lean),sl=Math.sin(s.lean);
  const up=(x,y)=>[hip[0]+(x*wd)*cl+y*sq*sl,hip[1]-(x*wd)*sl+y*sq*cl];
  const legc=this.d.legs||this.d.limb,far=s.turn>=0?'l':'r',sgn={l:-1,r:1},dir=s.turn>=0?1:-1,bk=s.view==='back';
  for(const q of['l','r']){const f=s['f'+q],h=up(sgn[q]*d.bw*.22,.03);this.limb(g,h,[f[0],f[1]+.045],d.leg*(1+s.sit*.1),dir*.8,d.leg>.3?.036:.05,legc);this.foot(g,f,s,Math.abs(s.turn)<.12?sgn[q]*.6:dir)}
  const arm=q=>{const sh=up(sgn[q]*d.bw*.44,d.bh*.8),h=s['h'+q],a=this.limb(g,sh,h,d.arm,sgn[q]*(h[1]>sh[1]+.06?-1:1)*-1,.036,this.d.limb,sgn[q]*d.hw*.62*smooth((h[1]-sh[1]-d.hh*.45)/.22)*clamp(1.5-Math.abs(h[0])/(d.hw*.62)));
   if(s.item&&s.itemHand===q){g.save();g.translate(...h);const away=smooth((h[0]-sh[0])/.26+.5),th=HANGS.includes(s.item)?(s.itemAngle-1)*.3:s.itemAngle;g.rotate(HANGS.includes(s.item)?(q==='l'?-th:th):lerp(Math.PI-th,th,away));if(q==='l')g.scale(HANGS.includes(s.item)?-1:1,HANGS.includes(s.item)?1:-1);drawItem(g,s.item,this,s);g.restore()}
   this.hand(g,h,a,s)};
  const over=q=>s['h'+q][1]>hip[1]+d.bh*.55*sq; // raised arms pass in front
  if(bk){arm('l');arm('r')}else if(!over(far))arm(far);
  g.save();g.translate(...hip);g.rotate(-s.lean);g.scale(wd,sq);if(this.d.species==='animal'){const tw=Math.sin((s.e||0)*3)*.05;const tp=P(p=>{p.moveTo(-dir*d.bw*.4,.05);p.quadraticCurveTo(-dir*.42,.02,-dir*(.42+tw),.3)});if(['cat','mouse','dog'].includes(this.d.ears)){this.line(g,tp,.075,INK);this.line(g,tp,.04,this.d.head)}}
  if(this.d.extra==='backpack')this.solid(g,blob(-dir*d.bw*.42,d.bh*.55,.2,d.bh*.72,.05),this.d.accent,s);this.body(g,s,d);g.restore();
  const hc=up(s.turn*.02,d.bh+d.hh*.46+s.hy);g.save();g.translate(...hc);g.rotate(-s.lean*.55-s.tilt);g.scale(Math.sqrt(wd),Math.sqrt(sq));this.head(g,s,d);g.restore();
  if(!bk){if(over(far))arm(far);arm(far==='l'?'r':'l')}
  s.top=[hc[0]+d.hw*(s.gag==='sweat'?.52:.46),hc[1]+d.hh*(s.gag==='sweat'?.2:.7)]}
}
