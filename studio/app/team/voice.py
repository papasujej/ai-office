"""Voice Producer. Records every line with a local voice and aligns its words. Each line's mood and its pauses reach the voice. A chosen voice is never swapped for another."""
import math,sys
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
import numpy as np
from .core import *
from . import animator,scene
from . import board as bd
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
AGENT='Voice Producer'
RATE=24000
# ---------------------------------------------------------------- who can speak
# Designed narrators: each is a short reference reading in voices/ that team/reader.py copies the voice from
NARRATORS=dict(nd_alistair='documentary',nd_walter='warm',nd_jonah='wry',nd_clara='bedtime')
SAMPLE='This porch light would not stop blinking. He climbed up and pried off the cover with a screwdriver. Sparks popped, and Bolt jumped back! He flipped the switch once more, and waited. A firefly drifted close, blinking its tail. The porch kept blinking, right on cue.'
QWEN,READER=MODELS/'qwen-tts',host.venv_python(environment('.venv-narrator'))
VOX,VOX_WORKER,VOX_VOICES=MODELS/'voxcpm2',ROOT/'team/voxcpm.py',ROOT/'voices/voxcpm'   # second narrator engine: used as soon as the weights, the worker and at least one designed voice are here
WHO=dict(pip='bright, playful young American',theo='quick, funny American',maeve='mischievous Irish storyteller',otis='spry American grandfather',robin='curious, a little nervous')
def _qwen():return host.MAC and READER.exists() and (QWEN/'base/model.safetensors').exists() and all((ROOT/'voices'/(n+'.wav')).exists() for n in NARRATORS.values())
def _kokoro():return (MODELS/'kokoro/kokoro-v1.0.onnx').exists() and (MODELS/'kokoro/voices-v1.0.bin').exists()
def _vox():return host.MAC and READER.exists() and VOX_WORKER.exists() and (VOX/'model.safetensors').exists()
def vox_voices():
    """Voices designed from a written description. The card beside the recording is made by the worker."""
    out={}
    for w in sorted(VOX_VOICES.glob('*.wav')) if VOX_VOICES.is_dir() else []:
        if w.with_suffix('.json').exists():out['vx_'+re.sub(r'\W','_',w.stem)]=w
    return out
NAMES=dict(nd_alistair='Alistair · British documentary narrator',nd_walter='Walter · warm American storyteller',nd_jonah='Jonah · dry-witted American',nd_clara='Clara · gentle American storyteller',
 am_michael='Michael · even, dry American',am_puck='Puck · bright, quick American',am_fenrir='Fenrir · big, confident American',am_adam='Adam · low, plain American',am_onyx='Onyx · deep, slow American',am_eric='Eric · light American',am_liam='Liam · young American',am_echo='Echo · soft American',
 bm_george='George · dry British',bm_fable='Fable · storybook British',bm_lewis='Lewis · gravelly British',bm_daniel='Daniel · clear British',
 af_heart='Heart · warm, natural American',af_bella='Bella · lively American',af_nicole='Nicole · hushed American',af_sarah='Sarah · calm American',af_sky='Sky · airy American',af_nova='Nova · crisp American',af_kore='Kore · firm American',bf_emma='Emma · clear British',bf_isabella='Isabella · smooth British',bf_alice='Alice · bright British',bf_lily='Lily · gentle British')
