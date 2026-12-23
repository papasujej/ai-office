"""Effects, ambience and music, synthesised here from maths. No samples, no downloads, nothing to license."""
import functools,math
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from .core import *
from . import stagecraft as sc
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
GROUND=dict(porch='wood',workshop='wood',bedroom='wood',ship='wood',stage='wood',kitchen='tile',lab='tile',street='tile',meadow='dirt',desert='dirt',moon='dirt')
GAGFX=dict(exclaim='pop',question='beep',zzz='flap',dots='tick',note='ding',sweat='drip',heart='glass',idea='ding',anger='thud',sparkle='chime')
BURSTFX=dict(sparks='zap',zap='zap',smoke='flap',puff='pop',sparkle='chime',confetti='pop',splash='splash',flash='pop')
def edges(seq,start,end,loop):
    """Moments a light pattern switches on, with how long it stays on."""
    t=start
    while t<end:
        for i in range(0,len(seq),2):
            if t>=end:return
            yield t,min(seq[i],end-t);t+=seq[i]+(seq[i+1] if i+1<len(seq) else 0)
        if not loop:return
def cues(tl,cast):
    """Every effect in the film with its time, level and side, derived from what characters and props actually do."""
    kinds={c['id']:c for c in cast};out=[]
    def add(t,name,g,pan=0,sec=0.0):out.append(dict(t=round(t,3),name=name,gain=g,pan=round(max(-.6,min(.6,pan)),2),sec=round(sec,2)))
    for n,s in enumerate(tl['shots']):
        T0=s['start'];L=s['length'];P=lambda w:s['end']['xyz'].get(w,[0])[0]/3.2;on=s['camera']['on'];ground=GROUND[s['set']];seen={}
        if s['transition']=='whip':add(T0-.14,'whoosh',.3,.2)
        if s['transition']=='iris' or s.get('ending')=='iris':add(T0+(L-1 if s.get('ending')=='iris' else 0),'whoosh',.12,0,.7)
        for a in s['actions']:
            t=T0+a['t'];w,d=a['who'],'walk' if a.get('flat') else a['do'];ln=a.get('len') or .5;pan=P(w) if w in kinds else 0
            if w in kinds:
                c=kinds[w];small=c['species'] in('robot','bug') or c.get('size',1)<.8
                if d in('walk','run') and c['species']!='bug':
                    st=math.pi/(17 if d=='run' else 10.5);k=0
                    while k*st<a['for']-.05:
                        add(t+.05+k*st,ground,.13 if small else .19,pan)
                        if c['species']=='robot':add(t+.05+k*st,'metal',.07,pan)
                        k+=1
                elif d in('fly',) :add(t,'flap',.12,pan)
                elif d in('jump_to','hop'):add(t,'whoosh',.09,pan,.25);add(t+(a.get('for') or ln)-.02,'thud' if not small else ground,.22,pan)
                elif d=='climb':[add(t+i*.28,ground,.16,pan) for i in range(int(a['for']/.28))]
                elif d=='slide':add(t,'whoosh',.14,pan,a['for'])
                elif d in('push','pull'):
                    q=a['path'];add(t+q['ap'],'scrape',.3,q['q'][0]/3.2,q['run']);add(t+a['for']-.04,'thud',.12,q['q'][0]/3.2)
                    for i in range(int((a['for']-.05)/(math.pi/10.5))+1):
                        add(t+.05+i*math.pi/10.5,ground,.12 if small else .18,pan)
                        if c['species']=='robot':add(t+.05+i*math.pi/10.5,'metal',.06,pan)
                elif d=='press':add(t+.2,'click',.34,pan)
                elif d in('fix',):[add(t+.15+i*.55,'ratchet',.17,pan) for i in range(max(1,int(ln/.55)))]
                elif d=='pat':[add(t+.2+i*.42,'thud',.06,pan) for i in range(max(1,int(ln/.42)))]
                elif d=='recoil':add(t,'whoosh',.14,pan,.28)
                elif d=='facepalm':add(t+.17,'slap',.2,pan)
                elif d=='clap':[add(t+.1+i*.2,'slap',.1,pan) for i in range(int(ln/.2))]
                elif d=='celebrate':add(t+.05,'chime',.12,pan)
                elif d=='stomp':add(t+.14,'thud',.24,pan)
                elif d=='fall':add(t,'whoosh',.12,pan,.35);add(t+.4,'thud',.36,pan)
                elif d=='spin':add(t,'whoosh',.13,pan,.6)
                elif d in('appear','vanish'):add(t,'pop',.24,pan)
                elif d=='gag':add(t,GAGFX[a['gag']],.17,pan)
                elif d in('wobble','shiver'):add(t,'rattle' if c['species']=='robot' else 'flap',.1,pan)
                elif d=='blink':seen[w]=1;q=sc.V['patterns'][a['pattern']];[add(e,'glass',.17 if w in on else .1,pan) for e,_ in edges(q['seq'],t,min(T0+L,t+(a.get('seconds') or 99)),q['repeats'])]
                if c['species']=='robot' and d in('recoil','think','shrug','nod','shake'):add(t+.08,'beep',.07,pan)
            elif w=='fx':add(t,BURSTFX[d],.26 if d in('sparks','zap') else .16)
            elif w!='text':
                q=next((x for x in s['props'] if x['id']==w),None);kind=q['type'] if q else sc.SETS[s['set']]['props'][w]['type'];x=sc.SETS[s['set']]['props'].get(w,{}).get('at',[0])[0]/3.2
                if d in('on','off') and kind!='switch':add(t,'tink' if d=='on' else 'tick',.16,x)
                elif d=='flicker':seen[w]='flicker'
                elif d=='blink':q=sc.V['patterns'][a['pattern']];seen[w]=1;[(add(e,'tick',.17,x),add(e,'buzz',.05,x,l)) for e,l in edges(q['seq'],t,min(T0+L,t+(a.get('seconds') or 99)),q['repeats'])]
                elif d in('open','close'):add(t,'creak' if kind in('door','box') else 'click',.2,x)
                elif d=='shake':add(t,'rattle',.2,x)
                elif d=='spin':add(t,'ratchet',.14,x)
                elif d=='move':add(t,'whoosh',.12,x,.4)
                elif d in('pop','hide'):add(t,'pop',.2,x)
                elif d=='fall':add(t+ln-.05,'thud',.34,x)
                elif d=='bounce':add(t,'boing',.16,x)
                elif d=='grow':add(t,'boing',.12,x)
                elif d=='rise':add(t,'whoosh',.1,x,1)
                elif d=='launch':add(t,'rumble',.5,x,2.4)
        for w,v in s['state'].items():
            if v=='flicker' and w not in seen:
                q=sc.V['patterns']['broken'];stop=next((a['t'] for a in s['actions'] if a['who']==w and a['do'] in('on','off','blink')),L);x=sc.SETS[s['set']]['props'].get(w,{}).get('at',[0])[0]/3.2
                [(add(e,'tick',.09,x),add(e,'buzz',.05,x,max(.05,l))) for e,l in edges(q['seq'],T0,T0+stop,True)]
        for w in on:
            c=next((c for c in s['cast'] if c['who']==w and kinds[w]['species']=='bug'),None) if w in kinds else None
            if c and w not in seen:
                q=sc.V['patterns'].get(c.get('state') or 'heartbeat')
                if q:[add(e,'glass',.07,P(w)) for e,_ in edges(q['seq'],T0,T0+L,True)]
        for a in s['sounds']:add(T0+a['t'],a['name'],.24)
    return [c for c in sorted(out,key=lambda c:c['t']) if c['t']<tl['duration']]

