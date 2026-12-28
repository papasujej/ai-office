// Named light and weather moods. One strong low key, a blue sky filling the shadows, a filmic grade: contrast comes from light against shade, never from grey.
//  sky      see sky.js
//  hemi     [from above = colour of the shadows, from below, power]
//  key      [colour, power, direction, reach]; reach = how many metres towards the sun things may throw their shadow on the stage (far houses never darken it)
//  lamps    how strongly street lamps and lit windows glow, 0..1 (a mood with a moon: 1; left out: hardly)
//  fill     power of the weak bounce from the camera side (.75)
//  soft     width of a shadow edge per metre of distance from what throws it
//  fog      [colour, density]; haze starts 6 m behind the lens' near field, so what is close stays crisp
//  grade    exp exposure, con contrast, sat richness, cool / warm = colour of dark and bright parts, bloom, rays (light shafts from above)
//  card     how the flat people take this light: mul colour on them, shade colour of their dark side, amt how much of it
import * as THREE from 'three';
const SKY={
 day:{top:'#1b62b8',mid:'#5aa2dc',low:'#cfe2e6',lit:'#fff3da',body:'#efdcc8',shade:'#a9a9cb',wisps:.5},
 gold:{top:'#1f62ae',mid:'#6fa9d4',low:'#f6dcae',lit:'#ffedc6',body:'#f3cfa6',shade:'#a99fc4',glow:'#ffdf9c',wisps:.55},
 sunset:{top:'#3d3a86',mid:'#b0608e',low:'#ffa45e',lit:'#ffc98c',body:'#ee8a78',shade:'#6d4f92',glow:'#ffd077',wisps:.8,clouds:.9},
 dawn:{top:'#4478bd',mid:'#a9b6d8',low:'#ffd3a4',lit:'#fff0d2',body:'#f4c8b4',shade:'#a093c4',glow:'#ffe2ac',wisps:.7},
 night:{top:'#0a1442',mid:'#1b2f78',low:'#3f5ca8',lit:'#6f88cf',body:'#34498f',shade:'#17235a',stars:1.6,clouds:.55,wisps:.25},
 rain:{top:'#33456a',mid:'#56708f',low:'#93a7b8',deckLit:'#a9b9c8',deckDark:'#3b4b6b',deck:.92,clouds:0},
 overcast:{top:'#7f97ad',mid:'#a9bac6',low:'#dbe2e2',deckLit:'#f3f2ea',deckDark:'#8c9db4',deck:.86,clouds:.6,lit:'#f7f4ea',body:'#d5d9dd',shade:'#97a5bd'},
 desert:{top:'#1f7cc0',mid:'#74bcd8',low:'#f3e0b4',lit:'#fff3d6',body:'#f3dcc0',shade:'#b9a8c0',clouds:.55,wisps:.7},
 space:{top:'#04051a',mid:'#0c0b30',low:'#1c1546',stars:2.4,clouds:0},
 summer:{top:'#1457b4',mid:'#4a9ade',low:'#c6e2ea',lit:'#fff2d4',body:'#f0dcc4',shade:'#a3a6cd',wisps:.4,clouds:1.1},
 sea:{top:'#0f5cc0',mid:'#3f9ee2',low:'#c4e9ee',lit:'#fffaee',body:'#e9ecf0',shade:'#9db4d8',wisps:.75,clouds:1.15},
 winter:{top:'#6f7dba',mid:'#c3a6cc',low:'#ffd9c4',lit:'#ffe9d8',body:'#efbcc4',shade:'#9a88bc',glow:'#ffe0b8',wisps:.5},
 storm:{top:'#141f48',mid:'#243766',low:'#4a628e',deckLit:'#6f87ae',deckDark:'#141d42',deck:1,clouds:0},
 underwater:{top:'#cfe8b0',mid:'#5fb08c',low:'#1c6a5c',deckLit:'#e6f2c0',deckDark:'#4c9a7c',deck:.7,clouds:0},
 golden_low:{top:'#2a5fae',mid:'#86a6cc',low:'#ffd08a',lit:'#ffeabc',body:'#f6bd8a',shade:'#8f86bc',glow:'#ffd27c',wisps:.6}};
