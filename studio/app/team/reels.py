"""Filipino Reels for the owner's Facebook page. The owner supplies the script, and its words are never changed here. A film from here takes the same road as every other one: the owner approves the concept, then the exact cut, and posts it by hand."""
from .core import *
PAGE='your page'
USUAL='gf_achird'   # until the owner has listened and chosen. Their earlier choice, Andres, belonged to an engine that is gone
WORDS=(12,260)
FEEL=dict(warm='calm',sad='sad',light='funny')
KEYS={'title','script','people','cover_text','headline','post','hashtags','claims','voice','feeling','premise','payoff','board'}

def ready():
    from . import voice
    return bool(voice.filipinos())
def options():
    """What the page needs for its form, or None where no Filipino narrator is installed."""
    from . import scene,voice
    return dict(page=PAGE,usual=USUAL,words=list(WORDS),rate={v:scene.pace(v) for v in voice.filipinos()}) if ready() else None
def paragraphs(text):
    """The spoken paragraphs. A number in front of a paragraph is only there to count, so it is not spoken."""
    rows=[re.sub(r'^\s*\d{1,2}[.)]\s+','',' '.join(x.split())) for x in re.split(r'\n\s*\n' if re.search(r'\n\s*\n',text.strip()) else r'\n',text)]
    return [x for x in rows if x]
def sentences(x):return re.split(r'(?<=[.!?…])\s+(?=\S)',x)
def fit(ps,rows):
    """The storyboard's lines under the paragraph they belong to. A sentence may be split into shorter lines, but every word stays, in its order. None when they differ."""
    out=[];rows=list(rows)
    for x in ps:
        here=[]
        while rows and ' '.join(l['text'] for l in here)!=x:here.append(rows.pop(0))
        if ' '.join(l['text'] for l in here)!=x:return None
        out.append(here)
    return None if rows else out
def part(i,n,x):
    if i==0:return 'Hook'
    if i==n-1:return 'Ending'
    return 'Open loop' if len(sentences(x))==1 and x.endswith('?') else f'Part {i+1}'
def _text(r,k,most,least=0,name=''):
    x=r.get(k)
    if x is None:x=''
    if not isinstance(x,str):raise Bad('That reel was not understood.')
    x=' '.join(x.split())
    if not least<=len(x)<=most:raise Bad(f'The {name or k} needs {least} to {most} characters.' if least else f'The {name or k} can have at most {most} characters.')
    return x
def _people(x):
    """“Name, who they are”, one person on each line."""
    rows=x if isinstance(x,list) else [y for y in str(x or '').splitlines() if y.strip()];out=[]
    for i,y in enumerate(rows[:6],1):
        n,_,role=(y.partition(',') if isinstance(y,str) else (str((y or {}).get('name') or ''),'',str((y or {}).get('role') or '')))
        n,role=' '.join(n.split())[:40],' '.join(role.split())[:160]
        if n:out.append(dict(id=f'p{i}',name=n,role=role or 'a person in this story'))
    return out
def _claims(x):
    out=[]
    for y in (x or [])[:40] if isinstance(x,list) else [z for z in str(x or '').splitlines() if z.strip()][:40]:
        if isinstance(y,str):
            links=re.findall(r'https?://\S+',y);said=' '.join(re.sub(r'https?://\S+','',y).split()).strip(' -–—:');y=dict(claim=said or 'A source for this script.',verdict='given by you, not checked here',sources=links)
        if not isinstance(y,dict) or not isinstance(y.get('claim'),str) or not all(isinstance(u,str) and re.match(r'https?://',u) for u in y.get('sources') or []):raise Bad('A source was not understood. Write one on each line, with its link.')
        out.append(dict(claim=y['claim'][:400],verdict=str(y.get('verdict') or 'not checked')[:80],note=str(y.get('note') or '')[:500],sources=[u[:500] for u in (y.get('sources') or [])[:6]]))
    return out
