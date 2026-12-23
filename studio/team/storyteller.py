"""The built-in writer. Free, offline, no model: a complete original story from nothing, a topic, the owner's own script or a concept written by hand.
Its stories live in stories.py. This file picks one, fills its slots, fits it to the length and turns it into the same idea, script and scenes the other writers give."""
import itertools,math,random,unicodedata
from .core import *
from . import plain,stories,writer
from . import stagecraft as sc
AGENT='Built-in Writer'
FICTION=dict(needed=False,claims=[],note='Original fiction. It makes no factual claims, so there is nothing to verify.')
def active(p):
    """Does the built-in writer do this film? Only films it began, or films no model has begun while none is chosen. A rejected key never lands here: that film stops and says so."""
    from . import brain
    return (p.get('idea') or {}).get('by')=='builtin' or brain.status()['writer']=='builtin' and not brain.on(p)

# ---------------------------------------------------------------- people
NAMES=dict(he='Otis Bruno Hugo Emil Anton Barnaby Edgar Gus Ivo Jasper Milo Oskar Rufus Tobias Alfred Cosmo Dexter Linus Magnus Quentin'.split(),
 she='Mila Agnes Beatrix Clementine Edith Flora Greta Hazel Ines Juno Lotte Maud Nell Odile Pearl Rosa Tilda Vera Olive Marta'.split(),
 robot='Rivet Tock Socket Gasket Toggle Klank Bizzo Dunbar Pling Orbo Wexel Tumbler'.split(),bug='Glim Pip Fizz Speck Wick Zuzu Flick Tansy Mote Lumi Nib Bix'.split())
PRO=dict(he=('he','him','his','was'),she=('she','her','her','was'),it=('it','it','its','was'),they=('they','them','their','were'))
class Who:
    """A name in a sentence, with the words that go with it."""
    def __init__(self,name,he,kind):self.name=name;self.pro=he;self.he,self.him,self.his,self.was=PRO[he];self.He,self.Him,self.His=[x.capitalize() for x in PRO[he][:3]];self.kind=kind
    def __str__(self):return self.name
    def __format__(self,f):return self.name
PAINT=dict(teal='#3f9c96',red='#d9583f',blue='#4a5aa0',yellow='#e8a72e',purple='#7a4f9c',green='#5f8f3e',orange='#e07b39',pink='#d9779a',white='#f1ece0',grey='#8a8f98',brown='#8a5a3a',black='#33333c')
SKIN=['#fbf0dc','#f3d2b3','#e0ae80','#b97a50','#8d5a3b'];HAIR=dict(brown='#3a211c',black='#2a2530',red='#b8502e',blonde='#d9a848',grey='#b9b4ac')
FUR=dict(cat=['#e8a35a','#8a8f98','#f1ece0','#4a4550'],dog=['#c9935a','#8a5a3a','#f1e2c8'],bear=['#8a5a3a','#6a4632','#d8c4a4'],mouse=['#b9b4ac','#d8c9b4','#9a8f8a'],bunny=['#f1ece0','#cdb79c','#b9b4ac'])
SHOW=dict(top_hat='top hat',hardhat='hard hat',none='')
def tone(h,k):return '#'+''.join(f'{max(0,min(255,round(int(h[i:i+2],16)*k))):02x}' for i in(1,3,5))
def dress(species,he,rng,role={},hint='',ears=None,child=False):
    """Colours, clothes, size and voice for one character, inside what this kind of character really has."""
    say=set(re.findall('[a-z]+',hint.lower()));main=next((c for c in PAINT if c in say),None) or rng.choice([c for c in PAINT if c not in('white','grey','brown','black')]);second=rng.choice([c for c in('yellow','red','teal','orange','blue','white') if c!=main]);r=lambda k,d:next((o for o in sc.LOOKS[k] if o!='none' and o.split('_')[0] in say),None) or rng.choice(role.get(k) or d)
    k=dict(body=PAINT[main],accent=PAINT[second])
    if species=='human':
        h=rng.choice(list(HAIR));k.update(head=rng.choice(SKIN),limb=tone(PAINT[main],.72),hair=r('hair',['bun','long','curly','bowl'] if he=='she' else ['messy','bowl','curly','bald'] if he=='he' else ['messy','bowl','curly']),hairColor=HAIR[h],outfit=r('outfit',['overalls','jacket','stripes','coat','vest','shirt']+(['dress'] if he=='she' else [])),extra=r('extra',['none','none','glasses','scarf']+(['moustache'] if he=='he' and not child else [])))
    elif species=='animal':
        e=ears or next((x for x in sc.LOOKS['ears'] if x in say),None) or rng.choice(sc.LOOKS['ears']);f=rng.choice(FUR[e]);k.update(ears=e,head=f,limb=tone(f,.86),outfit=r('outfit',['none','vest','overalls','stripes','jacket']),extra=r('extra',['none','none','scarf','bowtie']))
    elif species=='robot':k.update(head='#f6e7c6',limb='#4a4a55')
    else:k=dict(head='#f3e2b8',body=rng.choice(['#5a3a2c','#4a3a5a','#2f4a4a']),accent=rng.choice(['#d8ff6a','#ffe36a','#9affc8']),limb='#3a211c')
    if species=='robot' and he=='she':k.update(head='#ffe3e0')
    if species!='bug':k['hat']=r('hat',['none','none','cap','beanie']);k['hatColor']=PAINT['blue' if k['hat']=='captain' else 'yellow' if k['hat']=='hardhat' else second]
    has=[f'{main} '+(k['outfit'] if k.get('outfit','none')!='none' else 'colours')] if species!='bug' else ['a small warm glow'];has+=[SHOW.get(k[x],k[x]) for x in('hat','extra') if k.get(x,'none')!='none']
    return dict(look=k,size=round(rng.choice([.95,1,1,1.05])*(.8 if child else 1),2),voice=('girl' if he=='she' else 'boy') if child else dict(he='man',she='woman').get(he,'man') if species in('human','animal') else 'small',looks=(f'{k["ears"]} ears, ' if 'ears' in k else '')+', '.join(has))
def design(p,c):
    """Size, voice and look of one character when no model designs it. The Character Artist may use this as it is."""
    i=p.get('idea') or {};q=c if c.get('look') else next((x for x in (i.get('plan') or {}).get('people') or [] if x['name'].lower()==c['name'].lower() and x['species']==c['species'] and x.get('look')),None)
    if not q:
        at=next((n for n,x in enumerate(i.get('characters') or []) if x['name']==c['name']),None);was=(i.get('plan') or {}).get('order') or [];q=next((x for x in (i.get('plan') or {}).get('people') or [] if at is not None and at<len(was) and x['name']==was[at] and x['species']==c['species'] and x.get('look')),None)
    if not q:hint=f'{c.get("looks","")} {c.get("role","")}';kid=re.search(r'\b(boy|girl|child|kid)\b',hint.lower());q=dress(c['species'],'she' if re.search(r'\b(she|her|woman|girl|mother|lady)\b',hint.lower()) else 'he' if re.search(r'\b(he|his|man|boy|father)\b',hint.lower()) else 'they',random.Random(f'{p.get("id")}|{c["name"]}'),hint=hint,child=bool(kid))
    return dict(q['look'],size=q.get('size',1),voice=q.get('voice'))

# ---------------------------------------------------------------- what the owner asked for
STOP=set('a an the and or but of in on at to for with from by about into over under is are was were be been it its this that these those who what why how when where which there here i me my you your we our he she they his her their him them as not no some any one two three do does did have has had can could will would should make makes made want wants video film story cartoon short movie animation animated funny cute little tiny small big new old very really please something someone somebody thing things like just about up down out off then than so if get gets got try different idea ideas other another instead more less good nice best called named say says said tell tells all happens finds find found goes go went day time minute second'.split())
KIND=dict(cat=('animal','cat'),kitten=('animal','cat'),dog=('animal','dog'),puppy=('animal','dog'),bear=('animal','bear'),mouse=('animal','mouse'),mice=('animal','mouse'),rat=('animal','mouse'),bunny=('animal','bunny'),rabbit=('animal','bunny'),hare=('animal','bunny'),animal=('animal',None),
 robot=('robot',None),android=('robot',None),bot=('robot',None),firefly=('bug',None),bug=('bug',None),insect=('bug',None),beetle=('bug',None),bee=('bug',None),moth=('bug',None),ladybug=('bug',None),glowworm=('bug',None),
 man=('human','he'),woman=('human','she'),boy=('human','he'),girl=('human','she'),grandma=('human','she'),grandmother=('human','she'),grandpa=('human','he'),grandfather=('human','he'),lady=('human','she'),guy=('human','he'),kid=('human','they'),child=('human','they'),person=('human','they'),human=('human','they'),astronaut=('human','they'),captain=('human','they'),pirate=('human','they'),sailor=('human','they'),scientist=('human','they'),inventor=('human','they'),plumber=('human','they'),actor=('human','they'),chef=('human','they'),king=('human','he'),queen=('human','she'),wizard=('human','they'),professor=('human','they'),teacher=('human','they'),neighbor=('human','they'),neighbour=('human','they'))
