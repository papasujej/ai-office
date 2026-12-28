// Voice Studio: direct a script, listen, compare takes and choose the one the film plays.
import {$,h,fill,icon,say,get,time,ago,nice,pick,text,field,speak} from './dom.js';
import {S,act,reelFrom} from './app.js';
import {gain,playbackLevel,feelingOff,joinWarning,enqueue,around,whole,plan,pair} from './voicemath.js';
let V=null;const working=p=>['queued','working'].includes(p?.job?.status),go=u=>{location.hash=u};
export const busy=()=>!!V?.p&&working(V.p);
export const leave=id=>{if(V&&V.id!==id){hush();V=null}};

// ---- sound: one player for the whole page, every take at the same loudness
let ctx=null,now=null;const heard=new Map;
function hush(){if(!now)return;const n=now;now=null;clearTimeout(n.end);n.nodes.forEach(x=>{try{x.stop()}catch{}});light()}
async function load(card){const u=`/media/${V.id}/takes/${card.take}.wav`;if(!heard.has(u)){if(heard.size>23)heard.delete(heard.keys().next().value);const r=await fetch(u);if(!r.ok)throw new Error('That recording is not there any more. Record it again.');heard.set(u,await ctx.decodeAudioData(await r.arrayBuffer()))}return heard.get(u)}
async function play(key,parts,among){
  if(now?.key===key)return hush();hush();const mine=now={key,nodes:[]};light();
  try{ctx=ctx||new AudioContext;await ctx.resume();const line=plan(parts),t=playbackLevel(parts,among),bufs=await Promise.all(line.map(x=>load(x.card)));if(now!==mine)return;
    const zero=ctx.currentTime+.06;line.forEach((x,i)=>{const s=ctx.createBufferSource(),g=ctx.createGain();s.buffer=bufs[i];g.gain.value=gain(x.card.lufs,t);s.connect(g).connect(ctx.destination);s.start(zero+x.at,x.from,x.to-x.from);mine.nodes.push(s)});
    mine.end=setTimeout(()=>{if(now===mine){now=null;light()}},(line.at(-1).at+line.at(-1).to-line.at(-1).from)*1000+200)
  }catch(e){if(now===mine){now=null;light()}say(e.message||'That recording could not be played.',true)}}
const light=()=>document.querySelectorAll('[data-play]').forEach(b=>{const on=now?.key===b.dataset.play;b.setAttribute('aria-pressed',String(on));fill(b.querySelector('.pi')||b,icon(on?'pause':'play'))});
const hear=(q,t)=>play('t'+q.g+t.take,V.near?around(V.p.studio.passages,V.p.studio.lines,q.g,t):[{card:t,from:0,to:t.seconds,wait:0,main:true}],q.takes);
const button=(key,label,on,words)=>h(words?'button.btn.small':'button.play',{'data-play':key,'data-k':'p'+key,'aria-pressed':'false','aria-label':label,onclick:on},words?[h('span.pi',icon('play')),words]:icon('play'));

