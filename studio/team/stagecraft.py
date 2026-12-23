"""What the cartoon engine can stage, and the rules a storyboard must follow. Prompts, checks, the editor and the animator all read this one list."""
import copy,math,re
from .core import *
V=read(ENGINE/'vocabulary.json')
FEELS=['curious','warm','hushed','tense','startled','excited','proud','playful','sad']   # how a line is read; the sound of each is in voice.DELIVERY
SETS,PROPS,ITEMS,FACES=V['sets'],V['props'],V['items'],V['faces']
FRAMES=['wide','full','medium','close','macro']
ANGLES=['front','left','right','side_left','side_right','low','high','top','reverse','over_left','over_right']
CAMERA=['hold','push','pull','orbit_left','orbit_right','pan_left','pan_right','rise','drop','snap','tilt_up','handheld']
CUTS=['cut','whip','fade','iris']
SPECIES=['human','robot','animal','bug']
GAGS=['exclaim','question','zzz','dots','note','sweat','heart','idea','anger','sparkle']
SPOTS=['left','center','right','far_left','far_right','back','front']
GAZE=['camera','up','down','left','right','sky','away']
MOODS=['playful','tender','curious','tense','grand']
SOUNDS=['click','buzz','zap','pop','ding','thud','whoosh','boing','creak','rattle','ratchet','chime','splash','rumble','slap','sting','drip','beep','scrape']
NOTES=dict(
 porch='Wooden house porch. Door left of centre. Wall switch, then a wall lamp to its right, with a crate under the lamp: a small character must stand at on_crate to reach the lamp. Window and plant far right, chair far left. Steps lead down to a yard with a fence and trees. Flying characters hover at near_lamp, railing_top or over_yard.',
 workshop='Timber workshop. Bench with tools on the left, a big machine with a screen on the right, window behind.',
 kitchen='Sunny kitchen. Counter on the left, stove on the right, table in front (marks table_left and table_right stand beside it).',
 bedroom='Blue bedroom. Bed on the left, bedside lamp, window in the middle, books on the right.',
 lab='Teal laboratory. Bench with flasks and a globe on the left, machine on the right, a red button on the floor in the middle.',
 street='Town street with shops. Street lamp on the right, bench on the left, mailbox far right, road in front.',
 meadow='Grassy hills with flowers and trees. Rock on the left (on_rock stands on it), bush on the right.',
 desert='Red canyon desert with cactus and mesas.',moon='Grey moon surface, Earth in the sky, rocket on the right, sign on the left.',
 ship='Deck of a wooden sailing ship at sea. Wheel on the right, barrel on the left, crate with a lantern far right.',stage='Plain painted studio with a small round platform. Good for explaining one object.')
LOOKS=dict(hair=['none','bald','bowl','messy','long','curly','bun'],hat=['none','cap','beanie','top_hat','bowler','chef','hardhat','captain','crown','wizard','headlamp'],outfit=['none','shirt','stripes','overalls','apron','jacket','coat','suit','robe','vest','dress'],extra=['none','glasses','moustache','beard','scarf','bowtie','backpack'],ears=['cat','bunny','bear','mouse','dog'],eyes=['dot','round'])
COLOURS=['head','body','accent','limb','legs','hairColor','hatColor']
# name: needs, default seconds (None = lasts until the shot ends), short description, group
A=lambda needs,secs,about,group:dict(needs=needs,secs=secs,about=about,group=group)
ACTS=dict(
 walk=A('to',None,'walk to a mark, prop or character','Move'),run=A('to',None,'run there','Move'),jump_to=A('to',.6,'jump onto or across to it','Move'),climb=A('to',1.4,'climb up to it','Move'),slide=A('to',.8,'slide there without steps','Move'),push=A('push',None,'walk behind a loose thing and push it along','Move'),pull=A('push',None,'drag a loose thing along behind','Move'),fly=A('to',None,'fly there (flying characters)','Move'),
 hop=A('',.5,'small jump on the spot','Move'),spin=A('',1.4,'spin around','Move'),fall=A('',None,'topple over','Move'),appear=A('',None,'pop into view','Move'),vanish=A('',None,'disappear','Move'),
 look=A('target',None,'eyes and head turn to something','React'),turn=A('to',None,'turn to left, right, camera or back','React'),face=A('face',None,'change expression','React'),gag=A('gag',1.4,'comic symbol over the head','React'),
 recoil=A('',.75,'jerk back in surprise','React'),nod=A('',.8,'nod','React'),shake=A('',.8,'shake head','React'),shrug=A('',1.1,'shrug','React'),think=A('',1.6,'hand to chin','React'),facepalm=A('',1.4,'hand to face','React'),shiver=A('',1.3,'shiver','React'),cower=A('',1.4,'duck and cover','React'),wobble=A('',1,'sway dizzily','React'),sleep=A('',None,'fall asleep','React'),
 reach=A('target',None,'stretch a hand to something close','Hands'),touch=A('target',None,'rest a hand on it','Hands'),press=A('target',.7,'press or flip it','Hands'),fix=A('target',2,'work on it with a tool','Hands'),point=A('target',None,'point at something, any distance','Hands'),pat=A('target',1.2,'pat it','Hands'),
 wave=A('',1.3,'wave','Hands'),raise_=None,clap=A('',1.2,'clap','Hands'),celebrate=A('',1.7,'both arms up, bouncing','Hands'),talk=A('',1.6,'gesture while speaking','Hands'),hold=A('item',None,'hold an item','Hands'),drop=A('',None,'let go of the item','Hands'),settle=A('',None,'arms return to rest','Hands'),
 lean=A('',1.2,'lean in','Body'),crouch=A('',1.4,'crouch','Body'),sit=A('',None,'sit','Body'),stomp=A('',.6,'stomp','Body'))
