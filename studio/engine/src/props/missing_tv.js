// Props for "The Missing TV": the empty stand, two early computers, the big reveal, the cracked table and the neighbour's house.
import * as THREE from 'three';
import {signMat,shine,glow,tex} from '../kit.js';
import {art,P,M,W,sheen,put,dec,part,rgba,dark,light,mix,lerp,smooth,clamp,letters,blotch,INK} from './basics.js';
import storyB,{live} from './story_b.js';
const PI=Math.PI,sin=Math.sin,cos=Math.cos,BR='#e8b23f',CR='#fff6dc',BL='#2f63b8';
const has=v=>v===undefined||v===null||v===''?null:String(v);

// One window of an early screen, drawn on a canvas: frame, title bar, then a small picture or lines of text.
function win(g,x,y,w,h,title,o={}){
  const b=o.bar||Math.max(16,h*.15),c=o.tint||BL;
  g.fillStyle='rgba(30,24,40,.38)';g.fillRect(x+w*.03,y+w*.03,w,h);
  g.fillStyle='#fffdf4';g.fillRect(x,y,w,h);g.fillStyle=c;g.fillRect(x,y,w,b);
  g.strokeStyle=INK;g.lineWidth=o.line||5;g.strokeRect(x,y,w,h);g.beginPath();g.moveTo(x,y+b);g.lineTo(x+w,y+b);g.stroke();
  g.fillStyle='#fff';g.fillRect(x+b*.25,y+b*.25,b*.5,b*.5);
  if(title)letters(g,title,x+w*.55,y+b*.53,w*.74,b*.72,{font:'block',fill:'#fff',lines:1});
  const X=x+w*.09,Y=y+b+h*.1,Wd=w*.82,H=h-b-h*.2;
  if(o.kind==='picture'){
    g.fillStyle='#bfe3f2';g.fillRect(X,Y,Wd,H);g.fillStyle='#ffd257';g.beginPath();g.arc(X+Wd*.76,Y+H*.3,H*.15,0,7);g.fill();
    g.fillStyle='#4f9a5c';g.beginPath();g.moveTo(X,Y+H);g.lineTo(X+Wd*.32,Y+H*.34);g.lineTo(X+Wd*.55,Y+H*.72);g.lineTo(X+Wd*.72,Y+H*.5);g.lineTo(X+Wd,Y+H);g.fill();g.strokeRect(X,Y,Wd,H);
  }else if(o.kind==='chart'){
    [.4,.7,.52,.95].forEach((v,i)=>{g.fillStyle=['#e0563f',BL,'#f0b52e','#4f9a5c'][i];g.fillRect(X+Wd*(.05+i*.24),Y+H*(1-v),Wd*.17,H*v);g.lineWidth=3;g.strokeRect(X+Wd*(.05+i*.24),Y+H*(1-v),Wd*.17,H*v)});
  }else{
    g.fillStyle='#3a3444';const n=o.rows||4;for(let i=0;i<n;i++)g.fillRect(X,Y+H*(i+.15)/n,Wd*[1,.82,.94,.6,.88,.7][i%6],H/n*.36);
  }
}
const arrow=(g,x,y,s)=>{g.beginPath();[[0,0],[0,17],[4,13.4],[6.8,19.5],[9.6,18.2],[6.9,12.3],[12,12]].forEach(([a,b],i)=>g[i?'lineTo':'moveTo'](x+a*s,y+b*s));g.closePath();g.fillStyle='#16101c';g.fill();g.strokeStyle='#fff';g.lineWidth=1.6*s;g.lineJoin='round';g.stroke()};
const card=(k,w,h,mat,x,y,z)=>put(k,new THREE.PlaneGeometry(w,h),mat,x,y,z,{live:true,cast:false,vary:0});
const cursorMat=()=>{const m=art('tvarrow',128,192,(g,w,h)=>{g.clearRect(0,0,w,h);arrow(g,8,8,8.6)},{glow:true,one:true});m.transparent=true;m.alphaTest=.3;return m};

