"""The storyboard: what a film may contain. Every name is checked against the engine's own list, so an unknown one stops here with a clear message and is never drawn wrong."""
import difflib,functools
from .core import *
from . import skill
# What the engine's contract allows beside the lists it exports itself
CROWDS='town western office casino rich workers farm lab police school harbor kitchen prison old toga'.split()
DOING='watch cheer chat work shock laugh panic walk queue gamble dance sleep'.split()
OUTFIT=dict(outfit='overalls suit trench lab toga hoodie vest pilot school tee dress uniform apron'.split(),hat='cap fedora hardhat straw pilot beanie tophat laurel flatcap bowler gendarme'.split(),hairStyle='hair bald bun long pigtails curly spiky'.split(),glasses='goggles aviator round'.split())
PLAIN_NAME=dict(hairStyle='hair style',glasses='kind of glasses')
COLOURS='top pants shoes tie shirt trim hatCol hair band skin'.split();FLAGS='kid laurel'.split();EITHER='beard moustache'.split()   # a colour, or simply true
TALK=['say','shout','sing','talk','whisper'];MOVE='walk run sneak enter exit chase flee'.split();ITEM='put give throw'.split()
PERSON_MORE='talk sing chase flee pet take'.split()
PROP_ACTS='pop drop_in slide_in fly_in hide shake rattle spin move slide toss fall tilt turn grow shrink rise sink launch drop float swing roll open close on off flicker blink bounce hit'.split()
ARRIVE='pop drop_in slide_in fly_in'.split()
NAMED='up down left right sky away front camera action'.split();PARTS='L R B head face eyes mouth hat chest hip feet'.split()
STATES='on off open hidden'.split();MIX=['cut','dissolve','whip','wipe','push','iris'];ENDINGS=['iris','fade'];MUSIC='playful tender gentle curious tense grand'.split()
MOST=dict(scenes=40,lines=24,cast=6,stage=6,acts=10,props=12,keys=6,burst=6,fx=4,crowd=24)
NARRATOR='narrator'

def words(t):return re.findall(r"[a-z0-9']+",str(t).lower().replace('’',"'").replace('-',' '))
def cue_index(cue,said):
    """Position of the first word of `cue` inside the spoken words, or None."""
    c,flat=words(cue),[]
    for i,w in enumerate(said):flat+=[(x,i) for x in words(w)]
    for i in range(len(flat)-len(c)+1):
        if c and all(flat[i+k][0]==c[k] for k in range(len(c))):return flat[i][1]
    return None
def vocabulary():
    """The engine's own list of sets, marks, props and acts, read once per engine build. Nothing is drawn, and the page needs this list to open. So if the graphics chip cannot be used, the list is read without it."""
    f=DATA/'vocabulary'/f'{skill.stamp()[:24]}.json'
    if not f.exists():
        from . import animator
        ask=lambda gpu:animator.engine(Bare(DATA/'engine'),dict(mode='vocabulary',size=[270,480],fps=FPS,gpu=gpu))
        try:rows=ask(skill.gpu())
        except Blocked:
            if skill.gpu()=='software':raise
            rows=ask('software')
        v=next((r['data'] for r in rows if r['event']=='vocabulary'),None)
        if not v or not v.get('sets') or not v.get('props'):raise Blocked('The animation engine gave no list of sets and props.','Build the engine again, then press Retry.')
        atomic(f,v)
    return _load(str(f),f.stat().st_mtime_ns)
@functools.lru_cache(4)
def _load(f,_):
    v=read(f);v['acts']=[a for a in v['acts'] if a!='faceless'];v['acts']+=[a for a in PERSON_MORE if a not in v['acts']];return v

def states(S,i):
    """How a thing that belongs to a set can be at the start of a scene. A newer engine names the states of its own things, such as water that stands “low” or “high”."""
    return list(dict.fromkeys([*STATES,*((S.get('states') or {}).get(i) or [])]))
