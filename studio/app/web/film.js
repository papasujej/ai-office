// One film: concept, production, review, revisions and export. The page always shows what is saved on disk.
import {$,h,fill,icon,say,get,post,time,tenth,ago,nice,mb,pick,text,field,num,modal,speak} from './dom.js';
import {S,act,crew,poll} from './app.js';
import {scenePane} from './scene.js';
import {Player} from './player.js';
let F=null;
export const busy=()=>!!F?.p&&['queued','working'].includes(F.p.job?.status);
export const leave=id=>{if(F&&F.id!==id){F.player?.free();F=null}};
export const take=p=>{if(F&&p&&p.id===F.id&&p.board!==undefined){F.p=p;draw()}};
const media=(p,x)=>`/media/${p.id}/${x}`;
export const nameOf=(p,who)=>who==='narrator'?'Narrator':p.board?.cast.find(c=>c.id===who)?.name||nice(who);
export async function open(id,main){
  if(F?.id===id){F.main=main;F.key='';draw();return}
  F={id,main,tab:'scene',sel:null,seen:{},undo:[],vs:null,ask:'',key:''};fill(main,h('p.boot',{style:{padding:'30px'}},'Opening the film…'));
  try{F.p=await get('/api/p/'+id);draw()}catch(e){fill(main,h('div.sheet',h('div.card',h('h2','This film could not be opened'),h('p.soft',e.message),h('button.btn',{onclick:()=>location.hash='/'},'Back to projects'))))}}
export async function refresh(force){if(!F?.p||F.saving)return;const d=await get(`/api/p/${F.id}?since=${force?'':F.p.updated}`);if(!d.same&&F&&d.id===F.id){F.p=d;draw()}}

// ---- frame around every view
const STEPS=['Generate','Approve & produce','Review cut','Revise','Approve & export'];
function phase(p){return!p.concept?'start':p.cuts.length?'desk':!p.approval.concept?'concept':'making'}
export function draw(){
  if(!F?.p)return;const p=F.p,ph=phase(p),k=ph+(ph==='desk'?'':'')+(F.view||'');crew(p);
  const keep=document.activeElement,typing=keep&&F.main.contains(keep)&&/TEXTAREA|INPUT/.test(keep.tagName)&&keep.type!=='range'&&keep.type!=='checkbox';
  if(F.key===k&&typing&&!F.force){bar();notice();if(F.parts?.light)F.parts.light();F.stale=true;return}
  F.force=false;F.stale=false;
  if(F.key!==k){F.key=k;F.player?.free();F.player=null;F.parts={};const m=F.main;fill(m,F.bar=h('header.bar'),F.note=h('div'),F.body=h('div',{style:{flex:1,minHeight:0,display:'flex',flexDirection:'column'}}))}
  bar();notice();({start:starting,concept,making,desk})[ph](p)}
addEventListener('focusout',()=>setTimeout(()=>{if(F?.stale&&!F.main.contains(document.activeElement)){F.force=true;draw()}},120));
function bar(){
  const p=F.p,s=p.step;fill(F.bar,h('button.btn.quiet.icon-only',{'aria-label':'Back to projects',onclick:()=>location.hash='/'},icon('back')),h('h1',{title:p.title},p.title),p.test&&h('span.lv.judge','Test pilot'),
   h('ol.steps',STEPS.map((t,i)=>h('li',{class:i+1<s||s===5&&p.next.op==='reveal'?'did':i+1===s?'now':'','aria-current':i+1===s&&'step'},h('i',i+1<s?'✓':i+1),h('span',t)))),main())}

