"""Review & Revision Director, part two: turn a plain-English note into the smallest storyboard change, and show it before anything is rendered."""
from .core import *
from . import animator,brain,cast as casting,plain,scene,storyboard,voice
from .room import *
AGENT='Review & Revision Director'
def basis(p):
    """Everything a cut is made from. If this differs from a cut's saved value, that cut is out of date."""
    return keyof([p['board'],[[c['id'],c['species'],c['size'],c['look']] for c in p['cast']],{k:[v['name'],v['speed'],v['pitch'],v['fx']] for k,v in (p.get('voices') or {}).items()},p['brief']['format'],cover_text(p)])
def cover_text(p):
    o=p['packaging']['options'][p['packaging']['pick']];return o['cover_text']
def merge(old,new):
    """Keep the ids of everything that is still the same, so saved takes and notes stay attached."""
    new=copy.deepcopy(new);new['id']=old['id'];L=[dict(l) for l in old['lines']];A=[dict(a) for a in old['actions']]
    for l in new['lines']:
        m=next((x for x in L if x['text']==l['text'] and x['who']==l.get('who')),None)
        if m:l['id']=m['id'];L.remove(m)
        else:l.pop('id',None)
    for a in new['actions']:
        m=next((x for x in A if x['who']==a.get('who') and x['do']==a.get('do') and all(x.get(k)==a.get(k) for k in('to','target','enter','face','gag','item'))),None) or next((x for x in A if x['who']==a.get('who') and x['do']==a.get('do')),None)
        a.pop('id',None)
        if m:a['id']=m['id'];A.remove(m)
    return new
def shoves(a):return ('pushes ' if a['do']=='push' else 'drags ')+('the '+nice(a['target']))+(f' in from the {a["enter"]}' if a.get('enter') else '')+(f' to {nice(a["to"])}' if a.get('to') else '' if a.get('enter') else ' to its place')
SAY=dict(push=shoves,pull=shoves,slide_in_left=lambda a:'slides in from the left',slide_in_right=lambda a:'slides in from the right',close=lambda a:'closes',launch=lambda a:'blasts off',vanish=lambda a:'vanishes',fly=lambda a:f'flies to {nice(a["to"])}',move=lambda a:f'moves to {nice(a["to"])}',face=lambda a:f'looks {a["face"]}',gag=lambda a:f'shows a {a["gag"]} symbol',hold=lambda a:f'holds a {a["item"]}',turn=lambda a:f'turns {a["to"]}',look=lambda a:f'looks at {nice(a["target"])}',jump_to=lambda a:f'jumps to {nice(a["to"])}',reach=lambda a:f'reaches for {nice(a["target"])}',press=lambda a:f'presses {nice(a["target"])}',touch=lambda a:f'touches {nice(a["target"])}',fix=lambda a:f'works on {nice(a["target"])}',point=lambda a:f'points at {nice(a["target"])}',pat=lambda a:f'pats {nice(a["target"])}',blink=lambda a:f'blinks ({a["pattern"]})',on=lambda a:'turns on',off=lambda a:'turns off')
NAMES={}
def nice(x):return 'a spot on set' if isinstance(x,list) else NAMES.get(x) or (x if x in('camera',) else x).replace('_',' ')
def act(a):
    w='An effect' if a['who']=='fx' else 'A label' if a['who']=='text' else nice(a['who']);d=a['do']
    if a['who']=='fx':return f'{d} effect at {nice(a.get("target","center"))}'
    if a['who']=='text':return f'label “{a["text"]}”'
    return f'{w[:1].upper()+w[1:]} '+(SAY[d](a) if d in SAY else f'{d}s to {nice(a["to"])}' if 'to' in a else {'recoil':'jerks back','facepalm':'facepalms','fall':'falls over','settle':'lowers their arms','sleep':'falls asleep'}.get(d,d.replace('_',' ')+'s'))
