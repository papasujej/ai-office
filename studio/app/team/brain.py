"""Who writes. The story generator (history.py) with the owner's own Claude login where that part is installed, the built-in library, or a model of the owner's own Ollama if it is installed already and chosen in Settings."""
from .core import *
from . import board as bd,local_ai,voice
AGENT='Story Producer'
CLAUDE=(ROOT/'team/claude.py').exists()   # without that one file, as in the copy for other people, there is no generator and nothing here can reach another computer
DEFAULT=dict(writer='claude' if CLAUDE else 'builtin',local_model='',narrator='');LIMIT=900   # seconds for one answer
def valid(k,v):return k=='writer' and v in('builtin','local',*(['claude'] if CLAUDE else [])) or k=='local_model' and isinstance(v,str) and len(v)<=120 or k=='narrator' and v in voice.narrators()
def settings():
    f=DATA/'settings.json';d={}
    if f.exists():
        with contextlib.suppress(ValueError):d=read(f)
    return {**DEFAULT,'narrator':voice.usual(),**{k:v for k,v in (d if isinstance(d,dict) else {}).items() if k in DEFAULT and (valid(k,v) or k=='narrator' and voice.retired(v))}}   # a retired narrator stays named, so that the owner recasts it
def configure(**kw):
    s=settings()
    for k,v in kw.items():
        if not valid(k,v):raise Bad('Unknown setting.')
        s[k]=v
    if 'narrator' in kw:voice.check(dict(name=s['narrator']))
    if kw.get('writer')=='local' and not status(s)['local']['ready']:raise Bad('No suitable local model answers. The built-in writer stays on.')
    atomic(DATA/'settings.json',s);return s
def status(s=None):
    """What can write now. Ollama is only asked when it was chosen, or when Settings asks what is there."""
    s=s or settings();rows=local_ai.installed();m=local_ai.pick(rows or [],s['local_model'])
    return dict(writer=s['writer'],**(dict(claude=_claude()) if CLAUDE else {}),local=dict(ready=bool(m),model=m or '',models=[r['name'] for r in rows or []],why='Ollama is not running or not installed.' if rows is None else 'Ready.' if m else 'Ollama runs, but it has no model of a suitable size.'))
def _claude():
    from . import claude
    return claude.status(True)
S_=dict(type='string')
def E(x):return dict(type='string',enum=list(x))
def L(x,lo,hi):return dict(type='array',items=x,minItems=lo,maxItems=hi)
def O(need='',**p):return dict(type='object',properties=p,required=need.split() if need else list(p),additionalProperties=False)
def shape(v):
    kinds=list(v['props']);act=O('who do',who=S_,do=E(dict.fromkeys([*v['acts'],*bd.PROP_ACTS])),to=S_,face=E(v['faces']));cam=O('',on=L(S_,1,3),size=E(v['camera']['sizes']),**{'from':E(v['camera']['angles'])})
    clause=O('words mood acts camera',words=S_,mood=E(v['moods']),speaker=S_,acts=L(act,1,3),camera=L(cam,1,2))
    scene=O('beat set light stage clauses',beat=S_,set=E(v['sets']),light=E(v['lights']),stage=L(O('who at',who=S_,at=S_),1,4),props=L(O('',id=S_,type=E(kinds),at=S_),0,4),clauses=L(clause,1,5))
    return O('',premise=S_,titles=L(O('',title=S_,hook=S_),3,3),cast=L(O('',id=S_,name=S_,role=S_,outfit=E(bd.OUTFIT['outfit']),colour=dict(type='string',pattern='^#[0-9a-fA-F]{6}$')),2,4),scenes=L(scene,4,10))
RULES='''You write one original funny cartoon short, told by a dry narrator in plain American English. 165 to 200 spoken words in all.
Order: a hook that names one impossible result, why the hero needs it, everybody laughs, a first try that fails, it gets worse, a wait, a twist that a small early detail prepared, one last picture.
Everything is invented. No real people, brands or known characters. Never state something as a fact.
Every line has one clear physical action that shows its words. Use only the names listed. "who" and "to" are cast ids, prop ids or marks. A person must be on the stage of the scene. The first title's hook is exactly the words of the first scene.'''
def to_film(d):
    """The model's answer in the format of the story library."""
    beats=[]
    for n,s in enumerate(d['scenes'],1):
        cs=[dict(words=c['words'],mood=c['mood'],speaker=c.get('speaker') if c.get('speaker') not in('',None,bd.NARRATOR) else None,set=s['set'],light=s['light'],shot=n,acts=c['acts'],props=[],camera=c['camera'],fx=[],burst=[],sound='') for c in s['clauses']]
        cs[0].update(stage={q['who']:dict(at=q['at']) for q in s['stage']},crowd=None,props=s.get('props') or []);beats.append(dict(beat=s['beat'],clauses=cs))
    t=[dict(x) for x in d['titles']];t[0]['hook']=' '.join(c['words'] for c in beats[0]['clauses'])
    return dict(id='local_'+keyof(d)[:10],shape='Written on this computer',shape_id='local',world='',premise=d['premise'],titles=t,recommended=dict(index=0,reason='The first title of the local model.'),slots={},chosen={},cast={c['id']:dict(name=c['name'],role=c['role'],outfit=dict(outfit=c['outfit'],top=c['colour'])) for c in d['cast']},planted={},facts=[],beats=beats)
def write(ctx,topic,want=''):
    """Up to three tries, each checked with the same rules as every other story. It never hands the film to another writer."""
    from . import animator,story
    s=settings();rows=local_ai.installed();m=local_ai.pick(rows or [],want or s['local_model'])
    if not m:raise Blocked('The local writing model does not answer.','Start Ollama, then press Retry. Or choose the built-in writer in Settings and start a new film.')
    v=bd.vocabulary();sets='\n'.join(f'Set {k}: marks {" ".join(x["marks"])}; things {" ".join(x["props"])}' for k,x in v['sets'].items());ask=f'Topic: {topic or "your own choice"}\n\n{sets}\nProps you may add: {", ".join(v["props"])}\nActions of people: {" ".join(v["acts"])}\nActions of things: {" ".join(bd.PROP_ACTS)}';why=[]
    with animator.heavy(ctx):   # a large model and an animation do not fit in memory together
        for n in range(3):
            ctx.note(f'{m} is writing, try {n+1} of 3',.2+.25*n,True);text=local_ai.answer(ctx,RULES,ask+('\n\nYour last answer had these mistakes. Write the whole story again without them:\n- '+'\n- '.join(why[:8]) if why else ''),shape(v),m,time.time()+LIMIT)
            try:f=to_film(json.loads(text));why=story.problems(f,v);k=len(story.script(f).split())
            except (ValueError,KeyError,TypeError,IndexError,AttributeError) as e:why=[f'The answer was not a readable story ({type(e).__name__}).'];continue
            if not why and not 90<=k<=260:why=[f'It has {k} spoken words. It must have 165 to 200.']
            if not why:return f,m
    raise Blocked(f'The local model {m} did not write a usable story in three tries. '+' '.join(why[:2]),'Press Retry, choose a larger local model, or choose the built-in writer in Settings and start a new film. No other writer was used.')
