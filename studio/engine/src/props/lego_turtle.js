// Props for "Who's Pushing This Turtle's Wheelchair?": a box turtle that really walks, its brick frame on four wheels, and three drawings on paper.
// The turtle moves itself: each front foot stays where it lands while the body passes over it, and the wheels turn by exactly the distance rolled.
import * as THREE from 'three';
import {V} from '../kit.js';
import {art,P,sheen,put,dec,part,loft,rgba,dark,light,mix,lerp,smooth,clamp,letters,blotch,INK} from './basics.js';
import {coat,root,eyes,blink} from './animals.js';
const PI=Math.PI,{sin,cos,abs,floor,max,min}=Math,B={wonk:0,vary:.03};
const RW=.115,STEP=.2,HALF=.8;                       // wheel radius, metres per push, seconds per push
const RED='#d8362c',YEL='#f6c22c',BLK='#2b2a33',BLU='#2f7fc8',GRN='#3f9f52',WHT='#f6f1e6';
const plastic=c=>P(c);

// One building brick with round studs on top: n x m studs, stud pitch u. No maker's name on it.
const U=.062;
function brick(k,n,m,c,x,y,z,h=.055){k.pad(n*U-.003,h,m*U-.003,plastic(c),x,y+h/2,z,{round:.1,...B});for(let i=0;i<n;i++)for(let j=0;j<m;j++)k.cyl(U*.29,U*.29,.013,light(c,.08),x+(i-(n-1)/2)*U,y+h+.006,z+(j-(m-1)/2)*U,{n:14,...B})}
// A toy wheel in a live group: ribbed tyre and a yellow hub whose holes and one red pin show that it turns.
function wheel(k,x,y,z,to,r=RW){return part(k,x,y,z,()=>{const w=.085;k.cyl(r,r,w*.8,BLK,0,0,0,{rx:PI/2,n:34,...B});for(const s of[-1,1])k.ring(r-.017,.018,'#38363f',0,0,s*w*.36,{n:34,m:9,...B});
  for(let i=0;i<16;i++){const a=i/16*2*PI;k.box(.014,.022,w*.86,'#45434d',cos(a)*r*.985,sin(a)*r*.985,0,{rz:a+PI/2,...B})}
  for(const s of[-1,1]){k.cyl(r*.62,r*.62,.012,YEL,0,0,s*(w*.44),{rx:PI/2,n:30,...B});for(let i=0;i<6;i++){const a=i/6*2*PI;k.cyl(r*.115,r*.115,.012,i?'#8a6410':RED,cos(a)*r*.4,sin(a)*r*.4,s*(w*.49),{rx:PI/2,n:14,...B})}k.box(r*.3,r*.09,.016,BLK,0,0,s*(w*.52),B);k.box(r*.09,r*.3,.016,BLK,0,0,s*(w*.52),B)}},to)}
const AX=.27,AZ=.485,FY=.255;                                  // axles, track, height of the beams
// The frame as a list of bricks: [studs x, studs z, colour, x, y, z]
const FRAME=[];
for(const s of[-1,1]){FRAME.push([6,1,s>0?RED:YEL,-.19,FY,s*.43],[6,1,s>0?YEL:BLU,.185,FY,s*.43],[4,1,s>0?BLK:RED,0,FY+.056,s*.43],[2,1,s>0?GRN:WHT,-.27,FY+.056,s*.43],[2,1,s>0?BLU:BLK,.27,FY+.056,s*.43]);
  for(const a of[-1,1])FRAME.push([2,1,BLK,a*AX,FY-.056,s*.43],[1,1,a>0?WHT:RED,a*AX,FY-.112,s*.43]);
  FRAME.push([1,4,s>0?BLU:RED,.402,FY,s*.31],[1,4,s>0?YEL:GRN,-.402,FY,s*.31])}