function main(){
  const p=F.p,n=p.next,go=(b,after)=>h('button.btn.go',{disabled:b.off,title:b.why||null,onclick:async e=>{e.currentTarget.disabled=true;await b.run();after?.()}},b.t);
  if(n.op==='wait')return h('button.btn',{onclick:()=>act({op:'stop',id:p.id},()=>say('Stopping. Finished work is kept.'))},'Stop');
  if(n.op==='resume')return h('span.row',n.force&&h('button.btn',{onclick:()=>act({op:'resume',id:p.id,force:true})},n.force),go({t:n.label,run:()=>act({op:'resume',id:p.id})}));
  if(n.op==='concept')return go({t:'Find a story',run:()=>act({op:'redo',id:p.id,rev:p.rev})});
  if(n.op==='approve')return go({t:n.label,run:()=>{F.view='';return act({op:'approve',id:p.id,rev:p.rev,key:p.approval.concept_key})}});
  if(n.op==='apply')return go({t:'Apply this change',run:()=>act({op:'apply',id:p.id,rev:p.rev,proposal:p.proposal.id},()=>say('Applied. Only the scenes that changed are being rebuilt.'))});
  if(n.op==='update')return go({t:n.label,run:()=>act({op:'update',id:p.id,rev:p.rev})});
  if(n.op==='approve_cut'){const c=p.cuts.at(-1),w=watched(c);return go({t:'Approve & export',off:w<.95,why:w<.95?`Watch the whole cut first (${Math.round(w*100)}% so far)`:null,run:()=>approveCut(c)})}
  if(n.op==='export')return go({t:'Export',run:()=>act({op:'export',id:p.id})});
  return go({t:n.label,run:()=>act({op:'reveal',id:p.id,token:p.exports.at(-1).token})})}
function approveCut(c){
  return new Promise(done=>{const p=F.p,judge=(c.review?.issues||[]).filter(i=>i.level!=='watch'),d=modal(h('div.stack',h('h2',`Approve cut ${c.n} for export?`),h('p.soft',`${p.title} · ${time(c.seconds)} · ${c.facts.captioned.width} × ${c.facts.captioned.height}. This approval belongs to these exact files. Any later change to the film cancels it.`),judge.length>0&&h('div.nope',`The review left ${judge.length} note${judge.length>1?'s':''} for you: ${judge.map(i=>i.text).join(' ')}`),h('p.small.muted','Nothing is published. You post it yourself when you are ready.'),h('div.row',{style:{justifyContent:'flex-end'}},h('button.btn',{onclick:()=>{d.close();draw();done()}},'Not yet'),h('button.btn.go',{onclick:async()=>{d.close();await act({op:'approve_cut',id:p.id,rev:p.rev,cut:c.n,token:c.token,watched:true});done()}},'Approve & export'))))})}
function notice(){
  const p=F.p,j=p.job||{},n=p.next,row=(info,t,x,...b)=>h('div.notice'+(info?'.info':''),{role:info?null:'alert'},icon(info?'info':'warn'),h('div.grow',h('b',t),x&&h('div.soft.small',x)),b);
  fill(F.note,p.trouble&&row(false,'Some scenes cannot be read.',p.trouble),n.op==='resume'&&n.why&&row(j.status!=='blocked',n.why,n.fix),!S.over.skill.ready&&row(false,'The animation skill is not complete, so nothing can be rendered.',S.over.skill.items.filter(i=>!i.ok&&i.level==='need').map(i=>`${i.name}: ${i.fix}`).join(' '),h('button.btn.small',{onclick:()=>act({op:'check'},r=>{Object.assign(S.over,r);draw();say(r.skill.ready?'Everything is in place again.':'Still missing.',!r.skill.ready)})},'Retry')),
   p.cuts.length>0&&!p.approval.concept&&!busy()&&row(true,'The concept changed, so it needs your approval again.','Open the Concept tab to read it.',h('button.btn.small',{onclick:()=>{F.tab='concept';draw()}},'Read it')),
   j.kind==='voices'&&j.status==='blocked'&&row(false,j.error,j.fix))}

