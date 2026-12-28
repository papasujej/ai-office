// Building blocks for sets and props. Hand-built look: slightly crooked parts, world-scaled painted textures, colour variation in the vertices.
// Static parts are merged per material after building (see bake), so a set may have thousands of parts and still draw in a few calls.
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {rng,smooth,back,clamp,lerp,outCubic,inCubic,noise,D2R} from './util.js';
import {tex,FLAT,FLAT2,shine,glass,signMat,printMat,toon,canvasTex} from './paint.js';
export {tex,FLAT,FLAT2,shine,glass,signMat,printMat,toon};
export const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z);
const C=new THREE.Color();
// Texture coordinates in metres: one tile covers `tile` metres on every face.
export function fitUV(geo,w,h,d,tile=2){const u=geo.attributes.uv,s=[[d,h],[d,h],[w,d],[w,d],[w,h],[w,h]];for(let f=0;f<6;f++)for(let i=0;i<4;i++){const k=f*4+i;u.setXY(k,u.getX(k)*s[f][0]/tile,u.getY(k)*s[f][1]/tile)}return geo}
export function paintGeo(geo,color='#ffffff',shade=1){C.set(color).multiplyScalar(shade);const n=geo.attributes.position.count,a=new Float32Array(n*3);for(let i=0;i<n;i++){a[i*3]=C.r;a[i*3+1]=C.g;a[i*3+2]=C.b}geo.setAttribute('color',new THREE.BufferAttribute(a,3));return geo}
export class Kit{
 constructor(seed,group){this.r=rng(seed);this.g=group||new THREE.Group();this.ticks=[]}
 rnd(a=0,b=1){return a+(b-a)*this.r()}pick(a){return a[Math.floor(this.r()*a.length)]}
 // Child group. live groups are never merged, so they can move.
 group(x=0,y=0,z=0,ry=0,o={}){const g=new THREE.Group();g.position.set(x,y,z);g.rotation.y=ry;if(o.live)g.userData.live=true;(o.to||this.g).add(g);return g}
 // Run fn with every new part going into group g.
 into(g,fn){const old=this.g;this.g=g;try{return fn(g)}finally{this.g=old}}
 tick(fn){this.ticks.push(fn)}
 // mat: '#colour' (shared plain material) or a material from tex()/shine()/glass()
 put(geo,mat,x=0,y=0,z=0,o={}){const plain=typeof mat==='string',v=1+(this.r()-.5)*(o.vary??.08);if(plain||mat.vertexColors)paintGeo(geo,plain?mat:o.tint||'#ffffff',v);const m=new THREE.Mesh(geo,plain?(o.both?FLAT2:FLAT):mat);m.position.set(x,y,z);const w=o.wonk??.01;m.rotation.set((o.rx||0)+(this.r()-.5)*w*.5,(o.ry||0)+(this.r()-.5)*w,(o.rz||0)+(this.r()-.5)*w);if(o.order)m.rotation.order=o.order;if(o.s)Array.isArray(o.s)?m.scale.set(...o.s):m.scale.setScalar(o.s);
  const soft=mat.transparent||mat.isMeshBasicMaterial;m.castShadow=o.cast??!soft;m.receiveShadow=!soft;if(o.live)m.userData.live=true;if(o.layer!=null)m.layers.set(o.layer);else if(mat.transparent)m.layers.set(2);(o.to||this.g).add(m);return m}
 box(w,h,d,mat,x,y,z,o={}){return this.put(fitUV(new THREE.BoxGeometry(w,h,d),w,h,d,o.tile||2),mat,x,y,z,o)}
 // box with rounded front edges for soft things (cushions, bags, buttons)
 pad(w,h,d,mat,x,y,z,o={}){const r=Math.min(w,h,d)*(o.round??.35),s=new THREE.Shape(),a=w/2-r,b=h/2-r;s.absarc(a,b,r,0,Math.PI/2);s.absarc(-a,b,r,Math.PI/2,Math.PI);s.absarc(-a,-b,r,Math.PI,Math.PI*1.5);s.absarc(a,-b,r,Math.PI*1.5,Math.PI*2);const g=new THREE.ExtrudeGeometry(s,{depth:Math.max(.001,d-r),bevelEnabled:true,bevelThickness:r/2,bevelSize:r/2,bevelOffset:-r/2,bevelSegments:2,curveSegments:5});g.translate(0,0,-(d-r)/2);return this.put(g,mat,x,y,z,o)}
 cyl(a,b,h,mat,x,y,z,o={}){return this.put(new THREE.CylinderGeometry(a,b,h,o.n||18,1,!!o.open,0,o.arc??Math.PI*2),mat,x,y,z,o)}
 ball(r,mat,x,y,z,o={}){return this.put(new THREE.SphereGeometry(r,o.n||16,Math.ceil((o.n||16)*.7)),mat,x,y,z,o)}
 dome(r,mat,x,y,z,o={}){return this.put(new THREE.SphereGeometry(r,o.n||18,9,0,Math.PI*2,0,Math.PI*(o.part||.5)),mat,x,y,z,o)}
 cone(r,h,mat,x,y,z,o={}){return this.put(new THREE.ConeGeometry(r,h,o.n||14),mat,x,y,z,o)}
 ring(r,t,mat,x,y,z,o={}){return this.put(new THREE.TorusGeometry(r,t,o.m||8,o.n||28,o.arc??Math.PI*2),mat,x,y,z,o)}
 lathe(pts,mat,x,y,z,o={}){return this.put(new THREE.LatheGeometry(pts.map(p=>new THREE.Vector2(...p)),o.n||20),mat,x,y,z,o)}
 // flat outline [[x,y],...] pushed out to depth d (letters, brackets, stars, silhouettes)
 cut(pts,d,mat,x,y,z,o={}){const s=new THREE.Shape(pts.map(p=>new THREE.Vector2(...p)));for(const h of o.holes||[])s.holes.push(new THREE.Path(h.map(p=>new THREE.Vector2(...p))));const g=new THREE.ExtrudeGeometry(s,{depth:d,bevelEnabled:!!o.bevel,bevelThickness:o.bevel||0,bevelSize:o.bevel||0,bevelSegments:1,curveSegments:8});g.translate(0,0,-d/2);if(o.tile){const u=g.attributes.uv;for(let i=0;i<u.count;i++)u.setXY(i,u.getX(i)/o.tile,u.getY(i)/o.tile)}return this.put(g,mat,x,y,z,o)}
 lump(r,mat,x,y,z,o={}){const g=new THREE.IcosahedronGeometry(r,o.n??2),p=g.attributes.position,s=this.r()*9;for(let i=0;i<p.count;i++){const a=p.getX(i),b=p.getY(i),c=p.getZ(i),k=1+(o.rough??.16)*(Math.sin(a*5/r+s)*Math.cos(c*4/r-s)+.5*Math.sin(b*7/r+s*2));p.setXYZ(i,a*k,b*k*(o.flat??1),c*k)}g.computeVertexNormals();return this.put(g,mat,x,y,z,o)}
 // ground or water sheet; bump(x,z) gives the height
 plane(w,d,mat,x,y,z,o={}){const g=new THREE.PlaneGeometry(w,d,o.seg||1,o.seg||1),u=g.attributes.uv;for(let i=0;i<u.count;i++)u.setXY(i,u.getX(i)*w/(o.tile||2),u.getY(i)*d/(o.tile||2));if(o.bump){const p=g.attributes.position;for(let i=0;i<p.count;i++)p.setZ(i,o.bump(p.getX(i)+x,-p.getY(i)+z));g.computeVertexNormals()}return this.put(g,mat,x,y,z,{rx:-Math.PI/2,wonk:0,cast:false,...o})}
 // upright picture, poster or sign face
 card(w,h,mat,x,y,z,o={}){return this.put(new THREE.PlaneGeometry(w,h),mat,x,y,z,{cast:false,wonk:.02,vary:0,...o})}
 rope(pts,r,mat,o={}){return this.put(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p=>V(...p))),o.seg||24,r,7),mat,0,0,0,{wonk:0,...o})}
 bar(a,b,r,mat,o={}){const p=V(...a),q=V(...b),l=p.distanceTo(q),m=this.put(o.square?new THREE.BoxGeometry(r*2,l,r*2):new THREE.CylinderGeometry(r,r,l,o.n||10),mat,...p.clone().add(q).multiplyScalar(.5).toArray(),{wonk:0,...o});m.quaternion.setFromUnitVectors(V(0,1,0),q.sub(p).normalize());return m}
 // many copies of one small part (pebbles, tufts, coins): fn(i, r) -> [x,y,z, scale, ry, tint] or null
 many(n,geo,mat,fn,o={}){const list=[],M=new THREE.Matrix4(),Q=new THREE.Quaternion(),E=new THREE.Euler();for(let i=0;i<n;i++){const v=fn(i,this.r);if(!v)continue;const g=geo.clone();paintGeo(g,v[5]||(typeof mat==='string'?mat:'#ffffff'),1+(this.r()-.5)*.2);E.set(v[6]||0,v[4]||0,v[7]||0);M.compose(V(v[0],v[1],v[2]),Q.setFromEuler(E),Array.isArray(v[3])?V(...v[3]):V(1,1,1).multiplyScalar(v[3]||1));g.applyMatrix4(M);list.push(g)}if(!list.length)return null;const g=mergeGeometries(list),m=new THREE.Mesh(g,typeof mat==='string'?(o.both?FLAT2:FLAT):mat);m.castShadow=o.cast??true;m.receiveShadow=true;(o.to||this.g).add(m);return m}}
