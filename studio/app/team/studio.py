"""Voice Studio. The owner directs how a script is read, listens to several takes and chooses one. The chosen recording itself is what the film plays.

A passage is one thought: neighbouring lines of one speaker, read in one go, so that a feeling can grow and change inside it.
A take is one reading of a passage by one of Google's voices, or a file the owner brought. It lies in takes/ exactly as it came, with a card that says who read it, how, and
from which words, and it is never changed or written over. For the film it is cut into its lines, without any other treatment.

    p['studio'] = {lines, said, passages, undo}
    lines      only for a script without scenes: [{id, who, text, mood, pause, block}]
    said       words with another spelling for the voice alone. Captions and script keep the owner's spelling
    passages   [{g, only: one line read again by itself, on top of the passage it stands in, lines: [ids], mood, how, own, by, takes: [keys], use: None or the chosen take and how it was made}]
The chosen take follows its lines. When their words or the speaker change, scene.reading() asks for another key, and the passage is
read again with the same direction. The same words never bring a new recording by themselves: a chosen take that is gone stops the film."""
import itertools,shutil
from difflib import SequenceMatcher
from .core import *
from . import cloud,google,scene,voice
from . import board as bd
AGENT=voice.AGENT
MOST,FEW=44,10   # words in one breath, and words that are too few to stand alone
PRESETS=dict(conversational=('Conversational','relaxed and sincere, like chatting with a close friend'),curious=('Curious','curious, leaning in, wanting to know'),amused=('Amused','amused, a small hidden smile, dry and playful'),tense=('Tense','tense and quiet, careful, holding the breath'),tender=('Tender','tender and warm, soft, caring'),grief=('Restrained grief','quietly sad, holding it in, low and gentle'),revelation=('Quiet revelation','hushed and simple, quiet wonder, letting it sink in'))
HOW=dict(direct='Follow my direction',flow='Let the words lead')
FROM=dict(calm='conversational',happy='conversational',curious='curious',excited='curious',shocked='curious',smug='amused',disgusted='amused',funny='amused',worried='tense',afraid='tense',angry='tense',relieved='tender',sad='grief',tired='grief',determined='revelation')
CUES=[('grief',r'namatay|nasawi|pumanaw|nalunod|nawala|natabunan|gumuho|rumagasa|pumutok|lumubog|nasunog|died|dead|killed|buried|drowned|collapsed|destroyed|grave'),
 ('tender',r'sama-sama|tulung|nagtulong|hinukay|nanay|tatay|lola|lolo|anak|pamilya|yakap|dasal|minahal|mother|father|family|together|loved|hugged|promise'),
 ('tense',r'biglang|tumakbo|sumigaw|dilim|suddenly|screamed|dark|ran\b|knock'),('amused',r'haha|joke|biro|nakakatawa|funny|ridiculous|awkward')]
ASK='natural conversational Tagalog, talking to one close friend, ',  'natural and unhurried, talking to one close friend, '
SEEDS=(7,*range(21,2100,21))
UNDO=20

# ---------------------------------------------------------------- the words
def lines(p):
    """Every spoken line in order. Before the scenes exist they come from the approved script, or from the script on this page."""
    if p.get('board'):return [dict({k:l.get(k) for k in('id','who','text','mood','pause')},block=n) for n,s in enumerate(p['board']['scenes']) for l in s['lines']]
    if p.get('scratch'):return (p.get('studio') or {}).get('lines') or []
    return told(p.get('concept'))
def told(c):
    return [dict(id=f'a{l["n"]}',who=l.get('who') or bd.NARRATOR,text=l['text'],mood=l.get('mood') or 'calm',pause=l.get('pause'),block=n) for n,q in enumerate(((c or {}).get('script') or {}).get('parts') or []) for l in q['lines']]
