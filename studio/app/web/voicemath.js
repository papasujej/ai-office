// Pure sums for Voice Studio: levels and what plays when. No page here, so the tests can run it.
export const gain=(lufs,target)=>Number.isFinite(lufs)&&Number.isFinite(target)?Math.min(1,10**((target-lufs)/20)):1;
// Every recording is turned down to the quietest one, so that the louder take never wins by being louder.
export const level=cards=>{const a=cards.map(c=>c?.lufs).filter(Number.isFinite);return a.length?Math.min(...a):0};
// The take that stands for a passage: the one in use, or the newest that fits its words.
export const stand=q=>q.takes.find(t=>t.take===q.use)||[...q.takes].reverse().find(t=>t.fits)||null;
export const pauseAfter=(q,lines)=>lines.find(l=>l.id===q.lines.at(-1))?.pause||0;
// Passages in order; one line read on its own is an alternative, not a part of the whole.
const row=passages=>passages.filter(q=>!q.only);
// The end of the passage before, this take, and the start of the passage after.
export function around(passages,lines,g,take,near=4){
  const q=passages.find(q=>q.g===g),all=row(passages),first=q.only?all.findIndex(x=>x.lines.includes(q.lines[0])):all.indexOf(q),a=all[first-1],b=all[first+1],before=a&&stand(a),after=b&&stand(b),out=[];
  if(before)out.push({card:before,from:Math.max(0,before.seconds-near),to:before.seconds,wait:pauseAfter(a,lines)});
  out.push({card:take,from:0,to:take.seconds,wait:after?pauseAfter(q,lines):0,main:true});
  if(after)out.push({card:after,from:0,to:Math.min(near,after.seconds),wait:0});return out}
export function whole(passages,lines){return row(passages).map(q=>({q,card:stand(q)})).filter(x=>x.card).map(({q,card})=>({g:q.g,card,from:0,to:card.seconds,wait:pauseAfter(q,lines)}))}
// Start times, with each wait after its part.
export function plan(parts){let t=0;return parts.map(p=>{const at=t;t+=p.to-p.from+p.wait;return{...p,at}})}
export const pair=q=>{const b=stand(q),a=[...q.takes].reverse().find(t=>t!==b);return a&&b?[b.take,a.take]:null};

// One target for both alternatives, even if the quietest card is outside the current playback.
export const playbackLevel=(parts,alternatives=[])=>level([...alternatives,...parts.map(x=>x.card)]);
export const feelingOff=(busy,method)=>busy||method==='flow';
export const joinWarning=take=>take.joined>0?'Lines may run together. Listen before choosing.':'';
// A blur saves the direction before the subsequent click can ask for a take.
export async function enqueue(page,request,active){
  (page.pending??=[]).push(request);
  if(page.saving)return;
  page.saving=true;
  try{
    while(active()&&page.pending.length){
      const next=page.pending.shift(),d=await next.send(page.p.rev);
      if(!d||!active())return false;
      page.p=d;next.done?.(d);
    }
    return true;
  }finally{page.saving=false;page.pending.length=0}
}