FRAME.push([1,7,RED,.402,FY-.056,0],[1,7,BLK,-.402,FY-.056,0]);
function frame(k,to){const g=k.group(0,0,0,0,{live:true,to}),bricks=FRAME.map(b=>part(k,0,0,0,()=>brick(k,b[0],b[1],b[2],b[3],b[4],b[5]),g)),W=[];
  for(const a of[-1,1])for(const s of[-1,1]){W.push(wheel(k,a*AX,RW,s*AZ,g));part(k,0,0,0,()=>k.cyl(.016,.016,.1,'#9aa2ac',a*AX,RW,s*(AZ-.055),{rx:PI/2,n:12,...B}),g)}
  return{g,bricks,wheels:W}}

// Shell: dark brown plates with yellow rays, the pattern of an eastern box turtle.
const shellMat=()=>art('boxshell',2048,1024,(g,w,h,r)=>{const dk='#4a2a1c',br='#6b3d22',ye='#f2b23a',or='#e88a2a';g.fillStyle='#2f1a14';g.fillRect(0,0,w,h);
  const cell=(x,y,a,b)=>{const pt=(i,f)=>[x+cos(i*PI/3+PI/6)*a*f,y+sin(i*PI/3+PI/6)*b*f];g.save();g.beginPath();for(let i=0;i<6;i++)g.lineTo(...pt(i,.95));g.closePath();g.fillStyle=br;g.fill();g.clip();
    for(let i=0;i<4;i++){g.strokeStyle=rgba(dk,.5);g.lineWidth=5;g.beginPath();for(let j=0;j<=6;j++)g.lineTo(...pt(j,.86-i*.15));g.stroke()}
    const n=9;for(let i=0;i<n;i++){const q=i/n*2*PI+r()*.3,L=.62+r()*.26,c=i%3?ye:or,x2=x+cos(q)*a*L,y2=y+b*.22+sin(q)*b*L;g.strokeStyle=c;g.lineCap='round';g.lineWidth=a*(.1+r()*.07);g.beginPath();g.moveTo(x+cos(q)*a*.2,y+b*.22+sin(q)*b*.2);g.quadraticCurveTo((x+x2)/2+(r()-.5)*a*.16,(y+b*.22+y2)/2,x2,y2);g.stroke()}
    g.fillStyle=ye;g.beginPath();g.ellipse(x,y+b*.22,a*.17,b*.13,0,0,7);g.fill();g.restore()};
  const n=8;for(let i=0;i<n;i++){for(const o of[0,w])if(i===0||!o)cell(i*w/n+o,h*.45,w/n*.6,h*.225);cell((i+.5)*w/n,h*.74,w/n*.6,h*.2);if(i%2===0)cell((i+1)*w/n,h*.13,w/n*1.15,h*.17)}
  for(let i=0;i<22;i++){g.fillStyle='#2f1a14';g.fillRect(i*w/22,h*.885,w/22,h*.115);g.fillStyle=br;g.fillRect(i*w/22+5,h*.895,w/22-10,h*.1);g.fillStyle=i%2?ye:or;g.beginPath();g.ellipse((i+.5)*w/22,h*.945,w/22*.24,h*.026,.3,0,7);g.fill()}},{repeat:true});
const DOME=[[.40,.0],[.412,.02],[.40,.05],[.385,.09],[.36,.155],[.31,.235],[.235,.305],[.14,.348],[.06,.362],[0,.364]];
const skinMat=()=>art('boxskin',512,512,(g,w,h,r)=>{g.fillStyle='#6a4a32';g.fillRect(0,0,w,h);blotch(g,w,r,['#7d583a','#573a28'],26,60,.7);for(let i=0;i<70;i++){g.fillStyle=r()<.6?'#f2a832':'#f0742c';g.beginPath();g.ellipse(r()*w,r()*h,9+r()*15,7+r()*9,r()*3,0,7);g.fill()}},{repeat:true});
// distance rolled by the moment t, and where every foot is: planted feet stay on the spot, the others swing forward
const eased=f=>lerp(f,smooth(f),.75);
const rolled=u=>STEP*(floor(u)+eased(u-floor(u)));
function footAt(u,odd){const i=floor(u),f=u-i,q=eased(f);if((((i+odd)%2)+2)%2===0)return[STEP*(.5-q),0,q];const s=smooth(clamp(f*1.12));return[STEP*(s-.5),sin(PI*clamp(f*1.12))**.8,-1]}