// ---- 1. finding the story
function starting(p){
  fill(F.body,h('div.sheet',h('div.sheet-in',{style:{maxWidth:'720px'}},busy()?progress(p):h('div.card.stack',h('h2','No story yet'),h('p.soft','Press Find a story, or go back and choose one from the list.')),p.brief.topic&&h('div.card',h('h3','Your topic'),h('p.soft',{style:{marginTop:'8px'}},p.brief.topic)))))}
const LINES={concept:['concept'],film:['board','voice','staging','preview','animate','edit','review'],deliver:['deliver']};
function progress(p){
  const j=p.job,st=p.stages.find(s=>s.name===j.stage),lines=LINES[j.kind]||[],q=j.status==='queued',at=Math.max(0,lines.indexOf(j.stage)),part=p.progress||0;
  return h('div.card.now-card',h('i.dot.busy',{style:{width:'14px',height:'14px'}}),h('div.stack',{style:{gap:'7px'}},h('h2',q?'Waiting for its turn':st?.task||'Starting'),h('span.soft',q?p.ahead?`${p.ahead} film${p.ahead>1?'s are':' is'} made before this one. One heavy job runs at a time.`:'It starts in a moment.':j.note),h('div.meter',{role:'progressbar','aria-label':'Progress','aria-valuemin':0,'aria-valuemax':100,'aria-valuenow':Math.round(part*100)},h('i',{style:{width:`${Math.round(part*100)}%`}})),h('span.small.muted',q||!lines.length?'':`${st?.agent||'Executive Producer'}, step ${at+1} of ${lines.length}`)),h('span'))}

// ---- 2. the concept
function conceptForm(p){
  const c=p.concept,f={title:c.title,hook:c.hook,cover_text:c.cover_text,description:c.description,hashtags:(c.hashtags||[]).join(' ')},locked=p.cuts.length>0||p.revisions?.length>0,save=(k,v)=>act({op:'concept',id:p.id,rev:F.p.rev,fields:{[k]:v}});
  return h('fieldset.card.stack',{disabled:busy()},field('Title',text(f.title,v=>save('title',v),{maxlength:90})),field('First line',text(f.hook,v=>save('hook',v),{rows:2,maxlength:160,disabled:locked}),locked?'Change the first line in its scene.':'This is the first thing people hear and read.'),field('Words on the cover',text(f.cover_text,v=>save('cover_text',v),{maxlength:40})),field('Description',text(f.description,v=>save('description',v),{rows:3,maxlength:900})),field('Hashtags',text(f.hashtags,v=>save('hashtags',v))))}
const options=p=>p.concept.options.length>1&&h('div.opts',p.concept.options.map((o,i)=>h('button.opt',{'aria-pressed':String(i===p.concept.pick),disabled:busy()||p.cuts.length>0,onclick:()=>i!==p.concept.pick&&act({op:'concept',id:p.id,rev:p.rev,fields:{pick:i}})},h('h3',o.title),h('span.small.soft',`“${o.hook}”`),i===p.concept.recommended?.index&&h('span.small.muted','Recommended. '+p.concept.recommended.reason))));
const facts=p=>p.concept.claims?.length>0&&h('div.card.stack',h('h3','Facts to check'),p.concept.claims.map(c=>h('p.small.soft',typeof c==='string'?c:[c.text||c.claim,c.status,c.source].filter(Boolean).join(' · '))));
function concept(p){
  const c=p.concept;fill(F.body,h('div.sheet',h('div.sheet-in',busy()&&progress(p),options(p),h('div.concept',conceptForm(p),h('div.stack',h('div.card.stack',h('h3','The story'),h('p',c.premise),c.payoff&&h('p.soft','Ending: '+c.payoff),h('p.small.muted',c.note)),h('div.card.stack',h('h3','Who is in it'),c.cast.map(x=>h('p.small',h('b',x.name),x.role?`, ${x.role}`:''))),h('details.card',{open:true},h('summary','What happens'),h('div.stack.small.soft',c.beats.map(b=>h('p',h('b',nice(b.beat)+' '),b.text)))),facts(p),
    h('div.card.stack',h('h3','Narrator'),h('p.small.soft',(S.opt.voices.find(v=>v.name===(p.voices?.narrator?.name||S.over.settings.narrator))||{}).label||'Alistair'),h('p.small.muted','You can change the voice in Settings now, or for this film in the Voices tab later.')),
    !p.cuts.length&&h('button.btn',{disabled:busy(),onclick:()=>act({op:'redo',id:p.id,rev:p.rev})},'Find another story'))))))}
