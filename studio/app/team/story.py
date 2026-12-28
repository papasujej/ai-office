"""Story Producer. The built-in writer: finished original stories that need no thinking model. A story becomes a storyboard here, and one that needs something the engine cannot draw yet is named, never bent to fit."""
import functools,importlib.util
from .core import *
from . import board as bd,voice
AGENT='Story Producer'
SAMPLE=ROOT/'stories/sample.py'
STOP=set('a an and are as at be by do does for from how in into is it its me my of on or that the their them they this to was we what when where who why will with you your about make film video story short cartoon funny one some'.split())
def source():return STORIES if STORIES.exists() else SAMPLE
@functools.lru_cache(4)
def _module(path,stamp):
    q=importlib.util.spec_from_file_location('story_library',path);m=importlib.util.module_from_spec(q);q.loader.exec_module(m);return m
def module():f=source();return _module(str(f),f.stat().st_mtime_ns)
def _fill(x,pick):
    if isinstance(x,str):return re.sub(r'\{(\w+)\}',lambda m:str(pick.get(m[1],m[0])),x)
    return [_fill(y,pick) for y in x] if isinstance(x,list) else {k:_fill(v,pick) for k,v in x.items()} if isinstance(x,dict) else x
def films():m=module();return m.stories() if hasattr(m,'stories') else [_fill(f,f['chosen']) for f in m.FILMS]
def film(i,**choices):
    """One story with its names and colours filled in."""
    m=module();row=next((f for f in films() if f['id']==i),None)
    if not row:raise Bad('That story is not in the library.')
    for k,v in choices.items():
        o=(row['slots'].get(k) or {}).get('options') or []
        if v not in [x[0] if isinstance(x,(list,tuple)) else x for x in o]:raise Bad(f'“{str(v)[:40]}” is not one of the choices for {k}.')
    if hasattr(m,'stories'):return m.stories(i,**choices)
    raw=next(f for f in m.FILMS if f['id']==i);return _fill(raw,{**raw['chosen'],**choices})
def words(t):return [w for w in bd.words(t) if len(w)>2 and w not in STOP]
def stem(w):return re.sub(r'(?:ies|es|s|ing|ed)$','',w) if len(w)>4 else w
def script(f):return ' '.join(c['words'] for b in f['beats'] for c in b['clauses'])

# ---------------------------------------------------------------- a story becomes a storyboard
def rehook(f,text):
    """Another opening: its words are spread over the same first pictures. Actions tied to a word that is gone fall back to an even rhythm."""
    c=f['beats'][0]['clauses'];ws=text.split();n=[max(1,len(x['words'].split())) for x in c];at=0
    if len(ws)<len(c):raise Bad('This opening is too short for its pictures.')
    for i,x in enumerate(c):
        left=len(c)-i-1;want=len(ws)-at if not left else max(1,min(len(ws)-at-left,round((len(ws)-at)*n[i]/sum(n[i:]))))
        if left:want=min(range(1,len(ws)-at-left+1),key=lambda k:abs(k-want)-(2.5 if ws[at+k-1][-1] in '.!?' else 1.5 if ws[at+k-1][-1]==',' else 0))
        x['words']=' '.join(ws[at:at+want]);at+=want;said=x['words'].split()
        for a in [*x['acts'],*x['camera'],*x['burst']]:
            if a.get('on_word') and bd.cue_index(a['on_word'],said) is None:a.pop('on_word')
    return f
def place(x,s,things,v):
    """Where a mark, a thing or a person of this scene is, or None if that is not known before the film runs."""
    m=(v['sets'].get(s['set'],{}).get('marks') or {}).get(x)
    if m:return [m['at'][0],m['at'][1]+(.8 if m['at'][1]<.5 else 0),m['at'][2]]
    q=s['stage'].get(x) or things.get(x)
    if not q or not isinstance(q.get('at'),str) or q['at']==x:return None
    p=place(q['at'],s,things,v);o=q.get('off') or [0,0,0];return p and [p[0]+o[0],p[1]+o[1]+(.6 if x in s['stage'] else 0),p[2]+o[2]]
def spoken(t):
    """The words of a speaker without the marks around them. A quotation inside the words stays whole."""
    n=len(re.findall('["“”]',t));return t if n%2==0 and not(n==2 and t[0] in '"“' and t[-1] in '"”') else t.strip('"“”')
