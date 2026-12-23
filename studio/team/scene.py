"""One saved storyboard in, one exact timeline out. Preview, final render, sound, captions and export all read this, so they cannot drift apart."""
import copy,functools,math,sys
from .core import *
from . import stagecraft as sc
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
GAP=.14
def voice_of(p,who):
    v=p.get('voices') or {};return v.get(who) or v.get('narrator') or dict(name='am_michael',speed=1.0,pitch=1.0,fx='')
def take_key(p,line):
    v=voice_of(p,line['who']);return keyof(['take3',line['text'],v['name'],v['speed'],v['pitch'],v['fx']]+([line['feel']] if line.get('feel') else []))[:24]
@functools.lru_cache(4096)
def _take(path,stamp):return read(path)
def take(p,line,folder):
    """Measured words and length of a recorded line, or an honest estimate before it is recorded."""
    k=take_key(p,line);f=folder/'takes'/(k+'.json')
    if f.exists() and (folder/'takes'/(k+'.wav')).exists():
        m=_take(str(f),f.stat().st_mtime_ns);return dict(key=k,seconds=m['seconds'],words=m['words'],ready=True)
    ws=line['text'].split();n=sum(len(w)+2 for w in ws);t=0;total=len(ws)/2.9/voice_of(p,line['who'])['speed']+.12;out=[]
    for w in ws:
        d=(len(w)+2)/n*total;out.append(dict(text=w,start=round(t,3),end=round(t+d*.9,3)));t+=d
    return dict(key=k,seconds=round(total,3),words=out,ready=False)

# ---- where everyone is -------------------------------------------------------------------
def base(s,pid):
    """Where a prop of the set rests: its usual place, or where someone left it earlier."""
    if pid in (s.get('moved') or {}):return list(s['moved'][pid])
    k=sc.SETS[s['set']]['props'][pid];a=sc.V['kinds'][k['type']]['anchor'];return [k['at'][i]-a[i] for i in range(3)]
def prop_xyz(s,pid):
    st=sc.SETS[s['set']]
    if pid in st['props']:
        if pid in (s.get('moved') or {}):return [x+y for x,y in zip(s['moved'][pid],sc.V['kinds'][st['props'][pid]['type']]['anchor'])]
        return list(st['props'][pid]['at'])
    q=next((x for x in s['props'] if x['id']==pid),None)
    if not q:return None
    at=spot0(s,q);a=sc.V['kinds'][q['type']]['anchor'];k=q.get('scale',1);return [at[0]+a[0]*k,at[1]+a[1]*k,at[2]+a[2]*k]
def spot0(s,q):
    """Where an added prop rests on the floor. It never depends on itself."""
    return list(q['at']) if isinstance(q['at'],list) else stand(dict(s,props=[x for x in s['props'] if x['id']!=q['id']]),q['at'],None,{},{})
def stand(s,at,who,kinds,now):
    """Same rule the engine uses to turn a mark, prop or character name into a place to stand."""
    st=sc.SETS[s['set']]
    if isinstance(at,list):return list(at)
    if at in st['marks']:
        q=list(st['marks'][at]);on=at[3:] if at.startswith('on_') else None
        if on in (s.get('moved') or {}):q=[a+b-c for a,b,c in zip(q,s['moved'][on],base(dict(s,moved={}),on))]
        return q
    bug=who in kinds and kinds[who]['species']=='bug';w=prop_xyz(s,at)
    if w:return [w[0]+.36,w[1]+.12,w[2]+.22] if bug else [w[0]+(-.5 if w[0]>0 else .5),st['marks']['center'][1],w[2]+.45]
    if at in now and at!=who:
        q=now[at];return [q[0]+.45,q[1]+sc.height(kinds[at])*1.05,q[2]+.15] if bug else [q[0]+.75,q[1],q[2]+.05]
    return [0,0,0]
def travel(a,b,do):
    d=math.dist(a,b)
    return {'jump_to':.6,'climb':1.4,'slide':.8}.get(do) or min(4,max(.5,d/(2.2 if do=='run' else 1.05)))
