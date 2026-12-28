"""Sound design: real recordings first, a narrator-first mix, music and stand-ins synthesised here."""
import functools,hashlib,math,subprocess
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
R=48000
def N(sec):return max(1,int(sec*R))
def tt(sec):return np.arange(N(sec))/R
def rnd(seed):return np.random.default_rng(int(hashlib.sha1(str(seed).encode()).hexdigest()[:8],16))
def noise(sec,seed=0):return rnd(seed).standard_normal(N(sec))
def band(x,lo=None,hi=None,order=2):
    if lo and hi:s=butter(order,[lo,min(hi,R*.45)],'bandpass',fs=R,output='sos')
    elif lo:s=butter(order,lo,'highpass',fs=R,output='sos')
    else:s=butter(order,min(hi,R*.45),'lowpass',fs=R,output='sos')
    return sosfilt(s,x)
def decay(sec,tau,attack=.002):
    t=tt(sec);return np.exp(-t/tau)*np.minimum(1,t/attack)*np.minimum(1,(sec-t)/.004)
def modal(sec,parts,attack=.0008):
    t=tt(sec);x=sum(g*np.sin(2*np.pi*f*t+i)*np.exp(-t/d) for i,(f,d,g) in enumerate(parts));return x*np.minimum(1,t/attack)*np.minimum(1,(sec-t)/.004)
def sweep(sec,f0,f1,curve=1):
    t=tt(sec)/sec;f=f0*(f1/f0)**(t**curve);return np.sin(2*np.pi*np.cumsum(f)/R)
def put(dst,x,at,g=1.0):
    i=int(at*R)
    if i<0:x=x[-i:];i=0
    n=min(len(x),len(dst)-i)
    if n>0:dst[i:i+n]+=x[:n]*g
def peak(x,p=.9):
    m=np.abs(x).max();return x*(p/m) if m>1e-9 else x