// Three rows of keys on a sloped board.
function keys(k,x,y,z,w,c){const G=k.group(x,y,z);G.rotation.x=.1;k.into(G,()=>{k.pad(w,.034,.17,P(c),0,0,0,{round:.3});const n=11,s=(w-.05)/n;for(let r=0;r<3;r++)for(let i=0;i<n;i++)k.pad(s*.8,.018,.032,(i+r*4)%13===5?'#c8705a':CR,-w/2+.025+s*(i+.5),.022,-.05+r*.04,{round:.3});k.pad(w*.5,.018,.026,CR,0,.022,.066,{round:.3})})}
// Small three-button mouse with its cord; returns the moving part.
function mouse(k,x,y,z,c='#e8dcc0'){return part(k,x,y,z,()=>{k.pad(.075,.04,.11,P(c),0,.022,0,{round:.5});for(const i of[-1,0,1])k.pad(.018,.008,.034,'#4a4350',i*.022,.044,-.028,{round:.3})})}

function tvStand(k,p){
  const wd=W(p.color||'#7a4327',4),d=W('#4f2a1b',2),h=.62;
  for(const x of[-.44,.44])for(const z of[-.16,.16])k.cyl(.032,.02,.12,d,x,.06,z,{n:14});
  k.box(1.06,.44,.46,wd,0,.34,0,{wonk:0});k.pad(1.16,.05,.54,wd,0,h-.03,0,{round:.2});
  for(const s of[-1,1]){k.pad(.46,.33,.02,W('#94552f',3),s*.25,.33,.235,{round:.08});k.ball(.02,sheen(BR),s*.06,.35,.256,{n:16})}
  dec(k,.34,.075,signMat(p.text||'TELEVISION',{aspect:4.5,bg:'#e8b23f',ink:'#3a2016',edge:'#8a5a24',font:'block',lines:1}),0,.525,.2345);
  // Dust on the top, with the clean square the set left behind.
  dec(k,1.1,.49,art('tvdust',1100,490,(g,w,hh,r)=>{
    g.fillStyle='#c9b79c';g.fillRect(0,0,w,hh);
    for(let i=0;i<70;i++){g.fillStyle=`rgba(${r()<.5?'240,226,200':'150,126,104'},.25)`;g.beginPath();g.ellipse(r()*w,r()*hh,20+r()*70,8+r()*24,r()*3,0,7);g.fill()}
    for(let i=0;i<420;i++){g.fillStyle=r()<.5?'rgba(255,248,228,.8)':'rgba(120,96,80,.55)';g.fillRect(r()*w,r()*hh,2+r()*3,2+r()*3)}
    const x=w*.2,y=hh*.13,a=w*.6,b=hh*.7;g.fillStyle='#6b361f';g.fillRect(x,y,a,b);
    for(let i=0;i<12;i++){g.strokeStyle=i%2?'rgba(60,26,14,.55)':'rgba(190,110,66,.5)';g.lineWidth=2+r()*3;g.beginPath();g.moveTo(x,y+b*(i+.5)/12);g.bezierCurveTo(x+a*.3,y+b*(i+.5+r()*.6)/12,x+a*.7,y+b*(i+.2)/12,x+a,y+b*(i+.5)/12);g.stroke()}
    g.fillStyle='rgba(255,220,170,.22)';g.beginPath();g.moveTo(x+a*.1,y);g.lineTo(x+a*.3,y);g.lineTo(x+a*.16,y+b);g.lineTo(x-a*0,y+b);g.fill();
    g.strokeStyle='#fff3d8';g.lineWidth=7;g.strokeRect(x,y,a,b);
  }),0,h-.0035,0,{rx:-PI/2});
  // The cable nobody took: over the front edge, still swinging.
  k.rope([[.3,h+.008,-.2],[.4,h+.01,-.04],[.41,h+.012,.18],[.415,h+.006,.275]],.011,INK);
  const c=part(k,.415,h+.004,.278,()=>{k.rope([[0,0,0],[.004,-.05,.014],[-.006,-.16,.012],[.004,-.27,.01]],.011,INK,{seg:22});k.pad(.05,.06,.035,'#2f2a38',.004,-.295,.01,{round:.3});for(const s of[-1,1])k.box(.008,.035,.012,sheen('#d6dbe2'),.004+s*.013,-.34,.01,{wonk:0})});
  return{anchor:[0,.6,.05],radius:.62,top:h,rests:true,act:(t,o)=>{c.rotation.z=sin(t*3.1)*(.2+.35*clamp(o,0,1));c.rotation.x=.04+cos(t*2.3)*.05}}
}

