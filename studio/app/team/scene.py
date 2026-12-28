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
SAY='VoiceStudio 0.6.3, VoxCPM2 8bit, 1'   # who read a directed passage before 27 December 2026. The name stays, so that those takes are still found
GOOGLE='Google 1'
def spoken(text,said):
    """The words as the voice gets them, with the owner's other spellings."""
    for a,b in sorted((said or {}).items(),key=lambda x:-len(x[0])):text=re.sub(r'(?<!\w)'+re.escape(a)+r'(?!\w)',lambda m:b,text,flags=re.I)
    return text
def master_key(v,text,u):
    """Everything that decides how one directed reading sounds."""
    if u.get('how')=='import':return keyof(['import1',u['own'],text])[:24]   # a file the owner brought belongs to its words, whoever is cast
    return keyof(['say6',GOOGLE if v['name'][:3] in('gg_','gf_') else SAY,v['name'],v.get('stamp') or '',text,spoken(text,u.get('said')),u['mood'],u['how'],u.get('own') or '',u['seed']])[:24]
def chosen(p):
    """The readings the owner chose: [[lines, take]]. Empty for a film that nobody directed, which keeps every earlier key as it was."""
    return [[q['lines'],q['use']] for q in (p.get('studio') or {}).get('passages') or [] if q.get('use')]
def passage(rows,ids):
    """Read the current script in its own order. A passage cannot speak for a second character."""
    ids=set(ids)
    found=[l for l in rows if l['id'] in ids]
    return [l for l in found if l['who']==found[0]['who']]
def reading(p,line):
    """The chosen reading this line belongs to, with all its lines, or None. The lines are cut from one recording."""
    i=line.get('id');mine=min(((ids,u) for ids,u in chosen(p) if i in ids),key=lambda x:len(x[0]),default=None) if i and p.get('board') else None
    if not mine:return None
    rows=passage(bd.lines(p['board']),mine[0])
    if not rows or line['who']!=rows[0]['who']:return None
    v=voice_of(p,line['who']);text=' '.join(l['text'] for l in rows);t=master_key(v,text,mine[1]);at=0;keys={};out=[]
    for l in rows:n=len(l['text'].split());k=keyof(['line6',t,at,n])[:24];keys[l['id']]=k;out.append((k,l['text'],n));at+=n
    return dict(t=t,key=keys[i],text=text,voice=v,use=mine[1],rows=out)
def take_key(p,line):
    r=reading(p,line)
    if r:return r['key']
    v=voice_of(p,line['who']);return keyof(['take5',line['text'],line.get('mood') or 'calm',{k:v.get(k) for k in('name','speed','pitch','fx')},v.get('stamp') or ''])[:24]
@functools.lru_cache(4096)
def _take(path,stamp):return read(path)
PACE=dict(gg=2.7,gf=2.2,vx=3.6,fl=2.1,fl_mika=3.3,fl_andres=2.35)
def pace(name):
    """Words a second of a narrator, measured on finished readings."""
    return PACE.get(name) or PACE.get(name[:2],2.9)
