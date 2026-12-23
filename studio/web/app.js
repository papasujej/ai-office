// AI Office: routes, projects, cast, settings and the activity panel. The film workspace lives in film.js.
import {$,h,fill,icon,say,get,post,ago,nice,mb,pick,text,field,modal,time} from './dom.js';
import * as film from './film.js';
export const S={over:null,opt:null,film:null,crew:false};
let timer,seq=0;
const go=u=>{location.hash=u};
export async function act(body,after){try{const d=await post(body);if(d.id&&d.brief)film.take(d);after?.(d);poll(true);return d}catch(e){say(e.message,true);if(e.stale)film.refresh(true);return null}}

function rail(){
  const o=S.over,at=location.hash.replace(/^#\//,'').split('/')[0],item=(u,i,t)=>h('button.nav',{onclick:()=>go('/'+u),'aria-current':at===u&&'page',title:t},icon(i),h('span',t)),run=o.projects.find(p=>['queued','working'].includes(p.status));
  fill($('#rail'),h('div.brand',h('img',{src:'/icon.svg',alt:''}),h('span','AI Office')),h('button.btn.go',{onclick:()=>{go('/');setTimeout(()=>$('#idea')?.focus(),60)}},icon('plus'),h('span','Generate video')),h('div',{style:{height:'8px'}}),item('','film','Projects'),item('cast','cast','Cast & assets'),
   h('div.rail-foot',run&&at!=='film'&&h('button.chip',{onclick:()=>go('/film/'+run.id)},h('i.dot.busy'),h('span','Working on '+run.title)),
    h('button.chip',{onclick:()=>settings()},h('i.dot.'+(o.skill.ready?'ok':'bad')),h('span',o.skill.ready?'Animation skill ready':'Animation skill missing')),
    h('button.chip',{onclick:()=>settings()},h('i.dot.'+(o.claude.ready?'ok':'bad')),h('span',o.claude.ready?'Claude connected':'Writing by hand')),
    h('button.nav',{onclick:()=>settings(),title:'Settings'},icon('gear'),h('span','Settings'))))}

// ---- projects
const D={text:'',length:50,format:'9:16',files:[],cast:[],keep:true,as:null,link:'',wish:''};
const scripty=t=>t.length>320||(t.match(/[.!?](\s|$)/g)||[]).length>4||t.split('\n').filter(x=>x.trim()).length>3;
function composer(){
  const box=h('div.composer'),draw=()=>{
    const isScript=()=>D.files.some(f=>f.kind==='script')||(D.as??(scripty(D.text)?'script':'topic'))==='script',ref=()=>D.files.some(f=>f.kind==='reference')||D.link;
    const idea=h('textarea#idea',{'aria-label':'Topic or script',placeholder:'A topic, a line of an idea, or a full script. Leave it empty and the team will pitch one.',value:D.text}),as=h('div.as'),drawAs=()=>fill(as,D.text.trim()&&!D.files.some(f=>f.kind==='script')&&h('span.row',pick([['topic','Use as a topic'],['script','Use as my script']],isScript()?'script':'topic',v=>{D.as=v;opts()},'How to use this text')),isScript()&&h('label.row.small',h('input',{type:'checkbox',checked:D.keep,onchange:e=>D.keep=e.target.checked}),'Keep my words exactly')),opts=()=>drawAs();
    idea.addEventListener('input',()=>{D.text=idea.value;drawAs()});
    const file=h('input',{type:'file',multiple:true,hidden:true,accept:'.txt,.md,.srt,.vtt,.docx,.rtf,.mp4,.mov,.m4v,.webm,.jpg,.jpeg,.png,.webp,.gif',onchange:()=>take(file.files)});
    const lib=S.over.library;
    fill(box,idea,D.files.length>0&&h('div.row',D.files.map(f=>h('span.pill',(f.kind==='script'?'Script: ':'Reference: ')+f.name,h('button',{'aria-label':'Remove '+f.name,onclick:()=>{D.files=D.files.filter(x=>x!==f);draw()}},icon('x'))))),
     D.cast.length>0&&h('div.row',D.cast.map(k=>h('span.pill','With '+(lib.find(c=>c.key===k)?.name||'character'),h('button',{'aria-label':'Remove character',onclick:()=>{D.cast=D.cast.filter(x=>x!==k);draw()}},icon('x'))))),
     ref()&&h('div.two',text(D.wish,v=>D.wish=v,{placeholder:'What do you like about the reference?',live:true,'aria-label':'What you like about the reference'}),text(D.link,v=>{D.link=v},{placeholder:'Reference link (kept as a note, never opened)',live:true,'aria-label':'Reference link'})),
     h('div.row',h('button.btn.small',{onclick:()=>file.click()},icon('clip'),'Add script or reference'),file,!ref()&&h('button.btn.small.quiet',{onclick:()=>{D.link=' ';draw()}},'Add a link'),lib.length>0&&pick([['','Add a character'],...lib.filter(c=>!D.cast.includes(c.key)).map(c=>[c.key,c.name])],'',v=>{if(v)D.cast.push(v);draw()},'Reuse a character'),h('span.grow'),
      pick([20,30,40,50,60,75,90].map(n=>[n,`${n} seconds`]),D.length,v=>D.length=+v,'Length'),pick([['9:16','Vertical 9:16'],['16:9','Wide 16:9'],['1:1','Square 1:1']],D.format,v=>D.format=v,'Shape'),
      h('button.btn.go',{onclick:async e=>{const b=e.currentTarget;b.disabled=true;const s=isScript(),d=await act({op:'create',topic:s?'':D.text,script:s?D.text:'',keep:D.keep,length:D.length,format:D.format,cast:D.cast,wish:D.wish,link:D.link.trim(),files:D.files.map(f=>f.token),kind:'auto'});b.disabled=false;if(d){Object.assign(D,{text:'',files:[],cast:[],as:null,link:'',wish:''});go('/film/'+d.id)}}},'Generate video')),as);drawAs()};
  async function take(list){for(const f of [...list].slice(0,3)){try{say(`Reading ${f.name}…`);const r=await fetch('/api/upload?name='+encodeURIComponent(f.name),{method:'POST',body:f}),d=await r.json();if(!r.ok)throw new Error(d.error);D.files.push(d);say(d.kind==='script'?`Script read: ${d.text.split(/\s+/).length} words.`:'Reference added.')}catch(e){say(e.message,true)}}draw()}
  box.addEventListener('dragover',e=>{e.preventDefault();box.classList.add('drop')});box.addEventListener('dragleave',()=>box.classList.remove('drop'));box.addEventListener('drop',e=>{e.preventDefault();box.classList.remove('drop');take(e.dataTransfer.files)});draw();return box}
const STEP=['','Concept','Ready to approve','Ready to review','Changes to make','Approved'];
const card=p=>h('button.film',{onclick:()=>go('/film/'+p.id)},h('span.art',p.image?h('img',{src:p.image,alt:'',loading:'lazy'}):icon('film'),['queued','working'].includes(p.status)?h('span.tag.busy','Working'):['blocked','interrupted'].includes(p.status)?h('span.tag.warn','Needs you'):p.test?h('span.tag','Test pilot'):null),h('b',p.title),h('span.small.muted',[['queued','working'].includes(p.status)?p.note:p.exported&&p.step===5?'Exported':STEP[p.step],p.seconds&&time(p.seconds),ago(p.updated)].filter(Boolean).join(' · ')));
function home(){const o=S.over;return h('div',h('div.make',h('h1','What should we make?'),composer(),!o.claude.ready&&h('p.small.soft',`${o.claude.why} You can still write the concept yourself and produce the film. ${o.claude.fix}`)),
  o.projects.length?[h('div.section',h('h2','Projects')),h('div.grid',o.projects.map(card))]:h('p.muted',{style:{textAlign:'center'}},'Your films will appear here.'))}

// ---- cast, places and sounds
function assets(){const o=S.over,opt=S.opt;return h('div.stack',{style:{gap:'30px'}},
  h('section',h('div.section',h('h1','Cast')),o.library.length?h('div.cast-row',o.library.map(c=>h('div.stack',{style:{gap:'8px'}},c.sheet&&h('img',{src:c.sheet,alt:`Model sheet of ${c.name}`}),h('div.row',h('b.grow',c.name),h('button.btn.small',{onclick:()=>{D.cast=[...new Set([...D.cast,c.key])];go('/')}},'Use in a film'),h('button.x',{'aria-label':`Remove ${c.name} from the library`,title:'Remove from the library',onclick:()=>act({op:'drop_cast',key:c.key},()=>say(`${c.name} was moved out of the library. Films that use them are unchanged.`))},icon('x'))),h('span.small.muted',[c.role,c.film&&`from ${c.film}`].filter(Boolean).join(' · '))))):h('p.muted','Save a character from any film and they will wait here with the same face, clothes and voice.')),
  h('section',h('div.section',h('h1','Places'),h('span.muted.small','Built into the animation skill')),h('div.grid',Object.keys(opt.sets).map(k=>h('div.film',h('span.art',h('img',{src:`/set-${k}.jpg`,alt:'',loading:'lazy'})),h('b',nice(k)))))),
  h('section.two',h('div.card',h('h2','Props'),h('p.soft.small',{style:{marginTop:'8px'}},opt.props.map(nice).join(', '))),h('div.card',h('h2','Sounds and music'),h('p.soft.small',{style:{marginTop:'8px'}},`${opt.sounds.map(nice).join(', ')}. Music moods: ${opt.moods.join(', ')}. All made by code on this Mac, so nothing needs a licence.`))))}
async function settings(){
  const d=modal(),draw=()=>{const o=S.over,k=o.skill;fill(d,h('div.stack',h('div.row',h('h2.grow','Settings'),h('button.x',{'aria-label':'Close',onclick:()=>d.close()},icon('x'))),
   h('section',h('h3','Animation skill'),h('p.small.soft',{style:{margin:'4px 0 6px'}},k.ready?`${k.name} is the only way this studio animates.`:'Animation is paused until the missing parts are back. Nothing else is used in its place. You can still write and edit.'),k.items.map(i=>h('div.need',h('i.dot.'+(i.ok?'ok':'bad')),h('div',h('b',i.name),h('div.small.muted',i.ok?i.detail:i.fix)))),h('button.btn',{style:{marginTop:'12px'},onclick:()=>act({op:'check'},r=>{Object.assign(S.over,r);draw();rail();say(r.skill.ready?'Everything is in place.':'Something is still missing.',!r.skill.ready)})},k.ready?'Check again':'Retry')),
   h('section.stack',h('h3','Claude'),h('p.small.soft',o.claude.why+' '+o.claude.fix),h('label.row',h('input',{type:'checkbox',checked:o.settings.claude,onchange:e=>set({claude:e.target.checked})}),'Let the team write, storyboard and revise with Claude'),h('label.row',h('input',{type:'checkbox',checked:o.settings.look,onchange:e=>set({look:e.target.checked})}),'Let the reviewer look at frames of each cut'),field('Model',pick([['sonnet','Sonnet: balanced (default)'],['haiku','Haiku: costs the least'],['opus','Opus: strongest, costs the most']],o.settings.model,v=>set({model:v})))),
   h('p.small.muted','Voices, word timing, sound, animation and editing all run on this Mac. Nothing is published for you.')))},set=b=>act({op:'settings',...b},r=>{Object.assign(S.over,{settings:r.settings,claude:r.claude});draw();rail()});draw()}

// ---- agent activity
const CREW=[['Executive Producer','Keeps the record, runs one job at a time',null],['Idea Producer','Finds the story',['idea']],['Researcher','Checks facts and saves sources',['research']],['Packaging Producer','Titles, hooks and covers',['packaging']],['Scriptwriter','Writes or keeps your script',['script']],['Character & Continuity Artist','Designs the cast, checks every scene',['cast','staging']],['Storyboard Director','Plans the scenes',['board']],['Voice & Sound Producer','Voices, timing, effects and music',['audition','voice']],['Animator','Preview and final frames',['preview','animate']],['Editor & Captioner','Mix, captions and cover',['edit']],['Review & Revision Director','Inspects cuts and applies notes',['review']],['Delivery Producer','Packs the approved film',['deliver']]];
export function crew(p){
  const el=$('#crew');if(!p){fill(el);return}const j=p.job||{},on=['queued','working'].includes(j.status),st=Object.fromEntries(p.stages.map(s=>[s.name,s])),who=on&&(st[j.stage]?.agent||'Executive Producer'),last=p.events.at(-1),scroll=$('.crew-body')?.scrollTop||0;
  fill(el,h('div.crew-bar',{role:'button',tabindex:0,'aria-expanded':String(S.crew),onclick:e=>{if(e.target.closest('.btn'))return;S.crew=!S.crew;crew(p)},onkeydown:e=>{if(e.key==='Enter'){S.crew=!S.crew;crew(p)}}},icon(S.crew?'down':'up'),h('b','Agent activity'),h('i.dot.'+(on?'busy':['blocked','interrupted'].includes(j.status)?'bad':'ok')),h('span.grow.soft',{style:{overflow:'hidden',textOverflow:'ellipsis',whiteSpace:'nowrap'}},on?`${who}: ${j.note}`:last?`${last.agent}: ${last.text}`:'Waiting'),on&&j.part!=null&&h('span.meter',h('i',{style:{width:`${Math.round(j.part*100)}%`}})),on&&h('button.btn.small',{onclick:()=>act({op:'stop',id:p.id},()=>say('Stopping. Finished work is kept.'))},'Stop')),
   S.crew&&h('div.crew-body',h('div',h('h3','Team'),CREW.map(([n,d,ss])=>{const rows=(ss||[]).map(x=>st[x]).filter(x=>x?.status),busy=who===n,s=rows.filter(x=>x.note||x.status==='working').at(-1),sec=rows.reduce((a,x)=>a+(x.seconds||0),0);return h('div.agent',h('i.dot'+(busy?'.busy':s?.status==='stopped'?'.bad':s?.status==='done'?'.ok':'')),h('div',h('b',n),h('small',busy?j.note:s?.note||d)),h('span.small.muted',sec?`${sec<10?sec.toFixed(1):Math.round(sec)} s`:''))}),p.usage&&h('p.small.muted',{style:{marginTop:'10px'}},`Claude: ${p.usage.calls} calls, ${(p.usage.read/1000).toFixed(1)}k tokens read, ${(p.usage.wrote/1000).toFixed(1)}k written, on your own API key.`)),
     h('div',h('h3','Log'),[...p.events].reverse().slice(0,120).map(e=>h('div.ev.'+e.kind,h('time',new Date(e.t*1000).toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'})),h('div',h('b',e.agent+' '),h('span.soft',e.text)))))));const b=$('.crew-body');if(b)b.scrollTop=scroll}

// ---- routes and polling
async function route(){
  const[a,b]=location.hash.replace(/^#\//,'').split('/'),m=$('#main');film.leave(a==='film'?b:null);rail();m.className='';
  if(a==='film'&&b){m.className='fixed';await film.open(b,m);return}
  crew(null);fill(m,a==='cast'?assets():home());m.scrollTop=0}
export async function poll(now){
  clearTimeout(timer);const my=++seq;try{
    if(now||!poll.at||Date.now()-poll.at>5000){const o=await get('/api');poll.at=Date.now();const was=JSON.stringify(S.over?.projects);S.over=o;rail();if(was!==JSON.stringify(o.projects)&&!location.hash.startsWith('#/film')&&!document.activeElement?.closest?.('.composer')){const k=$('#main .grid');if(k&&!location.hash.replace('#/',''))fill(k,o.projects.map(card))}}
    await film.refresh();$('#offline')?.remove()
  }catch(e){if(!$('#offline'))document.body.append(h('dialog#offline',{open:true,style:{position:'fixed',top:'18px',margin:'0 auto',zIndex:50}},h('b','The studio is not running.'),h('p.small.soft','Open it again from its shortcut. Your work is saved.')))}
  if(my===seq)timer=setTimeout(poll,film.busy()?900:document.hidden?8000:3000)}
addEventListener('hashchange',route);
(async()=>{try{[S.over,S.opt]=await Promise.all([get('/api'),get('/api/options')]);await route();poll()}catch(e){fill($('#main'),h('div.card',h('h2','The studio could not open'),h('p.soft',e.message)))}})();