def rename(c,old,new):
    """Give one name another name everywhere in a line, also inside “name.R”."""
    n=lambda x:new+x[len(old):] if isinstance(x,str) and (x==old or x.startswith(old+'.')) else x
    for a in [*c['acts'],*c['camera'],*c['burst']]:
        for k in('who','to','item','at','near'):
            if k in a:a[k]=n(a[k])
        if isinstance(a.get('on'),list):a['on']=[n(x) for x in a['on']]
    for q in c['props']:
        if 'at' in q:q['at']=n(q['at'])
def sides(f):
    """A person called “left” or “right” would be mistaken for a direction, so the person gets a longer name."""
    for old in [i for i in f['cast'] if i in('left','right')]:
        new=old+'_one';f['cast']={new if i==old else i:c for i,c in f['cast'].items()}
        for b in f['beats']:
            for c in b['clauses']:
                rename(c,old,new)
                if c.get('stage'):c['stage']={new if i==old else i:q for i,q in c['stage'].items()}
                if c.get('speaker')==old:c['speaker']=new
    return f
def convert(f,v):
    """Library format to storyboard. Nothing is checked here: board.check decides."""
    f=sides(copy.deepcopy(f));scenes=[];last=None;n=0
    for b in f['beats']:
        for c in b['clauses']:
            if last is None or c['shot']!=last:
                last=c['shot'];stage={}
                for who,q in (c.get('stage') or {}).items():
                    q=dict(q)
                    if q.get('pose') in v['faces'] and q['pose'] not in v['acts']:q['face']=q.pop('pose')
                    stage[who]={k:x for k,x in q.items() if x is not None}
                s=dict(id=f's{len(scenes)+1:02d}',beat=b['beat'],set=c['set'],light=c['light'],stage=stage,props=[],lines=[],fx=[]);scenes.append(s);placed={};first=True
                for k in('crowd','look','state'):
                    if c.get(k):s[k]=copy.deepcopy(c[k])
            place_=v['sets'].get(c['set'],{});marks=list(place_.get('marks',{}))
            for q in c['props']:   # a thing with the name of a mark or of a part of the set gets its own name, and everything in this line that means the thing follows
                old=q['id']
                if old in marks or old in(place_.get('props') or {}):
                    for x in c['props']:
                        if x.get('at')==old and x is not q:x['at']=old+'_thing'
                    q['id']=old+'_thing';rename(c,old,old+'_thing')
            for a in c['acts']:   # somebody who walks in has a place to walk to
                if a['do']=='enter' and a['who'] in f['cast'] and a['who'] not in s['stage']:
                    used={q.get('at') for q in s['stage'].values()};s['stage'][a['who']]=dict(at=a['to'] if a.get('to') in marks else next((m for m in 'abcd' if m in marks and m not in used),'a'))
            new=[]
            for q in c['props']:
                q=dict(q)
                if 'at' not in q:continue   # already in the scene
                if q['at']=='sky':q['at']=[0,14,-14]   # the same point that the engine calls sky
                if q['id'] in placed and placed[q['id']]!=q:   # the same thing again at another place: a second copy takes over, and the first one leaves
                    old=q['id'];k=2
                    while f'{old}_{k}' in placed:k+=1
                    q['id']=f'{old}_{k}'
                    rename(c,old,q['id'])
                    c['acts'].append(dict(who=old,do='hide'))
                elif q['id'] in placed:continue
                placed[q['id']]=dict(q);(s['props'] if first else new).append(q)
            for x in c['burst']:   # a burst beside something: the engine takes a point, so the shift is worked out here
                if x.get('off'):
                    spot=place(x.get('at'),s,placed,v)
                    if spot:x['at']=[round(a+b,3) for a,b in zip(spot,x.pop('off'))]
            n+=1;s['lines'].append(dict(id=f'l{n:02d}',who=c.get('speaker') or bd.NARRATOR,text=spoken(c['words']) if c.get('speaker') else c['words'],mood=c['mood'],**({'pause':c['pause']} if c.get('pause') else {}),acts=[dict(a) for a in c['acts']],props=new,camera=[dict(k) for k in c['camera']],burst=[dict(x) for x in c['burst']],fx=list(c.get('fx') or []),sound=c.get('sound') or ''));first=False
    for i,s in enumerate(scenes[1:],1):   # flowing changes instead of hard cuts, the same every time
        same=s['set']==scenes[i-1]['set'];s['in']=dict(kind=(['whip','push'] if same else ['dissolve','whip','wipe'])[i%(2 if same else 3)])
    if scenes:scenes[-1]['ending']=f.get('ending') or 'iris'
    return dict(cast=[dict(id=i,**{k:c.get(k) for k in('name','role','outfit')},**({'of':c['of']} if c.get('of') else {})) for i,c in f['cast'].items()],scenes=scenes,captions=True,mood=f.get('mood') or 'playful',cover=dict(scene=scenes[0]['id']) if scenes else {})
