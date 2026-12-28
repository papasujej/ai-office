// The shot plan: Claude Sonnet 5.6 directs the saved scenes, and every shot can be revised, approved or edited by hand.
import {h,icon,say,nice,ago,modal} from './dom.js';
import {S,act} from './app.js';
import {busy,nameOf} from './film.js';
const typed={};
async function check(){const r=await act({op:'director_check'});if(r){S.opt.director={...S.opt.director,...r.director};say(r.director.why||(r.director.checked?`${r.director.model} answers with your key.`:`${r.director.model} was not found for this key.`),!r.director.checked&&r.director.api)}}
export function director(){
  const d=S.opt.director;return h('div.engine',h('i.dot.'+(d.ready?'ok':'bad')),h('div.grow',h('b',d.model),h('div.small.muted',d.ready?`Through ${d.route}. No other model is ever used instead.`:d.why),!d.api&&h('details.small',h('summary',d.ready?'Use the Anthropic API instead':'How to connect the Anthropic API'),h('p.soft',`Make a key at ${d.where}. Each direction is then billed to that account. ${d.how}`),d.command&&h('code.command',d.command))),h('button.btn.small',{onclick:check},'Check access'))}
// One cue in plain words
export function cue(p,c){
  const a=c.what,to=x=>Array.isArray(x)?'a point':p.board.scenes.some(s=>s.stage[x])||p.board.cast.some(q=>q.id===x)?nameOf(p,x):nice(x).toLowerCase();
  if(c.kind==='camera')return`Camera: ${nice(a.size).toLowerCase()} on ${(a.on||[]).map(to).join(' and ')}${a.drift?a.drift==='hold'?', held still':`, ${nice(a.drift).toLowerCase()}`:''}${a.cut?', cut':''}`;
  if(c.kind==='burst')return`Effect: ${nice(a.kind||a.do||'burst').toLowerCase()}`;
  const who=to(a.who);if(a.do==='face')return`${who}: face turns ${nice(a.face).toLowerCase()}${a.for?` over ${a.for} s`:''}`;
  return`${who}: ${nice(a.do).toLowerCase()}${a.item?` ${to(a.item)}`:''}${a.to?` toward ${to(a.to)}`:''}${a.near?` beside ${to(a.near)}`:''}`}
function ask(p){const d=modal(h('div.stack',h('h2','Direct with Sonnet?'),h('p.soft','Sonnet reads the script, the scenes and the timing of the recorded lines, and plans camera, faces, gestures and pauses. The scenes change and a motion preview is made. Words and recordings stay the same, and shots you approved are left alone.'),h('p.small.muted',S.opt.director.api?'This uses your Anthropic API account.':'This uses some of your Claude allowance.'),h('div.row',{style:{justifyContent:'flex-end'}},h('button.btn',{onclick:()=>d.close()},'Not now'),h('button.btn.go',{onclick:()=>{d.close();act({op:'direct',id:p.id,rev:p.rev})}},'Direct with Sonnet'))))}
export function planPane(p,api){
  const off=busy(),q=p.plan,ready=S.opt.director.ready,last=q?.said?.at(-1),start=h('button.btn'+(q?'':'.go'),{style:{justifySelf:'start'},disabled:off||!ready,onclick:()=>ask(p)},q?'Direct again':'Direct with Sonnet');
  if(!q)return[h('h2','Shot plan'),h('p.soft','Let Sonnet direct the saved scenes: framing, movement, faces, gestures, pauses and transitions, timed to the recorded lines.'),director(),start];
  return[h('div',h('h2','Shot plan'),h('p.small.muted',`${q.name}, through ${q.route}, ${ago(q.at)}. Saved with the film, so playing and exporting ask nothing again.`)),q.approach&&h('p.soft',q.approach),last?.text&&h('p.small',h('b','Last revision: '),last.did),
   h('div.row.wrap',start,q.undo&&h('button.btn.small',{disabled:off,onclick:()=>act({op:'plan_swap',id:p.id,rev:p.rev},()=>say('The direction before is back. Press it again to return.'))},'Swap with the direction before')),
   ...q.shots.map(s=>{const k=p.id+s.id,box=h('textarea',{rows:2,maxlength:1000,disabled:off||s.ok,'aria-label':`Change shot ${s.n}`,placeholder:'For example: hold still longer, then let the smile fade.',oninput:e=>typed[k]=e.target.value});box.value=typed[k]||'';
    return h('section.card.stack.shot'+(s.id===api.F.sel?'.on':''),{'aria-label':`Shot ${s.n}`},h('div.row',h('button.btn.small.quiet.grow',{style:{justifyContent:'flex-start'},onclick:()=>{api.F.sel=s.id;api.F.player?.toShot(s.id)}},`Shot ${s.n} · ${s.length.toFixed(1)} s`),s.ok&&h('span.tag2','Approved'),h('button.btn.small',{disabled:off,onclick:()=>act({op:'shot_ok',id:p.id,rev:p.rev,scene:s.id,on:!s.ok})},s.ok?'Open again':'Approve shot')),
     s.purpose&&h('p',s.purpose),s.continuity&&h('p.small.soft',h('b','Continuity: '),s.continuity),!s.directed&&h('p.small.muted','Not directed yet.'),s.look.map(x=>h('p.nope',x)),
     h('details',h('summary',`Cues (${s.cues.length})`),h('ol.cues.small',s.cues.map(c=>h('li',h('time',c.t.toFixed(1)+' s'),h('span',cue(p,c),c.word&&h('span.muted',` on “${c.word}”`))))),h('button.btn.small.quiet',{onclick:()=>api.select(s.id)},'Edit by hand')),
     !s.ok&&h('div.stack',box,h('button.btn.small',{style:{justifySelf:'start'},disabled:off||!ready,onclick:async()=>{const t=box.value.trim();if(!t)return box.focus();if(await act({op:'direct',id:p.id,rev:p.rev,scene:s.id,text:t}))delete typed[k]}},'Revise only this shot')))}),
   director()]}