STAND_IN=dict(fox='dog',wolf='dog',lion='cat',tiger='cat',owl='cat',raccoon='bear',panda='bear',koala='bear',squirrel='mouse',hamster='mouse',hedgehog='mouse',penguin='mouse',duck='dog',bird='mouse',horse='dog',cow='bear',pig='bear',sheep='bear',goat='dog',elephant='mouse',monkey='bear',frog='bear',otter='bear',beaver='mouse',giraffe='dog',dragon='cat',dinosaur='bear',fish='cat')
CHILD={'boy','girl','kid','child'}
PLACE=dict(ship='ship boat sea ocean sail sailing sailor pirate deck voyage captain',moon='moon space astronaut lunar planet',lab='lab laboratory science scientist experiment professor',kitchen='kitchen cook cooking bake baking bakery restaurant chef stove oven breakfast',bedroom='bedroom bed sleep pillow blanket dream insomnia',street='street town city road sidewalk shop bus traffic neighbourhood neighborhood',meadow='meadow field garden park farm hill grass forest countryside picnic woods mountain',desert='desert sand dune cactus canyon camel',stage='stage theatre theater studio audience museum',workshop='workshop garage factory invention inventor engineer mechanic',porch='porch house home doorstep veranda door yard')
PLACE={k:set(v.split()) for k,v in PLACE.items()}
LIGHT=dict(night='night midnight dark stars moonlight evening',dusk='dusk sunset evening',dawn='dawn morning sunrise',storm='storm thunder',day='day noon afternoon sunny');LIGHT={k:set(v.split()) for k,v in LIGHT.items()}
def stem(w):
    for e in('ies','ing','es','ed','s','e','y'):
        if w.endswith(e) and len(w)-len(e)>=3:return w[:-len(e)]
    return w
class Wish:
    """The words of a topic, and what in them this writer can use."""
    def __init__(self,text,no=''):
        self.text=' '.join(str(text or '').split());self.no={KIND[x][0] for w in re.findall(r'\b(?:no|not|without)\s+(?:the |a |any |more )?(\w+)',self.text.lower()) for x in(w,w[:-1]) if x in KIND and KIND[x][1] in(None,'they')};t=re.sub(r"\b(?:no|not|without|less|fewer|avoid)\s+(?:the |a |any |more )?\w+",' ',self.text.lower().replace('’',"'"))
        self.words=[w for w in dict.fromkeys(re.findall(r"[a-z]+",re.sub(r"'s\b",'',t))) if w not in STOP and len(w)>1];self.stems={stem(w):w for w in self.words}
        m=re.search(r'\b(?:named|called)\s+([A-Z][a-z]{1,14})\b',self.text);self.name=m[1] if m else None
        if self.name:self.words=[w for w in self.words if w!=self.name.lower()];self.stems.pop(stem(self.name.lower()),None)
        self.kinds=[];self.swap={}
        for w in self.words:
            k=next((x for x in(w,stem(w),w[:-1] if w.endswith('s') else w) if x in KIND),None);s=next((x for x in(w,w[:-1] if w.endswith('s') else w) if x in STAND_IN),None)
            if k:self.kinds.append((w,k)+KIND[k])
            elif s:self.kinds.append((w,s,'animal',STAND_IN[s]));self.swap[s]=STAND_IN[s]
        self.sets={k:w for k,v in PLACE.items() for s,w in self.stems.items() if s in {stem(x) for x in v}};self.lights=[k for k,v in LIGHT.items() if v&set(self.words)]
    def hits(self,words):return [w for s,w in self.stems.items() if s in {stem(x) for x in words}]
    def score(self,s):
        """How well one of the stories fits: its subject first, then its place, then who can be in it."""
        n=3*len(self.hits(s['words']))+2*len(self.hits(s['words'][:4]))+4*len([k for k in s['sets'] if k in self.sets])
        for x in self.kinds[:2]:n+=2 if any(x[2] in r['species'] for r in s['roles']) else -6
        return n+.5*any(l in self.lights for v in s['sets'].values() for l in v)
def recent(p):
    """What this studio told lately: [(pattern, topic)], newest first, and every title in use."""
    rows=[q for q in store.all() if q['id']!=p.get('id')];return [((q['idea'].get('plan') or {}).get('pattern'),(q['brief'].get('topic') or '').strip().lower()) for q in rows if (q.get('idea') or {}).get('by')=='builtin'],{str(q.get('title') or '').lower() for q in rows}

# ---------------------------------------------------------------- filling a story
class Tale:
    """One story with its slots filled. Everything comes from the seed, so the script and the scenes always tell the same version."""
    def __init__(self,plan,people,high=1.2,place=None,light=None,hook='It began on a very ordinary day.'):
        self.plan=plan;self.story=stories.ALL[plan['pattern']];self.set=place or plan['set'];self.light=light or plan['light'];self.high=high;self.hook=hook;self.who=[Who(q['name'],q['he'],q['species']) for q in people];self.a,self.b,self.c=(self.who+[None]*3)[:3]
        if self.b is None:self.b=self.a
        if self.c is None:self.c=self.b
    def pick(self,key,options):
        s=self.plan.setdefault('slots',{})
        if s.get(key) not in options:   # a saved choice comes back from JSON as it was, a pair as a list
            if isinstance(s.get(key),list) and tuple(s[key]) in options:return tuple(s[key])
            want={stem(w) for w in self.plan.get('wish') or []};s[key]=next((o for o in options if want&{stem(w) for w in re.findall('[a-z]+',str(o).lower())}),None) or random.Random(f'{self.plan["seed"]}|{key}').choice(options)
        return s[key]
    def first(self,phrase):return next((w for w in sc.words(phrase) if w not in('a','an','the')),'')
    def tell(self):return self.story['write'](self)
def says(text,short,names):
    """'feel: words ~ shorter words | B/feel: words' as script lines."""
    out=[]
    for part in text.split('|'):
        full,tilde,brief=part.partition('~');m=re.match(r'\s*(?:([ABC])/)?([a-z]+):\s*(.*)$',full,re.S);t=(brief if short and tilde else m[3]).strip()
        if t:out.append(dict(who=names['ABC'.index(m[1])] if m[1] else 'narrator',text=t[:1].upper()+t[1:],feel=m[2]))
    return out
count=lambda rows:sum(len(l['text'].split()) for l in rows)
def goal(n):return round((n-9)*2.75)
def fit(tale,length,names):
    """The scenes that tell the whole story in the time there is: rank 1 always, then the next ranks while there is room."""
    rows=tale['scenes'];want=goal(length)
    for short in(False,True):
        ls=[says(s['says'],short,names) for s in rows];n=[count(x) or 6 for x in ls];use={i for i,s in enumerate(rows) if s['rank']==1};w=sum(n[i] for i in use)
        if w<=want*1.18:break
    miss=None
    for i in sorted((i for i in range(len(rows)) if i not in use),key=lambda i:(rows[i]['rank'],i)):
        if w>=want*.95 or miss and rows[i]['rank']>miss+1 and w>=want*.8:break
        if w+n[i]<=want*1.16:use.add(i);w+=n[i]
        else:miss=miss or rows[i]['rank']
    if short:   # room left: the longer wording comes back where it fits
        for i in sorted(use):
            x=says(rows[i]['says'],False,names);more=count(x)-count(ls[i]);have=sum(count(ls[j]) for j in use)
            if more>0 and have+more<=want*1.08:ls[i]=x
    return [(rows[i],ls[i]) for i in sorted(use)]
TOKEN=re.compile(r'"[^"]*"|\([^)]*\)|\S+')
def words_of(lines):return [w for l in lines for w in l['text'].split()]
def seconds_of(lines):return count(lines)/2.9+.12*len(lines)+.14*max(0,len(lines)-1)+.45
CLOSER=dict(wide='full',full='medium',medium='close',close='medium',macro='medium')
def halves(s,lines):
    """A scene whose lines run too long becomes two, each with the actions that belong to its words."""
    if len(lines)<2 or seconds_of(lines)<=6.3:return [(s,lines)]
    a,b=lines[:1],lines[1:];first,rest=[],[]
    for x in [x.strip() for x in s['acts'].split(';') if x.strip()]:
        c=re.search(r'@(\S+)',x);(rest if c and sc.cue_index(c[1].replace('_',' '),words_of(a)) is None and sc.cue_index(c[1].replace('_',' '),words_of(b)) is not None else first).append(x)
    snd=[x.strip() for x in s.get('snd','').split(';') if x.strip()];late=[x for x in snd if '@' in x and sc.cue_index(re.search(r'@(\S+)',x)[1].replace('_',' '),words_of(a)) is None]
    f,g,m,on=s['cam'].split();who=on.split(',')[0]
    if not first:first=[f'{who if who in "ABC" else "A"} look camera +.1']
    if not rest:rest=[f'{who if who in "ABC" else "A"} nod +.5']
    held={k:s[k] for k in('set','light','fx') if k in s};one=dict(s,acts=';'.join(first),snd=';'.join(x for x in snd if x not in late));one.pop('seconds',None)
    return [(one,a)]+halves(dict(held,rank=s['rank'],says=s['says'],cam=f'{CLOSER[f]} {"right" if g in("front","left") else "left"} push {on}',acts=';'.join(rest),snd=';'.join(late),**{k:s[k] for k in('cover','seconds','alias') if k in s}),b)
LAST=[('on','off','flicker','blink'),('face','sleep'),('hold','drop'),('walk','run','fly','jump_to','climb'),('pop','hide'),('open','close')]
def ordered(acts):
    """Two actions that undo each other must end in the order they were written, also for the scenes that follow."""
    for i,a in enumerate(acts):
        q=next((g for g in LAST if a['do'] in g),());was=max([x['at'] for x in acts[:i] if x['who']==a['who'] and x['do'] in q],default=-1)
        if a.get('cue') and a['at']<=was<=.5:a['at']=round(was+.01,2)
    return acts