def newid(used):
    while True:
        i='s'+secrets.token_hex(3)
        if i not in used:used.add(i);return i
class Check:
    """Collects what is wrong, always with the place and the nearest valid names."""
    def __init__(self,v):self.v=v;self.bad=[];self.at=''
    def say(self,text):self.bad.append((self.at+': ' if self.at else '')+text)
    def one(self,x,names,what):
        if x in names:return x
        near=difflib.get_close_matches(str(x),[str(n) for n in names],4,.5) or [str(n) for n in names][:12];self.say(f'“{str(x)[:40]}” is not a known {what}. '+('Nearest: ' if len(near)<=4 else 'Use one of: ')+', '.join(near)+'.');return None
    def num(self,x,lo,hi,what):
        if type(x) in(int,float) and x==x and lo<=x<=hi:return x
        self.say(f'{what} must be a number from {lo} to {hi}.');return None
    def point(self,x,what):
        if isinstance(x,(list,tuple)) and len(x)==3 and all(type(n) in(int,float) and abs(n)<200 for n in x):return list(x)
        self.say(f'{what} needs three numbers.');return None
    def text(self,x,n,what):
        if x is None:return ''
        if not isinstance(x,str):self.say(f'{what} must be text.');return ''
        return ' '.join(x.split())[:n]
def colour(x):return isinstance(x,str) and bool(re.fullmatch('#[0-9a-fA-F]{6}',x))
def plain(x,depth=0):
    """Extra settings of a prop: small, simple values only."""
    if isinstance(x,str):return len(x)<=200
    if isinstance(x,(bool,int,float)) or x is None:return True
    return depth<2 and isinstance(x,(list,tuple)) and len(x)<=12 and all(plain(y,depth+1) for y in x)
def outfits(v):
    """What people can wear: (choices, colours, flags). A newer engine adds its own in the vocabulary under “outfits”, each with a list of names, “colour” or “flag”. An engine that says nothing keeps the lists above, because it would draw an unknown name as a plain shirt without a word."""
    e=v.get('outfits') or {};pick={k:list(dict.fromkeys([*OUTFIT.get(k,[]),*(e.get(k) if isinstance(e.get(k),list) else [])])) for k in dict.fromkeys([*OUTFIT,*(k for k,x in e.items() if isinstance(x,list) and x)])}
    return pick,list(dict.fromkeys([*COLOURS,*(k for k,x in e.items() if x=='colour')])),list(dict.fromkeys([*FLAGS,*(k for k,x in e.items() if x=='flag')]))
def outfit(c,o,who):
    if not isinstance(o,dict):c.say(f'{who} needs an outfit.');return {}
    out={};pick,colours,flags=outfits(c.v)
    for k,x in o.items():
        if x in(None,'',False):continue
        if k in pick:x=c.one(x,pick[k],f'{PLAIN_NAME.get(k,k)} for {who}')
        elif k in colours or k in EITHER and x is not True:
            if not colour(x):c.say(f'{who}: {k} must be a colour such as #c0392b.');x=None
        elif k in flags or k in EITHER:x=True
        elif k=='build':x={a:n for a in('w','h','leg') if isinstance(x,dict) and a in x and (n:=c.num(x[a],.5,1.8,f'{who}, build {a}')) is not None}
        else:c.say(f'{who}: the engine has no outfit setting “{k}”.');x=None
        if x is not None:out[k]=x
    return out
def mark(c,x,S,people,props):
    """Where something stands: a mark, a prop, a hand or a point."""
    if isinstance(x,(list,tuple)):return c.point(x,'A place')
    if isinstance(x,str) and '.' in x and x.split('.')[0] in people and x.split('.')[1] in('L','R','B'):return x
    return c.one(x,[*S['marks'],*props],'mark in this set')
def target(c,x,S,people,props,what='target'):
    if isinstance(x,(list,tuple)):return c.point(x,'A target')
    if isinstance(x,str) and x.count('.')==1 and x.split('.')[0] in people:return x if c.one(x.split('.')[1],PARTS,'body part') else None
    return c.one(x,[*people,*props,*S['marks'],*NAMED,'crowd'],what)
