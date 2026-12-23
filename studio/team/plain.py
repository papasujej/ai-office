"""Plain-English stage directions without a model. Used when Claude is off, and for simple notes that need no interpretation."""
from .core import *
from . import scene,stagecraft as sc
NUMBER=dict(a=1,an=1,one=1,two=2,three=3,four=4,five=5,six=6,seven=7,eight=8,nine=9,ten=10,eleven=11,twelve=12,first=1,second=2,third=3,fourth=4,fifth=5,sixth=6,seventh=7,eighth=8,ninth=9,tenth=10)
FACE=dict(happy='smil|grin|happy|pleased|cheerful',joy='laugh|joy|delight|beam',sad='sad|frown|sigh|cries|cry|disappoint',angry='angry|angrily|furious|scowl|mad',surprised='surprise|gasp|shock|stunned|astonish',worried='worr|nervous|anxious|afraid|scared',curious='curious|puzzled|confus|wonders?|intrigued',tired='tired|exhausted|yawn',smug='smug|proud',calm='calm|relax|relieved',determined='determin|focus|serious',love='love|adore',deadpan='deadpan|blank')
SIMPLE=dict(recoil='recoil|flinch|startle|jumps? back|steps? back',facepalm='facepalm',celebrate='celebrat|cheer',clap='clap|applaud',nod='nod',shake="shakes? (?:its|his|her|their|the) head|says? no",shrug='shrug',shiver='shiver|trembl',cower='cower|duck|hides',wobble='wobbl|sway|stagger',sleep='sleep|asleep|doze',fall='falls? over|trip|toppl|collapse',sit='sits?\\b|sit down',crouch='crouch|kneel',stomp='stomp',wave='wave',think='think|ponder|consider',spin='spins?\\b|twirl',hop='\\bhops?\\b')
AIM=dict(look='notic|spots?\\b|sees?\\b|looks?\\b|glanc|watch|stares?|gaz|faces?\\b',reach='reach',press='press|push|flips?\\b|hits?\\b|click|switches\\b',fix='fix|repair|tighten|works? on|adjust',touch='touch|taps?\\b',point='point',pat='\\bpats?\\b|strok')
GO=dict(run='runs?\\b|rush|hurr|dash|sprint',climb='climb',jump_to='jumps? (?:on|onto|to|up)',fly='\\bfl(?:y|ies)\\b|flutter|hover|floats?',walk='walks?|goes\\b|go to|steps? (?:to|up|over|onto)|heads? (?:to|over)|move[sd]? to|cross|return')
def seconds(t):
    """'half a second' -> .5, '1.5 seconds' -> 1.5, 'a beat' -> .4. None if no time is given."""
    if re.search(r'half (?:a |of a )?sec',t):
        m=re.search(r'(\w+) and (?:a )?half',t);return .5+(NUMBER.get(m[1],0) if m else 0)
    if re.search(r'quarter (?:of )?(?:a )?sec',t):return .25
    m=re.search(r'(\d*\.?\d+)\s*(?:s\b|sec)',t)
    if m:return float(m[1])
    m=re.search(r'\b(a|an|one|two|three|four|five) (?:full |whole )?sec',t)
    if m:return float(NUMBER[m[1]])
    if re.search(r'\ba (?:beat|moment|bit)\b',t):return .4
def scenes(t,tl):
    """Scene numbers named in a note: 'scene 3', 'scenes 2 and 4', 'the last scene', 'at 0:12'."""
    n=len(tl['shots']);out=[]
    for m in re.finditer(r'\b(?:scenes?|shots?)\s+((?:\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)(?:\s*(?:,|and|&|to|-)\s*(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten))*)',t):
        q=[int(x) if x.isdigit() else NUMBER[x] for x in re.findall(r'\d+|[a-z]+',m[1]) if x.isdigit() or x in NUMBER]
        if re.search(r'\bto\b|-',m[1]) and len(q)==2:q=list(range(q[0],q[1]+1))
        out+=q
    for m in re.finditer(r'\b(first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth) (?:scene|shot)\b',t):out.append(NUMBER[m[1]])
    if re.search(r'\b(?:last|final) (?:scene|shot)\b|\bthe ending\b',t):out.append(n)
    if re.search(r'\b(?:opening|hook)\b',t):out.append(1)
    for m in re.finditer(r'\b(\d{1,2}):(\d\d)\b',t):
        x=int(m[1])*60+int(m[2]);out+=[s['n'] for s in tl['shots'] if s['start']<=x<s['start']+s['length']]
    return [x for x in dict.fromkeys(out) if 1<=x<=n]
