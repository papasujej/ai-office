"""The adapter: from a storyboard and recorded lines to the engine's scene file. Preview, final frames, covers and checks all use what is made here.
Whatever a shot takes from its neighbour is written into the shot itself, so the cache key sees everything the engine will draw."""
import functools
from .core import *
from . import board as bd
TALK=('say','shout','sing','talk');BLEND=dict(dissolve=.45,wipe=.42,iris=.5,fade=.45);REACH=2.2   # a new camera picture at least this often
ENDS=[('…',.32),('...',.32),('?',.16),('!',.12),('.',.1),(':',.1),(';',.08),('—',.08),(',',.03)]
SOUND_ONLY=('sound','silent')

# ---------------------------------------------------------------- the voice
def voice_of(p,who):
    """A character without a voice of its own is spoken by the narrator. Nothing else ever steps in."""
    v=p.get('voices') or {};r=v.get(who) or v.get(bd.NARRATOR)
    if not r:raise Blocked('No narrator is chosen for this film.','Choose a voice under Voices, then press Retry.')
    return r
def take_key(p,line):
    v=voice_of(p,line['who']);return keyof(['take5',line['text'],line.get('mood') or 'calm',{k:v.get(k) for k in('name','speed','pitch','fx')},v.get('stamp') or ''])[:24]
@functools.lru_cache(4096)
def _take(path,stamp):return read(path)
def take(p,line,folder):
    """Measured words and length of a recorded line, or an honest estimate before it is recorded."""
    k=take_key(p,line);f=folder/'takes'/(k+'.json')
    if f.exists() and (folder/'takes'/(k+'.wav')).exists():
        m=_take(str(f),f.stat().st_mtime_ns);return dict(key=k,seconds=m['seconds'],words=m['words'],ready=True)
    ws=line['text'].split();n=sum(len(w)+2 for w in ws);t=0;v=voice_of(p,line['who']);total=len(ws)/(3.6 if v['name'].startswith('vx_') else 2.9)/v['speed']+.12;out=[]
    for w in ws:
        d=(len(w)+2)/n*total;out.append(dict(text=w,start=round(t,3),end=round(t+d*.9,3)));t+=d
    return dict(key=k,seconds=round(total,3),words=out,ready=False)
def pause(line):
    """The silence after a line: as written, or what its last sign asks for."""
    if line.get('pause') is not None:return line['pause']
    t=line['text'].rstrip('"”’\' ');return next((s for e,s in ENDS if t.endswith(e)),.02)

# ---------------------------------------------------------------- time
def when(x,row,default):
    """The moment of an act, a burst or a camera picture, in seconds from the start of its scene."""
    if x.get('on_word'):
        i=bd.cue_index(x['on_word'],[w['text'] for w in row['words']])
        if i is None:raise Bad(f'“{x["on_word"]}” is not a word of the line “{row["text"][:50]}”.')
        return round(row['words'][i]['start'],3)
    return round(row['start']+x['t'],3) if x.get('t') is not None else round(default,3)
