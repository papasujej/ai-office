"""The built-in writer: every story at every length, topics, the owner's own scripts and concepts written by hand. No model, no voices, no rendering. About a minute."""
import copy,json,random,re,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from tests.common import CONCEPT,SCRIPT,isolate,ok,refused,done
D=isolate('stories')
from team import brain,cast,host,producer as P,room,scene,stories,storyboard,storyteller as T
from team import stagecraft as sc
from team.core import *
brain.configure(claude=False)
class Ctx:
    folder=D
    def note(self,*a,**k):pass
C=Ctx();LENGTHS=(15,30,50,90);WAIT=time.time()
BANNED=re.compile(r'—|–|\b(?:unlock|elevate|seamless|delve|unleash|epic|insane|mind-blowing|game-changer|amazing|incredible|unbelievable|the moral|lesson|you won.t believe|subscribe|studies show|scientists|percent|statistics)\b',re.I)
def film(seed,length=50,shape='9:16',only=None,**brief):
    """A project as the producer makes it, up to the concept."""
    p=dict(id=seed if isinstance(seed,str) else f'{seed:016x}',title='x',status='concept',stages={},approval={},events=[],decisions=[],brief=dict(dict(topic='',script='',keep=False,length=length,format=shape,cast=[],kind='auto',auto=False),**brief));return idea(p,only)
def idea(p,only=None):
    was=stories.ALL
    if only:stories.ALL={only:was[only]}
    try:p.update(json.loads(json.dumps(T.concept(p,C)[0])))   # as it comes back from disk
    finally:stories.ALL=was
    return p
def players(p):
    kept={c['name'].lower():c for c in p['brief']['cast']};rows=[]
    for c in p['idea']['characters']:
        if c['name'].lower() in kept:rows.append(kept[c['name'].lower()]);continue
        m=T.design(p,c);rows.append(dict(name=c['name'],species=c['species'],role=c['role'],nature=c['nature'],size=m['size'],voice=m['voice'],look=m))
    p['cast']=cast.clean(rows)
def make(p):
    """Script, characters and scenes."""
    p.update(json.loads(json.dumps(T.script(p,C)[0])));players(p);p.update(json.loads(json.dumps(T.board(p,C)[0])));return p
def wrong(p,story=True):
    """Everything that is not right about a finished film plan."""
    b=p['board'];bad=[x for x in p['board_notes']]+storyboard.rate(p,b);again,more=sc.board(copy.deepcopy(b),p['cast']);bad+=more;ids={c['name'].lower():c['id'] for c in p['cast']}
    want=[(ids.get(l['who'].lower(),l['who']),l['text']) for l in p['script']['lines']];got=[(l['who'],l['text']) for s in b['shots'] for l in s['lines']]
    if want!=got:bad.append('the scenes do not say the script')
    for x,y in zip(b['shots'],b['shots'][1:]):
        if (x['camera']['frame'],x['camera']['angle'])==(y['camera']['frame'],y['camera']['angle']):bad.append(f'two equal pictures in a row at {y["id"]}')
    tl=scene.timeline(p,D);p['seconds']=tl['duration']
    if any(not s['actions'] for s in b['shots']):bad.append('a scene without action')
    if story:
        n=sum(len(l['text'].split()) for l in p['script']['lines']);g=round((p['brief']['length']-9)*2.75)
        if not .75*g<=n<=1.3*g:bad.append(f'{n} words where {g} are wanted')
        if tl['shots'][-1]['length']<3:bad.append('the last picture is too short')
        if not .75*p['brief']['length']<=tl['duration']<=1.25*p['brief']['length']:bad.append(f'{tl["duration"]:.0f} seconds, not {p["brief"]["length"]}')
        k=p['packaging'];text=[p['title'],p['idea']['premise'],p['idea']['payoff'],k['promise'],k['description']]+[v for o in k['options'] for v in o.values()]+[l['text'] for l in p['script']['lines']]+[x['happens'] for x in p['idea']['beats']]
        bad+=[f'banned words in "{t}"' for t in text if BANNED.search(t)];names={c['name'] for c in p['idea']['characters']};every={n for v in T.NAMES.values() for n in v}
        for t in text:
            if every&set(re.findall(r'[A-Z][a-z]+',t))-names:bad.append(f'somebody who is not in the film: "{t}"')
        if len(k['options'])!=3 or len({o['title'] for o in k['options']})!=3 or any(len(o['cover_text'])>28 for o in k['options']) or p['title'] not in [o['title'] for o in k['options']]:bad.append('titles')
        if p['idea']['factual'] or p['idea']['claims'] or p['idea']['by']!='builtin' or not 3<=len(p['idea']['beats'])<=10 and p['brief']['length']>=28:bad.append('concept')
        if {c['id'] for c in p['cast']}-{a['who'] for s in b['shots'] for a in s['actions']}:bad.append('a character who does nothing')
        heard=sum(1 for s in b['shots'] for a in s['actions'] if a.get('cue'))
        if heard<sum(1 for s in b['shots'] if s['lines'])/2:bad.append('actions are not tied to words')
    return bad