ENGINES={'nd':dict(name='Narrator voice (Qwen3-TTS)',ok=_qwen,folder=QWEN,level='voice',credit='Qwen3-TTS 1.7B (Apache 2.0)'),'vx':dict(name='Narrator voice (VoxCPM2)',ok=lambda:_vox() and bool(vox_voices()),folder=VOX,level='voice',credit='VoxCPM2 (Apache 2.0)'),'k':dict(name='Character voices (Kokoro)',ok=_kokoro,folder=MODELS/'kokoro',level='voice',credit='Kokoro-82M (Apache 2.0)')}
def engine_of(name):return ENGINES.get(str(name).split('_')[0]) or ENGINES['k']
def everyone():return {**NAMES,**{k:w.stem.title()+' · '+WHO.get(w.stem,'designed narrator') for k,w in vox_voices().items()}}
def label(v):n=v['name'] if isinstance(v,dict) else v;return everyone().get(n,n).split(' ·')[0]
SMALL=('af_heart','am_michael','am_puck','af_bella','bm_george','bf_emma')
def small():
    """May the smaller voices tell stories here? Only where the natural ones cannot run (Windows), or where the person said no to their download in the setup."""
    return not host.MAC or (ROOT/'.small-voices').exists()
def usual():
    """The narrator until somebody chooses one: Pip, whom the owner chose on 24 December 2026."""
    return SMALL[0] if small() else 'vx_pip'
def narrators():
    """The voices offered for telling a story: Alistair and the designed ones. The others may only play a character, except where they are all there is."""
    return list(SMALL) if small() else [*(['nd_alistair'] if (ROOT/'voices/documentary.wav').exists() else []),*vox_voices()]
def available():
    """The voices that can speak on this computer now."""
    ok={k:e['ok']() for k,e in ENGINES.items()};return {k:v for k,v in everyone().items() if ok.get(k.split('_')[0],ok['k'])}
def engines():return [dict(name=e['name'],ok=e['ok'](),detail=str(e['folder']),level=e['level'],fix='Optional. Films that use this voice wait until it is here. No other voice takes its place.') for k,e in ENGINES.items() if k!='nd' or (ROOT/'voices/documentary.wav').exists()]
def missing(name):return f'The voice {label(name)} is not installed on {host.HERE}.','Choose another voice under Voices, or put its model back. No other voice is used in its place.'
def check(v):
    if not isinstance(v,dict) or v.get('name') not in everyone():raise Bad('Choose one of the installed voices.')
    if v['name'] not in available():raise Bad(' '.join(missing(v['name'])))
    def r(k,lo,hi):
        x=v.get(k,1)
        if type(x) not in(int,float) or x!=x:raise Bad('Speed and pitch must be numbers.')
        return round(min(hi,max(lo,float(x))),2)
    out=dict(name=v['name'],speed=r('speed',.7,1.35),pitch=r('pitch',.8,1.45));w=vox_voices().get(v['name']);return dict(out,stamp=digest(w)[:16]) if w else out
def paced(v,words):
    """The speed that tells a story of this length in just under a minute. Set once, when the scenes are planned, so a later change of one line does not touch the other lines."""
    rate=3.7 if v['name'].startswith('vx_') else 2.9;return dict(v,speed=round(min(1.15,max(1,words/rate/55)),2))
def choose():
    """The narrator for a new film: the choice in Settings, or the usual one. If it cannot speak here the film waits, and nobody else takes over."""
    from . import brain
    n=brain.settings()['narrator']
    if n not in available():raise Blocked(*missing(n))
    return {'narrator':check(dict(name=n))}

# ---------------------------------------------------------------- how a line is spoken
# mood: pace, loudness, last sign, and the direction for an engine that can be directed in words
MOOD=dict(calm=(1,1,'','calm and natural, easy pace'),happy=(1.04,1.06,'!','happy and light, a smile in the voice'),excited=(1.08,1.15,'!','excited, bright, high energy, big swings in pitch'),curious=(.98,.97,'','curious and intrigued, leaning in, pitch rising'),worried=(.97,.92,'','worried and unsure, a little tight'),afraid=(.93,.84,'…','frightened, hushed, holding the breath'),sad=(.9,.84,'…','sad and gentle, low, slow'),angry=(1.05,1.16,'!','angry, hard and clipped'),smug=(.97,1.02,'','smug and amused, drawling a little'),
 shocked=(1.08,1.2,'!','shocked, a sudden jump in pitch'),determined=(1,1.1,'','firm and determined, strong and clear'),tired=(.9,.86,'…','tired and heavy, slow'),funny=(1.04,1.04,'','playful and dry, a hidden grin'),disgusted=(.97,1,'','disgusted, recoiling'),relieved=(.95,.94,'','relieved, breathing out, warm'))