function making(p){
  const pr=p.preview,last=[...p.stages].filter(s=>s.status==='done').at(-1),old=$('video',F.body),same=old?.dataset.k===pr?.key;
  const vid=pr&&(same?old:h('video',{src:media(p,`previews/${pr.key}/captioned.mp4`),controls:true,playsinline:true,'data-k':pr.key}));
  fill(F.body,h('div.making',busy()?progress(p):h('div.card',h('h2','Production is paused'),h('p.soft','Everything finished so far is kept.')),
   pr&&h('section.row',{style:{alignItems:'flex-start',flexWrap:'nowrap',gap:'20px'}},h('div.screen',{style:{height:'min(56vh,520px)',flex:'none','--shape':p.brief.format.replace(':','/')}},vid),h('div.stack',h('h2','Motion preview'),h('p.soft',`Scenes ${pr.scenes[0]} to ${pr.scenes.at(-1)}, ${pr.seconds.toFixed(1)} seconds, rendered from the same saved scenes as the final film.`),h('p',pr.passed?'It passed the motion check, so the full film is being made now.':pr.issues.map(i=>i.text).join(' ')),busy()&&h('p.small.muted','Not what you had in mind? Press Stop, then edit the concept or wait for the cut and revise it.'))),
   !pr&&last&&h('p.soft',`Last finished: ${last.agent}. ${last.note||''}`),
   p.timeline&&p.thumbs&&h('section',h('div.section',h('h2','Storyboard'),h('span.muted.small',`${p.timeline.shots.length} scenes, ${time(p.timeline.duration)}`)),h('div.boards',p.board.scenes.map((s,i)=>h('div.stack',{style:{gap:'6px'}},h('div.still',{style:{aspectRatio:p.brief.format.replace(':','/')}},p.thumbs[s.id]?h('img',{src:media(p,'thumbs/'+p.thumbs[s.id]),alt:nice(s.beat)}):null,h('span.tag',i+1)),h('span.small.soft',s.lines.map(l=>l.text).join(' ')||nice(s.beat))))))))}

// ---- 3 to 5. the desk
const TABS=[['scene','Scene'],['voices','Voices'],['review','Review'],['versions','Versions'],['concept','Concept']];
export function watched(c){if(!F||!c)return 0;const w=F.seen[c.token];if(!w)return 0;return Math.min(1,w.size/Math.max(1,Math.floor(c.seconds*2)))}
function saw(c,t){const w=F.seen[c.token]??=new Set(),n=w.size,id=F.id;w.add(Math.floor(t*2));if(w.size!==n&&(watched(c)>=.95)!==((n/Math.max(1,Math.floor(c.seconds*2)))>=.95)){bar();if(!c.seen){c.seen=Date.now()/1000;post({op:'seen',id,cut:c.n,token:c.token}).then(()=>poll(true)).catch(()=>{})}}}
export const api={get F(){return F},media,select(id,seek=true){F.sel=id;const p=F.p,s=p.timeline.shots.find(x=>x.id===id);if(seek&&s)F.player?.toShot(id);if(F.tab!=='scene'){F.tab='scene'}side(F.p);strip(F.p)},
 async edit(board,note){const p=F.p;if(busy()){say('Wait for the current work to finish first.',true);return}F.undo.push(JSON.stringify(p.board));if(F.undo.length>40)F.undo.shift();F.saving=true;try{const d=await post({op:'scenes',id:p.id,rev:p.rev,board});F.saving=false;if(note)say(note);F.force=true;take(d)}catch(e){F.saving=false;F.undo.pop();say(e.message,true);F.force=true;await refresh(true)}},
 async undo(){const b=F.undo.pop();if(!b)return;F.saving=true;try{const d=await post({op:'scenes',id:F.p.id,rev:F.p.rev,board:JSON.parse(b)});F.saving=false;F.force=true;take(d);say('Undone.')}catch(e){F.saving=false;say(e.message,true);refresh(true)}},
 saw};
