"""Voice Producer. Records every line with one of Google's voices and aligns its words on this computer. Each line's mood and its pauses reach the voice. A chosen voice is never swapped for another."""
import itertools,math,sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from .core import *
from . import animator,cloud,google,scene
from . import board as bd
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
AGENT='Voice Producer'
RATE=24000
# ---------------------------------------------------------------- who can speak
# The same thirty voices speak both languages. The mark says which one a film uses, so that its words are timed the right way.
ENGLISH,FILIPINO={'gg_'+n.lower():n for n in google.VOICES},{'gf_'+n.lower():n for n in google.VOICES}
USUAL='gg_puck'
# Voices of engines that are gone. Their finished recordings stay and still play, so their names stay known. None of them can speak again.
NAMES=dict(nd_alistair='Alistair · British documentary narrator',nd_walter='Walter · warm American storyteller',nd_jonah='Jonah · dry-witted American',nd_clara='Clara · gentle American storyteller',
 vx_pip='Pip · bright, playful young American',vx_theo='Theo · quick, funny American',vx_maeve='Maeve · mischievous Irish storyteller',vx_otis='Otis · spry American grandfather',vx_robin='Robin · curious, a little nervous',
 fl_andres='Andres · calm, down-to-earth Filipino',fl_mika='Mika · lively young Filipina',fl_luz='Luz · warm Filipino friend',fl_kiko='Kiko · bright young Filipino',fl_ina='Ina · gentle Filipino mother',fl_dante='Dante · calm Filipino storyteller',fl_lauro='Lauro · theatrical Filipino stage actor',fl_crispin='Crispin · intense, theatrical Filipino',fl_corazon='Corazon · passionate, theatrical Filipino actress',
 am_michael='Michael · even, dry American',am_puck='Puck · bright, quick American',am_fenrir='Fenrir · big, confident American',am_adam='Adam · low, plain American',am_onyx='Onyx · deep, slow American',am_eric='Eric · light American',am_liam='Liam · young American',am_echo='Echo · soft American',
 bm_george='George · dry British',bm_fable='Fable · storybook British',bm_lewis='Lewis · gravelly British',bm_daniel='Daniel · clear British',
 af_heart='Heart · warm, natural American',af_bella='Bella · lively American',af_nicole='Nicole · hushed American',af_sarah='Sarah · calm American',af_sky='Sky · airy American',af_nova='Nova · crisp American',af_kore='Kore · firm American',bf_emma='Emma · clear British',bf_isabella='Isabella · smooth British',bf_alice='Alice · bright British',bf_lily='Lily · gentle British')
MADE=dict(nd='Qwen3-TTS 1.7B (Apache 2.0)',vx='VoxCPM2 (Apache 2.0)',fl='VoxCPM2 (Apache 2.0)')
def filipino(v):return str(v['name'] if isinstance(v,dict) else v).startswith(('fl_','gf_'))
def narrators():return list(ENGLISH)
def filipinos():return list(FILIPINO)
def available():
    """The voices that can be chosen. Choosing one needs no key; recording a new line does."""
    return {**ENGLISH,**FILIPINO}
def everyone():return {**NAMES,**{k:f'{n} · {google.VOICES[n]}'+(', Filipino' if k in FILIPINO else '') for k,n in available().items()}}
def label(v):n=v['name'] if isinstance(v,dict) else v;return everyone().get(n,n).split(' ·')[0]
def usual():return USUAL
def retired(name):return name in NAMES
def missing(name):return f'{label(name)} belongs to a voice engine this studio no longer uses.','Choose one of Google’s voices in its place, under Voices or in Settings. The finished recordings are kept and still play.'
def status():
    """Whether new lines can be recorded, in plain facts for the page."""
    ok=google.ready();q=cloud.setup('google')
    return dict(ready=ok,provider='Google AI Studio',state='Ready. Google speaks new lines over the internet.' if ok else 'No key yet, so no new line can be recorded. Finished recordings play, and you can import audio.',fix='' if ok else f'Make a key at {q["where"]}. {q["how"]}',command='' if ok else q['command'],models=google.MODELS,model=google.MODEL,seen=google.seen() if ok else None)
def engines():
    q=status();return [dict(name='Google voices (Google AI Studio)',ok=q['ready'],detail=q['state'],level='voice',fix=' '.join(x for x in(q['fix'],q['command']) if x))]