// Merge everything that never moves. Live groups and meshes stay as they are.
// A merged mesh is one long list of triangles; the camera tests rays against it hundreds of times, so only the parts whose box the ray meets are searched.
const byPart=(m,geos)=>{let n=0;const parts=geos.map(g=>{g.computeBoundingBox();const c=g.attributes.position.count,q=[n,c,g.boundingBox];n+=c;return q}),inv=new THREE.Matrix4(),ray=new THREE.Ray(),p=new THREE.Vector3(),hit=m.raycast;m.raycast=function(rc,out){inv.copy(this.matrixWorld).invert();ray.copy(rc.ray).applyMatrix4(inv);const far=(rc.far+.01)*inv.getMaxScaleOnAxis(),d=this.geometry.drawRange,s0=d.start,c0=d.count;for(const[s,c,b]of parts)if(b.containsPoint(ray.origin)||ray.intersectBox(b,p)&&p.distanceTo(ray.origin)<=far){d.start=s;d.count=c;hit.call(this,rc,out)}d.start=s0;d.count=c0}};
export function bake(root){root.updateMatrixWorld(true);const inv=root.matrixWorld.clone().invert(),bins=new Map(),gone=[];const walk=o=>{if(o.userData.live)return;if(o.isMesh&&!o.isInstancedMesh&&!Array.isArray(o.material)){const k=[o.material.uuid,o.castShadow,o.receiveShadow,o.layers.mask,o.renderOrder].join('|');(bins.get(k)||bins.set(k,[]).get(k)).push(o);gone.push(o)}for(const c of o.children)walk(c)};walk(root);
 for(const list of bins.values()){const a=list[0],flat=!a.material.map,geos=list.map(m=>{let g=m.geometry.index?m.geometry.toNonIndexed():m.geometry.clone();g.applyMatrix4(inv.clone().multiply(m.matrixWorld));if(m.matrixWorld.determinant()<0){const p=g.attributes.position;for(const at of Object.values(g.attributes))for(let i=0;i<p.count;i+=3)for(let k=0;k<at.itemSize;k++){const q=at.getComponent(i+1,k);at.setComponent(i+1,k,at.getComponent(i+2,k));at.setComponent(i+2,k,q)}}for(const n of Object.keys(g.attributes))if(!['position','normal','color'].includes(n)&&!(n==='uv'&&!flat))g.deleteAttribute(n);if(a.material.vertexColors&&!g.attributes.color)paintGeo(g);if(!a.material.vertexColors)g.deleteAttribute('color');return g});const m=new THREE.Mesh(mergeGeometries(geos),a.material);byPart(m,geos);m.castShadow=a.castShadow;m.receiveShadow=a.receiveShadow;m.layers.mask=a.layers.mask;m.renderOrder=a.renderOrder;m.userData.baked=true;root.add(m);for(const g of geos)g.dispose()}
 for(const m of gone){for(const c of[...m.children])if(c.userData.live||c.isLight||c.isSprite){root.attach(c)}m.removeFromParent();m.geometry.dispose()}
 return root}
