// Small shared helpers. Everything is a pure function of its input, so any frame can be drawn in any order and always looks the same.
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const lerp=(a,b,k)=>a+(b-a)*k;
export const inv=(a,b,x)=>clamp((x-a)/(b-a));
export const smooth=x=>{x=clamp(x);return x*x*(3-2*x)};
export const smoother=x=>{x=clamp(x);return x*x*x*(x*(x*6-15)+10)};          // kit motion.js M.smooth
export const outCubic=x=>1-(1-clamp(x))**3;                                   // kit M.easeOut
export const outExpo=x=>x>=1?1:1-2**(-10*clamp(x));
export const inCubic=x=>clamp(x)**3;
export const back=(x,s=1.7)=>{x=clamp(x)-1;return x*x*((s+1)*x+s)+1};         // kit M.back: overshoot, then settle
export const spring=(t,freq=3,damp=5)=>{t=Math.max(0,t);return 1-Math.exp(-damp*t)*Math.cos(freq*2*Math.PI*t)};
export const glide=x=>smoother(1-(1-clamp(x))**1.55);                         // camera move: quick start, long soft landing
export const pulse=(e,d,i=.16,o=.2)=>smooth(e/Math.min(i,d/2))*smooth((d-e)/Math.min(o,d/2));
export const hash=(a,b=0)=>{const x=Math.sin(a*127.1+b*311.7+7.3)*43758.5453;return x-Math.floor(x)};
export function seedOf(s){let h=2166136261;for(const c of String(s)){h^=c.charCodeAt(0);h=Math.imul(h,16777619)}return h>>>0}
export function rng(seed){let a=typeof seed==='number'?seed>>>0:seedOf(seed);return()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
export const noise=(x,s=0)=>{const i=Math.floor(x),f=x-i;return lerp(hash(i,s),hash(i+1,s),smooth(f))*2-1};
const hx=c=>{c=c.replace('#','');if(c.length===3)c=[...c].map(x=>x+x).join('');return[0,2,4].map(i=>parseInt(c.slice(i,i+2),16))};
export const rgba=(c,a=1)=>`rgba(${hx(c).join(',')},${a})`;
export const mix=(a,b,k)=>{const p=hx(a),q=hx(b);return'#'+p.map((v,i)=>Math.round(clamp(lerp(v,q[i],k),0,255)).toString(16).padStart(2,'0')).join('')};
export const dark=(c,k)=>mix(c,'#1c0f1c',k),light=(c,k)=>mix(c,'#fff6dc',k);
export const D2R=Math.PI/180;
// Canvas textures are sent to the graphics chip once before first use, so the first frame of a scene equals every later one.
export const gpu={r:null},warm=t=>{gpu.r?.initTexture(t);return t};