def script(text,old=()):
    """Single names and [multi-word names] label speakers. A colon inside prose stays spoken."""
    from . import reels
    if not isinstance(text,str) or len(text)>12000:raise Bad('That script was not understood.')
    out=[];keep=list(old);n=max([int(l['id'][1:]) for l in keep]+[0]);who=bd.NARRATOR
    for b,x in enumerate(reels.paragraphs(text)):
        m=re.match(r"(?:\[([^\W\d_][\w’' .-]{0,23})\]|([^\W\d_][\w’'-]{0,23})):\s+(?=\S)",x)
        who=re.sub(r'\W+','_',(m[1] or m[2]).strip().lower()).strip('_') if m else bd.NARRATOR
        for t in reels.sentences(x[m.end():] if m else x):
            same=next((l for l in keep if (l['text'],l['who'])==(t,who)),None)
            if same:keep.remove(same);out.append(dict(same,block=b));continue
            n+=1;out.append(dict(id=f'a{n}',who=who,text=t,mood='curious' if t.endswith('?') else 'calm',pause=.4 if t.endswith('?') else .25,block=b))
    words=sum(len(l['text'].split()) for l in out)
    if not re.search(r'\w',text) or not 1<=words<=600:raise Bad(f'The script has {words} words. Voice Studio reads up to 600 at a time.')
    if any(len(l['text'].split())>MOST for l in out):raise Bad(f'One sentence has more than {MOST} words. Split it, so that it can be read in one breath.')
    if len({l['who'] for l in out})>6:raise Bad('A script can have up to six speakers.')
    return out
def written(rows):
    """The pasted script again, as it can be edited."""
    def prefix(w):
        if w==bd.NARRATOR:return ''
        name=w.replace('_',' ').capitalize()
        return (f'[{name}]' if '_' in w else name)+': '
    return '\n\n'.join(prefix(q[0]['who'])+' '.join(l['text'] for l in q) for q in ([*g] for _,g in itertools.groupby(rows,lambda l:l['block'])))
def speaker(p,who):
    v=p.get('voices') or {};r=v.get(who) or v.get(bd.NARRATOR);reel=(p.get('concept') or {}).get('reel')
    return r or (voice.check(dict(name=reel['voice'])) if reel else voice.choose()['narrator'])
def hints(x):
    """The other spellings, checked. A spelling has as many words as what it stands for, so the timing of the captions stays right."""
    if not isinstance(x,dict) or len(x)>40:raise Bad('Those spellings were not understood.')
    out={}
    for a,b in x.items():
        a,b=' '.join(str(a).split()),' '.join(str(b).split())
        if not a or not b or a==b:continue
        if len(a)>40 or len(b)>60 or not all(re.fullmatch(r"[\w’'\- ]+",q) for q in(a,b)):raise Bad(f'“{a[:40]}”: use only letters, accents, hyphens and apostrophes.')
        if len(a.split())!=len(b.split()):raise Bad(f'“{a}” and “{b}” need the same number of words, so that the captions stay in time.')
        out[a]=b
    return out

# ---------------------------------------------------------------- directing
def cue(text):
    """The feeling that most of the telling words of a text point to, or None."""
    n={k:len(re.findall(r'\b(?:'+r+')',text.lower())) for k,r in CUES};k=max(n,key=n.get);return k if n[k] else None
def feel(text,i,n,moods):
    """The feeling of a thought: what the storyboard says, or else what its words are about and where it stands in the story."""
    named=[m for m in moods if m not in('calm','curious')]
    if named:return FROM[max(dict.fromkeys(named),key=named.count)]
    if i==0:return 'curious'
    if i==n-1:return 'conversational'
    hit=cue(text)
    if hit:return hit
    if text.rstrip().endswith('?') and len(text.split())<=FEW:return 'curious'
    return 'revelation' if i==n-2 and n>3 else 'conversational'
def thoughts(rows):
    """Lines grouped into thoughts: one speaker, one paragraph, short ones joined to a neighbour, never more than one breath."""
    size=lambda q:sum(len(l['text'].split()) for l in q);out=[]
    for _,q in itertools.groupby(rows,key=lambda l:(l['who'],l['block'])):
        q=list(q)
        for l in q:
            here=out[-1] if out and out[-1][-1] in q else None;turn=here and size(here)>=FEW+2 and cue(' '.join(x['text'] for x in here)) and cue(l['text']) not in(None,cue(' '.join(x['text'] for x in here)))   # the feeling changes inside a paragraph
            if here and not turn and size(here)+size([l])<=MOST:here.append(l)
            else:out.append([l])
    done=[]
    for q in out:
        last=done[-1] if done else None;fits=last and last[0]['who']==q[0]['who'] and rows.index(q[0])==rows.index(last[-1])+1 and size(last)+size(q)<=MOST
        if fits and q is not out[-1] and q[0]['block']!=last[-1]['block'] and (size(q)<FEW or len(done)==1 and size(last)<FEW):last+=q   # a short question belongs to what led to it, a short hook to what follows, and the last words stand alone
        else:done.append(list(q))
    return done
