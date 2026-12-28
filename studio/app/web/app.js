// AI Office: routes, projects, numbers, settings and the activity panel. The film workspace lives in film.js.
import {$,h,fill,icon,say,get,post,ago,nice,pick,text,field,modal,time} from './dom.js';
import * as film from './film.js';
import * as studio from './voice.js';
import {director} from './plan.js';
export const S={over:null,opt:null,film:null,crew:false,stories:null};
let timer,seq=0;
const go=u=>{location.hash=u};
export async function act(body,after){try{const d=await post(body);if(d.id&&d.brief)film.take(d);after?.(d);poll(true);return d}catch(e){say(e.message,true);if(e.stale)film.refresh(true);return null}}
function rail(){
  const o=S.over,at=location.hash.replace(/^#\//,'').split('/')[0],item=(u,i,t)=>h('button.nav',{onclick:()=>go('/'+u),'aria-current':at===u&&'page',title:t},icon(i),h('span',t)),run=o.projects.find(p=>p.status==='working')||o.projects.find(p=>p.status==='queued');
  fill($('#rail'),h('div.brand',h('img',{src:'/icon.svg',alt:''}),h('span',o.app)),h('button.btn.go',{onclick:()=>{go('/');setTimeout(()=>($('#idea')||$('#start'))?.focus(),60)}},icon('plus'),h('span','Generate Video')),h('div',{style:{height:'8px'}}),item('','film','Projects'),S.opt.reels&&item('reels','cast','Filipino Reels'),item('voice','play','Voice Studio'),item('numbers','up','YouTube numbers'),
   h('div.rail-foot',run&&at!=='film'&&at!=='voice'&&h('button.chip',{onclick:()=>go('/film/'+run.id)},h('i.dot.busy'),h('span','Working on '+run.title)),
    h('button.chip',{onclick:settings},h('i.dot.'+(o.skill.ready?'ok':'bad')),h('span',o.skill.ready?'Animation engine ready':'Animation engine missing')),
    h('button.nav',{onclick:settings,title:'Settings'},icon('gear'),h('span','Settings'))))}

// ---- projects
const STEP=['','Concept','Ready to approve','Ready to review','Changes to make','Approved'],going=p=>['queued','working'].includes(p.status),stuck=p=>['blocked','interrupted'].includes(p.status);
const card=p=>h('button.film',{onclick:()=>go('/film/'+p.id)},h('span.art',p.image?h('img',{src:p.image,alt:'',loading:'lazy'}):icon('film'),p.status==='working'?h('span.tag.busy',`Working ${Math.round(p.progress*100)}%`):p.status==='queued'?h('span.tag','Waiting'):stuck(p)?h('span.tag.warn','Needs you'):p.test?h('span.tag','Test'):null,p.status==='working'&&h('span.meter',h('i',{style:{width:`${Math.round(p.progress*100)}%`}}))),h('b',p.title),
  h('span.small.muted',[going(p)?p.note:p.exported&&p.step===5?'Finished':stuck(p)&&p.note?p.note.length>90?p.note.slice(0,88).trimEnd()+'…':p.note:STEP[p.step],p.seconds&&time(p.seconds),ago(p.updated)].filter(Boolean).join(' · ')));
function films(){if(location.hash.startsWith('#/voice'))return studio.list();const all=S.over.projects,o={projects:all.filter(p=>!p.reel)};if(location.hash.startsWith('#/reels')){const r=all.filter(p=>p.reel);return r.length?[h('div.section',h('h2','Your reels')),h('div.grid',r.map(card))]:h('p.muted',{style:{textAlign:'center'}},'Your reels will appear here.')}return o.projects.length?[h('div.section',h('h2','Your films')),h('div.grid',o.projects.map(card))]:h('p.muted',{style:{textAlign:'center'}},'Your films will appear here.')}
const D={topic:''},FIRST=()=>({thing:'',seconds:S.opt.history.seconds[1]});let H=null;
async function make(body){const d=await act({op:'create',...body});if(d){D.topic='';go('/film/'+d.id)}}
// The story generator: true histories of ordinary things
const some=(a,n)=>[...a].sort(()=>Math.random()-.5).slice(0,n);
function maker(){
  const o=S.opt.history,el=h('div.composer.maker');H=H||FIRST();let chips=some(o.things,7);
  const [lo,hi]=o.seconds,words=()=>Math.round(o.words[0]+(H.seconds-lo)*(o.words[1]-o.words[0])/(hi-lo));
  const len=h('b',`${H.seconds} s`),many=h('span.small.muted',`About ${words()} words`),box=h('input#thing',{type:'text',maxlength:200,value:H.thing,placeholder:'For example: the umbrella, or why pencils are yellow',oninput:e=>{H.thing=e.target.value;mark()}}),row=h('div.chips');
  const start=h('button.btn.go#start',{onclick:async()=>{start.disabled=true;await make({history:{thing:H.thing.trim(),seconds:H.seconds}});start.disabled=false}},'Generate story');
  const mark=()=>row.querySelectorAll('[aria-pressed]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.t===H.thing.trim())));
  const draw=()=>{fill(row,[['','Surprise me'],...chips.map(x=>[x.label,x.label])].map(([v,x])=>h('button.chip',{type:'button','data-t':v,'aria-pressed':'false',onclick:()=>{H.thing=v;box.value=v;mark()}},x)),h('button.chip',{type:'button','aria-label':'Show other things',title:'Show other things',onclick:()=>{chips=some(o.things,7);draw();row.querySelector('[aria-label]').focus()}},icon('dice')));mark()};draw();
  fill(el,h('h2','Which ordinary thing?'),field('A thing, or a question about it',box,'Leave it empty for a surprise.'),row,
    h('label.f',h('span.row',h('span.grow','Target length'),many,len),h('input',{type:'range',min:lo,max:hi,step:1,value:H.seconds,'aria-label':'Target length in seconds',oninput:e=>{H.seconds=+e.target.value;len.textContent=`${H.seconds} s`;many.textContent=`About ${words()} words`}}),h('span.row.small.muted',h('span.grow',`${lo} s`),`${hi} s`)),
    h('div.row',start),
    h('ol.how.small.soft',h('li',h('b','Facts. '),'Claude searches the web and reads the pages.'),h('li',h('b','Script. '),'Hook, two open loops that close late, and a CTA, from those facts only.'),h('li',h('b','Check. '),'A second reader opens the pages again and tests every line.')),
    h('p.small.muted','It takes about 8 to 15 minutes and uses some of your Claude allowance.'));
  return h('div.make',h('h1','The history of ordinary things'),el,h('p.small.soft','You read the script and its sources first. Scenes are only made after you approve them. Nothing is ever posted for you.'))}
function home(){
  if(S.over.settings.writer==='claude'&&S.opt.history){const shelf=h('div',h('p.muted','Loading the stories…'));stories(shelf);return h('div',maker(),h('div#films',films()),shelf)}
  const box=h('textarea#idea',{'aria-label':'What the film is about',maxlength:400,placeholder:'What should the film be about? Leave it empty and the studio picks a story.',oninput:()=>D.topic=box.value});box.value=D.topic;const shelf=h('div',h('p.muted','Loading the stories…'));stories(shelf);
  return h('div',h('div.make',h('h1','Generate a video'),h('div.composer',box,h('div.row',{style:{justifyContent:'space-between'}},h('span.small.muted',S.over.settings.writer==='local'?'A model on this computer writes it.':'A story from the library that fits best.'),h('button.btn.go',{onclick:()=>make({topic:D.topic})},'Generate Video'))),h('p.small.soft','You approve the concept and the final cut. Nothing is ever posted for you.')),h('div#films',films()),shelf)}
// Filipino Reels: the owner's own script, for the Facebook page
const NEW=()=>({title:'',script:'',people:'',headline:'',cover_text:'',post:'',hashtags:'',claims:'',feeling:'warm',voice:S.opt.reels.usual,from:''});let R=null;
export function reelFrom(p,s){R={...(R?.from===p.id?R:NEW()),script:s.script,voice:s.speakers.narrator?.name||S.opt.reels.usual,from:p.id};if(!R.title)R.title=p.title}
function reels(){
  const o=S.opt.reels;R=R||NEW();const set=k=>e=>{R[k]=e.target.value},line=(k,t,hint,more={})=>field(t,h('input',{type:'text',value:R[k],oninput:set(k),...more}),hint),area=(k,t,hint,rows,more={})=>field(t,h('textarea',{rows,value:R[k],oninput:set(k),...more}),hint);
  const many=h('span.small.muted'),count=()=>{const n=R.script.replace(/^\s*\d{1,2}[.)]\s+/gm,'').split(/\s+/).filter(Boolean).length;many.textContent=n?`${n} words, about ${Math.round(n/o.rate[R.voice]+3)} seconds`:`${o.words[0]} to ${o.words[1]} words`};count();
  const start=h('button.btn.go#start-reel',{onclick:async()=>{start.disabled=true;const {from,...rest}=R,body=Object.fromEntries(Object.entries(rest).filter(([,v])=>v.trim())),d=await act({op:'create',reel:{title:'',script:'',...body},...(from?{from}:{})});start.disabled=false;if(d){R=null;go('/film/'+d.id)}}},'Make this reel');
  return h('div',h('div.make',h('h1','Filipino Reels'),h('p.soft',`For your Facebook page ${o.page}. You bring the script in Filipino, and every word stays as you wrote it.`),
   h('div.composer.maker',line('title','Title',null,{maxlength:90,placeholder:'Ang Sekreto ng Simbahan ni Santino'}),area('script','Script','One paragraph for each part of the story. Only what the narrator says.',9,{maxlength:6000,oninput:e=>{R.script=e.target.value;count()}}),many,
    area('people','Who is in the pictures','One person on each line: the name, a comma, and who they are.',3,{placeholder:'Aling Rosa, a mother in her forties\nMaya, her young daughter'}),
    h('div.two',field('Narrator',pick(S.opt.voices.filter(v=>v.filipino&&(v.now||v.name===R.voice)).map(v=>[v.name,v.label+(!v.now?' (retired)':v.ready?'':' (needs your Google key)')]),R.voice,v=>{R.voice=v;count()},'Narrator')),field('Feeling',pick([['warm','Warm and curious'],['sad','Sad and gentle'],['light','Light and funny']],R.feeling,v=>R.feeling=v,'Feeling'))),
    h('details',h('summary','Words on the screen and on Facebook'),h('div.stack',{style:{marginTop:'14px'}},line('headline','Opening headline','Large words for the first two seconds.',{maxlength:40}),line('cover_text','Words on the cover',null,{maxlength:40}),area('post','Facebook post',null,3,{maxlength:900}),line('hashtags','Hashtags'),area('claims','Sources','One on each line: the fact, then its link.',3))),
    R.from&&h('p.small.soft','Unchanged passages keep their takes when the narrator stays the same. Check edited passages in Voice Studio.'),h('div.row',start,h('button.btn',{disabled:!S.opt.studio.ready,onclick:async()=>{if(!R.script.trim())return say('Write the script first.',true);const d=await act({op:'create',say:{title:R.title,script:R.script,voice:R.voice}});if(d){R.from=d.id;go('/voice/'+d.id)}}},'Hear this script first'))),
   h('p.small.soft','You approve the concept first, then the finished cut. You post it on Facebook yourself.')),h('div#films',films()))}
async function stories(el){
  try{S.stories=await get('/api/stories')}catch(e){return fill(el,h('div.section',h('h2','Story library')),h('p.nope',e.message))}
  const r=S.stories.stories,ready=r.filter(x=>x.ready),wait=r.filter(x=>!x.ready),one=x=>h('div.card.stack',h('h3',x.title),h('p.small.soft',x.premise),h('p.small.muted',[x.shape,x.seconds&&time(x.seconds)].filter(Boolean).join(' · ')),x.ready?h('button.btn.small',{style:{justifySelf:'start'},onclick:()=>make({story:x.id})},'Make this one'):h('p.small.muted','Waits for the engine: '+[...x.lacks.sets.map(s=>'place '+nice(s)),...x.lacks.props.map(nice),...x.lacks.other].slice(0,6).join(', ')+'.'));
  fill(el,h('div.section',h('h2','Story library'),h('span.small.muted',S.stories.source==='test'?'The library is not installed yet. This is a short test story.':`${ready.length} of ${r.length} can be made now`)),h('div.grid',ready.map(one)),wait.length>0&&h('details',h('summary',`${wait.length} stories need places or things that the engine cannot draw yet`),h('div.grid',wait.map(one))))}

// ---- numbers from YouTube Studio
function numbers(){
  const el=h('div.stack',{style:{gap:'22px'}},h('p.muted','Loading…')),f={},say2=d=>{if(d){draw(d);say('Saved.')}},n=x=>x==null?'not given':x.toLocaleString();
  const input=(k,t,hint)=>field(t,h('input',{type:'text',inputmode:k==='title'?'text':'decimal','aria-label':t,oninput:e=>f[k]=e.target.value}),hint);
  const draw=d=>{let csv='';for(const k in f)delete f[k];const sure=h('input',{type:'checkbox'}),name=h('span.small.muted','No file chosen'),posted=h('input',{type:'date','aria-label':'Posted on',oninput:e=>f.posted=e.target.value});
   fill(el,h('div',h('h1','YouTube numbers'),h('p.soft',`Copy the numbers from YouTube Studio, always for the first ${d.days} days of a film. Nothing is looked up or guessed.`)),
    h('div.concept',h('div.card.stack',h('h3','Type one film'),d.films.length>0&&field('Film',pick([['','Another film'],...d.films.map(x=>[x.id,x.title])],'',v=>{f.film=v;const x=d.films.find(q=>q.id===v);if(x){f.title=x.title;el.querySelector('[aria-label="Title"]').value=x.title}},'Film')),input('title','Title'),field('Posted on',posted),h('div.two',input('views','Views'),input('engaged','Engaged views'),input('watched','Average percentage viewed'),input('subscribers','Subscribers')),h('button.btn.go',{style:{justifySelf:'start'},onclick:async()=>say2(await act({op:'numbers',row:Object.fromEntries(Object.entries(f).filter(([,v])=>v!==''))}))},'Save')),
     h('div.card.stack',h('h3','Or import a table'),h('p.small.soft','In YouTube Studio, open Analytics, Advanced mode, and export a CSV file.'),h('label.btn',{style:{justifySelf:'start'}},'Choose the CSV file',h('input',{type:'file',accept:'.csv,.tsv,text/csv',style:{position:'absolute',opacity:0,width:'1px'},onchange:async e=>{const x=e.target.files[0];if(x){csv=await x.text();name.textContent=x.name}}})),name,h('label.row.small',sure,h('span.grow',`These are the first ${d.days} days of every film`)),h('button.btn',{style:{justifySelf:'start'},onclick:async()=>csv?say2(await act({op:'import_numbers',text:csv,seven:sure.checked})):say('Choose a file first.')},'Import'))),
    d.rows.length?h('div.stack',h('h2','One suggestion for each film'),d.rows.map(r=>h('div.card.stack',h('div.row',h('h3.grow',r.title),r.posted&&h('span.small.muted','Posted '+r.posted),h('button.btn.small.quiet',{'aria-label':'Remove the numbers of '+r.title,onclick:async()=>{const q=await act({op:'drop_numbers',title:r.title});if(q)draw(q)}},'Remove')),h('p.small.soft',`Views ${n(r.views)} · engaged ${n(r.engaged)}${r.stayed==null?'':` (${r.stayed} %)`} · average viewed ${r.watched==null?'not given':r.watched+' %'} · subscribers ${n(r.subscribers)}`),h('p'+(r.advice.ready?'':'.muted'),r.advice.text)))):h('p.muted','No numbers yet.'))};
  get('/api/analytics').then(draw).catch(e=>fill(el,h('p.nope',e.message)));return el}

// ---- settings
async function settings(){
  const d=modal(),box=h('div.stack');d.append(box);let w=null;
  const set=b=>act({op:'settings',...b},r=>{S.over.settings=r.settings;draw()});
  const draw=()=>{const o=S.over,s=o.settings,k=o.skill,v=S.opt.voices.filter(x=>x.narrator&&(x.now||x.name===s.narrator));fill(box,h('div.row',h('h2.grow','Settings'),h('button.x',{'aria-label':'Close',onclick:()=>d.close()},icon('x'))),
   h('section.stack',h('h3','Narrator for new films'),pick(v.map(x=>[x.name,x.label+(!x.now?' (retired, choose another)':x.ready?'':' (needs your Google key)')]),s.narrator,x=>set({narrator:x}),'Narrator'),h('p.small.muted','The studio never changes this by itself. If the voice cannot speak, the film stops and says why.'),h('h3','Voice engine'),studio.engine(),h('button.btn.small',{style:{justifySelf:'start'},onclick:()=>{d.close();go('/voice')}},'Open Voice Studio'),h('h3','Creative director'),director()),
   h('section.stack',h('h3','Who writes'),pick([...(S.opt.history?[['claude','The story generator (your Claude login)']]:[]),['builtin','The story library in this app'],['local','A model on this computer (Ollama)']],s.writer,x=>set({writer:x}).then(()=>{if(/^(#\/?)?$/.test(location.hash))route()}),'Writer'),s.writer==='claude'&&h('p#claude-ready.small.soft',w?w.claude.why+(w.claude.fix?' '+w.claude.fix:''):'Checking…'),s.writer==='local'&&(w?h('div.stack',h('p.small.soft',w.local.why),w.local.models.length>0&&pick([['','Choose for me'],...w.local.models.map(m=>[m,m])],s.local_model||'',x=>set({local_model:x}),'Local model')):h('p.small.muted','Checking…')),h('p.small.muted',s.writer==='claude'?'It needs the internet. Claude gets your settings, your idea, the titles and short summaries of earlier generated stories, and the script you approve. The library below the generator works without it.':'The library writes without an account, a key or the internet.')),
   h('section',h('h3',`Parts on ${S.opt.here}`),k.items.map(i=>h('div.need',h('i.dot.'+(i.ok?'ok':i.level==='need'?'bad':'off')),h('div',h('b',i.name),h('div.small.muted',i.ok?i.detail:i.fix))))),h('button.btn',{style:{justifySelf:'start'},onclick:()=>act({op:'check'},r=>{Object.assign(S.over,r);draw();rail()})},'Check again'),h('p.small.muted',`${o.app} ${o.version}. Films are made on this computer. Google speaks new lines over the internet. Nothing is published for you.`));
   if(s.writer!=='builtin'&&!w)post({op:'writers'}).then(r=>{w=r;const line=$('#claude-ready');if(line)line.textContent=[r.claude.why,r.claude.fix].filter(Boolean).join(' ');else draw()}).catch(e=>say(e.message,true))};draw()}

// ---- agent activity
const CREW=[['Executive Producer','Keeps the record, runs one job at a time',null],['Story Producer','Finds or writes the story',['concept']],['Storyboard Artist','Turns it into scenes',['board']],['Voice Producer','Voices, feelings and pauses',['voice']],['Character & Continuity Artist','Measures every scene',['staging']],['Animator','Preview and final frames',['preview','animate']],['Editor & Captioner','Mix, captions and cover',['edit']],['Review & Revision Director','Measures the cut, reads your notes',['review']],['Delivery Producer','Packs the approved film',['deliver']]];
export function crew(p){
  const el=$('#crew');if(!p){fill(el);return}const j=p.job||{},on=['queued','working'].includes(j.status),st=Object.fromEntries(p.stages.map(s=>[s.name,s])),who=on&&(st[j.stage]?.agent||'Executive Producer'),last=p.events.at(-1),scroll=$('.crew-body')?.scrollTop||0;
  fill(el,h('div.crew-bar',{role:'button',tabindex:0,'aria-expanded':String(S.crew),onclick:e=>{if(e.target.closest('.btn'))return;S.crew=!S.crew;crew(p)},onkeydown:e=>{if(e.key==='Enter'){S.crew=!S.crew;crew(p)}}},icon(S.crew?'down':'up'),h('b','Agent activity'),h('i.dot.'+(on?'busy':['blocked','interrupted'].includes(j.status)?'bad':'ok')),h('span.grow.soft',{style:{overflow:'hidden',textOverflow:'ellipsis',whiteSpace:'nowrap'}},on?`${who}: ${j.note}`:last?`${last.agent}: ${last.text}`:'Waiting'),on&&j.part!=null&&h('span.meter',h('i',{style:{width:`${Math.round(j.part*100)}%`}})),on&&h('button.btn.small',{onclick:()=>act({op:'stop',id:p.id},()=>say('Stopping. Finished work is kept.'))},'Stop')),
   S.crew&&h('div.crew-body',h('div',h('h3','Team'),CREW.map(([n,d,ss])=>{const rows=(ss||[]).map(x=>st[x]).filter(x=>x?.status),busy=who===n,s=rows.filter(x=>x.note||x.status==='working').at(-1),sec=rows.reduce((a,x)=>a+(x.seconds||0),0);return h('div.agent',h('i.dot'+(busy?'.busy':s?.status==='stopped'?'.bad':s?.status==='done'?'.ok':'')),h('div',h('b',n),h('small',busy?j.note:s?.note||d)),h('span.small.muted',sec?`${sec<10?sec.toFixed(1):Math.round(sec)} s`:''))})),
     h('div',h('h3','Log'),[...p.events].reverse().slice(0,120).map(e=>h('div.ev.'+e.kind,h('time',new Date(e.t*1000).toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'})),h('div',h('b',e.agent+' '),h('span.soft',e.text)))))));const b=$('.crew-body');if(b)b.scrollTop=scroll}

// ---- routes and polling
async function route(){
  const[a,b]=location.hash.replace(/^#\//,'').split('/'),m=$('#main');film.leave(a==='film'?b:null);studio.leave(a==='voice'?b:null);rail();m.className='';
  if(a==='film'&&b){m.className='fixed';await film.open(b,m);return}
  if(a==='voice'&&b){crew(null);await studio.open(b,m);return}
  crew(null);fill(m,a==='voice'?studio.home():a==='numbers'?numbers():a==='reels'&&S.opt.reels?reels():home());m.scrollTop=0}
export async function poll(now){
  clearTimeout(timer);const my=++seq;try{
    if(now||!poll.at||Date.now()-poll.at>5000){const o=await get('/api');poll.at=Date.now();const was=JSON.stringify([S.over?.projects,S.over?.scripts]);S.over=o;rail();if(was!==JSON.stringify([o.projects,o.scripts])&&!location.hash.startsWith('#/film')){const k=$('#films'),at=k?.contains(document.activeElement)?[...k.querySelectorAll('button')].indexOf(document.activeElement):-1;if(k){fill(k,films());if(at>=0)k.querySelectorAll('button')[at]?.focus()}}}
    await film.refresh();await studio.refresh();$('#offline')?.remove()
  }catch(e){if(!$('#offline'))document.body.append(h('dialog#offline',{open:true,style:{position:'fixed',top:'18px',margin:'0 auto',zIndex:50}},h('b','The studio is not running.'),h('p.small.soft','Open it again from its shortcut. Your work is saved.')))}
  if(my===seq)timer=setTimeout(poll,film.busy()||studio.busy()?900:document.hidden?8000:3000)}
addEventListener('hashchange',route);
(async()=>{try{[S.over,S.opt]=await Promise.all([get('/api'),get('/api/options')]);await route();poll()}catch(e){fill($('#main'),h('div.card',h('h2','The studio could not open'),h('p.soft',e.message)))}})();