def problems(f,v=None):return bd.check(convert(copy.deepcopy(f),v or bd.vocabulary()),v)[1]
def shelf():
    """Every story, and what the engine still lacks for it."""
    v=bd.vocabulary();return _shelf(str(source()),source().stat().st_mtime_ns,keyof(v))
@functools.lru_cache(4)
def _shelf(path,stamp,vk):
    v=bd.vocabulary();out=[]
    for f in films():
        bad=problems(f,v);sets=sorted({c['set'] for b in f['beats'] for c in b['clauses']});kinds={q['type'] for b in f['beats'] for c in b['clauses'] for q in c['props']}
        out.append(dict(id=f['id'],title=f['titles'][f['recommended']['index']]['title'],premise=f['premise'],shape=f['shape'],world=f['world'],test=f['shape_id']=='test',seconds=round(len(script(f).split())/3.3),ready=not bad,lacks=dict(sets=[s for s in sets if s not in v['sets']],props=sorted(k for k in kinds if k not in v['props']),other=[] if [s for s in sets if s not in v['sets']] else bad[:3]),slots={k:[o[0] if isinstance(o,(list,tuple)) else o for o in s['options']] for k,s in f['slots'].items()}))
    return out
def match(topic,rows,used=()):
    """(rows that really fit, best first; topic words that no chosen story uses)"""
    want=list(dict.fromkeys(stem(w) for w in words(topic)));by={f['id']:f for f in films()};out=[]
    for r in rows:
        f=by[r['id']];near={stem(w) for w in words(' '.join([f['premise'],f['world'],f['id'].replace('_',' '),*[t['title'] for t in f['titles']],*[c['role'] for c in f['cast'].values()]]))};far={stem(w) for w in words(script(f))};hit=[w for w in want if w in near];also=[w for w in want if w not in near and w in far]
        if hit or not want:out.append((len(hit)*3+len(also)-(.5 if r['id'] in used else 0),r,[w for w in want if w not in hit+also]))
    out.sort(key=lambda x:-x[0]);return out
def cover_words(title):
    ws=re.sub(r'^(?:The|A|An) ','',title).rstrip('.!').split();out=''
    for w in ws:
        if len(out)+len(w)+1>44:break
        out=(out+' '+w).strip()
    return re.sub(r'(?: (?:a|an|the|of|in|on|to|and|that|who|with|for))+$','',out,flags=re.I) or title[:28]
def concept(f,pick,note='',**more):
    o=f['titles'][pick];tags=['#shorts','#cartoon','#animation','#comedy','#storytime']
    return dict(story=f['id'],choices={k:(x[0] if isinstance(x,(list,tuple)) else x) for k,x in f['chosen'].items()},options=[dict(title=t['title'],hook=t['hook']) for t in f['titles']],pick=pick,recommended=dict(f['recommended']),title=o['title'],hook=o['hook'],cover_text=cover_words(o['title']),description=f['premise']+' An original animated story.',hashtags=tags,premise=f['premise'],payoff=(f.get('planted') or {}).get('pays_off',''),cast=[dict(id=i,name=c['name'],role=c['role']) for i,c in f['cast'].items()],beats=[dict(beat=b['beat'].replace('_',' '),text=' '.join(c['words'] for c in b['clauses'])) for b in f['beats']],claims=[dict(claim=x['line'],verdict=x.get('verdict') or 'not checked',note=x.get('note','')) for x in f.get('facts') or []],note=note,**more)