SIDE=[(-1.95,.3),(1.95,.3),(-2.3,-.1),(2.3,-.1)]
def stage(t,tale,scenes,ids,cast,others=()):
    """Scenes in the short notation as raw storyboard scenes. Added things are named again in every scene with their current place, size and state, because that is how the engine keeps them."""
    from . import scene
    kinds={c['id']:c for c in cast};role=dict(zip('ABC',ids));scenes=[x for s,l in scenes for x in halves(s,l)];defs={k:v for s in tale['scenes'] for k,v in (s.get('add') or {}).items()}
    home,base,here={},{},{};fx='';light=t.light;away=False;rows=[];lost=[];grow=lambda k:sum(1 for s,_ in scenes for x in s['acts'].split(';') if x.split()[:2]==[k,'grow'])
    floor=lambda place:sc.SETS[place]['marks']['center'][1]
    for n,(s,lines) in enumerate(scenes):
        place=s.get('set') or t.set;own=place!=t.set;fresh=n==0 or own or away or bool(s.get('later'))
        L=lambda v:t.light if v=='$' else v
        if own:lamp,air=L(s.get('light','$')),s.get('fx','')
        else:light=lamp=L(s['light']) if 'light' in s else light;fx=air=s.get('fx',fx)
        props={} if own else home;alias=s.get('alias') or {};acts=[TOKEN.findall(x) for x in s['acts'].split(';') if x.strip()];f,g,m,on=s['cam'].split();said=words_of(lines)
        def xyz(v):
            q=[float(x) for x in v.strip('()').split(',')];return [round(q[0],2),floor(place),round(q[1],2)] if len(q)==2 else [round(x,2) for x in q]
        def name(v):return role.get(v) or (xyz(v) if v.startswith('(') else alias.get(v,v))
        if not own:
            for k,q in (s.get('add') or {}).items():
                props.setdefault(k,dict(q))
                if 'full' in q:props[k]['scale']=round(props[k].pop('full')/1.6**grow(k),2)
            named={alias.get(x,x) for a in acts for x in a[:3]}|{alias.get(x,x) for x in on.split(',')}|{k for k,v in (s.get('put') or {}).items() if v.get('state')!='hidden'}
            for k in named&set(defs)-set(props):
                if any(a[0] in(k,'fx','text') or k in a[:3] for a in acts) or k in (s.get('put') or {}):
                    props[k]=dict(defs[k]);props[k].pop('full',None)
                    if props[k].get('state')=='hidden' and not any(a[0]==k and a[1]=='pop' for a in acts):props[k].pop('state')
            for k,v in (s.get('put') or {}).items():
                if k in props:props[k].update(v)
        state={}
        for x in [x.split() for x in s.get('state','').split(',') if x.strip()]:
            if x[0] in props:props[x[0]]['state']=x[1]
            elif x[0] in sc.SETS[place]['props']:state[x[0]]=x[1]
        if not own:
            base.update(state)
            if fresh:state=dict(base)
        spec={}
        for x in s.get('who','').split(';'):
            q=TOKEN.findall(x)
            if not q or q[0].strip('?') not in role or q[0][0]=='?' and role[q[0][1:]] in here or q[1]=='-' and role[q[0].strip('?')] not in here:continue
            c=dict(who=role[q[0].strip('?')])
            if q[1]!='-':c['at']=name(q[1])
            for v in q[2:]:
                if v.startswith('item:'):c['item']=v[5:]
                elif v.startswith('glow:'):c['state']=v[5:]
                elif v in('left','right','camera'):c['facing']=v
                else:c['face']=v
            spec[c['who']]=c
        if own or away:here={}
        now=dict(here);walks=[]
        for w in s.get('leave',''):here.pop(role.get(w),None)
        for i,c in spec.items():
            if 'at' in c or i in here:here[i]=c.get('at') or here[i]
        if not own:
            for i,c in enumerate(others):
                if c not in here:here[c]=[SIDE[i][0],floor(place)+(1.2 if kinds[c]['species']=='bug' else 0),SIDE[i][1]];spec[c]=dict(who=c,at=here[c],face='curious')
        else:   # somebody who has to stand elsewhere walks there, when it is only a few steps
            for i,c in spec.items():
                old=now.get(i);w=next((k for k,v in role.items() if v==i),'');mine=[a for a in acts if a[0]==w]
                if not old or 'at' not in c or any(a[1] in('push','pull') for a in mine):continue
                spot=lambda v:scene.stand(dict(set=place,props=[dict(id=k,**{x:y for x,y in q.items() if x in('type','scale')},at=[q['at'][0],floor(place),q['at'][1]] if len(q['at'])==2 else list(q['at'])) for k,q in props.items()]),v,None,{},{});far=math.dist(spot(old),spot(c['at']))
                if .45<=far<=1.7:
                    go=c.pop('at')
                    if not any(a[1] in('walk','run','fly','climb') and not any(x.startswith('@') for x in a) for a in mine):walks.append(dict(who=i,do='fly' if kinds[i]['species']=='bug' else 'walk',to=go,at=0));here[i]=go
                    else:here[i]=old
        if fresh:
            for i,at in here.items():
                if i not in spec:spec[i]=dict(who=i,at=at)
        out=list(walks);sounds=[];k=0
        def when(q):
            c=next((x[1:].replace('_',' ') for x in q if x.startswith('@')),'');at=next((float(x) for x in q if re.fullmatch(r'\+\d*\.?\d+',x)),0)
            if c and c!='end' and sc.cue_index(c,said) is None:
                lost.append((n+1,c));q=sc.cue_at(said,min(len(said)-1,1+k)) if said else ''   # the shorter wording lost that word, so another one carries the action
                return dict(at=at,cue=q) if q and sc.cue_index(q,said) is not None else dict(at=round(min(1.6,.25+.4*k)+at,2))
            return dict(at=at,**({'cue':c} if c else {}))
        for q in acts:
            w,do=q[0],q[1];arg=[x for x in q[2:] if not re.match(r'[@+]',x) and '=' not in x];opt=dict(x.split('=') for x in q[2:] if re.match(r'(for|hi|enter|then)=',x));i=role.get(w) or alias.get(w,w)
            if w in role and i not in here:continue
            if any(x in role and role[x] not in here for x in arg):continue
            if w not in role and w not in('fx','text') and i not in props and i not in sc.SETS[place]['props']:continue
            x=dict(who=i,do=do,**when(q));k+=1
            if 'for' in opt:x['seconds']=float(opt['for'])
            if 'hi' in opt:x['amount']=float(opt['hi'])
            if w=='fx':x['target']=name(arg[0])
            elif w=='text':x.update(target=name(arg[0]),text=arg[1].strip('"'))
            else:
                need=((sc.ACTS|sc.GLOW) if w in role else sc.PACTS)[do]['needs']
                if need=='push':x['target']=name(arg[0]);x.update({'to':name(arg[1])} if len(arg)>1 else {},**({'enter':opt['enter']} if 'enter' in opt else {}))
                elif need:x[need]=name(arg[0]) if need in('to','target') else arg[0]
            out.append(x)
            if w in role:
                if do in('walk','run','fly','jump_to','climb'):here[i]=x['to']
                elif do=='vanish':here.pop(i,None)
            elif i in props:
                v=props[i]
                if do=='move':v['next']=dict(at=x['to'])
                elif do=='grow':v['next']=dict(scale=round(min(2.5,v.get('scale',1)*1.6),2))
                elif do in('hide','fall'):v['next']=dict(state='hidden')
                elif do=='pop':v['next']=dict(state=None)
                elif do in('on','off','open','close'):v['next']=dict(state=dict(close='closed',open='open').get(do,do))
            elif w not in('fx','text') and not own:base.update({i:dict(on='on',off='off',hide='hidden',pop='on',open='open',close='closed',flicker='flicker').get(do) or base.get(i)} if do in('on','off','hide','pop','open','close','flicker') else {})
        for q in [TOKEN.findall(x) for x in s.get('snd','').split(';') if x.strip()]:sounds.append(dict(name=q[0],**when(q)))
        for i in [v for x in out for v in(x['who'],x.get('to'),x.get('target')) if isinstance(v,str)]+[role.get(x) for x in on.split(',')]:
            if i in here and i not in spec:spec[i]=dict(who=i)
        see=[name(x) for x in on.split(',')];see=[x for x in see if x in here or x in props and props[x].get('state')!='hidden' or x in props and any(a['who']==x for a in out) or x in sc.SETS[place]['props'] or x in spec] or list(here)[:1]
        r=dict(set=place,light=lamp,purpose=' '.join(l['text'] for l in lines)[:120] or 'The picture tells this part.',camera=dict(frame=f,angle=g,move=m,on=see),cast=list(spec.values()),state={k:v for k,v in state.items() if v},props=[],fx=[air] if air else [],lines=lines,actions=ordered(out),sounds=sounds,transition='cut')
        for i,v in props.items():
            q={x:y for x,y in v.items() if x!='next'}
            if isinstance(q['at'],tuple):q['at']=[q['at'][0],floor(place),q['at'][1]] if len(q['at'])==2 else list(q['at'])
            if q.get('state') is None or q['state']=='on' and q['type'] not in sc.LIT:q.pop('state',None)
            r['props'].append(dict(q,id=i));v.update(v.pop('next',{}))
        if s.get('later'):r['later']=True
        if n and (s.get('later') or own or away) and rows[-1]['light']!=lamp:r['transition']='fade'
        for k in('music','seconds'):
            if s.get(k):r[k]=s[k]
        r['cover']=bool(s.get('cover'));rows.append(r);away=own
    return rows,lost
def finish(rows):
    """No two neighbours look the same, and the last picture stays long enough to be understood without sound."""
    for i in range(1,len(rows)):
        c,q=rows[i]['camera'],rows[i-1]['camera'];nx=rows[i+1]['camera'] if i+1<len(rows) else {}
        if (c['frame'],c['angle'])==(q['frame'],q['angle']):c['angle']=next(a for a in('front','left','right','low') if a!=q['angle'] and (c['frame'],a)!=(nx.get('frame'),nx.get('angle')))
    r=rows[-1];r['music']=r.get('music') or 'swell';r['ending']='fade';r['tail']=1.5;r['seconds']=max(3.6,r.get('seconds') or 0);return rows
