// Painted skies, drawn once per mood on the graphics chip: a clean gradient, high wisps or a full cloud deck, stars, and cumulus built from
// lit balls (cream tops towards the sun, lilac away from it, flat base). Nothing here changes with time; the dome turns slowly instead.
//  sky: {top, mid, low, lit, body, shade, sun:[x,y,z], glow, clouds, wisps, deck, deckLit, deckDark, stars, haze}   colours '#rrggbb', amounts 0..1
import * as THREE from 'three';
import {FullScreenQuad} from 'three/examples/jsm/postprocessing/Pass.js';
import {gpu,rng,mix} from './util.js';
const W=6144,H=2304,SPAN=.62,N=56,TAU=Math.PI*2,col=c=>new THREE.Color(c);           // the picture covers the dome from the zenith to 21 degrees below the horizon
const noise=`float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
 float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(h1(i),h1(i+vec2(1.,0.)),f.x),mix(h1(i+vec2(0.,1.)),h1(i+vec2(1.,1.)),f.x),f.y);}
 float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<6;i++){s+=a*vn(p);p=mat2(1.6,1.2,-1.2,1.6)*p+17.3;a*=.5;}return s;}
 vec3 dith(vec3 c,vec2 p){return c+(h1(p*.37)-.5)*.004*sqrt(c+.001);}`;
const vs='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',dir=`float az=v.x*6.2831853-1.5707963,el=1.5707963-(1.-v.y)*3.14159265*${SPAN};`;
const BACK=`varying vec2 v;uniform vec3 top,mid,low,glow,sun,lit,deckLit,deckDark;uniform float wisps,deck,stars,seed,glowA;${noise}
 void main(){${dir}vec3 d=vec3(sin(az)*cos(el),sin(el),cos(az)*cos(el));float e=max(el,0.);
 vec3 c=mix(low,mid,smoothstep(0.,.30,e));c=mix(c,top,smoothstep(.16,.95,e));float g=max(dot(d,sun),0.);c=mix(c,glow,clamp((pow(g,6.)*.55+pow(g,40.)*.5)*glowA*(1.-.5*e),0.,1.));
 if(stars>0.){float s=.0125,r=floor(el/s),n=max(3.,floor(cos((r+.5)*s)*6.2831853/s));vec2 q=vec2(az/6.2831853*n,el/s),i=floor(q);float k=h1(i+seed);if(k>1.-.05*stars&&el>.02){vec2 o=vec2(h1(i+3.1),h1(i+7.7))*.6+.2,f=q-i-o;float b=h1(i+11.),l=length(f)*(2.6-b*1.7),x=smoothstep(.17,.03,l)+(b>.9?.5*smoothstep(.035,.0,min(abs(f.x),abs(f.y)))*smoothstep(.42,.05,length(f)):0.);c+=mix(vec3(1.,.93,.78),vec3(.75,.85,1.),h1(i+5.))*x*(.3+.7*b)*smoothstep(.02,.3,el);}}
 vec2 q=d.xz/(max(d.y,0.)+.10);
 if(wisps>0.){vec2 p=mat2(.8,-.6,.6,.8)*q*vec2(.55,1.);float w=fbm(vec2(p.x*.9,p.y*4.2)+seed+fbm(p*1.7+seed)*1.6),m=smoothstep(.42,.72,fbm(p*.8+seed*1.7));c=mix(c,lit,smoothstep(.46,.86,w)*m*wisps*smoothstep(.05,.32,e)*.75);}
 if(deck>0.){vec2 p=q*.62+seed,o=vec2(sun.x,sun.z)*.10;p+=(vec2(fbm(p*1.3),fbm(p*1.3+9.))-.5)*1.1;float n=fbm(p*vec2(1.,1.9)),n2=fbm((p+o)*vec2(1.,1.9)),k=smoothstep(1.02-deck,1.34-deck,n+.25);float l=clamp(.5+(n-n2)*3.4+(.52-n)*1.5,0.,1.);vec3 q3=mix(deckDark,deckLit,smoothstep(.12,.95,l));c=mix(c,mix(q3,low,.75*exp(-e*9.)),k*smoothstep(-.02,.10,el));}
 c=mix(c,low,smoothstep(.02,-.06,el));gl_FragColor=vec4(dith(c,gl_FragCoord.xy),1.);}`;