const mood=(sky,o)=>({sky:{...SKY[sky],sun:o.key[2]},exp:1,con:1.12,sat:1.16,soft:.05,cool:[.95,1.0,1.09],fill:.75,warm:[1.03,1.0,.95],...o});
export const LIGHTS={
 day:mood('day',{hemi:['#86aef0','#a8948c',1.6],key:['#ffe6c0',3.5,[-6.4,4.3,3.6],16],fog:['#a9c8e2',.012],exp:1.1,card:{mul:[1,.985,.95],shade:[.70,.72,.90],amt:.75}}),
 gold:mood('gold',{hemi:['#80a0ee','#a07a74',1.6],key:['#ffd193',3.9,[-6.6,3.4,3.2],16],fog:['#dcc4b4',.012],exp:1.1,card:{mul:[1,.95,.85],shade:[.68,.64,.84],amt:.85}}),
 sunset:mood('sunset',{lamps:.7,hemi:['#7f7ad0','#8a4a68',1.7],key:['#ff9a58',4.2,[-6.6,2.5,2.8],14],fog:['#c87c90',.016],exp:1.24,sat:1.14,cool:[.98,.92,1.14],warm:[1.05,.99,.92],card:{mul:[1,.86,.76],shade:[.60,.48,.74],amt:.95}}),
 dawn:mood('dawn',{lamps:.35,hemi:['#8aa4ea','#a87c78',1.6],key:['#ffcf98',3.8,[6.6,3.1,3],16],fog:['#d6bfc8',.015],exp:1.02,card:{mul:[1,.94,.87],shade:[.70,.66,.86],amt:.85}}),
 night:mood('night',{hemi:['#3a55d6','#2c2f78',2.2],key:['#9cb8ff',2.3,[-5.4,5,3.4],14],fog:['#2a4192',.018],exp:1.32,con:1.08,sat:1.2,moon:1,cool:[.92,.96,1.14],warm:[1.04,1,.94],bloom:.55,card:{mul:[.74,.81,1],shade:[.38,.44,.80],amt:.8}}),
 rain:mood('rain',{lamps:.55,hemi:['#7396e6','#4e5f92',2.3],key:['#b9d2f8',1.5,[4,6.6,3.6],10],fog:['#6f88a4',.026],exp:1.34,sat:1.14,soft:.12,warm:[1.02,1,.97],card:{mul:[.86,.91,.98],shade:[.58,.64,.82],amt:.6}}),
 overcast:mood('overcast',{hemi:['#b4c4ea','#8b8688',2.05],key:['#fff4e2',2,[-4.6,6.4,3.8],10],fog:['#b4c4d2',.018],exp:1.02,sat:1.14,soft:.12,card:{mul:[.96,.97,.98],shade:[.74,.77,.88],amt:.5}}),
 desert:mood('desert',{hemi:['#90ace8','#c08a64',1.5],key:['#ffe2aa',4,[-6.4,3.9,3.4],16],fog:['#e8cfae',.011],exp:1.0,card:{mul:[1,.97,.9],shade:[.74,.68,.82],amt:.8}}),
 space:mood('space',{hemi:['#5a56c8','#33286a',1.3],key:['#fff0d8',4.2,[-6,4,3.6],16],fog:['#1c1640',.004],card:{mul:[.97,.96,1],shade:[.40,.38,.70],amt:1}}),
 summer:mood('summer',{hemi:['#80abf0','#8a9470',1.6],key:['#ffe2b0',3.9,[-6.6,3.8,3.2],16],fog:['#9cc2e2',.012],exp:1.14,sat:1.22,card:{mul:[1,.98,.92],shade:[.68,.71,.88],amt:.8}}),
 sea:mood('sea',{hemi:['#8ab2f2','#a8a08c',1.6],key:['#fff0d2',3.8,[-5.6,5,3.6],16],fog:['#a4d4ea',.010],sat:1.22,warm:[1.02,1.0,.97],card:{mul:[1,1,.97],shade:[.72,.79,.94],amt:.7}}),
 winter:mood('winter',{lamps:.5,hemi:['#93a4f2','#a08cc4',1.7],key:['#ffc8c4',3,[-6.8,2.7,2.6],14],fog:['#d8bcd2',.016],exp:1.06,sat:1.12,cool:[.95,.96,1.12],warm:[1.03,.99,.97],card:{mul:[1,.94,.93],shade:[.66,.66,.90],amt:.85}}),
 storm:mood('storm',{lamps:.9,hemi:['#5f7fd0','#35466e',2.5],key:['#b4c8f4',2.3,[4.4,6,3.4],10],fog:['#2c4070',.028],exp:1.36,con:1.14,sat:1.14,soft:.1,cool:[.90,.97,1.14],warm:[1.0,1,1],bloom:.5,card:{mul:[.74,.80,.95],shade:[.38,.44,.70],amt:.85}}),
 underwater:mood('underwater',{lamps:.4,hemi:['#5cc8a4','#1c5a58',1.9],key:['#e4ffc0',2.4,[-2.4,7,2.6],8],fog:['#2f8a74',.085],exp:1.04,con:1.02,sat:1.1,soft:.16,cool:[.86,1.04,1.02],warm:[.97,1.04,.92],rays:1,bloom:.6,card:{mul:[.76,.96,.82],shade:[.26,.56,.52],amt:.8}}),
 golden_low:mood('golden_low',{lamps:.35,hemi:['#7392ea','#8a6484',1.75],key:['#ffc07a',5,[-7,1.95,1.1],14],fog:['#e6b68e',.014],exp:1.18,sat:1.2,rays:.35,bloom:.55,warm:[1.05,1,.92],card:{mul:[1,.93,.80],shade:[.60,.56,.84],amt:1}}),
 // interiors: a warm key slanting in from one side, lilac shade, cool or warm practicals added by the set
 room:mood('day',{hemi:['#c9b4d6','#a8785c',1.7],key:['#ffe0ae',3.1,[-4.6,5,5],7],fog:['#d8bfae',.008],exp:1.12,soft:.09,con:1.1,sat:1.12,cool:[.97,.96,1.07],card:{mul:[1,.975,.93],shade:[.76,.72,.88],amt:.6}}),
 lamp:mood('night',{hemi:['#a87ca4','#5c3646',1.3],key:['#ffb870',3,[-4.6,4.4,4.4],7],fog:['#6a4458',.014],exp:1.3,soft:.09,sat:1.12,cool:[.98,.93,1.10],bloom:.55,card:{mul:[1,.90,.76],shade:[.56,.42,.58],amt:.85}}),
 cool:mood('overcast',{hemi:['#9fb8e8','#747c94',1.75],key:['#f4f6ee',2.9,[4.6,5,4.6],7],fog:['#9cb4c8',.010],exp:1.04,soft:.09,sat:1.14,warm:[1.02,1,.97],card:{mul:[.97,.99,1],shade:[.68,.75,.90],amt:.65}}),
 dim:mood('night',{hemi:['#5468c4','#3a3262',1.7],key:['#ffd08c',2.3,[-4.8,4.6,3.8],7],fog:['#2c3468',.022],exp:1.3,soft:.09,sat:1.14,cool:[.92,.95,1.14],bloom:.55,card:{mul:[.90,.86,.86],shade:[.42,.44,.72],amt:.9}}),
 neon:mood('night',{hemi:['#8a56e0','#2c3488',1.7],key:['#ff86c4',2.6,[-4.8,4.4,4.2],7],fog:['#45308c',.018],exp:1.36,soft:.09,sat:1.2,cool:[.94,.92,1.14],warm:[1.03,.97,1.02],bloom:.6,card:{mul:[1,.84,.96],shade:[.46,.42,.88],amt:.9}}),
 stage:mood('night',{hemi:['#a487b8','#5c2a40',1.35],key:['#ffe4b0',4,[-3,6.4,4.6],8],fog:['#4c2840',.014],exp:1.2,soft:.07,sat:1.14,bloom:.5,card:{mul:[1,.97,.90],shade:[.56,.46,.62],amt:.8}})};