function turtle(k,p){
  const inFrame=!!p.frame,lift=inFrame?.215:.125,pace=p.pace??1,ph=p.phase??.25,skin=skinMat(),R=k.group(0,0,0,p.left?PI:0),out={};
  k.into(R,()=>{
    const go=k.group(0,0,0,0,{live:true}),fr=inFrame?frame(k,go):null,body=k.group(0,0,0,0,{live:true,to:go});
    part(k,0,lift,0,()=>{const g=new THREE.LatheGeometry(DOME.map(q=>new THREE.Vector2(...q)),64),v=g.attributes.uv,q=g.attributes.position;for(let i=0;i<v.count;i++)v.setY(i,q.getY(i)/.364);g.scale(1.03,1,.94);put(k,g,shellMat(),0,0,0);
      const pl=new THREE.LatheGeometry([[0,-.03],[.3,-.03],[.345,-.012],[.385,.018],[.4,.03]].map(q=>new THREE.Vector2(...q)),48);pl.scale(1.02,1,.9);put(k,pl,P('#e6c274'),0,0,0)},body);
    const head=part(k,.35,lift+.085,0,()=>{loft(k,[[-.12,-.03,0,.06],[-.02,-.01,0,.062],[.06,.035,0,.058],[.11,.075,0,.075,.072],[.17,.09,0,.092,.086],[.235,.075,0,.074,.074],[.275,.055,0,.035,.045],[.285,.045,0,.001]],skin,{n:30,m:22});k.cone(.022,.05,'#e0a844',.279,.036,0,{rz:PI*.86,n:12,...B});for(const q of[-1,1])k.ball(.006,INK,.279,.072,q*.017,{n:8,...B})},body);
    const E=eyes(k,head,.185,.118,.056,.04,p.left?-1:1),J=part(k,.17,.03,0,()=>loft(k,[[0,0,0,.02,.045],[.05,-.008,0,.024,.05],[.095,.002,0,.012,.03],[.105,.004,0,.001]],'#e0a844'),head);
    const tail=part(k,-.38,lift+.03,0,()=>k.cone(.028,.11,'#6a4a32',-.05,-.012,0,{rz:PI/2+.25,n:12,...B}),body);
    // legs: shoulder on the body, foot on the ground
    const legs=[[1,1,0],[1,-1,1],[-1,1,1],[-1,-1,0]].map(([f,s,odd])=>{const S=V(f>0?.27:-.27,lift+.035,s*.235),F0=V(f>0?.44:-.375,.0,s*(f>0?.315:.3));
      const leg=part(k,S.x,S.y,S.z,()=>loft(k,[[0,.1,0,.05],[0,0,0,.078],[.02,-.45,0,.066],[.01,-.85,0,.058],[0,-1.02,0,.03]],skin,{n:18,m:14}),body);
      const foot=part(k,F0.x,0,F0.z,()=>{k.ball(.066,skin,.012,.036,0,{s:[1.3,.62,1.08],n:20});for(const d of[-.04,-.014,.014,.04])k.cone(.0125,.05,'#f4e6c2',.095-abs(d)*.35,.018,d,{rz:-PI/2-.2,n:8,...B})},body);return{f,s,odd,S,F0,leg,foot}});
    // a dry leaf that one front foot presses flat: p.leaf = the push (counted from the start) with which that foot comes down
    let leaf=null;if(p.leaf!=null){const n=p.leaf,s=((n+0)%2+2)%2===0?1:-1,X=STEP*n+.44+STEP*.5;leaf=part(k,X+.03,.004,s*.315,()=>{const N=22,pts=[];for(let i=0;i<N;i++){const a=i/N*2*PI,q=.15*(1+.2*sin(a*5+.7))*(1-.2*cos(a));pts.push([cos(a)*q,sin(a)*q*.72])}const sh=new THREE.Shape(pts.map(a=>new THREE.Vector2(...a))),g=new THREE.ShapeGeometry(sh);g.rotateX(-PI/2);const q=g.attributes.position;for(let i=0;i<q.count;i++)q.setY(i,.5*(q.getX(i)**2+q.getZ(i)**2)*3.4);g.computeVertexNormals();put(k,g,P('#e07a2a',{both:true}),0,.004,0,{both:true});for(const a of[-.6,0,.6])k.bar([-.1,.012,0],[.09*cos(a),.03,.09*sin(a)],.0035,'#8a3f16',B);k.bar([-.1,.012,0],[-.2,.05,.02],.005,'#8a3f16',B)});leaf.userData.n=n;leaf.userData.up=u=>smooth(clamp((n-u)/.16+.35))}
    out.act=(t,o,lv)=>{const u=ph+t*pace/HALF,d=rolled(u)-rolled(ph),w=p.walk===false?0:1,U0=w?u:ph,D=w?d:0;go.position.x=D+(p.x0||0);
      if(fr)fr.wheels.forEach(q=>q.rotation.z=-(D+rolled(ph))/RW);
      const f=U0-floor(U0),push=sin(PI*f);body.position.y=.006*push-(inFrame?0:.004);body.rotation.z=inFrame?0:.018*sin(PI*2*f);body.rotation.x=inFrame?0:.03*sin(PI*U0);
      for(const L of legs){const q=footAt(U0,L.odd),x=L.F0.x+q[0]*(L.f>0?1:.85),y=q[1]*(L.f>0?.085:.05);L.foot.position.set(x,y-body.position.y,L.F0.z);L.foot.rotation.z=q[2]<0?.35*sin(PI*2*clamp(f*1.12)):-.0;L.foot.rotation.y=-L.s*.22;
        const dx=x-.01-L.S.x,dy=y+.045-body.position.y-L.S.y,dz=L.F0.z-L.S.z,l=Math.hypot(dx,dy,dz);L.leg.quaternion.setFromUnitVectors(V(0,-1,0),V(dx/l,dy/l,dz/l));L.leg.scale.set(1,l,1)}
      head.position.x=.35+.03*push;head.rotation.set(0,-(p.left?-1:1)*(p.turn??.3)-.1*sin(t*.9),.05*sin(PI*2*f)+.03);J.rotation.z=-.05-.35*clamp(o);tail.rotation.y=.3*sin(t*2.1);blink(E,t,2.9,.9);
      if(leaf){leaf.position.x=X0(leaf)+(p.x0||0);const up=leaf.userData.up(U0);leaf.scale.y=.12+.88*up}};
    const X0=l=>l.userData.x??(l.userData.x=l.position.x-rolled(ph))});
  return{anchor:[0,.33,0],radius:.55,top:lift+.37,act:out.act,travel:t=>p.walk===false?0:(p.left?-1:1)*STEP*t*pace/HALF}}

