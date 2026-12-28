// Small helpers: build elements, icons, talk to the local server, short messages.
export const $=(s,r=document)=>r.querySelector(s);
export function h(tag,props,...kids){
  const [,name,rest]=tag.match(/^([a-z0-9]*)(.*)$/i),e=document.createElement(name||'div');
  for(const m of rest.matchAll(/([.#])([\w-]+)/g))m[1]==='.'?e.classList.add(m[2]):e.id=m[2];
  if(props&&(typeof props!=='object'||props instanceof Node||Array.isArray(props))){kids.unshift(props);props=null}
  for(const[k,v]of Object.entries(props||{})){
    if(v==null||v===false)continue;
    if(k.startsWith('on'))e.addEventListener(k.slice(2),v);
    else if(k==='style')for(const[a,b]of Object.entries(v))a.startsWith('--')?e.style.setProperty(a,b):e.style[a]=b;
    else if(k==='value')e.value=v;
    else if(k==='class')e.className+=' '+v;
    else e.setAttribute(k,v===true?'':v)}
  add(e,kids);if(props&&props.value!=null)e.value=props.value;return e}
export function add(e,kids){for(const k of [].concat(kids).flat(9))if(k!=null&&k!==false&&k!=='')e.append(k);return e}
export const fill=(e,...kids)=>{e.replaceChildren();return add(e,kids)};
const P={plus:'M12 5v14M5 12h14',film:'M4 5h16v14H4zM8 5v14M16 5v14M4 9.5h4M4 14.5h4M16 9.5h4M16 14.5h4',cast:'M9 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7zM2.5 20c0-3.6 2.9-6 6.5-6s6.500 2.400 6.500 6M16 4.500a3.500 3.500 0 0 1 0 6.500M18.500 14.500c1.900.900 3 2.700 3 5',box:'M4 8h16v12H4zM3 4h18v4H3zM10 12h4',gear:'M12 15.500a3.500 3.500 0 1 0 0-7 3.500 3.500 0 0 0 0 7zM12 2.500v3M12 18.500v3M2.500 12h3M18.500 12h3M5.300 5.300l2.100 2.100M16.600 16.600l2.100 2.100M18.700 5.300l-2.100 2.100M7.400 16.600l-2.100 2.100',x:'M6 6l12 12M18 6L6 18',play:'M7 4.500v15l12-7.500z',pause:'M7 5h3.500v14H7zM13.500 5H17v14h-3.500z',prev:'M18 5v14L8 12zM6 5v14',next:'M6 5v14l10-7zM18 5v14',up:'M6 15l6-6 6 6',down:'M6 9l6 6 6-6',left:'M15 6l-6 6 6 6',right:'M9 6l6 6-6 6',warn:'M12 4l9.500 16h-19zM12 10v4.500M12 17.300v.200',info:'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 11v5.500M12 7.500v.200',clip:'M20 11l-8.500 8.500a5 5 0 0 1-7-7L13 4a3.300 3.300 0 0 1 4.700 4.700L9.300 17a1.700 1.700 0 0 1-2.400-2.400L14.500 7',cc:'M3 5h18v14H3zM10.500 10.500a2 2 0 1 0 0 3M17 10.500a2 2 0 1 0 0 3',guide:'M4 4h16v16H4zM4 15h16M16 4v11',full:'M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5',back:'M19 12H5M11 6l-6 6 6 6',star:'M12 3.500l2.600 5.400 5.900.800-4.300 4.100 1 5.900L12 16.900l-5.200 2.800 1-5.900L3.500 9.700l5.900-.800z',sound:'M4 9.500v5h4l5 4v-13l-5 4zM16.500 9a4 4 0 0 1 0 6',mute:'M4 9.500v5h4l5 4v-13l-5 4zM17 9.500l5 5M22 9.500l-5 5',loop:'M17 3l3.500 3.500L17 10M20 6.500H8a4.500 4.500 0 0 0-4.500 4.500M7 21l-3.500-3.500L7 14M4 17.500h12a4.500 4.500 0 0 0 4.500-4.500',copy:'M8 8h12v12H8zM4 16V4h12',dice:'M4 4h16v16H4zM8.500 8.500v.010M15.500 8.500v.010M12 12v.010M8.500 15.500v.010M15.500 15.500v.010',reset:'M4 5v5h5M4.600 10a8 8 0 1 1-.600 4',pen:'M4 20l1-4.500L16 4.500l3.500 3.500L8.500 19z'};
export function icon(n){const s=document.createElementNS('http://www.w3.org/2000/svg','svg');s.setAttribute('viewBox','0 0 24 24');s.setAttribute('class','icon');s.setAttribute('aria-hidden','true');const p=document.createElementNS('http://www.w3.org/2000/svg','path');p.setAttribute('d',P[n]);s.append(p);return s}
let tid;export function say(text,bad){const t=$('#toast');t.textContent=text;t.className='show'+(bad?' err':'');clearTimeout(tid);tid=setTimeout(()=>t.className='',bad?7000:3200)}
export async function get(u){const r=await fetch(u);const d=await r.json().catch(()=>({}));if(!r.ok)throw Object.assign(new Error(d.error||'The studio did not answer.'),{code:r.status});return d}
export async function post(body){let r;try{r=await fetch('/api',{method:'POST',headers:{'Content-Type':'application/json',...(body.op==='voice_import'?{'X-Import':'1'}:{})},body:JSON.stringify(body)})}catch{throw new Error('The studio is not running. Open it again from its shortcut.')}const d=await r.json().catch(()=>({}));if(!r.ok)throw Object.assign(new Error([d.error||'That did not work.',d.fix].filter(Boolean).join(' ')),{stale:d.stale});return d}
export const time=s=>{s=Math.max(0,s||0);return`${Math.floor(s/60)}:${String(Math.floor(s%60)).padStart(2,'0')}`};
export const tenth=s=>`${Math.floor(s/60)}:${(s%60).toFixed(1).padStart(4,'0')}`;
export const ago=t=>{const m=(Date.now()/1000-t)/60;return m<1?'just now':m<60?`${Math.floor(m)} min ago`:m<1440?`${Math.floor(m/60)} h ago`:new Date(t*1000).toLocaleDateString(undefined,{day:'numeric',month:'short'})};
export const nice=s=>{s=String(s??'').replace(/_/g,' ');return s.charAt(0).toUpperCase()+s.slice(1)};
export const mb=b=>b>1e6?`${(b/1e6).toFixed(1)} MB`:`${Math.max(1,Math.round(b/1e3))} KB`;
export function pick(opts,value,on,label){const s=h('select',{'aria-label':label,onchange:()=>on(s.value)});const put=(at,o)=>{const[v,t]=Array.isArray(o)?o:[o,nice(o)];at.append(h('option',{value:v},t))};for(const o of opts){if(o&&o.g){const g=h('optgroup',{label:o.g});o.o.forEach(x=>put(g,x));if(o.o.length)s.append(g)}else put(s,o)}if(value!=null&&![...s.options].some(o=>o.value===String(value)))s.append(h('option',{value},nice(value)));s.value=value??'';return s}
export function text(value,on,props={}){const big=props.rows,e=h(big?'textarea':'input',{...props,type:big?null:props.type||'text',value:value??'',onchange:()=>on(e.value)});if(props.live)e.addEventListener('input',()=>on(e.value));if(big&&props.auto){const fit=()=>{e.style.height='auto';e.style.height=e.scrollHeight+2+'px'};e.addEventListener('input',fit);requestAnimationFrame(fit)}return e}
export const field=(name,el,hint)=>h('label.f',h('span',name),el,hint&&h('span.muted',hint));
export function num(value,on,{min=0,max=10,step=.1,label}={}){const e=h('input',{type:'number',min,max,step,'aria-label':label,value:value??'',onchange:()=>{let v=e.value===''?null:Math.min(max,Math.max(min,+e.value));e.value=v??'';on(v)}});return e}
export function modal(...kids){const d=h('dialog',{onclose:()=>d.remove()},kids);document.body.append(d);d.showModal();return d}
let voice=null;export function speak(url,btn){if(voice){voice.pause();const same=voice.btn===btn;voice.btn&&fill(voice.btn,icon('play'));voice=null;if(same)return}const a=new Audio(url);voice=a;a.btn=btn;fill(btn,icon('pause'));a.onended=a.onerror=()=>{fill(btn,icon('play'));if(voice===a)voice=null};a.play().catch(()=>say('That recording could not be played.',true))}