let halo;
function haloMap(){if(!halo){const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d'),q=g.createRadialGradient(128,128,0,128,128,128);q.addColorStop(0,'rgba(255,255,255,1)');q.addColorStop(.16,'rgba(255,255,255,.5)');q.addColorStop(.45,'rgba(255,255,255,.14)');q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(0,0,256,256);halo=canvasTex(c,{repeat:false})}return halo}
// Soft light bloom around a lamp (light, not an object, so it carries no ink).
export function glow(color,size){const s=new THREE.Sprite(new THREE.SpriteMaterial({map:haloMap(),color,blending:THREE.AdditiveBlending,depthWrite:false,transparent:true}));s.scale.setScalar(size);s.layers.set(2);s.userData.live=true;return s}
// Visible beam of light (window shaft, spotlight): from the lamp down to a pool of radius r1.
export function beam(k,from,to,r0,r1,color='#fff0c0',a=.16){const p=V(...from),q=V(...to),l=p.distanceTo(q),g=new THREE.CylinderGeometry(r0,r1,l,28,1,true),m=new THREE.Mesh(g,new THREE.ShaderMaterial({uniforms:{c:{value:new THREE.Color(color)},a:{value:a}},vertexShader:'varying vec2 u;varying vec3 n,w;void main(){u=uv;n=normalize(normalMatrix*normal);vec4 p=modelViewMatrix*vec4(position,1.);w=normalize(-p.xyz);gl_Position=projectionMatrix*p;}',fragmentShader:'varying vec2 u;varying vec3 n,w;uniform vec3 c;uniform float a;void main(){float f=pow(abs(dot(normalize(n),normalize(w))),1.6);gl_FragColor=vec4(c*f*a*(.25+.75*u.y),1.);}',transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide}));m.position.copy(p).add(q).multiplyScalar(.5);m.quaternion.setFromUnitVectors(V(0,1,0),p.clone().sub(q).normalize());m.layers.set(2);m.userData.live=true;k.g.add(m);return m}
// ---------- props ----------
// A prop knows where hands and eyes aim (anchor), how big it looks to the camera (radius), where things rest on it (top) and how it acts.
const pulse2=(e,d)=>smooth(e/Math.min(.12,d/2))*smooth((d-e)/Math.min(.2,d/2));
// What takes a thing out of a hand. Anything else it does (grow, shake, bounce) happens while it is still held.
const LEAVES=['move','slide','toss','held','let_go','fall','drop','launch','roll'];
export class Prop{
 constructor(id,type,g,o={}){Object.assign(this,{id,type,g,anchor:V(...(o.anchor||[0,.3,0])),radius:o.radius||.35,top:o.top??null,rests:o.rests||null,grip:V(...(o.grip||[0,0,0])),state:o.state||'on',lit:o.lit||[],part:o.part||null,act:o.act||null,travel:o.travel||null,pace:o.pace||null,home:null,lv:1});g.userData.live=true;
  if(o.light){const l=o.light;this.light={color:new THREE.Color(l.color),power:l.power,range:l.range||4};this.point=new THREE.PointLight(l.color,0,l.range||4,1.5);this.point.position.copy(this.anchor).add(V(...(l.off||[0,0,.12])));this.halo=glow(l.color,l.halo||1.4);this.halo.position.copy(this.point.position);g.add(this.point,this.halo)}}
 world(v){this.g.updateWorldMatrix(true,false);return this.g.localToWorld((v||this.anchor).clone())}
 surface(){this.g.updateWorldMatrix(true,false);return this.g.localToWorld(this.rests?V(...this.rests):V(0,this.top??this.anchor.y+this.radius,0))}
 rest(){const h=this.home,m=this.part;if(m?.userData.r0)m.rotation.copy(m.userData.r0);if(h){this.g.position.copy(h.p);this.g.rotation.copy(h.r);this.g.scale.copy(h.s);this.g.visible=true}}
 // S: stage. Returns nothing; leaves the group posed for time t.
 apply(t,acts,S){const g=this.g;if(!this.home)this.home={p:g.position.clone(),r:g.rotation.clone(),s:g.scale.clone()};this.rest();const loc=w=>g.parent?g.parent.worldToLocal(w.clone()):w.clone(),first=acts.find(a=>['pop','drop_in','slide_in','fly_in'].includes(a.do));let vis=this.state==='hidden'||first&&t<first.t?0:1,open=this.state==='open'?1:0,lv=this.state==='off'?0:1,held=null;
  for(let i=0;i<acts.length;i++){const a=acts[i],e=t-a.t;if(e<0)break;const d=a.for||.6,k=e/d;switch(a.do){
   case'pop':vis=1;g.scale.multiplyScalar(Math.max(.001,back(e/.3)));break;
   case'drop_in':{vis=1;const y=clamp(e/.34);g.position.y+=(a.amount||3)*(1-y*y);if(e>.34){const q=e-.34,b=Math.exp(-q*9)*Math.abs(Math.sin(q*13));g.position.y+=b*.16;g.scale.y*=1-.16*Math.exp(-q*12)}break}
   case'slide_in':{vis=1;const q=(a.from==='right'?1:-1)*(a.amount||2.4);g.position.x+=q*(1-outCubic(k));break}
   case'fly_in':{vis=1;const f=S.point(a.from||'sky',t)||V(0,6,0);g.position.lerpVectors(loc(f),g.position.clone(),smooth(k));g.position.y+=Math.sin(Math.PI*clamp(k))*.5;g.rotation.z+=(1-smooth(k))*6;break}
   case'hide':vis=e<.16?1-e/.16:0;break;
   case'shake':case'rattle':if(e<d){g.rotation.z+=Math.sin(e*52)*.07*(1-k);g.position.x+=Math.sin(e*61)*.025*(1-k)}break;
   case'spin':{const m=this.part||g,q=a.for?Math.min(e,d):e;m.userData.r0??=m.rotation.clone();if(m!==g)m.rotation.copy(m.userData.r0);m.rotation[a.axis||(this.part?'z':'y')]+=(a.amount||6)*(a.for?d*(1-(1-clamp(k))**2)/2+0*q:q);break}
   case'move':case'slide':case'toss':{const q=S.rest(a.to,t);if(q){const from=held?held.clone():g.position.clone(),p=loc(q);held=null;g.position.lerpVectors(from,p,a.do==='toss'?clamp(k):smooth(k));g.position.y+=Math.sin(Math.PI*clamp(k))*(a.arc??(a.do==='toss'?.9:a.do==='slide'?0:.22));if(a.do==='toss'&&k<1)g.rotation.z+=k*(a.spin??6)}break}
   case'fall':{const q=clamp(e/d);g.rotation[a.axis||'z']+=(a.dir||1)*(1.5*q*q+(q>=1?.06*Math.exp(-(e-d)*8)*Math.sin((e-d)*26):0));break}
   case'tilt':g.rotation.z+=(a.amount||.32)*smooth(k);break;case'turn':g.rotation.y+=(a.amount||1.57)*smooth(k);break;
   case'grow':g.scale.multiplyScalar(lerp(1,a.amount||1.6,back(k,1.2)));break;case'shrink':g.scale.multiplyScalar(lerp(1,a.amount||.4,smooth(k)));break;
   case'rise':g.position.y+=(a.amount||1.2)*smooth(k);break;case'sink':g.position.y-=(a.amount||1.2)*smooth(k);break;case'launch':g.position.y+=9*Math.min(1,e/Math.max(d,1))**2.4;break;case'drop':{const q=(a.amount||g.position.y)*clamp(e/.4)**2;g.position.y-=q;break}
   case'float':g.position.y+=Math.sin(e*2.6)*.07*smooth(e/.4)+(a.amount||0)*smooth(e/.5);g.rotation.z+=Math.sin(e*1.9)*.05;break;case'swing':g.rotation.z+=Math.sin(e*4.4)*(a.amount||.3)*Math.exp(-e*.5);break;
   case'roll':{const q=smooth(k)*(a.amount||1.6);g.position.x+=q;g.rotation.z-=q/Math.max(.08,this.radius);break}
   case'open':open=this.pace?smooth(e/this.pace[0]):back(e/.45,1.2);break;case'close':open=1-smooth(e/(this.pace?.[1]||.24));break;   // pace: seconds a slow thing takes to open and to close
   case'on':lv=1+.7*Math.exp(-e*7);break;case'off':lv=Math.exp(-e*26);break;case'flicker':lv=e<d?(Math.sin(e*47)*Math.sin(e*31+1)>-.1?1:.12):1;break;case'blink':lv=(e*(a.rate||2.4))%1<.5?1:.1;break;
   case'bounce':case'hit':{const q=1+.2*Math.sin(e*19)*Math.exp(-e*6);g.scale.y*=q;g.scale.x*=2-q;break}
   case'held':{const h=S.hand(a.by,a.hand,Math.min(t,acts.find((b,j)=>j>i&&LEAVES.includes(b.do))?.t??1e9));if(h){vis=1;const p=loc(h).sub(this.grip.clone().multiplyScalar(g.scale.x));g.position.lerpVectors(g.position.clone(),p,a.from0?1:smooth(e/.12));held=g.position.clone()}break}case'let_go':held=null;break}}
  g.visible=vis>.01;if(vis<1)g.scale.multiplyScalar(Math.max(.001,vis));this.open=open;this.lv=lv;this.act?.(t,open,lv,this);
  for(const m of this.lit){m.userData.c0??=m.material.color.clone();if(m.material===m.userData.shared||!m.userData.own){m.material=m.material.clone();m.userData.own=true}m.material.color.copy(m.userData.c0).multiplyScalar(.12+.88*lv)}
  if(this.light){this.point.intensity=this.light.power*lv;this.halo.material.opacity=Math.min(1,.6*lv);this.halo.visible=lv>.02}}}