# ---- place ------------------------------------------------------------------------------------
def ambience(tl):
    """Quiet room or outdoor tone that follows the location and time of day."""
    n=N(tl['duration']);out=np.zeros((n,2));groups=[]
    for s in tl['shots']:
        k=(s['set'],s['light'],'rain' in s['fx'] or s['light']=='storm')
        if groups and groups[-1][0]==k:groups[-1][2]=s['start']+s['length']
        else:groups.append([k,s['start'],s['start']+s['length']])
    for g,((st,li,rain),a,b) in enumerate(groups):
        sec=b-a+.3;t=tt(sec);x=np.zeros((len(t),2));r=rnd((g,st));inside=st in('workshop','kitchen','bedroom','lab')
        slow=.6+.4*np.sin(2*np.pi*.13*t+g);wind=np.stack([band(noise(sec,(g,q)),110,520) for q in(1,2)],1)*slow[:,None]
        if inside:x+=np.stack([band(noise(sec,(g,q)),60,300) for q in(3,4)],1)*.006
        elif st=='moon' or li=='space':x+=(np.sin(2*np.pi*55*t)*.006+np.sin(2*np.pi*82.5*t+1)*.004)[:,None]+wind*.002
        elif st=='ship':x+=np.stack([band(noise(sec,(g,q)),180,1500)*(.35+.65*np.sin(2*np.pi*.17*t+q)**2) for q in(5,6)],1)*.011
        else:x+=wind*.009
        if not inside and st not in('moon','ship','desert') and li in('night','dusk'):
            for q,(f,gap,pan) in enumerate(((4350,.92,.25),(4720,1.31,.8),(3980,1.77,.5))):
                u=.1*q
                while u<sec:
                    for k in range(3):e=tt(.032);w=np.sin(2*np.pi*f*e)*np.sin(np.pi*e/.032)**2*.0085*(.7+.5*r.random());put(x[:,0],w,u+k*.05,1-pan);put(x[:,1],w,u+k*.05,pan)
                    u+=gap*(.9+.25*r.random())
        if not inside and st in('meadow','street','porch') and li in('day','dawn'):
            u=.4
            while u<sec:
                f=2600+r.random()*1600;pan=r.random()
                for k in range(r.integers(2,5)):e=tt(.07);w=np.sin(2*np.pi*np.cumsum(f*(1+.18*np.sin(np.pi*e/.07+k)))/R)*np.sin(np.pi*e/.07)**2*.012;put(x[:,0],w,u+k*.11,1-pan);put(x[:,1],w,u+k*.11,pan)
                u+=1.6+r.random()*2.6
        if rain:x+=np.stack([band(noise(sec,(g,q)),700,7000) for q in(7,8)],1)*.012
        m=np.minimum(1,t/.15)*np.minimum(1,(sec-t)/.3);i=int(a*R);e=min(n,i+len(t));out[i:e]+=(x*m[:,None])[:e-i]
    return out

