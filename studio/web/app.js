// AI Office: routes, projects, cast, settings and the activity panel. The film workspace lives in film.js.
import {$,h,fill,icon,say,get,post,ago,nice,mb,pick,text,field,modal,time} from './dom.js';
import * as film from './film.js';
export const S={over:null,opt:null,film:null,crew:false};
let timer,seq=0;
const go=u=>{location.hash=u};
export async function act(body,after){try{const d=await post(body);if(d.id&&d.brief)film.take(d);after?.(d);poll(true);return d}catch(e){say(e.message,true);if(e.stale)film.refresh(true);return null}}

function rail(){
  const o=S.over,at=location.hash.replace(/^#\//,'').split('/')[0],item=(u,i,t)=>h('button.nav',{onclick:()=>go('/'+u),'aria-current':at===u&&'page',title:t},icon(i),h('span',t)),run=o.projects.find(p=>p.status==='working')||o.projects.find(p=>p.status==='queued');
  fill($('#rail'),h('div.brand',h('img',{src:'/icon.svg',alt:''}),h('span','AI Office')),h('button.btn.go',{onclick:()=>{go('/');setTimeout(()=>$('#idea')?.focus(),60)}},icon('plus'),h('span','Make a film')),h('div',{style:{height:'8px'}}),item('','film','Projects'),item('cast','cast','Cast & assets'),
   h('div.rail-foot',run&&at!=='film'&&h('button.chip',{onclick:()=>go('/film/'+run.id)},h('i.dot.busy'),h('span','Working on '+run.title)),
    h('button.chip',{onclick:()=>settings()},h('i.dot.'+(o.skill.ready?'ok':'bad')),h('span',o.skill.ready?'Animation skill ready':'Animation skill missing')),
    h('button.chip',{onclick:()=>settings()},h('i.dot.'+(o.writer.ready||o.writer.writer==='builtin'?'ok':'bad')),h('span',o.writer.writer==='builtin'?'Built-in writer':(o.writer.writer==='claude'?'Claude':'Local model')+(o.writer.ready?' writes':' is not ready'))),
    h('button.nav',{onclick:()=>settings(),title:'Settings'},icon('gear'),h('span','Settings'))))}

// ---- projects
const D={text:'',length:50,format:'9:16',files:[],cast:[],keep:true,as:null,link:'',wish:'',auto:true,count:1},EMPTY={text:'',files:[],cast:[],as:null,link:'',wish:'',count:1};
const scripty=t=>t.length>320||(t.match(/[.!?](\s|$)/g)||[]).length>4||t.split('\n').filter(x=>x.trim()).length>3;
const isScript=()=>D.files.some(f=>f.kind==='script')||!!D.text.trim()&&(D.as??(scripty(D.text)?'script':'topic'))==='script';
// Who writes, in one honest line.
function writes(){const w=S.over.writer,o=S.opt;if(isScript()&&D.keep)return'Your script is used word for word.'+(w.writer==='claude'?' Claude plans the scenes with your Anthropic key, which costs money on your Anthropic account.':w.writer==='local'?` ${w.model||'A local model'} plans the scenes on ${o.here}, for free.`:' The built-in writer plans the scenes, for free.');
  return w.writer==='claude'?'Claude writes with your own Anthropic key. Every film costs money on your Anthropic account.':w.writer==='local'?`${w.model||'A local model'} writes on ${o.here}. That is free.`:'The built-in writer writes. It is free, works without internet and tells small, simple stories.'}
function composer(){
  const box=h('div.composer'),draw=()=>{
    const ref=()=>D.files.some(f=>f.kind==='reference')||D.link,many=()=>D.auto&&!isScript()?D.count:1;
    const idea=h('textarea#idea',{'aria-label':'Topic or script',placeholder:'What should the film be about? A topic, an idea or a full script. Leave it empty for a surprise.',value:D.text}),as=h('div.as'),count=h('span.row'),who=h('p.small.soft'),make=h('button.btn.go',{onclick:start});
    const tell=()=>{
      fill(as,D.text.trim()&&!D.files.some(f=>f.kind==='script')&&h('span.row',pick([['topic','Use as a topic'],['script','Use as my script']],isScript()?'script':'topic',v=>{D.as=v;tell()},'How to use this text')),isScript()&&h('label.row.small',h('input',{type:'checkbox',checked:D.keep,onchange:e=>{D.keep=e.target.checked;tell()}}),'Keep my words exactly'));
      fill(count,D.auto&&(isScript()?h('span.small.muted','A script makes one film.'):pick(Array.from({length:S.opt.many},(_,i)=>[i+1,i?`${i+1} different films`:'1 film']),D.count,v=>{D.count=+v;tell()},'Number of films')));
      const w=S.over.writer;fill(who,!S.over.skill.ready&&h('b','Parts are missing, so no film can be finished yet. Settings shows which. '),writes(),!w.ready&&w.writer!=='builtin'&&h('b',` It is not ready: ${w.why} ${w.fix}`),' ',h('button.link',{onclick:()=>settings()},'Choose who writes'));make.textContent=many()>1?`Make ${many()} films`:'Make a film'};
    async function start(){make.disabled=true;const s=isScript(),n=many(),d=await act({op:'create',topic:s?'':D.text,script:s?D.text:'',keep:D.keep,length:D.length,format:D.format,cast:D.cast,wish:D.wish,link:D.link.trim(),files:D.files.map(f=>f.token),kind:'auto',auto:D.auto,count:n});make.disabled=false;if(!d)return;Object.assign(D,EMPTY,{files:[],cast:[]});if(n>1){draw();await poll(true);say(`${n} films are in the queue. They are made one after the other.`)}else go('/film/'+d.id)}
    idea.addEventListener('input',()=>{D.text=idea.value;tell()});
    const file=h('input',{type:'file',multiple:true,hidden:true,accept:'.txt,.md,.srt,.vtt,.docx,.rtf,.mp4,.mov,.m4v,.webm,.jpg,.jpeg,.png,.webp,.gif',onchange:()=>take(file.files)});
    const lib=S.over.library,mode=(on,title,about)=>h('label.mode',h('input',{type:'radio',name:'mode',checked:D.auto===on,onchange:()=>{D.auto=on;tell()}}),h('span',h('b',title),h('small',about)));
    fill(box,idea,D.files.length>0&&h('div.row',D.files.map(f=>h('span.pill',(f.kind==='script'?'Script: ':'Reference: ')+f.name,h('button',{'aria-label':'Remove '+f.name,onclick:()=>{D.files=D.files.filter(x=>x!==f);draw()}},icon('x'))))),
     D.cast.length>0&&h('div.row',D.cast.map(k=>h('span.pill','With '+(lib.find(c=>c.key===k)?.name||'character'),h('button',{'aria-label':'Remove character',onclick:()=>{D.cast=D.cast.filter(x=>x!==k);draw()}},icon('x'))))),
     ref()&&h('div.two',text(D.wish,v=>D.wish=v,{placeholder:'What do you like about the reference?',live:true,'aria-label':'What you like about the reference'}),text(D.link,v=>{D.link=v},{placeholder:'Reference link (kept as a note, never opened)',live:true,'aria-label':'Reference link'})),as,
     h('div.row',h('button.btn.small',{onclick:()=>file.click()},icon('clip'),'Add script or reference'),file,!ref()&&h('button.btn.small.quiet',{onclick:()=>{D.link=' ';draw()}},'Add a link'),lib.length>0&&pick([['','Add a character'],...lib.filter(c=>!D.cast.includes(c.key)).map(c=>[c.key,c.name])],'',v=>{if(v)D.cast.push(v);draw()},'Reuse a character'),h('button.btn.small.quiet',{onclick:()=>assistant(draw)},'Write it with a chat assistant for free')),
     h('fieldset.modes',h('legend','Who approves the film?'),mode(true,'Automatic: make the whole film','The studio does every step, checks the result and saves the finished video. You do nothing.'),mode(false,'I approve the concept and the final cut','The studio stops twice and waits for you.')),
     h('div.row',pick([15,20,30,40,50,60,75,90].map(n=>[n,`${n} seconds`]),D.length,v=>D.length=+v,'Length'),pick([['9:16','Vertical 9:16'],['16:9','Wide 16:9'],['1:1','Square 1:1']],D.format,v=>D.format=v,'Shape'),count,h('span.grow'),make),who);tell()};
  async function take(list){for(const f of [...list].slice(0,3)){try{say(`Reading ${f.name}…`);const r=await fetch('/api/upload?name='+encodeURIComponent(f.name),{method:'POST',body:f}),d=await r.json();if(!r.ok)throw new Error(d.error);D.files.push(d);say(d.kind==='script'?`Script read: ${d.text.split(/\s+/).length} words.`:'Reference added.')}catch(e){say(e.message,true)}}draw()}
  box.addEventListener('dragover',e=>{e.preventDefault();box.classList.add('drop')});box.addEventListener('dragleave',()=>box.classList.remove('drop'));box.addEventListener('drop',e=>{e.preventDefault();box.classList.remove('drop');take(e.dataTransfer.files)});draw();return box}
// A ready-made request for any chat assistant, free plans included. The answer comes back as a script that is kept word for word.
function request(topic){
  const o=S.opt,w=Math.max(16,Math.round((D.length-9)*2.75)),lo=Math.max(3,Math.round(w/9.5)),hi=Math.max(lo+2,Math.round(w/6.6)),list=a=>a.map(x=>x.replace(/_/g,' ')).join(', ');
  return `Write the script for a ${D.length}-second cartoon short${topic?` about: ${topic}`:'. Choose a surprising small story yourself'}.

Form of the answer, please follow it exactly:
- ${lo} to ${hi} short lines, about ${w} words in total. One sentence per line, 4 to 14 words.
- A plain line is spoken by the narrator.
- When a character speaks, start the line with the name in capitals: PIP: It answered me.
- You may add what we see in square brackets at the end of a line. It is not spoken: He pressed the switch. [Pip presses the switch, then looks surprised]
- Answer with the lines only. No title, no numbers, no explanations.

What the cartoon can show:
- One place, or two at most: ${list(Object.keys(o.sets))}.
- One to three characters. Each is a human, a tiny robot, an animal that walks upright (cat, bunny, bear, mouse or dog) or a small glowing bug that flies.
- Things: ${list(o.props)}.
- In the hand: ${list(o.items)}.
- Actions such as: walks to, climbs, looks at, reaches for, presses, fixes, pushes the crate, waves, nods, shrugs, jumps back, celebrates, falls over. Lights can go on, go off, flicker or blink.

The story:
- Start with something odd that we can see at once. No greeting and no introduction.
- Someone wants one thing, one problem gets worse, and the ending answers the first picture.
- Calm, dry and warm. Simple words, only full stops and commas. No moral, no brands, no famous people or characters.
- The last line is short, so that the last picture can speak.`}
function assistant(done){
  let topic=isScript()?'':D.text.trim(),got='';const ask=h('textarea',{readonly:true,rows:7,'aria-label':'The request to copy'}),show=()=>{ask.value=request(topic)},d=modal();
  const clean=t=>t.replace(/\r/g,'').split('\n').filter(l=>!/^\s*```/.test(l)).map(l=>l.replace(/^\s*(?:[-*•]|\d{1,2}[.)])\s+/,'').replace(/\*\*/g,'').trim()).filter(Boolean).join('\n');
  const copy=()=>{const sure=()=>say('Copied. Paste it into your chat assistant.'),hand=()=>{ask.focus();ask.select();say('Press the copy keys now. The text is selected.')};navigator.clipboard?navigator.clipboard.writeText(ask.value).then(sure,hand):hand()};
  fill(d,h('div.stack',h('div.row',h('h2.grow','Write it with a chat assistant'),h('button.x',{'aria-label':'Close',onclick:()=>d.close()},icon('x'))),
   h('p.soft','This works with a free Claude plan and with any other chat assistant. AI Office is not connected to it. You carry the text over yourself.'),
   h('h3','1. Copy the request'),field('What is it about? (may stay empty)',text(topic,v=>{topic=v.trim();show()},{live:true})),ask,h('div.row',h('button.btn',{onclick:copy},icon('copy'),'Copy the request'),h('span.small.muted',`For ${D.length} seconds. Change the length on the start screen first if you like.`)),
   h('h3','2. Paste the answer here'),text('',v=>got=v,{live:true,rows:7,'aria-label':'The answer of the assistant',placeholder:'Paste the lines here. The words are kept exactly. Only list marks such as 1. or ** are removed.'}),
   h('div.row',{style:{justifyContent:'flex-end'}},h('button.btn.go',{onclick:()=>{const t=clean(got);if(!t)return say('Paste the answer first.',true);if(t.length>6000)return say('That is longer than 6,000 characters. Ask for a shorter script.',true);Object.assign(D,{text:t,as:'script',keep:true});d.close();done();$('#idea')?.focus();say('The script is in place. Now press Make a film.')}},'Use this script'))));show()}
const STEP=['','Concept','Ready to approve','Ready to review','Changes to make','Approved'],going=p=>['queued','working'].includes(p.status),stuck=p=>['blocked','interrupted','eyes'].includes(p.status);
const fresh=p=>p.exported&&p.step===5&&p.by==='auto'&&!p.seen;
const card=p=>h('button.film',{onclick:()=>go('/film/'+p.id)},h('span.art',p.image?h('img',{src:p.image,alt:'',loading:'lazy'}):icon('film'),p.status==='working'?h('span.tag.busy',`Working ${Math.round(p.progress*100)}%`):p.status==='queued'?h('span.tag','Waiting'):p.status==='eyes'?h('span.tag.warn','Needs your eyes'):stuck(p)?h('span.tag.warn','Needs you'):fresh(p)?h('span.tag.new','New'):p.test?h('span.tag','Test pilot'):null,p.status==='working'&&h('span.meter',h('i',{style:{width:`${Math.round(p.progress*100)}%`}}))),h('b',p.title),
  h('span.small.muted',[p.status==='queued'?p.ahead?`${p.ahead} film${p.ahead>1?'s':''} before it`:'Starts in a moment':going(p)?p.note:p.exported&&p.step===5?fresh(p)?'Finished, not watched by a person yet':'Finished':p.status==='eyes'?'Waits for your decision':stuck(p)&&p.note?p.note.length>90?p.note.slice(0,88).trimEnd()+'…':p.note:STEP[p.step],p.auto&&going(p)&&'automatic',p.seconds&&time(p.seconds),ago(p.updated)].filter(Boolean).join(' · ')));
function films(){const o=S.over,q=o.projects.filter(going),halt=async()=>{for(const p of[...q].sort((a,b)=>b.ahead-a.ahead))await act({op:'stop',id:p.id});say('All stopped. Finished work is kept.');poll(true)};
  return o.projects.length?[h('div.section',h('h2','Your films'),q.length>1&&h('span.small.muted.grow',`${q.length} in the queue`),q.length>1&&h('button.btn.small',{onclick:halt},'Stop all')),h('div.grid',o.projects.map(card))]:h('p.muted',{style:{textAlign:'center'}},'Your films will appear here.')}
function home(){return h('div',h('div.make',h('h1','Make a film'),composer(),h('p.small.soft',`Finished films are saved in the folder “Finished videos”. Nothing is ever posted for you. You can close this page while a film is made, as long as AI Office and ${S.opt.here} stay on.`)),h('div#films',films()))}

// ---- cast, places and sounds
function assets(){const o=S.over,opt=S.opt;return h('div.stack',{style:{gap:'30px'}},
  h('section',h('div.section',h('h1','Cast')),o.library.length?h('div.cast-row',o.library.map(c=>h('div.stack',{style:{gap:'8px'}},c.sheet&&h('img',{src:c.sheet,alt:`Model sheet of ${c.name}`}),h('div.row',h('b.grow',c.name),h('button.btn.small',{onclick:()=>{D.cast=[...new Set([...D.cast,c.key])];go('/')}},'Use in a film'),h('button.x',{'aria-label':`Remove ${c.name} from the library`,title:'Remove from the library',onclick:()=>act({op:'drop_cast',key:c.key},()=>say(`${c.name} was moved out of the library. Films that use them are unchanged.`))},icon('x'))),h('span.small.muted',[c.role,c.film&&`from ${c.film}`].filter(Boolean).join(' · '))))):h('p.muted','Save a character from any film and they will wait here with the same face, clothes and voice.')),
  h('section',h('div.section',h('h1','Places'),h('span.muted.small','Built into the animation skill')),h('div.grid',Object.keys(opt.sets).map(k=>h('div.film',h('span.art',h('img',{src:`/set-${k}.jpg`,alt:'',loading:'lazy'})),h('b',nice(k)))))),
  h('section.two',h('div.card',h('h2','Props'),h('p.soft.small',{style:{marginTop:'8px'}},opt.props.map(nice).join(', '))),h('div.card',h('h2','Sounds and music'),h('p.soft.small',{style:{marginTop:'8px'}},`${opt.sounds.map(nice).join(', ')}. Music moods: ${opt.moods.join(', ')}. All made by code on ${S.opt.here}, so nothing needs a licence.`))))}
async function settings(){
  const d=modal(),f=S.opt.files,check=()=>act({op:'check'},r=>{Object.assign(S.over,r);draw();rail();say('Checked again.')});
  const draw=()=>{const o=S.over,k=o.skill,w=o.writer,s=o.settings,row=(ok,name,why,...fix)=>h('div.need',h('i.dot.'+(ok?'ok':'off')),h('div',h('b',name),h('div.small.muted',why),fix.filter(Boolean).length>0&&h('div.small.soft',fix)));
   const names=(w.local?.models||[]).map(m=>m.name||m),steps=(...l)=>h('ol.steps-list',l.map(x=>h('li',x)));
   const focus=document.activeElement?.getAttribute?.('aria-label');
   fill(d,h('div.stack',h('div.row',h('h2.grow','Settings'),h('button.x',{'aria-label':'Close',onclick:()=>d.close()},icon('x'))),
   h('section.stack',h('h3','Who writes the films'),pick([['auto','Automatic choice'],['claude','Claude, with your own Anthropic key (costs money)'],['local',`A local model on ${S.opt.here} (free)`],['builtin','The built-in writer (free, simple stories)']],s.writer,v=>set({writer:v}),'Who writes'),
    h('p.small.soft',s.writer==='auto'&&'Automatic choice takes Claude if a key is saved, otherwise a suitable local model, otherwise the built-in writer. ',h('b','Now: '),w.why,' ',w.fix),
    h('div',
     row(w.claude?.ready,'Claude',`${w.claude?.why||''} It needs only an API key, no other program. Only Claude can check facts on the web, and every search costs a little extra.`,!w.claude?.ready&&steps('Create a key at platform.claude.com and set a monthly spend limit there.',`Double-click “${f.key}” in the AI Office folder and paste the key.`,'Press Check again.')),
     row(w.local?.ready,'Local model',w.local?.why||'',!w.local?.ready&&(names.length?w.local?.fix:steps(`Install Ollama from ollama.com on ${S.opt.here} and start it.`,'Add a model with 7 to 14 billion parameters in Ollama. It needs several GB of disk space.','Press Check again.'))),
     row(true,'Built-in writer','Always ready. No key, no download, no internet.'),
     row(true,'A chat assistant','A Claude.ai plan, free or paid, cannot be connected to this app. You can still use it: press “Write it with a chat assistant for free” on the start screen.')),
    (s.writer==='claude'||w.writer==='claude')&&field('Claude model',pick([['sonnet','Sonnet: balanced (default)'],['haiku','Haiku: costs the least'],['opus','Opus: strongest, costs the most']],s.model,v=>set({model:v}),'Claude model')),
    names.length>0&&(s.writer==='local'||w.writer==='local')&&field('Local model',pick([['','Choose for me'],...names.map(n=>[n,n])],s.local_model||'',v=>set({local_model:v}),'Local model')),
    h('label.row',h('input',{type:'checkbox',checked:s.look,'aria-label':'Picture review',onchange:e=>set({look:e.target.checked})}),h('span.grow','Picture review: let the model look at frames of each cut'),h('span.small.muted',{style:{flexBasis:'100%'}},w.writer==='claude'?'Costs a little more per film.':w.writer==='local'?'Works only with a model that can see pictures.':'The built-in writer cannot look at pictures. The measured checks always run.'))),
   h('section',h('h3',`Parts on ${S.opt.here}`),h('p.small.soft',{style:{margin:'4px 0 6px'}},k.ready?`Everything that is needed to make a film is here. ${k.name} is the only way this studio animates.`:`Films cannot be made until the missing parts are here. You can still write and edit. Running “${f.setup}” again adds what is missing.`),k.items.map(i=>h('div.need',h('i.dot.'+(i.ok?'ok':i.level==='need'?'bad':'off')),h('div',h('b',i.name),h('div.small.muted',i.ok?i.detail:i.fix))))),
   h('button.btn',{style:{justifySelf:'start'},'aria-label':'Check again',onclick:check},'Check again'),
   h('p.small.muted',`Voices, word timing, sound, animation and editing all run on ${S.opt.here}. Nothing is published for you. AI Office ${o.version} for ${S.opt.system}.`)));if(focus)[...d.querySelectorAll('[aria-label]')].find(e=>e.getAttribute('aria-label')===focus)?.focus()};
  const set=b=>act({op:'settings',...b},r=>{Object.assign(S.over,{settings:r.settings,claude:r.claude,writer:r.writer});draw();rail();if(!location.hash.replace('#/','')&&!$('.composer')?.contains(document.activeElement))route()});draw()}

// ---- agent activity
const CREW=[['Executive Producer','Keeps the record, runs one job at a time',null],['Idea Producer','Finds the story',['idea']],['Researcher','Checks facts and saves sources',['research']],['Packaging Producer','Titles, hooks and covers',['packaging']],['Scriptwriter','Writes or keeps your script',['script']],['Character & Continuity Artist','Designs the cast, checks every scene',['cast','staging']],['Storyboard Director','Plans the scenes',['board']],['Voice & Sound Producer','Voices, timing, effects and music',['audition','voice']],['Animator','Preview and final frames',['preview','animate']],['Editor & Captioner','Mix, captions and cover',['edit']],['Review & Revision Director','Inspects cuts and applies notes',['review']],['Delivery Producer','Packs the approved film',['deliver']]];
export function crew(p){
  const el=$('#crew');if(!p){fill(el);return}const j=p.job||{},on=['queued','working'].includes(j.status),st=Object.fromEntries(p.stages.map(s=>[s.name,s])),who=on&&(st[j.stage]?.agent||'Executive Producer'),last=p.events.at(-1),scroll=$('.crew-body')?.scrollTop||0;
  fill(el,h('div.crew-bar',{role:'button',tabindex:0,'aria-expanded':String(S.crew),onclick:e=>{if(e.target.closest('.btn'))return;S.crew=!S.crew;crew(p)},onkeydown:e=>{if(e.key==='Enter'){S.crew=!S.crew;crew(p)}}},icon(S.crew?'down':'up'),h('b','Agent activity'),h('i.dot.'+(on?'busy':['blocked','interrupted','eyes'].includes(j.status)?'bad':'ok')),h('span.grow.soft',{style:{overflow:'hidden',textOverflow:'ellipsis',whiteSpace:'nowrap'}},on?`${who}: ${j.note}`:last?`${last.agent}: ${last.text}`:'Waiting'),on&&j.part!=null&&h('span.meter',h('i',{style:{width:`${Math.round(j.part*100)}%`}})),on&&h('button.btn.small',{onclick:()=>act({op:'stop',id:p.id},()=>say('Stopping. Finished work is kept.'))},'Stop')),
   S.crew&&h('div.crew-body',h('div',h('h3','Team'),CREW.map(([n,d,ss])=>{const rows=(ss||[]).map(x=>st[x]).filter(x=>x?.status),busy=who===n,s=rows.filter(x=>x.note||x.status==='working').at(-1),sec=rows.reduce((a,x)=>a+(x.seconds||0),0);return h('div.agent',h('i.dot'+(busy?'.busy':s?.status==='stopped'?'.bad':s?.status==='done'?'.ok':'')),h('div',h('b',n),h('small',busy?j.note:s?.note||d)),h('span.small.muted',sec?`${sec<10?sec.toFixed(1):Math.round(sec)} s`:''))}),p.usage&&h('p.small.muted',{style:{marginTop:'10px'}},`${p.writer?.by==='local'?'Local model':'Model'}: ${p.usage.calls} calls, ${(p.usage.read/1000).toFixed(1)}k tokens read, ${(p.usage.wrote/1000).toFixed(1)}k written${p.writer?.by==='local'?', free of charge':p.writer?.by==='claude'?', on your own Anthropic key':''}.`)),
     h('div',h('h3','Log'),[...p.events].reverse().slice(0,120).map(e=>h('div.ev.'+e.kind,h('time',new Date(e.t*1000).toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'})),h('div',h('b',e.agent+' '),h('span.soft',e.text)))))));const b=$('.crew-body');if(b)b.scrollTop=scroll}

// ---- routes and polling
async function route(){
  const[a,b]=location.hash.replace(/^#\//,'').split('/'),m=$('#main');film.leave(a==='film'?b:null);rail();m.className='';
  if(a==='film'&&b){m.className='fixed';await film.open(b,m);return}
  crew(null);fill(m,a==='cast'?assets():home());m.scrollTop=0}
export async function poll(now){
  clearTimeout(timer);const my=++seq;try{
    if(now||!poll.at||Date.now()-poll.at>5000){const o=await get('/api');poll.at=Date.now();const was=JSON.stringify(S.over?.projects);S.over=o;rail();if(was!==JSON.stringify(o.projects)&&!location.hash.startsWith('#/film')){const k=$('#films'),at=k?.contains(document.activeElement)?[...k.querySelectorAll('button')].indexOf(document.activeElement):-1;if(k){fill(k,films());if(at>=0)k.querySelectorAll('button')[at]?.focus()}}}
    await film.refresh();$('#offline')?.remove()
  }catch(e){if(!$('#offline'))document.body.append(h('dialog#offline',{open:true,style:{position:'fixed',top:'18px',margin:'0 auto',zIndex:50}},h('b','The studio is not running.'),h('p.small.soft','Open it again from its shortcut. Your work is saved.')))}
  if(my===seq)timer=setTimeout(poll,film.busy()?900:document.hidden?8000:3000)}
addEventListener('hashchange',route);
(async()=>{try{[S.over,S.opt]=await Promise.all([get('/api'),get('/api/options')]);await route();poll()}catch(e){fill($('#main'),h('div.card',h('h2','The studio could not open'),h('p.soft',e.message)))}})();