def cam(c):return f'{c["frame"]} shot, {c["angle"].replace("_"," ")}, {c["move"].replace("_"," ")}'
def diff(a,b):
    """What the owner will see change in one scene, in plain words with real times."""
    out=[]
    if {k:v for k,v in a['camera'].items() if k!='on'}!={k:v for k,v in b['camera'].items() if k!='on'} or a['camera']['on']!=b['camera']['on']:out.append(f'Camera: {cam(a["camera"])} → {cam(b["camera"])}' if cam(a['camera'])!=cam(b['camera']) else 'Camera framing adjusted')
    if a['set']!=b['set'] or a['light']!=b['light']:out.append(f'Place: {a["set"]} at {a["light"]} → {b["set"]} at {b["light"]}')
    A={l['id']:l for l in a['lines']};B={l['id']:l for l in b['lines']};gone=[l for i,l in A.items() if i not in B];new=[l for i,l in B.items() if i not in A]
    for i in range(max(len(gone),len(new))):
        g,n=gone[i] if i<len(gone) else None,new[i] if i<len(new) else None;out.append(f'Line: “{g["text"]}” → “{n["text"]}”' if g and n else f'New line: “{n["text"]}”' if n else f'Line removed: “{g["text"]}”')
    for i,l in B.items():
        if i in A and l.get('pause',0)!=A[i].get('pause',0):out.append(f'Pause before “{l["text"][:28]}”: {A[i].get("pause",0):g} s → {l.get("pause",0):g} s')
    for i,l in B.items():
        if i in A and l.get('feel')!=A[i].get('feel'):out.append(f'“{l["text"][:28]}” is read {l.get("feel") or "plainly"}')
    A={x['id']:x for x in a['actions']};B={x['id']:x for x in b['actions']}
    for i,x in B.items():
        if i not in A:out.append(f'New: {act(x)} at {x["t"]:.1f} s')
        else:
            y=A[i];d=x['t']-y['t']
            if act(x)!=act(y):out.append(f'{act(y)} → {act(x)}')
            elif abs(d)>.045:out.append(f'{act(x)} {abs(d):.1f} s {"later" if d>0 else "earlier"} ({y["t"]:.1f} s → {x["t"]:.1f} s)')
            elif x.get('seconds')!=y.get('seconds'):out.append(f'{act(x)} for {x["len"] or 0:.1f} s')
    out+=[f'Removed: {act(y)}' for i,y in A.items() if i not in B]
    for k,t in(('state','Lights and doors at the start'),('fx','Ambient effects'),('sounds','Sound cues'),('transition','Transition'),('captions','Captions'),('music','Music')):
        if (raw(a,k)!=raw(b,k)):out.append(f'{t} changed')
    if {c['who']:c.get('at') for c in a['cast']}!={c['who']:c.get('at') for c in b['cast']}:out.append('Starting positions changed')
    if abs(a['length']-b['length'])>.02:out.append(f'Scene length {a["length"]:.1f} s → {b["length"]:.1f} s')
    return out
def raw(s,k):
    v=s.get(k)
    return [{x:y for x,y in q.items() if x!='t'} for q in v] if k=='sounds' else v
def compare(p,board,voices=None):
    """Exact effect of a change: which scenes need new frames, which are reused, how the timing moves."""
    global NAMES
    NAMES={c['id']:c['name'] for c in p['cast']};f=store.folder(p['id']);size=SIZES[p['brief']['format']];q=dict(p,board=board,voices=voices or p.get('voices'))
    old,new=scene.timeline(p,f),scene.timeline(q,f);so,sn=scene.engine_scene(p,old,size),scene.engine_scene(q,new,size)
    key=lambda sc_,tl:{s['id']:animator.key(e,sc_['cast'],s['frames'],size,animator.FINAL) for e,s in zip(sc_['shots'],tl['shots'])};ko,kn=key(so,old),key(sn,new);O_={s['id']:s for s in old['shots']};R_={s['id']:s for s in p['board']['shots']};rows=[]
    for s,r in zip(new['shots'],board['shots']):
        i=s['id']
        if i not in O_:rows.append(dict(id=i,n=s['n'],status='added',items=[r['purpose'] or 'New scene']+[f'“{l["text"]}”' for l in r['lines']]));continue
        d=diff(O_[i],s) if R_[i]!=r else []
        if ko[i]!=kn[i]:rows.append(dict(id=i,n=s['n'],was=O_[i]['n'],status='changed' if R_[i]!=r else 'carried',items=d or ['Timed to the new recording'] if [v['take'] for v in O_[i]['voice']]!=[v['take'] for v in s['voice']] else ['Starts from the new position, light or expression left by an earlier scene']))
        elif d:rows.append(dict(id=i,n=s['n'],was=O_[i]['n'],status='sound',items=d))
    for s in old['shots']:
        if s['id'] not in kn:rows.append(dict(id=s['id'],n=s['n'],status='removed',items=[s['purpose'] or ' '.join(l['text'] for l in s['lines'])]))
    takes=sum(not v['ready'] for s in new['shots'] for v in s['voice']);order=[s['id'] for s in new['shots'] if s['id'] in ko]!=[s['id'] for s in old['shots'] if s['id'] in kn]
    have=[i for i in kn if (f/'shots'/(kn[i]+'.mp4')).exists()];told={r['id'] for r in rows if r['status']!='sound'}   # counted against what is really rendered, so earlier edits are not forgotten
    return dict(rows=rows,reused=len(have),waiting=sum(i not in have and i not in told for i in kn),takes=takes,before=old['duration'],after=new['duration'],moved=order)