const CUMU=`varying vec2 v;uniform vec4 P[${N}];uniform vec4 at;uniform vec3 L,lit,body,shade,low;uniform float seed,haze,px;${noise}
 void main(){${dir}float da=mod(az-at.x+3.14159265,6.2831853)-3.14159265;vec2 p=vec2(da*cos(at.y),el-at.y)/at.z;if(abs(p.x)>1.35||p.y<-.25||p.y>1.35)discard;
 vec2 s=p*3.1+seed,b=vec2(fbm(s*2.),fbm(s*2.+31.))-.5;float fine=fbm(p*13.+seed*3.);p+=b*.15+(vec2(fine,fbm(p*13.+seed+5.))-.5)*.05;float y=p.y;if(p.y<.02)p.y=.02+(p.y-.02)*(3.2+1.6*vn(vec2(p.x*7.+seed,3.)));
 float w=0.,e=-1.,tz=0.;vec3 n=vec3(0.);for(int i=0;i<${N};i++){vec4 q=P[i];if(q.w<=0.)continue;vec2 d=p-q.xy;float r=q.w,k=1.-length(d)/r;e=max(e,k*r);if(k>0.){float z=sqrt(max(1.-dot(d,d)/(r*r),0.)),g=exp((q.z+z*r)*24.);n+=g*vec3(d/r,z);w+=g;tz+=g*q.z;}}
 float a=smoothstep(0.,.008+px*1.5+.035*smoothstep(.12,.0,y),e);if(a<.004)discard;n=n/max(w,1e-5);n.xy+=b*.55+(fine-.5)*.34;n=normalize(n+vec3(0.,.0,.05));
 float t=dot(n,L)*.5+.5;t=t*.86+.20*smoothstep(.0,.62,y)-.10*(1.-smoothstep(.0,.16,y))+(fine-.5)*.10;vec3 c=mix(shade,body,smoothstep(.34,.68,t));c=mix(c,lit,smoothstep(.66,.92,t));
 c=mix(c,shade*.94,.55*smoothstep(.10,-.01,y));c=mix(c,low,haze*(1.-.45*smoothstep(.0,.6,y)));gl_FragColor=vec4(dith(c,gl_FragCoord.xy),a);}`;
// Balls of one cumulus in units of its half width: a base row, two to four towers, and small heads on their upper rims.
function heap(r){const P=[],add=(x,y,z,q)=>{if(P.length<N)P.push(new THREE.Vector4(x,y,z,q))},n=2+Math.floor(r()*3),lean=(r()-.5)*.5;
 for(let i=0;i<9;i++){const x=-.82+i*.205+(r()-.5)*.08;add(x,.05+r()*.05,(r()-.5)*.1,(.13+r()*.09)*(1.15-.55*x*x))}
 for(let k=0;k<n;k++){const u=n===1?0:k/(n-1)*2-1,x=u*.5+lean*.4+(r()-.5)*.2,h=(.30+r()*.42)*(1.1-.45*Math.abs(u-lean));for(let j=0;j<7;j++){const v=j/6;add(x+(r()-.5)*.42*(1-v*.75),.10+v*h,(r()-.5)*.22+.05,(.25-.10*v)*(.78+r()*.44))}}
 const big=P.length;while(P.length<N){const q=P[Math.floor(r()*big)],a=Math.PI*(.08+r()*.84),k=.72+r()*.3;add(q.x+Math.cos(a)*q.w*k,q.y+Math.sin(a)*q.w*k,q.z+.04+r()*.1,q.w*(.30+r()*.28))}
 return P}