def breathe(p,b):
    """A film that comes out short gets longer pauses after its scenes, never slower words."""
    from . import scene
    tl=scene.timeline(p,store.folder(p['id']),b);more=min(.55,(p['brief']['length']*.98-tl['duration'])/max(1,len(b['shots'])))
    if more>.05:
        for s,q in zip(b['shots'][:-1],tl['shots']):
            if q['length']+more<6.3:s['tail']=round(s['tail']+more,2)
def checked(p,rows,music,cover=None):
    """The storyboard as the studio saves it. Whatever the stage cannot do is taken out here, so nobody ever sees a broken scene."""
    from . import storyboard
    for r in rows:r.pop('cover',None)
    b,bad=sc.board(dict(music=music,shots=rows),p['cast']);notes=list(bad);breathe(p,b)
    for _ in range(4):
        worse=storyboard.rate(p,b);todo=False
        for x in worse:
            m=re.match(r'Scene (\d+): (\S+) is [\d.]+ m too far from (\S+) to (\w+) it',x)
            if m:
                s=b['shots'][int(m[1])-1];todo=True
                for a in s['actions']:
                    if a['who']==m[2] and a['do']==m[4] and a.get('target')==m[3]:a['do']='point'
            m=re.match(r'Scene (\d+) has no action',x)
            if m:s=b['shots'][int(m[1])-1];w=(s['cast'] or [dict(who=p['cast'][0]['id'])])[0]['who'];s['actions']+=[dict(id=sc.newid('a',set()),who=w,do='look',target='camera',at=.1)];todo=todo or bool(s['cast'])
        if not todo:break
    notes+=[x for x in storyboard.rate(p,b) if x not in notes]+storyboard.steady(b);b['shots'][0]['transition']='cut';k=min(len(b['shots'])-1,cover if cover is not None else len(b['shots'])-1);b['cover']=dict(shot=b['shots'][k]['id'])
    return dict(board=b,board_by='builtin',board_notes=notes[:20]),f'{len(b["shots"])} scenes.'+(f' {len(notes)} staging notes left for the stage check.' if notes else '')

# ---------------------------------------------------------------- choosing a story
def cast_for(s,kept):
    """Which existing characters can take which roles. The rest come along and watch."""
    best=({},[]);n=len(s['roles'])
    for perm in itertools.permutations(range(n),min(n,len(kept))) if kept else [()]:
        for some in itertools.combinations(range(len(kept)),len(perm)):
            m={r:k for r,k in zip(perm,some) if kept[k]['species'] in s['roles'][r]['species']}
            if (len(m),0 in m)>(len(best[0]),0 in best[0]):best=(m,[])
    return best[0],[i for i in range(len(kept)) if i not in best[0].values()]
def choose(p,wish,rng,past):
    kept=p['brief'].get('cast') or [];lately,titles=recent(p);topic=(p['brief'].get('topic') or '').strip().lower();rows=[]
    for k,s in stories.ALL.items():
        m,rest=cast_for(s,kept)
        if len(s['roles'])-len(m)+len(kept)>5:continue
        n=10*wish.score(s)+12*len(m)-6*len(rest)-(1000 if k in past else 0);at=next((i for i,(x,_) in enumerate(lately) if x==k),None)
        if at is not None:n-=(28 if (k,topic) in lately else 8) if wish.words else max(0,60-5*at)
        rows.append((n+9*rng.random(),k))
    if not rows:raise Blocked('The built-in writer cannot find a story for these characters together.','Start the film with fewer saved characters, or connect Claude.')
    if all(n<-500 for n,_ in rows):rows=[(rng.random()-(5 if past and k==past[-1] else 0),k) for _,k in rows]   # every story was refused once: begin again, but not with the last one
    return max(rows)[1],titles
def people(p,s,wish,rng,seed):
    """Existing characters first, then the kind and the name the topic asks for, then somebody new."""
    from . import cast
    kept=p['brief'].get('cast') or [];m,rest=cast_for(s,kept);no=cast.taken()|{c['name'].lower() for c in kept};out=[];ask=list(wish.kinds);used=[]
    def voice(c):return 'it' if c['species']=='bug' else dict(man='he',boy='he',gruff='he',woman='she',girl='she').get(c.get('voice'))   # nothing says it: then they
    for i,r in enumerate(s['roles']):
        if i in m:
            c=kept[m[i]];out.append(dict(name=c['name'],species=c['species'],he=voice(c) or 'they',role=c.get('role') or r['role'],nature=c.get('nature') or r['nature'],looks='exactly as saved',kept=True));continue
        x=next((x for x in ask if x[2] in r['species']),None)
        if x:ask.remove(x);used.append(x)
        before=[q['species'] for q in out];sp=x[2] if x else rng.choice([k for k in r['species'] if k not in wish.no or set(r['species'])<=wish.no for _ in range(1 if k in before else 3)]);he=x[3] if x and sp=='human' and x[3] in PRO else 'it' if sp=='bug' else rng.choice(['he','she'])
        pool=[n for n in NAMES[sp if sp in('robot','bug') else rng.choice(['he','she']) if he=='they' else he] if n.lower() not in no];name=rng.choice(pool)
        if wish.name and not used[:-1] and (x or i==0) and wish.name.lower() not in no and not any(q.get('asked') for q in out):name=wish.name
        no.add(name.lower());d=dress(sp,he,random.Random(f'{seed}|look|{i}'),r,ears=x[3] if x and sp=='animal' else None,child=bool(x and x[1] in CHILD));out.append(dict(name=name,species=sp,he=he,role=r['role'],nature=r['nature'],asked=x[1] if x else None,**d))
    for i in rest:c=kept[i];out.append(dict(name=c['name'],species=c['species'],he=voice(c) or 'they',role=c.get('role') or 'Watches from the side',nature=c.get('nature') or 'quiet',looks='exactly as saved',kept=True,extra=True))
    return out,used
def listed(x):return x[0] if len(x)==1 else ', '.join(x[:-1])+' and '+x[-1]
def told(wish,s,used,t):
    """What of the topic is in the film, and what is not. Said plainly."""
    if not wish.words and not wish.name:return 'The built-in writer only understands topics in English words, so it picked a story by itself. Connect Claude for any topic.' if re.search(r'[^\W\d_a-zA-Z]',wish.text) else ''
    short=wish.text if len(wish.text)<=60 else wish.text[:57].rsplit(' ',1)[0]+' …';got=wish.hits(s['words']);who=[x for x in used];have=list(dict.fromkeys(got+[x[0] for x in who]+([wish.sets[t.set]] if t.set in wish.sets else [])));left=[w for w in wish.words if w not in have and not(t.light in wish.lights and w in LIGHT.get(t.light,()))]
    if not have:return f'The built-in writer has no story about “{short}”, so it picked its closest one. Connect Claude for any topic.'
    swap=''.join(f' The studio has no {a} yet, so a {b} plays that part.' for a,b in wish.swap.items() if any(x[1]==a for x in who))
    return f'From your topic, the built-in writer used: {listed(have[:6])}.'+(f' It has no story for the rest ({", ".join(left[:5])}). Connect Claude for any topic.' if left else '')+swap
def concept(p,ctx):
    """The whole concept at once: story, title, hook, cover, and the plan that the script and the scenes follow later."""
    b=p['brief'];ctx.note('Finding the story',.3,True)
    if (b.get('script') or '').strip():return own_words(p)
    was=(p.get('idea') or {}).get('plan') or {};past=list(was.get('past') or [])
    if was.get('pattern'):past=[x for x in past if x!=was['pattern']]+[was['pattern']]
    turn=was.get('turn',-1)+1;seed=f'{p["id"]}|{turn}';rng=random.Random(seed);wish=Wish(' '.join(x for x in[b.get('topic'),(b.get('redo') or '') if (b.get('redo') or '')!='Try a different idea.' else ''] if x));key,titles=choose(p,wish,rng,past);s=stories.ALL[key]
    ppl,used=people(p,s,wish,rng,seed);place=next((k for k in s['sets'] if k in wish.sets),None) or rng.choice(list(s['sets']));lights=s['sets'][place];light=next((l for l in lights if l in wish.lights),None) or rng.choice(lights)
    plan=dict(kind='story',pattern=key,seed=seed,set=place,light=light,people=ppl,past=past,turn=turn,wish=wish.words,slots={});t=Tale(plan,ppl);tale=t.tell();free=[i for i,o in enumerate(tale['options']) if o[0].lower() not in titles] or [0,1,2];pick=rng.choice(free)
    t.hook=tale['options'][pick][1];tale=t.tell();rows,ids=scenes_of(t,tale,b['length'],ppl);seen=[q for q in ppl if q.get('extra') or q['name'] in ids];plan['order']=[q['name'] for q in seen];gone=[q['name'] for q in ppl if q not in seen]
    # a short film shows less, so its concept promises less
    text=' '.join(l['text'] for r in rows for l in r['lines']).lower();out=lambda x:any(re.search(rf'\b{re.escape(n)}\b',x) for n in gone);keep=lambda x:' '.join(y for y in re.split(r'(?<=[.!?])\s',x) if not out(y)) or x
    beats=[dict(name=x[0],happens=x[1]) for x in tale['beats'] if not out(x[1]) and (len(x)<3 or x[2] in text)];premise=keep(tale['premise']) if b['length']>=28 else f'{beats[0]["happens"]} {tale["payoff"]}';ch=[dict(name=q['name'],species=q['species'],role=q['role'],nature=q['nature'],looks=q['looks'],**{k:q[k] for k in('look','size','voice') if k in q}) for q in seen]
    opts=[dict(title=o[0],hook_line=o[1],hook_action=tale['action'],cover_text=o[2],cover_image=tale['cover'],why=o[3]) for o in tale['options']];title=opts[pick]['title'];settings=[dict(set=x,light=y) for x,y in dict.fromkeys((r['set'],r['light']) for r in rows)][:3]
    idea=dict(title=title,premise=premise,beats=beats,characters=ch,settings=settings,payoff=tale['payoff'],muted=tale['muted'],factual=False,claims=[],adapted=told(wish,s,used,t),by='builtin',plan=plan)
    pk=dict(options=opts,pick=pick,recommended=pick,promise=tale['promise'],description=keep(tale['about']),hashtags=['#'+x for x in tale['tags']]);return dict(idea=idea,packaging=pk,research=dict(FICTION),title=title),f'"{title}": {premise}'