SHAPE=O('summary scenes',summary=S('what will change, one plain sentence'),scenes=L(O('scene do',scene=INT('scene number in the current film'),do=E(['change','remove','add_after']),shot=shot_shape(True)),0,12),order=L(INT(),0,40,'only if scenes should be reordered: every scene number in its new order'),voices=L(O('who',who=S('narrator or a character id'),name=E(voice.VOICES),speed=NUM('0.7 to 1.35'),pitch=NUM('0.8 to 1.45')),0,4),feels=L(O('line feel',line=S('line id'),feel=E(sc.FEELS)),0,40,'how lines are read aloud; no need to return their scenes for this'),mood=E(sc.MOODS),music_level=NUM('0 to 100'),unsupported=L(S(),0,6,'each part of the note the tools cannot do, and why, in plain words'),concept=O('',title=S(),premise=S(),hook_line=S(),cover_text=S(),payoff=S(),promise=S()))
def ask(p,ctx,text,tl):
    named=plain.scenes(text.lower(),tl);near={k for n in named for k in(n-1,n,n+1)} or {s['n'] for s in tl['shots']};row=[]
    for s,r in zip(tl['shots'],p['board']['shots']):
        t=', '.join(f'{a["who"]} {a["do"]} {a["t"]:.2f}s' for a in s['actions']);row.append(f'Scene {s["n"]} ({s["length"]:.2f} s'+(f'; actions really start at: {t}' if s['n'] in near else '')+'): '+(json.dumps(flat(r),ensure_ascii=False) if s['n'] in near else f'{r["purpose"]} | {" ".join("["+l["id"]+(", "+l["feel"] if l.get("feel") else "")+"] "+l["text"] for l in r["lines"])}'))
    sets=list(dict.fromkeys(s['set'] for s in p['board']['shots']));v=p.get('voices') or {}
    d,_=brain.ask(ctx,AGENT,HOUSE+'''
You are the Revision Director. Apply the owner's note with the smallest possible change.
- Return only scenes that must change, each with its complete data: copy every field the note does not mention exactly as it is, including line ids, cues and times.
- "at" is seconds after the cue word, or after the scene starts when there is no cue. To insert a pause, move the later actions. If a gesture must wait, give it a later "at". A longer scene follows from its actions, or from "tail".
- Spoken lines are approved words. Keep every line, its text and its id exactly as they are, unless the note itself asks for different words, a new line or a removed line. If the new picture no longer fits a line, keep the line and say so in "summary".
- When the note is about the voice, emotion or delivery, set "voices" and "feels" only, and leave "scenes" empty. Line ids are in square brackets or in the scene data; give every line in the film a feel when the note is about the whole film. Follow the story and vary the feel from line to line. The words stay.
- To show something being pushed or dragged, use push or pull on the character, not a separate move of the thing.
- A reaction needs a look first, then the face. Use reach before press when the note says "reach".
- When the scene already has a hand action on the same thing (touch, press, fix or pat), "reach for" means that action: keep it and move it, never swap it for a bare reach. A pause pushes the action later than it is now; make the scene longer if it no longer fits.
- The pictures must still show what the words say.
- Use only the listed controls. Put anything else in "unsupported" and explain it in one sentence. Never pretend.
- Fill "concept" only if the note changes the premise, title, hook, cover text or what the ending delivers.''',
     f'''Owner's note: "{text}"

Film: {p["idea"]["premise"]} Ending: {p["packaging"]["promise"]}
Cast:
{storyboard.people(p["cast"])}
Voices: '''+', '.join(f'{k}: {x["name"]} speed {x["speed"]} pitch {x["pitch"]}' for k,x in v.items())+f'''
Music: {p["board"]["music"]}, level {p["board"].get("music_level",55)}

{storyboard.places(sets)}

{acts_list()}

Current film:
'''+'\n'.join(row),SHAPE,timeout=420)
    return d