function desk(p){
  const m=F.parts;if(!F.sel||!p.board.scenes.some(s=>s.id===F.sel))F.sel=p.board.scenes[0].id;
  if(!m.desk){fill(F.body,m.desk=h('div.desk',h('div.floor',m.stage=h('div.theatre'),m.trans=h('div.transport'),m.strip=h('div.strip')),h('aside.side',m.tabs=h('div.tabs',{role:'tablist'}),m.pane=h('div.pane'),m.ask=h('div.ask'))));F.player=new Player(m.stage,m.trans,api);m.light=()=>{F.player.sync(F.p);strip(F.p)}}
  F.player.sync(p);strip(p);side(p)}
function strip(p){
  const el=F.parts.strip,tl=p.timeline,cut=p.cuts.at(-1),w=el.clientWidth||900,px=Math.max(24,(w-8)/tl.duration*.995),flags=new Set((cut?.review?.issues||[]).filter(i=>i.level==='fix'&&p.fresh).map(i=>i.shot)),x=el.scrollLeft;let from=null;
  const reel=h('div.reel',tl.shots.map((s,i)=>{const b=p.board.scenes[i],n=(p.pending||[]).includes(s.id);return h('button.clip',{'data-id':s.id,class:(n?'new ':'')+(flags.has(s.id)?'flag':''),style:{width:`${Math.max(46,s.length*px-4)}px`},draggable:!busy(),'aria-pressed':String(s.id===F.sel),title:`Scene ${s.n}, ${s.length.toFixed(1)} s. ${nice(b.beat)}${n?' Changed since the last cut.':''}`,onclick:()=>api.select(s.id),
    ondragstart:e=>{from=i;e.dataTransfer.effectAllowed='move';e.currentTarget.classList.add('drag')},ondragend:e=>e.currentTarget.classList.remove('drag'),ondragover:e=>{e.preventDefault();e.currentTarget.classList.add('over')},ondragleave:e=>e.currentTarget.classList.remove('over'),ondrop:e=>{e.preventDefault();if(from===null||from===i)return;const q=JSON.parse(JSON.stringify(p.board)),[m]=q.scenes.splice(from,1);q.scenes.splice(i,0,m);api.edit(q,'Scene order changed.')}},
    p.thumbs?.[s.id]?h('img',{src:media(p,'thumbs/'+p.thumbs[s.id]),alt:'',draggable:false}):h('img',{alt:''}),h('em',s.n),h('span',s.lines.map(l=>l.text).join(' ')||nice(b.beat)))}));
  fill(el,reel,F.parts.head=h('div.head'));el.scrollLeft=x;if(F.sel!==F.parts.shown){F.parts.shown=F.sel;const c=reel.querySelector(`[data-id="${F.sel}"]`);if(c&&(c.offsetLeft<x+8||c.offsetLeft+c.offsetWidth>x+w-8))el.scrollLeft=Math.max(0,c.offsetLeft-w/2+c.offsetWidth/2)}F.player?.mark()}