class Names:
    """Finds which character, prop or place a phrase means."""
    def __init__(self,s,cast):
        self.cast={c['id'] for c in cast};k={}
        for c in cast:
            for w in[c['id'],c['name'].lower()]:k[w]=c['id']
            for w in dict(robot=['robot','bot'],bug=['firefly','bug','insect','fly'],human=['man','woman','boy','girl','person','human','guy','lady'],animal=['animal',c['look'].get('ears','cat')])[c['species']]:k.setdefault(w,c['id'])
            for w in re.findall('[a-z]{4,}',c.get('role','').lower()):k.setdefault(w,c['id'])
        o=sc.options(s,cast);self.props=o['props']
        for i,t in o['props'].items():
            k.setdefault(i.replace('_',' '),i);k.setdefault(t.replace('_',' '),i)
            if t in('lamp','street_lamp','lantern','bulb'):[k.setdefault(w,i) for w in('light','porch light','lamp','bulb','lightbulb')]
            if t=='toolbox':k.setdefault('box',i)
            if t in('crate','box'):[k.setdefault(w,i) for w in('box','crate')]
        self.marks={m.replace('_',' '):m for m in o['marks']};self.k=k
    def find(self,t,only=None,also=True):
        """[(position, id)] in reading order."""
        out=[]
        for w,i in self.k.items():
            if only=='cast' and i not in self.cast or only=='prop' and i in self.cast:continue
            for m in re.finditer(r'\b'+re.escape(w)+r's?\b',t):out.append((m.start(),-len(w),i))
        if also and only!='cast':
            for w,i in self.marks.items():
                for m in re.finditer(r'\b(?:to|at|on|onto|by|near) (?:the )?(?:far )?'+re.escape(w)+r'\b',t):out.append((m.end()-len(w),-len(w),i))
        r=[];end=-1
        for a,l,i in sorted(out):
            if a>=end:r.append((a,i));end=a-l
        return r