const kept=new Map();
export function sky(o){const key=JSON.stringify(o);if(kept.has(key)){const t=kept.get(key);kept.delete(key);kept.set(key,t);return t.texture}
 for(const[k,t]of kept){if(kept.size<4)break;t.dispose();kept.delete(k)}                                                   // four skies at most stay in memory
 const R=gpu.r,t=new THREE.WebGLRenderTarget(W,H,{depthBuffer:false,colorSpace:THREE.SRGBColorSpace,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,wrapS:THREE.RepeatWrapping,generateMipmaps:false});kept.set(key,t);if(!R)return t.texture;
 const r=rng(key),lit=o.lit||o.cloud||'#fff6e2',body=o.body||mix(lit,o.top,.16),shade=o.shade||mix(lit,o.top,.45),sun=new THREE.Vector3(...(o.sun||[-6,4,3])).normalize(),sa=Math.atan2(sun.x,sun.z),mat=(f,u,x={})=>new THREE.ShaderMaterial({vertexShader:vs,fragmentShader:f,uniforms:Object.fromEntries(Object.entries(u).map(([k,v])=>[k,{value:v}])),depthTest:false,depthWrite:false,toneMapped:false,...x});
 const old=R.getRenderTarget(),ac=R.autoClear;R.autoClear=false;R.setRenderTarget(t);
 const bg=new FullScreenQuad(mat(BACK,{top:col(o.top),mid:col(o.mid||mix(o.top,o.low,.5)),low:col(o.low),glow:col(o.glow||lit),glowA:o.glow?1:.35,sun,lit:col(lit),deckLit:col(o.deckLit||lit),deckDark:col(o.deckDark||shade),wisps:o.wisps||0,deck:o.deck||0,stars:o.stars||0,seed:r()*40}));bg.render(R);bg.material.dispose();
 const m=mat(CUMU,{P:[],at:new THREE.Vector4(),L:new THREE.Vector3(),lit:col(lit),body:col(body),shade:col(shade),low:col(o.low),seed:0,haze:0,px:0},{transparent:true}),fq=new FullScreenQuad(m),u=m.uniforms,n=o.clouds??1;
 // far, middle and near rows, spread evenly so that every direction shows a few, never a wall of them
 if(n>0)for(const[count,e0,e1,w0,w1,hz]of[[13,.03,.07,.08,.14,.40],[9,.11,.18,.15,.23,.14],[6,.24,.36,.27,.38,.03]]){const c=Math.max(1,Math.round(count*n)),a0=r()*TAU;for(let i=0;i<c;i++){const az=a0+(i+.15+r()*.7)/c*TAU,el=e0+r()*(e1-e0),w=w0+r()*(w1-w0);
  const d=sa-az,l=new THREE.Vector3(Math.sin(d)*Math.cos(Math.asin(sun.y)),Math.max(.45,sun.y)+.2,Math.max(.12,-Math.cos(d)*.8+.25)).normalize();u.P.value=heap(r);u.at.value.set(az,el,w,0);u.L.value.copy(l);u.seed.value=r()*50;u.haze.value=(o.haze??1)*hz;u.px.value=TAU/W/w;
  // only the strip this cloud covers is drawn, twice where it crosses the seam
  const cx=((az+Math.PI/2)/TAU%1+1)%1,hw=w*1.4/Math.cos(el)/TAU,y0=1-(Math.PI/2-(el-w*.3))/(Math.PI*SPAN),y1=1-(Math.PI/2-(el+w*1.4))/(Math.PI*SPAN);t.scissorTest=true;for(const s of[-1,0,1]){const x0=Math.max(0,Math.floor((cx+s-hw)*W)),x1=Math.min(W,Math.ceil((cx+s+hw)*W));if(x1<=x0)continue;t.scissor.set(x0,Math.max(0,Math.floor(y0*H)),x1-x0,Math.ceil((y1-y0)*H));R.setRenderTarget(t);fq.render(R)}}}
 t.scissorTest=false;m.dispose();R.setRenderTarget(old);R.autoClear=ac;return t.texture}
// The dome the picture belongs on: its texture coordinates follow the span above.
export function dome(o){const g=new THREE.SphereGeometry(180,48,100),u=g.attributes.uv;for(let i=0;i<u.count;i++)u.setY(i,Math.max(.002,1-(1-u.getY(i))/SPAN));const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({map:sky(o),side:THREE.BackSide,fog:false,depthWrite:false}));m.layers.set(2);m.renderOrder=-5;return m}