COMES=1.9   # how far outside its place a thing starts when it is pushed or dragged into the picture
def shove(s,a,now,begin,kinds,props,moved,been):
    """Push or pull: the thing and the character travel together with one easing, hands on its near side. Returns where the thing ends."""
    st=sc.SETS[s['set']];w,k=a['who'],a['target'];x=props.get(k);kind=sc.V['kinds'][x['type'] if x else st['props'][k]['type']];r=kind['radius']*(x.get('scale',1) if x else 1)
    here=spot0(s,x) if x else list(moved.get(k) or base(dict(s,moved={}),k))
    usual=here if x else base(dict(s,moved={}),k);q=list(stand(s,a['to'],None,kinds,now)) if a.get('to') else list(usual)
    if isinstance(a.get('to'),str) and a['to'] in st['marks'] and math.dist(q,usual)<.8:q=list(usual)   # "under the lamp" is where the set keeps the crate, not where a person stands
    if abs(q[1]-here[1])>.5:q[1]=here[1]                                          # things stay on the floor
    p=[q[0]-COMES if a['enter']=='left' else q[0]+COMES,q[1],q[2]] if a.get('enter') else here
    way=1 if q[0]-p[0]>.2 else -1 if q[0]-p[0]<-.2 else 1 if now[w][0]<=p[0] else -1;off=-way*(r+.12+.17*sc.height(kinds[w]))*(1 if a['do']=='push' else -1);z=min(.45,r*.8+.08)
    f=lambda v:[round(v[0]+off,3),round(v[1],3),round(v[2]+z,3)];c0,c1=f(p),f(q)
    if a.get('enter') and w not in been:now[w]=begin[w]=c0;next(c for c in s['cast'] if c['who']==w)['at']=c0
    ap=0 if math.dist(now[w],c0)<.12 else travel(now[w],c0,'walk');run=min(4,max(.7,math.dist(p,q)/.95))
    if a.get('seconds'):ap=min(ap,a['seconds']*.45);run=a['seconds']-ap
    a['for']=round(ap+run,3);a['path']=dict(ap=round(ap,3),run=round(run,3),a=c0,b=c1,q=[round(v,3) for v in q],**({'p':[round(v,3) for v in p]} if a.get('enter') else {}))
    now[w]=c1;return a['path']['q']
def play(s,kinds):
    """Walk through a shot and return how it ends: places, faces, held items, prop states."""
    now={}
    for c in s['cast']:now[c['who']]=stand(s,c['at'],c['who'],kinds,now)
    begin={k:list(v) for k,v in now.items()};face={c['who']:c.get('face') for c in s['cast']};item={c['who']:c.get('item') for c in s['cast']};at={c['who']:c['at'] for c in s['cast']};glow={c['who']:c.get('state') for c in s['cast']}
    state=dict(s['state']);gone=set();props={x['id']:dict(x) for x in s['props']};moved=dict(s.get('moved') or {});went=[];been=set()
    for a in sorted(s['actions'],key=lambda a:a.get('t',a['at'])):
        w,d=a['who'],a['do']
        if w in now:
            if d in ('walk','run','jump_to','climb','slide','fly'):
                q=stand(dict(s,moved=moved,props=list(props.values())),a['to'],w,kinds,now);a['dest']=[round(x,3) for x in q];a['flat']=d=='climb' and abs(q[1]-now[w][1])<.15;a['for']=a.get('seconds') or round(travel(now[w],q,'walk' if a['flat'] else d),3);now[w]=q;at[w]=[round(x,2) for x in q] if isinstance(a['to'],list) or a['to'] not in sc.SETS[s['set']]['marks'] else a['to']
                been.add(w)
            elif d in('push','pull'):
                k=a['target'];q=shove(s,a,now,begin,kinds,props,moved,been);been.add(w);at[w]=[round(x,2) for x in now[w]]
                if k in props:props[k]['at']=q
                else:moved[k]=q
                if state.get(k)=='hidden':state.pop(k);s['state'].pop(k,None) if a.get('enter') else None
            elif d=='face':face[w]=a['face']
            elif d=='hold':item[w]=a['item']
            elif d=='drop':item[w]=None
            elif d=='sleep':face[w]='asleep'
            elif d=='vanish':gone.add(w)
            elif d=='appear':gone.discard(w)
            elif d in ('on','off'):glow[w]=d
            elif d=='blink':glow[w]=a.get('then') or a['pattern']
        elif d in ('on','steady','off'):state[w]='on' if d!='off' else 'off'
        elif d=='flicker':state[w]='flicker'
        elif d=='blink':state[w]=a.get('then') or (a['pattern'] if sc.V['patterns'][a['pattern']]['repeats'] else state.get(w,'on'))
        elif d=='open':state[w]='open'
        elif d=='close':state[w]='closed'
        elif d=='hide':state[w]='hidden'
        elif d=='pop':state[w]='on'
        elif d in('slide_in_left','slide_in_right') and state.get(w)=='hidden':state.pop(w);s['state'].pop(w,None)
        elif d=='move':went.append((w,a,stand(s,a['to'],None,kinds,now)))
    for w,a,q in went:
        # nobody ends up inside the thing they moved: it stops just ahead of them
        r=sc.V['kinds'][(sc.SETS[s['set']]['props'].get(w) or props[w])['type']]['radius'] if w in props or w in sc.SETS[s['set']]['props'] else .3
        for c,z in now.items():
            if c in gone or kinds[c]['species']=='bug' or abs(z[1]-q[1])>.3:continue
            if math.hypot(z[0]-q[0],z[2]-q[2])<r+.22:q=[z[0]+(r+.34)*(1 if begin[c][0]<=z[0] else -1),q[1],min(q[2],z[2])-.04]
        a['dest']=[round(x,3) for x in q];a['heavy']=r>=.35
        if w in props:props[w]['at']=a['dest']
        else:moved[w]=a['dest']
    return dict(begin=begin,xyz=now,at=at,face=face,item=item,glow=glow,state=state,gone=gone,props=props,moved=moved)