def attempt(f):
    try:return f()
    except Exception as e:return [f'{type(e).__name__}: {e}']

# every story, several times, at every length and in every format
shapes=list(SIZES);told={}
ok('at least twelve stories',len(stories.ALL)>=12,len(stories.ALL))
for key in stories.ALL:
    bad=[];n=0
    for L in LENGTHS:
        for i in range(4):
            def one():
                p=make(film(1000*i+7*L+i,L,shapes[(i+L)%len(shapes)],key));told.setdefault((key,L),[]).append(' '.join(l['text'] for l in p['script']['lines']));return wrong(p)
            r=attempt(one);n+=1;bad+=[f'{L} s, seed {i}: {x}' for x in r]
    ok(f'story {key}',not bad,'; '.join(bad[:3]) or f'{n} films')
ok('the same story comes out different',len(told)==len(stories.ALL)*len(LENGTHS) and all(len(set(v))>=3 for v in told.values()))
p=make(film(5,50,only='door'));q=make(film(5,50,only='door'));bare=lambda x:{k:bare(v) for k,v in x.items() if k not in('id','cover')} if isinstance(x,dict) else [bare(v) for v in x] if isinstance(x,list) else x;ok('the same project always gives the same film',bare(p['board'])==bare(q['board']) and p['script']==q['script'])
bad=[]
for key in stories.ALL:   # each of the three titles brings its own first line
    p=film(77,50,only=key)
    for n,o in enumerate(p['packaging']['options']):
        p['packaging']['pick']=n;make(p);bad+=[f'{key} {n}: {x}' for x in wrong(p)]
        if not p['script']['lines'][0]['text'].startswith(re.split(r'(?<=[.!?])\s',o['hook_line'])[0]):bad.append(f'{key} {n}: another first line')
ok('all three hooks of every story work',not bad,'; '.join(bad[:3]))

# choosing
def saved(p):store.folder(p['id']).mkdir(parents=True,exist_ok=True);store.save(dict(p,schema=SCHEMA,created=time.time()))
try:
    row=[]
    for i in range(len(stories.ALL)):p=film(90000+i);row.append((p['idea']['plan']['pattern'],p['title']));saved(p)
    ok('one click after another gives other stories',len({a for a,_ in row[:8]})==8,', '.join(a for a,_ in row));ok('and never the same title twice',len({b for _,b in row})==len(row))
finally:
    for i in range(len(stories.ALL)):host.clear(store.folder(f'{90000+i:016x}'))