# A Short is told at about 3.7 words a second. The second engine reads slower than that unless it is asked, and still needs a small push that keeps its pitch.
BRISK,TEMPO='speaking fast, quick and punchy, no pauses, ',1.1
INNER=re.compile(r'(?:…|\.\.\.|—)\s*\S')
def breath(text,usual):
    """How long a silence inside a line may stay: an ellipsis or a dash is a pause on purpose."""
    return (1.3,1.1) if INNER.search(text.strip()) else usual
def ending(said,sign):
    said=said.rstrip();return said[:-1].rstrip('.')+sign if sign and said[-1:] in('.','…','!') else said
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
def speak(engine,text,v,mood):
    """One line by a character voice. Speed and pitch are independent."""
    import textkit
    from scipy.signal import resample_poly
    pace,loud,sign,_=MOOD[mood];said=ending(textkit.to_speech(text)[0],sign);x=engine.say(said,v['name'],max(.5,min(2,v['speed']*pace/v['pitch'])))
    if abs(v['pitch']-1)>.01:f=Fraction(v['pitch']).limit_denominator(40);x=resample_poly(x,f.denominator,f.numerator).astype('float32')
    return soft(level(np.array(tighten(x,*breath(text,(.34,.24))),float))*loud)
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
class Booth:
    """Loads the models once per session and lets them go afterwards (16 GB machine)."""
    def __init__(self,folder):self.dir=folder/'takes';self.dir.mkdir(parents=True,exist_ok=True);self.v=self.e=None;self.pool=ThreadPoolExecutor(1)
    def __enter__(self):return self
    def __exit__(self,*a):self.pool.shutdown(wait=True,cancel_futures=True);self.v=self.e=None
    def good(self,k):
        w,m=self.dir/(k+'.wav'),self.dir/(k+'.json')
        try:return w.exists() and m.exists() and read(m)['hash']==digest(w)
        except Exception:return False
    def record(self,lines,want,v,note=lambda i,n:None,check=lambda:None):
        """lines: [(key, text, mood)] in film order. Those named in `want` are recorded with exactly this voice, or the work stops."""
        e=engine_of(v['name'])
        if v['name'] not in available():raise Blocked(*missing(v['name']))
        if e is ENGINES['nd']:return self.narrate(lines,want,v,note,check)
        if e is ENGINES['vx']:return self.direct([l for l in lines if l[0] in want],v,note,check)
        import audio
        self.v=self.v or audio.Voice();jobs=[];todo=[l for l in lines if l[0] in want]
        for i,(k,t,m) in enumerate(todo):check();note(i+1,len(todo));jobs.append(self.save(k,t,v,speak(self.v,t,v,m)))
        for j in jobs:check();j.result()
    def direct(self,lines,v,note,check):
        """The second engine reads line by line, and each line's mood is its direction."""
        import audio
        ref=vox_voices()[v['name']];err=(self.dir/'.vox.log').open('w+',encoding='utf-8',errors='replace');pr=subprocess.Popen([str(READER),'-I',str(VOX_WORKER)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,text=True,encoding='utf-8',**host.flags());jobs=[]
        def ask(**q):
            check();pr.stdin.write(json.dumps(q)+'\n');pr.stdin.flush();row=pr.stdout.readline()
            try:r=json.loads(row)
            except ValueError:err.seek(0);raise Blocked('The narrator VoxCPM2 stopped: '+(err.read().strip().splitlines() or ['no reason given'])[-1][:200],'Press Retry. No other voice is used in its place.')
            if not r.get('ok'):raise Blocked(f'The narrator VoxCPM2 could not do this: {str(r.get("error"))[:240]}','Press Retry, or choose another voice. No other voice is used in its place.')
            return r
        try:
            ask(do='load',model=str(VOX))
            for i,(k,t,m) in enumerate(lines):
                note(i+1,len(lines));out=self.dir/f'.vox-{k}.wav'
                try:
                    ask(do='say',text=t,reference=str(ref),style=BRISK+MOOD[m][3],seed=7,out=str(out));x,rate=audio.read_wav(out);x=x if x.ndim==1 else x.mean(1)
                    if rate!=RATE:
                        from scipy.signal import resample_poly
                        g=math.gcd(rate,RATE);x=resample_poly(x,RATE//g,rate//g)
                    jobs.append(self.save(k,t,v,soft(level(np.array(tighten(audio.trim(bend(x.astype('float32'),dict(v,speed=v['speed']*TEMPO)),.012,.025),*breath(t,(.3,.2))),float))*MOOD[m][1]**.5)))
                finally:host.drop(out);host.drop(out.with_suffix('.json'))
            pr.stdin.write('{"do":"quit"}\n');pr.stdin.close();pr.wait(30)
            for j in jobs:check();j.result()
        finally:
            if pr.poll() is None:pr.kill();pr.wait()
            err.close();host.drop(self.dir/'.vox.log')
    def narrate(self,lines,want,v,note,check):
        """A designed narrator reads whole passages twice. The clearer, livelier reading in the right voice is cut into lines."""
        import audio,textkit
        ps=[q for q in passages(lines) if any(l[0] in want for l in q)];reads=[]
        def said(t,feel):return ending(textkit.to_speech(t)[0],MOOD[feel][2])
        for i,q in enumerate(ps):reads+=[dict(text=' '.join(said(t,f) for _,t,f in q),out=str(self.dir/f'.read-{i}-{s}.wav'),seed=s) for s in(7,21)]
        job=dict(model=str(QWEN/'base'),ref=str(ROOT/'voices'/(NARRATORS[v['name']]+'.wav')),ref_text=SAMPLE,reads=reads);err=(self.dir/'.reader.log').open('w+',encoding='utf-8',errors='replace');pr=subprocess.Popen([str(READER),'-I',str(ROOT/'team/reader.py')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,text=True,encoding='utf-8',**host.flags());best={};jobs=[]
        try:
            pr.stdin.write(json.dumps(job));pr.stdin.close();self.e=self.e or audio.Ears()
            for row in pr.stdout:
                check();d=json.loads(row);i=next(j for j,r in enumerate(reads) if r['out']==d['out']);n=i//2
                note(i+1,len(reads))
                x,_=audio.read_wav(Path(d['out']));x=x if x.ndim==1 else x.mean(1);full=' '.join(t for _,t,_ in ps[n]);times,match=audio.word_times(dict(text=full),self.e.words(Path(d['out']),prompt=full));score=match*20+d['same']*60+min(pitch_track(x),4)*.25
                if n not in best or score>best[n][0]:best[n]=(score,x,times,d)
                if i%2:
                    _,x,times,d=best[n];self.last=d;x=level(np.array(x,float))
                    for (k,t,f),y in zip(ps[n],split(x,times,[len(t.split()) for _,t,_ in ps[n]])):
                        if k in want:y=tighten(audio.trim(bend(y,dict(v,speed=v['speed']*MOOD[f][0]))),*breath(t,(.5,.4)));jobs.append(self.save(k,t,v,soft(even(y)*MOOD[f][1]**.7)))
            if pr.wait() or len(best)<len(ps):err.seek(0);raise Blocked('The narrator stopped: '+(err.read().strip().splitlines() or ['no reason given'])[-1][:200],'Press Retry. No other voice is used in its place.')
            for j in jobs:check();j.result()
        finally:
            if pr.poll() is None:pr.kill();pr.wait()
            err.close();host.drop(self.dir/'.reader.log')
            for r in reads:host.drop(r['out'])
    def save(self,k,text,v,x):
        import audio
        y=audio.upsample(np.asarray(x,'float32'));w=self.dir/(k+'.wav');tmp=self.dir/f'.{k}.part.wav';audio.write_wav(tmp,y,48000);host.replace(tmp,w)
        return self.pool.submit(self.listen,k,text,v,len(y)/48000)
    def listen(self,k,text,v,sec):
        import audio
        self.e=self.e or audio.Ears();w=self.dir/(k+'.wav');words,ratio=audio.word_times(dict(text=text),self.e.words(w,prompt=text))
        last=0
        for q in words:q['start']=round(max(last,min(q['start'],sec-.03)),3);q['end']=round(max(q['start']+.03,min(q['end'],sec)),3);last=q['start']
        m=dict(text=text,voice=v,seconds=round(sec,3),words=words,match=round(ratio,3),hash=digest(w));atomic(self.dir/(k+'.json'),m);return m
def inputs(p):return [[l['who'],l['text'],l['mood']] for l in bd.lines(p['board'])],p.get('voices')
def run(p,ctx):
    """Record every line that has no take yet. Old takes stay on disk."""
    todo={}
    for l in bd.lines(p['board']):todo[scene.take_key(p,l)]=(l['text'],scene.voice_of(p,l['who']),l['mood'])
    made=0
    with animator.heavy(ctx),Booth(ctx.folder) as b:
        new=[k for k in todo if not b.good(k)]
        for v in {keyof(todo[k][1]):todo[k][1] for k in new}.values():
            mine={k for k in new if todo[k][1]==v};ctx.note(f'{label(v)} is getting ready',made/len(new),True);b.record([(k,t,m) for k,(t,w,m) in todo.items() if w==v],mine,v,lambda i,n:ctx.note(f'Recording {label(v)}, {i} of {n}',(made+len(mine)*i/n)/len(new),True),ctx.check);made+=len(mine)
    weak=[todo[k][0] for k in todo if read(ctx.folder/'takes'/(k+'.json'))['match']<.6]
    return dict(takes=dict(lines=len(todo),recorded=made,reused=len(todo)-made,unclear=weak)),f'{made} new takes, {len(todo)-made} reused. Words aligned.'
def pitch_track(x):
    """Rough melody range in semitones, used to compare how lively two readings are."""
    f=[]
    for i in range(0,len(x)-1200,600):
        w=x[i:i+1200]*np.hanning(1200)
        if np.sqrt((w**2).mean())<.02:continue
        c=np.correlate(w,w,'full')[1199:];lo,hi=RATE//380,RATE//70;k=lo+int(np.argmax(c[lo:hi]))
        if c[k]>.35*c[0]:f.append(12*np.log2(RATE/k))
    return float(np.std(f)) if len(f)>4 else 0.0
def audition(p,ctx,who,text,mood,names,base=None):
    """The same line in several installed voices, so that the owner can compare and choose."""
    import audio
    rows=[];base=base or {}
    with animator.heavy(ctx),Booth(ctx.folder) as b:
        for i,n in enumerate(names):
            ctx.note(f'Auditioning voice {i+1} of {len(names)}',i/len(names),True);v=check(dict(speed=base.get('speed',1),pitch=base.get('pitch',1),name=n));l=dict(who=who,text=text,mood=mood);k=scene.take_key(dict(voices={who:v}),l)
            if not b.good(k):b.record([(k,text,mood)],{k},v,check=ctx.check)
            m=read(b.dir/(k+'.json'));x,_=audio.read_wav(b.dir/(k+'.wav'));x=x if x.ndim==1 else x.mean(1);rows.append(dict(voice=v,label=everyone()[n],take=k,clear=m['match'],pace=round(len(text.split())/m['seconds'],2),melody=round(pitch_track(x[::2]),2)))
    return rows