# ---- music ------------------------------------------------------------------------------------
KEY=dict(playful=(62,104,[(0,4,7),(9,12,16),(5,9,12),(7,11,14)],[0,2,1,2,0,1,2,1]),tender=(60,76,[(0,4,7),(4,7,11),(5,9,12),(5,8,12)],[0,1,2,1]),curious=(65,92,[(0,4,7),(2,6,9),(0,4,11),(2,6,9)],[0,2,1]),tense=(57,90,[(0,3,7),(8,12,15),(5,8,12),(7,11,14)],[0,0,1,0,2,0]),grand=(60,94,[(0,4,7),(7,11,14),(9,12,16),(5,9,12)],[0,1,2,1]))
hz=lambda m:440*2**((m-69)/12)
@functools.lru_cache(256)
def note(kind,m,sec):
    f=hz(m)
    if kind=='pluck':return modal(sec,[(f,.32,.62),(f*2,.15,.22),(f*3.01,.07,.1),(f*5.4,.02,.06)],.002)
    if kind=='bass':t=tt(sec);return (np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t))*np.minimum(1,t/.012)*np.exp(-t/(sec*.55))*np.minimum(1,(sec-t)/.03)
    t=tt(sec);return sum(np.sin(2*np.pi*f*d*t+i)*g for i,(d,g) in enumerate(((1,.5),(1.003,.35),(.997,.35),(2.001,.12))))*np.sin(np.pi*np.minimum(1,t/sec))**.5