def clauses(t):return [c for c in re.split(r'\s*(?:,\s*(?:and\s+)?then\b|;|,\s*and\b|,|\.\s|\bthen\b|\band then\b|\band\b(?=\s+(?:then\s+)?[a-z]+(?:s|es)?\b))\s*',t) if c and c.strip()]
def direct(text,s,cast,start=.3,who=None):
    """Turn a direction into timed actions. Returns (actions, words it could not use, end time, last subject)."""
    nm=Names(s,cast);t=start;acts=[];lost=[];sub=who or next((c['who'] for c in s['cast']),cast[0]['id'])
    for c in clauses(text.lower().replace('’',"'")):
        c=c.strip(' .!');w=seconds(c);people=nm.find(c,'cast')
        if re.search(r'\b(?:pause|wait|hold(?:s)? (?:still|for|a|on|the)|after (?:a|half|\d))',c) and w is not None and not re.search(r'\bhold(?:s)? (?:a|the) (?:'+'|'.join(sc.ITEMS)+')',c):
            t+=w
            if not re.search('after',c):continue
        light=nm.find(c,'prop',False);verb=None;hit=lambda rx:re.search(r'\b(?:'+rx+')',c)
        def subject(p):
            b=[i for a,i in people if a<p];return b[0] if b else sub
        def target(p):
            r=[i for a,i in nm.find(c) if a>=p];return next((i for i in r if i!=sub),None)
        m=re.search(r'\b(?:turns?|switch(?:es)?|goes|comes|go|light|lights)\s+(?:back\s+)?(on|off|dark|up|out)\b|\b(flicker|blink|flash)|\b(opens?|closes?)\b|\bturns? (?:the )?[a-z ]+ (on|off)\b',c)
        lit=[i for _,i in light if nm.props.get(i) in sc.LIT];bug=[i for _,i in people if next(x for x in cast if x['id']==i)['species']=='bug']
        if m and (lit or bug or (m[3] and light)):
            x=(lit or bug or [light[0][1]])[0] if not m[3] else light[0][1];st=m[1] or m[4]
            a=dict(who=x,at=round(t,2))
            if m[2]:
                pat='pair' if re.search('twice|two times',c) else 'reply' if re.search(r'\bback\b|repl|answer|in return',c) else 'slow' if 'slow' in c else 'fast' if re.search('fast|quick|rapid',c) else 'broken' if re.search('broken|faulty|bad',c) else 'reply'
                a.update(do='flicker') if m[2]=='flicker' and x not in nm.cast else a.update(do='blink',pattern=pat)
            elif m[3]:a.update(do='open' if m[3].startswith('open') else 'close')
            else:a.update(do='on' if st in('on','up') else 'off')
            acts.append(a);t+=.7;continue
        m=re.search(r'\b(?:(push|shov|slid)|(drag|pull|haul|tow))(?:s|es|e|ing|ed|ged|ging)?\b',c)
        load=next((i for a,i in nm.find(c,'prop') if a>=m.end() and nm.props.get(i) in sc.LOOSE),None) if m else None
        if load:
            sub=subject(m.start());side=re.search(r'\bfrom (?:the )?(left|right)\b',c);rest=[(a,i) for a,i in nm.find(c) if a>m.end() and i not in(load,sub)];end=re.search(r'\b(?:to|under|over to|towards?|onto|next to|beside|by|in front of)\b',c[m.end():]);to=next((i for a,i in rest if end and a>=m.end()+end.start()),None)
            if 'under_lamp' in nm.marks.values() and re.search(r'under (?:the )?(?:\w+ )?(?:lamp|light)',c):to='under_lamp'
            acts.append({'who':sub,'do':'push' if m[1] else 'pull','target':load,'at':round(t,2),**({'to':to} if to else {}),**({'enter':side[1]} if side else {})});t+=2.2;continue
        for do,rx in GO.items():
            m=hit(rx)
            if m:
                sub=subject(m.start());to=target(m.end())
                if to:
                    kind=next(x for x in cast if x['id']==sub)['species'];acts.append(dict(who=sub,do='fly' if kind=='bug' else 'walk' if do=='fly' else do,to=to,at=round(t,2)));t+=1.1;verb=do
                break
        if verb:continue
        for do,rx in AIM.items():
            m=hit(rx)
            if m:
                sub=subject(m.start());to=target(m.end()) or next((g for g in('camera','up','down','left','right','away') if re.search(rf'\b{g}\b',c)),None)
                if not to and do=='press':to=next((i for i,k in nm.props.items() if k in('switch','button','lever')),None)
                kind=next(x for x in cast if x['id']==sub)['species']
                if to and (do in('look','point') or to not in sc.GAZE):acts.append(dict(who=sub,do='look' if kind=='bug' else do,target=to,at=round(t,2)));t+=.9 if do!='look' else .45;verb=do
                break
        if verb:continue
        for do,rx in SIMPLE.items():
            m=hit(rx)
            if m:sub=subject(m.start());acts.append(dict(who=sub,do=do,at=round(t,2)));t+=.8;verb=do;break
        m=next(((f,re.search(r'\b(?:'+rx+')',c)) for f,rx in FACE.items() if re.search(r'\b(?:'+rx+')',c)),None)
        if m:sub=subject(m[1].start());acts.append(dict(who=sub,do='face',face=m[0],at=round(max(0,t-(.8 if verb else 0)),2)));t+=0 if verb else .5;verb='face'
        m=re.search(r'\b(?:holds?|picks? up|grabs?|carr(?:y|ies)|takes?)\b.*?\b('+'|'.join(sc.ITEMS)+r')\b',c)
        if m and not verb:sub=subject(m.start());acts.append(dict(who=sub,do='hold',item=m[1],at=round(t,2)));t+=.6;verb='hold'
        if not verb and re.search(r'\b(?:drops?|puts? (?:it )?down)\b',c):acts.append(dict(who=sub,do='drop',at=round(t,2)));t+=.4;verb='drop'
        if not verb and re.search(r'[a-z]{3,}',c):lost.append(c)
    return acts,lost,t,sub