def direct(p):
    """Give every thought that the owner has not touched a feeling of its own."""
    rows=lines(p)
    if not rows:raise Bad('There is no script to direct yet.')
    s=desk(p);keep=[q for q in s['passages'] if q['by']=='you' or q['use']];held={i for q in keep if not q.get('only') for i in q['lines']};old={tuple(q['lines']):q for q in s['passages'] if not q.get('only')};remember(s);new=[]
    ts=thoughts(rows);free=[q for t in ts for q in _runs(t,held)]
    for q in free:
        ids=[l['id'] for l in q];was=old.get(tuple(ids));i=next(i for i,t in enumerate(ts) if q[0] in t)
        new.append(dict(g=was['g'] if was else secrets.token_hex(4),lines=ids,mood=feel(' '.join(l['text'] for l in q),i,len(ts),[l['mood'] for l in q]),how='direct',own='',by='auto',takes=was['takes'] if was else [],use=None))
    order={l['id']:i for i,l in enumerate(rows)};s['passages']=sorted(keep+new,key=lambda q:min(order.get(i,10**6) for i in q['lines']));return [q['g'] for q in s['passages']]
def _runs(t,held):
    return [list(q) for k,q in itertools.groupby(t,key=lambda l:l['id'] in held) if not k]
def ordered(rows,passages):
    positions={l['id']:i for i,l in enumerate(rows)}
    out=[]
    for q in passages:
        ids=[l['id'] for l in scene.passage(rows,q['lines'])]
        if ids:out.append(dict(q,lines=ids))
    return sorted(out,key=lambda q:positions[q['lines'][0]])
def desk(p):
    s=p.setdefault('studio',{});s.setdefault('said',{});s.setdefault('passages',[]);s.setdefault('undo',[])
    s['passages']=ordered(lines(p),s['passages']);return s
def remember(s,**extra):s['undo']=[*s['undo'],copy.deepcopy(dict(passages=s['passages'],said=s['said'],**extra))][-UNDO:]
def undo(p):
    s=desk(p)
    if not s['undo']:raise Bad('There is nothing to undo.')
    was,late=s['undo'].pop(),{q['g']:q['takes'] for q in s['passages']};before=used(p)
    for q in was['passages']:q['takes']=list(dict.fromkeys([*q['takes'],*late.get(q['g'],[])]))   # takes recorded since then stay to choose from
    if 'voices' in was:p['voices']=was.pop('voices')
    s.update(was);return used(p)!=before
def find(s,g):
    q=next((q for q in s['passages'] if q['g']==g),None)
    if not q:raise Bad('That passage is not there any more.')
    return q
def change(p,g,f):
    """The owner's direction for the next take of one passage. The take the film uses stays until another one is chosen."""
    s=desk(p);q=find(s,g)
    if not f or not set(f)<={'mood','how','own','split','join'}:raise Bad('That request is not supported.')
    if any(k in f and (not isinstance(f[k],str) or f[k] not in options) for k,options in (('mood',PRESETS),('how',HOW))):raise Bad('Choose one of the readings.')
    if f.get('how',q['how'])=='flow' and {'mood','own'}&set(f):raise Bad('Choose Follow my direction before setting a feeling or direction.')
    if 'own' in f and not isinstance(f['own'],str):raise Bad('Write a direction in words.')
    own=' '.join(str(f.get('own') or '').split())
    if len(own)>160 or re.search(r'[()（）\[\]{}<>]',own):raise Bad('A direction can have up to 160 characters and no brackets.')
    was=used(p);remember(s);q.update({k:f[k] for k in('mood','how') if k in f},by='you')
    if 'own' in f:q['own']=own
    if 'split' in f:
        if f['split'] not in q['lines'][1:]:raise Bad('Choose the line that starts the new passage.')
        i=q['lines'].index(f['split']);s['passages'].insert(s['passages'].index(q)+1,dict(q,g=secrets.token_hex(4),lines=q['lines'][i:],takes=[],use=None));q.update(lines=q['lines'][:i],takes=[],use=None)
    if f.get('join'):
        rows={l['id']:(i,l) for i,l in enumerate(lines(p))};n=None if q.get('only') else next((x for x in s['passages'] if not x.get('only') and rows[x['lines'][0]][0]==rows[q['lines'][-1]][0]+1),None)
        if not n or rows[n['lines'][0]][1]['who']!=rows[q['lines'][0]][1]['who']:raise Bad('There is no next passage of the same speaker.')
        if sum(len(rows[i][1]['text'].split()) for i in q['lines']+n['lines'])>MOST:raise Bad(f'Together they have more than {MOST} words, which is too long for one breath.')
        s['passages'].remove(n);q.update(lines=q['lines']+n['lines'],takes=[],use=None)
    return used(p)!=was