def rebuild(p,d,tl):
    """Apply the model's answer to a copy of the storyboard."""
    b=copy.deepcopy(p['board']);src=b['shots'];n=len(src);put={i+1:[s] for i,s in enumerate(src)};order=[i for i in d.get('order') or [] if isinstance(i,int) and 1<=i<=n]
    for x in d['scenes']:
        k=x['scene']
        if not 1<=k<=n:continue
        if x['do']=='remove':put[k]=[s for s in put[k] if s is not src[k-1]]
        elif x.get('shot'):
            r=unflat(x['shot'])
            if x['do']=='change':
                was=src[k-1];m=merge(was,r)
                for f in('lead','captions'):
                    if f in was:m[f]=was[f]
                for f in('lift','shift','amount','follow'):
                    if f in was['camera'] and (m['camera'].get('frame'),m['camera'].get('angle'))==(was['camera']['frame'],was['camera']['angle']):m['camera'].setdefault(f,was['camera'][f])
                put[k]=[m if s is was else s for s in put[k]]
            else:
                r.pop('id',None)
                for l in r['lines']:l.pop('id',None)
                put[k].append(r)
    seq=order if sorted(order)==list(range(1,n+1)) else range(1,n+1);b['shots']=[s for k in seq for s in put[k]]
    feels={x['line']:x['feel'] for x in d.get('feels') or []}
    for s in b['shots']:
        for l in s['lines']:
            if feels.get(l.get('id')) in sc.FEELS:l['feel']=feels[l['id']]
    if d.get('mood'):b['music']=d['mood']
    if d.get('music_level') is not None:b['music_level']=d['music_level']
    v=copy.deepcopy(p.get('voices') or {})
    for x in d.get('voices') or []:
        if x.get('who') in v:v[x['who']]=dict(voice.check(dict(v[x['who']],**{k:x[k] for k in('name','speed','pitch') if x.get(k)})),by='owner')
    return b,v
WORDS=r'\b(?:say|says|saying|said|lines?|words?|wording|dialogue|narrat\w*|scripts?|voice.?over|sentences?|rewrite|reword|rephrase|text|captions?|talks?|speaks?|tells?|joke|punchline|mention\w*|call(?:s|ed)?)\b|["“”]'
def keep_words(p,b,text):
    """The owner approved the words. Unless the note is about words, put changed lines back and tie gestures to the word at the same place."""
    if re.search(WORDS,text.lower()):return []
    old={s['id']:s for s in p['board']['shots']};put=[]
    for n,s in enumerate(b['shots']):
        o=old.get(s.get('id'))
        if not o or [(l['who'],l['text']) for l in o['lines']]==[(l.get('who'),l.get('text')) for l in s['lines']]:continue
        flat=lambda q:[w for l in q for w in str(l.get('text') or '').split()];was,new=flat(o['lines']),flat(s['lines']);s['lines']=copy.deepcopy(o['lines']);put.append(n+1)
        for a in s['actions']+s.get('sounds',[]):
            c=a.get('cue')
            if not c or c=='end' or sc.cue_index(c,was) is not None:continue
            i=sc.cue_index(c,new);k=round(i/max(1,len(new)-1)*(len(was)-1)) if i is not None and was else None
            a['cue']=sc.cue_at(was,k) if k is not None else ''
    return put
LIGHT=r'\b(?:lighting|daylight|sunlight|sunset|sunrise|dawn|dusk|morning|noon|afternoon|evening|night|midnight|day|daytime|time of day|moonlight|storm|space|(?:warm|warmer|cool|cooler|brighter|darker) light)\b'
def keep_light(p,b,text):
    """The time of day stays as it was unless the note is about it."""
    if re.search(LIGHT,text.lower()):return
    old={s['id']:s['light'] for s in p['board']['shots']}
    for s in b['shots']:s['light']=old.get(s.get('id'),s['light'])
