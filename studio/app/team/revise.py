"""Review & Revision Director. Turns a plain note into the smallest change, and shows it before anything is rendered. It works by fixed rules: a note it does not understand is said to be so, never guessed at."""
from .core import *
from . import animator,scene,voice
from . import board as bd
AGENT='Review & Revision Director'
def basis(p):
    """Everything a cut is made from. If this differs from a cut's saved value, that cut is out of date."""
    return keyof([p['board'],p.get('voices'),p['brief']['format'],p['concept']['cover_text'],*([scene.chosen(p)] if scene.chosen(p) else [])])
def nice(x):return 'a spot on the set' if isinstance(x,(list,tuple)) else str(x).replace('_',' ')
def names(x):return ' and '.join(nice(y) for y in x)
def act(a):return f'{nice(a["who"])} {nice(a["do"])}'+''.join(f' {k} {nice(a[k])}' for k in('to','near','item','face') if a.get(k))+(f' on “{a["on_word"]}”' if a.get('on_word') else '')
def cam(k):return f'{k["size"]} picture of {names(k["on"])} from {nice(k["from"])}'
def diff(a,b):
    """What changes in one scene, in plain words."""
    out=[]
    if (a['set'],a['light'])!=(b['set'],b['light']):out.append(f'Place: {nice(a["set"])} in {a["light"]} light → {nice(b["set"])} in {b["light"]} light')
    A,B={l['id']:l for l in a['lines']},{l['id']:l for l in b['lines']}
    for i,l in B.items():
        o=A.get(i);short=l['text'][:32]
        if not o:out.append(f'New line: “{l["text"]}”');continue
        if o['text']!=l['text']:out.append(f'Line: “{o["text"]}” → “{l["text"]}”')
        if o['mood']!=l['mood']:out.append(f'“{short}” is read {l["mood"]} instead of {o["mood"]}')
        if o['who']!=l['who']:out.append(f'“{short}” is spoken by {l["who"]}')
        if scene.pause(o)!=scene.pause(l):out.append(f'Pause after “{short}”: {scene.pause(o):g} s → {scene.pause(l):g} s')
        for key,say,word in(('acts',act,'Action'),('camera',cam,'Camera'),('burst',act,'Effect')):
            was,now=[say(x) for x in o[key]],[say(x) for x in l[key]]
            if was!=now:out.append(f'{word}: '+(', '.join(was) or 'nothing')+' → '+(', '.join(now) or 'nothing'))
            elif o[key]!=l[key]:out.append(f'{word} details adjusted')
        if (o['props'],o['fx'],o.get('sound'))!=(l['props'],l['fx'],l.get('sound')):out.append(f'Things, air or sound on “{short}” changed')
    out+=[f'Line removed: “{l["text"]}”' for i,l in A.items() if i not in B]
    for k,t in(('stage','Starting positions'),('props','Things on the set'),('crowd','Crowd'),('state','Lights and doors at the start'),('fx','Air effects'),('in','Transition'),('ending','Ending'),('look','Signs and colours'),('focus','Focus')):
        if a.get(k)!=b.get(k):out.append(f'{t} changed')
    return out
def compare(p,board,voices=None):
    """Exact effect of a change: which scenes need new frames, which are reused, how the length moves."""
    f=store.folder(p['id']);size=SIZES[p['brief']['format']];q=dict(p,board=board,voices=voices or p['voices']);old,new=scene.timeline(p,f),scene.timeline(q,f)
    def keys(p_,tl):sc=scene.engine_scene(p_,tl,size);return {s['id']:animator.key(sc,i,size,animator.FINAL) for i,s in enumerate(tl['shots'])}
    ko,kn=keys(p,old),keys(q,new);was={s['id']:s for s in old['shots']};B={s['id']:s for s in p['board']['scenes']};rows=[]
    for s,r in zip(new['shots'],board['scenes']):
        i=s['id']
        if i not in was:rows.append(dict(id=i,n=s['n'],status='added',items=[f'“{l["text"]}”' for l in r['lines']]));continue
        d=diff(B[i],r) if B[i]!=r else []
        if ko[i]!=kn[i]:rows.append(dict(id=i,n=s['n'],was=was[i]['n'],status='changed' if d else 'carried',items=d or (['Timed to a new recording'] if [l['key'] for l in was[i]['rows']]!=[l['key'] for l in s['rows']] else ['Opens on the picture of the scene before it, which changes'])))
        elif d:rows.append(dict(id=i,n=s['n'],was=was[i]['n'],status='sound',items=d))
    rows+=[dict(id=s['id'],n=s['n'],status='removed',items=[f'“{l["text"]}”' for l in s['rows']]) for s in old['shots'] if s['id'] not in kn]
    have=[i for i in kn if (f/'shots'/(kn[i]+'.mp4')).exists()];told={r['id'] for r in rows if r['status']!='sound'}   # counted against what is really rendered
    return dict(rows=rows,reused=len(have),waiting=sum(i not in have and i not in told for i in kn),takes=sum(not l['ready'] for s in new['shots'] for l in s['rows']),before=old['duration'],after=new['duration'],moved=[i for i in kn if i in ko]!=[i for i in ko if i in kn])