// ---- talking to the Office
async function send(op,more={},done){
  const page=V;
  const saved=await enqueue(page,{send:rev=>act({op,id:page.id,rev,...more}),done},()=>V===page);
  if(V!==page||saved===undefined)return;
  if(saved)draw();else refresh(true)
}
// Keep the pressed control until its click fires, even on a very fast save.
let pressed=false;
addEventListener('pointerdown',e=>{pressed=!!V?.main.contains(e.target)},true);
function released(){pressed=false;if(V?.deferred){const page=V;page.deferred=false;setTimeout(()=>{if(V===page&&!page.saving)draw()},0)}}
addEventListener('pointerup',released,true);addEventListener('pointercancel',released,true);addEventListener('blur',released);
export async function refresh(force){if(!V?.p||V.saving)return;const d=await get(`/api/p/${V.id}?since=${force?'':V.p.updated}`);if(!d.same&&V&&d.id===V.id&&!V.saving&&d.updated>=V.p.updated){V.p=d;draw()}}
async function check(){const r=await act({op:'voices_check'});try{S.opt=await get('/api/options');draw();if(r)say(`Google answers. ${r.studio.seen?.voices?.length||30} voices can be used.`)}catch(e){say(e.message,true)}}
export function engine(){const e=S.opt.studio;return h('div.engine',h('i.dot.'+(e.ready?'ok':'bad')),h('div.grow',h('b',e.provider),h('div.small.muted',e.ready?'The words of new lines are sent to Google. On a free Google key, Google may use them to improve its products. Finished recordings play without the internet.':[e.state,e.fix].filter(Boolean).join(' ')),e.command&&h('code.command',e.command)),h('button.btn.small',{onclick:check},'Check access'))}
// A short line in one voice, before it is chosen
const Y={text:'I found something in the drawer.',say:''};
export function sample(name){
  const b=h('button.btn.small',{disabled:!S.opt.studio.ready,onclick:async()=>{b.disabled=true;const d=await act({op:'preview_voice',name:name(),text:Y.text,say:Y.say});b.disabled=false;if(d)speak(d.url,b.querySelector('.pi'))}},h('span.pi',icon('play')),'Hear this voice');
  return h('details',h('summary','Try a short line'),h('div.stack',{style:{marginTop:'10px'}},h('input',{type:'text',maxlength:200,'aria-label':'Line to try',value:Y.text,oninput:e=>Y.text=e.target.value}),h('input',{type:'text',maxlength:160,'aria-label':'How to say it',placeholder:'How to say it, for example “quiet, holding back tears”',value:Y.say,oninput:e=>Y.say=e.target.value}),h('div.row',b)))}

// ---- the list of scripts, and a new one
const N={title:'',script:'',voice:''};
export function home(){
  const o=S.opt,v=o.voices.filter(x=>x.now&&(x.narrator||x.filipino));N.voice=N.voice||o.reels?.usual||v[0]?.name;
  const start=h('button.btn.go',{disabled:!o.studio.ready,onclick:async()=>{if(!N.script.trim())return say('Paste a script first.',true);start.disabled=true;const d=await act({op:'create',say:{title:N.title,script:N.script,voice:N.voice}});start.disabled=false;if(d){N.title=N.script='';go('/voice/'+d.id)}}},'Direct automatically');
  return h('div.vs',h('div.make',h('h1','Voice Studio'),h('p.soft','Paste a script. The studio decides how each thought should feel, and the narrator performs it. Then you listen and choose.'),
   h('div.composer.maker',engine(),field('Script',h('textarea',{rows:9,maxlength:12000,value:N.script,oninput:e=>N.script=e.target.value,placeholder:'Teka, ano ’yung nakabaon sa ilalim ng pintong ’to?'}),'One paragraph for each part. For two people, start a paragraph with “Ana: Akala ko entrance ’to.” Put multi-word names in brackets like [Ana Cruz].'),
    h('div.two',field('Speaker',speakers(N.voice,x=>N.voice=x,'Speaker')),field('Name',h('input',{type:'text',maxlength:90,value:N.title,oninput:e=>N.title=e.target.value,placeholder:'Optional'}))),sample(()=>N.voice),h('div.row',start))),
   h('div#films',list()))}
export function list(){const a=S.over.scripts||[];return a.length?[h('div.section',h('h2','Your scripts')),h('div.stack',a.map(x=>h('button.script-row',{onclick:()=>go('/voice/'+x.id)},h('b',x.title),h('span.small.muted',[x.voice,`${x.passages} passages`,x.chosen?`${x.chosen} chosen`:'none chosen yet',['queued','working'].includes(x.status)?'recording':x.status==='blocked'?'needs you':'',ago(x.updated)].filter(Boolean).join(' · ')))))]:h('p.muted',{style:{textAlign:'center'}},'Your scripts will appear here.')}
function speakers(value,on,label,only){
  const all=S.opt.voices.filter(v=>v.now||v.name===value),row=v=>[v.name,v.label+(v.now?'':' (retired)')],g=[['Filipino',all.filter(v=>v.filipino)],['English',all.filter(v=>!v.filipino)]].filter(([n])=>!only||n===only).map(([n,o])=>({g:n,o:o.map(row)}));return pick(g,value,on,label)}