def clean(r):
    """The owner's reel, checked before anything is saved."""
    from . import board as bd,voice
    if not isinstance(r,dict) or not set(r)<=KEYS or not isinstance(r.get('script'),str) or len(r['script'])>6000:raise Bad('That reel was not understood.')
    ps=paragraphs(r['script']);n=sum(len(x.split()) for x in ps)
    if not WORDS[0]<=n<=WORDS[1]:raise Bad(f'The script has {n} words. A reel needs {WORDS[0]} to {WORDS[1]}.')
    out=dict(title=_text(r,'title',90,3),script=ps,cover_text=_text(r,'cover_text',40,0,'text on the cover'),headline=_text(r,'headline',40,0,'opening headline'),post=_text(r,'post',900,0,'post text'),premise=_text(r,'premise',400),payoff=_text(r,'payoff',400),people=_people(r.get('people')),claims=_claims(r.get('claims')))
    t=r.get('hashtags') or [];out['hashtags']=['#'+x for x in (re.sub(r'\W','',str(y)) for y in (t if isinstance(t,list) else str(t).split())[:8]) if x]
    out['voice']=r.get('voice') or USUAL;out['feeling']=r.get('feeling') or 'warm'
    if out['voice'] not in voice.filipinos():raise Bad('Choose one of the Filipino narrators.')
    if out['feeling'] not in FEEL:raise Bad('Choose one of the feelings.')
    if r.get('board') is not None:
        out['board']=bd.valid(r['board'])
        if fit(ps,bd.lines(out['board'])) is None:raise Bad('The storyboard does not say the script word for word.')
        out['people']=[{k:x[k] for k in('id','name','role')} for x in out['board']['cast'] if not x.get('of')]
    if not out['people']:raise Bad('Write who is in the pictures, one person on each line.')
    return out
def concept(r):
    """The supplied words in the shape that every later step reads. No model writes or changes anything."""
    from . import board as bd,history,scene
    ps=r['script'];ready=fit(ps,bd.lines(r['board'])) if r.get('board') else None;parts=[];n=0
    for i,x in enumerate(ps):
        rows=[]
        for l in ready[i] if ready else [dict(text=s,mood='curious' if s.endswith('?') else FEEL[r['feeling']],pause=.4 if s.endswith('?') else .25) for s in sentences(x)]:n+=1;rows.append(dict(n=n,who=bd.NARRATOR,text=l['text'],mood=l['mood'],pause=l.get('pause',.25)))
        parts.append(dict(part=part(i,len(ps),x),lines=rows))
    first=parts[0]['lines'][0]['text']
    c=dict(story='reel',choices={},options=[dict(title=r['title'],hook=first)],pick=0,recommended=dict(index=0,reason=''),title=r['title'],hook=first,cover_text=r['cover_text'] or ' '.join(first.split()[:4]).upper()[:40],description=r['post'],hashtags=r['hashtags'],premise=r['premise'] or ps[0],payoff=r['payoff'],cast=r['people'],claims=r['claims'],
     note='Your own script, word for word.'+(' Its storyboard is ready.' if r.get('board') else ' Claude plans the pictures after you approve it.'),script=dict(style='reel',telling='narration',rate=scene.pace(r['voice']),voices={},parts=parts),reel=dict(page=PAGE,voice=r['voice'],headline=r['headline']))
    if r.get('board'):c['board']=r['board']
    return history.beats(c)
def supplied(c):
    """The storyboard that came with the script, as long as it still says every word of it."""
    from . import board as bd
    b=c.get('board');return copy.deepcopy(b) if b and [l['text'] for l in bd.lines(b)]==[l['text'] for q in c['script']['parts'] for l in q['lines']] else None
def headline(p):return ((p.get('concept') or {}).get('reel') or {}).get('headline') or ''
def is_reel(p):return bool((p.get('brief') or {}).get('reel'))
def posting(p):
    c=p['concept'];return f'FACEBOOK PAGE\n{c["reel"]["page"]}\n\nPOST\n{c["description"]}\n{" ".join(c["hashtags"])}\n\nWORDS ON THE COVER\n{c["cover_text"]}\n\nFILM\n{c["title"]}\n\nPost it yourself. This studio never publishes.\n'
