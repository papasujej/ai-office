"""Voice & Sound Producer. Auditions local voices, records every line, aligns its words and mixes the sound."""
import math,sys
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
import numpy as np
from .core import *
from . import scene,sounds
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
AGENT='Voice & Sound Producer'
# Designed narrators: each is a short reference reading in studio/voices that team/reader.py copies the voice from
NARRATORS=dict(nd_alistair='documentary',nd_walter='warm',nd_jonah='wry',nd_clara='bedtime')
SAMPLE='This porch light would not stop blinking. He climbed up and pried off the cover with a screwdriver. Sparks popped, and Bolt jumped back! He flipped the switch once more, and waited. A firefly drifted close, blinking its tail. The porch kept blinking, right on cue.'
POSSIBLE=host.MAC   # their model runs on Apple's MLX, which exists only for Apple silicon
QWEN,READER=ROOT/'models/qwen-tts',host.venv_python(ROOT/'.venv-narrator')
def installed():return POSSIBLE and READER.exists() and (QWEN/'base/model.safetensors').exists() and all((ROOT/'voices'/(n+'.wav')).exists() for n in NARRATORS.values())
VOICES=dict(nd_alistair='Alistair · British documentary narrator',nd_walter='Walter · warm American storyteller',nd_jonah='Jonah · dry-witted American',nd_clara='Clara · gentle American storyteller',am_michael='Michael · even, dry American',am_puck='Puck · bright, quick American',am_fenrir='Fenrir · big, confident American',am_adam='Adam · low, plain American',am_onyx='Onyx · deep, slow American',am_eric='Eric · light American',am_liam='Liam · young American',am_echo='Echo · soft American',
 bm_george='George · dry British',bm_fable='Fable · storybook British',bm_lewis='Lewis · gravelly British',bm_daniel='Daniel · clear British',
 af_heart='Heart · warm, natural American',af_bella='Bella · lively American',af_nicole='Nicole · hushed American',af_sarah='Sarah · calm American',af_sky='Sky · airy American',af_nova='Nova · crisp American',af_kore='Kore · firm American',bf_emma='Emma · clear British',bf_isabella='Isabella · smooth British',bf_alice='Alice · bright British',bf_lily='Lily · gentle British')
# pace, loudness, how the line ends, how much of a natural pause is kept
DELIVERY=dict(curious=(.97,.95,'…',.34),warm=(.9,.95,'.',.36),hushed=(.86,.72,'…',.5),tense=(.9,.86,'…',.5),startled=(1.14,1.22,'!',.2),excited=(1.09,1.15,'!',.24),proud=(.94,1.06,'!',.32),playful=(1.03,1.02,'!',.28),sad=(.84,.82,'…',.46))
CAST_KINDS=dict(man=['am_michael','am_adam','bm_lewis'],woman=['af_heart','bf_emma','af_sarah'],boy=['am_puck','am_liam','am_eric'],girl=['af_bella','af_sky','bf_lily'],elder=['bm_lewis','bf_isabella','am_onyx'],small=['am_puck','af_sky','am_eric'],gruff=['am_onyx','bm_lewis','am_fenrir'])
def __getattr__(name):
    """KINDS is worked out when asked: without the designed narrators, four clear Kokoro voices audition for the part instead."""
    if name=='KINDS':return dict(narrator=['nd_alistair'] if installed() else ['bm_george','am_michael','af_heart','bm_fable'],**CAST_KINDS)
    raise AttributeError(name)
def available():
    """The voices that can speak on this computer now. VOICES also names the ones an older film may have used."""
    ok=installed();return {k:v for k,v in VOICES.items() if ok or k not in NARRATORS}