// ---- one script or film
export async function open(id,main){
  if(V?.id===id){V.main=main;V.shown=null;draw();return}
  leave(null);V={id,main,sel:new Set,pairs:{},near:false,pron:['','']};fill(main,h('p.boot','Opening Voice Studio…'));
  try{const d=await get('/api/p/'+id);if(V?.id!==id)return;V.p=d;draw()}catch(e){fill(main,h('div.card',h('h2','This script could not be opened'),h('p.soft',e.message),h('button.btn',{onclick:()=>go('/voice')},'Back to Voice Studio')))}}
const name=who=>who==='narrator'?'Narrator':V.p.board?.cast.find(c=>c.id===who)?.name||nice(who);
function draw(){
  if(!V?.p||!V.main?.isConnected||!location.hash.startsWith('#/voice/'))return;if(pressed){V.deferred=true;return}const a=document.activeElement,inside=V.main.contains(a);
  if(inside&&a.matches('input[type=text],textarea')&&a.value!==a.dataset.was&&!V.saving){if(!V.wait){V.wait=true;a.addEventListener('blur',()=>{if(V)V.wait=false;setTimeout(draw,60)},{once:true})}return}
  const k=inside&&a.dataset.k,p=V.p,s=p.studio,top=V.main.scrollTop;
  if(!s)fill(V.main,h('div.card.stack',h('h2',p.title),h('p.soft','There are no words to read yet. Write or approve the story first.'),h('button.btn',{style:{justifySelf:'start'},onclick:()=>go('/film/'+p.id)},'Back to the film')));
  else{const have=new Set(s.passages.map(q=>q.g));V.sel=new Set([...V.sel].filter(g=>have.has(g)));fill(V.main,h('div.vs',head(p,s),state(p),h('div.vs-cols',h('div.stack',tools(p,s),s.undirected?.length>0&&h('section.card.stack',h('b','Not directed yet'),s.lines.filter(l=>s.undirected.includes(l.id)).map(l=>h('p.words',l.text)),h('p.small.soft','Press Direct automatically to record these lines.')),s.passages.map((q,i)=>passage(p,s,q,i))),h('div.stack',aside(p,s)))))}
  V.main.scrollTop=top;light();if(k)V.main.querySelector(`[data-k="${CSS.escape(k)}"]`)?.focus({preventScroll:true})}
function head(p,s){const film=!p.scratch;return h('div.row.vs-head',h('button.btn.icon-only',{'aria-label':film?'Back to the film':'Back to Voice Studio','data-k':'back',onclick:()=>go(film?'/film/'+p.id:'/voice')},icon('left')),h('div.grow',h('h1',p.title),h('p.small.muted',film?'The takes you choose here are the ones the film plays.':'A script on its own. Nothing here changes a film.')),
  !film&&Object.keys(s.speakers).length===1&&s.speakers.narrator?.filipino&&S.opt.reels&&h('button.btn',{'data-k':'reel',onclick:()=>{reelFrom(p,s);go('/reels')}},'Make a reel from this'))}