def act(c,a,S,people,props):
    if not isinstance(a,dict):c.say('An action is not readable.');return None
    who,do=a.get('who'),a.get('do');n=len(c.bad);out=dict(who=who,do=do)
    if who=='fx':c.one(do,c.v['bursts'],'burst')
    elif who in props:c.one(do,PROP_ACTS,f'action for the thing “{who}”')
    elif who in people or who in('all','crowd'):c.one(do,[*c.v['acts'],'face'],'action for a person')
    else:c.say(f'“{str(who)[:30]}” does something but is not in this scene. Here: {", ".join([*people,*props]) or "nobody"}.')
    for k,x in a.items():
        if k in('who','do') or x is None:continue
        if k=='near':out[k]=c.num(x,0,20,'The distance to stop at')
        elif k in('to','at') and (who!='fx' or k=='at'):out[k]=target(c,x,S,people,props)
        elif k=='from' and do in('enter','exit'):out[k]=c.one(x,['left','right',*S['marks']],'side')
        elif k=='item':out[k]=c.one(x,props,'thing in this scene')
        elif k=='hand':out[k]=c.one(x,['L','R','B'],'hand')
        elif k=='face':out[k]=c.one(x,c.v['faces'],'face')
        elif k=='mood':out[k]=c.one(x,c.v['moods'],'mood')
        elif k=='on_word':out[k]=str(x)[:40]
        elif k=='t':out[k]=c.num(x,-3,20,'The time of an action')
        elif k in('for','speed','amount','size','n','times','height','dir'):
            if k=='dir' and isinstance(x,(list,tuple,str)):out[k]=x if plain(x) else c.say('A direction is not readable.')
            else:out[k]=c.num(x,-1000,1000,f'“{k}” of an action')
        elif k=='axis':out[k]=c.one(x,['x','y','z'],'axis')
        elif k=='color':out[k]=x if colour(x) else c.say('The colour of a burst must look like #c0392b.')
        elif k in('sound','silent') and plain(x):out[k]=x
        else:c.say(f'The action {who} {do} has an unknown setting “{k}”.')
    if do in ITEM and who in people and not a.get('item'):c.say(f'{who} {do}: say which thing, with “item”.')
    return out if len(c.bad)==n else None
def key(c,k,S,people,props):
    if not isinstance(k,dict):c.say('A camera picture is not readable.');return None
    n=len(c.bad);C=c.v['camera'];on=k.get('on') or [];on=[on] if isinstance(on,str) else list(on)[:6];out=dict(on=[c.one(x,[*people,*props,*S['marks'],'crowd','all'],'subject for the camera') for x in on],size=c.one(k.get('size','mid'),C['sizes'],'picture size'),**{'from':c.one(k.get('from','front'),C['angles'],'camera angle')})
    if not on:c.say('A camera picture needs a subject.')
    if k.get('drift'):out['drift']=c.one(k['drift'],C['drifts'],'camera drift')
    for x,lo,hi in(('move',.05,3),('shift',-2,2),('lift',-60,60),('turn',-180,180),('roll',-15,15),('zoom',.3,3),('blur',0,3),('t',-3,20)):
        if k.get(x) is not None:out[x]=c.num(k[x],lo,hi,f'Camera {x}')
    if k.get('on_word'):out['on_word']=str(k['on_word'])[:40]
    for x in k:
        if x not in(*out,'on_word','drift'):c.say(f'The camera has no setting “{x}”.')
    return out if len(c.bad)==n else None
def fx(c,x):
    if isinstance(x,str):return c.one(x,c.v['fx'],'air effect')
    if isinstance(x,dict) and c.one(x.get('kind'),c.v['fx'],'air effect') and set(x)<={'kind','at','amount','size','color'} and all(plain(y) for y in x.values()):return dict(x)
    c.say('An air effect is not readable.');return None