def scenes_of(t,tale,length,ppl,ids=None,cast=None):
    """Raw scenes for this length, and who is in them."""
    main=[q for q in ppl if not q.get('extra')];rest=[q for q in ppl if q.get('extra')];names=[q['name'] for q in main];use=fit(tale,length,names);ids=ids or {q['name']:q['name'] for q in ppl};cast=cast or [dict(id=q['name'],species=q['species']) for q in ppl]
    if rest and length>=30:
        at=min(3,len(use)-1);w=listed([q['name'] for q in rest]);use.insert(at,(dict(rank=2,says='',cam='wide left pan_right A',acts='A look right +.1; A nod @distance',others=1),[dict(who='narrator',text=f'{w} watched from a safe distance.',feel='playful')]))
    side=[ids[q['name']] for q in rest];busy=lambda rows:{a['who'] for r in rows for a in r['actions']}|{c['who'] for r in rows for c in r['cast']}
    rows,lost=stage(t,tale,use,[ids[n] for n in names],cast,side);miss=[ids[q['name']] for q in main if q.get('kept') and ids[q['name']] not in busy(rows)]
    if miss:side=(side+miss)[:4];rows,lost=stage(t,tale,use,[ids[n] for n in names],cast,side)   # a chosen character is never left out, however short the film
    for r,(s,l) in zip(rows,[x for s,l in use for x in halves(s,l)]):
        if s.get('others'):
            o=[ids[q['name']] for q in rest];r['camera']['on']=o[:3];r['actions']+=[dict(who=w,do='look',target=ids[names[0]],at=.1+.1*i) for i,w in enumerate(o)]+[dict(who=w,do='nod',at=1.1+.2*i) for i,w in enumerate(o)]
    for w in side:   # whoever only watches still reacts, at the start and at the end
        if not any(a['who']==w for r in rows for a in r['actions']):rows[0]['actions'].append(dict(who=w,do='look',target=ids[names[0]],at=.5));rows[-1]['actions'].append(dict(who=w,do='hop',at=1.2))
    acting=busy(rows);t.lost=lost;return finish(rows),[n for n in names if ids[n] in acting]
def realise(p,cast=None):
    """Tell the planned story again with the concept as it is now: changed names, first line and place are followed where the story allows it."""
    i=p['idea'];plan=copy.deepcopy(i.get('plan') or {})
    if plan.get('kind')!='story' or plan.get('pattern') not in stories.ALL:return None
    s=stories.ALL[plan['pattern']];now=i['characters'];was=plan.get('order') or [];ppl=[]
    for q in plan['people']:
        c=next((c for c in now if c['name'].lower()==q['name'].lower()),None)
        if not c and q['name'] in was:
            if len(now)!=len(was):return None
            c=now[was.index(q['name'])]
        ppl.append(dict(q,name=c['name'],species=c['species']) if c else q)
    roles=[q for q in ppl if not q.get('extra')]
    if any(q['species'] not in r['species'] for q,r in zip(roles,s['roles'])) or len({q['name'].lower() for q in ppl})<len(ppl):return None
    said=[];st=(i.get('settings') or [{}])[0];place,light=plan['set'],plan['light']
    if st.get('set') in s['sets']:place=st['set'];light=st['light'] if st.get('light') in s['sets'][place] else light if light in s['sets'][place] else s['sets'][place][0]
    if st and (st.get('set'),st.get('light'))!=(place,light):said.append(f'This story only works {"on" if place in ("ship","moon","stage","street","porch") else "in"} the {place}, so it stays there.' if st.get('set')!=place else f'This story needs {light} light, so it keeps it.')
    o=p['packaging']['options'][p['packaging']['pick']];hook=' '.join(re.sub('[|~]',' ',o.get('hook_line') or '').split()) or 'It began on a very ordinary day.'
    if hook[-1] not in '.!?…"”':hook+='.'
    for q,c in zip(plan['people'],ppl):hook=re.sub(rf'\b{re.escape(q["name"])}\b',lambda m:c['name'],hook)   # a renamed character keeps the first line
    a=next((c for c in cast or [] if c['name'].lower()==ppl[0]['name'].lower()),None);sizes=design(p,dict(ppl[0],looks=''));t=Tale(plan,roles,sc.height(a or dict(species=ppl[0]['species'],size=sizes['size'])),place,light,hook);tale=t.tell()
    ids={q['name']:next((c['id'] for c in cast if c['name'].lower()==q['name'].lower()),q['name']) for q in ppl} if cast else None;rows,_=scenes_of(t,tale,p['brief']['length'],ppl,ids,cast);return rows,tale,said,t

# ---------------------------------------------------------------- the owner's own words
NOT_NAMES=set('note notes warning title part step chapter scene act intro outro end narrator tip fact question answer example update today hook payoff http https ps voiceover music sound'.split())
OBJECT=dict(letter='envelope',mail='envelope',coffee='cup',tea='cup',mug='cup',telephone='phone',torch='lantern',treasure='box',package='box',parcel='box',present='box',gift='box',chest='box',stairs='ladder',fire='campfire',seat='chair',desk='table',stone='rock',boulder='rock',flowers='flower',computer='machine',engine='machine',device='machine',spaceship='rocket',light='lantern',lamp='lantern',lightbulb='bulb',money='coin',cog='gear',pot='plant',alarm='bell',timer='clock',watch='clock',bin='bucket',pail='bucket',cube='crate',forest='tree',tool='wrench',tools='toolbox',world='globe',earth='globe',parachute='umbrella')
WALL={'window','clock','switch','lamp'};BIG={'tree','pine','house','boat','rocket','machine','street_lamp','ladder'};INSIDE={'workshop','kitchen','bedroom','lab','porch','stage'}
PAST=dict(ran='runs',sat='sits',saw='sees',took='takes',fell='falls over',flew='flies',went='goes',held='holds',slept='sleeps',thought='thinks',shook='shakes',spun='spins',wept='cries',cried='cries',woke='wakes',put='puts',came='walks',left='walks',grabbed='grabs',carried='carries',tried='tries',stood='stands',lay='sleeps',leapt='jumps',dropped='drops',hid='hides')
def usable(rows):
    """Lines the voice can read and the storyboard can hold. The words stay exactly as they are; only where one line ends and the next begins may change."""
    out=[]
    for r in rows:
        ws=[x for w in r['text'].split() for x in ([w] if len(w)<=200 else [w[i:i+200] for i in range(0,len(w),200)])];cur=[]
        for w in ws+[None]:
            if w is None or len(' '.join(cur+[w]))>230:
                if cur:out.append(dict(r,text=' '.join(cur)));r={k:v for k,v in r.items() if k!='note'}
                cur=[]
            if w is not None:cur.append(w)
    for i in range(len(out)-1,-1,-1):   # a line of only signs or another script cannot be read alone, so it joins a neighbour
        if not re.search('[A-Za-z0-9]',out[i]['text']):
            j=i-1 if i else 1
            if 0<=j<len(out):a,b=(out[j],out[i]) if j<i else (out[i],out[j]);out[j]=dict(out[j],text=a['text']+' '+b['text']);out.pop(i)
    if not any(re.search('[A-Za-z0-9]',r['text']) for r in out):raise Blocked('The voices read English, and this script has no words they can read.','Paste a script in English letters.')
    while len(out)>150:
        n=len(out);new=[]
        for r in out:
            q=new[-1] if new else None
            if q and q['who']==r['who'] and len(q['text'].split())+len(r['text'].split())<=26 and len(q['text'])+len(r['text'])<230 and len(new)+n-len(out)>0:q['text']+=' '+r['text']
            else:new.append(dict(r))
        out=new
        if len(out)==n:break
    return out
def speakers(text):
    seen=[]
    for row in text.replace('\r','').split('\n'):
        m=re.match(r'^\s*([A-Za-z][A-Za-z ]{0,15}):\s+\S',row)
        if m and m[1].strip().lower() not in NOT_NAMES and (m[1][0].isupper()) and len(m[1].split())<=2:seen.append(' '.join(m[1].split()).title() if m[1].isupper() or m[1].islower() else ' '.join(m[1].split()))
    return list(dict.fromkeys(seen))