function state(p){
  const j=p.job||{},e=S.opt.studio,row=(bad,t,x,...b)=>h('div.notice'+(bad?'':'.info'),{role:bad?'alert':'status'},icon(bad?'warn':'info'),h('div.grow',h('b',t),x&&h('div.soft.small',x)),b),mine=['takes','import'].includes(j.kind),out=[];
  if(working(p))out.push(h('div.notice.info',{role:'status'},h('i.dot.busy'),h('div.grow',h('b',mine?(j.note||'Recording…'):'The film is being made. You can listen, and change the voice afterwards.'),mine&&j.part!=null&&h('div.meter',{style:{marginTop:'6px'}},h('i',{style:{width:Math.round(j.part*100)+'%'}}))),h('button.btn.small',{'data-k':'cancel',onclick:()=>act({op:'stop',id:p.id},()=>say('Stopping. Finished takes are kept.'))},'Cancel')));
  else if(mine&&['blocked','interrupted','cancelled'].includes(j.status))out.push(row(j.status==='blocked',j.status==='cancelled'?'Stopped. Finished takes are kept.':j.error||'The recording was interrupted. Finished takes are kept.',j.fix,h('button.btn.small',{'data-k':'retry',onclick:()=>act({op:'resume',id:p.id},d=>{V.p=d;draw()})},'Retry')));
  if(!e.ready)out.push(row(true,'New lines cannot be recorded yet. Your takes are safe.',[e.state,e.command?'The steps are under Engine on this page.':e.fix].filter(Boolean).join(' '),h('button.btn.small',{'data-k':'check',onclick:check},'Check access')));
  if(!p.scratch&&p.cuts?.length&&!p.fresh&&!working(p))out.push(row(false,'The film changed after its last cut.','Update the cut to hear the chosen takes there.',h('button.btn.small',{'data-k':'film',onclick:()=>go('/film/'+p.id)},'Open the film')));
  return out}
function tools(p,s){
  const off=working(p)||!S.opt.studio.ready,all=whole(s.passages,s.lines),n=V.sel.size,free=s.passages.filter(q=>(!q.use||q.changed)&&q.takes.some(t=>t.latest)).length;
  return h('div.vs-tools',h('button.btn.go',{disabled:off,'data-k':'direct',onclick:()=>send('voice_direct')},'Direct automatically'),
   all.length>0&&button('all',`Play the whole script, ${time(all.reduce((a,x)=>a+x.to+x.wait,0))}`,()=>play('all',all),'Play all'),
   h('button.btn.small',{disabled:off||!n,'data-k':'again',onclick:()=>send('voice_take',{passages:s.passages.filter(q=>V.sel.has(q.g)).map(q=>q.g)})},n?`Regenerate selection (${n})`:'Regenerate selection'),
   free>0&&h('button.btn.small',{disabled:working(p),'data-k':'useall',onclick:()=>send('voice_use_all')},'Use the newest takes'),
   h('button.btn.small',{disabled:working(p)||!s.undo,'data-k':'undo',onclick:()=>send('voice_undo')},'Undo'),
   h('div.seg',{role:'group','aria-label':'How to listen'},[[false,'Voice alone'],[true,'With the lines around it']].map(([v,t])=>h('button.chip',{'aria-pressed':String(V.near===v),'data-k':'near'+v,onclick:()=>{hush();V.near=v;draw()}},t))))}