def timeline(p,folder,board=None):
    """Every scene measured in whole frames, with its lines and words in seconds from the start of the scene."""
    b=board or p['board'];shots=[];at=0;last=len(b['scenes'])-1
    for n,s in enumerate(b['scenes']):
        t=.12 if n==0 else .06;rows=[]
        for l in s['lines']:
            k=take(p,l,folder);rows.append(dict(id=l['id'],who=l['who'],text=l['text'],key=k['key'],ready=k['ready'],start=round(t,3),seconds=k['seconds'],words=[dict(text=w['text'],start=round(t+w['start'],3),end=round(t+w['end'],3),line=l['id']) for w in k['words']]));t+=k['seconds']+pause(l)
        t+=(1.0 if s.get('ending') else .5) if n==last else 0;f=max(24,int(-(-t*FPS//1)));shots.append(dict(id=s['id'],n=n+1,start=round(at/FPS,4),length=round(f/FPS,4),frames=f,rows=rows,said=[w for r in rows for w in r['words']],captions=b.get('captions',True)));at+=f
    return dict(shots=shots,frames=at,duration=round(at/FPS,4),mood=b.get('mood') or 'playful',effects=b.get('effects',1))

# ---------------------------------------------------------------- one scene for the engine
def offset(i):return int(hashlib.sha1(i.encode()).hexdigest()[:6],16)%4000/10
def acts(s,row,l,things):
    """The acts of one line, on their words. A speaker's mouth follows the recording."""
    out=[];quiet=[a for a in l['acts'] if a['do'] not in TALK];step=min(.6,row['seconds']/(len(quiet)+1));k=0;spoke=False
    for a in l['acts']:
        x={q:v for q,v in a.items() if q not in('t','on_word')}
        if a['do'] in TALK:
            x['do']='say' if a['do']=='talk' else a['do'];x['t']=when(a,row,row['start'])
            if a['who']==l['who']:
                if spoke:continue
                spoke=True;x.update(words=[dict(w=w['text'],s=w['start'],e=w['end']) for w in row['words']],mood=a.get('mood') or l['mood']);x.pop('for',None)
            else:x.setdefault('for',round(row['seconds'],3))
        else:x['t']=when(a,row,row['start']+.06+k*step);k+=1
        out.append(x)
    if l['who']!=bd.NARRATOR and not spoke:out.insert(0,dict(who=l['who'],do='say',t=row['start'],words=[dict(w=w['text'],s=w['start'],e=w['end']) for w in row['words']],mood=l['mood']))
    for q in l['props']:
        if not any(a['who']==q['id'] and a['do'] in bd.ARRIVE for a in out):out.append(dict(who=q['id'],do='pop',t=round(max(0,row['start']-.05),3)))   # it was not there before this line
    first=min([a['t'] for a in out if a['do'] not in TALK],default=row['start']+.1)
    for i,a in enumerate(l['burst']):out.append({**{q:v for q,v in a.items() if q not in('t','on_word')},'t':when(a,row,first+.22+i*.3)})
    return out
def subjects(on,s,marks):
    out=[]
    for x in on:out+=list(s['stage']) if x=='all' else [m for m in marks if re.fullmatch(r'crowd[1-3]',m)] if x=='crowd' else [x]
    return list(dict.fromkeys(out)) or ['a']
OTHER=dict(macro='full',face='wide',mid='face',full='face',wide='mid',aerial='full');TURN=['front','low_left','right','high_right','left','low_right','high_left'];FLOW=['push','orbit_left','pull','orbit_right','rise']
def camera(s,rows,length,marks):
    """The flight: every picture of the storyboard on its word, and more pictures of the same subject where one would stand still too long."""
    keys=[]
    for l,row in zip(s['lines'],rows):
        n=len(l['camera'])
        for i,k in enumerate(l['camera']):
            t=when(k,row,row['start']+row['seconds']*i/n);keys.append({**{q:v for q,v in k.items() if q not in('t','on_word')},'on':subjects(k['on'],s,marks),'t':max(0,t)})
    keys.sort(key=lambda k:k['t'])
    if not keys:keys=[dict(on=list(s['stage'])[:1] or ['a'],size='wide',t=0,**{'from':'front'})]
    keys[0]['t']=0;out=[]
    for k in keys:
        if out and k['t']-out[-1]['t']<.5:continue
        out.append(k)
    full=[];turn=int(offset(s['id'])*10)
    for k,nxt in zip(out,[*[k['t'] for k in out[1:]],length]):
        full.append(k);gap=nxt-k['t'];extra=max(0,int(-(-gap//REACH))-1);size=k['size']
        for j in range(extra):
            size=OTHER[size] if j%2==0 else k['size'];a=TURN[(turn+len(full))%len(TURN)];a=TURN[(turn+len(full)+1)%len(TURN)] if a==full[-1]['from'] else a
            full.append(dict(on=k['on'],size=size,drift=FLOW[(turn+len(full))%len(FLOW)],t=round(k['t']+gap*(j+1)/(extra+1),3),**{'from':a}))
    return full
def unique(rows):
    seen={}
    for f in rows:seen.setdefault(f if isinstance(f,str) else keyof(f),f)
    return list(seen.values())
def shot(s,tl,v):
    """One scene without its neighbours."""
    marks=v['sets'][s['set']]['marks'];things={};out=dict(id=s['id'],set=s['set'],light=s['light'],offset=offset(s['id']),cast=[],props=[],acts=[]);faces=[]
    for who,q in s['stage'].items():
        out['cast'].append(dict(who=who,**{k:x for k,x in q.items() if k!='face'}))
        if q.get('face'):faces.append(dict(t=-1,who=who,do='face',face=q['face']))
    for q in [*s['props'],*(q for l in s['lines'] for q in l['props'])]:things[q['id']]=q
    out['props']=list(things.values())
    for l,row in zip(s['lines'],tl['rows']):out['acts']+=acts(s,row,l,things)
    out['acts']=faces+sorted(out['acts'],key=lambda a:a['t']);out['camera']=camera(s,tl['rows'],tl['length'],marks)
    fx=unique([*(s.get('fx') or []),*(f for l in s['lines'] for f in l['fx'])])
    if fx:out['fx']=fx
    for k in('look','state','ending','focus'):
        if s.get(k):out[k]=s[k]
    if s.get('crowd'):out['crowd']={'seed':int(keyof([s['set'],s['crowd']['look']])[:4],16),**s['crowd']}
    return out
def join(shots,scenes):
    """Transitions belong to two shots. Both halves are written down here, with the direction taken from the neighbour's last picture."""
    for i in range(1,len(shots)):
        q=scenes[i].get('in')
        if not q:continue
        kind=q['kind'];last=shots[i-1]['camera'][-1]['from'];d=q.get('dir') or (-1 if 'right' in last else 1);shots[i]['in']=dict(kind=kind,**({'for':q['for']} if q.get('for') and kind in BLEND else {}),**({'dir':d} if kind in('whip','wipe') else {}))
        if kind in('whip','push'):shots[i-1]['out']=dict(kind=kind,**({'dir':d} if kind=='whip' else {}))
    return shots
def engine_scene(p,tl,size,board=None):
    b=board or p['board'];v=bd.vocabulary()
    shots=join([shot(s,t,v) for s,t in zip(b['scenes'],timed(b,tl))],b['scenes']);by={s['id']:s for s in shots};out=[]
    for i,t in enumerate(tl['shots']):
        s=dict(by[t['id']],start=t['start'],end=round(t['start']+t['length'],4))
        if i==0:s.pop('in',None)
        out.append(s)
    return dict(title=p.get('title') or '',duration=tl['duration'],fps=FPS,size=size,cast={c['id']:c['outfit'] for c in b['cast']},cues=cues(tl),shots=out)
def timed(b,tl):
    """The timing of every scene of the film, also when only a few are shown."""
    by={t['id']:t for t in tl.get('all') or tl['shots']};return [by[s['id']] for s in b['scenes']]
def closure(sc,i):
    """Everything that can change a pixel of shot i, and nothing about where it sits in the film. A blended opening also shows the end of the shot before it."""
    def one(s):
        x={k:v for k,v in s.items() if k not in('start','end','id')};x['acts']=[{k:v for k,v in a.items() if k not in SOUND_ONLY} for a in s['acts']];return [x,round((s['end']-s['start'])*FPS),{c['who']:sc['cast'][c['who']] for c in s['cast']}]
    s=sc['shots'][i];q=s.get('in') or {};return [one(s),one(sc['shots'][i-1]) if i and q.get('kind') in BLEND else None]
def cues(tl):
    """One to three short words at a time, timed to the voice."""
    out=[]
    for s in tl['shots']:
        if s.get('captions') is False:continue
        ws=s['said'];i=0
        while i<len(ws):
            j=i+1
            while j<len(ws) and j-i<3 and ws[j]['line']==ws[i]['line'] and not re.search(r'[.,!?;:…—]["”’\']?$',ws[j-1]['text']) and len(' '.join(w['text'] for w in ws[i:j+1]))<=13:j+=1
            text=re.sub(r'(?<=\w)[.,;:…—]+(?=["”’\']?$)','',' '.join(w['text'] for w in ws[i:j])).strip()
            if text:out.append(dict(start=round(s['start']+ws[i]['start'],3),end=round(s['start']+ws[j-1]['end'],3),text=text,shot=s['id']))
            i=j
    for a,b in zip(out,out[1:]+[None]):
        a['end']=round(min(b['start'],a['end']+.16) if b and b['start']-a['end']>=.34 else b['start'] if b else a['end']+.2,3)
    return [c for c in out if c['end']>c['start']]
def srt(tl):
    import subtitles
    lines=[]
    for s in tl['shots']:
        for v in s['rows']:lines.append(dict(words=[dict(text=w['text'],start=s['start']+w['start'],end=s['start']+w['end']) for w in s['said'] if w['line']==v['id']]))
    return subtitles.srt(subtitles.cues_for(dict(lines=[l for l in lines if l['words']]),32)) if lines else ''