del ACTS['raise_'];ACTS['raise']=A('',1.4,'lift a hand or item high','Hands')
GLOW=dict(on=A('',None,'start glowing','Light'),off=A('',None,'stop glowing','Light'),blink=A('pattern',None,'glow in a pattern','Light'))
PACTS=dict(on=A('',None,'switch on, steady','Light'),off=A('',None,'switch off','Light'),flicker=A('',None,'faulty flicker','Light'),blink=A('pattern',None,'blink in a pattern','Light'),
 open=A('',None,'open or pull','Parts'),close=A('',None,'close or push back','Parts'),shake=A('',.6,'rattle','Motion'),spin=A('',None,'spin','Motion'),move=A('to',.8,'travel to a mark, prop or character and stay there','Motion'),slide_in_left=A('',1.2,'slide in from the left to its usual place, for things dragged or pushed in','Motion'),slide_in_right=A('',1.2,'slide in from the right to its usual place, for things dragged or pushed in','Motion'),pop=A('',None,'pop into view','Motion'),hide=A('',None,'disappear','Motion'),fall=A('',.6,'tip over','Motion'),tilt=A('',.5,'tilt','Motion'),grow=A('',.6,'grow bigger','Motion'),rise=A('',1.5,'float up','Motion'),launch=A('',2,'blast off upward','Motion'),bounce=A('',.8,'springy bounce','Motion'))
LIT=['lamp','switch','window','bulb','lantern','street_lamp','campfire','machine','house','button','rocket']
OPENS=['door','box','toolbox','lever','button']
LOOSE=['crate','barrel','table','chair','ladder','rock','bucket','gear','plant','cactus','rocket','bench','book','battery','jar','machine','bell','box','toolbox','boat','globe','telescope','lantern','mailbox','balloon']   # a character can push or drag these
HANDY=['reach','touch','press','fix','pat']
BUGOK=['fly','jump_to','hop','spin','appear','vanish','look','turn','face','gag','recoil','nod','shake','wobble','sleep','talk','lean','fall']
SIZE=dict(human=1.36,robot=.8,animal=1,bug=.42)
DIMS=dict(human=(.36,.39,.5,.46),robot=(.17,.35,.47,.48),animal=(.21,.36,.49,.42),bug=(0,.4,.36,.2))
def touch(s,t):
    """How close counts as touching: the hand meets the surface of a prop, not its centre."""
    k=SETS[s['set']]['props'].get(t) or next((x for x in s['props'] if x['id']==t),None);return min(.2,V['kinds'][k['type']]['radius']*.75) if k else .22
def height(c):
    s=SIZE[c['species']]*c.get('size',1)*1.0;leg,b,h,_=DIMS[c['species']];return s if c['species']=='bug' else (leg+b+h*.92)*s
