// Finishing passes, ported from the kit's main_template.js and extended:
//   colour -> normals + depth -> contact shading -> ink and world grade -> depth of field -> motion blur, glow, transitions.
// Character cards are never lit, inked or graded here: faces stay pure white in every scene (rule 20). Only the world gets the light and the grade.
import * as THREE from 'three';
import {FullScreenQuad} from 'three/examples/jsm/postprocessing/Pass.js';
const vs='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
const depthFn='uniform float near,far;float lin(float d){return near*far/(far-d*(far-near));}';
const quad=(u,f)=>new FullScreenQuad(new THREE.ShaderMaterial({uniforms:Object.fromEntries(Object.entries(u).map(([k,v])=>[k,{value:v}])),vertexShader:vs,fragmentShader:f,depthTest:false,depthWrite:false}));
const V2=(x=0,y=0)=>new THREE.Vector2(x,y),V3=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
const isCard='bool isCard(float a){return a>.25&&a<.75;}';
export class Post{
 constructor(r){this.r=r;
  this.ao=quad({geo:null,dep:null,px:V2(),near:.1,far:100,tan2:V2(),rad:.42,amt:1},`varying vec2 v;uniform sampler2D geo,dep;uniform vec2 px,tan2;uniform float rad,amt;${depthFn}${isCard}
   vec3 at(vec2 u){float z=lin(texture2D(dep,u).x);return vec3((u*2.-1.)*tan2*z,-z);}
   void main(){vec4 g=texture2D(geo,v);if(g.a<.75){gl_FragColor=vec4(1.);return;}vec3 p=at(v),n=normalize(g.rgb*2.-1.);float ang=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2832,rr=min(rad/(tan2.y*2.*-p.z),.16),s=0.;
   for(int i=0;i<14;i++){float f=(float(i)+.5)/14.,a=ang+f*6.2832*3.;vec2 u=v+vec2(cos(a)*px.x/px.y,sin(a))*rr*f;vec3 d=at(u)-p;float l=dot(d,d);s+=max(0.,dot(d,n)-.012*-p.z*.12)/(l+.004)*step(l,rad*rad*2.2);}
   float o=clamp(1.-s*.052*amt,0.,1.);gl_FragColor=vec4(vec3(mix(1.,o,1.-smoothstep(22.,60.,-p.z))),1.);}`);
  this.ink=quad({col:null,geo:null,dep:null,ao:null,px:V2(),near:.1,far:100,w:1,fogD:.02,exp:1,sat:1.1,gain:V3(1,1,1),lift:V3(),aoc:V3(.30,.16,.20),amt:1},`varying vec2 v;uniform sampler2D col,geo,dep,ao;uniform vec2 px;uniform float w,fogD,exp,sat,amt;uniform vec3 gain,lift,aoc;${depthFn}${isCard}
   float n2(vec2 p){return sin(p.x*37.+sin(p.y*23.)*2.)*.5+sin(p.y*41.+p.x*11.)*.5;}
   vec3 shoulder(vec3 x){const float t=.62;return mix(x,t+(1.-t)*(1.-exp2(-(x-t)/(1.-t)*1.4427)),step(t,x));}
   void main(){vec4 c=texture2D(col,v);float me=texture2D(geo,v).a;if(isCard(me)){gl_FragColor=vec4(min(c.rgb,vec3(1.)),1.);return;}
   vec2 u=v+vec2(n2(v*1.7),n2(v.yx*1.9+3.))*px*w*.5;vec4 g0=texture2D(geo,u);float d0=lin(texture2D(dep,u).x),far0=smoothstep(5.,30.,d0);
   float e=0.,en=0.,W=w*mix(1.25,.62,far0);vec3 n0=g0.rgb*2.-1.;
   for(int i=0;i<8;i++){float a=float(i)*.7853982;vec2 o=vec2(cos(a),sin(a))*px*W;vec4 s=texture2D(geo,u+o);if(isCard(s.a))continue;float ds=lin(texture2D(dep,u+o).x),dm=lin(texture2D(dep,u-o).x);
    e=max(e,smoothstep(.012,.05,(ds+dm-2.*d0)/d0));                        // the near side of a depth step
    if(s.a>.75&&g0.a>.75)en=max(en,smoothstep(.30,.80,length(s.rgb-g0.rgb)*2.)*(1.-smoothstep(12.,30.,d0)));}
   float a4=0.;for(int i=0;i<4;i++)a4+=texture2D(ao,v+(vec2(float(i-(i/2)*2),float(i/2))*2.-1.)*px*1.5).r;a4*=.25;
   vec3 x=c.rgb*mix(aoc,vec3(1.),me>.75?a4:1.)*exp;x=shoulder(x);float l=dot(x,vec3(.3,.59,.11));x=max(mix(vec3(l),x,sat),0.)*gain+lift*(1.-l);
   float fade=exp2(-fogD*fogD*d0*d0*1.9)*mix(1.,.5,smoothstep(10.,40.,d0)),k=clamp(max(e,en*.72),0.,1.)*fade*amt;
   gl_FragColor=vec4(mix(x,vec3(.014,.007,.009),k*.95),1.);}`);
  this.dof=quad({col:null,dep:null,px:V2(),near:.1,far:100,focus:3,ap:0,maxr:10},`varying vec2 v;uniform sampler2D col,dep;uniform vec2 px;uniform float focus,ap,maxr;${depthFn}
   float coc(vec2 u){float d=lin(texture2D(dep,u).x),s=(d-focus)/d;s=sign(s)*max(0.,abs(s)-.09);return clamp(abs(s)*ap*(s<0.?1.35:1.),0.,1.)*maxr;}
   void main(){vec3 a=texture2D(col,v).rgb;if(ap<.01){gl_FragColor=vec4(a,1.);return;}float c0=coc(v),w=1.,d0=lin(texture2D(dep,v).x);
   for(int i=1;i<44;i++){float f=float(i),r=sqrt(f/44.)*maxr,t=f*2.39996;vec2 u=v+vec2(cos(t),sin(t))*r*px;float c=coc(u),d=lin(texture2D(dep,u).x);if(d>d0)c=min(c,c0*1.6);float k=smoothstep(r-1.5,r+1.5,c);a+=texture2D(col,u).rgb*k;w+=k;}
   gl_FragColor=vec4(a/w,1.);}`);
  const srgb='vec3 enc(vec3 c){c=clamp(c,0.,1.);return mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c));}';
  this.hot=quad({col:null,px:V2()},`varying vec2 v;uniform sampler2D col;uniform vec2 px;${srgb}void main(){vec3 c=vec3(0.);for(int x=0;x<2;x++)for(int y=0;y<2;y++)c+=max(enc(texture2D(col,v+(vec2(x,y)-.5)*px*2.).rgb)-.5,0.)*2.;gl_FragColor=vec4(c*.25,1.);}`);
  this.blur=quad({col:null,dir:V2()},`varying vec2 v;uniform sampler2D col;uniform vec2 dir;void main(){vec3 c=vec3(0.);float w=0.;for(int i=-9;i<=9;i++){float f=float(i),k=exp(-f*f/50.);c+=texture2D(col,v+dir*f).rgb*k;w+=k;}gl_FragColor=vec4(c/w,1.);}`);
  this.out=quad({col:null,dep:null,hot:null,px:V2(),near:.1,far:100,unproj:new THREE.Matrix4(),prev:new THREE.Matrix4(),mb:0,glow:.4,fade:0,flash:0,flashc:V3(1,1,1),iris:-1,at:V2(.5,.5),asp:1,flip:0,seed:0,vig:.2,mixk:0,mode:0,dir:1,old:null},`varying vec2 v;uniform sampler2D col,dep,hot,old;uniform vec2 px,at;uniform mat4 unproj,prev;uniform float mb,glow,fade,flash,iris,asp,flip,seed,vig,mixk,dir;uniform vec3 flashc;uniform int mode;${srgb}
   float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
   void main(){vec2 u=v;if(flip>.5)u.y=1.-u.y;vec3 c;if(mb>0.){vec4 p=unproj*vec4(u*2.-1.,texture2D(dep,u).x*2.-1.,1.);p/=p.w;vec4 q=prev*p;vec2 vel=(u-(q.xy/q.w*.5+.5))*mb;float l=length(vel);if(l>.09)vel*=.09/l;c=vec3(0.);if(l>.0012){for(int i=0;i<14;i++)c+=texture2D(col,u+vel*(float(i)/13.-.5)).rgb;c/=14.;}else c=texture2D(col,u).rgb;}else c=texture2D(col,u).rgb;
   c=enc(c);vec3 g=texture2D(hot,u).rgb*glow;c=1.-(1.-c)*(1.-g);vec2 q=u-.5;c*=1.-dot(q,q)*vig*1.7;c+=(h(floor(u/px/1.5)+seed)-.5)*.012;
   if(iris>=0.){float d=length((u-at)*vec2(asp,1.));c*=1.-smoothstep(iris-.004,iris+.004,d);}
   c=mix(c,flashc,flash)*(1.-fade);
   if(mode==1){vec3 o=texture2D(old,u).rgb;c=mix(o,c,mixk);}                                                     // moving dissolve
   else if(mode==2){vec3 o=texture2D(old,u).rgb;float x=(dir>0.?u.x:1.-u.x)+sin(u.y*5.)*.012,e=mixk*1.9-.45,b=smoothstep(e-.40,e-.34,x)*(1.-smoothstep(e+.02,e+.08,x));c=x<e-.2?c:o;c=mix(c,vec3(.10,.065,.055)*(1.+.5*sin(x*46.)),b);} // something dark passes close to the lens
   else if(mode==3){vec3 o=texture2D(old,u).rgb;float r=mixk*mixk*1.35,d=length((u-at)*vec2(asp,1.));vec3 rim=vec3(.05,.03,.035);c=mix(c,rim,smoothstep(r-.03,r-.012,d));c=mix(c,o,smoothstep(r-.004,r+.004,d));}                    // look-through circle
   gl_FragColor=vec4(c,1.);}`);
  this.hud=quad({t:null,flip:0},'varying vec2 v;uniform sampler2D t;uniform float flip;void main(){vec2 u=v;if(flip>.5)u.y=1.-u.y;gl_FragColor=texture2D(t,u);}');this.hud.material.transparent=true;this.normal=new THREE.MeshNormalMaterial({side:THREE.DoubleSide})}
 size(w,h,ss=1){this.w=w;this.h=h;const W=Math.round(w*ss),H=Math.round(h*ss);if(this.W===W&&this.H===H)return;this.W=W;this.H=H;this.free();const o={type:THREE.HalfFloatType,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,depthBuffer:false},b={...o,type:THREE.UnsignedByteType};
  this.a=new THREE.WebGLRenderTarget(W,H,{...o,depthBuffer:true,samples:4});this.b=new THREE.WebGLRenderTarget(W,H,o);this.c=new THREE.WebGLRenderTarget(W,H,o);this.g=new THREE.WebGLRenderTarget(W,H,{type:THREE.UnsignedByteType,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter,depthTexture:new THREE.DepthTexture(W,H,THREE.UnsignedIntType)});
  this.o=new THREE.WebGLRenderTarget(W>>1,H>>1,b);this.h0=new THREE.WebGLRenderTarget(W>>2,H>>2,b);this.h1=new THREE.WebGLRenderTarget(W>>2,H>>2,b);this.old=new THREE.WebGLRenderTarget(W,H,b)}
 free(){for(const k of['a','b','c','g','o','h0','h1','old'])this[k]?.dispose?.()}
 pass(p,u,to){for(const k in u){const m=p.material.uniforms[k];if(!m)continue;const x=u[k];m.value?.copy&&(x?.isVector2||x?.isVector3||x?.isMatrix4)?m.value.copy(x):m.value=x}this.r.setRenderTarget(to);p.render(this.r)}
 // s: {scene, cam, prev, look} from the stage; o: {flip, seed, hud, toOld, mix}
 render(s,o={}){const r=this.r,{scene,cam}=s,L=s.look,px=V2(1/this.W,1/this.H),k=Math.min(this.W,this.H)/1080,nf={near:cam.near,far:cam.far};
  r.toneMapping=THREE.NoToneMapping;cam.layers.enableAll();r.setRenderTarget(this.a);r.setClearColor(0,1);r.clear();r.render(scene,cam);
  const fog=scene.fog,au=r.shadowMap.autoUpdate;scene.fog=null;r.shadowMap.autoUpdate=false;r.setRenderTarget(this.g);r.setClearColor(0,0);r.clear();cam.layers.set(0);scene.overrideMaterial=this.normal;r.render(scene,cam);scene.overrideMaterial=null;r.autoClear=false;cam.layers.set(1);s.cards(true);r.render(scene,cam);s.cards(false);r.autoClear=true;cam.layers.enableAll();scene.fog=fog;r.shadowMap.autoUpdate=au;
  const ty=Math.tan(cam.fov*Math.PI/360),geo=this.g.texture,dep=this.g.depthTexture;this.pass(this.ao,{geo,dep,px:V2(2/this.W,2/this.H),tan2:V2(ty*cam.aspect,ty),rad:L.aoRadius||.45,amt:L.ao??1,...nf},this.o);
  this.pass(this.ink,{col:this.a.texture,geo,dep,ao:this.o.texture,px,w:(L.ink||1.7)*k,fogD:L.fogD,exp:L.exp,sat:L.sat,gain:L.gain,lift:L.lift,amt:1,...nf},this.b);let last=this.b;
  if(L.ap>.01){this.pass(this.dof,{col:this.b.texture,dep,px,focus:L.focus,ap:L.ap,maxr:17*k,...nf},this.c);last=this.c}
  this.pass(this.hot,{col:last.texture,px},this.h0);this.pass(this.blur,{col:this.h0.texture,dir:V2(1/this.h0.width,0)},this.h1);this.pass(this.blur,{col:this.h1.texture,dir:V2(0,1/this.h0.height)},this.h0);
  const un=cam.projectionMatrix.clone().multiply(cam.matrixWorldInverse).invert(),m=o.mix;
  this.pass(this.out,{col:last.texture,dep,hot:this.h0.texture,px,unproj:un,prev:s.prev,mb:L.mb??1,glow:L.glow??.4,fade:L.fade||0,flash:L.flash||0,iris:L.iris??-1,at:L.at||V2(.5,.5),asp:this.w/this.h,flip:o.toOld?0:o.flip||0,seed:o.seed||0,vig:L.vig??.2,mode:m?m.mode:0,mixk:m?m.k:0,dir:m?m.dir:1,old:m?this.old.texture:null,...nf},o.toOld?this.old:null);
  if(!o.toOld&&o.hud){this.hud.material.uniforms.t.value=o.hud;this.hud.material.uniforms.flip.value=o.flip||0;r.autoClear=false;this.hud.render(r);r.autoClear=true}}}