// Reach for the title bar, drag the window across, let go, go back. The arrow and the mouse share this clock.
const dragAt=t=>{const u=(t*.42+.1)%1,go=smooth(clamp(u/.2,0,1)),drag=smooth(clamp((u-.24)/.36,0,1)),back=smooth(clamp((u-.72)/.26,0,1)),q=drag*(1-back),wx=lerp(-.07,.075,q),wy=lerp(.33,.52,q);return{wx,wy,ax:lerp(lerp(.12,wx,go),.12,back),ay:lerp(lerp(.24,wy+.062,go),.24,back)}};
function altoMouse(k,p){k.pad(.26,.008,.26,'#3f6f8a',0,.006,0,{round:.05});const m=mouse(k,0,.01,0,p.color);k.into(m,()=>k.rope([[0,.02,-.05],[.02,.004,-.13],[-.05,.002,-.26]],.006,INK,{live:true}));return{anchor:[0,.045,.02],radius:.13,top:.05,part:m,act:t=>{const d=dragAt(t);m.position.x=d.ax*.45;m.position.z=-(d.ay-.42)*.4;m.rotation.y=-d.ax*.5}}}

function alto(k,p){
  const c=p.color||'#e6d9ba',L=[],y0=.02;
  k.pad(.46,.06,.4,P(dark(c,.12)),0,.03,-.1,{round:.25});k.cyl(.1,.13,.05,P(dark(c,.25)),0,.08,-.1,{n:28});
  k.pad(.52,.64,.34,P(c),0,.42,-.1,{round:.09});k.pad(.44,.56,.02,'#39333f',0,.43,.075,{round:.05});
  for(let i=0;i<5;i++)k.box(.012,.12,.2,dark(c,.35),.262,.5,-.2+i*.045,{wonk:0});
  dec(k,.13,.03,signMat(p.text||'ALTO',{aspect:4.3,bg:c,ink:'#4a4350',edge:c,font:'block',lines:1}),-.15,.122,.0715);
  const sw=.4,sh=.52,sy=.43,sz=.088;
  live(k,()=>L.push(card(k,sw,sh,art('altoscreen',800,1040,(g,w,h)=>{
    g.fillStyle='#dcecf2';g.fillRect(0,0,w,h);g.fillStyle='#fffdf4';g.fillRect(0,0,w,74);g.fillStyle=INK;g.fillRect(0,72,w,6);
    ['File','Edit','View','Print'].forEach((s,i)=>letters(g,s,100+i*170,38,130,44,{font:'block',fill:INK,lines:1}));
    win(g,60,130,470,380,'LETTER',{rows:5});win(g,300,640,440,340,'CHART',{kind:'chart',tint:'#c8503c'});
  },{glow:true,one:true}),0,sy,sz)));
  const W1=part(k,0,0,sz+.004,()=>{}),A=part(k,0,0,sz+.009,()=>{}),cm=cursorMat();
  k.into(W1,()=>L.push(card(k,.21,.17,art('altowin',630,510,(g,w,h)=>{g.fillStyle='#dcecf2';g.fillRect(0,0,w,h);win(g,6,6,w-40,h-40,'PICTURE',{kind:'picture',tint:'#3f8a5a',line:9,bar:84})},{glow:true,one:true}),0,0,0)));
  k.into(A,()=>L.push(card(k,.044,.066,cm,.018,-.028,0)));
  keys(k,-.06,.024,.2,.44,c);
  let m;if(p.mouse!==false){k.pad(.24,.008,.24,'#3f6f8a',.33,.006,.2,{round:.05});m=mouse(k,.33,.01,.2);k.rope([[.33,.03,.12],[.36,.012,.02],[.27,.012,-.08]],.006,INK)}
  return{anchor:[0,.4,.1],grip:[.33,.06,.2],radius:.46,top:.74,lit:L,light:{color:'#d8f2ff',power:.9,range:2.4,halo:0,off:[0,.05,.4]},
    act:t=>{const d=dragAt(t);W1.position.x=d.wx;W1.position.y=d.wy;A.position.x=d.ax;A.position.y=d.ay;if(m){m.position.x=.33+d.ax*.45;m.position.z=.2-(d.ay-.42)*.4;m.rotation.y=-d.ax*.5}}}
}