def prop(c,p,S,people,known):
    if not isinstance(p,dict) or not re.fullmatch(r'[A-Za-z]\w{0,31}',str(p.get('id') or '')):c.say('Every thing needs a short id.');return None
    i=p['id'];n=len(c.bad);t=p.get('type') or (known.get(i) or {}).get('type')
    if i in people:c.say(f'“{i}” is both a person and a thing.')
    c.one(t,c.v['props'],f'kind of thing (used for “{i}”)');out=dict(id=i,type=t)
    for k,x in p.items():
        if k in('id','type') or x is None:continue
        if k=='at':out[k]=mark(c,x,S,people,[y for y in [*S['props'],*known] if y!=i])
        elif k=='off':out[k]=c.point(x,f'The shift of “{i}”')
        elif k=='state':out[k]=c.one(x,STATES,'state')
        elif k=='turn':out[k]=c.num(x,-720,720,f'The turn of “{i}”')
        elif k=='size':out[k]=c.num(x,.1,8,f'The size of “{i}”')
        elif plain(x) and re.fullmatch(r'\w{1,24}',k):out[k]=x
        else:c.say(f'“{i}” has an unreadable setting “{str(k)[:24]}”.')
    if 'at' not in out and i not in known:c.say(f'“{i}” has no place. Give it a mark, a thing to stand on, or a hand.')
    if i in S['marks'] or i in S['props']:c.say(f'“{i}” is already the name of something in this set. Choose another id.')
    return out if len(c.bad)==n else None