def inputs(p):b=p['brief'];return [{**{k:b.get(k) for k in('topic','story','choices','writer','model','skip')},**{k:b[k] for k in('heart','history','reel') if b.get(k)}}]   # “heart” is only in films of the former generator
def run(p,ctx):
    """Find a finished story for the topic, or have one written if the owner chose that."""
    b=p['brief']
    if b.get('reel'):
        from . import reels
        c=reels.concept(b['reel']);return dict(concept=c,writer=dict(by='supplied',model=''),title=c['title']),'Your script is ready to read.'
    if b.get('writer')=='claude':
        from . import brain
        if not brain.CLAUDE:raise Blocked('This copy has no story generator.','Choose a story from the library.')
        if not b.get('history'):raise Blocked('This draft was made for the former story generator, which is gone.','Start a new story on the first page.')
        from . import history
        c=history.write(p,ctx);return dict(concept=c,writer=dict(by='claude',model=''),title=c['title']),f'Claude wrote “{c["title"]}”.'
    ctx.note('Looking for a story',.2,True)
    if b.get('writer')=='local':
        from . import brain
        f,model=brain.write(ctx,b.get('topic') or '',b.get('model') or '');return dict(concept=concept(f,f['recommended']['index'],f'Written by {model} on {host.HERE}.',film=f),writer=dict(by='local',model=model),title=f['titles'][f['recommended']['index']]['title']),f'{model} wrote “{f["titles"][0]["title"]}”.'
    rows=shelf();used={(q.get('concept') or {}).get('story') for q in store.all() if q['id']!=p['id']}
    if b.get('story'):
        r=next((r for r in rows if r['id']==b['story']),None)
        if not r:raise Blocked('That story is not in the library any more.','Start a new film and choose another story.')
        if not r['ready']:raise Blocked(f'“{r["title"]}” cannot be animated yet. '+lack(r),'Choose another story, or wait until the engine has these parts.')
        note='You chose this story.'
    else:
        ready=[r for r in rows if r['ready'] and r['id'] not in (b.get('skip') or [])];hits=match(b.get('topic') or '',ready,used)
        if not ready:raise Blocked('No other story in the library can be animated yet.' if b.get('skip') else 'No story in the library can be animated yet.','The engine needs more sets and things. Open Library to see what is missing.')
        if not hits:raise Blocked(f'The built-in library has no story about “{textwrap_(b["topic"])}”.','Pick a story from the Library, leave the topic empty, or turn on a local writing model in Settings if one is installed.')
        _,r,left=hits[0]
        note=('The nearest story in the library. These words of your topic are not in it: '+', '.join(left)+'.') if left else 'This story fits your topic.' if b.get('topic') else 'The next story that you have not used yet.' if r['id'] not in used else 'You have used every ready story, so this one repeats.'
    f=film(r['id'],**(b.get('choices') or {}));c=concept(f,f['recommended']['index'],note);return dict(concept=c,writer=dict(by='builtin',model=''),title=c['title']),f'“{c["title"]}”. {note}'
def textwrap_(t):t=' '.join(str(t).split());return t if len(t)<=80 else t[:79]+'…'
def lack(r):
    m=r['lacks'];return ' '.join(x for x in('Missing sets: '+', '.join(m['sets'])+'.' if m['sets'] else '','Missing things: '+', '.join(m['props'])+'.' if m['props'] else '',' '.join(m['other'])) if x)
def board_inputs(p):
    c=p['concept'];return [{**{k:c.get(k) for k in('story','choices','hook','film')},**{k:c[k] for k in('script','board','reel') if c.get(k)}}]
def _cast_voices(s,narrator):
    """In a dialogue everybody who speaks has a voice of their own. One that is missing stops the film."""
    rows=(s or {}).get('voices') or {}
    if narrator in rows.values():raise Blocked(f'The narrator you chose, {voice.label(dict(name=narrator))}, already speaks for {next(k for k,n in rows.items() if n==narrator).title()} in this story.','Choose another narrator in Settings, then press Retry. Or write another story.')
    try:return {who:voice.check(dict(name=n)) for who,n in rows.items()}
    except Bad as e:raise Blocked(str(e),'Put that voice back, then press Retry.')
def board(p,ctx):
    c=p['concept'];v=bd.vocabulary();s=c.get('script');mine=p.get('voices') or {};reel=c.get('reel');first={**({bd.NARRATOR:voice.check(dict(name=reel['voice']))} if reel else voice.choose()),**{k:x for k,x in mine.items() if k==bd.NARRATOR}};first={**first,**_cast_voices(s,first[bd.NARRATOR]['name'])}   # checked before Claude is asked
    if reel:from . import reels
    done=reels.supplied(c) if reel else None
    if done:f=done
    elif s:
        from . import shots
        f=shots.scenes(c,ctx)
    else:f=copy.deepcopy(c.get('film') or film(c['story'],**c['choices']))
    if not s and c['hook']!=' '.join(x['words'] for x in f['beats'][0]['clauses']):f=rehook(f,c['hook'])
    b,bad=bd.check(f if done else convert(f,v),v)
    if bad:raise Blocked('This story cannot be animated yet. '+' '.join(bad[:4]),'Choose another story, or wait until the engine has these parts.')
    return dict(board=b,voices={**first,**{k:x for k,x in mine.items() if k==bd.NARRATOR or k in [x['id'] for x in b['cast']]}}),f'{len(b["scenes"])} scenes, {len(bd.lines(b))} lines, {sum(len(l["camera"]) for l in bd.lines(b))} camera pictures.'