function earlyMac(k,p){
  const c=p.color||'#dfd0ab',L=[];
  k.pad(.4,.05,.36,P(dark(c,.14)),0,.025,-.06,{round:.25});k.pad(.42,.54,.38,P(c),0,.32,-.06,{round:.1});
  k.pad(.35,.28,.02,'#3a3440',0,.4,.13,{round:.1});k.box(.15,.014,.01,INK,.09,.17,.132,{wonk:0});k.box(.03,.014,.01,'#5fb06a',-.15,.13,.132,{wonk:0});
  for(let i=0;i<4;i++)k.box(.26,.008,.02,dark(c,.35),0,.588-.0,-.18+i*.03,{wonk:0});
  live(k,()=>L.push(card(k,.31,.235,art('macscreen'+(p.text||''),930,705,(g,w,h)=>{g.fillStyle='#d9ecef';g.fillRect(0,0,w,h);g.fillStyle='#fffdf4';g.fillRect(0,0,w,66);g.fillStyle=INK;g.fillRect(0,64,w,6);for(let i=0;i<4;i++)g.fillRect(50+i*140,24,90,18);win(g,70,120,480,340,has(p.text)||'PAINT',{kind:'picture',bar:64,line:7});win(g,440,330,420,300,'NOTES',{rows:3,tint:'#c8503c',bar:60,line:7});arrow(g,560,250,6)},{glow:true,one:true}),0,.4,.142)));
  keys(k,-.03,.02,.27,.42,c);k.rope([[.3,.03,.2],[.28,.012,.08],[.2,.012,.02]],.006,INK);mouse(k,.3,0,.27);
  // Dust cloth: a sheet that lies over the box and hangs in folds. Opening whips it up and away.
  const S=part(k,0,0,0,()=>{const n=44,g=new THREE.PlaneGeometry(1.3,1.35,n,n),q=g.attributes.position;for(let i=0;i<q.count;i++){let x=q.getX(i),z=-q.getY(i);const dx=Math.max(0,Math.abs(x)-.235),dz=Math.max(0,Math.abs(z)-.225),D=Math.hypot(dx,dz),f=smooth(clamp(D/.2,0,1)),a=Math.atan2(z,x);let y=.635-Math.min(.6,D*1.35)+sin(x*9)*cos(z*8)*.004;const r=.02+.1*f+.028*f*sin(a*13);x=clamp(x,-.235,.235)+(dx?Math.sign(x)*dx/(D||1)*r:0);z=clamp(z,-.225,.225)+(dz?Math.sign(z)*dz/(D||1)*r:0);q.setXYZ(i,x,Math.max(.012,y),z-.05)}g.computeVertexNormals();put(k,g,tex('fabric',p.cloth||'#c8503c'),0,0,0,{both:true})});
  return{anchor:[0,.36,.08],radius:.46,top:.62,lit:L,light:{color:'#dff4ff',power:.7,range:2,halo:0,off:[0,.05,.4]},
    act:(t,o)=>{const u=clamp(o,0,1);S.visible=u<.985&&p.cloth!==false;S.position.set(-u*u*1.5,u*1.15-u*u*.25,u*.15);S.rotation.z=u*1.5;S.rotation.y=u*.6;S.scale.set(1-.35*u,1+.25*sin(u*PI),1-.3*u)}}
}