def scene(c,s,cast,used):
    """One scene: a set, who stands where, and the spoken lines with everything that happens on them."""
    if not isinstance(s,dict):c.say('is not readable.');return None
    V=c.v;i=s.get('id');i=i if isinstance(i,str) and re.fullmatch(r'\w{1,24}',i) and i not in used else newid(used);used.add(i)
    if not c.one(s.get('set'),V['sets'],'set'):return None
    S=V['sets'][s['set']];light=c.one(s.get('light'),V['lights'],'light');stage={}
    raw=s.get('stage') or {}
    if len(raw)>MOST['stage']:c.say(f'At most {MOST["stage"]} characters fit in one scene.')
    for who,q in raw.items():
        if who not in cast:c.one(who,cast,'character of this film');continue
        q=q if isinstance(q,dict) else dict(at=q);out={}
        for k,x in q.items():
            if x in(None,''):continue
            if k=='at':out[k]=c.point(x,'A place') if isinstance(x,(list,tuple)) else c.one(x,S['marks'],'mark in this set')
            elif k=='pose':out[k]=c.one(x,V['acts'],'pose')
            elif k=='face':out[k]=c.one(x,V['faces'],'face')
            elif k=='front':out[k]=bool(x)
            elif k=='look':out[k]=x
            elif k=='off':out[k]=c.point(x,'A shift')
            elif k in('size','seat','yaw'):out[k]=c.num(x,-360,360,f'{who}, {k}')
            else:c.say(f'{who} has an unknown setting “{k}”.')
        if 'at' not in out:c.say(f'{who} needs a mark to stand on.')
        stage[who]=out
    people=list(stage);things={};lines=[];state={}
    for p in s.get('props') or []:
        q=prop(c,p,S,people,things)
        if q:things[q['id']]=q
    for who,q in stage.items():
        if 'look' in q:q['look']=target(c,q['look'],S,people,[*S['props'],*things])
    base=dict(things)
    for l in s.get('lines') or []:
        if not isinstance(l,dict):c.say('A line is not readable.');continue
        text=c.text(l.get('text'),600,'A line')
        if not text:c.say('A line has no words.')
        who=l.get('who') or NARRATOR
        if who!=NARRATOR and who not in people:c.say(f'“{str(who)[:30]}” speaks but is not in this scene.')
        new=[]
        for p in l.get('props') or []:
            q=prop(c,p,S,people,things)
            if q:
                if q['id'] in things and 'at' not in q:continue   # only named again because the line uses it
                things[q['id']]=q;new.append(q)
        here=[*S['props'],*things]
        row=dict(id=l['id'] if isinstance(l.get('id'),str) and re.fullmatch(r'\w{1,24}',l['id']) and l['id'] not in used else newid(used),who=who,text=text,mood=c.one(l.get('mood') or 'calm',V['moods'],'mood'));used.add(row['id'])
        if l.get('pause') is not None:row['pause']=c.num(l['pause'],0,3,'A pause')
        row['acts']=[x for a in (l.get('acts') or [])[:MOST['acts']] if (x:=act(c,a,S,people,here))];row['props']=new
        row['camera']=[x for k in (l.get('camera') or [])[:MOST['keys']] if (x:=key(c,k,S,people,here))]
        row['burst']=[x for a in (l.get('burst') or [])[:MOST['burst']] if (x:=act(c,dict(a,who='fx'),S,people,here))]
        row['fx']=[x for f in (l.get('fx') or [])[:MOST['fx']] if (x:=fx(c,f))]
        said=text.split()
        for x in [*row['acts'],*row['camera'],*row['burst']]:
            if x.get('on_word') and cue_index(x['on_word'],said) is None:c.say(f'“{x["on_word"]}” is not a word of the line “{text[:50]}”.')
        if l.get('sound'):row['sound']=c.text(l['sound'],120,'A sound')
        if l.get('speaker'):row['speaker']=True   # this line is heard through a public loudspeaker
        lines.append(row)
    if not lines:c.say('has no line. Every scene needs spoken words.')
    if len(lines)>MOST['lines']:c.say(f'has {len(lines)} lines. Use at most {MOST["lines"]}.')
    out=dict(id=i,beat=c.text(s.get('beat'),24,'The beat'),set=s['set'],light=light,stage=stage,props=list(base.values()),lines=lines)
    k=s.get('look') or {}
    if k:
        g={a:c.text(b,40,'A sign') for a,b in (k.get('signs') or {}).items() if c.one(a,S['signs'],'sign in this set')};pal={a:b for a,b in (k.get('pal') or {}).items() if colour(b) or c.say('A set colour must look like #c0392b.')};out['look']={a:b for a,b in(('signs',g),('pal',pal)) if b}
    w=s.get('crowd')
    if w:
        q=dict(n=c.num(w.get('n',6),1,MOST['crowd'],'The size of the crowd'),look=c.one(w.get('look','town'),CROWDS,'kind of crowd'),doing=c.one(w.get('doing','watch'),DOING,'thing for a crowd to do'))
        if w.get('at'):q['at']=w['at'] if isinstance(w['at'],str) and any(m.startswith(w['at']) for m in S['marks']) else c.one(w['at'],S['marks'],'mark in this set')
        if w.get('face'):q['face']=c.one(w['face'],V['faces'],'face')
        if w.get('seed') is not None:q['seed']=c.num(w['seed'],0,1e6,'The crowd number')
        if w.get('marks'):q['marks']=[c.one(m,S['marks'],'mark in this set') for m in w['marks']]
        out['crowd']=q
    for a,b in (s.get('state') or {}).items():
        if c.one(a,S['props'],'thing built into this set') and c.one(b,states(S,a),f'state for “{a}”'):state[a]=b
    if state:out['state']=state
    if s.get('fx'):out['fx']=[x for f in s['fx'][:MOST['fx']] if (x:=fx(c,f))]
    if s.get('in'):
        q=s['in'] if isinstance(s['in'],dict) else dict(kind=s['in']);out['in']=dict(kind=c.one(q.get('kind'),MIX,'transition'),**({'for':c.num(q['for'],.1,1.5,'A transition')} if q.get('for') is not None else {}),**({'dir':1 if q['dir']>=0 else -1} if type(q.get('dir')) in(int,float) else {}))
    if s.get('ending'):out['ending']=c.one(s['ending'],ENDINGS,'ending')
    if s.get('focus'):out['focus']='deep'
    if s.get('directed'):out['directed']=True   # its pictures were timed by the director, so nothing is added to them
    for k in s:
        if k not in('id','beat','set','light','stage','props','lines','look','crowd','state','fx','in','ending','focus','directed'):c.say(f'has an unknown setting “{str(k)[:24]}”.')
    return out
