// Lettering. A Mac keeps its own fonts. Windows has no slab font of its own, so Rockwell is used where Office installed it, then heavy fonts that every Windows 10 and 11 has.
export const WIN=/Windows/.test(globalThis.navigator?.userAgent||'');
export const slab=mac=>WIN?'"Rockwell","Rockwell Nova","Segoe UI Black","Arial Black","Georgia",serif':mac;
export const plain=mac=>WIN?'"Segoe UI","Arial",sans-serif':mac;
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const lerp=(a,b,k)=>a+(b-a)*k;
export const smooth=x=>{x=clamp(x);return x*x*(3-2*x)};
export const outCubic=x=>1-(1-clamp(x))**3;
export const outExpo=x=>x>=1?1:1-2**(-10*clamp(x));
export const back=x=>{x=clamp(x)-1;return 1+2.2*x*x*x+1.2*x*x};
export const pulse=(e,d,i=.16,o=.2)=>smooth(e/Math.min(i,d/2))*smooth((d-e)/Math.min(o,d/2));
export const hash=(a,b=0)=>{const x=Math.sin(a*127.1+b*311.7+7.3)*43758.5453;return x-Math.floor(x)};
export function seedOf(s){let h=2166136261;for(const c of String(s)){h^=c.charCodeAt(0);h=Math.imul(h,16777619)}return h>>>0}
export function rng(seed){let a=typeof seed==='number'?seed>>>0:seedOf(seed);return()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
// Smooth 1D value noise, used for drift. Pure function of time so seeking in any order gives the same frame.
export const noise=(x,s=0)=>{const i=Math.floor(x),f=x-i;return lerp(hash(i,s),hash(i+1,s),smooth(f))*2-1};
const hx=c=>{c=c.replace('#','');return[0,2,4].map(i=>parseInt(c.slice(i,i+2),16))};
export const rgba=(c,a=1)=>`rgba(${hx(c).join(',')},${a})`;
export const mix=(a,b,k)=>{const p=hx(a),q=hx(b);return'#'+p.map((v,i)=>Math.round(clamp(lerp(v,q[i],k),0,255)).toString(16).padStart(2,'0')).join('')};
export const dark=(c,k)=>mix(c,'#1c0d24',k),light=(c,k)=>mix(c,'#fff3d6',k);
// Named light patterns: [on seconds, off seconds, ...]. The last entry repeats unless the pattern ends.
export const PATTERNS={
 slow:{seq:[.55,.75],loop:true},fast:{seq:[.12,.13],loop:true},
 broken:{seq:[.09,.05,.32,.07,.05,.42,.14,.06,.05,.85],loop:true},
 reply:{seq:[.22,.2,.22,.2,.62,.35],loop:false},pair:{seq:[.24,.22,.24,1.05],loop:true},
 heartbeat:{seq:[.16,.12,.2,.62],loop:true}};
export function lightLevel(name,e){
 const p=PATTERNS[name]||PATTERNS.slow,total=p.seq.reduce((a,b)=>a+b,0);
 if(e<0)return 0;
 if(!p.loop&&e>=total)return null;
 e%=total;let on=true;
 for(const d of p.seq){if(e<d){return on?smooth(e/.05)*(.35+.65*smooth((d-e)/.05)):.02+.4*Math.exp(-e*16)}e-=d;on=!on}
 return 0}
// Chrome on Windows processes the first upload of a canvas slightly differently from every later one, which showed as softer edges on the first
// frame of a scene. Sending each canvas that is redrawn over time once before it is used makes all frames the same.
export const gpu={r:null},warm=t=>{gpu.r?.initTexture(t);return t};