function curtainScreen(k,p){
  const w=2.1,h=1.4,y=1.42,L=[],m=W('#6a3a24',3),b=sheen(BR);
  for(const s of[-1,1]){k.cyl(.05,.06,2.4,m,s*(w/2+.12),1.2,-.05,{n:20});k.ball(.09,b,s*(w/2+.12),2.46,-.05,{n:24});k.pad(.34,.08,.6,m,s*(w/2+.12),.04,-.05,{round:.2})}
  k.box(w+.1,h+.1,.06,'#2f2a38',0,y,-.06,{wonk:0});k.cyl(.035,.035,w+.5,b,0,2.32,.06,{rx:0,rz:PI/2,n:18});
  live(k,()=>L.push(card(k,w,h,art('bigscreen'+(p.text||''),1470,980,(g,a,z)=>{const q=g.createLinearGradient(0,0,0,z);q.addColorStop(0,'#8fd0e8');q.addColorStop(1,'#4f9cc8');g.fillStyle=q;g.fillRect(0,0,a,z);g.fillStyle='#fffdf4';g.fillRect(0,0,a,70);g.fillStyle=INK;g.fillRect(0,68,a,7);for(let i=0;i<5;i++)g.fillRect(50+i*170,26,110,18);letters(g,has(p.text)||'WINDOWS',a/2,z*.88,a*.7,z*.17,{font:'block',fill:'#fff',lines:1})},{glow:true,one:true}),0,y,-.02)));
  // Window after window pops up as the curtain parts.
  const D=[[-.66,.2,.62,.5,'','picture','#3f8a5a'],[.62,.24,.6,.46,'','chart','#c8503c'],[-.05,.13,.66,.52,'','text',BL],[-.42,-.14,.5,.38,'','chart','#7a4fb0'],[.46,-.12,.54,.4,'','picture','#e08a2a']];
  const C=D.map(([x,z,a,c,ti,kind,tint],i)=>{const G=part(k,x,y+z,.0+i*.012,()=>{});k.into(G,()=>L.push(card(k,a,c,art('bigwin'+i,Math.round(a*900),Math.round(c*900),(g,ww,hh)=>{g.fillStyle='#6fb8da';g.fillRect(0,0,ww,hh);win(g,5,5,ww-26,hh-26,ti,{kind,tint,rows:5,line:9,bar:62})},{glow:true,one:true}),0,0,0)));return G});
  const cloth=tex('fabric',p.color||'#b8303c'),half=w/2+.14;
  const X=[-1,1].map(s=>part(k,s*half,0,.14,()=>{const n=64,g=new THREE.PlaneGeometry(half+.02,2.02,n,8),q=g.attributes.position;for(let i=0;i<q.count;i++){const u=q.getX(i);q.setXYZ(i,u-s*(half/2),q.getY(i)+1.3,sin(u*34)*.045)}g.computeVertexNormals();put(k,g,cloth,0,0,0,{both:true})}));
  return{anchor:[0,y,.05],radius:1.25,top:2.4,state:'closed',lit:L,light:{color:'#cfeeff',power:1.4,range:5,halo:0,off:[0,0,.9]},
    act:(t,o)=>{const u=clamp(o,0,1);X.forEach((g,i)=>{g.scale.x=lerp(1,.16,u);g.scale.z=lerp(1,1.7,u);g.rotation.z=(i?1:-1)*sin(t*2)*.004});C.forEach((g,i)=>{const s=smooth(clamp((o-.3-i*.11)/.22,0,1));g.scale.setScalar(Math.max(.001,s));g.position.y=y+D[i][1]+sin(t*1.7+i*1.4)*.008*s})}}
}