// The light itself, for every lit material. three's chunks are replaced once, before the first material is made.
const CH=THREE.ShaderChunk;
// Painterly two-tone falloff. The side away from the light gets nothing from it: only the blue of the sky.
CH.gradientmap_pars_fragment=CH.gradientmap_pars_fragment.replace(/vec3 getGradientIrradiance[\s\S]*$/,`vec3 getGradientIrradiance(vec3 normal,vec3 lightDirection){float d=dot(normal,lightDirection);return vec3(smoothstep(-.10,.30,d)*.80+.20*smoothstep(.2,.9,d));}
`);
// Shadows that are sharp at the foot and widen with distance. shadowRadius = widening in map units per unit of depth (set by the stage), so an edge keeps its
// width in metres whatever the size of the map. The slope of the receiving surface is followed, which is what lets a wide edge lie clean under a low sun.
CH.shadowmap_pars_fragment=CH.shadowmap_pars_fragment.replace(/float getShadow\([\s\S]*?\n\t}\n(?=[\s\S]*?(cubeToUV|vec2 cubeToUV))/,`float getShadow(sampler2D shadowMap,vec2 shadowMapSize,float shadowIntensity,float shadowBias,float shadowRadius,vec4 shadowCoord){
  vec3 c=shadowCoord.xyz/shadowCoord.w,dx=dFdx(c),dy=dFdy(c);if(c.x<=0.||c.x>=1.||c.y<=0.||c.y>=1.||c.z>1.)return 1.;
  float det=dx.x*dy.y-dx.y*dy.x;vec2 g=abs(det)>1e-14?vec2(dy.y*dx.z-dx.y*dy.z,dx.x*dy.z-dy.x*dx.z)/det:vec2(0.);float gl=length(g),gm=5.*shadowIntensity;if(gl>gm)g*=gm/gl;c.z+=shadowBias;
  float turn=6.2831853*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),tx=1./shadowMapSize.x,R=max(shadowRadius*.075,tx*2.),sum=0.,n=0.;
  for(int i=0;i<18;i++){float f=(float(i)+.5)/18.,a=turn+float(i)*2.3999632;vec2 o=vec2(cos(a),sin(a))*f*sqrt(f)*R;float z=unpackRGBAToDepth(texture2D(shadowMap,c.xy+o)),r=c.z+dot(g,o);if(z<r){sum+=r-z;n+=1.;}}
  if(n<.5)return 1.;R=clamp(sum/n*shadowRadius,tx*1.3,R);float s=0.;
  for(int i=0;i<26;i++){float f=(float(i)+.5)/26.,a=turn+float(i)*2.3999632;vec2 o=vec2(cos(a),sin(a))*sqrt(f)*R;s+=step(c.z+dot(g,o),unpackRGBAToDepth(texture2D(shadowMap,c.xy+o)));}
  vec2 e=abs(c.xy-.5)*2.;return mix(s/26.,1.,smoothstep(.90,1.,max(e.x,e.y)));}
`);
CH.fog_fragment=`#ifdef USE_FOG
 float fogAt=max(0.,vFogDepth-FOG_NEAR)*fogDensity,fogFactor=(1.-exp(-fogAt*fogAt-fogAt*.25))*.94;gl_FragColor.rgb=mix(gl_FragColor.rgb,fogColor,fogFactor);
#endif`.replace('FOG_NEAR','min(6.,.09/fogDensity)');