p=film(31);seen=[p['idea']['plan']['pattern']]
for _ in range(len(stories.ALL)+2):p['brief']['redo']='Try a different idea.';idea(p);seen.append(p['idea']['plan']['pattern'])
ok('a refused story is not told again until all were',len(set(seen[:len(stories.ALL)]))==len(stories.ALL) and all(a!=b for a,b in zip(seen,seen[1:])),seen)
for topic,key,kind in (('a cat on a ship','teastain',('animal','cat')),('the moon','moonpost',None),('a dog who sells umbrellas','shade',('animal','dog')),('rain','indoorrain',None),('a girl and her plant','shyplant',('human',None)),('a robot at the theatre','rockstar',('robot',None)),('stars','neareststar',None),('two neighbours who argue','twosorries',None),('a balloon','balloon',None),('a machine that does nothing','nothing',None),('waiting in a queue','queue',None)):
    got=[]
    for i in range(5):
        p=make(film(400+i,50,topic=topic));got.append(p['idea']['plan']['pattern']==key and (not kind or any(c['species']==kind[0] and kind[1] in(None,c['look'].get('ears')) for c in p['cast'])) and not wrong(p) and topic.split()[-1].strip('s') in p['idea']['adapted'])
    ok(f'topic: {topic}',all(got),f'{key}, {p["idea"]["adapted"]}')
p=film(6,topic='tax law');ok('a topic without a story is admitted','has no story about “tax law”' in p['idea']['adapted'],p['idea']['adapted'])
p=film(6,topic='a penguin on a ship');ok('a stand-in animal is admitted','no penguin yet' in p['idea']['adapted'],p['idea']['adapted'])
p=film(6,topic='кот на корабле');ok('a topic in another alphabet is admitted','English' in p['idea']['adapted']);ok('no robots means no robots',all(c['species']!='robot' for i in range(12) for c in film(i,topic='no robots, a rock')['idea']['characters']))
p=film(6,topic='a boy named Teo on a ship');ok('a name from the topic is used',any(c['name']=='Teo' for c in p['idea']['characters']))
bad=[]
for t in ('🙂','a','?'*300,'the the the','C++ & <b>"quotes"</b> {x} \\n','no','moon '*200,'\n\n','1234'):bad+=[f'{t[:12]!r}: {x}' for x in attempt(lambda:wrong(make(film(8,30,topic=t))))]
ok('odd topics',not bad,'; '.join(bad[:3]))

# existing characters
def person(name,species,voice=None):return dict(name=name,species=species,role='Baker',nature='grumpy',size=1,voice=voice,look={})
bad=[]
for some in ([person('Ada','human','woman')],[person('Zip','bug')],[person('Boo','animal','boy'),person('Zed','robot')],[person('Zip','bug'),person('Zap','bug')],[person('Ada','human','woman'),person('Bel','animal','girl'),person('Cog','robot'),person('Dot','bug')]):
    for L in (15,50,90):
        def one():
            had=cast.clean(copy.deepcopy(some));p=make(film(44+L,L,cast=had));names={c['name'] for c in p['cast']};return wrong(p)+([] if {c['name'] for c in some}<=names else ['a chosen character is missing'])+[f'{c["name"]} was changed' for c in had if c not in [{k:v for k,v in q.items() if k in c} for q in p['cast']]]
        bad+=[f'{len(some)} at {L} s: {x}' for x in attempt(one)]
ok('chosen characters are in the film, as they are',not bad,'; '.join(bad[:3]))

# the concept after the owner edited it
def edited(fn,key='teastain'):
    p=film(61,50,only=key);o=p['packaging']['options'][p['packaging']['pick']];i=p['idea'];d=dict(title=p['title'],premise=i['premise'],beats=i['beats'],characters=[dict(c) for c in i['characters']],settings=i['settings'],payoff=i['payoff'],hook_line=o['hook_line'],hook_action=o['hook_action'],cover_text=o['cover_text']);was=[c['name'] for c in d['characters']];fn(d);P.write_concept(p,d);return make(p),was