@functools.lru_cache(512)
def fx(name,k=0,sec=0.0):
    """One named effect. k varies repeats so footsteps and ticks never sound stamped."""
    r=rnd((name,k));v=1+.06*(r.random()-.5)*2
    if name=='click':x=modal(.09,[(2300*v,.007,.7),(3900*v,.005,.5),(260,.018,.9)])+band(noise(.09,k),2000)*decay(.09,.004)*.35;y=x.copy();put(y,x,.034,.45);x=y
    elif name=='tick':x=modal(.05,[(3100*v,.005,.6),(5200*v,.003,.4)])
    elif name=='tink':x=modal(.35,[(2637*v,.07,.5),(5274*v,.03,.2),(180,.02,.5)])
    elif name=='buzz':
        s=sec or .45;t=tt(s);x=np.sign(np.sin(2*np.pi*120*t))*.5+np.sin(2*np.pi*240*t)*.3;g=band(np.abs(noise(s,k)),None,30);g=np.clip((g/g.max()-.35)*2.2,0,1);x=band(x*(.35+.65*g)+band(noise(s,k+9),2500)*.35*g,160,6500)*np.minimum(1,t/.01)*np.minimum(1,(s-t)/.03)
    elif name=='zap':s=.42;j=np.repeat(r.random(int(s*90)+2),R//90)[:N(s)]**2;x=(band(noise(s,k),1800)*.8+sweep(s,2600,240)*.5)*j*decay(s,.13)+modal(s,[(90,.05,.8)])
    elif name=='pop':x=sweep(.09,280*v,980*v,.6)*decay(.09,.028)
    elif name=='ding':x=modal(1.5,[(1318*v,.42,.7),(2637*v,.2,.28),(3640*v,.1,.16),(7100,.03,.06)])
    elif name=='glass':x=modal(.7,[(1976*v,.16,.5),(3951*v,.07,.18),(5930*v,.03,.08)],.004)
    elif name=='chime':
        x=np.zeros(N(1.7))
        for i,f in enumerate((1318,1661,1976,2637)):put(x,modal(1.2,[(f,.35,.6),(f*2.76,.1,.15)]),i*.085,.8)
    elif name=='thud':x=sweep(.26,120*v,44)*decay(.26,.07)+band(noise(.26,k),None,420)*decay(.26,.02)*.6
    elif name=='whoosh':
        s=sec or .5;t=tt(s)/s;n=noise(s,k);e=np.sin(np.pi*t**.75)**2;x=sum(band(n,f,f*1.9)*np.exp(-((t-c)/.24)**2)*g for f,c,g in ((260,.12,.8),(600,.34,1),(1300,.5,.9),(2600,.62,.55),(900,.86,.6)))*e
    elif name=='boing':s=.6;t=tt(s);f=210*v*(1+.55*np.exp(-t*5))*(1+.09*np.sin(2*np.pi*13*t)*np.exp(-t*4));q=2*np.pi*np.cumsum(f)/R;x=(np.sin(q)+.4*np.sin(2*q)+.15*np.sin(3*q))*decay(s,.2)
    elif name=='creak':
        s=sec or .7;t=0;x=np.zeros(N(s));p=.028
        while t<s-.05:put(x,modal(.05,[(520*v+r.random()*80,.006,.7),(1180*v,.004,.5),(2100,.003,.2)]),t,.5+.5*r.random());t+=p*(.7+.6*r.random());p*=.985 if t<s*.55 else 1.03
    elif name=='rattle':
        x=np.zeros(N(.6))
        for i in range(9):put(x,modal(.07,[(700+r.random()*900,.012,.6),(2200+r.random()*900,.006,.4)]),.055*i+r.random()*.02,(1-i/10)*(.6+.4*r.random()))
    elif name=='ratchet':
        x=np.zeros(N(.52))
        for i in range(6):put(x,modal(.05,[(1900*v+i*25,.006,.7),(3300*v,.004,.4),(410,.008,.4)]),.075*i,.75+.25*r.random())
    elif name=='splash':s=.9;x=band(noise(s,k),450,6500)*decay(s,.16,.008);[put(x,sweep(.05,500+r.random()*500,1300)*decay(.05,.014),.12+r.random()*.5,.35) for _ in range(7)]
    elif name=='rumble':s=sec or 1.8;t=tt(s)/s;x=band(noise(s,k),28,150)*np.sin(np.pi*t)**.6
    elif name=='scrape':
        s=sec or 1.2;t=tt(s)/s;g=band(np.abs(noise(s,k+3)),None,21);g=np.clip(g/g.max(),0,1)**1.5;x=(band(noise(s,k),240,1500)*.8+band(noise(s,k+5),1700,4200)*.22+np.sign(np.sin(2*np.pi*np.cumsum(62+34*g)/R))*.07)*(.2+.8*g)*np.sin(np.pi*np.clip(t,0,1))**.7
    elif name=='slap':x=band(noise(.14,k),500,5500)*decay(.14,.013)+sweep(.14,170,80)*decay(.14,.03)*.6
    elif name=='sting':
        s=1.1;t=tt(s);x=sum(((f*t*d)%1-.5)*.3 for f in (73.4,110,146.8,174.6) for d in (1,1.006,.994));x=band(x,60,1500)*np.minimum(1,t/.012)*np.exp(-t/.34)
    elif name=='drip':x=sweep(.09,520*v,1500*v,1.6)*decay(.09,.022)
    elif name=='beep':
        x=np.zeros(N(.4))
        for i,f in enumerate(r.permutation([740,988,1244,1480])[:2+k%2]):
            t=tt(.1);put(x,np.sin(2*np.pi*f*t+1.6*np.sin(2*np.pi*f*.5*t))*np.minimum(1,t/.006)*np.minimum(1,(.1-t)/.02),i*.115)
    elif name=='wood':x=modal(.13,[(128*v,.02,.9),(310*v,.012,.5),(640*v,.007,.22)])+band(noise(.13,k),900,4200)*decay(.13,.005)*.2
    elif name=='tile':x=modal(.09,[(210*v,.012,.6),(980*v,.008,.4),(2300*v,.005,.25)])
    elif name=='dirt':x=band(noise(.13,k),380,3000)*decay(.13,.026,.008)*.8+modal(.13,[(100*v,.015,.4)])
    elif name=='metal':x=modal(.12,[(870*v,.016,.35),(1430*v,.012,.25),(2650*v,.007,.12)])
    elif name=='flap':t=tt(.3);x=band(noise(.3,k),180,1400)*(.5+.5*np.sin(2*np.pi*27*t))**2*np.sin(np.pi*t/.3)
    else:raise KeyError(name)
    return peak(x)
SYNTH={'boing', 'dirt', 'click', 'zap', 'buzz', 'tick', 'flap', 'rattle', 'sting', 'beep', 'tile', 'rumble', 'creak', 'chime', 'metal', 'pop', 'ding', 'tink', 'whoosh', 'scrape', 'slap', 'thud', 'glass', 'wood', 'ratchet', 'splash', 'drip'}
# ---- music ------------------------------------------------------------------------------------
KEY=dict(playful=(62,104,[(0,4,7),(9,12,16),(5,9,12),(7,11,14)],[0,2,1,2,0,1,2,1]),tender=(60,76,[(0,4,7),(4,7,11),(5,9,12),(5,8,12)],[0,1,2,1]),gentle=(60,76,[(0,4,7),(4,7,11),(5,9,12),(5,8,12)],[0,1,2,1]),curious=(65,92,[(0,4,7),(2,6,9),(0,4,11),(2,6,9)],[0,2,1]),tense=(57,90,[(0,3,7),(8,12,15),(5,8,12),(7,11,14)],[0,0,1,0,2,0]),grand=(60,94,[(0,4,7),(7,11,14),(9,12,16),(5,9,12)],[0,1,2,1]))
hz=lambda m:440*2**((m-69)/12)
@functools.lru_cache(256)
def note(kind,m,sec):
    f=hz(m)
    if kind=='pluck':return modal(sec,[(f,.32,.62),(f*2,.15,.22),(f*3.01,.07,.1),(f*5.4,.02,.06)],.002)
    if kind=='bass':t=tt(sec);return (np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t))*np.minimum(1,t/.012)*np.exp(-t/(sec*.55))*np.minimum(1,(sec-t)/.03)
    t=tt(sec);return sum(np.sin(2*np.pi*f*d*t+i)*g for i,(d,g) in enumerate(((1,.5),(1.003,.35),(.997,.35),(2.001,.12))))*np.sin(np.pi*np.minimum(1,t/sec))**.5