RANGE=dict(lead=(0,3),tail=(0,4),seconds=(0,12),amount=(.2,2),tilt=(-15,15),shift=(-.4,.4),lift=(-.3,.3))
def public():
    """The controls the editor may show. Anything not listed here is not supported and is never offered."""
    return dict(sets={k:dict(note=NOTES[k],marks=list(v['marks']),props={a:b['type'] for a,b in v['props'].items()}) for k,v in SETS.items()},lights=V['lights'],props=PROPS,items=ITEMS,faces=FACES,feels=FEELS,fx=V['fx'],bursts=V['bursts'],patterns=list(V['patterns']),frames=FRAMES,angles=ANGLES,moves=CAMERA,cuts=CUTS,gags=GAGS,gaze=GAZE,moods=MOODS,sounds=SOUNDS,looks=LOOKS,colours=COLOURS,species=SPECIES,acts=ACTS,glow=GLOW,prop_acts=PACTS,lit=LIT,opens=OPENS,loose=LOOSE,bug_acts=BUGOK,ranges=RANGE)
def newid(k,used):
    while True:
        i=k+secrets.token_hex(3)
        if i not in used:used.add(i);return i
def num(v,lo,hi,d,name,bad):
    if v in (None,''):return d
    if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v):bad.append(f'{name} must be a number');return d
    return round(min(hi,max(lo,float(v))),3)
def words(t):return re.findall(r"[a-z0-9']+",str(t).lower().replace('’',"'").replace('-',' '))
def cue_index(cue,said):
    """Position of the first word of `cue` inside the spoken words, or None."""
    c,flat=words(cue),[]
    for i,w in enumerate(said):flat+=[(x,i) for x in words(w)]
    for i in range(len(flat)-len(c)+1):
        if c and all(flat[i+k][0]==c[k] for k in range(len(c))):return flat[i][1]
    return None
def cue_at(said,k):
    """The shortest cue that points at word k and no earlier one."""
    w=[re.sub(r"^\W+|\W+$",'',x) for x in said]
    for n in range(1,5):
        c=' '.join(w[k:k+n])
        if cue_index(c,said)==k:return c
    return w[k]
def options(shot,cast):
    """Every name an action in this shot may point at."""
    st=SETS[shot['set']];return dict(marks=list(st['marks']),props={**{k:v['type'] for k,v in st['props'].items()},**{x['id']:x['type'] for x in shot['props']}},cast=[c['who'] for c in shot['cast']])
def spot(v,o,bad,where,also=()):
    if isinstance(v,list):
        if len(v)==3 and all(isinstance(x,(int,float)) and not isinstance(x,bool) and abs(x)<12 for x in v):return [round(float(x),2) for x in v]
        bad.append(f'{where}: a position needs three numbers');return None
    if v in o['marks'] or v in o['props'] or v in o['cast'] or v in also:return v
    bad.append(f'{where}: "{v}" is not in this set. Marks: {", ".join(o["marks"])}. Props: {", ".join(o["props"])}. Characters: {", ".join(o["cast"])}'+(f'. Also: {", ".join(also)}' if also else ''));return None
def pick(v,opts,d,name,bad):
    if v in (None,''):return d
    if v in opts:return v
    bad.append(f'{name}: "{v}" is not supported. Use one of: {", ".join(opts)}');return d