function side(p){
  const m=F.parts,top=m.pane.scrollTop,was=m.tab;fill(m.tabs,TABS.map(([k,t])=>h('button',{role:'tab','aria-selected':String(F.tab===k),onclick:()=>{F.tab=k;side(F.p)}},t,k==='review'&&p.fresh&&(p.cuts.at(-1).review?.issues||[]).some(i=>i.level!=='watch')?' •':'')));
  fill(m.pane,p.proposal&&F.tab!=='concept'&&proposal(p),({scene:()=>scenePane(p,F.sel,api),voices:()=>voicePane(p),review:()=>reviewPane(p),versions:()=>versions(p),concept:()=>conceptPane(p)})[F.tab]());
  m.tab=F.tab;m.pane.scrollTop=was===F.tab?top:0;ask(p)}
const conceptPane=p=>{const c=conceptForm(p);return[h('p.small.soft','Changing the title or the cover words here reopens concept approval. Earlier cuts stay in Versions.'),c,facts(p)]};
function ask(p){
  const m=F.parts,off=busy();if(m.ask.contains(document.activeElement)&&!F.force)return;const t=h('textarea',{'aria-label':'Ask for a change',placeholder:'Say what to change. For example: scene 3 closer. Longer pause after scene 2. Slower voice.',disabled:off,oninput:()=>F.ask=t.value,onkeydown:e=>{if(e.key==='Enter'&&(e.metaKey||e.ctrlKey))send()}});t.value=F.ask;
  const send=async()=>{const v=t.value.trim();if(!v)return t.focus();F.ask='';t.value='';t.blur();const d=await act({op:'note',id:p.id,rev:F.p.rev,text:v});if(!d){F.ask=v;F.force=true;draw()}};fill(m.ask,h('b.small','Ask for a change'),t,h('div.row',{style:{justifyContent:'space-between'}},h('span.small.muted','You see what will change before it happens.'),h('button.btn',{disabled:off,onclick:send},'Send note')))}
function proposal(p){
  const d=p.proposal,mark={changed:'Will be animated again',carried:'Follows from the scene before it',sound:'Sound only, the picture is reused',added:'New scene',removed:'Removed'},rows=(d.rows||[]);
  return h('div.change',h('h3',d.empty?'Nothing would change':'Here is what will change'),h('p.small.soft',`Your note: “${d.text}”`),!d.empty&&h('p',d.summary),rows.length>0&&h('ul',rows.map(r=>h('li',h('b',`Scene ${r.n??r.was}: ${mark[r.status]||r.status}`),(r.items||[]).map(i=>h('span',i))))),
   (d.unsupported||[]).map(u=>h('p.nope',`Not understood, so nothing was done about it: “${u}”`)),!d.empty&&h('p.small.muted',[d.reused&&`${d.reused} finished scene${d.reused===1?' is':'s are'} reused.`,d.reused&&d.waiting?`${d.waiting} more from your earlier edits will be drawn too.`:'',d.takes?`${d.takes} line${d.takes===1?'':'s'} recorded again.`:'',Math.abs((d.after||0)-(d.before||0))>.03?`Length ${d.before.toFixed(1)} → ${d.after.toFixed(1)} s, captions move with it.`:'Length stays the same.','Read by fixed rules on this computer.'].filter(Boolean).join(' ')),
   h('div.row',!d.empty&&h('button.btn.go',{disabled:busy(),onclick:()=>act({op:'apply',id:p.id,rev:p.rev,proposal:d.id},()=>say('Applied. Only the scenes that changed are being rebuilt.'))},'Apply this change'),h('button.btn',{disabled:busy(),onclick:()=>act({op:'discard',id:p.id,rev:p.rev})},d.empty?'Close':'Discard')))}
