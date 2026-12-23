"""The writers' room: shared house style, JSON shapes and the flat scene format used when talking to the model that writes."""
from .core import *
from . import stagecraft as sc
HOUSE='''You work at a tiny cartoon studio. House style: deadpan micro-stories. A calm narrator speaks over ink-outlined 2D cartoon characters who live in hand-painted 3D sets.
Rules of the house:
- Open on an odd, visible action or question within two seconds. No greeting, no scene-setting, no "did you know".
- One want, one obstacle that gets worse, one ending that answers the opening image. Warm or ironic, never preachy, no stated moral.
- Plain spoken English, short sentences, concrete nouns, active verbs. Never use hype words, em dashes, emojis or calls to subscribe.
- Everything original. No brands, living people, or characters from other films, shows or channels.
- The story must still make sense with the sound off.'''
S=lambda about='',**k:dict(type='string',**({'description':about} if about else {}),**k)
E=lambda opts,about='':dict(type='string',enum=list(opts),**({'description':about} if about else {}))
NUM=lambda about='':dict(type='number',**({'description':about} if about else {}))
INT=lambda about='':dict(type='integer',**({'description':about} if about else {}))
YES=lambda about='':dict(type='boolean',**({'description':about} if about else {}))
def L(items,lo=0,hi=0,about=''):
    d=dict(type='array',items=items)
    if lo:d['minItems']=lo
    if hi:d['maxItems']=hi
    if about:d['description']=about
    return d
def O(need='',**props):return dict(type='object',properties=props,required=need.split() if need!='*' else list(props),additionalProperties=False)
def stage_list(sets=None):
    """What the animation skill can stage, in as few words as possible."""
    return 'Sets: '+' '.join(f'[{k}] {sc.NOTES[k]}' for k in (sets or sc.SETS))+'\nProps that can be added anywhere: '+', '.join(sc.PROPS)+'.\nHand-held items: '+', '.join(sc.ITEMS)+'.\nCharacters: human, robot (tiny, knee-high), animal (cat, bunny, bear, mouse or dog ears, walks upright), bug (small, flies, can glow, has no hands).'
def acts_list():
    need=lambda v:{'push':'target to enter'}.get(v['needs'],v['needs']);f=lambda t:' '.join(k+(f'({need(v)})' if v['needs'] else '') for k,v in t.items())
    p=lambda ks:' '.join(k+(f'({sc.PACTS[k]["needs"]})' if sc.PACTS[k]['needs'] else '') for k in ks)
    return f'''Character actions: {f(sc.ACTS)}. Bugs only: {" ".join(sc.BUGOK)} on off blink(pattern).
Prop actions, any prop: {p([k for k in sc.PACTS if k not in("on","off","flicker","blink","open","close")])}. Light props ({", ".join(sc.LIT)}): on off flicker blink(pattern). Opening props ({", ".join(sc.OPENS)}): open close.
push and pull work on loose things only: {", ".join(sc.LOOSE)}.
who "fx" with do {" ".join(sc.V["bursts"])} (target). who "text" with do label (text up to 28 characters, target) puts an arrow label on screen.
Faces: {" ".join(sc.FACES)}. Symbols (gag): {" ".join(sc.GAGS)}. Patterns: slow, fast, broken, reply (short short long, once), pair (two short), heartbeat.
Extra look/point targets: {" ".join(sc.GAZE)}.'''
def shot_shape(spoken):
    """spoken=True: lines carry text (revisions). False: lines are numbers from the script (first storyboard)."""
    act=O('who do',who=S(),do=S(),cue=S('1 to 3 words spoken in this scene; the action starts on them. "end" means after the last word. Leave out to count from the start of the scene'),at=NUM('seconds after the cue, or after the scene starts'),to=S(),target=S(),enter=E(['left','right'],'push and pull only: the thing is brought in from this side'),face=E(sc.FACES),gag=E(sc.GAGS),item=E(sc.ITEMS),pattern=E(sc.V['patterns']),then=E(['on','off','flicker']),seconds=NUM('how long it lasts'),text=S())
    line=O('who text',id=S(),who=S('narrator or a character id'),text=S(),pause=NUM('seconds of silence before the line'),feel=E(sc.FEELS)) if spoken else INT()
    return O('purpose set light frame on angle move cast lines actions transition',id=S(),purpose=S('why this scene exists, in under 12 words'),set=E(sc.SETS),light=E(sc.V['lights']),frame=E(sc.FRAMES),on=L(S(),1,3,'who or what must be in frame'),angle=E(sc.ANGLES),move=E(sc.CAMERA),tilt=NUM('tilted horizon in degrees, -12 to 12'),
     cast=L(O('who',who=S(),at=S('mark, prop or character id; leave out if they have not moved since the last scene'),facing=E(['left','right','camera']),face=E(sc.FACES),item=E(sc.ITEMS+['none']),state=E(['on','off']+list(sc.V['patterns']))),0,4),
     props=L(O('id type at',id=S(),type=E(sc.PROPS),at=S(),color=S(),text=S(),scale=NUM(),state=S()),0,3,'only props the set does not already have'),state=L(O('*',prop=S(),is_=S()),0,4,'light or door states that must differ from the last scene'),fx=L(E(sc.V['fx']),0,2),
     lines=L(line,0,4),actions=L(act,1,9),sounds=L(O('name',name=E(sc.SOUNDS),cue=S(),at=NUM()),0,3),transition=E(sc.CUTS,'how this scene begins'),later=YES('true if time has passed since the last scene'),seconds=NUM('minimum length; needed when nobody speaks'),tail=NUM('seconds to hold after the last word'),ending=E(['fade','iris']),music=E(['out','swell']))
def unflat(f,script=None):
    """Flat scene from the model to saved scene data."""
    r={k:v for k,v in f.items() if k not in('frame','on','angle','move','tilt','state','lines')};r['camera']={k:f[k] for k in('frame','on','angle','move','tilt') if k in f};r['state']={x['prop']:x.get('is_',x.get('is')) for x in f.get('state') or [] if isinstance(x,dict) and x.get('prop')}
    r['lines']=[dict(who=script[n-1]['who'],text=script[n-1]['text'],**({'feel':script[n-1]['feel']} if script[n-1].get('feel') else {})) for n in f.get('lines') or [] if isinstance(n,int) and 0<n<=len(script)] if script else f.get('lines') or []
    return r
def flat(s):
    c=s['camera'];f={k:s[k] for k in('id','purpose','set','light','transition','ending','music','later') if s.get(k)};f.update({k:c[k] for k in('frame','on','angle','move','tilt') if k in c})
    f['cast']=s['cast'];f['lines']=s['lines'];f['actions']=[{k:v for k,v in a.items() if k!='id'} for a in s['actions']]
    for k in('props','fx','sounds'):
        if s[k]:f[k]=s[k]
    if s['state']:f['state']=[dict(prop=k,is_=v) for k,v in s['state'].items()]
    for k,d in(('seconds',0),('tail',.3)):
        if s[k]!=d:f[k]=s[k]
    return f