def shot(raw,cast,used,bad,n,said=None):
    """One clean shot, or a list of plain-language problems. Only supported controls survive."""
    w=f'Scene {n}';kinds={c['id']:c['species'] for c in cast};r=raw if isinstance(raw,dict) else {}
    i=r.get('id');i=i if isinstance(i,str) and re.fullmatch(r's[0-9a-z]{1,8}',i) and i not in used else newid('s',used);used.add(i)
    s=dict(id=i,purpose=str(r.get('purpose') or '')[:200],set=pick(r.get('set'),list(SETS),'porch',f'{w} location',bad),light=pick(r.get('light'),V['lights'],'day',f'{w} light',bad))
    if not r.get('set'):bad.append(f'{w} needs a location')
    s['props']=[]
    for q in (r.get('props') or [])[:6]:
        if not isinstance(q,dict) or q.get('type') not in PROPS:bad.append(f'{w}: prop type "{q.get("type") if isinstance(q,dict) else q}" is not available. Use: {", ".join(PROPS)}');continue
        pid=re.sub('[^a-z0-9_]','',str(q.get('id') or q['type']).lower())[:20] or q['type']
        if pid in SETS[s['set']]['props'] or pid in kinds:pid+='_2'
        x=dict(id=pid,type=q['type'],at=q.get('at') or 'center')
        for k in ('turn','scale'):
            if q.get(k) not in (None,''):x[k]=num(q[k],-180 if k=='turn' else .3,180 if k=='turn' else 2.5,0 if k=='turn' else 1,f'{w} prop {k}',bad)
        if re.fullmatch('#[0-9a-fA-F]{6}',str(q.get('color') or '')):x['color']=q['color'].lower()
        if q.get('text'):x['text']=str(q['text'])[:24]
        if q.get('state'):x['state']=str(q['state'])
        s['props'].append(x)
    # anyone the camera or an action mentions is in the scene, even if the list forgot them
    rows=list(r.get('cast') or [])[:5];here={c.get('who') if isinstance(c,dict) else c for c in rows};m=(r.get('camera') or {}).get('on') or [];m=[m] if isinstance(m,str) else list(m)
    for x in [a.get('who') for a in (r.get('actions') or []) if isinstance(a,dict)]+m+[l.get('who') for l in (r.get('lines') or []) if isinstance(l,dict)]:
        if isinstance(x,str) and x in kinds and x not in here:here.add(x);rows.append(dict(who=x))
    s['cast']=[]
    for c in rows[:6]:
        who=c.get('who') if isinstance(c,dict) else c
        if who not in kinds:bad.append(f'{w}: "{who}" is not in the cast ({", ".join(kinds)})');continue
        if who in [x['who'] for x in s['cast']]:continue
        c=c if isinstance(c,dict) else {};x=dict(who=who)
        for k,opts in (('facing',['left','right','camera']),('face',FACES),('item',ITEMS+['none']),('view',['front','back'])):
            if c.get(k):x[k]=pick(c[k],opts,None,f'{w} {who} {k}',bad)
        if c.get('at'):x['at']=c['at']
        if c.get('state') and kinds[who]=='bug':x['state']=pick(c['state'],['on','off']+list(V['patterns']),None,f'{w} {who} glow',bad)
        s['cast'].append({k:v for k,v in x.items() if v is not None})
    o=options(s,cast)
    for x in s['props']:x['at']=spot(x['at'],dict(o,props={k:v for k,v in o['props'].items() if k!=x['id']}),bad,f'{w} prop {x["id"]}') or 'center'
    for x in s['cast']:
        if 'at' in x:
            x['at']=spot(x['at'],o,bad,f'{w} position of {x["who"]}')
            if x['at'] is None or x['at']==x['who']:del x['at']
    c=r.get('camera') or {};on=c.get('on') or [];on=[on] if isinstance(on,str) else on;ok=[]
    for v in on[:4]:
        v=spot(v,o,bad,f'{w} camera target')
        if v and v not in ok:ok.append(v)
    s['camera']=dict(frame=pick(c.get('frame'),FRAMES,'full',f'{w} framing',bad),on=ok or o['cast'][:2] or [list(o['props'])[0] if o['props'] else 'center'],angle=pick(c.get('angle'),ANGLES,'front',f'{w} angle',bad),move=pick(c.get('move'),CAMERA,'push',f'{w} camera move',bad))
    for k in ('amount','tilt','shift','lift'):
        if c.get(k) not in (None,'',0):s['camera'][k]=num(c[k],*RANGE[k],0,f'{w} camera {k}',bad)
    if c.get('follow') is False:s['camera']['follow']=False
    s['state']={}
    for k,v in (r.get('state') or {}).items():
        if k not in o['props']:bad.append(f'{w}: "{k}" is not a prop here');continue
        t=o['props'][k];opts=['on','off','flicker']+list(V['patterns']) if t in LIT else [];opts+=['open','closed'] if t in OPENS else [];opts+=['hidden']
        v=pick(v,opts,None,f'{w} state of {k}',bad)
        if v:s['state'][k]=v
    s['fx']=[x for x in (r.get('fx') or []) if x in V['fx']][:3]
    s['lines']=[]
    for l in (r.get('lines') or [])[:6]:
        if not isinstance(l,dict) or not str(l.get('text') or '').strip():continue
        t=' '.join(str(l['text']).split());who=l.get('who') or 'narrator'
        if who!='narrator' and who not in kinds:bad.append(f'{w}: speaker "{who}" is not in the cast');who='narrator'
        if len(t)>240 or len(t.split())>42:bad.append(f'{w}: keep each line under 42 words')
        if not re.search('[A-Za-z0-9]',t):bad.append(f'{w}: a line needs words');continue
        li=l.get('id');li=li if isinstance(li,str) and re.fullmatch(r'l[0-9a-z]{1,8}',li) and li not in used else newid('l',used);used.add(li)
        x=dict(id=li,who=who,text=t[:240])
        if l.get('pause') not in (None,'',0):x['pause']=num(l['pause'],0,3,0,f'{w} pause',bad)
        if l.get('feel') in FEELS:x['feel']=l['feel']
        s['lines'].append(x)
    heard=[t for l in s['lines'] for t in l['text'].split()] if said is None else said
    s['actions']=[]
    for a in (r.get('actions') or [])[:24]:
        x=action(a,s,o,kinds,heard,used,bad,w)
        if x:s['actions'].append(x)
    s['sounds']=[]
    for a in (r.get('sounds') or [])[:10]:
        if not isinstance(a,dict) or a.get('name') not in SOUNDS:bad.append(f'{w}: sound "{a.get("name") if isinstance(a,dict) else a}" is not available. Use: {", ".join(SOUNDS)}');continue
        s['sounds'].append(dict(name=a['name'],at=num(a.get('at'),-3,15,0,f'{w} sound time',bad),cue=cue(a.get('cue'),heard,bad,f'{w} sound')))
    s['transition']=pick(r.get('transition'),CUTS,'cut',f'{w} transition',bad)
    if r.get('ending') in ('fade','iris'):s['ending']=r['ending']
    if r.get('later'):s['later']=True
    if r.get('music') in ('out','swell'):s['music']=r['music']
    if r.get('captions') is False:s['captions']=False
    for k,d in (('lead',.12),('tail',.3),('seconds',0)):s[k]=num(r.get(k),*RANGE[k],d,f'{w} {k}',bad)
    if not s['lines'] and s['seconds']<1.2:s['seconds']=max(s['seconds'],2.2)
    return s