// Voices that can speak on this computer. The one in use stays visible even if it is missing here.
const choices=(now,who)=>S.opt.voices.filter(v=>(who!=='narrator'||v.narrator)&&v.ready||v.name===now).map(v=>[v.name,v.label+(v.ready?'':' (not ready here)')]);
function voicePane(p){
  const off=busy(),lines=p.timeline.shots.flatMap(s=>s.lines);
  return[h('p.small.soft','A voice is never changed for you. If it cannot speak, the film stops and says so.'),...Object.entries(p.voices||{}).map(([who,v])=>{const set=x=>act({op:'voice',id:p.id,rev:F.p.rev,who,voice:{...v,...x}}),au=p.auditions?.[who]||[];
   return h('fieldset.person',{disabled:off},h('h3',nameOf(p,who)),pick(choices(v.name,who),v.name,x=>set({name:x}),'Voice'),h('div.three',field('Speed',num(v.speed,x=>set({speed:x}),{min:.7,max:1.4,step:.02})),field('Pitch',num(v.pitch,x=>set({pitch:x}),{min:.7,max:1.6,step:.02}))),
    au.length>0&&h('div',au.map(a=>h('div.vo',h('button.play',{'aria-label':'Play '+a.label,onclick:e=>speak(media(p,`takes/${a.take}.wav`),e.currentTarget)},icon('play')),h('div',h('div',a.label),h('span.small.muted',`${Math.round(a.clear*100)}% clear, ${a.pace.toFixed(1)} words a second`)),a.voice.name===v.name?h('span.lv','In use'):h('button.btn.small',{onclick:()=>set(a.voice)},'Use')))),
    lines.some(l=>l.who===who)&&h('button.btn.small',{style:{justifySelf:'start'},onclick:()=>hear(p,who)},'Hear other voices'))})]}
function hear(p,who){const got=new Set,d=modal(h('div.stack',h('h2','Hear voices'),h('p.soft','Choose up to six. Each reads a line from this film. Recorded voices take about a minute.'),h('div.grid',{style:{gridTemplateColumns:'repeat(auto-fill,minmax(240px,1fr))',gap:'6px'}},choices(null,who).map(([k,t])=>h('label.row.small',h('input',{type:'checkbox',onchange:e=>{e.target.checked?got.add(k):got.delete(k);if(got.size>6){e.target.checked=false;got.delete(k);say('Six at a time.')}}}),t))),h('div.row',{style:{justifyContent:'flex-end'}},h('button.btn',{onclick:()=>d.close()},'Cancel'),h('button.btn.go',{onclick:()=>{if(!got.size)return say('Choose at least one voice.');d.close();act({op:'audition',id:p.id,who,names:[...got]})}},'Start'))))}
function reviewPane(p){
  const c=p.cuts.at(-1),r=c.review,f=c.facts.captioned,q=r?.facts||{},lv={fix:'Fix',judge:'Your call',watch:'Minor'};
  return[h('div',h('h2',`Cut ${c.n}`),h('p.small.soft',`${tenth(c.seconds)} · ${f.width} × ${f.height} · ${f.fps} fps · ${f.audio?.toUpperCase()} sound at ${c.loudness.lufs.toFixed(1)} LUFS · ${mb(f.bytes)}`),!p.fresh&&h('p.nope',{style:{marginTop:'9px'}},'You have changes that are not in this cut yet. These notes describe the cut, not your changes.')),
   !r?h('p.soft','The review has not finished yet.'):[h('div',r.issues.length?r.issues.map(i=>h('div.issue',h('button',{style:{all:'unset',cursor:'pointer'},onclick:()=>{if(p.board.scenes.some(s=>s.id===i.shot))F.sel=i.shot;F.player.seek(i.t);strip(F.p)},'aria-label':`Go to ${tenth(i.t)}`},h('time',tenth(i.t))),h('div',i.text,i.change&&h('div.small.muted',i.change)),h('div.stack',{style:{gap:'6px',justifyItems:'end'}},h('span.lv.'+i.level,lv[i.level])))):h('p','No problems found.'+(p.approval.final?'':' Watch it yourself before you approve.'))),
    h('details',h('summary','What was measured'),h('div.stack.small.soft',{style:{gap:'5px'}},q.words&&h('p',`${Math.round(q.understood*100)}% of ${q.words} words recognised in the finished mix. Captions within ${Math.abs(q.caption_offset).toFixed(2)} s of the voice.`),q.caption_box&&h('p',`Captions stay between ${Math.round(q.caption_box[1]*100)}% and ${Math.round(q.caption_box[3]*100)}% of the height and end ${Math.round((1-q.caption_box[2])*100)}% from the right edge.`),q.motion&&h('p',`Every scene was checked for movement. Longest still moment: ${Math.max(...q.motion.map(m=>m.still)).toFixed(1)} s.${q.flow?` Motion check of the whole film: ${q.flow.pass?'passed':'not passed'}.`:''}`),h('p',(q.seek_share??(q.seek===0?0:1))<=.0003?'Jumping to any frame gives the same picture as playing to it.':'Frame repeatability was not confirmed.'),h('p','These are measurements. Nobody has watched it yet, so watch it yourself.')))],
   p.staging?.some(s=>s.level!=='info')&&h('details',{open:p.staging.some(s=>s.level==='warn')},h('summary','Stage check'),h('div.stack.small.soft',{style:{gap:'7px'}},p.staging.filter(s=>s.level!=='info').map(s=>h('p',`Scene ${s.n}: ${s.text}`)))),p.exports?.length>0&&exported(p)]}