def arrivals(board):
    """A crate that is dragged in during scene 2 must not already stand there in scene 1. Returns {scene index: things to keep out of sight}."""
    out={};run=[]
    for i,s in enumerate(board['shots']):
        if run and (board['shots'][run[-1]]['set']!=s['set'] or s.get('later')):run=[]
        for a in s['actions']:
            k=a['target'] if a['do'] in('push','pull') and a.get('enter') else a['who'] if a['do'] in('slide_in_left','slide_in_right') else None
            if not k or k not in sc.SETS[s['set']]['props']:continue
            used=lambda q:k in q['camera']['on'] or k in q['state'] or any(k in(x['who'],x.get('target'),x.get('to')) for x in q['actions']) or any(c.get('at') in(k,'on_'+k) for c in q['cast'])
            if not any(used(board['shots'][j]) for j in run):
                for j in run:out.setdefault(j,[]).append(k)
        run.append(i)
    return out
DOWN=r'(?:climb|clamber|get|got|come|came|hop|jump|step)\w*\s+(?:back\s+)?down\b';UP=r'(?:climb|clamber)\w*\b(?!\s+(?:back\s+)?(?:down|out|in|into|off)\b)'
def spoken(s,n,kinds,before):
    """Words and picture must agree on who is up and who is on the floor."""
    out=[];here=[c for c in s['cast'] if kinds[c['who']]['species']!='bug']
    for l in s.get('lines') or []:
        t=l['text'].lower();named=[c for c in here if re.search(r'\b'+re.escape(kinds[c['who']]['name'].lower())+r'\b',t)];c=named[0] if named else here[0] if len(here)==1 else None
        if not c:continue
        w=c['who'];name=kinds[w]['name'];who=r'\b(?:he|she|it|they|'+re.escape(name.lower())+r')\b[^.!?]{0,24}?\b';start=max(stand(s,c['at'],w,kinds,{})[1],before.get(w,[0,0,0])[1]);end=s['end']['xyz'].get(w,[0,0,0])[1]
        up=any(a['who']==w and a.get('dest') and a['dest'][1]>.15 for a in s['actions'])
        if re.search(who+DOWN,t) and start<.15 and not up:out.append(dict(shot=s['id'],n=n,kind='words',text=f'The words say {name} climbs down, but {name} is already on the ground. Change the line, or put {name} up on something in the scene before.'))
        elif re.search(who+UP,t) and max(start,end)<.15 and not up:out.append(dict(shot=s['id'],n=n,kind='words',text=f'The words say {name} climbs up, but {name} stays on the ground. Change the line, or have {name} climb.'))
    return out
