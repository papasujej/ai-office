// Ink contours from depth and normals, macro depth of field, bloom, directional whip blur, ACES grade.
import * as THREE from 'three';
import {UnrealBloomPass} from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import {FullScreenQuad} from 'three/examples/jsm/postprocessing/Pass.js';
const vs='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
const depthFn='uniform float near,far;float lin(float d){return near*far/(far-d*(far-near));}';
const sh=(u,f)=>new FullScreenQuad(new THREE.ShaderMaterial({uniforms:Object.fromEntries(Object.entries(u).map(([k,v])=>[k,{value:v}])),vertexShader:vs,fragmentShader:f,depthTest:false,depthWrite:false}));
const V2=(x=0,y=0)=>new THREE.Vector2(x,y);
export class Post{
 constructor(r){this.r=r;
  this.ink=sh({col:null,geo:null,dep:null,px:V2(),near:.1,far:100,w:1,fogD:.02,amt:1},`varying vec2 v;uniform sampler2D col,geo,dep;uniform vec2 px;uniform float w,fogD,amt;${depthFn}
   float n2(vec2 p){return sin(p.x*37.+sin(p.y*23.)*2.)*.5+sin(p.y*41.+p.x*11.)*.5;}
   void main(){vec4 c=texture2D(col,v);vec2 u=v+vec2(n2(v*1.7),n2(v.yx*1.9+3.))*px*w*.55;vec4 g0=texture2D(geo,u);float d0=lin(texture2D(dep,u).x);
   if(texture2D(geo,v).a<.75&&texture2D(geo,v).a>.25){gl_FragColor=c;return;}
   float e=0.,en=0.;vec3 n0=g0.rgb*2.-1.;
   for(int i=0;i<4;i++){vec2 o=i==0?vec2(1.,0.):i==1?vec2(0.,1.):i==2?vec2(.7,.7):vec2(-.7,.7);o*=px*w;
    vec4 a=texture2D(geo,u+o),b=texture2D(geo,u-o);float da=lin(texture2D(dep,u+o).x),db=lin(texture2D(dep,u-o).x);
    float curv=abs(da+db-2.*d0)/d0;e=max(e,smoothstep(.012,.05,curv)*(1.-.75*smoothstep(18.,34.,d0)));
    if(a.a>.75&&b.a>.75)en=max(en,smoothstep(.34,.85,length(a.rgb-b.rgb)*2.)*(1.-smoothstep(12.,26.,d0)));}
   float dm=d0;float fade=exp(-fogD*fogD*dm*dm*1.3)*mix(1.,.45,smoothstep(8.,26.,dm));
   float k=clamp(max(e,en*.8),0.,1.)*fade*amt;gl_FragColor=vec4(mix(c.rgb,c.rgb*vec3(.09,.05,.08)+vec3(.006,.002,.006),k*.93),c.a);gl_FragColor.rgb=min(gl_FragColor.rgb,vec3(2.6));}`);
  this.dof=sh({col:null,dep:null,px:V2(),near:.1,far:100,focus:3,ap:0,maxr:10},`varying vec2 v;uniform sampler2D col,dep;uniform vec2 px;uniform float focus,ap,maxr;${depthFn}
   float coc(vec2 u){float d=lin(texture2D(dep,u).x);float s=(d-focus)/d;float dead=.10;s=sign(s)*max(0.,abs(s)-dead);return clamp(abs(s)*ap,0.,1.)*maxr;}
   void main(){float c0=coc(v);if(ap<.01){gl_FragColor=texture2D(col,v);return;}
   vec3 a=texture2D(col,v).rgb;float w=1.;float d0=lin(texture2D(dep,v).x);
   for(int i=1;i<40;i++){float f=float(i);float r=sqrt(f/40.)*maxr;float t=f*2.39996;vec2 u=v+vec2(cos(t),sin(t))*r*px;float c=coc(u);float d=lin(texture2D(dep,u).x);
    if(d>d0)c=min(c,c0*1.6);float k=smoothstep(r-1.5,r+1.5,c);a+=mix(vec3(0.),min(texture2D(col,u).rgb,vec3(6.)),k);w+=k;}
   gl_FragColor=vec4(a/w,1.);}`);
  this.out=sh({col:null,exp:1,blur:V2(),px:V2(),fade:0,iris:-1,at:V2(.5,.54),asp:1,flip:0,seed:0,sat:1.14},`varying vec2 v;uniform sampler2D col;uniform float exp,fade,iris,asp,flip,seed,sat;uniform vec2 blur,px,at;
   vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
   float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
   void main(){vec2 u=v;if(flip>.5)u.y=1.-u.y;vec3 c=vec3(0.);if(dot(blur,blur)>1e-7){for(int i=0;i<18;i++)c+=texture2D(col,u+blur*(float(i)/17.-.5)).rgb;c/=18.;}else c=texture2D(col,u).rgb;
   c=aces(c*vec3(.985,1.,1.09)*exp*.86);float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,sat);c+=(vec3(.02,-.002,.03))*(1.-l)*.6;
   vec2 q=u-.5;c*=1.-dot(q,q)*.42;c=pow(max(c,0.),vec3(1./2.2));c+=(h(floor(u/px/1.5)+seed)-.5)*.016;
   if(iris>=0.){float d=length((u-at)*vec2(asp,1.));c*=1.-smoothstep(iris-.004,iris+.004,d);}
   gl_FragColor=vec4(c*(1.-fade),1.);}`);
  this.hud=sh({t:null,flip:0},'varying vec2 v;uniform sampler2D t;uniform float flip;void main(){vec2 u=v;if(flip>.5)u.y=1.-u.y;gl_FragColor=texture2D(t,u);}');this.hud.material.transparent=true;
  this.normal=new THREE.MeshNormalMaterial()}
 size(w,h,ss){this.w=w;this.h=h;const W=Math.round(w*ss),H=Math.round(h*ss);if(this.W===W&&this.H===H)return;this.W=W;this.H=H;this.free();
  const o={type:THREE.HalfFloatType,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,depthBuffer:false};this.a=new THREE.WebGLRenderTarget(W,H,{...o,depthBuffer:true,samples:4});this.b=new THREE.WebGLRenderTarget(W,H,o);this.c=new THREE.WebGLRenderTarget(W,H,o);
  this.g=new THREE.WebGLRenderTarget(W,H,{type:THREE.UnsignedByteType,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter,depthTexture:new THREE.DepthTexture(W,H,THREE.UnsignedIntType)});
  this.bloom=new UnrealBloomPass(new THREE.Vector2(W/2,H/2),.42,.62,1.05);this.bloom.renderToScreen=false}
 free(){for(const k of['a','b','c','g'])this[k]?.dispose();this.bloom?.dispose()}
 render(scene,cam,o){const r=this.r,set=(p,u)=>{for(const k in u){const m=p.material.uniforms[k];m.value?.copy&&u[k]?.isVector2?m.value.copy(u[k]):m.value=u[k]}},px=new THREE.Vector2(1/this.W,1/this.H),scale=Math.min(this.W,this.H)/1080;
  r.toneMapping=THREE.NoToneMapping;cam.layers.enable(0);cam.layers.enable(1);cam.layers.enable(2);r.setRenderTarget(this.a);r.setClearColor(0,1);r.clear();r.render(scene,cam);
  // geometry pass: sets write normals with alpha 1, characters write a flat id (alpha .5) so ink skips their drawn interiors
  const bg=scene.background,fog=scene.fog,sh=r.shadowMap.autoUpdate;scene.background=null;scene.fog=null;r.shadowMap.autoUpdate=false;r.setRenderTarget(this.g);r.setClearColor(0,0);r.clear();cam.layers.set(0);scene.overrideMaterial=this.normal;r.render(scene,cam);scene.overrideMaterial=null;
  r.autoClear=false;cam.layers.set(1);o.cards(true);r.render(scene,cam);o.cards(false);r.autoClear=true;cam.layers.enableAll();scene.background=bg;scene.fog=fog;r.shadowMap.autoUpdate=sh;
  set(this.ink,{col:this.a.texture,geo:this.g.texture,dep:this.g.depthTexture,px,near:cam.near,far:cam.far,w:1.55*scale,fogD:o.fog,amt:1});r.setRenderTarget(this.b);this.ink.render(r);
  let last=this.b;if(o.ap>.01){set(this.dof,{col:this.b.texture,dep:this.g.depthTexture,px,near:cam.near,far:cam.far,focus:o.focus,ap:o.ap,maxr:15*scale});r.setRenderTarget(this.c);this.dof.render(r);last=this.c}
  this.bloom.strength=o.bloom;this.bloom.render(r,null,last,0,false);
  set(this.out,{col:last.texture,exp:o.exp,blur:o.blur,px,fade:o.fade,iris:o.iris,at:o.at?V2(...o.at):V2(.5,.54),asp:this.w/this.h,flip:o.flip,seed:o.seed});r.setRenderTarget(null);r.setViewport(0,0,this.w,this.h);this.out.render(r);
  if(o.hud){set(this.hud,{t:o.hud,flip:o.flip});r.autoClear=false;this.hud.render(r);r.autoClear=true}}}