def simple(p,text,tl):
    """Rules only: scene numbers, stage directions, timing, camera, order, voice and music notes."""
    t=text.lower().replace('’',"'");b=copy.deepcopy(p['board']);v=copy.deepcopy(p.get('voices') or {});no=[];did=[];ns=plain.scenes(t,tl);amt=plain.seconds(t)
    body=re.sub(r'^\s*(?:please\s+)?(?:in|at|for|during|on)\s+(?:the\s+)?(?:scene|shot)\s+\w+\s*[,:]?\s*','',t);body=re.sub(r'\b(?:have|make|let)\s+(?=the |a |\w+ (?:notice|look|walk|run|reach|press|wave|nod|smile|point|jump|turn|fly))','',body,1)
    idx=[n-1 for n in ns];S_=lambda i:b['shots'][i]
    m=re.search(r'(?:move|put) (?:scene|shot) (\d+) (before|after|to) (?:scene |shot )?(\d+)',t)
    if m:
        a,c=int(m[1])-1,int(m[3])-1
        if 0<=a<len(b['shots']) and 0<=c<len(b['shots']):x=b['shots'].pop(a);c-=1 if a<c else 0;b['shots'].insert(c+(m[2]=='after'),x);did.append(f'Move scene {a+1} {m[2]} scene {m[3]}')
    elif re.search(r'\b(?:delete|remove|cut|drop) (?:the )?(?:scene|shot|last scene)',t) and idx:
        if len(idx)>=len(b['shots']):raise Bad('A film needs at least one scene.')
        for i in sorted(idx,reverse=True):b['shots'].pop(i)
        did.append('Remove scene '+', '.join(map(str,ns)))
    elif re.search(r'\bvoice|narrat',t) and re.search('slow|fast|speed|high|low|deep',t):
        k=next((c['id'] for c in p['cast'] if c['name'].lower() in t and c['id'] in v),'narrator')
        if k in v:
            x=v[k];dx=dict(speed=x['speed']+(-.07 if 'slow' in t else .07 if re.search('fast|speed up',t) else 0),pitch=x['pitch']+(.08 if 'high' in t else -.08 if re.search('lower|deep',t) else 0));v[k]=dict(voice.check(dict(x,**dx)),by='owner');did.append(f'Voice of {k} adjusted')
    elif re.search(r'\bmusic\b',t):
        q=b.get('music_level',55);q=0 if re.search(r'\b(?:no|off|remove|without)\b',t) else q+20 if re.search('loud|up|more',t) else q-20 if re.search('quiet|soft|down|less|lower',t) else q;mood=next((m for m in sc.MOODS if m in t),None);b['music_level']=max(0,min(100,q));b['music']=mood or b['music'];did.append('Music changed')
    elif not idx:no.append('Name a scene, for example “In scene 3, …”.')
    else:
        for i in idx:
            s=S_(i);tls=tl['shots'][i];q=re.search(r'[“"](.+?)[”"]',text)
            f={'wide':r'\bwide\b|zoom out|wider|further back','close':r'close[- ]?up|zoom in|\bcloser\b','medium':r'\bmedium shot'};hit=next((k for k,rx in f.items() if re.search(rx,t)),None);ang=next((a for a,rx in dict(left='from the left',right='from the right',top='from above|overhead',low='from below|low angle',high='high angle',front='from the front').items() if re.search(rx,t)),None);light=next((l for l in sc.V['lights'] if re.search(rf'\b(?:make it|at|in the|set .*to)\s+{l}\b',t)),None)
            if q and re.search(r'\b(?:say|line|read|narrat|change .*to|replace)',t) and s['lines']:s['lines'][-1]=dict(s['lines'][-1],text=q[1]);s['lines'][-1].pop('id');did.append(f'New line in scene {i+1}');continue
            if hit or ang:s['camera'].update({k:x for k,x in(('frame',hit),('angle',ang)) if x});did.append(f'Camera changed in scene {i+1}')
            if light:s['light']=light;did.append(f'Light changed in scene {i+1}')
            if re.search(r'\b(?:hold|keep|make|linger|let)\b.*\b(?:longer|more)\b|\blonger\b',t):s['tail']=min(4,round(s['tail']+(amt or .5),2));s['seconds']=round(min(12,tls['length']+(amt or .5)),2) if not s['lines'] else s['seconds'];did.append(f'Hold scene {i+1} longer');continue
            if re.search(r'\b(?:shorter|tighten|trim)\b',t):s['tail']=max(0,round(s['tail']-(amt or .3),2));s['seconds']=max(0,round(s['seconds']-(amt or .3),2));did.append(f'Trim scene {i+1}');continue
            m=re.search(r'\b(later|earlier|sooner|delay)\b',t)
            if m:
                w=[c for _,c in plain.Names(s,p['cast']).find(t,'cast')];do=[k for k,rx in(plain.AIM|plain.GO|plain.SIMPLE).items() if re.search(r'\b(?:'+rx+')',t)];kinds=do or (['face','look','gag','recoil','celebrate','think','facepalm','nod','shrug'] if 'react' in t else None);d=(amt or .5)*(1 if m[1] in('later','delay') else -1)
                hit_=[a for a in s['actions'] if (not w or a['who'] in w) and (not kinds or a['do'] in kinds)]
                for a in hit_:a['at']=round(max(-3,a['at']+d),3)
                did.append(f'Retime scene {i+1}') if hit_ else no.append(f'Scene {i+1} has no matching reaction to move.');continue
            if hit or ang or light:continue
            acts,lost,end,_=plain.direct(body,s,p['cast'])
            if acts:
                who={a['who'] for a in acts};kin={a['do'] for a in acts};hands=set(sc.HANDY)|{'look','point','face'};s['actions']=[a for a in s['actions'] if a['who'] not in who or not(a['do'] in kin or a['do'] in hands or a['do'] in('walk','run','climb','jump_to','fly') and kin&{'walk','run','climb','jump_to','fly'})]+acts;s['seconds']=round(max(s['seconds'],min(12,end+.3)),2)
                for w in who:
                    if w in {c['id'] for c in p['cast']} and w not in s['camera']['on'] and len(s['camera']['on'])<3:s['camera']['on'].append(w)
                did.append(f'New action in scene {i+1}')
            no+=[f'“{x}” is not a direction the animation tools understand.' for x in lost]
    return b,v,'. '.join(did)+('.' if did else ''),no