def cue(v,heard,bad,where):
    v=' '.join(str(v or '').split())[:80]
    if v and v!='end' and cue_index(v,heard) is None:bad.append(f'{where}: the words "{v}" are not spoken in this scene');return ''
    return v
def action(a,s,o,kinds,heard,used,bad,w):
    if not isinstance(a,dict):return None
    who,do=a.get('who'),a.get('do');at=num(a.get('at'),-3,15,0,f'{w} action time',bad);c=cue(a.get('cue'),heard,bad,f'{w} {who} {do}')
    i=a.get('id');i=i if isinstance(i,str) and re.fullmatch(r'a[0-9a-z]{1,8}',i) and i not in used else newid('a',used);used.add(i)
    x=dict(id=i,who=who,do=do,at=at);x.update(cue=c) if c else None
    if a.get('seconds') not in (None,'',0):x['seconds']=num(a['seconds'],.1,10,1,f'{w} action length',bad)
    if who=='fx':
        if do not in V['bursts']:bad.append(f'{w}: effect "{do}" is not available. Use: {", ".join(V["bursts"])}');return None
        t=spot(a.get('target'),o,bad,f'{w} {do}');x['target']=t or 'center'
        if a.get('amount'):x['amount']=num(a['amount'],.2,2.5,1,f'{w} amount',bad)
        return x
    if who=='text':
        t=' '.join(str(a.get('text') or '').split())
        if not t or len(t)>28:bad.append(f'{w}: an on-screen label needs 1 to 28 characters');return None
        x.update(do='label',text=t,target=spot(a.get('target'),o,bad,f'{w} label') or 'center');x.setdefault('seconds',1.8);return x
    if who in kinds:
        if who not in o['cast']:bad.append(f'{w}: {who} acts but is not in this scene');return None
        bug=kinds[who]=='bug';table={**{k:v for k,v in ACTS.items() if not bug or k in BUGOK},**(GLOW if bug else {})}
        if bug and do in ('walk','run','slide','climb'):do=x['do']='fly'
        if not bug and do=='fly':do=x['do']='jump_to'
    elif who in o['props']:
        t=o['props'][who];table={k:v for k,v in PACTS.items() if (k not in ('on','off','flicker','blink') or t in LIT) and (k not in ('open','close') or t in OPENS)}
    else:bad.append(f'{w}: "{who}" is not a character or prop here');return None
    if do not in table:bad.append(f'{w}: {who} cannot "{do}". Supported: {", ".join(table)}');return None
    k=table[do]['needs']
    if k=='to':
        v=a.get('to') or a.get('target')
        if do=='turn':
            v=pick(v,['left','right','camera','back'],None,f'{w} {who} turn',bad)
        else:v=spot(v,o,bad,f'{w} {who} {do}') if v else bad.append(f'{w}: {who} {do} needs a place')
        if not v or v==who:return None
        x['to']=v
    if k=='push':
        v=a.get('target');here=[n for n,t in o['props'].items() if t in LOOSE]
        if v not in here:bad.append(f'{w}: {who} can only {do} a loose thing. Here: {", ".join(here) or "nothing, add one first"}');return None
        x['target']=v
        if a.get('to') and a['to']!=v:
            q=spot(a['to'],o,bad,f'{w} {who} {do}')
            if not q or q==who:return None
            x['to']=q
        if a.get('enter') in('left','right'):x['enter']=a['enter']
    if k=='target':
        v=a.get('target') or a.get('to')
        if not v:bad.append(f'{w}: {who} {do} needs a target');return None
        v=spot(v,o,bad,f'{w} {who} {do}',GAZE if do in ('look','point') else ())
        if not v or v==who:return None
        x['target']=v
    if k=='face':
        x['face']=pick(a.get('face'),FACES,None,f'{w} {who} expression',bad)
        if not x['face']:return None
    if k=='gag':
        x['gag']=pick(a.get('gag'),GAGS,None,f'{w} {who} symbol',bad)
        if not x['gag']:return None
    if k=='item':
        x['item']=pick(a.get('item'),ITEMS,None,f'{w} {who} item',bad)
        if not x['item']:return None
    if k=='pattern':
        x['pattern']=pick(a.get('pattern'),list(V['patterns']),'slow',f'{w} {who} pattern',bad)
        if a.get('then') in ('on','off','flicker'):x['then']=a['then']
    if a.get('amount') and do in ('hop','lean','rise'):x['amount']=num(a['amount'],.1,3,1,f'{w} amount',bad)
    return x
