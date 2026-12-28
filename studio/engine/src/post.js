// Finishing passes, ported from the kit's main_template.js and extended:
//   colour -> normals + depth -> contact shading -> ink and world grade -> depth of field -> motion blur, glow, transitions.
// Character cards are never lit, inked or graded here: the scene's tint reaches them through actor.tint (world.js), so faces stay clean in every scene.
import * as THREE from 'three';
import {FullScreenQuad} from 'three/examples/jsm/postprocessing/Pass.js';
const vs='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
const depthFn='uniform float near,far;float lin(float d){return near*far/(far-d*(far-near));}';
const quad=(u,f)=>new FullScreenQuad(new THREE.ShaderMaterial({uniforms:Object.fromEntries(Object.entries(u).map(([k,v])=>[k,{value:v}])),vertexShader:vs,fragmentShader:f,depthTest:false,depthWrite:false}));
const V2=(x=0,y=0)=>new THREE.Vector2(x,y),V3=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
const isCard='bool isCard(float a){return a>.25&&a<.75;}';
export class Post{
 constructor(r){this.r=r;
  // three sorts by material id first, which depends on the set that was built first; by depth and object instead, ties between touching surfaces always fall the same way
  r.setOpaqueSort((a,b)=>a.groupOrder-b.groupOrder||a.renderOrder-b.renderOrder||a.z-b.z||a.id-b.id);
  this.ao=quad({geo:null,dep:null,px:V2(),near:.1,far:100,tan2:V2(),rad:.42,amt:1},`varying vec2 v;uniform sampler2D geo,dep;uniform vec2 px,tan2;uniform float rad,amt;${depthFn}${isCard}
   vec3 at(vec2 u){float z=lin(texture2D(dep,u).x);return vec3((u*2.-1.)*tan2*z,-z);}
   void main(){vec4 g=texture2D(geo,v);if(g.a<.75){gl_FragColor=vec4(1.);return;}vec3 p=at(v),n=normalize(g.rgb*2.-1.);float ang=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2832,rr=min(rad/(tan2.y*2.*-p.z),.16),s=0.;
   for(int i=0;i<14;i++){float f=(float(i)+.5)/14.,a=ang+f*6.2832*3.;vec2 u=v+vec2(cos(a)*px.x/px.y,sin(a))*rr*f;vec3 d=at(u)-p;float l=dot(d,d);s+=max(0.,dot(d,n)-.012*-p.z*.12)/(l+.004)*step(l,rad*rad*2.2);}
   float o=clamp(1.-s*.052*amt,0.,1.);gl_FragColor=vec4(vec3(mix(1.,o,1.-smoothstep(22.,60.,-p.z))),1.);}`);
  // World: contact shade, haze is already in the picture, then the film look: exposure, a contrast curve around middle grey with real blacks and a soft
  // shoulder, richness that spares what is already rich, cool darks and warm lights. Cards: only the haze between them and the lens, and the light shafts.
  // Alpha carries how much a point glows (light beyond paper white), so white faces never bloom.
  this.ink=quad({col:null,geo:null,dep:null,ao:null,px:V2(),near:.1,far:100,w:1,fogD:.02,fogC:V3(),exp:1,con:1.1,sat:1.1,gain:V3(1,1,1),lift:V3(),cool:V3(1,1,1),warm:V3(1,1,1),aoc:V3(.17,.17,.27),amt:1,rays:0,rayC:V3(1,1,1),rayAt:V2(.3,1.3),asp:1,time:0},`varying vec2 v;uniform sampler2D col,geo,dep,ao;uniform vec2 px,rayAt;uniform float w,fogD,exp,con,sat,amt,rays,asp,time;uniform vec3 gain,lift,aoc,fogC,cool,warm,rayC;${depthFn}${isCard}
   float n2(vec2 p){return sin(p.x*37.+sin(p.y*23.)*2.)*.5+sin(p.y*41.+p.x*11.)*.5;}
   vec3 shoulder(vec3 x){const float t=.58;return mix(x,t+(1.-t)*(1.-exp2(-(x-t)/(1.-t)*1.30)),step(t,x));}
   float haze(float d){float f=max(0.,d-min(6.,.09/fogD))*fogD;return(1.-exp2((-f*f-f*.25)*1.4427))*.94;}
   vec3 shafts(float d){vec2 q=(v-rayAt)*vec2(asp,1.);float a=atan(q.x,-q.y),s=.5+.5*sin(a*23.+time*.35),k=.5+.5*sin(a*41.-time*.27+1.7),m=.5+.5*sin(a*9.+time*.12);return rayC*rays*s*k*(.35+m)*smoothstep(1.9,.25,length(q))*smoothstep(.6,5.,d);}
   vec3 film(vec3 x){x=max(x*exp,0.);float l=dot(x,vec3(.25,.65,.10))+1e-5,k=.16*pow(l/.16,con)/l;x*=k;x=mix(x,.16*pow(x/.16,vec3(con)),.35);x=shoulder(x);
    l=dot(x,vec3(.25,.65,.10));float mx=max(x.r,max(x.g,x.b)),mn=min(x.r,min(x.g,x.b)),rich=mx>0.?(mx-mn)/mx:0.;x=max(mix(vec3(l),x,1.+(sat-1.)*(1.35-rich)),0.);
    x*=mix(cool,warm,smoothstep(.03,.50,l));return x*gain+lift*(1.-l);}
   void main(){vec4 c=texture2D(col,v);float me=texture2D(geo,v).a;if(isCard(me)){float d=lin(texture2D(dep,v).x);gl_FragColor=vec4(min(mix(c.rgb,fogC,haze(d)*.8)+shafts(d)*.45,vec3(1.)),0.);return;}
   vec2 u=v+vec2(n2(v*1.7),n2(v.yx*1.9+3.))*px*w*.45;vec4 g0=texture2D(geo,u);float d0=lin(texture2D(dep,u).x),far0=smoothstep(4.,26.,d0);
   float e=0.,en=0.,W=w*mix(1.12,.46,far0);vec3 n0=g0.rgb*2.-1.;
   for(int i=0;i<8;i++){float a=float(i)*.7853982;vec2 o=vec2(cos(a),sin(a))*px*W;vec4 s=texture2D(geo,u+o);if(isCard(s.a))continue;float ds=lin(texture2D(dep,u+o).x),dm=lin(texture2D(dep,u-o).x);
    e=max(e,smoothstep(.012,.05,(ds+dm-2.*d0)/d0));                        // the near side of a depth step
    if(s.a>.75&&g0.a>.75){float c=smoothstep(.34,.90,length(s.rgb-g0.rgb)*2.);if(c>0.){   // a crease separates two faces; a face thinner than the line would only give dashes
      vec3 far2=texture2D(geo,u+o*1.75).rgb,back=texture2D(geo,u-o).rgb;c*=smoothstep(.10,.34,length(far2-g0.rgb)*2.)*smoothstep(.10,.34,length(back-s.rgb)*2.);en=max(en,c*(1.-smoothstep(9.,24.,d0)));}}}
   float a4=0.;for(int i=0;i<4;i++)a4+=texture2D(ao,v+(vec2(float(i-(i/2)*2),float(i/2))*2.-1.)*px*1.5).r;a4*=.25;
   vec3 x=c.rgb*mix(aoc,vec3(1.),me>.75?a4:1.);float hot=max(0.,dot(x*exp,vec3(.3,.59,.11))-(me<.25?.62:.92));x=film(x)+shafts(d0);
   float hz=haze(d0),k=clamp(max(e,en*.62),0.,1.)*mix(1.,.42,far0)*(1.-hz)*amt;
   gl_FragColor=vec4(mix(x,vec3(.012,.008,.016),k*.93),hot*(1.-k));}`);
  this.dof=quad({col:null,dep:null,px:V2(),near:.1,far:100,focus:3,ap:0,maxr:10},`varying vec2 v;uniform sampler2D col,dep;uniform vec2 px;uniform float focus,ap,maxr;${depthFn}
   float coc(vec2 u){float d=lin(texture2D(dep,u).x),s=(d-focus)/d;s=sign(s)*max(0.,abs(s)-.09);return clamp(abs(s)*ap*(s<0.?1.35:1.),0.,1.)*maxr;}
   void main(){vec4 a=texture2D(col,v);if(ap<.01){gl_FragColor=a;return;}float c0=coc(v),w=1.,d0=lin(texture2D(dep,v).x);
   for(int i=1;i<44;i++){float f=float(i),r=sqrt(f/44.)*maxr,t=f*2.39996;vec2 u=v+vec2(cos(t),sin(t))*r*px;float c=coc(u),d=lin(texture2D(dep,u).x);if(d>d0)c=min(c,c0*1.6);float k=smoothstep(r-1.5,r+1.5,c);a+=texture2D(col,u)*k;w+=k;}
   gl_FragColor=a/w;}`);
  const srgb='vec3 enc(vec3 c){c=clamp(c,0.,1.);return mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c));}';
  this.hot=quad({col:null,px:V2()},`varying vec2 v;uniform sampler2D col;uniform vec2 px;void main(){vec4 c=vec4(0.);for(int x=0;x<2;x++)for(int y=0;y<2;y++){vec4 t=texture2D(col,v+(vec2(x,y)-.5)*px*2.);c+=vec4(t.rgb*clamp(t.a*1.6,0.,1.),1.);}gl_FragColor=c*.25;}`);
  this.blur=quad({col:null,dir:V2()},`varying vec2 v;uniform sampler2D col;uniform vec2 dir;void main(){vec3 c=vec3(0.);float w=0.;for(int i=-9;i<=9;i++){float f=float(i),k=exp(-f*f/50.);c+=texture2D(col,v+dir*f).rgb*k;w+=k;}gl_FragColor=vec4(c/w,1.);}`);
  this.out=quad({col:null,dep:null,hot:null,wide:null,px:V2(),near:.1,far:100,unproj:new THREE.Matrix4(),prev:new THREE.Matrix4(),mb:0,glow:.4,fade:0,flash:0,flashc:V3(1,1,1),iris:-1,at:V2(.5,.5),asp:1,flip:0,seed:0,vig:.2,mixk:0,mode:0,dir:1,old:null},`varying vec2 v;uniform sampler2D col,dep,hot,wide,old;uniform vec2 px,at;uniform mat4 unproj,prev;uniform float mb,glow,fade,flash,iris,asp,flip,seed,vig,mixk,dir;uniform vec3 flashc;uniform int mode;${srgb}
   float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
   void main(){vec2 u=v;if(flip>.5)u.y=1.-u.y;vec3 c;if(mb>0.){vec4 p=unproj*vec4(u*2.-1.,texture2D(dep,u).x*2.-1.,1.);p/=p.w;vec4 q=prev*p;vec2 vel=(u-(q.xy/q.w*.5+.5))*mb;float l=length(vel);float mx=clamp(.045*mb+.01,.035,.1);if(l>mx)vel*=mx/l;c=vec3(0.);if(l>.0012){float j=h(u*911.)-.5;for(int i=0;i<20;i++)c+=texture2D(col,u+vel*((float(i)+j)/19.-.5)).rgb;c/=20.;}else c=texture2D(col,u).rgb;}else c=texture2D(col,u).rgb;
   c=enc(c);vec3 g=enc(texture2D(hot,u).rgb*.55+texture2D(wide,u).rgb*.75)*glow;c=1.-(1.-c)*(1.-g);vec2 q=u-.5;c*=1.-dot(q,q)*vig*1.7;c+=(h(floor(u/px/1.5)+seed)-.5)*.012;
   if(iris>=0.){float d=length((u-at)*vec2(asp,1.));c*=1.-smoothstep(iris-.004,iris+.004,d);}
   c=mix(c,flashc,flash)*(1.-fade);
   if(mode==1){vec3 o=texture2D(old,u).rgb;c=mix(o,c,mixk);}                                                     // moving dissolve
   else if(mode==2){vec3 o=texture2D(old,u).rgb;float x=(dir>0.?u.x:1.-u.x)+sin(u.y*5.)*.012,e=mixk*1.9-.45,b=smoothstep(e-.40,e-.34,x)*(1.-smoothstep(e+.02,e+.08,x));c=x<e-.2?c:o;c=mix(c,vec3(.10,.065,.055)*(1.+.5*sin(x*46.)),b);} // something dark passes close to the lens
   else if(mode==3){vec3 o=texture2D(old,u).rgb;float r=mixk*mixk*1.35,d=length((u-at)*vec2(asp,1.));vec3 rim=vec3(.05,.03,.035);c=mix(c,rim,smoothstep(r-.03,r-.012,d));c=mix(c,o,smoothstep(r-.004,r+.004,d));}                    // look-through circle
   gl_FragColor=vec4(c,1.);}`);
  this.hud=quad({t:null,flip:0},'varying vec2 v;uniform sampler2D t;uniform float flip;void main(){vec2 u=v;if(flip>.5)u.y=1.-u.y;gl_FragColor=texture2D(t,u);}');this.hud.material.transparent=true;this.normal=new THREE.MeshNormalMaterial({side:THREE.DoubleSide})}
 size(w,h,ss=1){this.w=w;this.h=h;const W=Math.round(w*ss),H=Math.round(h*ss);if(this.W===W&&this.H===H)return;this.W=W;this.H=H;this.free();const o={type:THREE.HalfFloatType,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,depthBuffer:false},b={...o,type:THREE.UnsignedByteType};
  this.a=new THREE.WebGLRenderTarget(W,H,{...o,depthBuffer:true,samples:4});this.b=new THREE.WebGLRenderTarget(W,H,o);this.c=new THREE.WebGLRenderTarget(W,H,o);this.g=new THREE.WebGLRenderTarget(W,H,{type:THREE.UnsignedByteType,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter,depthTexture:new THREE.DepthTexture(W,H,THREE.UnsignedIntType)});
  this.o=new THREE.WebGLRenderTarget(W>>1,H>>1,b);this.h0=new THREE.WebGLRenderTarget(W>>2,H>>2,b);this.h1=new THREE.WebGLRenderTarget(W>>2,H>>2,b);this.w0=new THREE.WebGLRenderTarget(W>>4,H>>4,b);this.w1=new THREE.WebGLRenderTarget(W>>4,H>>4,b);this.old=new THREE.WebGLRenderTarget(W,H,b)}
 free(){for(const k of['a','b','c','g','o','h0','h1','w0','w1','old'])this[k]?.dispose?.()}
 pass(p,u,to){for(const k in u){const m=p.material.uniforms[k];if(!m)continue;const x=u[k];m.value?.copy&&(x?.isVector2||x?.isVector3||x?.isMatrix4)?m.value.copy(x):m.value=x}this.r.setRenderTarget(to);p.render(this.r)}
 // s: {scene, cam, prev, look} from the stage; o: {flip, seed, hud, toOld, mix}
 render(s,o={}){const r=this.r,{scene,cam}=s,L=s.look,px=V2(1/this.W,1/this.H),k=Math.min(this.W,this.H)/1080,nf={near:cam.near,far:cam.far};
  r.toneMapping=THREE.NoToneMapping;cam.layers.enableAll();r.setRenderTarget(this.a);r.setClearColor(0,1);r.clear();r.render(scene,cam);
  const fog=scene.fog,au=r.shadowMap.autoUpdate;scene.fog=null;r.shadowMap.autoUpdate=false;r.setRenderTarget(this.g);r.setClearColor(0,0);r.clear();cam.layers.set(0);scene.overrideMaterial=this.normal;r.render(scene,cam);scene.overrideMaterial=null;r.autoClear=false;cam.layers.set(1);s.cards(true);r.render(scene,cam);s.cards(false);r.autoClear=true;cam.layers.enableAll();scene.fog=fog;r.shadowMap.autoUpdate=au;
  const ty=Math.tan(cam.fov*Math.PI/360),geo=this.g.texture,dep=this.g.depthTexture;this.pass(this.ao,{geo,dep,px:V2(2/this.W,2/this.H),tan2:V2(ty*cam.aspect,ty),rad:L.aoRadius||.45,amt:L.ao??1,...nf},this.o);
  this.pass(this.ink,{col:this.a.texture,geo,dep,ao:this.o.texture,px,w:(L.ink||1.55)*k,fogD:Math.max(L.fogD,1e-4),fogC:L.fogC,exp:L.exp,con:L.con??1.1,sat:L.sat,gain:L.gain,lift:L.lift,cool:L.cool,warm:L.warm,amt:1,rays:L.rays||0,rayC:L.rayC,rayAt:L.rayAt,asp:this.w/this.h,time:L.time||0,...nf},this.b);let last=this.b;
  if(L.ap>.01){this.pass(this.dof,{col:this.b.texture,dep,px,focus:L.focus,ap:L.ap,maxr:17*k,...nf},this.c);last=this.c}
  this.pass(this.hot,{col:last.texture,px},this.h0);this.pass(this.blur,{col:this.h0.texture,dir:V2(1/this.h0.width,0)},this.h1);this.pass(this.blur,{col:this.h1.texture,dir:V2(0,1/this.h0.height)},this.h0);
  this.pass(this.blur,{col:this.h0.texture,dir:V2(1/this.w0.width,0)},this.w1);this.pass(this.blur,{col:this.w1.texture,dir:V2(0,1/this.w0.height)},this.w0);
  const un=cam.projectionMatrix.clone().multiply(cam.matrixWorldInverse).invert(),m=o.mix;
  this.pass(this.out,{col:last.texture,dep,hot:this.h0.texture,wide:this.w0.texture,px,unproj:un,prev:s.prev,mb:L.mb??1,glow:L.glow??.4,fade:L.fade||0,flash:L.flash||0,iris:L.iris??-1,at:L.at||V2(.5,.5),asp:this.w/this.h,flip:o.toOld?0:o.flip||0,seed:o.seed||0,vig:L.vig??.2,mode:m?m.mode:0,mixk:m?m.k:0,dir:m?m.dir:1,old:m?this.old.texture:null,...nf},o.toOld?this.old:null);
  if(!o.toOld&&o.hud){this.hud.material.uniforms.t.value=o.hud;this.hud.material.uniforms.flip.value=o.flip||0;r.autoClear=false;this.hud.render(r);r.autoClear=true}}}