def check(raw,v=None):
    """(clean storyboard, problems). Nothing is quietly replaced: a problem has to be solved before the film goes on."""
    c=Check(v or vocabulary());used=set()
    if not isinstance(raw,dict):return None,['The storyboard is not readable.']
    out=dict(cast=[],scenes=[]);ids=[];people=0
    for x in (raw.get('cast') or [])[:20]:
        i=str((x or {}).get('id') or '')
        if not re.fullmatch(r'[a-z]\w{0,23}',i) or i in ids or i in(NARRATOR,'all','crowd','fx',*NAMED):c.say(f'The character id “{i[:24]}” cannot be used.');continue
        name=c.text(x.get('name'),40,'A name') or i.title();ids.append(i);of=x.get('of');of=of if of in ids[:-1] else None;people+=not of;out['cast'].append(dict(id=i,name=name,role=c.text(x.get('role'),160,'A role'),outfit=outfit(c,x.get('outfit'),name),**({'of':of} if of else {})))   # “of”: the same person at another age, with another outfit
    if people>MOST['cast']:c.say(f'A film has at most {MOST["cast"]} main characters.')
    rows=raw.get('scenes') or []
    if not rows:c.say('The storyboard has no scenes.')
    if len(rows)>MOST['scenes']:c.say(f'The storyboard has {len(rows)} scenes. Use at most {MOST["scenes"]}.')
    for n,s in enumerate(rows[:MOST['scenes']],1):
        c.at=f'Scene {n}';q=scene(c,s,ids,used)
        if q:out['scenes'].append(q)
    c.at='';out['captions']=raw.get('captions') is not False;out['mood']=c.one(raw.get('mood') or 'playful',MUSIC,'music mood')
    if raw.get('effects') is not None:out['effects']=c.num(raw['effects'],0,2,'The loudness of effects')
    q=raw.get('cover') or {};sid=[s['id'] for s in out['scenes']];w=dict(scene=q.get('scene') if q.get('scene') in sid else sid[0] if sid else None)
    if q.get('at') is not None:w['at']=c.num(q['at'],0,60,'The cover moment')
    if q.get('place') is not None:w['place']=c.one(q['place'],['top','bottom'],'place for the cover text')
    out['cover']=w;return out,c.bad
def valid(raw,where='The storyboard'):
    b,bad=check(raw)
    if bad:raise Bad(f'{where} cannot be used. '+' '.join(bad[:4])+(f' And {len(bad)-4} more.' if len(bad)>4 else ''))
    return b
def lines(b):return [l for s in b['scenes'] for l in s['lines']]
def listing(v):
    """Everything the engine can show, in words for a model."""
    return ['Places, with their marks and the things built into them:\n'+'\n'.join(f'- {k}: {s.get("doc","")} Marks: {" ".join(m for m in s["marks"] if not m.startswith("crowd"))}. Built in: {" ".join(s["props"])}.'+(' States: '+'; '.join(f'{i} = {" or ".join(x)}' for i,x in s['states'].items())+'.' if s.get('states') else '') for k,s in v['sets'].items()),
     'Things you may add:\n'+'\n'.join(f'- {k}: {x["doc"].split(";")[0][:90]}' for k,x in v['props'].items()),
     'What people can do: '+' '.join(v['acts']),'What things can do: '+' '.join(PROP_ACTS),'Sign slots of the places, for "signs":\n'+'\n'.join(f'- {k}: {" ".join(s["signs"])}' for k,s in v['sets'].items() if s.get('signs'))]