function crackTable(k,p){
  const c=p.color||'#a5663a',m=W(c,4),leg=W('#6a3a24',1),w=.85,d=.36,h=.74,J=[[.02,-d],[-.07,-.25],[.06,-.15],[-.05,-.04],[.08,.07],[-.03,.17],[.05,.27],[0,d]];
  const legs=(s,ox,oz)=>{for(const z of[-1,1])k.bar([s*(w-.09)-ox,h-.04,z*(d-.07)-oz],[s*(w-.05)-ox,0,z*(d-.05)-oz],.032,leg)};
  const whole=part(k,0,0,0,()=>{k.box(w*2,.05,d*2,m,0,h-.025,0,{wonk:0});k.box(w*2-.16,.08,d*2-.16,W('#8a4f2c',2),0,h-.09,0,{wonk:0});legs(1,0,0);legs(-1,0,0)});
  // Each half turns about the back edge, so the split runs toward the viewer.
  const H=[-1,1].map(s=>part(k,0,0,-d,()=>{const q=J.map(([x,y])=>[x,y-d]);k.cut([...q,[s*w,0],[s*w,-2*d]],.05,m,0,h-.025,0,{rx:-PI/2,tile:1});k.cut([...q.map(([x,y])=>[x+s*.006,y]),[s*w,0],[s*w,-2*d]],.012,'#e8bd84',0,h-.057,0,{rx:-PI/2});legs(s,0,-d)}));
  return{anchor:[0,h,.1],radius:.95,top:h,rests:true,
    act:(t,o)=>{const u=clamp(o,0,1.15),on=u>.02;whole.visible=!on;H.forEach((g,i)=>{const s=i?1:-1;g.visible=on;g.rotation.y=s*u*.2;g.position.x=s*u*.05;g.rotation.z=s*u*.05})}}
}