p,was=edited(lambda d:d['characters'][0].update(name='Wanda'));text=' '.join(l['text'] for l in p['script']['lines']);ok('a new name is used everywhere','Wanda' in text and was[0] not in text and not wrong(p,False),wrong(p,False))
p,_=edited(lambda d:d.update(hook_line='Wow | a new ~ first line'));ok('a new first line is used',p['script']['lines'][0]['text']=='Wow a new first line.' and not wrong(p),p['script']['lines'][0]['text'])
p,_=edited(lambda d:d.update(settings=[dict(set='kitchen',light='night')]));ok('a place the story cannot use is explained',any('only works on the ship' in x for x in p['board_notes']),p['board_notes'])
p,_=edited(lambda d:d.update(settings=[dict(set='desert',light='night')]),'neareststar');ok('a place the story can use is used',{s['set'] for s in p['board']['shots']}=={'desert'} and not wrong(p))
p,_=edited(lambda d:d['characters'][1].update(species='bug'));ok('a change the story cannot follow is told from the beats',not wrong(p,False),wrong(p,False))

# a concept written by hand, without any plan
def hand(c,L=50):
    p=dict(id='abc123abc123abc1',title='x',status='concept',stages={},approval={},events=[],decisions=[],brief=dict(topic='',script='',keep=False,length=L,format='9:16',cast=[],kind='auto',auto=False));P.write_concept(p,copy.deepcopy(c));return p
p=hand(CONCEPT);ok('a hand-written concept belongs to the built-in writer while no model is chosen',T.active(p));make(p);ok('a hand-written concept becomes a film',not wrong(p,False) and len(p['script']['lines'])>=3,[l['text'] for l in p['script']['lines']])
LONG=dict(CONCEPT,title='Late Bread',premise='Mara bakes bread for the moon. The moon is late. She waits with a lantern.',beats=[dict(name=str(n),happens=x) for n,x in enumerate(['Mara puts a loaf on the table.','She looks at the window and waits.','Bo the cat jumps on the crate.','Mara gives Bo the lantern.','The lamp goes out.','They walk to the door and open it.','Mara climbs up the ladder with the bread.'])],characters=[dict(name='Mara',species='human',role='Baker',nature='patient',looks='red coat'),dict(name='Bo',species='animal',role='Cat',nature='bored',looks='grey cat')],settings=[dict(set='kitchen',light='night'),dict(set='meadow',light='night')],payoff='Mara and Bo sit in the meadow and look at the sky.',hook_line='The moon was late for bread.')
for L in LENGTHS:p=make(hand(LONG,L));ok(f'a longer hand-written concept at {L} s',not wrong(p,False) and p['script']['lines'][0]['text']=='The moon was late for bread.' and {s['set'] for s in p['board']['shots']}=={'kitchen','meadow'} and {c['name'] for c in p['cast']}=={'Mara','Bo'},wrong(p,False) or f'{len(p["board"]["shots"])} scenes, {p["seconds"]:.0f} s')

# the owner's own script
squash=lambda t:re.sub(r'\s+','',t)
def kept(text,**k):
    p=make(film(21,50,script=text,keep=True,**k));want=squash(''.join(r['text'] for r in T.writer.split(text,[(c['name'],c['name']) for c in p['idea']['characters']])));return p,([] if squash(''.join(l['text'] for l in p['script']['lines']))==want else ['the words changed'])+wrong(p,False)