def bed(sec,mood,seed):
    """A soft plucked theme with bass and pad that resolves on the last bar. “gentle” has no pad: its slow swells can sound like voices singing under the narrator."""
    root,bpm,chords,pat=KEY[mood];r=rnd((mood,seed));beat=60/bpm;bar=beat*4;x=np.zeros((N(sec)+N(2),2));b=0
    while b*bar<sec:
        last=sec-b*bar<=bar*1.35;ch=chords[0] if last else chords[b%4];at=b*bar;ring=max(bar,sec-at+.6) if last else bar*1.12
        for i,q in enumerate(ch if mood!='gentle' else ()):p=note('pad',root-12+q,round(ring,2));put(x[:,0],p,at,.05*(1.1-.2*i));put(x[:,1],p,at,.05*(.9+.2*i))
        put(x[:,0],note('bass',root-24+ch[0],round(min(ring,bar*.95),2)),at,.17);put(x[:,1],note('bass',root-24+ch[0],round(min(ring,bar*.95),2)),at,.17)
        if last:[(put(x[:,0],note('pluck',root+12+q,1.6),at+i*.09,.15),put(x[:,1],note('pluck',root+12+q,1.6),at+i*.09,.17)) for i,q in enumerate(ch)];break
        step=beat/2;k=0
        while k*step<bar-.01:
            if r.random()<(.86 if mood in('playful','grand') else .62):
                q=ch[pat[k%len(pat)]]+(12 if r.random()<.22 else 0);g=(.15 if k%2==0 else .1)*(.8+.4*r.random());pan=.5+.28*math.sin(k*1.7+b);sw=step*.12 if mood=='playful' and k%2 else 0;p=note('pluck',root+q,1.1);put(x[:,0],p,at+k*step+sw,g*(1-pan)*1.4);put(x[:,1],p,at+k*step+sw,g*pan*1.4)
            k+=1
        b+=1
    x=x[:N(sec)];t=np.arange(len(x))/R;return x*(np.minimum(1,t/.05)*np.minimum(1,(sec-t)/.5))[:,None]