function houseFront(k,p){
  const c=p.color||'#4f7f9a',trim=P('#f3e6c8'),wd=W(c,9),win_=p.kind==='window',w=3.1,h=2.75,L=[];
  const wall=(a,b,x,y)=>k.box(a,b,.12,wd,x,y,0,{tile:1.2,wonk:0});
  if(win_){const x0=-.62,x1=.62,y0=.72,y1=1.78;wall(w,y0,0,y0/2);wall(w,h-y1,0,(h+y1)/2);wall(w/2+x0,y1-y0,(-w/2+x0)/2,(y0+y1)/2);wall(w/2-x1,y1-y0,(w/2+x1)/2,(y0+y1)/2);
    k.box(1.7,1.5,.02,'#2b2447',0,1.2,-1.1,{wonk:0,cast:false});
    for(const s of[-1,1])k.box(.09,y1-y0+.16,.2,trim,s*.665,(y0+y1)/2,.02,{wonk:0});k.box(1.46,.1,.22,trim,0,y1+.05,.02,{wonk:0});k.pad(1.56,.08,.32,trim,0,y0-.03,.06,{round:.2});
    for(const s of[-1,1]){k.pad(.36,1.06,.05,W('#c8503c',5),s*.92,(y0+y1)/2,.09,{round:.05})}
  }else{wall(w,h,0,h/2);
    k.box(1.02,2.0,.08,trim,0,1.0,.05,{wonk:0});k.pad(.84,1.86,.07,W(p.door||'#a8362c',4),0,.95,.085,{round:.03});for(const y of[.5,1.3])for(const s of[-1,1])k.pad(.28,y>1?.7:.5,.02,W(dark(p.door||'#a8362c',.18),3),s*.19,y,.125,{round:.06});k.ball(.035,sheen(BR),.33,.93,.15,{n:20});
    k.pad(1.5,.1,.6,'#8f8a94',0,.05,.32,{round:.1});dec(k,.6,.28,tex('fabric','#6f8a4a'),0,.104,.36,{rx:-PI/2});
    for(const s of[-1,1]){k.box(.52,.8,.05,trim,s*1.1,1.12,.05,{wonk:0});k.box(.42,.7,.02,'#2b2f52',s*1.1,1.12,.08,{wonk:0});k.box(.03,.7,.03,trim,s*1.1,1.12,.09,{wonk:0});k.box(.42,.03,.03,trim,s*1.1,1.12,.09,{wonk:0})}
    // Name board over the door: dull at night, bright once the porch light snaps on.
    const t=has(p.text)||'XEROX';k.pad(1.72,.5,.07,W('#5a3020',2),0,2.33,.1,{round:.08});
    dec(k,1.6,.4,signMat(t,{aspect:4,bg:'#4a4660',ink:'#8f8aa8',edge:'#6f6a88',font:'slab',lines:1}),0,2.33,.142);
    live(k,()=>L.push(card(k,1.6,.4,art('porch'+t,1280,320,(g,a,b)=>{g.fillStyle='#fff0bd';g.fillRect(0,0,a,b);g.strokeStyle='#c8503c';g.lineWidth=16;g.strokeRect(18,18,a-36,b-36);letters(g,t,a/2,b*.54,a*.84,b*.7,{font:'slab',fill:'#2a1a2e',lines:1})},{glow:true,one:true}),0,2.33,.148)));
    for(const s of[-1,1]){k.rope([[s*.98,2.5,.08],[s*.98,2.62,.2],[s*.9,2.64,.3]],.014,INK);k.cone(.09,.1,M('#4a505c'),s*.9,2.62,.3,{n:22});live(k,()=>L.push(k.ball(.055,shine('#fff2b8',2),s*.9,2.56,.3,{live:true,n:16,cast:false})))}
  }
  for(const s of[-1,1])k.box(.12,h,.16,trim,s*(w/2),h/2,.01,{wonk:0});
  k.box(w+.5,.1,.6,trim,0,h+.03,.1,{wonk:0});k.cut([[-w/2-.35,0],[w/2+.35,0],[w/2-.3,.75],[-w/2+.3,.75]],.12,tex('shingle','#6b3f4a'),0,h+.07,.1,{tile:1});
  for(const s of[-1,1])for(let i=0;i<3;i++)k.ball(.2-.02*i,P('#4f8a4a'),s*(1.05+i*.22),.15+.02*(i%2),.32,{n:16});
  return{anchor:win_?[0,1.25,0]:[0,2.05,.1],radius:win_?1.15:1.2,top:h,state:win_?undefined:'off',lit:L,light:win_?undefined:{color:'#ffd98a',power:4.2,range:6,halo:0,off:[0,.35,.9]},
    act:(t,o,lv)=>{for(const m of L)m.visible=lv>.3}}
}

export default {
  tv_stand:{doc:'low TV cabinet with NO set on it: thick dust and a clean square where the television stood, loose cable swinging; p.text on the plate, p.color; open swings the cable harder',build:tvStand},
  alto:{doc:'1970s research computer for a table top: tall bright screen, keyboard, mouse; by itself the mouse moves and the arrow drags a window across; p.text, p.mouse false leaves the mouse out; on/off',build:alto},
  alto_mouse:{doc:'three-button mouse on its pad, moves in time with the alto prop so a hand can rest on it',build:altoMouse},
  early_mac:{doc:'small beige 1980s computer with windows and a mouse, under a cloth; open whips the cloth away; p.cloth colour or false, p.text',build:earlyMac},
  curtain_screen:{doc:'big stage screen behind red curtains; open parts them and window after window pops up; p.text',build:curtainScreen},
  crack_table:{doc:'wooden table (top .74, 1.7 wide); open splits it down the middle toward the viewer',build:crackTable},
  carried_tv:{doc:'the old TV held against the chest by one hand mark (at who.R with pose hug); p.text',build:(k,p)=>({...storyB.television.build(k,p),grip:[p.gx??0,.66,-.26]})},
  house_front:{doc:'front wall of a house, 3 wide. p.kind door: porch, p.text is the name over the door, dark until on; p.kind window: open window hole people can lean out of',build:houseFront}};