def credits(p,folder):
    """Credit only the recordings used in this cut, by what their cards say."""
    result=set()
    for line in bd.lines(p['board']):
        f=folder/'takes'/(scene.take_key(p,line)+'.json')
        if not f.is_file():result.add('recording provider unknown');continue
        c=read(f);made=c.get('made') or {};by=made.get('provider')
        if by=='Google':result.add(f'Google AI Studio ({made.get("engine")})')
        elif by=='import':result.add('an audio file imported by the maker of this film')
        elif by=='VoiceStudio':result.add(f'VoxCPM2 (Apache 2.0), spoken by VoiceStudio {made.get("provider_version","")}'.rstrip()+' (AGPL-3.0)')
        else:result.add(MADE.get(c['voice']['name'].split('_')[0],'Kokoro-82M (Apache 2.0)'))
    return sorted(result)
def check(v):
    if not isinstance(v,dict) or not isinstance(v.get('name'),str) or v['name'] not in everyone():raise Bad('Choose one of the voices.')
    if v['name'] not in available():raise Bad(' '.join(missing(v['name'])))
    def r(k,lo,hi):
        x=v.get(k,1)
        if type(x) not in(int,float) or x!=x:raise Bad('Speed and pitch must be numbers.')
        return round(min(hi,max(lo,float(x))),2)
    m=v.get('stamp') or google.MODEL
    if not isinstance(m,str) or m not in google.MODELS:raise Bad('Choose one of Google’s speech models.')
    return dict(name=v['name'],speed=r('speed',.7,1.35),pitch=r('pitch',.8,1.45),stamp=m)   # the model is part of the voice, so it is saved with the film and another one asks for new recordings
def choose():
    """The narrator for a new film: the choice in Settings, or the usual one. A retired one waits for the owner to choose, and nobody else takes over."""
    from . import brain
    n=brain.settings()['narrator']
    if n not in available():raise Blocked(*missing(n))
    return {'narrator':check(dict(name=n))}

# ---------------------------------------------------------------- how a line is spoken
# What the voice is told for each mood. It goes into the field for direction and is never part of the spoken words.
MOOD=dict(calm='calm and natural',happy='happy and light, a smile in the voice',excited='excited, bright, high energy',curious='curious and intrigued, leaning in',worried='worried and unsure, a little tight',afraid='frightened, hushed, holding the breath',sad='sad and gentle, low, slow',angry='angry, hard and clipped',smug='smug and amused, drawling a little',shocked='shocked, taken by surprise',determined='quiet and firm, every word meant',tired='tired and heavy, slow',funny='playful and dry, a hidden grin',disgusted='disgusted, recoiling',relieved='relieved, breathing out, warm')
TELL=('telling a story to one close friend, natural pace, ','warm natural conversational Tagalog, talking to one close friend, ')
def direction(v,moods):return TELL[filipino(v)]+', then '.join(MOOD[m] for m,_ in itertools.groupby(moods))
INNER=re.compile(r'(?:…|\.\.\.|—)\s*\S')
def breath(text,usual):
    """How long a silence inside a line may stay: an ellipsis or a dash is a pause on purpose."""
    return (1.3,1.1) if INNER.search(text.strip()) else usual
def level(x):
    e=np.abs(x);on=e>.02
    if not on.any():return x
    rms=float(np.sqrt((x[np.convolve(on,np.ones(480),'same')>0]**2).mean()));return np.tanh(x*(.115/max(rms,1e-4))*1.02)
def tighten(x,most=.34,keep=.24):
    """Shorten long breaths inside a line. Word timing is measured afterwards, so nothing drifts."""
    h=RATE//100;m=np.abs(x[:len(x)//h*h]).reshape(-1,h).max(1)<.012;out=[];i=a=0
    while i<len(m):
        if m[i]:
            j=i
            while j<len(m) and m[j]:j+=1
            if i and j<len(m) and (j-i)/100>most:
                cut=int(((j-i)/100-keep)*RATE);mid=(i+j)*h//2;out.append(x[a:mid-cut//2]);a=mid+cut-cut//2
            i=j
        else:i+=1
    out.append(x[a:]);return np.concatenate(out)