// ---- drawings on paper ----
const paper=(key,w,h,fn)=>art('sheet'+key,1024,Math.round(1024*h/w),(g,W,H,r)=>{g.fillStyle='#fbf3df';g.fillRect(0,0,W,H);blotch(g,W,r,['#f5e9cb','#fffaf0'],18,120,.5);g.strokeStyle='rgba(120,150,170,.18)';g.lineWidth=2;for(let y=40;y<H;y+=46){g.beginPath();g.moveTo(0,y);g.lineTo(W,y);g.stroke()}fn(g,W,H,r)},{one:true});
// A line that draws itself: flat ribbon along points, shown up to the share u. Returns {set(u), at(u)}.
function line(k,pts,w,c,z,to){const cu=new THREE.CatmullRomCurve3(pts.map(p=>V(p[0],p[1],z)),false,'catmullrom',.15),n=max(24,pts.length*10),A=[],I=[];for(let i=0;i<=n;i++){const p=cu.getPointAt(i/n),t=cu.getTangentAt(i/n),q=w*(.8+.2*sin(i*.9));A.push(p.x-t.y*q/2,p.y+t.x*q/2,z,p.x+t.y*q/2,p.y-t.x*q/2,z);if(i<n){const a=i*2;I.push(a,a+1,a+2,a+1,a+3,a+2)}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(A,3));g.setIndex(I);const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({color:c,side:THREE.DoubleSide}));m.userData.live=true;m.frustumCulled=false;(to||k.g).add(m);return{set:u=>{const q=floor(clamp(u)*n);m.visible=q>0;g.setDrawRange(0,q*6)},at:u=>cu.getPointAt(clamp(u)),m}}
const sheetOn=(k,w,h,mat,y)=>{k.box(w+.09,h+.09,.03,P('#b98350'),0,y,-.02,B);dec(k,w,h,mat,0,y,.002);for(const s of[-1,1])k.ball(.02,RED,s*(w/2-.05),y+h/2-.05,.012,{n:14,...B})};
// side view of the turtle, facing right; s = scale in canvas pixels, (x,y) = ground point under its middle
function sideTurtle(g,x,y,s,lift=0,o={}){const e=(a,b,rx,ry,r=0)=>{g.beginPath();g.ellipse(x+a*s,y-b*s-lift*s,rx*s,ry*s,r,0,7);g.fill();if(o.line){g.strokeStyle=INK;g.lineWidth=o.line;g.stroke()}},L=o.line;g.fillStyle=o.skin||'#8a6242';
  for(const[a,b]of[[.36,.5],[-.34,-.42]]){g.beginPath();g.moveTo(x+a*s-.07*s,y-lift*s-.12*s);g.lineTo(x+a*s+.09*s,y-lift*s-.12*s);g.lineTo(x+b*s+.09*s,y);g.lineTo(x+b*s-.05*s,y);g.closePath();g.fill();if(L){g.strokeStyle=INK;g.lineWidth=L;g.stroke()}}
  g.beginPath();g.moveTo(x-.4*s,y-lift*s-.1*s);g.lineTo(x-.56*s,y-lift*s-.04*s);g.lineTo(x-.4*s,y-lift*s-.05*s);g.fill();e(.56,.24,.13,.09,-.25);e(.42,.16,.12,.06,-.4);
  g.fillStyle=o.shell||'#8a5230';g.beginPath();g.moveTo(x-.46*s,y-lift*s-.05*s);g.bezierCurveTo(x-.44*s,y-lift*s-.34*s,x-.2*s,y-lift*s-.46*s,x,y-lift*s-.46*s);g.bezierCurveTo(x+.2*s,y-lift*s-.46*s,x+.44*s,y-lift*s-.34*s,x+.46*s,y-lift*s-.05*s);g.quadraticCurveTo(x,y-lift*s+.012*s,x-.46*s,y-lift*s-.05*s);g.closePath();g.fill();if(L){g.strokeStyle=INK;g.lineWidth=L;g.stroke()}
  if(o.rays){g.strokeStyle='#f2b23a';g.lineCap='round';g.lineWidth=.018*s;for(const[a,b]of[[-.24,.2],[.0,.24],[.24,.2]])for(let i=0;i<7;i++){const q=i/7*2*PI;g.beginPath();g.moveTo(x+(a+cos(q)*.03)*s,y-lift*s-(b+sin(q)*.03)*s);g.lineTo(x+(a+cos(q)*.09)*s,y-lift*s-(b+sin(q)*.1)*s);g.stroke()}}
  g.fillStyle='#fff';g.beginPath();g.arc(x+.6*s,y-lift*s-.27*s,.026*s,0,7);g.fill();g.fillStyle=INK;g.beginPath();g.arc(x+.607*s,y-lift*s-.27*s,.014*s,0,7);g.fill()}