def board(raw,cast):
    """Clean a whole storyboard. Returns (board, problems)."""
    bad=[];used=set();rows=raw.get('shots') if isinstance(raw,dict) else None
    if not isinstance(rows,list) or not rows:return dict(shots=[],music='playful'),['The storyboard has no scenes.']
    if len(rows)>40:bad.append('Use 40 scenes or fewer.')
    b=dict(music=pick(raw.get('music'),MOODS,'playful','Music mood',bad),shots=[shot(r,cast,used,bad,n+1) for n,r in enumerate(rows[:40])])
    if 'music_level' in raw:b['music_level']=num(raw['music_level'],0,100,55,'Music level',bad)
    return b,bad
WHERE={'under','by','on','near','at','in','behind','beside','above','over','inside','below'}
def human(t,cast=()):
    """Notes written by the model sometimes use stage names such as under_lamp or toolbox1. Say them in plain words."""
    def place(m):
        a,w=m[1],m[2].split('_')
        if w[0] in WHERE:return f'{w[0]} the {" ".join(w[1:])}'
        return (a+' ' if a else '')+('the ' if w[0]=='far' else '')+' '.join(w)
    t=re.sub(r'\b(?:(to|at|on|in) )?([a-z]+(?:_[a-z0-9]+)+)\b',place,str(t or ''));t=re.sub(r'\b('+'|'.join(sorted(PROPS,key=len,reverse=True))+r')\d+\b',r'\1',t)
    for c in cast:t=re.sub(r'\b'+re.escape(c['id'])+r'\b',c['name'],t)
    return t
