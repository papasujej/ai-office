// The large player. It plays finished cuts, compares two of them, or runs the saved scenes live in the animation engine for instant feedback.
import {h,fill,icon,say,post,tenth} from './dom.js';
const SIZE={'9:16':[540,960],'16:9':[960,540],'1:1':[720,720]};
export class Player{
  constructor(stage,trans,api){Object.assign(this,{stage,trans,api,mode:'cut',n:null,last:null,caps:true,guides:false,loop:false,mute:false,on:false,key:'',live:null});
    this.keys=e=>{if(e.target.closest?.('input,textarea,select,button,dialog,summary')&&e.key!==' '||e.target.closest?.('input,textarea,select,dialog'))return;if(e.key===' '&&!e.target.closest?.('button')){e.preventDefault();this.toggle()}else if(e.key==='ArrowRight'){this.step(1);e.preventDefault()}else if(e.key==='ArrowLeft'){this.step(-1);e.preventDefault()}};addEventListener('keydown',this.keys);
    const loop=()=>{this.raf=requestAnimationFrame(loop);this.tick()};loop()}
  free(){cancelAnimationFrame(this.raf);removeEventListener('keydown',this.keys);this.pause();this.ac?.close();this.ac=null}
  // ---- what is playing
  sync(p){this.p=p;const c=p.cuts.at(-1).n;if(this.n===null||this.n===this.last||!p.cuts.some(x=>x.n===this.n)){if(this.mode==='live'&&this.last!==null&&c!==this.last)this.mode='cut';this.n=c}this.last=c;if(this.mode==='compare'&&!p.cuts.some(x=>x.n===this.other))this.mode='cut';this.draw();if(this.mode==='live'){const k=JSON.stringify([p.board,p.voices,p.cast]);if(k!==this.bk){this.bk=k;this.load()}}}
  cut(n){this.pause();this.mode='cut';this.n=n;this.key='';this.draw()}
  compare(n){this.pause();this.mode='compare';this.other=n;this.n=this.last;this.key='';this.draw()}
  goLive(at){this.pause();this.mode='live';this.want=at;this.bk='';this.sync(this.p)}
  get film(){return this.p.cuts.find(c=>c.n===this.n)}
  shots(){return this.mode==='live'?this.live?.shots||[]:this.film?.shots||[]}
  get length(){const s=this.shots().at(-1);return s?s.start+s.length:0}
  get time(){return this.mode==='live'?this.lt||0:this.video?.currentTime||0}
  src(n){return`/media/${this.p.id}/cuts/${n}/${this.caps?'captioned':'clean'}.mp4`}
  vid(n,mute){return h('video',{src:this.src(n),poster:this.src(n).replace(/[^/]+$/,'cover.jpg'),playsinline:true,preload:'auto',muted:mute,onclick:()=>this.toggle(),onended:()=>{this.on=false;this.bar()},onloadedmetadata:e=>{if(!e.target.currentTime)e.target.currentTime=.02},onerror:()=>say('This cut could not be played.',true)})}
  draw(){
    const k=[this.mode,this.n,this.other,this.caps,this.p.brief.format].join();if(k!==this.key){this.key=k;const at=this.time,shape={'--shape':this.p.brief.format.replace(':','/')};this.video=this.video2=null;this.frame=null;
      if(this.mode==='live'){this.frame=h('iframe',{src:'/engine/',title:'Live scene preview'});fill(this.stage,this.screen=h('div.screen',{style:shape},this.frame,this.veil=h('div.empty',h('p','Loading the scene…')),h('span.badge','Live preview')));this.ready=this.boot()}
      else if(this.mode==='compare'){this.video2=this.vid(this.other,true);this.video=this.vid(this.n,this.mute);fill(this.stage,h('div.pair',h('figure',h('figcaption',`Cut ${this.other}`),h('div.screen',{style:shape},this.video2)),h('figure',h('figcaption',`Cut ${this.n}`),this.screen=h('div.screen',{style:shape},this.video))))}
      else{this.video=this.vid(this.n,this.mute);fill(this.stage,this.screen=h('div.screen',{style:shape},this.video,this.tag=h('span.badge')))}
      for(const v of[this.video,this.video2])if(v){v.muted=v===this.video2||this.mute;if(at)v.addEventListener('loadedmetadata',()=>v.currentTime=Math.min(at,v.duration-.05),{once:true})}}
    if(this.tag&&this.mode==='cut')this.tag.textContent=`Cut ${this.n}${this.n===this.last?this.p.fresh?'':' · before your latest edits':' · earlier'}`;
    this.g?.remove();if(this.guides)this.screen.append(this.g=h('div.guides'));this.bar()}
  bar(){
    const b=(i,t,on,x={})=>h('button.btn.icon-only',{'aria-label':t,title:t,onclick:on,...x},icon(i)),tog=(i,t,k)=>h('button.btn.icon-only',{class:this[k]?'on':'','aria-pressed':String(this[k]),'aria-label':t,title:t,onclick:()=>{this[k]=!this[k];this.draw();this.paint(true)}},icon(i));
    fill(this.trans,b('prev','Previous scene',()=>this.step(-1)),h('button.btn.go',{'aria-label':this.on?'Pause':'Play',style:{padding:'9px 18px'},onclick:()=>this.toggle()},icon(this.on?'pause':'play')),b('next','Next scene',()=>this.step(1)),this.clock=h('span.clock'),tog('cc','Captions','caps'),tog('guide','Show the area apps cover','guides'),tog('loop','Repeat the selected scene','loop'),h('button.btn.icon-only',{class:this.mute?'on':'','aria-pressed':String(this.mute),'aria-label':'Mute',title:'Mute',onclick:()=>{this.mute=!this.mute;if(this.video)this.video.muted=this.mute;if(this.gain)this.gain.gain.value=this.mute?0:1;this.bar()}},icon(this.mute?'mute':'sound')),b('full','Full screen',()=>this.screen.requestFullscreen?.()),
     this.mode==='cut'?h('button.btn',{title:'Run the saved scenes in the engine right now, with voices only',onclick:()=>this.goLive(this.api.F.sel)},'Play scenes live'):h('button.btn',{onclick:()=>this.cut(this.last)},'Back to the cut'));this.shown=null}
  // ---- controls
  toggle(){this.on?this.pause():this.play()}
  async play(){if(this.mode==='live'){if(!this.live)return;if(this.lt>=this.length-.05)this.lt=0;this.ac??=new AudioContext;await this.ac.resume();if(!this.gain){this.gain=this.ac.createGain();this.gain.gain.value=this.mute?0:1;this.gain.connect(this.ac.destination)}this.on=true;this.speak()}
    else{const v=this.video;if(!v)return;if(v.ended||v.currentTime>=v.duration-.05)v.currentTime=0;if(this.video2)this.video2.currentTime=v.currentTime;this.on=true;try{await Promise.all([v.play(),this.video2?.play()])}catch{this.on=false}}this.bar()}
  pause(){this.on=false;this.hush();this.video?.pause();this.video2?.pause();if(this.p)this.bar()}
  seek(t){t=Math.max(0,Math.min(t,this.length-.02));if(this.mode==='live'){this.lt=t;if(this.on)this.speak();this.paint(true)}else{if(this.video)this.video.currentTime=t;if(this.video2){const s=this.at(t),o=this.p.cuts.find(c=>c.n===this.other).shots.find(x=>x.id===s?.id);this.video2.currentTime=o?o.start+Math.min(t-s.start,o.length-.05):t}}this.shown=null}
  at(t){return this.shots().filter(s=>s.start<=t+.001).at(-1)}
  step(d){const a=this.shots(),i=a.indexOf(this.at(this.time)),s=a[Math.max(0,Math.min(a.length-1,d<0&&this.time-a[i]?.start>.7?i:i+d))];if(s){this.seek(s.start+.01);this.api.select(s.id,false)}}
  toShot(id){const s=this.shots().find(s=>s.id===id);if(s)this.seek(s.start+.01);else if(this.mode!=='live')say('This scene is not in the cut yet. Play it live, or update the cut.')}
  // ---- live engine
  async boot(){for(let i=0;i<200;i++){const w=this.frame?.contentWindow;if(!w)return null;if(w.engineReady){const[W,H]=SIZE[this.p.brief.format];w.document.getElementById('stage').style.cssText='width:100vw;height:100vh;object-fit:contain;display:block';w.DirectorTimeline.size(W,H,1.25);return w.DirectorTimeline}await new Promise(r=>setTimeout(r,60))}say('The live preview could not start.',true);return null}
  async load(){const my=this.turn=(this.turn||0)+1,was=this.live&&this.at(this.lt||0),into=was?(this.lt||0)-was.start:0;let d,E;try{[d,E]=await Promise.all([post({op:'live',id:this.p.id}),this.ready])}catch(e){say(e.message,true);return}if(my!==this.turn||!E||this.mode!=='live')return;this.engine=E;E.load(d.scene);this.live=d;const s=d.shots.find(s=>s.id===(this.want||was?.id));this.lt=s?s.start+(this.want?.01:Math.min(into,s.length-.05)):0;this.want=null;this.veil?.remove();this.shown=null;this.paint(true);if(this.on)this.speak()}
  paint(force){if(this.mode==='live'&&this.live&&this.engine&&(force||this.on))try{this.engine.setTime(this.lt,{captions:this.caps})}catch{}}
  hush(){for(const s of this.said||[])try{s.stop()}catch{}this.said=[]}
  async speak(){this.hush();const my=this.say=(this.say||0)+1,t=this.lt,need=this.live.shots.flatMap(s=>s.voice.filter(v=>v.ready&&s.start+v.end>t).map(v=>({...v,at:s.start+v.start})));this.buf??=new Map;const near=need.filter(v=>v.at<t+9);
    await Promise.all(near.map(async v=>{if(!this.buf.has(v.take))this.buf.set(v.take,await this.ac.decodeAudioData(await(await fetch(`/media/${this.p.id}/takes/${v.take}.wav`)).arrayBuffer()))}).map(x=>x.catch(()=>null)));if(my!==this.say||!this.on)return;
    this.zero=this.ac.currentTime-t;for(const v of near){const b=this.buf.get(v.take);if(!b)continue;const s=this.ac.createBufferSource();s.buffer=b;s.connect(this.gain);const w=this.zero+v.at;s.start(Math.max(this.ac.currentTime,w),Math.max(0,t-v.at));this.said.push(s)}this.more=t+7}
  tick(){
    if(!this.p||!this.clock)return;if(this.on&&this.mode==='live'&&this.live&&this.zero!==undefined){this.lt=this.ac.currentTime-this.zero;if(this.lt>=this.length){this.lt=this.length-.02;this.paint();this.pause()}else if(this.lt>this.more)this.speak()}
    const t=this.time;if(this.on){if(this.mode!=='live'&&this.n===this.last)this.api.saw(this.film,t);if(this.loop){const s=this.shots().find(s=>s.id===this.api.F.sel);if(s&&(t>s.start+s.length-.04||t<s.start-.1))this.seek(s.start+.01)}this.paint()}
    const k=t.toFixed(1);if(k!==this.shown){this.shown=k;this.clock.textContent=`${tenth(t)} / ${tenth(this.length)}`}this.mark()}
  mark(){const f=this.api.F,head=f?.parts?.head,strip=f?.parts?.strip;if(!head||!strip||!this.p)return;const s=this.at(this.time),c=s&&strip.querySelector(`[data-id="${s.id}"]`);head.hidden=!c;if(c){const x=c.offsetLeft+Math.min(1,(this.time-s.start)/s.length)*c.offsetWidth;head.style.transform=`translateX(${x}px)`;if(this.on&&(x<strip.scrollLeft||x>strip.scrollLeft+strip.clientWidth-40))strip.scrollLeft=x-60}}
}