// The shell from below, with the breaks drawn in one after the other (act open), and the ground line under a small side view.
function shellUnder(k,p){const w=.98,h=1.42,y=.8,oy=.98;   // centre of the big drawing
  sheetOn(k,w,h,paper('under',w,h,(g,W,H)=>{const s=W/w,cx=W/2,cy=(y+h/2-oy)*s,E=(x,yy,a,b,r,c)=>{g.fillStyle=c;g.beginPath();g.ellipse(cx+x*s,cy+yy*s,a*s,b*s,r,0,7);g.fill();g.strokeStyle=INK;g.lineWidth=7;g.stroke()};
    for(const q of[-1,1]){E(q*.33,-.27,.075,.13,q*.75,'#8a6242');E(q*.31,.29,.07,.115,-q*.7,'#8a6242')}E(0,-.42,.085,.115,0,'#8a6242');g.fillStyle='#e0a844';g.beginPath();g.ellipse(cx,cy-.49*s,.03*s,.025*s,0,0,7);g.fill();E(0,.4,.022,.06,0,'#8a6242');
    E(0,0,.325,.385,0,'#6b3d22');E(0,0,.265,.335,0,'#efcf86');
    g.strokeStyle='#a8793c';g.lineWidth=6;const L=(a,b,c,d)=>{g.beginPath();g.moveTo(cx+a*s,cy+b*s);g.lineTo(cx+c*s,cy+d*s);g.stroke()};L(0,-.33,0,.33);for(const[b,a]of[[-.2,.21],[-.07,.258],[.08,.258],[.21,.205]])L(-a,b,a,b);
    // small side view resting on the ground
    const gy=(y+h/2-.215)*s;sideTurtle(g,cx,gy,.36*s,.0,{line:5,rays:1})}),y);
  const Z=.008,at=(a,b)=>[a,oy-b],CR=[[[-.2,-.2],[-.13,-.13],[-.09,-.15],[-.03,-.06],[.03,-.075],[.1,.02],[.16,.01],[.22,.09]],[[-.03,-.06],[-.06,.02],[-.02,.08],[-.06,.16],[-.03,.25]],[[.1,.02],[.075,.1],[.13,.16],[.11,.24]],[[-.09,-.15],[-.05,-.22],[-.08,-.29]],[[-.06,.02],[-.14,.04],[-.2,.1]]],
    C=CR.map((c,i)=>line(k,c.map(a=>at(...a)),i?.0125:.0165,'#b3201c',Z)),G=line(k,[[-.42,.213],[0,.2145],[.42,.213]],.013,'#2f63b8',Z);
  const T=[[0,.42],[.36,.62],[.5,.74],[.6,.8],[.66,.9]];
  return{anchor:[0,.8,.02],radius:.78,top:1.55,act:(t,o)=>{const u=clamp(o);C.forEach((c,i)=>c.set((u-T[i][0])/(T[i][1]-T[i][0])));G.set(p.ground===false?0:(u-.78)/.22)}}}