function passage(p,s,q,i){
  const off=working(p),o=S.opt.studio,rows=q.lines.map(x=>s.lines.find(l=>l.id===x)),next=s.passages[i+1],set=f=>send('voice_set',{passage:q.g,fields:f}),who=s.speakers[q.who];let ab=V.pairs[q.g];if(!ab||!ab.every(t=>q.takes.some(x=>x.take===t)))ab=pair(q);
  const words=t=>t.how==='flow'?o.how.flow:`${o.presets[t.mood]?.label||nice(t.mood)}${t.own?` · “${t.own}”`:''}`,number=t=>q.takes.indexOf(t)+1,by=x=>q.takes.find(t=>t.take===x);
  return h('section.card.passage'+(q.use?'.chosen':''),{'aria-label':`Passage ${i+1}`},
   h('div.row',h('label.row.small.grow',h('input',{type:'checkbox',checked:V.sel.has(q.g),'data-k':'s'+q.g,onchange:e=>{e.target.checked?V.sel.add(q.g):V.sel.delete(q.g);draw()}}),h('b',`${i+1}. ${name(q.who)}`),h('span.muted',who?.label)),q.use?h('span.tag2','Chosen'):h('span.small.muted',p.scratch?'Not chosen yet':'The film uses the ordinary reading')),
   h('p.words',{lang:who?.filipino?'fil':'en'},rows.map((l,n)=>[n>0&&h('button.cut',{disabled:off,title:'Start a new passage here','aria-label':'Start a new passage at: '+l.text,'data-k':'c'+l.id,onclick:()=>set({split:l.id})},'¶'),l.text+' '])),
   q.lines.length>1&&h('details.small',h('summary','Read one line again'),rows.map(l=>h('div.row',h('span.grow',l.text),h('button.btn.small',{disabled:off||!o.ready||!who?.ok,'data-k':'l'+l.id,onclick:()=>send('voice_line',{line:l.id},()=>say('Only this line is read again. The other lines keep their take.'))},'Read again')))),
   h('div.two',field('Feeling',Object.assign(pick(Object.entries(o.presets).map(([k,x])=>[k,x.label]),q.mood,x=>set({mood:x}),'Feeling'),{disabled:feelingOff(off,q.how)})),field('Method',Object.assign(pick(Object.entries(o.how),q.how,x=>set({how:x}),'Method'),{disabled:off}))),
   q.how==='direct'?field('Your own direction',text(q.own,x=>set({own:x}),{maxlength:160,disabled:off,'data-was':q.own,'data-k':'o'+q.g,placeholder:o.presets[q.mood]?.says}),'In English, for example “hushed, as if someone may hear”. It is never spoken.'):h('p.small.muted','The narrator follows the meaning of the words. This method takes no direction.'),
   h('div.row.wrap',h('button.btn.small',{disabled:off||!o.ready||!who?.ok,'data-k':'t'+q.g,onclick:()=>send('voice_take',{passages:[q.g]})},q.takes.length?'Record another take':'Record'),bring(q.g,off),next&&next.who===q.who&&s.lines[s.lines.indexOf(rows.at(-1))+1]?.id===next.lines[0]&&h('button.btn.small.quiet',{disabled:off,'data-k':'j'+q.g,onclick:()=>set({join:true})},'Join with the next'),q.use&&h('button.btn.small.quiet',{disabled:off,'data-k':'n'+q.g,onclick:()=>send('voice_use',{passage:q.g,take:''})},p.scratch?'Choose none':'Use the ordinary reading')),
   (q.lost||q.changed)&&h('p.nope',q.lost?'The chosen recording is missing. Record this passage again.':'The words or the speaker changed after this take. It is recorded again when the film is made, or record it now.'),
   q.takes.length>0&&h('div.takes',q.takes.map(t=>h('div.vo',button('t'+q.g+t.take,`Play take ${number(t)}, ${words(t)}`,()=>hear(q,t)),h('div',h('div',`Take ${number(t)} · ${words(t)}`),h('span.small.muted',[t.seconds.toFixed(1)+' s',t.how==='direct'&&o.how[t.how],joinWarning(t),t.provider&&`${t.provider}, ${t.engine}`,!t.fits?'for earlier words or another speaker':!t.latest&&'earlier direction or spelling',ago(t.at)].filter(Boolean).join(' · '))),t.take===q.use?h('span.lv','In use'):h('button.btn.small',{disabled:off||!t.fits,'data-k':'u'+t.take,onclick:()=>send('voice_use',{passage:q.g,take:t.take},()=>say('This take is chosen.'))},'Use take')))),
   ab&&h('div.row.wrap.ab',{onkeydown:e=>{const x={a:0,b:1}[e.key.toLowerCase()];if(x!=null&&!e.metaKey&&!e.ctrlKey&&e.target.tagName!=='SELECT'){e.preventDefault();const t=by(ab[x]);play('ab'+x+q.g,V.near?around(s.passages,s.lines,q.g,t):[{card:t,from:0,to:t.seconds,wait:0}],ab.map(by))}}},h('b.small','Compare'),[0,1].map(x=>h('span.row',Object.assign(pick(q.takes.map(t=>[t.take,`Take ${number(t)}`]),ab[x],v=>{const n=[...ab];n[x]=v;V.pairs[q.g]=n;draw()},'Take '+'AB'[x]),{}),button('ab'+x+q.g,'Play '+'AB'[x],()=>{const t=by(ab[x]);play('ab'+x+q.g,V.near?around(s.passages,s.lines,q.g,t):[{card:t,from:0,to:t.seconds,wait:0}],ab.map(by))},'AB'[x]))),h('span.small.muted','Both play at the same loudness.')))}