def resolve(board,cast):
    """Continuity: anything a shot leaves unsaid carries over from the shot before it in the same place."""
    kinds={c['id']:c for c in cast};out=[];notes=[];prev=None;hide=arrivals(board)
    for i,raw in enumerate(board['shots']):
        s=copy.deepcopy(raw);same=prev is not None and prev['set']==s['set'] and not s.get('later');e=prev['end'] if same else None
        for k in hide.get(i,[]):s['state'].setdefault(k,'hidden')
        if same and prev['light']!=s['light']:notes.append(dict(shot=s['id'],n=i+1,kind='light',text=f'The light jumps from {prev["light"]} to {s["light"]} between scenes {i} and {i+1}, in the same place.'))
        s.pop('moved',None)
        if same:
            if e['moved']:s['moved']=dict(e['moved'])
            here=[c['who'] for c in s['cast']]
            for w in e['xyz']:
                if w not in here and w not in e['gone']:s['cast'].append(dict(who=w,carried=True))
            for q in e['props'].values():
                if q['id'] not in [x['id'] for x in s['props']]:s['props'].append({k:v for k,v in q.items() if k!='state'})
            for k,v in e['state'].items():
                if k in s['state'] and s['state'][k]!=v:notes.append(dict(shot=s['id'],n=i+1,kind='state',text=f'{k} is "{v}" at the end of scene {i} but starts scene {i+1} as "{s["state"][k]}".'))
                s['state'].setdefault(k,v)
        for n,c in enumerate(s['cast']):
            w=c['who'];bug=kinds[w]['species']=='bug'
            if same and w in e['xyz']:
                was=e['xyz'][w];new=stand(s,c['at'],w,kinds,{}) if c.get('at') and not (isinstance(c['at'],str) and c['at'] in kinds) else None
                if new is None or math.dist(was,new)<.45:c['at']=e['at'][w]
                else:notes.append(dict(shot=s['id'],n=i+1,kind='jump',text=f'{kinds[w]["name"]} starts scene {i+1} somewhere new, read as a time cut.'))
                if not c.get('face') and e['face'].get(w):c['face']=e['face'][w]
                if not c.get('item') and e['item'].get(w):c['item']=e['item'][w]
                if not c.get('state') and e['glow'].get(w):c['state']=e['glow'][w]
            if not c.get('at'):c['at']=('near_lamp' if 'near_lamp' in sc.SETS[s['set']]['marks'] else [.7,1.2,.2]) if bug else ['center','right','left','far_right','far_left'][n%5]
            if c.get('item')=='none':c.pop('item')
        s['end']=play(s,kinds);notes+=spoken(s,i+1,kinds,e['xyz'] if same else {});out.append(s);prev=s
    return out,notes

# ---- time ----------------------------------------------------------------------------------
def timeline(p,folder,board=None):
    """Shot lengths come from the recorded takes. Actions hang on spoken words, so they move with the voice."""
    b=board or p['board'];shots,notes=resolve(b,p['cast']);kinds={c['id']:c for c in p['cast']};t=0;ready=True
    for n,s in enumerate(shots):
        cur=s['lead'];said=[];s['voice']=[]
        for j,l in enumerate(s['lines']):
            cur+=l.get('pause',0)+(GAP if j else 0);k=take(p,l,folder);ready&=k['ready']
            s['voice'].append(dict(id=l['id'],who=l['who'],take=k['key'],start=round(cur,3),end=round(cur+k['seconds'],3),ready=k['ready']))
            said+=[dict(text=w['text'],start=round(cur+w['start'],3),end=round(cur+w['end'],3),who=l['who'],line=l['id']) for w in k['words']];cur+=k['seconds']
        talk=said[-1]['end'] if said else 0
        for a in s['actions']+s['sounds']:
            base=0
            if a.get('cue')=='end':base=talk
            elif a.get('cue'):
                i=sc.cue_index(a['cue'],[w['text'] for w in said]);base=said[i]['start'] if i is not None else 0
            a['t']=round(max(0,base+a['at']),3)
        s['actions'].sort(key=lambda a:a['t']);s['end']=play(s,kinds);need=max(s['seconds'],1.0,cur+s['tail'] if said else 0)
        for a in s['actions']:
            if a['who']=='text':d=a['seconds']
            elif a['who']=='fx':d=.5
            elif 'for' in a:d=a['for']
            else:
                q=(sc.ACTS|sc.GLOW if a['who'] in kinds else sc.PACTS)[a['do']];d=a.get('seconds') or q['secs']
                if a['do']=='blink' and not a.get('seconds') and not sc.V['patterns'][a['pattern']]['repeats']:d=sc.V['patterns'][a['pattern']]['seconds']
            a['len']=d;need=max(need,a['t']+(d or .4)+.05)
        frames=math.ceil(round(need*FPS,3));s.update(n=n+1,start=round(t/FPS,4),frames=frames,length=round(frames/FPS,4),said=said,talk=round(talk,3));t+=frames
    return dict(shots=shots,frames=t,duration=round(t/FPS,4),notes=notes,ready=ready,music=b.get('music','playful'),music_level=b.get('music_level',55))