RATE=24000
def missing(name):return f'{VOICES[name].split(" ·")[0]} is not installed on {host.HERE}.',(f'Run “{host.SETUP}” again and say yes to the narrator, or choose another voice under Cast.' if POSSIBLE else 'The designed narrators need a Mac with Apple silicon. Choose another voice under Cast.')
def check(v):
    if not isinstance(v,dict) or v.get('name') not in VOICES:raise Bad('Choose one of the installed voices.')
    if v['name'] not in available():raise Bad(' '.join(missing(v['name'])))
    r=lambda k,lo,hi,d:round(min(hi,max(lo,float(v.get(k) or d))),2)
    return dict(name=v['name'],speed=r('speed',.7,1.35,1),pitch=r('pitch',.8,1.45,1),fx='robot' if v.get('fx')=='robot' else '')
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
def speak(engine,text,v,feel=None):
    """The voice as performed: speed and pitch are independent, robot colour goes on last."""
    import textkit
    from scipy.signal import resample_poly
    pace,loud,end,keep=DELIVERY.get(feel,(1,1,None,.24));said=textkit.to_speech(text)[0]
    if end:   # the written words never change, only how they are read
        if not said.rstrip().endswith('?'):said=said.rstrip().rstrip('.!…')+end
        if keep>=.45:said=said.replace(', ','… ')
    x=engine.say(said,v['name'],max(.5,min(2,v['speed']*pace/v['pitch'])))
    if abs(v['pitch']-1)>.01:f=Fraction(v['pitch']).limit_denominator(40);x=resample_poly(x,f.denominator,f.numerator).astype('float32')
    x=tighten(x,max(.34,keep+.1),keep)
    if v['fx']=='robot':x=sounds.robot(np.asarray(x,float),RATE)
    return soft(level(np.array(x,float))*loud)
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
    def record(self,k,text,v,feel=None):
        import audio
        if v['name'] in NARRATORS:self.narrate([(k,text,feel)],{k},v);f=self.pool.submit(lambda:read(self.dir/(k+'.json')));return f
        self.v=self.v or audio.Voice();return self.save(k,text,v,speak(self.v,text,v,feel))
    def narrate(self,lines,want,v,note=None,check=lambda:None):
        """A designed narrator reads whole passages twice. The clearer, livelier reading in the right voice is cut into lines."""
        import audio,textkit
        if not installed():why,fix=missing(v['name']);raise Blocked(why,fix+' Then press Retry.')
        ps=[q for q in passages(lines) if any(l[0] in want for l in q)];reads=[]
        def said(t,feel):s=textkit.to_speech(t)[0].rstrip();return s.rstrip('.')+'!' if feel in('startled','excited') and s.endswith('.') else s
        for i,q in enumerate(ps):reads+=[dict(text=' '.join(said(t,f) for _,t,f in q),out=str(self.dir/f'.read-{i}-{s}.wav'),seed=s) for s in(7,21)]
        job=dict(model=str(QWEN/'base'),ref=str(ROOT/'voices'/(NARRATORS[v['name']]+'.wav')),ref_text=SAMPLE,reads=reads);err=(self.dir/'.reader.log').open('w+',encoding='utf-8',errors='replace');pr=subprocess.Popen([str(READER),'-I',str(ROOT/'team/reader.py')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,text=True,encoding='utf-8',**host.flags());best={};jobs=[]
        try:
            pr.stdin.write(json.dumps(job));pr.stdin.close();self.e=self.e or audio.Ears()
            for row in pr.stdout:
                check();d=json.loads(row);i=next(j for j,r in enumerate(reads) if r['out']==d['out']);n=i//2
                if note:note(i+1,len(reads))
                x,_=audio.read_wav(Path(d['out']));x=x if x.ndim==1 else x.mean(1);full=' '.join(t for _,t,_ in ps[n]);times,match=audio.word_times(dict(text=full),self.e.words(Path(d['out']),prompt=full));score=match*20+d['same']*60+min(pitch_track(x),4)*.25
                if n not in best or score>best[n][0]:best[n]=(score,x,times,d)
                if i%2:
                    _,x,times,d=best[n];self.last=d;x=level(np.array(x,float))
                    for (k,t,f),y in zip(ps[n],split(x,times,[len(t.split()) for _,t,_ in ps[n]])):
                        if k in want:y=tighten(audio.trim(bend(y,v)),.5,.4);y=sounds.robot(np.asarray(y,float),RATE) if v['fx']=='robot' else y;jobs.append(self.save(k,t,v,soft(even(y)*DELIVERY.get(f,(1,1))[1]**.35)))
            if pr.wait() or len(best)<len(ps):err.seek(0);raise RuntimeError('The narrator stopped: '+(err.read().strip().splitlines() or ['no reason given'])[-1][:200])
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
def inputs(p):return [[l['who'],l['text']]+([l['feel']] if l.get('feel') else []) for s in p['board']['shots'] for l in s['lines']],p.get('voices')
def run(p,ctx):
    """Record every line that has no take yet. Old takes stay on disk."""
    todo={};folder=ctx.folder
    for s in p['board']['shots']:
        for l in s['lines']:todo[scene.take_key(p,l)]=(l['text'],scene.voice_of(p,l['who']),l.get('feel'))
    out={};made=0
    with Booth(folder) as b:
        new=[k for k in todo if not b.good(k)];jobs=[]
        for v in {todo[k][1]['name']:todo[k][1] for k in new if todo[k][1]['name'] in NARRATORS}.values():
            who=[k for k in todo if todo[k][1]['name']==v['name'] and todo[k][1]==v];mine={k for k in new if k in who};ctx.note('The narrator is getting ready',0,True);b.narrate([(k,todo[k][0],todo[k][2]) for k in who],mine,v,lambda i,n:ctx.note(f'Recording the narration, reading {i} of {n}',i/n,True),ctx.check);made+=len(mine);new=[k for k in new if k not in mine]
        for i,k in enumerate(new):ctx.note(f'Recording line {i+1} of {len(new)}',i/max(1,len(new)));jobs.append(b.record(k,*todo[k]));made+=1
        for j in jobs:ctx.check();j.result()
    weak=[todo[k][0] for k in todo if read(folder/'takes'/(k+'.json'))['match']<.6]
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
def audition(p,ctx,who,text,names,base=None):
    """The same line in several installed voices, scored on clarity, pace and melody. The owner can overrule it."""
    import audio
    rows=[];base=base or {}
    with Booth(ctx.folder) as b:
        for i,n in enumerate(names):
            ctx.note(f'Auditioning voice {i+1} of {len(names)}',i/len(names),True);v=check(dict(base,name=n));k=scene.take_key(dict(voices={who:v}),dict(who=who,text=text))
            m=read(b.dir/(k+'.json')) if b.good(k) else b.record(k,text,v).result();x,_=audio.read_wav(b.dir/(k+'.wav'));x=x if x.ndim==1 else x.mean(1);wps=len(text.split())/m['seconds'];live=pitch_track(x[::2])
            rows.append(dict(voice=v,label=VOICES[n],take=k,clear=m['match'],pace=round(wps,2),melody=round(live,2),score=round(m['match']*3-abs(wps-2.8)*.6+min(live,6)*.25,3)))
    return sorted(rows,key=lambda r:-r['score'])