def smooth_env(x,up,down):
    """Fast rise, slow fall follower on a 200 Hz grid."""
    h=R//200;m=np.abs(x[:len(x)//h*h]).reshape(-1,h).max(1);o=np.zeros(len(m));v=0
    a,b=1-math.exp(-1/(200*up)),1-math.exp(-1/(200*down))
    for i,q in enumerate(m):v+=(q-v)*(a if q>v else b);o[i]=v
    return np.interp(np.arange(len(x)),np.arange(len(o))*h,o) if len(o) else np.zeros(len(x))

# ---- recordings ---------------------------------------------------------------------------------
# Real sounds first. A name without a recording uses the synthesized stand-in from fx() and is listed as such.
REC=Path(__file__).resolve().parent/'recorded'
if not REC.is_dir():REC=Path(__file__).resolve().parent.parent/'recorded'
RECORDED=dict(whoosh=('whoosh',.9),pop=('pop',.3),page=('page-turn',.8),paper=('newspaper-rustle',.7),laugh=('crowd-laughing',2.2),impact=('impact-bass-1',.9),shine=('sparkle',1.1),cloth=('cloth-rustle',.35),splash=('clothes-washing',.6),zap=('electric-plug-in',.6),fire=('match-strike',1.1),creak=('wicker-basket-creak',.6),slosh=('water-bottle-slosh',.8),rooster=('rooster-crowing',1.6),baby=('baby-cooing',1.0),wind=('cold-wind',0),river=('river-stream',0),crickets=('crickets',0))
CREDIT={'baby-cooing':'"stan_baby_cooing.flac" by wjoojoo, CC BY 4.0','impact-bass-1':'"bass impact 1.wav" by aropson, CC BY 3.0','pop':'"Pop, Low, A (H1).wav" by InspectorJ, CC BY 4.0','wicker-basket-creak':'"Wicker Basket Crush 1.wav" by digifishmusic, CC BY 4.0'}
@functools.lru_cache(64)
def recording(name):
    """One recording as mono 48 kHz, starting at its first real sound, cut to a useful length."""
    f,sec=RECORDED[name];p=REC/(f+'.mp3')
    if not p.is_file():return None
    import audio
    raw=subprocess.run([audio.ffmpeg(),'-v','error','-i',str(p),'-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout;x=np.frombuffer(raw,np.float32).astype(float)
    if not len(x) or np.abs(x).max()<1e-4:return None
    a=int(np.argmax(np.abs(x)>.06*np.abs(x).max()));x=x[max(0,a-200):]
    if sec:x=x[:N(sec)].copy();k=min(len(x),N(min(.25,sec*.4)));x[-k:]*=np.linspace(1,0,k)**1.5
    return peak(x)
def level(x):
    """Loudest 50 ms, so that a click and a rumble can be set to the same loudness."""
    h=R//20;x=x if len(x)>=h else np.pad(x,(0,h-len(x)));return float(np.sqrt(np.mean(x[:len(x)//h*h].reshape(-1,h)**2,1).max()))+1e-9

# ---- what makes a sound ----------------------------------------------------------------------------
FLOOR=dict(mainstreet='dirt',farm='dirt',desert='dirt',mountain='dirt',carnival='dirt',castle='tile',citystreet='tile',trainstation='tile',rooftop='tile',factory='metal',prison='tile',shop='tile',diner='tile',bank='tile',museum='tile',casino='dirt',church='tile',church_old='tile',church_below='tile',church_1995='dirt')
# who does it: (sound, gain in dB beside the effects level, importance 1 to 3)
PERSON=dict(jump=[('whoosh',-4,2)],hop=[('whoosh',-8,1)],fall=[('whoosh',-6,1),('impact',2,3,.6)],faint=[('impact',0,3,.6)],slam=[('impact',3,3)],stomp=[('impact',0,3)],knock=[('wood',0,3),('wood',0,3,.2),('wood',0,3,.4)],bonk=[('impact',0,3),('ding',-6,2,.05)],press=[('click',0,3)],throw=[('whoosh',-2,2)],grab=[('cloth',-4,1,.2)],take=[('cloth',-4,1,.2)],give=[('cloth',-6,1,.3)],put=[('thud',-5,1,.4)],push=[('scrape',-3,2)],pull=[('scrape',-3,2)],pop=[('pop',0,2)],spin=[('whoosh',-4,2)],type=[('tick',-2,1),('tick',-2,1,.12),('tick',-3,1,.25),('tick',-2,1,.36)],write=[('paper',-8,1)],laugh=[],facepalm=[('slap',-3,2,.2)],clap=[('slap',-4,2,.2),('slap',-4,2,.45),('slap',-4,2,.7)],salute=[('cloth',-6,1)],gasp=[],drink=[('slosh',-4,1)],getup=[('cloth',-5,1)],sit=[('creak',-6,1,.3)])
THING=dict(pop=[('pop',0,2)],drop_in=[('whoosh',-6,1),('impact',2,3,.34)],slide_in=[('whoosh',-3,2)],fly_in=[('whoosh',-1,2)],hide=[('pop',-4,1)],shake=[('rattle',-2,2)],rattle=[('rattle',0,2)],slide=[('scrape',-4,2)],toss=[('whoosh',-5,1)],fall=[('impact',1,3,.5)],tilt=[('creak',-4,1)],grow=[('boing',-4,2)],shrink=[('boing',-6,1)],launch=[('whoosh',2,3),('rumble',-4,2)],drop=[('thud',0,2,.35)],swing=[('creak',-5,1)],roll=[('scrape',-6,1)],open=[('creak',0,3)],close=[('wood',1,3,.2)],on=[('click',0,3)],off=[('click',0,3)],flicker=[('buzz',-6,1)],bounce=[('boing',-3,2)],hit=[('impact',1,3)],spin=[('whoosh',-7,1)])
MATERIAL={'letter':'paper','paper':'paper','contract':'paper','newspaper':'paper','lottery_ticket':'paper','map':'page','book':'page','blueprint':'paper','envelope':'paper','certificate':'paper','wanted_poster':'paper','cash_stack':'paper','coin':'tink','coin_stack':'tink','money_bag':'tink','key':'tink','bottle':'glass','cup':'glass','bell':'ding','gavel':'wood'}
BURST=dict(sparks=[('zap',0,3)],poof=[('whoosh',-4,2)],dust_puff=[('dirt',-3,1)],smoke_burst=[('whoosh',-3,2)],explode=[('impact',5,3),('rumble',2,3)],debris=[('rattle',0,2)],confetti=[('pop',1,3)],coins=[('tink',0,3),('tink',-1,3,.09),('tink',-2,3,.17),('tink',-3,2,.29)],cash=[('paper',0,2)],papers=[('paper',0,2)],splash=[('splash',1,3)],stars=[('ding',-5,2)],sparkle=[('shine',0,2)],hearts=[('chime',-4,2)],question=[('pop',-3,2)],exclaim=[('pop',0,2)],notes=[('ding',-6,1)],tears=[('drip',-5,1)],sweat=[('drip',-6,1)],bolt=[('impact',4,3),('rumble',2,3)],fire=[('fire',0,3)],flash=[('click',0,2)])
def cues(scene):
    """Every sound of the film: time, name, level and importance, thinned to about eight in ten seconds."""
    out=[]
    for i,s in enumerate(scene['shots']):
        t0=s['start'];end=s['end'];types={p['id']:p['type'] for p in s.get('props',[])};people={c['who'] for c in s.get('cast',[])};kind=(s.get('in') or {}).get('kind','cut')
        def add(rows,t,seed=0):
            for r in rows:
                at=t+(r[3] if len(r)>3 else 0)
                if t0<=at<end:out.append(dict(t=round(at,3),name=r[0],db=r[1],weight=r[2],k=seed+len(out)))
        if i and kind in('whip','push','wipe'):add([('whoosh',0,3)],t0)
        elif i and kind=='iris':add([('pop',-3,2)],t0+.1)
        for a in s.get('acts',[]):
            who,do,t=a.get('who'),a.get('do'),t0+a.get('t',0)
            if a.get('silent'):continue
            if a.get('sound') and (a['sound'] in RECORDED or a['sound'] in SYNTH):add([(a['sound'],0,3)],t);continue
            if who=='fx':add(BURST.get(do,[]),t)
            elif who in('crowd','all'):add([('laugh',0,3)] if do=='laugh' else [('cloth',-6,1)] if do in('shock','cheer') else PERSON.get(do,[]),t)
            elif who in people:
                if do in('walk','run','sneak','enter','exit','chase','flee'):
                    gap={'run':.2,'chase':.2,'flee':.2,'sneak':.5}.get(do,.33);n=min(14,int(a.get('for',1.0)/gap));f=FLOOR.get(s['set'],'wood');add([(f,-9 if do!='run' else -6,1,.08+gap*j) for j in range(n)],t)
                else:
                    add(PERSON.get(do,[]),t);what=a.get('item') or a.get('to');m=MATERIAL.get(types.get(what) if isinstance(what,str) else None)
                    if m and do in('grab','take','give','put','slam','present'):add([(m,-1,2,.22)],t)
            else:add(THING.get(do,[]),t)
    out.sort(key=lambda c:(c['t'],-c['weight']));keep=[]
    for c in sorted(out,key=lambda c:(-c['weight'],c['t'])):
        near=[q for q in keep if abs(q['t']-c['t'])<5]
        if any(q['name']==c['name'] and abs(q['t']-c['t'])<.07 for q in keep) or len(near)>=(9 if c['weight']==3 else 8 if c['weight']==2 else 7)+(4 if c['name'] in('wood','tile','dirt','metal') and c['weight']==1 else 0):continue
        keep.append(c)
    return sorted(keep,key=lambda c:c['t'])
def ambience(scene,n):
    """Quiet air of the place, from the recordings only."""
    x=np.zeros(n)
    for s in scene['shots']:
        a,b=int(s['start']*R),min(n,int(s['end']*R));fx_=[f if isinstance(f,str) else f.get('kind') for f in s.get('fx',[])];pick=[]
        if s['set'] in('harbor',) or 'rain' in fx_:pick.append(('river',.8))
        if s.get('light')=='night' and s['set'] in FLOOR and s['set'] not in('shop','diner','bank','museum','casino','prison','factory'):pick.append(('crickets',.35))
        if s['set'] in('mountain','desert','rooftop') or 'snow' in fx_:pick.append(('wind',.8))
        for name,g in pick:
            y=recording(name)
            if y is None or b<=a:continue
            y=np.resize(y,b-a)/level(y);k=min(len(y)//2,N(.25));y[:k]*=np.linspace(0,1,k);y[-k:]*=np.linspace(1,0,k);x[a:b]+=y*g
    return x
def squeeze(x,ratio=3.0):
    """Gentle narrator compression: loud words come down, quiet words stay clear."""
    e=smooth_env(x,.005,.12);ref=np.percentile(e[e>e.max()*.1],60) if e.max()>0 else 1;return x*np.where(e>ref,(np.maximum(e,1e-6)/ref)**(1/ratio-1),1)
def spoken(x):
    """Loudness of the voice while it speaks."""
    h=R//20;m=np.sqrt(np.mean(x[:len(x)//h*h].reshape(-1,h)**2,1));m=m[m>m.max()*.1] if len(m) and m.max()>1e-6 else m;return float(np.sqrt(np.mean(m**2))) if len(m) else 0
def loudspeaker(x):
    """A voice as a station loudspeaker gives it: a narrow band, a little grit and the short echo of a tunnel, as loud as before."""
    y=band(x,380,3600,3);y=np.tanh(y/(np.abs(y).max()+1e-9)*1.6);out=np.zeros(len(y)+N(.45));put(out,y,0)
    for at,g in((.041,.3),(.083,.21),(.137,.14),(.211,.09),(.304,.05)):put(out,band(y,None,2400),at,g)
    return out*(spoken(x)/(spoken(out) or 1))
def mix(scene,lines,out,mood='playful',seed='',gain=1.0):
    """Narrator first, effects about 12 dB and music about 20 dB below, then -14 LUFS with -2 dB peaks."""
    import audio
    out=Path(out);n=N(scene['duration']);say,soft=np.zeros(n),np.zeros(n)
    for v in lines:
        x,rate=audio.read_wav(Path(v['path']));x=(x if x.ndim==1 else x.mean(1)).astype(float)
        if rate!=R:x=audio.upsample(x,rate,R)
        if v.get('speaker'):x=loudspeaker(x)
        put(soft if v.get('soft') else say,x,v['start'])
    say=(squeeze(say) if say.any() else say)+(squeeze(soft,1.5) if soft.any() else soft);   # a directed take keeps more of its own quiet and loud
    ref=spoken(say) or .08;say*=.1/ref;ref=.1;eff=np.zeros((n,2));rows=cues(scene);used=set();stand=set()
    for i,c in enumerate(rows):
        x=recording(c['name']) if c['name'] in RECORDED else None
        if x is None:x=fx(c['name'] if c['name'] in SYNTH else 'thud',i%7);stand.add(c['name'])
        else:used.add(RECORDED[c['name']][0])
        g=ref*10**((c['db']-9)/20)/level(x)*gain;p=.5+.16*math.sin(i*2.4);put(eff[:,0],x,c['t'],g*math.sqrt(1-p)*1.41);put(eff[:,1],x,c['t'],g*math.sqrt(p)*1.41)
    duck=np.clip(smooth_env(say,.02,.28)/.09,0,1);mus=bed(scene['duration'],mood if mood in KEY else 'playful',seed or scene['shots'][0]['id'])[:n];mus*=ref*10**(-15/20)/(np.sqrt(np.mean(mus**2))+1e-9)
    air=ambience(scene,n)*ref*10**(-24/20)
    y=say[:,None]+mus*(1-.44*duck)[:,None]+eff*(1-.25*duck)[:,None]+air[:,None];y=np.tanh(y*.9)/.9;y*=min(1,.95/np.abs(y).max());raw=out.with_name(out.stem+'-raw.wav')
    try:audio.write_wav(raw,y.astype('float32'),R);m=audio.normalise(raw,out,-14,-2)
    finally:raw.unlink(missing_ok=True)
    for name in('river','crickets','wind'):
        if np.any(air):used.add(RECORDED[name][0])
    return dict(m or {},effects=len(rows),stand_ins=sorted(stand),credits=[CREDIT[u] for u in sorted(used) if u in CREDIT],log=rows)