def bed(sec,mood,seed):
    """A soft plucked theme with bass and pad that resolves on the last bar."""
    root,bpm,chords,pat=KEY[mood];r=rnd((mood,seed));beat=60/bpm;bar=beat*4;x=np.zeros((N(sec)+N(2),2));b=0
    while b*bar<sec:
        last=sec-b*bar<=bar*1.35;ch=chords[0] if last else chords[b%4];at=b*bar;ring=max(bar,sec-at+.6) if last else bar*1.12
        for i,q in enumerate(ch):p=note('pad',root-12+q,round(ring,2));put(x[:,0],p,at,.05*(1.1-.2*i));put(x[:,1],p,at,.05*(.9+.2*i))
        put(x[:,0],note('bass',root-24+ch[0],round(min(ring,bar*.95),2)),at,.17);put(x[:,1],note('bass',root-24+ch[0],round(min(ring,bar*.95),2)),at,.17)
        if last:[(put(x[:,0],note('pluck',root+12+q,1.6),at+i*.09,.15),put(x[:,1],note('pluck',root+12+q,1.6),at+i*.09,.17)) for i,q in enumerate(ch)];break
        step=beat/2;k=0
        while k*step<bar-.01:
            if r.random()<(.86 if mood in('playful','grand') else .62):
                q=ch[pat[k%len(pat)]]+(12 if r.random()<.22 else 0);g=(.15 if k%2==0 else .1)*(.8+.4*r.random());pan=.5+.28*math.sin(k*1.7+b);sw=step*.12 if mood=='playful' and k%2 else 0;p=note('pluck',root+q,1.1);put(x[:,0],p,at+k*step+sw,g*(1-pan)*1.4);put(x[:,1],p,at+k*step+sw,g*pan*1.4)
            k+=1
        b+=1
    x=x[:N(sec)];t=np.arange(len(x))/R;return x*(np.minimum(1,t/.05)*np.minimum(1,(sec-t)/.5))[:,None]

# ---- voice colour --------------------------------------------------------------------------------
def robot(x,rate=R):
    """Small-machine colour that keeps words clear: gentle ring modulation, a short metallic echo, narrower band."""
    t=np.arange(len(x))/rate;y=x*.72+x*np.sin(2*np.pi*72*t)*.42;d=int(.0065*rate);y[d:]+=y[:-d]*.34;return band(y,230,7200)
def smooth_env(x,up,down):
    """Fast rise, slow fall follower on a 200 Hz grid."""
    h=R//200;m=np.abs(x[:len(x)//h*h]).reshape(-1,h).max(1);o=np.zeros(len(m));v=0
    a,b=1-math.exp(-1/(200*up)),1-math.exp(-1/(200*down))
    for i,q in enumerate(m):v+=(q-v)*(a if q>v else b);o[i]=v
    return np.interp(np.arange(len(x)),np.arange(len(o))*h,o) if len(o) else np.zeros(len(x))
@functools.lru_cache(2)
def room():
    n=noise(.5,'room');e=np.exp(-tt(.5)/.09);return peak(band(n*e,250,6000),1)/18
def mix(tl,cast,folder,voices,out):
    """Speech first. Music and ambience dip under every word; effects sit beside it."""
    import audio
    n=N(tl['duration']);say=np.zeros(n)
    for s in tl['shots']:
        for v in s['voice']:
            x,rate=audio.read_wav(folder/'takes'/(v['take']+'.wav'));put(say,(x if x.ndim==1 else x.mean(1)).astype(float),s['start']+v['start'])
    eff=np.zeros((n,2));rows=cues(tl,cast)
    for i,c in enumerate(rows):x=fx(c['name'],i%7,c['sec']);p=(c['pan']+1)/2;put(eff[:,0],x,c['t'],c['gain']*math.sqrt(1-p)*1.41);put(eff[:,1],x,c['t'],c['gain']*math.sqrt(p)*1.41)
    wet=np.stack([fftconvolve(eff[:,q],room())[:n] for q in(0,1)],1);eff=eff*.9+wet*.5
    env=smooth_env(say,.02,.28);duck=np.clip(env/.09,0,1);lv=tl['music_level']/100;mus=bed(tl['duration'],tl['music'],tl['shots'][0]['id'])*lv*1.35 if lv else np.zeros((n,2))
    gate=np.ones(n)
    for s in tl['shots']:
        a,b=int(s['start']*R),min(n,int((s['start']+s['length'])*R))
        if s.get('music')=='out':gate[a:b]=0
        if s.get('music')=='swell':gate[a:b]=1.5
    k=np.ones(R//12)/(R//12);gate=np.convolve(np.pad(gate,(len(k)//2,len(k)-1-len(k)//2),'edge'),k,'valid')[:n]
    y=say[:,None]*1.0+mus[:n]*(gate*(1-.66*duck))[:,None]+eff*(1-.3*duck)[:,None]+ambience(tl)[:n]*1.6
    y=np.tanh(y*.9)/.9;raw=out.with_name('raw-mix.wav');audio.write_wav(raw,y.astype('float32'),R);m=audio.normalise(raw,out,-14,-1.5);raw.unlink(missing_ok=True)
    return dict(m,effects=len(rows))