function exported(p){const e=p.exports.at(-1),c=p.concept,post=[c.title,'',c.description,'',(c.hashtags||[]).join(' ')].join('\n').trim(),cur=p.approval.final?.token===e.token;return h('section.ver'+(cur?'.now':''),h('h3',cur?'Exported':'Earlier export'),h('p.small.soft',`Cut ${e.cut}, ${ago(e.at)}. Saved in the folder of finished videos.`),h('div.stack',{style:{gap:'4px'}},e.files.map(x=>{const n=typeof x==='string'?x:x.name;return h('a.small',{href:media(p,`exports/${e.dir}/${encodeURIComponent(n)}`)},n+(x.bytes?` (${mb(x.bytes)})`:''))})),h('div.row',h('button.btn.small',{onclick:()=>act({op:'reveal',id:p.id,token:e.token})},`Show in ${S.opt.folders}`),h('button.btn.small',{onclick:()=>navigator.clipboard.writeText(post).then(()=>say('Title, description and hashtags are copied.'))},'Copy post text'),h('button.btn.small',{onclick:()=>location.hash='/numbers'},'Add its numbers')))}
function versions(p){
  return[p.exports?.length>0&&exported(p),h('p.small.soft','Every cut is kept. Watch any of them, compare two side by side, or go back to one.'),[...p.cuts].reverse().map(c=>h('div.ver'+(c.current?'.now':''),h('div.row',{style:{alignItems:'flex-start',flexWrap:'nowrap'}},h('img',{src:media(p,`cuts/${c.n}/cover.jpg`),alt:'',style:{width:'52px',borderRadius:'7px'}}),h('div.grow',h('h3',`Cut ${c.n}`),h('div.small.soft',c.note),h('div.small.muted',`${tenth(c.seconds)} · ${c.made.length} scene${c.made.length===1?'':'s'} rendered, ${c.reused.length} reused · ${ago(c.at)}`))),h('div.row',h('button.btn.small',{onclick:()=>{F.vs=null;F.player.cut(c.n)}},'Watch'),c.n!==p.cuts.at(-1).n&&h('button.btn.small',{onclick:()=>F.player.compare(c.n)},`Compare with cut ${p.cuts.at(-1).n}`),c.n!==p.cuts.at(-1).n&&h('button.btn.small.quiet',{disabled:busy(),onclick:()=>act({op:'restore',id:p.id,rev:p.rev,cut:c.n},()=>say(`Scenes from cut ${c.n} are back. Press Update cut to build them.`))},'Go back to this')))),
   p.revisions?.length>0&&h('details',h('summary','All changes'),h('div.stack.small',[...p.revisions].reverse().map(r=>h('p',h('b',r.summary),h('br'),h('span.muted',`${'Applied by you'}, ${ago(r.at)}`)))))]}