def soft(x):
    n=min(len(x)//2,RATE//200);x=np.array(x,float);x[:n]*=np.linspace(0,1,n);x[-n:]*=np.linspace(1,0,n);return np.clip(x,-.98,.98)
def passages(lines,most=44):
    """Neighbouring lines read in one breath, a few at a time, so the performance flows and memory stays low."""
    size=[len(l[1].split()) for l in lines];n=max(1,math.ceil(sum(size)/most));out=[[] for _ in range(n)];at=0
    for l,s in zip(lines,size):out[min(n-1,int((at+s/2)/sum(size)*n))].append(l);at+=s
    return [o for o in out if o]
def even(x):
    """Halfway to the usual level: quiet lines stay audible under music, and the performance keeps its shape."""
    r=float(np.sqrt((np.asarray(x)**2).mean()));return np.tanh(np.asarray(x,float)*(.105/max(r,1e-4))**.5)
def bend(x,v):
    """Speed and pitch chosen by the owner, applied to a finished reading."""
    if abs(v['speed']-1)<.01 and abs(v['pitch']-1)<.01:return x
    r=subprocess.run(command(['ffmpeg','-v','error','-f','f32le','-ar',RATE,'-ac','1','-i','-','-af',f'asetrate={int(RATE*v["pitch"])},aresample={RATE},atempo={v["speed"]/v["pitch"]:.4f}','-f','f32le','-']),input=np.asarray(x,'float32').tobytes(),capture_output=True,check=True,**host.flags());return np.frombuffer(r.stdout,'float32')
def split(x,times,counts):
    """Cut one reading into its lines, in the middle of the quietest stretch between them."""
    h=RATE//100;e=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1));e=np.convolve(e,np.ones(5)/5,'same');cuts=[0];w=0
    for c in counts[:-1]:
        w+=c;a,b=int(max(0,times[w-1]['end']-.12)*100),int((times[w]['start']+.12)*100);b=min(len(e),max(b,a+3));q=e[a:b];low=np.flatnonzero(q<=q.min()*1.6+1e-4);runs=np.split(low,np.flatnonzero(np.diff(low)>1)+1);r=max(runs,key=len);cuts.append(int((a+(r[0]+r[-1]+1)/2)*h))
    return [x[a:b] for a,b in zip(cuts,cuts[1:]+[len(x)])]
REST=.5
def rests(cut):
    """The silence the reader left after each line of a passage. The last line has none to measure and gets the usual one."""
    on=[np.flatnonzero(np.abs(y)>.012) for y in cut];gap=lambda a,b,y:(len(y)-a[-1]+b[0])/RATE if len(a) and len(b) else 0
    return [round(max(0,min(REST,gap(a,b,y)-.05)),2) for a,b,y in zip(on,on[1:],cut)]+[REST]
class Booth:
    """Asks Google for readings and keeps them. Whisper, which finds the words, loads once and is let go afterwards (16 GB machine)."""
    def __init__(self,folder,ctx=None):self.ctx,self.made=ctx,{};self.dir=folder/'takes';self.dir.mkdir(parents=True,exist_ok=True);self.e=None;self.pool=ThreadPoolExecutor(1)
    def __enter__(self):return self
    def __exit__(self,*a):self.pool.shutdown(wait=True,cancel_futures=True);self.e=None
    def good(self,k):
        w,m=self.dir/(k+'.wav'),self.dir/(k+'.json')
        try:return w.exists() and m.exists() and read(m)['hash']==digest(w)
        except Exception:return False
    def say(self,text,v,style,out,check=lambda:None):
        """One reading by exactly this voice and model, written as Google gave it. Returns its length in seconds."""
        import soundfile as sf
        if v['name'] not in available():raise Blocked(*missing(v['name']))
        name,t=available()[v['name']],time.time();out.write_bytes(google.say(text,style,name,v['stamp'],check,lambda x:self.ctx and self.ctx.note(x)))
        self.made=dict(provider='Google',engine=v['stamp'],voice=name,style=style,took=round(time.time()-t,1));return sf.info(str(out)).duration
    def record(self,lines,want,v,note=lambda i,n:None,check=lambda:None):
        """lines: [(key, text, mood)] in film order. Neighbouring lines are read in one go, so the feeling runs through them, and the reading is cut into its lines. Only those named in `want` are kept."""
        import audio
        if v['name'] not in available():raise Blocked(*missing(v['name']))
        if not google.ready():raise cloud.missing('google')
        ps=[q for q in passages(lines) if any(l[0] in want for l in q)];jobs=[]
        for i,q in enumerate(ps):
            note(i+1,len(ps));out=self.dir/f'.reading-{secrets.token_hex(4)}.wav';full=' '.join(t for _,t,_ in q);best=None
            for _ in range(2 if len(q)>1 else 1):   # lines that run into each other are read once more, and the better reading is kept
                try:sec=self.say(full,v,direction(v,[m for *_,m in q]),out,check);cut=split(level(self.heard(out)),self.hear(out,full,v,sec)[0],[len(t.split()) for _,t,_ in q])
                finally:host.drop(out)
                off=(glued(cut),jump(cut))
                if best is None or off<best[0]:best=(off,cut,self.made)
                if not off[0] and off[1]<=JUMP:break
            self.made=best[2]
            for (k,t,_),y,r in zip(q,best[1],rests(best[1])):
                if k in want:jobs.append(self.save(k,t,v,soft(even(tighten(audio.trim(bend(y,v),.012,.025),*breath(t,(.5,.42))))),r/v['speed']))
        for j in jobs:check();j.result()
    def heard(self,out):
        """A finished reading at the studio's rate, in one channel."""
        import audio
        from scipy.signal import resample_poly
        x,rate=audio.read_wav(out);x=x if x.ndim==1 else x.mean(1);g=math.gcd(rate,RATE);return (x if rate==RATE else resample_poly(x,RATE//g,rate//g)).astype('float32')
    def save(self,k,text,v,x,tail=0):
        """`tail` is the reader's own silence after the line, in seconds. The pause of the storyboard begins inside it."""
        import audio
        y=audio.upsample(np.asarray(np.concatenate([x,np.zeros(int(tail*RATE))]),'float32'));w=self.dir/(k+'.wav');tmp=self.dir/f'.{k}.part.wav';audio.write_wav(tmp,y,48000);host.replace(tmp,w)
        return self.pool.submit(self.listen,k,text,v,len(y)/48000,self.made,tail)
    def hear(self,w,text,v,sec):
        """When each written word is spoken, and how much of the text was understood."""
        import audio
        self.e=self.e or audio.Ears();words,ratio=(self.e.align(audio.decode(w),text),None) if filipino(v) else audio.word_times(dict(text=text),self.e.words(w,prompt=text))   # the listener knows only English, so Filipino words are fitted to the sound instead of recognised
        if ratio is not None and ratio<.95:   # given the text as a hint, Whisper sometimes takes the first sentence for heard already and leaves it out, which shifts every cut after it
            again=audio.word_times(dict(text=text),self.e.words(w));words,ratio=max((words,ratio),again,key=lambda r:r[1])
        last=0
        for q in words:q['start']=round(max(last,min(q['start'],sec-.03)),3);q['end']=round(max(q['start']+.03,min(q['end'],sec)),3);last=q['start']
        return words,ratio
    def listen(self,k,text,v,sec,made={},tail=0):
        w=self.dir/(k+'.wav');words,ratio=self.hear(w,text,v,sec-tail)
        m=dict(text=text,voice=v,seconds=round(sec,3),words=words,match=None if ratio is None else round(ratio,3),hash=digest(w),made=made,**({'tail':round(tail,2)} if tail else {}));atomic(self.dir/(k+'.json'),m);return m
def inputs(p):return ([[l['who'],l['text'],l['mood']] for l in bd.lines(p['board'])],p.get('voices'),*([scene.chosen(p)] if scene.chosen(p) else []))
def run(p,ctx):
    """Record every line that has no take yet. Old takes stay on disk."""
    from . import studio
    todo,chosen={},{}
    for l in bd.lines(p['board']):
        r=scene.reading(p,l)
        if r:chosen[r['t']]=r
        else:todo[scene.take_key(p,l)]=(l['text'],scene.voice_of(p,l['who']),l['mood'])
    made=0
    with animator.heavy(ctx),Booth(ctx.folder,ctx) as b:
        new=[k for k in todo if not b.good(k)]
        # Validate the entire request before any model can start, including stale casts on retries.
        for v in [*(todo[k][1] for k in new),*(r['voice'] for r in chosen.values() if r['t']!=r['use']['t'])]:
            if v['name'] not in available():raise Blocked(*missing(v['name']))
        for v in {keyof(todo[k][1]):todo[k][1] for k in new}.values():
            mine={k for k in new if todo[k][1]==v};ctx.note(f'{label(v)} is getting ready',made/len(new),True);b.record([(k,t,m) for k,(t,w,m) in todo.items() if w==v],mine,v,lambda i,n:ctx.note(f'Recording {label(v)}, {i} of {n}',(made+len(mine)*i/n)/len(new),True),ctx.check);made+=len(mine)
        fresh=studio.film(p,b,ctx,list(chosen.values()))
    parts=[(k,t) for r in chosen.values() for k,t,_ in r['rows']];keys={**{k:q[0] for k,q in todo.items()},**dict(parts)}
    heard={k:read(ctx.folder/'takes'/(k+'.json'))['match'] for k in keys};weak=[keys[k] for k,m in heard.items() if m is not None and m<.6]   # 0 means nothing was understood; None means nobody listened (Filipino)
    return dict(takes=dict(lines=len(keys),recorded=made,reused=len(todo)-made,unclear=weak,**({'chosen':len(parts)} if parts else {}))),f'{made} new takes, {len(todo)-made} reused.'+(f' {len(parts)} lines from takes you chose'+(f', {fresh} passage{"s" if fresh!=1 else ""} read again for new words' if fresh else '')+'.' if parts else '')+' Words aligned.'+(f' Listen to these lines, their words were not recognised: {"; ".join(weak)}' if weak else '')
def tones(x):
    """The melody of a reading, in semitones."""
    f=[]
    for i in range(0,len(x)-1200,600):
        w=x[i:i+1200]*np.hanning(1200)
        if np.sqrt((w**2).mean())<.02:continue
        c=np.correlate(w,w,'full')[1199:];lo,hi=RATE//380,RATE//70;k=lo+int(np.argmax(c[lo:hi]))
        if c[k]>.35*c[0]:f.append(12*np.log2(RATE/k))
    return f
def pitch_track(x):
    """Rough melody range in semitones, used to compare how lively two readings are."""
    f=tones(x);return float(np.std(f)) if len(f)>4 else 0.0
JUMP=6   # half an octave
def glued(cut):
    """How many lines have no silence before the next one, so that the cut goes through a sound."""
    return sum(bool(np.abs(np.concatenate([a[-RATE//100:],b[:RATE//100]])).max()>.03) for a,b in zip(cut,cut[1:]))
def jump(cut):
    """How far, in semitones, the line that strays most lies from the middle of its passage."""
    m=[float(np.median(f)) for f in map(tones,cut) if len(f)>4];return max((abs(q-float(np.median(m))) for q in m),default=0.0)
def audition(p,ctx,who,text,mood,names,base=None):
    """The same line in several installed voices, so that the owner can compare and choose."""
    import audio
    rows=[];base=base or {}
    with animator.heavy(ctx),Booth(ctx.folder,ctx) as b:
        for i,n in enumerate(names):
            ctx.note(f'Auditioning voice {i+1} of {len(names)}',i/len(names),True);v=check(dict(speed=base.get('speed',1),pitch=base.get('pitch',1),name=n));l=dict(who=who,text=text,mood=mood);k=scene.take_key(dict(voices={who:v}),l)
            if not b.good(k):b.record([(k,text,mood)],{k},v,check=ctx.check)
            m=read(b.dir/(k+'.json'));x,_=audio.read_wav(b.dir/(k+'.wav'));x=x if x.ndim==1 else x.mean(1);rows.append(dict(voice=v,label=everyone()[n],take=k,clear=m['match'],pace=round(len(text.split())/m['seconds'],2),melody=round(pitch_track(x[::2]),2)))
    return rows
def preview(name,text,style='',model=google.MODEL):
    """One short line in one voice, to listen to before choosing it. It belongs to no film. The same request is never sent twice."""
    v=check(dict(name=name,stamp=model));text,style=(' '.join(str(x or '').split()) for x in(text,style))
    if not re.search(r'\w',text) or len(text)>200:raise Bad('Write a line of up to 200 characters.')
    if len(style)>160:raise Bad('A direction can have up to 160 characters.')
    d=DATA/'voices';d.mkdir(parents=True,exist_ok=True);k=keyof(['preview1',v,text,style])[:24];f=d/(k+'.wav')
    if not f.exists():tmp=d/f'.{k}.part';tmp.write_bytes(google.say(text,style or TELL[filipino(v)].strip(', '),available()[name],v['stamp']));host.replace(tmp,f)
    for x in sorted(d.glob('*.wav'),key=lambda x:x.stat().st_mtime)[:-40]:host.drop(x)
    return dict(url=f'/media/voices/{k}.wav',label=label(v))