def who_in(text,kept,rng):
    """The characters of a script: who speaks, who is named, which creatures it mentions."""
    from . import cast
    said=re.sub(r'\[[^\]]*\]',' ',text);low=said.lower();out=[dict(name=c['name'],species=c['species'],role=c.get('role') or '',nature=c.get('nature') or '',looks='exactly as saved',word='') for c in kept];have={c['name'].lower() for c in out};free=[]
    for w in re.findall('[a-z]+',low):
        k=next((x for x in(w,w[:-1] if w.endswith('s') else w) if x in KIND or x in STAND_IN),None)
        if k and k not in [x[0] for x in free] and k not in have:free.append((k,)+(KIND[k] if k in KIND else ('animal',STAND_IN[k])))
    def add(name,species,extra,word=''):
        name=unicodedata.normalize('NFKD',name).encode('ascii','ignore').decode() or 'Somebody'   # names in the studio use plain letters
        if len(out)>=4 or name.lower() in have:return
        have.add(name.lower());he=extra if extra in PRO else 'they' if species=='human' else 'it';out.append(dict(name=name[:16].strip(),species=species,role=f'The {word or "speaker"} of the script'.replace('The speaker of','Speaks in'),nature='as written',word=word,**dress(species,he,rng,ears=extra if species=='animal' and extra in FUR else None,child=word in CHILD)))
    for n in speakers(said):
        w=n.lower().split()[-1];k=KIND.get(w) or (('animal',STAND_IN[w]) if w in STAND_IN else None);near=next((x for x in free if re.search(rf'\b{x[0]}\b[^.!?]{{0,24}}\b{re.escape(n.lower())}\b|\b{re.escape(n.lower())}\b[^.!?]{{0,24}}\b(?:the|a|an) {x[0]}\b',low)),None);k=k or near and near[1:];add(n,*(k or ('human','they')),word=w if w in KIND or w in STAND_IN else near[0] if near else '')
        free=[x for x in free if x[0]!=w and x is not near]
    for m in re.finditer(r'\b(\w+)?\s*(?:named|called)\s+([A-Z][a-z]{1,14})\b',said):
        k=next((x for x in free if x[0]==(m[1] or '').lower()),None);add(m[2],*(k[1:] if k else ('human','they')),word=k[0] if k else '');free=[x for x in free if x is not k]
    words=re.findall(r"(?<![.!?\n:“\"])\s([A-Z][^\W\d_A-Z]{2,14})\b",said);starts=re.findall(r'(?:^|[.!?\n]\s*)([A-Z][^\W\d_A-Z]{1,14})\s+(?:was|had|said|asked|looked|walked|ran|found|opened|went|took|knew|thought|sat|smiled|laughed|waited|drank|ate|saw|heard|felt|wanted|tried|made|lived|loved|kept|put|gave|came|stood|turned|closed|dropped|picked|pressed|bought|built|decided|never|is|has|says|looks|walks|wants|finds|sees|opens|sits|runs|waits|lives|loves)\b',said)
    off=STOP|set('perhaps maybe nobody it he she they we you there this that these those one today then now monday tuesday wednesday thursday friday saturday sunday january february march april may june july august september october november december english america american europe nobody everybody everyone nothing everything god christmas'.split())
    for n in dict.fromkeys(words+starts):
        if n.lower() not in off and n.lower() not in KIND and n.lower() not in STAND_IN and n.lower() not in OBJECT and n.lower() not in sc.PROPS and (words.count(n)+starts.count(n)>1 or n in starts):add(n,'human','they')
    for k,sp,x in free:
        if len(out)<(4 if not out else 3):add(k.title(),sp,x,k)
    if not out:n=rng.choice(NAMES['he']+NAMES['she']);d=dress('human','they',rng);out=[dict(name=n,species='human',role='Listens to the story and reacts to it',nature='curious, attentive',word='',**d)]
    return out
def where(text,kept=()):
    """[place, light] from the words of a script, in the order they appear."""
    low=re.findall('[a-z]+',text.lower());n={k:sum(low.count(w)+low.count(w+'s') for w in v) for k,v in PLACE.items()};order=sorted((k for k in n if n[k]),key=lambda k:-n[k]);place=order[0] if order else None
    light=max(LIGHT,key=lambda k:sum(low.count(w) for w in LIGHT[k]));light=light if any(w in low for w in LIGHT[light]) else 'space' if place=='moon' else 'day'
    if place=='moon':light='space'
    return place or 'stage',('warm' if not place and light=='day' else light)
def titled(text,ch,rows,place):
    """Three plain titles that only promise what the words contain."""
    first=re.split(r'(?<=[.!?…])\s',rows[0]['text'])[0];low=' '.join(r['text'] for r in rows[:8]);things=[]
    for m in re.finditer(r"\b(?:a|an|the|one|his|her|its|my|their)\s+((?:[a-z]+\s+){0,2}?)([a-z]+)\b",low.lower()):
        n=m[2];adj=[w for w in m[1].split() if w not in STOP or w in('tiny','little','small','old','big','new')]
        if n in KIND or n in STAND_IN or n in OBJECT or n in sc.PROPS or n in sc.ITEMS:
            x=' '.join(adj+[n]).title()
            if n not in [t.split()[-1].lower() for t in things]:things.append(x)
    short=[re.sub(r'[^\w’\'-]','',w) for w in first.split()][:6]
    while len(short)>2 and short[-1].lower() in STOP:short.pop()
    short=' '.join(w for w in short if w) or 'A Short Story';a=f'The {things[0]} and the {things[1]}' if len(things)>1 else f'The {things[0]}' if things else ' and '.join(f'the {c["name"]}' for c in ch[:2] if c['role']==f'The {c["name"].lower()} of the script').replace('the ','The ',1) if ch[0]['role']==f'The {ch[0]["name"].lower()} of the script' else f'{ch[0]["name"]} Listens' if ch[0]['role'].startswith('Listens') else f'A Story About {ch[0]["name"]}'
    b=f'One Day on the {place.title()}' if place in('ship','porch','street','moon','stage') else f'One Day in the {place.title()}';return [a[:56],' '.join(w[:1].upper()+w[1:] for w in short.split())[:56],b],first
def own_words(p):
    """A concept around the owner's script. The words are never touched."""
    b=p['brief'];rng=random.Random(p['id']);text=b['script'];ch=who_in(text,b.get('cast') or [],rng);rows=usable([r for r in writer.split(text,[(c['name'],c['name']) for c in ch]) if r['text']]);place,light=where(text);titles,first=titled(text,ch,rows,place);turn=((p.get('idea') or {}).get('plan') or {}).get('turn',-1)+1 if b.get('redo') else 0
    if turn:   # the words stay, so another concept means another place, light and title
        sets=[place]+[k for k in('stage','meadow','street','porch','workshop') if k!=place];place=sets[turn%len(sets)];light='space' if place=='moon' else light if light!='space' else 'day'
    n=min(8,max(1,len(rows)));cut=[rows[round(i*len(rows)/n):round((i+1)*len(rows)/n)] for i in range(n)];label=['Hook']+['Then']*(n-2)+['Payoff'] if n>1 else ['Hook'];beats=[dict(name=label[i],happens=textual(' '.join(r['text'] for r in g),240)) for i,g in enumerate(cut) if g];last=rows[-1]['text'];names=listed([c['name'] for c in ch])
    hook=textual(first,150);cover=' '.join(re.sub(r'[^\w’\' -]','',titles[0]).split()[-3:])[:28].strip();sec=round(count(rows)/2.9+.6*len(rows));why=['It names what the script is about.','It is how your script begins.','It says where the film plays.']
    opts=[dict(title=t,hook_line=hook,hook_action=f'{ch[0]["name"]} is already moving when the first words start.',cover_text=(cover if i!=1 else ' '.join(t.split()[:4])[:28].strip()) or 'A short story',cover_image=f'{ch[0]["name"]} in the last scene.',why=why[i]) for i,t in enumerate(titles)];pick=turn%3
    kinds=[dict(name=c['name'],species=c['species'],role=c['role'],nature=c['nature'],looks=c['looks'],**{k:c[k] for k in('look','size','voice') if k in c}) for c in ch]
    adapted='Your script is kept word for word. '+('' if b.get('keep') else 'The built-in writer cannot rewrite a script. Connect Claude for a new version. ')+'The built-in director matches the acting to your words. Facts in them were not checked.'+(f' Read aloud it takes {f"about {sec} seconds" if sec>4 else "only a few seconds"}, not {b["length"]}.' if abs(sec-b['length'])>max(8,.35*b['length']) else '')
    idea=dict(title=titles[pick],premise=textual(' '.join(r['text'] for r in rows[:3]+(rows[-1:] if len(rows)>3 else [])),420),beats=beats,characters=kinds,settings=[dict(set=place,light=light)],payoff=f'{ch[0]["name"]} stays in the picture while the last words land: “{textual(last,160)}”',muted='The acting follows the words, and the captions carry them when the sound is off.',factual=False,claims=[],adapted=adapted,by='builtin',plan=dict(kind='script',people=[dict(c) for c in kinds],order=[c['name'] for c in kinds],turn=turn,past=[]))
    pk=dict(options=opts,pick=pick,recommended=pick,promise='The film tells your script to its last line.',description=f'{hook} A short cartoon with {names}.',hashtags=['#cartoon','#animation','#shortfilm']);return dict(idea=idea,packaging=pk,research=dict(needed=False,claims=[],note='The words are your own and were kept exactly. No facts in them were checked.'),title=titles[pick]),f'"{titles[pick]}": your script, word for word, with {names}.'
def textual(t,n):
    t=' '.join(t.split());return t if len(t)<=n else t[:n-2].rsplit(' ',1)[0]+' …'

# ---------------------------------------------------------------- script
def feel(text,i,n):
    """How a line that came without a direction is read."""
    t=text.lower()
    for k,rx in (('startled',r'\bsuddenly\b|\bbang\b|\bcrash|screamed|gasp'),('sad',r'\bsad|\balone\b|\blonely|\bcried|\bmissed\b|\blost\b|\bdied\b|\bgoodbye'),('hushed',r'\bquiet|\bsilen|\bwhisper|\bdark\b|\bnobody\b|\bslowly'),('tense',r'\bafraid|\bscared|\bdanger|\bbut\b.*\bnot\b|\bworr|\btoo late|\bbroke'),('proud',r'\bproud|\bfinally\b|\bwon\b|\bbuilt\b'),('warm',r'\bsmile|\bfriend|\bhome\b|\blove|\btogether|\bhug|\bkind\b|\bhappy')):
        if re.search(rx,t):return k
    return 'excited' if text.rstrip('"”’\' ').endswith('!') else 'curious' if '?' in text or i==0 else 'warm' if i==n-1 else ['playful','curious','warm','playful','hushed'][i%5]