def spell(p,x):s=desk(p);h=hints(x);remember(s);s['said']=h
def text_of(p,q):
    return ' '.join(l['text'] for l in scene.passage(lines(p),q['lines']))
def who_of(p,q):return scene.passage(lines(p),q['lines'])[0]['who']
def order(p,q,seed):
    """How the next take is asked for."""
    t=text_of(p,q);return dict(mood=q['mood'],how=q['how'],own=q['own'] if q['how']=='direct' else '',seed=seed,said={a:b for a,b in (p['studio'].get('said') or {}).items() if scene.spoken(t,{a:b})!=t})
def plan(p,which=None,n=1):
    """The takes to record, each with its own start number, so that Retry makes only the missing ones."""
    s=desk(p);out=[]
    for q in [q for q in s['passages'] if not q.get('only')] if which is None else [find(s,g) for g in which]:
        v=voice.check(speaker(p,who_of(p,q)));t=text_of(p,q);had=set(q['takes']);key=lambda seed:scene.master_key(v,t,order(p,q,seed))
        if which is None and any(key(x) in had for x in SEEDS):continue   # this direction has been read already
        out+=[[q['g'],x] for x in itertools.islice((x for x in SEEDS if key(x) not in had),n)]
    return out
def style(v,u):
    """What the voice is told. It goes into the field for direction and is never part of the spoken words."""
    return ASK[not voice.filipino(v)]+PRESETS[u['mood']][1]+(', '+u['own'] if u.get('own') else '')

# ---------------------------------------------------------------- recording
def perform(b,check,v,text,u,counts):
    """One take. It is kept exactly as Google gave it, without any treatment. If two lines run into each other, or the voice breaks on one, it is read once more and the better reading stays."""
    import audio
    T=scene.master_key(v,text,u)
    if b.good(T):return T
    out,best=b.dir/f'.reading-{T}.wav',None
    try:
        for _ in range(2 if len(counts)>1 else 1):
            sec=b.say(scene.spoken(text,u['said']),v,style(v,u) if u['how']=='direct' else '',out,check);words,match=b.hear(out,text,v,sec);cut=voice.split(b.heard(out),words,counts);off=(voice.glued(cut),voice.jump(cut))
            if best is None or off<best[0]:best=(off,b.made,words,match,sec);host.replace(out,out.with_suffix('.best'))
            if not off[0] and off[1]<=voice.JUMP:break
        off,made,words,match,sec=best;w=b.dir/(T+'.wav');host.replace(out.with_suffix('.best'),w)
        atomic(b.dir/(T+'.json'),dict(kind='passage',text=text,voice=v,**u,seconds=sec,words=words,match=None if match is None else round(match,3),lufs=round(audio.loudness(w)['lufs'],1),joined=off[0],hash=digest(w),made=made,at=time.time()))
        return T
    finally:
        for f in(out,out.with_suffix('.best')):host.drop(f)