// Turtle outline with the frame and wheels: one pencil line. Shared by the sketch and the brick build, so the two shots match.
const OUT=[[-.44,.2],[-.44,.27],[-.2,.275],[.1,.27],[.42,.275],[.43,.2],[.34,.2],[.36,.1],[.29,.03],[.2,.05],[.17,.13],[.21,.2],[0,.195],[-.17,.2],[-.13,.11],[-.2,.03],[-.29,.04],[-.33,.13],[-.28,.2],[-.44,.2]];
const page=()=>paper('sketch',1.16,.9,(g,W,H,r)=>{const s=W/1.16;sideTurtle(g,W/2,H-.13*s,.92*s,.1,{skin:'#c9b699',shell:'#b39a7c'});g.strokeStyle='rgba(70,60,60,.55)';g.lineWidth=4;g.beginPath();g.moveTo(.06*s,H-.125*s);g.lineTo(W-.06*s,H-.128*s);g.stroke()});
const PY=.62;const onPage=([a,b])=>[a*1.0,PY-.45+.12+b*.98];
function sketch(k,p){sheetOn(k,1.16,.9,page(),PY);const L=line(k,OUT.map(onPage),.014,'#2b3f7a',.008),pen=part(k,0,0,0,()=>{k.cyl(.02,.02,.42,YEL,0,.29,0,{n:6,...B});k.cone(.02,.06,'#f0d2a0',0,.05,0,{rx:PI,n:6,...B});k.cone(.008,.022,'#2b3f7a',0,.028,0,{rx:PI,n:8,...B});k.cyl(.021,.021,.03,'#c8ccd2',0,.51,0,{n:12,...B});k.cyl(.021,.021,.04,'#e88a86',0,.545,0,{n:12,...B})});
  return{anchor:[0,PY,.02],radius:.62,top:PY+.5,act:(t,o)=>{const u=clamp(o);L.set(u);const q=L.at(u);pen.position.set(q.x,q.y,.012);pen.rotation.set(.75,.0,-.62+.05*sin(t*17)*(u>0&&u<1?1:0));pen.visible=p.pencil!==false}}}