def same(a,b):
    a,b=set(sc.words(a))-STOP,set(sc.words(b))-STOP;return len(a&b)>=.6*max(1,min(len(a),len(b)))
def script(p,ctx):
    b,i=p['brief'],p['idea'];ctx.note('Writing the script',.4,True);names=[c['name'] for c in i['characters']]
    if (b.get('script') or '').strip():
        raw=writer.split(b['script'],[(n,n) for n in names]);rows=usable([r for r in raw if r['text']]);rows=[dict(r,feel=feel(r['text'],n,len(rows))) for n,r in enumerate(rows)]
        return dict(script=dict(lines=rows,notes=[r['note'] for r in raw if r.get('note')],kept=True)),f'Kept your script word for word, {len(rows)} lines.'
    r=realise(p)
    if r:
        rows,tale,said,_=r;lines=[l for s in rows for l in s['lines']];return dict(script=dict(lines=lines,mood=tale['music'],words=count(lines),kept=False)),f'{len(lines)} lines, {count(lines)} words.'+(' '+' '.join(said) if said else '')
    # a concept written by hand: its own sentences, in its own order
    k=p['packaging'];hook=(k['options'][k['pick']].get('hook_line') or '').strip();want=goal(b['length']);cut=lambda t:[x['text'] for x in writer.split(re.sub(r'[\[\]]','',str(t))) if re.search('[A-Za-z0-9]',x['text'])];story=[t for x in i['beats'] for t in cut(x['happens'])];lines=cut(hook)
    lines+=[t for n,t in enumerate(story) if not(n==0 and lines and same(t,lines[0]))]
    for t in cut(i['premise']):
        if count([dict(text=x) for x in lines])<want*.8 and not any(same(t,x) for x in lines):lines.insert(1,t)
    for t in cut(i.get('payoff') or ''):
        if not same(t,lines[-1]):lines.append(t)
    while len(lines)>4 and count([dict(text=x) for x in lines])>want*1.3:
        lines.pop(max(range(1,len(lines)-1),key=lambda n:len(lines[n].split())))
    lines=[re.sub(r'\s+,',',',re.sub('[—–]',', ',t)) for t in lines];lines=[t if t[-1] in '.!?…"”' else t+'.' for t in lines];rows=[dict(who='narrator',text=t[:1].upper()+t[1:],feel=feel(t,n,len(lines))) for n,t in enumerate(lines)];rows=usable(rows);n=count(rows);few=n<want*.75
    return dict(script=dict(lines=rows,mood=mood(rows),words=n,kept=False)),f'{len(rows)} lines, {n} words, from your own sentences.'+(f' That is shorter than the {b["length"]} seconds you asked for. Add beats for a longer film.' if few else '')
def mood(rows):
    n=[r.get('feel') for r in rows];return 'tense' if n.count('tense')+n.count('startled')>len(n)*.3 else 'tender' if n.count('sad')+n.count('warm')+n.count('hushed')>len(n)*.5 else 'curious' if n.count('curious')>len(n)*.4 else 'playful'

# ---------------------------------------------------------------- directing words it did not write
SHOTS=[('full','front','push'),('medium','left','push'),('close','front','push'),('full','right','pan_right'),('medium','front','hold'),('medium','right','orbit_left'),('close','left','push'),('wide','front','push'),('medium','low','push'),('close','right','hold'),('full','left','pan_left')]
MOVES=dict(curious=['face curious','gag question','lean'],warm=['face happy','nod','wave'],hushed=['face calm','look down','lean'],tense=['face worried','gag sweat','shiver'],startled=['face surprised','recoil','gag exclaim'],excited=['face joy','celebrate','hop'],proud=['face smug','raise','nod'],playful=['face smug','shrug','gag note'],sad=['face sad','look down','gag dots'])
SPOT=[(-.5,.15),(.5,.15),(1.3,.1),(-1.3,.1),(0,-.6)]
NOISE=dict(knock='thud',crash='thud',bang='thud',bell='ding',rang='ding',click='click',press='click',splash='splash',door='creak',pop='pop',beep='beep',zap='zap',thunder='rumble',explo='rumble',jump='boing',wind='whoosh',flew='whoosh',magic='chime')
WEATHER=dict(rain='rain',snow='snow',firefl='fireflies',leaves='leaves',dust='dust',bubbl='bubbles')
def grouped(lines):
    """One or two lines to a scene, at most 39 scenes, every line once and in order."""
    out=[]
    for l in lines:
        g=out[-1] if out else None
        if g and len(g)<2 and count(g)+count([l])<=13 and seconds_of(g+[l])<5.4:g.append(l)
        else:out.append([l])
    while len(out)>39:
        k=min((i for i in range(len(out)-1) if len(out[i])+len(out[i+1])<=6),key=lambda i:count(out[i]+out[i+1]),default=None)
        if k is None:break
        out[k:k+2]=[out[k]+out[k+1]]
    return out
def things(text,place):
    """Objects the words mention that this place does not have yet, with a spot for each."""
    own={q['type'] for q in sc.SETS[place]['props'].values()};y=sc.SETS[place]['marks']['center'][1];out=[];low=re.findall('[a-z]+',text.lower())
    for w in low:
        w=w if w in sc.PROPS or w in OBJECT else w[:-1] if w.endswith('s') else w;k=OBJECT.get(w,w)
        if k in sc.PROPS and k not in sc.ITEMS and k not in own and k not in [q['type'] for q in out] and (k not in WALL or place in INSIDE) and len(out)<3:
            at=[1.15,-1.2,1.95][len(out)];z=-1.15 if k in BIG else -.45;q=dict(id=k,type=k,at=[at,1.45 if k in WALL else y,-1.0 if k in WALL else z])
            if k=='sign':m=re.search(r'\bsign\b[^.!?“"]{0,20}\b(?:said|says|read|reads)\b[:,]?\s*[“"]?([A-Za-z0-9 \'’]{2,24})',text,re.I);q['text']=(m[1].strip() if m else 'HELLO').upper()
            out.append(q)
    return out
def implied(text,said,at,shot,cast,sub):
    """Actions the words themselves describe, each on its own word."""
    out=[];pos=at;low=' '.join(PAST.get(w,w) if re.fullmatch('[a-z]+',w) else w for w in text.lower().replace('’',"'").split());src=text.lower().replace('’',"'").split()
    for c in plain.clauses(low):
        first=(sc.words(c) or [''])[0];k=next((j for j in range(pos-at,len(src)) if first in sc.words(PAST.get(src[j],src[j]))),pos-at);pos=at+k
        if re.search(r"\bnot\b|\bnever\b|n't\b|\bno\b|\bnobody\b|\bif\b|\bwould\b|\bcould\b",c):continue
        acts,_,_,sub=plain.direct(c,shot,cast,0,sub)
        for j,a in enumerate(acts[:3]):
            w=min(len(said)-1,pos+1+j);q=sc.cue_at(said,w);a['at']=0;a.update({'cue':q} if q and sc.cue_index(q,said) is not None else {'at':round(w/2.9,2)});out.append(a)
    return out,sub
def possible(a,shot,cast):
    """Only what the stage supports, tried one by one."""
    used=set();bad=[];s=sc.shot(dict(shot,actions=[a]),cast,used,bad,1);return bool(s['actions']) and not bad
def tops(place,y):
    k=next((m for m in('on_crate','on_rock') if m in sc.SETS[place]['marks']),None);return k