def cut(d,T,rows):
    """The take as separate lines for the film: the same samples from start to end, one volume for all of them, and its own silences kept.
    A line ends just before the next one begins, so breaths and soft endings stay with the words they belong to."""
    import audio,numpy as np
    m=read(d/(T+'.json'));x,R=audio.read_wav(d/(T+'.wav'));x=x if x.ndim==1 else x.mean(1);h=R//100;e=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1));quiet=e<max(.0015,e.max()*.02);w=0;edges=[0]
    for _,_,n in rows[:-1]:
        w+=n;a,z=max(0,int((m['words'][w-1]['end']-.12)*100)),min(len(e),int((m['words'][w]['start']+.12)*100)+1);z=max(z,a+3);low=np.flatnonzero(e[a:z]<=e[a:z].min()*1.6+1e-4);r=max(np.split(low,np.flatnonzero(np.diff(low)>1)+1),key=len);edges.append(int(max(a+(r[0]+r[-1]+1)/2,a+r[-1]-4)*h))
    edges.append(len(x))
    if R!=48000:from scipy.signal import resample_poly;x=resample_poly(x,480,R//100);edges=[min(len(x),e*48000//R) for e in edges];R=48000;h=R//100   # the mixer works at 48 kHz
    gain=min(.105/max(1e-4,float(np.sqrt((x**2).mean()))),.97/max(1e-4,float(np.abs(x).max())));w=0
    for (k,t,n),a,z in zip(rows,edges,edges[1:]):
        y=np.array(x[a:z],float)*gain;f=min(len(y)//2,R//400);y[:f]*=np.linspace(0,1,f);y[-f:]*=np.linspace(1,0,f);q=quiet[a//h:max(a//h+1,z//h)][::-1];tail=(int(np.argmin(q)) if not q.all() else 0)/100;sec=len(y)/R;last=0;words=[]
        for r in m['words'][w:w+n]:
            s=round(max(last,min(r['start']-a/R,sec-.03)),3);words.append(dict(r,start=s,end=round(max(s+.03,min(r['end']-a/R,sec-tail+.05,sec)),3)));last=s
        w+=n;f=d/(k+'.wav');tmp=d/f'.{k}.part.wav';audio.write_wav(tmp,y.astype('float32'),R);host.replace(tmp,f)
        atomic(d/(k+'.json'),dict(text=t,voice=m['voice'],seconds=round(sec,3),words=words,match=m['match'],hash=digest(f),tail=round(tail,2),take=T,made=m['made']))
def film(p,b,ctx,todo):
    """The chosen readings of a film, ready as lines. A take is only recorded when the words or the speaker changed after it was chosen."""
    made=0
    for r in todo:
        if r['t']==r['use']['t'] and not (b.good(r['t']) and read(b.dir/(r['t']+'.json'))['hash']==r['use']['sha']):raise Blocked(f'The take you chose for “{r["text"][:50]}” is missing or was changed.','Open Voice Studio and choose or record another take of that passage. Nothing is recorded again without you.')
    need=[r for r in todo if not b.good(r['t'])]
    if any(r['use']['how']=='import' for r in need):raise Blocked('The words changed after you imported a recording for them.','Open Voice Studio and import or record another take of that passage. Your file is kept.')
    if need:
            for i,r in enumerate(need):ctx.note(f'{voice.label(r["voice"])} reads a changed passage, {i+1} of {len(need)}',i/len(need),True);perform(b,ctx.check,r['voice'],r['text'],r['use'],[n for *_,n in r['rows']]);made+=1
    for r in todo:
        if not all(b.good(k) for k,_,_ in r['rows']):cut(b.dir,r['t'],r['rows'])
    return made
def record(p,ctx,todo):
    """Record the takes the owner asked for. Each one appears as soon as it is finished, so stopping loses nothing."""
    from . import animator
    pid,n,s=p['id'],0,desk(p);work=[]
    groups={q['g']:q for q in s['passages']}
    for g,seed in todo:
        if g not in groups:continue  # a saved Retry can outlive a removed passage
        q=groups[g];v=voice.check(speaker(p,who_of(p,q)));rows=scene.passage(lines(p),q['lines'])
        work.append((g,v,text_of(p,q),order(p,q,seed),[len(l['text'].split()) for l in rows]))
    if not work:return 0
    def keep(g,T):
        with store.edit(pid,False) as q:
            r=find(desk(q),g)
            if T not in r['takes']:r['takes'].append(T)
    with animator.heavy(ctx),voice.Booth(ctx.folder,ctx) as b:
        new=[]
        for x in work:
            T=scene.master_key(x[1],x[2],x[3])
            if b.good(T):keep(x[0],T)
            else:new.append(x)
        if new:
            if not google.ready():raise cloud.missing('google')
            for i,(g,*x) in enumerate(new):ctx.note(f'{voice.label(x[0])} reads take {i+1} of {len(new)}',i/len(new),True);keep(g,perform(b,ctx.check,*x));n+=1
    return n

# ---------------------------------------------------------------- one line, and files of the owner's own
def single(p,i):
    """A passage for one line alone. If the line stands in a longer passage, that one and its chosen take stay as they are, and only this line can sound different."""
    rows=lines(p);l=next((l for l in rows if l['id']==i),None);s=desk(p)
    if not l:raise Bad('That line is not there any more.')
    q=next((q for q in s['passages'] if q['lines']==[i]),None)
    if q:return q
    old=next((q for q in s['passages'] if i in q['lines']),None);remember(s)
    q=dict(g=secrets.token_hex(4),lines=[i],mood=old['mood'] if old else feel(l['text'],1,9,[l['mood']]),how='direct',own=old['own'] if old else '',by='you',takes=[],use=None,**({'only':True} if old else {}));s['passages'].append(q);desk(p);return find(p['studio'],q['g'])
SOUND=20<<20
def bring(p,g,i,data):
    """A sound file of the owner, for example downloaded from Google AI Studio, turned into plain 48 kHz sound. Its words are aligned by the job that follows."""
    import base64
    try:raw=base64.b64decode(data if isinstance(data,str) else '',validate=True)
    except ValueError:raise Bad('That file could not be read.')
    if not 100<len(raw)<=SOUND:raise Bad('Choose a sound file of up to 20 MB.')
    q=find(desk(p),g) if g else single(p,i);d=store.folder(p['id'])/'takes';d.mkdir(parents=True,exist_ok=True);tmp=d/f'.bring-{secrets.token_hex(4)}';wav=tmp.with_suffix('.wav')
    try:
        tmp.write_bytes(raw);r=subprocess.run(command(['ffmpeg','-v','error','-protocol_whitelist','file','-i',tmp,'-map','0:a:0','-t','61','-ac','1','-ar','48000','-c:a','pcm_s16le','-map_metadata','-1','-fflags','+bitexact','-y',wav]),capture_output=True,timeout=60)
        import soundfile as sf
        sec=sf.info(str(wav)).duration if r.returncode==0 and wav.exists() else 0
        if not sec:raise Bad('That is not a sound file this studio can read. WAV, MP3, M4A, FLAC and OGG work.')
        if not .2<=sec<=60:raise Bad('A recording for one passage lasts from 0.2 to 60 seconds.')
        t=text_of(p,q);own=digest(wav)[:24];T=scene.master_key(None,t,dict(how='import',own=own));host.replace(wav,d/(T+'.wav'))
    finally:host.drop(tmp);host.drop(wav)
    return dict(g=q['g'],take=T,own=own)
def align(p,ctx,a):
    """Find the words in a file the owner brought, and add it to the takes of its passage."""
    import audio
    from . import animator
    q=find(desk(p),a['g']);t=text_of(p,q);T=a['take'];w=store.folder(p['id'])/'takes'/(T+'.wav');v=speaker(p,who_of(p,q))
    if scene.master_key(None,t,dict(how='import',own=a['own']))!=T or not w.exists():raise Blocked('The words changed while the file was being imported.','Import it again.')
    with animator.heavy(ctx),voice.Booth(ctx.folder,ctx) as b:
        ctx.note('Finding the words in your file',.3,True);import soundfile as sf;sec=sf.info(str(w)).duration;words,match=b.hear(w,t,v,sec)
        atomic(b.dir/(T+'.json'),dict(kind='passage',text=t,voice=v,mood=q['mood'],how='import',own=a['own'],seed=0,said={},seconds=round(sec,3),words=words,match=None if match is None else round(match,3),lufs=round(audio.loudness(w)['lufs'],1),joined=0,hash=digest(w),made=dict(provider='import',engine='your own file'),at=time.time()))
    with store.edit(p['id'],False) as x:
        r=find(desk(x),a['g'])
        if T not in r['takes']:r['takes'].append(T)
    return match

# ---------------------------------------------------------------- choosing
def card(folder,T):
    f=folder/'takes'/(T+'.json')
    return scene._take(str(f),f.stat().st_mtime_ns) if f.exists() and (folder/'takes'/(T+'.wav')).exists() else None
def choose(p,g,T):
    """The film plays this take from now on. An empty choice goes back to the ordinary reading."""
    s=desk(p);q=find(s,g);folder=store.folder(p['id']);u=None
    if T:
        c=card(folder,T) if T in q['takes'] else None
        if not c or c['hash']!=digest(folder/'takes'/(T+'.wav')):raise Bad('That take is not there any more. Record it again.')
        if c['text']!=text_of(p,q) or scene.master_key(speaker(p,who_of(p,q)),c['text'],c)!=T:raise Bad('The words or the speaker changed after this take. Record a new one.')
        u=dict({k:c[k] for k in('mood','how','own','seed','said')},t=T,sha=c['hash'])
    if u==q['use']:return False
    remember(s);q.update(use=u,**({'by':'you'} if u else {}));return True
def fits(p,q,T,c,latest=False):
    """Only bulk selection requires today's direction and pronunciation. Old takes remain auditionable."""
    v=speaker(p,who_of(p,q));t=text_of(p,q)
    return c['text']==t and scene.master_key(v,t,order(p,q,c['seed']) if latest else c)==T
def choose_all(p):
    """The newest fitting take of every passage that has none chosen yet, or whose words changed."""
    s=desk(p);folder=store.folder(p['id']);n=0;before=s['undo'];back=copy.deepcopy(dict(passages=s['passages'],said=s['said']))
    for q in s['passages']:
        if q['use'] and current(p,q)==q['use']['t']:continue
        for T in reversed(q['takes']):
            c=card(folder,T)
            if c and fits(p,q,T,c,True):n+=choose(p,q['g'],T);break
    if n:s['undo']=[*before,back][-UNDO:]
    return n
def ready(p):
    """Cut the chosen takes into the lines of the scenes, so that the film's timing is right at once. No voice is started for this."""
    d=store.folder(p['id'])/'takes'
    for l in bd.lines(p['board']) if p.get('board') else []:
        r=scene.reading(p,l)
        if r and not (d/(r['key']+'.wav')).exists() and (d/(r['t']+'.wav')).exists() and (d/(r['t']+'.json')).exists():cut(d,r['t'],r['rows'])
def current(p,q):
    """The key of the recording this passage plays now. It differs from the chosen take once its words or its speaker changed."""
    return scene.master_key(speaker(p,who_of(p,q)),text_of(p,q),q['use']) if q.get('use') else None
def used(p):return scene.chosen(p)
def bring_back(p,rows):
    """The readings of an earlier cut."""
    s=desk(p);remember(s);left={tuple(ids):u for ids,u in rows}
    for q in s['passages']:q['use']=left.pop(tuple(q['lines']),None)
    lost={i for ids in left for i in ids};s['passages']=[q for q in s['passages'] if not lost&set(q['lines'])]+[dict(g=secrets.token_hex(4),lines=list(ids),mood=u['mood'],how=u['how'],own=u['own'],by='you',takes=[u['t']],use=u) for ids,u in left.items()]
def follow(p,new,old=None):
    """The same passages on other lines with the same words: the scenes of a script that was directed before it had any, or a reel made from it."""
    s=p.get('studio')
    if not s or not s.get('passages'):return None
    old=lines(p) if old is None else old
    def spans(rows):
        at=0;out=[]
        for l in rows:n=len(l['text'].split());out.append((l['id'],l['who'],at,at+n));at+=n
        return out
    a,b=spans(old),spans(new);words=lambda rows:' '.join(l['text'] for l in rows).split();keep=[]
    matches=SequenceMatcher(None,words(old),words(new),autojunk=False).get_matching_blocks()
    for q in ordered(old,s['passages']):
        mine=[x for x in a if x[0] in q['lines']]
        if not mine:continue
        lo,hi=mine[0][2],mine[-1][3]
        if hi-lo!=sum(end-start for _,_,start,end in mine):continue
        offset=next((j-i for i,j,n in matches if i<=lo and hi<=i+n),None)
        if offset is None:continue
        lo+=offset;hi+=offset;ids=[x for x in b if lo<=x[2] and x[3]<=hi]
        if ids and ids[0][2]==lo and ids[-1][3]==hi and all(x[1]==mine[0][1] for x in ids):keep.append(dict(q,lines=[x[0] for x in ids]))
    return dict(said=s.get('said') or {},passages=keep,undo=[])

# ---------------------------------------------------------------- scripts without a film
def new(say):
    """A script to read on its own."""
    if not isinstance(say,dict) or not set(say)<={'title','script','voice'}:raise Bad('That script was not understood.')
    rows=script(say.get('script'));v=say.get('voice') or voice.choose()['narrator']['name']
    if v not in voice.available():raise Bad('Choose one of the narrators.')
    v=voice.check(dict(name=v));t=' '.join(str(say.get('title') or '').split())[:60];return dict(title=t or ' '.join(rows[0]['text'].split()[:7])[:60],scratch=True,voices={bd.NARRATOR:v,**{l['who']:v for l in rows}},studio=dict(lines=rows,said={},passages=[],undo=[]))
def hand_over(src,p,reel):
    """A reel made from a script that was directed here starts with the same takes."""
    from . import reels
    if not src.get('scratch'):raise Bad('That script was not found.')
    old=lines(src)
    if {l['who'] for l in old}!={bd.NARRATOR}:raise Bad('A reel has one narrator. This script has other speakers.')
    s=follow(src,told(reels.concept(reel)),old)
    if not s or not s['passages']:return
    if src['voices'][bd.NARRATOR]['name']!=reel['voice']:
        for q in s['passages']:q.update(use=None,takes=[])
    a,b=store.folder(src['id'])/'takes',store.folder(p['id'])/'takes';b.mkdir(parents=True,exist_ok=True)
    for q in s['passages']:
        for T in q['takes']:
            for x in('.wav','.json'):
                if (a/(T+x)).exists():shutil.copy2(a/(T+x),b/(T+x))
    p['studio']=s
def rewrite(p,text):
    if not p.get('scratch'):raise Bad('The words of a film are changed in its scenes.')
    s=desk(p);new=script(text,s['lines']);v=p['voices']
    if s['lines']==new:return
    remember(s,lines=s['lines'],voices=v)
    # Never play fragments of an old performance around an edited or inserted sentence.
    at={l['id']:i for i,l in enumerate(new)}
    def intact(q):
        ids=q['lines']
        return all(i in at for i in ids) and max(at[i] for i in ids)-min(at[i] for i in ids)+1==len(ids)
    s['passages']=[q for q in s['passages'] if intact(q)];s['lines']=new
    p['voices']={bd.NARRATOR:v[bd.NARRATOR],**{l['who']:v.get(l['who'],v[bd.NARRATOR]) for l in new}};desk(p)
def cast(p,who,v):
    """Another speaker for one part of a script."""
    if not isinstance(who,str) or who not in p['voices']:raise Bad('That speaker is not in this script.')
    n=voice.check(v)
    p['voices']=dict(p['voices'],**{who:n})
def view(p):
    """What the page shows: the lines, the passages with their takes, and which take the film plays."""
    rows=lines(p)
    if not rows:return None
    s=p.get('studio') or {};folder=store.folder(p['id']);out=[];who={};voices={};available=voice.available()
    for w in dict.fromkeys(l['who'] for l in rows):
        try:
            v=voices[w]=speaker(p,w);ok=v['name'] in available
            who[w]=dict(name=v['name'],label=voice.label(v),ok=ok,filipino=voice.filipino(v),why='' if ok else ' '.join(voice.missing(v['name'])))
        except (Bad,Blocked) as e:
            name=((p.get('concept') or {}).get('reel') or {}).get('voice','')
            who[w]=dict(name=name,label=voice.label(name) if name else 'No voice',ok=False,filipino=voice.filipino(name),why=f'{e} {getattr(e,"fix","")}'.strip())
    for q in ordered(rows,s.get('passages') or []):
        ids=q['lines'];t=text_of(p,q);w=who_of(p,q);k=q['use']['t'] if q['use'] else None
        # A saved cast still determines the take key when its worker is offline.
        if k and w in voices:k=scene.master_key(voices[w],t,q['use'])
        takes=[]
        for T in dict.fromkeys([*q['takes'],*([k] if k else [])]):
            c=card(folder,T)
            if c:
                made=c.get('made') or {};valid=(who[w]['ok'] or c.get('how')=='import') and fits(p,q,T,c)
                n=0;at=[]
                for l in rows:
                    if l['id'] in ids:at.append(c['words'][n]['start'] if n<len(c['words']) else c['seconds']);n+=len(l['text'].split())
                takes.append(dict({x:c[x] for x in('mood','how','own','seconds','lufs','match','at','voice')},starts=at,take=T,label=voice.label(c['voice']),provider=made.get('provider'),engine=made.get('engine'),fits=valid,latest=valid and fits(p,q,T,c,True),joined=c.get('joined',0),said=bool(c['said'])))
        out.append(dict(g=q['g'],only=bool(q.get('only')),lines=ids,who=who_of(p,q),text=t,mood=q['mood'],how=q['how'],own=q['own'],by=q['by'],takes=takes,use=k,changed=bool(k and k!=q['use']['t'] and not card(folder,k)),lost=bool(k and k==q['use']['t'] and not card(folder,k))))
    covered={i for q in out for i in q['lines']}
    return dict(lines=[{k:l[k] for k in('id','who','text')}|dict(pause=scene.pause(l)) for l in rows],speakers=who,said=s.get('said') or {},passages=out,undirected=[l['id'] for l in rows if l['id'] not in covered],undo=len(s.get('undo') or []),film=bool(p.get('board')),script=written(s.get('lines') or []) or '\n\n'.join((p.get('brief',{}).get('reel') or {}).get('script') or []))
def options():return dict(presets={k:dict(label=a,says=b) for k,(a,b) in PRESETS.items()},how=HOW,most=MOST)