def engine_shot(s,nxt=None):
    """The exact scene parameters handed to the skill's engine. Nothing here depends on where the shot sits in the film."""
    cam={k:v for k,v in s['camera'].items()};who={c['who'] for c in s['cast']}
    acts=[]
    for a in s['actions']:
        if a.get('path'):
            q=a['path'];go=round(a['t']+q['ap'],3);w,k=a['who'],a['target']
            if q['ap']:acts.append({'who':w,'do':'walk','t':a['t'],'to':q['a'],'for':q['ap']})
            if q.get('p'):acts.append({'who':k,'do':'move','t':-1,'to':q['p'],'for':.01,'arc':0})
            acts+=[{'who':w,'do':'walk','t':go,'to':q['b'],'for':q['run']},{'who':w,'do':a['do'],'t':round(max(0,go-.14),3),'target':k,'for':round(q['run']+.36,3)},{'who':k,'do':'move','t':go,'to':q['q'],'for':q['run'],'arc':0}];continue
        x={k:a[k] for k in ('who','do','target','to','face','gag','pattern','then','item','text','amount') if k in a};x['t']=a['t']
        if a.get('flat'):x['do']='walk'   # nobody climbs across a level floor
        d=a.get('for') or a.get('seconds')
        if d and not (a['do'] in ('face','hold','drop','turn')):x['for']=d
        if a.get('dest'):
            x['to']=a['dest']
            if a.get('heavy'):x['arc']=0
        acts.append(x)
    e=dict(id=s['id'],set=s['set'],light=s['light'],camera=cam,cast=[{k:v for k,v in c.items() if k!='carried'} for c in s['cast']],props=[{k:v for k,v in q.items()} for q in s['props']],state=s['state'],actions=acts,fx=s['fx'],transition=s['transition'],
     words=[dict(start=w['start'],end=w['end'],who=w['who']) for w in s['said'] if w['who'] in who],offset=int(hashlib.sha1(s['id'].encode()).hexdigest()[:6],16)%4000/10)
    if s.get('moved'):e['moved']=s['moved']
    if s.get('ending'):e['ending']=s['ending']
    if nxt and nxt['transition']=='whip':e['out']='whip'
    return e
def engine_scene(p,tl,size):
    shots=[]
    for i,s in enumerate(tl['shots']):
        e=engine_shot(s,tl['shots'][i+1] if i+1<len(tl['shots']) else None);e.update(start=s['start'],end=round(s['start']+s['length'],4));shots.append(e)
    return dict(size=size,fps=FPS,duration=tl['duration'],cast={c['id']:look(c) for c in p['cast']},shots=shots,cues=cues(tl))
def look(c):return dict(species=c['species'],size=c.get('size',1),**c['look'])

# ---- captions --------------------------------------------------------------------------------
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
        for v in s['voice']:lines.append(dict(words=[dict(text=w['text'],start=s['start']+w['start'],end=s['start']+w['end']) for w in s['said'] if w['line']==v['id']]))
    return subtitles.srt(subtitles.cues_for(dict(lines=[l for l in lines if l['words']]),32)) if lines else ''