// The same page behind real bricks that fly in and follow the pencil line; the last one snaps home when open = 1.
function build(k,p){sheetOn(k,1.16,.9,page(),PY);line(k,OUT.map(onPage),.014,'#2b3f7a',.006).set(1);const L=[],s=.98,Y=v=>PY-.45+.12+v*s,add=(x,y,c,n)=>L.push([x,y,c,n]);
  [[-.35,RED],[-.165,YEL],[.02,BLU],[.205,RED],[.36,GRN]].forEach(([x,c],i)=>add(x,.2,c,i===4?2:3));for(const x of[-.23,.265])add(x,.142,BLK,1);[[-.26,YEL],[.0,WHT],[.25,BLK]].forEach(([x,c])=>add(x,.258,c,3));
  const G=L.map(([x,y,c,n],i)=>part(k,0,0,0,()=>brick(k,n,2,c,0,-.0275,.075))),W=[-.23,.265].map(x=>wheel(k,0,0,0,undefined,.105)),all=[...W.map((g,i)=>[g,[-.23,.265][i],Y(.085),.12,i]),...G.map((g,i)=>[g,L[i][0],Y(L[i][1])+.0275,0,i+2])],N=all.length;
  return{anchor:[0,PY,.05],radius:.62,top:PY+.5,act:(t,o)=>{const u=clamp(o)*1.0001;all.forEach(([g,x,y,z,i])=>{const a=i/N*.86,q=smooth(clamp((u-a)/.14)),S=i%2?1:-1;g.visible=q>0;g.position.set(x+S*(1-q)*.7,y+(1-q)*(.55+.1*(i%3)),z+(1-q)*.5);g.rotation.set((1-q)*1.2,(1-q)*S*1.6,(1-q)*S)})}}}

const emptyFrame=(k,p)=>{const f=frame(k,k.g);if(p.leaf)for(const[x,z,c,r]of[[.1,.12,'#7dbb4a',.4],[-.16,-.05,'#94cf58',1.9],[.02,-.2,'#6aa83e',3.1]])part(k,x,.012,z,()=>{k.ball(.075,c,0,0,0,{s:[1.3,.12,.7],n:14,...B});k.bar([-.09,.008,0],[.09,.012,0],.004,dark(c,.35),B)}).rotation.y=r;return{anchor:[0,.2,0],radius:.5,top:.38,act:t=>f.wheels.forEach(q=>q.rotation.z=-(p.turn??1.1))}};
// A point with nothing in it, for the lens to aim at or to follow (act slide).
const aim=(k,p)=>({anchor:[0,p.h??.2,0],radius:p.r??.2,top:null,travel:p.follow?t=>STEP*t*(p.pace??1)/HALF:null});

export default{
 box_turtle:{doc:'eastern box turtle that walks to the right by itself, .25 m a second; p.frame:true = in its brick frame on four wheels; p.phase 0..2 = where the step begins (even = left front foot plants), p.pace, p.walk:false = stands, p.left, p.x0 = start offset, p.turn = head toward the lens, p.leaf = number of the push whose front foot presses a dry leaf; open = mouth',build:turtle},
 brick_frame:{doc:'the empty brick frame on four toy wheels; p.leaf:true = fresh green leaves lie in it',build:emptyFrame},
 shell_under:{doc:'drawing of a turtle shell from below; open = hairline breaks are traced and a line marks the ground (use for:2.5)',build:shellUnder},
 turtle_sketch:{doc:'sheet with a small turtle; open = a pencil draws a wheeled frame around it (use for:2.5)',build:sketch},
 brick_build:{doc:'the same sheet; open = bright bricks and wheels fly in and follow the pencil line (use for:2)',build:build},
 aim:{doc:'nothing to see: a point for the lens; p.r = how much around it is shown, p.h = height; p.follow:true keeps up with a box_turtle of the same p.pace; act slide moves it',build:aim}};