def propose(p,ctx,text):
    """Returns a proposal the owner can read. Nothing in the film changes yet."""
    text=' '.join(str(text or '').split())
    if len(text)<3 or len(text)>1500:raise Bad('Write a note of up to 1,500 characters.')
    tl=scene.timeline(p,ctx.folder);concept={};by=brain.name()
    if brain.ready():
        ctx.note('Reading your note',.2,True);d=ask(p,ctx,text,tl);b,v=rebuild(p,d,tl);kept=keep_words(p,b,text);keep_light(p,b,text);no=d.get('unsupported') or [];say=d['summary'];concept={k:x.strip() for k,x in(d.get('concept') or {}).items() if x and x.strip()}
        b,bad=sc.board(b,p['cast'])
        if bad:
            ctx.note('Correcting the change',.6,True);d2=ask(p,ctx,text+'\nYour last answer had these problems, fix them: '+' '.join(bad[:8]),tl);b2,v2=rebuild(p,d2,tl);keep_words(p,b2,text);keep_light(p,b2,text);b2,bad2=sc.board(b2,p['cast'])
            if len(bad2)<len(bad):b,v,bad,say,no=b2,v2,bad2,d2['summary'],d2.get('unsupported') or []
        no=no+bad[:4]
        if kept:say=say.rstrip()+' The spoken lines stay as you approved them.'
    else:
        by='rules';b,v,say,no=simple(p,text,tl);b,bad=sc.board(b,p['cast']);no=no+bad[:4]
    if 'cover' in p['board']:b['cover']=p['board']['cover']
    e=compare(p,b,v);now=dict(title=p['title'],premise=p['idea']['premise'],payoff=p['idea']['payoff'],promise=p['packaging']['promise'],hook_line=p['packaging']['options'][p['packaging']['pick']]['hook_line'],cover_text=cover_text(p));concept={k:x for k,x in concept.items() if k in now and x!=now[k]}
    same=b==p['board'] and v==(p.get('voices') or {}) and not concept
    say=sc.human(say,p['cast']);no=[sc.human(x,p['cast']) for x in no]
    return dict(id=secrets.token_hex(6),text=text,summary=say if not same else 'Nothing in the film would change.',by=by,board=b,voices=v,concept=concept,unsupported=no,empty=same,base=keyof([p['board'],p.get('voices')]),at=time.time(),**e)