TALK='NORA: Did you hear that?\nMilo: Hear what?\nNORA: The fridge. It said my name.\n[Milo opens the door slowly]\nMilo: It says that to everybody.'
p,bad=kept(TALK);ok('two people talking',not bad and [l['who'] for l in p['script']['lines']][:2]==['Nora','Milo'] and p['script']['kept'],bad);ok('a direction is never read aloud','slowly' not in ' '.join(l['text'] for l in p['script']['lines']))
p,bad=kept(SCRIPT);ok('the words decide who is there',not bad and p['cast'][0]['species']=='robot',bad)
p,bad=kept('The cat sat on the ship.\nIt looked at the sea and waved.\nA storm came. The cat went to sleep.');ok('and where',not bad and p['board']['shots'][0]['set']=='ship' and p['cast'][0]['look'].get('ears')=='cat',bad)
p,bad=kept(TALK,cast=cast.clean([person('Ada','human','woman')]));ok('a chosen character joins a script',not bad and p['cast'][0]['name']=='Ada',bad)
p=film(21,50,script=TALK,keep=True);a=p['idea']['settings'],p['title'];p['brief']['redo']='Try a different idea.';idea(p);ok('refusing the concept of a script changes the place, not the words',(p['idea']['settings'],p['title'])!=a and not wrong(make(p),False))
ok('a script is admitted to be unchecked','not checked' in p['idea']['adapted']);ok('without keep, the writer says that it cannot rewrite','cannot rewrite' in film(3,script=SCRIPT)['idea']['adapted'])
ODD=dict(one='Hello.',word='a'*3000,noun='Perhaps. Maybe not. It is what it is.',lines='\n'.join(f'Line {i} is here.' for i in range(1,61)),unicode='Zoë drank a café crème, naïve, yes… 🙂\n「こんにちは」\nThen the 3rd döner was gone!',brackets='[A dog runs in] The dog was late. (barks) [he sits] He knew why. [unclosed',html='Visit https://example.com/a?b=c now: 50% off!! <b>hi</b> {x} \\n "quote',climb='The mouse climbs up on the crate. It climbs down again. It climbed the ladder and fell asleep.',colons='a: b: c: d\nNote: x\n12:30: lunch',caps='THE ROBOT RAN. THE ROBOT FELL. THE ROBOT GOT UP.',crowd='The king, the queen, a cat, a dog, a bee, a robot and a pirate met Anna, Bob and Carl.',tabs='\t\r\n  spaced \r\n\r\n out  ')
bad=[]
for k,v in ODD.items():bad+=[f'{k}: {x}' for x in attempt(lambda:kept(v)[1])]
ok('odd scripts keep every word and still play',not bad,'; '.join(bad[:4]))
rng=random.Random(3);bag=(' '.join(ODD.values())+' '+TALK).split()+list(sc.PROPS)+list(sc.ITEMS)+['walks to the','jumps on','pushes the','falls','sleeps','gives','[runs]','Milo:','\n','\n','.','!','?','…','“','”','🙂']
bad=[]
for i in range(60):
    text=' '.join(rng.choice(bag) for _ in range(rng.choice([1,3,12,60,200])))[:6000]
    try:kept(text)
    except Blocked:pass
    except Exception as e:bad.append(f'{type(e).__name__}: {e} in {text[:60]!r}')
ok('sixty scripts of random words never crash',not bad,'; '.join(bad[:3]))
for t in ('これは日本語です。','!!! ??? ...'):refused(f'nothing to read in {t[:8]}',lambda:film(1,script=t,keep=True),Blocked,'English')
p=film(21,50,script='The cat walked to the tree and sat down. Then it looked at the window. '*80,keep=True);make(p);ok('a very long script still becomes a storyboard',len(p['board']['shots'])<=40 and squash(''.join(l['text'] for l in p['script']['lines']))==squash(p['brief']['script']),f'{len(p["board"]["shots"])} scenes, {scene.timeline(p,D)["duration"]:.0f} s')

# the same through the studio's own stages
cast.sheets=lambda *a,**k:None   # the drawn reference sheets need the engine, and nothing is rendered here
pid=P.create(topic='a cat on a ship',length=30)
for name in ('idea','research','packaging','script','cast','board'):
    p=store.load(pid);s=P.STAGES[name]
    if name in('research','packaging') and p.get(name):continue
    out,note=s.run(p,C)
    with store.edit(pid) as q:q.update(out)
p=store.load(pid);ok('the studio stages give the same shapes',p['idea']['by']=='builtin' and len(p['packaging']['options'])==3 and p['script']['lines'] and p['cast'] and not storyboard.rate(p,p['board']) and p['board_by']=='builtin',p['title'])
ok('every example word is allowed',not [w for s in stories.ALL.values() for w in s['words'] if BANNED.search(w) and w not in('scientist',)])
print(f'{time.time()-WAIT:.0f} seconds');done(D)