# ---------------------------------------------------------------- notes in plain words
NUM=dict(one=1,two=2,three=3,four=4,five=5,six=6,seven=7,eight=8,nine=9,ten=10,eleven=11,twelve=12,first=1,second=2,third=3,fourth=4,fifth=5,sixth=6,seventh=7,eighth=8,ninth=9,tenth=10)
SIZE=['macro','face','mid','full','wide','aerial']
HELP='Say for example: “scene 3 closer”, “scene 2 at night”, “scene 4 from the left”, “longer pause after scene 5”, “scene 1 angrier”, “slower voice”, “remove scene 6”, “move scene 2 after scene 4”, or “change “old words” to “new words””.'
MOODS=dict(calm='calm(?:er|ly)?',happy='happ(?:y|ier|ily)',excited='excited|livelier|more energy',curious='curious',worried='worried|nervous',afraid='afraid|scared|frightened',sad='sad(?:der|ly)?',angry='ang(?:ry|rier|rily)',smug='smug',shocked='shocked|surprised',determined='determined|firm(?:er)?',tired='tired',funny='funn(?:y|ier)|drier|dry',disgusted='disgusted',relieved='relieved')
def numbers(t,n):
    out=[]
    for m in re.finditer(r'\bscenes?\s+((?:\d+|[a-z]+)(?:\s*(?:,|and|&|to|-)\s*(?:\d+))*)',t):
        q=[int(x) if x.isdigit() else NUM[x] for x in re.findall(r'\d+|[a-z]+',m[1]) if x.isdigit() or x in NUM]
        if len(q)==2 and re.search(r'\bto\b|-',m[1]):q=list(range(q[0],q[1]+1))
        out+=q
    for m in re.finditer(r'\b(\w+) scene\b',t):
        if m[1] in NUM:out.append(NUM[m[1]])
        elif m[1] in('last','final'):out.append(n)
    bad=[x for x in out if not 1<=x<=n]
    if bad:raise Bad(f'There is no scene {bad[0]}. This film has {n}.')
    return list(dict.fromkeys(out))