// A sound file of the owner, for example from Google AI Studio
function bring(g,off){return h('label.btn.small'+(off?'.off':''),'Import a recording',h('input',{type:'file',accept:'audio/*,.wav,.mp3,.m4a,.flac,.ogg',disabled:off,'data-k':'f'+g,style:{position:'absolute',opacity:0,width:'1px'},onchange:e=>{const f=e.target.files[0];e.target.value='';if(!f)return;if(f.size>20e6)return say('Choose a sound file of up to 20 MB.',true);const r=new FileReader;r.onerror=()=>say('That file could not be read.',true);r.onload=()=>send('voice_import',{passage:g,audio:r.result.split(',')[1]});r.readAsDataURL(f)}}))}
function aside(p,s){
  const off=working(p),film=!p.scratch,said=Object.entries(s.said),save=x=>send('voice_said',{said:x},()=>{V.pron=['','']});
  return[h('div.card.stack',h('h3','Speakers'),Object.entries(s.speakers).map(([w,v])=>h('div.stack',field(name(w),film?h('p',v.label):Object.assign(speakers(v.name,x=>send('voice',{who:w,voice:{name:x}}),name(w)),{disabled:off})),!v.ok&&h('p.nope',(v.why||'This voice cannot speak here.')+' Choose another speaker yourself; it is never changed for you.'))),film?h('p.small.muted','Change a speaker in the Voices tab of the film.'):h('p.small.muted','Each speaker keeps their own voice.')),
   h('div.card.stack',h('h3','Pronunciation'),h('p.small.muted','Only the voice uses this. Captions keep your spelling.'),said.map(([w,x])=>h('div.row.small',h('span.grow',h('b',w),' → ',x),h('button.btn.small.quiet',{disabled:off,'aria-label':'Remove the spelling of '+w,'data-k':'r'+w,onclick:()=>save(Object.fromEntries(said.filter(y=>y[0]!==w)))},'Remove'))),
    h('div.two',h('input',{type:'text','aria-label':'Word in the script',placeholder:'Bacolor',disabled:off,'data-was':'','data-k':'w1',value:V.pron[0],oninput:e=>V.pron[0]=e.target.value}),h('input',{type:'text','aria-label':'How it sounds',placeholder:'Bakolór',disabled:off,'data-was':'','data-k':'w2',value:V.pron[1],oninput:e=>V.pron[1]=e.target.value})),h('button.btn.small',{style:{justifySelf:'start'},disabled:off,'data-k':'w3',onclick:()=>{const [a,b]=V.pron.map(x=>x.trim());return a&&b?save({...s.said,[a]:b}):say('Write the word and how it sounds.',true)}},'Add')),
   !film&&h('details.card',{open:V.editing,ontoggle:e=>{if(V&&e.target.isConnected)V.editing=e.target.open}},h('summary','Change the script'),h('div.stack',{style:{marginTop:'12px'}},(()=>{const t=h('textarea',{rows:10,maxlength:12000,value:V.draft??s.script,oninput:e=>V.draft=e.target.value,disabled:off,'aria-label':'Script','data-was':s.script,'data-k':'script'});return[t,h('p.small.muted','Passages whose words stay the same keep their takes.'),h('button.btn.small',{style:{justifySelf:'start'},disabled:off,'data-k':'scriptgo',onclick:()=>{t.dataset.was=t.value;send('voice_script',{script:t.value},()=>{V.draft=null;V.editing=false})}},'Save the script')]})())),
   h('div.card.stack',h('h3','Engine'),engine(),h('p.small.muted','Feeling and your own direction change the performance. Speed, strength in percent and stress on one word are not offered, because this engine does not follow them reliably.'),film&&h('p.small.muted','A film keeps the voice settings it was made with.'))]}
addEventListener('keydown',e=>{if(e.key==='Escape'&&now)hush()});