def directed(p,lines,ending=''):
    """A full storyboard for any words: who is there, what they do on which word, where the camera is."""
    cast=p['cast'];ids=[c['id'] for c in cast];kinds={c['id']:c for c in cast};st=[(x['set'],x['light']) for x in p['idea']['settings']] or [('stage','warm')];groups=grouped(lines);rng=random.Random(p['id']);rows=[];at=0;main=ids[0];known={c['id']:re.compile(r'\b(?:'+'|'.join(re.escape(w) for w in{c['name'].lower(),*[w for w in KIND if KIND[w][0]==c['species'] and (c['species']!='human' and (KIND[w][1] in(None,c['look'].get('ears'))) or w in c.get('role','').lower().split())]})+r')\b') for c in cast};here={};fx='';held={};prev=None;whole=' '.join(l['text'] for l in lines)
    turn=[0]*len(groups)
    for j in range(1,len(st)):
        k=next((i for i,g in enumerate(groups) if i>max([x for x in range(len(groups)) if turn[x]==j-1],default=0)-10**6 and i>0 and turn[i]<j and set(re.findall('[a-z]+',' '.join(l['text'] for l in g).lower()))&(PLACE.get(st[j][0],set()) if st[j][0]!=st[j-1][0] else LIGHT.get(st[j][1],set())) and i>=(turn.index(j-1) if j-1 in turn else 0)+1),None) or max(1,round(len(groups)*j/len(st)))
        for i in range(k,len(groups)):turn[i]=j
    for n,g in enumerate(groups):
        place,light=st[turn[n]];new=n==0 or st[turn[n-1]][0]!=place;later=n>0 and not new and st[turn[n-1]][1]!=light;text=' '.join(l['text'] for l in g);low=text.lower();said=words_of(g);y=sc.SETS[place]['marks']['center'][1]
        if new:here={};props=things(' '.join(l['text'] for i,q in enumerate(groups) if st[turn[i]][0]==place for l in q)+' '+(ending if turn[n]==len(st)-1 else ''),place)
        near=[i for i in ids if known[i].search(low)];talk=[l['who'] for l in g if l['who'] in kinds];lead=talk[0] if talk else near[0] if near else main if main in here or not here else next(iter(here));main=lead
        want=list(dict.fromkeys([lead]+talk+near));spec=[];acts=[]
        if new:want+=[i for i in ids if i not in want and (len(ids)<=2 or any(known[i].search(l['text'].lower()) or l['who']==i for q in groups[n:n+2] for l in q))]
        for i in want:
            if i in here:continue
            x,z=SPOT[ids.index(i)%5];bug=kinds[i]['species']=='bug';to=[x,y+(1.15 if bug else 0),z+(.2 if bug else 0)]
            if new and n==0 and i!=lead or new and n:spec.append(dict(who=i,at=to))
            else:spec.append(dict(who=i,at=[-2.2 if x<=0 else 2.2,to[1],.25] if n else [x-.8 if x<=0 else x+.8,to[1],z]));acts.append(dict(who=i,do='walk',to=to,at=0,seconds=1.1))
            here[i]=to
        if later:spec+=[dict(who=i,at=q) for i,q in here.items() if i not in [c['who'] for c in spec]]
        for k,v in WEATHER.items():
            if re.search(rf'\b{k}',low):fx=v
        shot=dict(set=place,light=light,props=[dict(q) for q in props],cast=[dict(who=i) for i in here],lines=g);clean=sc.shot(shot,cast,set(),[],n+1);done=[];sub=lead;pos=0
        for l in g:
            k,sub=implied(l['text'],said,pos,clean,cast,l['who'] if l['who'] in kinds else sub)
            if l.get('note'):d,_,_,_=plain.direct(l['note'],clean,cast,.3,sub);k=d+k
            done+=k;pos+=len(l['text'].split())
        for l in g:
            if l['who'] in kinds:
                w=next((x for x in l['text'].split() if sc.cue_index(x,said) is not None),None);done.append(dict(who=l['who'],do='talk',at=0,**({'cue':sc.cue_at(said,sum(len(q['text'].split()) for q in g[:g.index(l)]))})));done+=[dict(who=i,do='look',target=l['who'],at=.15) for i in here if i!=l['who']][:2]
        item=next((OBJECT.get(w,w) for w in re.findall('[a-z]+',low) if OBJECT.get(w,w) in sc.ITEMS),None)
        if item and kinds[lead]['species']!='bug' and held.get(lead)!=item and not any(a['do']=='hold' for a in done):
            w=next(i for i,x in enumerate(said) if OBJECT.get((sc.words(x) or [''])[0],(sc.words(x) or [''])[0])==item) if any(OBJECT.get((sc.words(x) or [''])[0],(sc.words(x) or [''])[0])==item for x in said) else 0;done.append(dict(who=lead,do='hold',item=item,at=0,cue=sc.cue_at(said,w)));held[lead]=item
        for a in done[:7]:
            a={k:v for k,v in a.items() if v not in('',None)}
            if a['who'] in kinds and a['who'] not in here or a.get('do')=='fall' or not possible(a,shot,cast):continue
            if a['do'] in sc.HANDY and a['target'] in [q['id'] for q in props]+list(sc.SETS[place]['props']) and not any(x['who']==a['who'] and x['do'] in('walk','run') for x in acts):
                acts.append(dict(who=a['who'],do='walk',to=a['target'],at=0,seconds=.9));a.pop('cue',None);a['at']=1.0
            if a['do'] in('walk','run','fly','jump_to','climb'):
                if sum(x['who']==a['who'] and x['do'] in('walk','run','fly','jump_to','climb') for x in acts):continue
            acts.append(a)
        mood_=(g[0].get('feel') or feel(text,n,len(groups)));pool=[tuple(x.split()) for x in MOVES[mood_]];r=rng.randrange(3);pool=pool[:1]+pool[1+r%2:]+pool[1:1+r%2]
        for j,x in enumerate(pool[:2 if len(acts)<4 else 1]):
            a=dict(who=lead,do=x[0],at=.12 if not j else 0);a.update({dict(face='face',gag='gag',look='target')[x[0]]:x[1]} if len(x)>1 else {})
            if j:a.update(cue=sc.cue_at(said,min(len(said)-1,round(len(said)*.55))));a.update({} if sc.cue_index(a['cue'],said) is not None else dict(cue='',at=.9))
            if not possible(a,shot,cast):a=dict(who=lead,do='hop' if j else 'look',at=a['at'],**({} if j else dict(target='camera')))
            acts.append(a)
        see=next((a.get('target') for a in acts if a.get('target') in [q['id'] for q in props]+list(sc.SETS[place]['props'])),None) or next((q['id'] for q in props if q['type'] in low or any(OBJECT.get(w)==q['type'] for w in re.findall('[a-z]+',low))),None);other=next((i for i in talk+near+list(here) if i!=lead and i in here),None)
        c=SHOTS[n%len(SHOTS)];walks=any(a['do'] in('walk','run','push','pull') for a in acts)
        if walks and c[0] in('close','macro') or (see or len(talk)>1) and c[0]=='close':c=('full' if walks else 'medium',c[1],c[2])
        if new:c=('full','front','push') if n==0 else ('wide','front','push')
        if prev==(c[0],c[1]):c=(c[0],next(a for a in('front','left','right') if a!=c[1]),c[2])
        prev=(c[0],c[1]);on=[lead]+([see] if see else [other] if other and (c[0]!='close' or talk) else []);snd=[]
        for k,v in NOISE.items():
            w=next((i for i,x in enumerate(said) if x.lower().startswith(k)),None)
            if w is not None and len(snd)<2:snd.append(dict(name=v,at=0,cue=sc.cue_at(said,w)))
        for a in acts:
            if a['do'] in('walk','run','fly','jump_to','climb'):here[a['who']]=a['to']
            if a['do']=='hold':held[a['who']]=a['item']
        rows.append(dict(shot,purpose=textual(text,120),camera=dict(frame=c[0],angle=c[1],move=c[2],on=on),cast=spec,actions=acts,sounds=snd,fx=[fx] if fx and place not in('lab','stage','workshop','kitchen','bedroom') else [],transition='fade' if (later or new and n) else 'cut',**({'later':True} if later else {})))
    if ending and len(rows)<40 and not same(ending,lines[-1]['text']):
        q=rows[-1];w=main;shot=dict(set=q['set'],light=q['light'],props=[dict(x) for x in q['props']],cast=[dict(who=i) for i in here],lines=[]);clean=sc.shot(shot,cast,set(),[],1);sub=next((i for i in ids if known[i].search(ending.lower()) and i in here),w);acts=[a for a in plain.direct(' '.join(PAST.get(x,x) for x in ending.lower().split()),clean,cast,.4,sub)[0] if a['do'] not in('walk','run','climb','jump_to','fall','sleep') and possible(a,shot,cast) and (a['who'] not in kinds or a['who'] in here)][:4]
        rows.append(dict(shot,purpose='The last picture. '+textual(ending,150),camera=dict(frame='full',angle='front' if prev!=('full','front') else 'left',move='pull',on=[sub]+[a['target'] for a in acts if a.get('target') in [x['id'] for x in q['props']]][:1]),actions=acts+[dict(who=sub,do='look',target='camera',at=2.4),dict(who=sub,do='face',face='happy',at=2.4)],cast=[],sounds=[],fx=q['fx'],transition='cut',seconds=3.4))
    else:rows[-1]['actions'].append(dict(who=main,do='nod',at=.9,cue='end'))
    return finish(rows)
def grounded(p,rows,music):
    """When a line says that somebody climbs, the picture has to show it."""
    from . import scene
    b,_=sc.board(dict(music=music,shots=copy.deepcopy(rows)),p['cast']);kinds={c['name']:c['id'] for c in p['cast']}
    for x in [x for x in scene.resolve(b,p['cast'])[1] if x['kind']=='words']:
        r=rows[x['n']-1];w=next((i for n,i in kinds.items() if n in x['text']),p['cast'][0]['id']);top=tops(r['set'],0);y=sc.SETS[r['set']]['marks']['center'][1]
        if not top:
            if not any(q['id']=='step_up' for q in r['props']):
                for q in rows:
                    if q['set']==r['set'] and len(q['props'])<6 and not any(z['id']=='step_up' for z in q['props']):q['props'].append(dict(id='step_up',type='crate',at=[-1.75,y,.1]))
            top=[-1.75,y+.52,.14]
        r['actions']=[a for a in r['actions'] if not(a['who']==w and a['do'] in('walk','run','climb','jump_to'))]
        if 'climbs up' in x['text']:r['actions'].append(dict(who=w,do='climb',to=top,at=.1))
        else:
            c=next((c for c in r['cast'] if c['who']==w),None)
            if c is None:c=dict(who=w);r['cast'].append(c)
            c['at']=top;r['actions'].append(dict(who=w,do='climb',to='left',at=.2))
    return rows
def board(p,ctx):
    from . import storyboard
    ctx.note('Planning the scenes',.3,True);lines=storyboard.lines(p);r=realise(p,p['cast']) if not (p['brief'].get('script') or '').strip() else None
    if r and [l['text'] for s in r[0] for l in s['lines']]==[l['text'] for l in lines]:
        rows,tale,said,_=r;it=iter(lines);mus=p['script'].get('mood') or tale['music']
        for s in rows:s['lines']=[next(it) for _ in s['lines']]
        out,note=checked(p,rows,mus,max((n for n,s in enumerate(rows) if s.get('cover')),default=None));out['board_notes']=said+out['board_notes'];return out,note+(' '+' '.join(said) if said else '')
    i=p['idea'];hand=(i.get('plan') or {}).get('kind')!='script' and not (p['brief'].get('script') or '').strip();mus=p['script'].get('mood') or mood([dict(feel=l.get('feel') or feel(l['text'],n,len(lines))) for n,l in enumerate(lines)]);rows=grounded(p,directed(p,lines,i.get('payoff') or '' if hand else ''),mus);return checked(p,rows,mus)