def part(text,b,v,V,directed=()):
    """One wish. Returns what was done, or None if it is not understood."""
    t=text.lower().replace('’',"'");S=b['scenes'];n=len(S)
    q=re.search(r'(?:change|replace)\s*[“"](.+?)[”"]\s*(?:to|with|into)\s*[“"](.+?)[”"]',text,re.I)
    if q:
        hit=[l for l in bd.lines(b) if q[1].lower() in l['text'].lower()]
        if not hit:raise Bad(f'No line contains “{q[1]}”.')
        if len(hit)>1:raise Bad(f'“{q[1]}” is in {len(hit)} lines. Quote more of the line.')
        l=hit[0];l['text']=re.sub(re.escape(q[1]),lambda _:q[2],l['text'],count=1,flags=re.I);said=l['text'].split()
        for a in [*l['acts'],*l['camera'],*l['burst']]:
            if a.get('on_word') and bd.cue_index(a['on_word'],said) is None:a.pop('on_word')
        return f'“{q[1]}” becomes “{q[2]}”.'
    who=numbers(t,n);pick=[S[i-1] for i in who];say='Scene'+('s ' if len(who)>1 else ' ')+', '.join(map(str,who))
    if re.search(r'\b(?:remove|delete|cut out|drop)\b',t) and who:
        if len(who)>=n:raise Bad('At least one scene must stay.')
        gone={s['id'] for s in pick};b['scenes']=[s for s in S if s['id'] not in gone];b['scenes'][0].pop('in',None);return f'{say} removed.'
    m=re.search(r'\bmove scene (\d+) (after|before) scene (\d+)',t)
    if m:
        a,z=int(m[1]),int(m[3])
        if a==z:return None
        s,to=S[a-1],S[z-1];S.remove(s);S.insert(S.index(to)+(m[2]=='after'),s);S[0].pop('in',None);return f'Scene {a} moves {m[2]} scene {z}.'
    m=re.search(r'\b(slower|faster)\b',t)
    if m and re.search(r'voice|narrator|speak|talk|read',t):
        if any(l['id'] in directed for l in bd.lines(b)):raise Bad('This film uses chosen takes. Change the reading in Voice Studio or choose the ordinary reading before changing speed.')
        k=.93 if m[1]=='slower' else 1.07
        for x in v.values():x['speed']=round(min(1.35,max(.7,x['speed']*k)),2)
        return f'Every line is spoken {m[1]}.'
    m=re.search(r'\b(playful|tender|gentle|curious|tense|grand) music|music (?:more )?(playful|tender|gentle|curious|tense|grand)\b',t)
    if m:b['mood']=m[1] or m[2];return f'The music becomes {b["mood"]}.'
    if re.search(r'\bcaptions?\b',t) and re.search(r'\b(?:off|on|no|without|with)\b',t):b['captions']=not re.search(r'\b(?:off|no|without)\b',t);return 'Captions '+('on.' if b['captions'] else 'off.')
    if not who:return None
    done=[]
    m=re.search(r'\b(longer|shorter|no) pause|pause (longer|shorter)|\bpause\b',t)
    if m:
        w=m[1] or m[2] or 'longer';x=re.search(r'(\d*\.?\d+)\s*(?:s\b|sec)',t)
        for s in pick:l=s['lines'][-1];l['pause']=0 if w=='no' else round(min(3,max(0,float(x[1]) if x else scene.pause(l)+(.4 if w=='longer' else -.2))),2)
        done.append('the pause after it changes')
    step=-1 if re.search(r'\bcloser|zoom in|close[- ]?up|tighter\b',t) else 1 if re.search(r'\bwider|further|farther|zoom out|step back\b',t) else 0
    if step:
        for s in pick:
            for l in s['lines']:
                for k in l['camera']:k['size']=SIZE[min(4,max(0,SIZE.index(k['size'])+step))] if k['size'] in SIZE else k['size']
        done.append('the camera goes '+('closer' if step<0 else 'wider'))
    m=re.search(r'\bfrom (?:the |a )?(low|high|left|right|front)(?: angle)?(?:[ -](left|right))?',t)
    if m:
        a='_'.join(x for x in m.groups() if x)
        if a not in V['camera']['angles']:raise Bad(f'The camera has no angle “{a.replace("_"," ")}”.')
        for s in pick:
            for l in s['lines']:
                for k in l['camera']:k['from']=a
        done.append(f'the camera looks from {nice(a)}')
    m=re.search(r'\b(?:at|in|with|by) (?:the |a )?('+'|'.join(V['lights'])+r')\b',t)
    if m:
        for s in pick:s['light']=m[1]
        done.append(f'the light becomes {m[1]}')
    for mood,words in MOODS.items():
        if mood in V['moods'] and re.search(rf'\b(?:{words})\b',t):
            if any(l['id'] in directed for s in pick for l in s['lines']):raise Bad('This scene uses a chosen take. Change its feeling in Voice Studio and choose a new take.')
            for s in pick:
                for l in s['lines']:l['mood']=mood
            done.append(f'it is read {mood}');break
    return f'{say}: '+', '.join(done)+'.' if done else None
def propose(p,text):
    """Read a note. Nothing is applied and nothing is rendered here."""
    text=' '.join(str(text or '').split())
    if not 3<=len(text)<=600:raise Bad('Write your note in 3 to 600 characters.')
    b,v=copy.deepcopy(p['board']),copy.deepcopy(p['voices']);V=bd.vocabulary();done=[];lost=[]
    directed={l['id'] for l in bd.lines(p['board']) if scene.reading(p,l)}
    for x in [x.strip(' .;') for x in re.split(r'[;\n]|(?<=[a-z0-9”"])\.\s+(?![”"])',text) if x.strip(' .;')]:
        r=part(x,b,v,V,directed);(done if r else lost).append(r or x)
    if not done:raise Bad('I do not understand that note, so nothing was changed. '+HELP)
    clean,bad=bd.check(b,V)
    if bad:raise Bad('That change does not work. '+' '.join(bad[:3]))
    return dict(id=secrets.token_hex(6),text=text,summary=' '.join(done),by='rules',board=clean,voices=v,unsupported=lost,empty=clean==p['board'] and v==p['voices'],base=keyof([p['board'],p['voices']]),at=time.time(),**compare(p,clean,v))