def take(p,line,folder):
    """Measured words and length of a recorded line, or an honest estimate before it is recorded."""
    k=take_key(p,line);f=folder/'takes'/(k+'.json')
    if f.exists() and (folder/'takes'/(k+'.wav')).exists():
        m=_take(str(f),f.stat().st_mtime_ns);return dict(key=k,seconds=m['seconds'],words=m['words'],ready=True,tail=m.get('tail',0))
    ws=line['text'].split();n=sum(len(w)+2 for w in ws);t=0;v=voice_of(p,line['who']);total=len(ws)/pace(v['name'])/v['speed']+.12;out=[]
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
            k=take(p,l,folder);r=reading(p,l);rows.append(dict(**({'take':r['t']} if r else {}),**({'speaker':True} if l.get('speaker') else {}),id=l['id'],who=l['who'],text=l['text'],key=k['key'],ready=k['ready'],start=round(t,3),seconds=k['seconds'],words=[dict(text=w['text'],start=round(t+w['start'],3),end=round(t+w['end'],3),line=l['id']) for w in k['words']]));t+=k['seconds']+max(0,pause(l)-k.get('tail',0))
        t+=(1.0 if s.get('ending') else .5) if n==last else 0;f=max(24,int(-(-t*FPS//1)));shots.append(dict(id=s['id'],n=n+1,start=round(at/FPS,4),length=round(f/FPS,4),frames=f,rows=rows,said=[w for r in rows for w in r['words']],captions=b.get('captions',True)));at+=f
    tl=dict(shots=shots,frames=at,duration=round(at/FPS,4),mood=b.get('mood') or 'playful',effects=b.get('effects',1));reel=(p.get('concept') or {}).get('reel') or {}
    if reel.get('closing'):tl['closing']=reel['closing']   # words that stand on the last picture after the voice has ended
    return dict(tl,headline=reel['headline'],headline_top=reel.get('headline_at')=='top') if reel.get('headline') else tl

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
    if s.get('directed'):return out   # a picture that is held on purpose stays held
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
    for k in('look','state','ending','focus','directed'):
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
def halves(text):
    """A short text on two lines of about the same length."""
    ws=text.split();k=min(range(1,len(ws)+1),key=lambda k:max(len(' '.join(ws[:k])),len(' '.join(ws[k:]))));return '\n'.join(x for x in(' '.join(ws[:k]),' '.join(ws[k:])) if x)
WEAK=set("a an the this that these those my your his her its our their of to in on at by for from with off into onto over under as than and or but nor so if when while because who which what how why is are was were be been am has have had do does did can could will would shall should may might must not no he she they we i very ang ng mga sa si ni kay na at ay para kung".split())
def phrases(ws):
    """Word counts of the captions of one sentence part. One or two words each, up to four short ones where fewer would leave a fragment such as “friend in”."""
    n=len(ws);best=[0]+[None]*n;back=[0]*(n+1)
    for i in range(n):
        for j in range(i+1,min(n,i+4)+1):
            text=' '.join(ws[i:j]);k=j-i
            if k>1 and len(text)>(16 if k<4 else 14):break
            low=[re.sub(r'\W','',w.lower()) for w in ws[i:j]];c=(0 if len(text)>7 else 1.5) if k==1 else (0,.3 if WEAK&set(low) else .8,1.1)[k-2]+(.4 if len(text)>13 else 0)
            if j<n:c+=3 if low[-1] in WEAK else .4 if low[-1] in('it','you') else 0
            if best[j] is None or best[i]+c<best[j]:best[j]=best[i]+c;back[j]=i
    out=[]
    while n:out.insert(0,n-back[n]);n=back[n]
    return out
def cues(tl):
    """A few short words at a time, grouped by meaning and timed to the voice."""
    out=[];opens=set()
    for s in tl['shots']:
        if s.get('captions') is False:continue
        ws=s['said'];i=0
        while i<len(ws):
            if i==0 or ws[i]['line']!=ws[i-1]['line'] or re.search(r'[.!?…]["”’\']?$',ws[i-1]['text']):opens.add((s['id'],round(s['start']+ws[i]['start'],3)))
            e=i+1
            while e<len(ws) and ws[e]['line']==ws[i]['line'] and not re.search(r'[.,!?;:…—]["”’\']?$',ws[e-1]['text']):e+=1
            for k in phrases([w['text'] for w in ws[i:e]]):
                j=i+k;text=re.sub(r'(?<=\w)[.,;:…—]+(?=["”’\']?$)','',' '.join(w['text'] for w in ws[i:j])).strip()
                if text:out.append(dict(start=round(s['start']+ws[i]['start'],3),end=round(s['start']+ws[j-1]['end'],3),text=text,shot=s['id']))
                i=j
    for a,b in zip(out,out[1:]+[None]):
        a['end']=round(min(b['start'],a['end']+.16) if b and b['start']-a['end']>=.34 else b['start'] if b else a['end']+.2,3)
    out=[c for c in out if c['end']>c['start']]
    if tl.get('headline') and out:   # the opening headline takes the place of the first captions for about two seconds. It has already popped in on the very first frame, and it stays to the end of a sentence that ends soon, never leaving half of one
        cut=next((c['start'] for c in out if 1.9<=c['start']<=3.8 and (c['shot'],c['start']) in opens),1.9);later=[c for c in out if c['start']>=cut];out=[dict(start=-.2,end=later[0]['start'] if later else out[-1]['end'],text=halves(tl['headline']),shot=out[0]['shot'],**({'top':True} if tl.get('headline_top') else {})),*later]
    if tl.get('closing') and out and tl['shots'][-1]['id']==(tl.get('all') or tl['shots'])[-1]['id']:
        a=round(out[-1]['end']+.3,3)
        if tl['duration']-a>=1:out.append(dict(start=a,end=tl['duration'],text=halves(tl['closing']),shot=tl['shots'][-1]['id'],top=True))
    return out
def srt(tl):
    import subtitles
    lines=[]
    for s in tl['shots']:
        for v in s['rows']:lines.append(dict(words=[dict(text=w['text'],start=s['start']+w['start'],end=s['start']+w['end']) for w in s['said'] if w['line']==v['id']]))
    return subtitles.srt(subtitles.cues_for(dict(lines=[l for l in lines if l['words']]),32)) if lines else ''
