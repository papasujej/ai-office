"""Executive Producer. Owns the film record, the approvals and the one-at-a-time work queue. Every other agent is called from here. It never approves anything."""
import collections,shutil,textwrap,traceback
from .core import *
from . import animator,brain,delegate,delivery,editor,host,review,revise,scene,skill,sonnet,staging,studio,voice
from . import story as _story
from . import board as bd
AGENT='Executive Producer'

# ---------------------------------------------------------------- stages
class Stage:
    """One agent's turn: what it reads, what it saves. Skipped when nothing it reads has changed, so a retry never repeats finished work."""
    def __init__(self,name,agent,inputs,run,out,after=False):self.name=name;self.agent=agent;self.inputs=inputs;self.run=run;self.out=out;self.after=after
    def key(self,p):return keyof(self.inputs(p))[:20]
    def done(self,p):
        s=(p.get('stages') or {}).get(self.name);return bool(s and s['status']=='done' and s['input']==self.key(p) and all(p.get(k) is not None for k in self.out))
def hook(tl,first=0):
    """Whole scenes adding up to 6 to 10 seconds, starting at the hook or at the scene that changed."""
    n=len(tl['shots']);pick=[first];sec=tl['shots'][first]['length'];a=b=first
    while sec<6 and (b+1<n or a>0):
        if b+1<n and (sec+tl['shots'][b+1]['length']<=10.5 or sec<4 or a==0):b+=1;pick.append(b);sec+=tl['shots'][b]['length']
        elif a>0:a-=1;pick.insert(0,a);sec+=tl['shots'][a]['length']
        else:break
    return pick
def preview(p,ctx):
    """A real 6 to 10 second motion test from the same saved scenes, before any long render."""
    tl=scene.timeline(p,ctx.folder);ids=[s['id'] for s in tl['shots']];first=next((ids.index(i) for i in p.get('focus') or [] if i in ids),0);which=hook(tl,first);size=SIZES[p['brief']['format']];small=[size[0]//2,size[1]//2]
    r=animator.render(p,ctx,tl,small,animator.DRAFT,which);short=editor.sub(tl,which);k=keyof([r['keys'],p.get('voices'),[[l['acts'],l.get('sound'),l['text'],*(['speaker'] if l.get('speaker') else [])] for i in which for l in p['board']['scenes'][i]['lines']],tl['mood'],tl['effects'],*([[r['key'] for s in short['shots'] for r in s['rows']]] if scene.chosen(p) else [])])[:16];out=ctx.folder/'previews'/k
    if not (out/'preview.json').exists():
        m=editor.assemble(p,ctx,short,r['files'],out,small);bad,rows=review.motion(out/'clean.mp4',short,small);more,flow=review.flow(ctx,out/'clean.mp4',any(p['board']['scenes'][i].get('directed') for i in which),True);atomic(out/'preview.json',dict(facts=m,issues=bad+more,motion=rows,flow=flow))
    f=read(out/'preview.json');bad=[x for x in f['issues'] if x['level']=='fix'];row=dict(key=k,scenes=[i+1 for i in which],shots=[ids[i] for i in which],seconds=short['duration'],facts=f['facts']['captioned'],passed=not bad,issues=f['issues'],flow=f['flow'],at=time.time(),basis=revise.basis(p))
    with store.edit(p['id']) as q:q['preview']=row
    if bad and not (p.get('job') or {}).get('force'):raise Blocked('The motion preview did not pass: '+' '.join(x['text'] for x in bad),'Look at the preview. Then edit that scene, or press Continue anyway.')
    return dict(preview=row),f'{short["duration"]:.1f} seconds, scenes {which[0]+1} to {which[-1]+1}. Motion check '+('passed.' if not bad else 'overridden by you.')
def animate(p,ctx):
    tl=scene.timeline(p,ctx.folder);size=SIZES[p['brief']['format']];t=time.time();r=animator.render(p,ctx,tl,size,animator.FINAL)
    return dict(render=dict(keys=r['keys'],made=r['made'],reused=r['reused'],basis=revise.basis(p),seconds=round(time.time()-t,1))),f'{len(r["made"])} scenes rendered at {size[0]} × {size[1]}, {len(r["reused"])} reused.'
def cover_end(s,b):
    """The last moment of a scene that still shows a full picture, before an iris or fade closes it."""
    return s['length']-{'iris':1.1,'fade':.65}.get(b.get('ending'),.25)
def cover_spot(p,ctx,tl,s,end,size):
    """The moment and text position that hide the least: the camera has settled, faces are in the picture and clear of the words."""
    L=s['length'];es=scene.engine_scene(p,tl,size);keys=[c['t'] for c in es['shots'][s['n']-1]['camera']]+[L];times=sorted({round(min(end,a+(b-a)*q),3) for a,b in zip(keys,keys[1:]) if b-a>.5 for q in(.55,.85)}) or [round(L*.5,3)];words=p['concept']['cover_text'].split();lines=max(1,min(4,len(words),round(len(' '.join(words))/9)));tall=min(.17*size[0]/size[1],.264/lines)*(.74+1.06*(lines-1));i=s['n']-1;rows=animator.report(p,ctx,es,[dict(index=i,times=times)])[0][i];best=None;lead=next(iter(p['board']['cast']),{}).get('id')
    for r in rows:
        for spot,band in(('top',(.12,.14+tall)),('bottom',(.84-tall,.87))):
            bad=0
            for who,c in r['cast'].items():
                if c.get('extra'):continue
                if not c['in']:bad+=4 if who==lead else .3;continue
                f0,f1=c['top'],max(c['top']+.02,2*c['head'][1]-c['top']);bad+=3*max(0,min(band[1],f1)-max(band[0],f0))/(f1-f0)+(0 if c['seen'] else 1)-(8*min(.2,f1-f0) if who==lead else 0)   # the main character, large
            score=bad-.25*r['t']/L+(.05 if spot=='bottom' else 0)
            if best is None or score<best[0]:best=(score,r['t'],spot)
    return best[1],best[2]
def cover(p,ctx,tl,out):
    c=p['board']['cover'];i=next(i for i,s in enumerate(tl['shots']) if s['id']==c['scene']);s,b=tl['shots'][i],p['board']['scenes'][i];size=SIZES[p['brief']['format']];end=cover_end(s,b);at,spot=c.get('at'),c.get('place')
    if at is None:t,auto=cover_spot(p,ctx,tl,s,end,size);at,spot=t,spot or auto
    animator.stills(p,ctx,tl,[(round(s['start']+min(end,at),3),out/'cover.jpg',dict(text=p['concept']['cover_text'],place=spot or 'top'))],size,1.5)
def changes(p,n):
    """What is different about this cut, in one line."""
    last=(p.get('cuts') or [{}])[-1].get('at',0);new=[r['summary'] for r in p.get('revisions') or [] if r['at']>last];hand=sum(1 for e in p.get('events') or [] if e['t']>last and e['kind']=='owner' and e['text'].startswith(('Edited ','Chose ','Changed ')))
    return 'First draft' if n==1 else textwrap.shorten(' '.join(new+([f'{hand} edit{"s" if hand>1 else ""} by hand.'] if hand else [])),400,placeholder=' …') or 'Rendered again'
def edit(p,ctx):
    """A new numbered cut every time. Earlier cuts are never touched."""
    tl=scene.timeline(p,ctx.folder);size=SIZES[p['brief']['format']];r=animator.render(p,ctx,tl,size,animator.FINAL);n=max([c['n'] for c in p.get('cuts') or []]+[0])+1;out=ctx.folder/'cuts'/str(n)
    if out.exists():host.clear(out)   # a leftover of an interrupted attempt at this same number, never a finished cut
    m=editor.assemble(p,ctx,tl,r['files'],out,size);ctx.note('Drawing the cover',.97,True);cover(p,ctx,tl,out)
    atomic(out/'storyboard.json',dict(schema=SCHEMA,title=p['title'],format=p['brief']['format'],board=p['board'],voices=p['voices'],concept=p['concept'],**({'readings':scene.chosen(p)} if scene.chosen(p) else {})))
    d=p.get('render') or {};loud=m['loudness'];cut=dict(n=n,at=time.time(),basis=revise.basis(p),engine=skill.stamp(),skill=skill.version(),seconds=tl['duration'],facts=dict(clean=m['clean'],captioned=m['captioned']),loudness={k:v for k,v in loud.items() if k not in('credits','stand_ins')},credits=loud.get('credits') or [],stand_ins=loud.get('stand_ins') or [],files={k:digest(out/k) for k in delivery.FILES},made=d.get('made') or [],reused=d.get('reused') or [],note=changes(p,n),shots=[dict(id=s['id'],n=s['n'],start=s['start'],length=s['length'],key=k,thumb=(p.get('thumbs') or {}).get(s['id'])) for s,k in zip(tl['shots'],r['keys'])])
    cut['voice_credits']=voice.credits(p,ctx.folder)
    return dict(cuts=(p.get('cuts') or [])+[cut]),f'Cut {n}: {tl["duration"]:.1f} seconds, {loud["lufs"]:.1f} LUFS, captions in place.'
def inspect(p,ctx):
    cut=p['cuts'][-1];tl=scene.timeline(p,ctx.folder);r=review.inspect(p,ctx,tl,cut,ctx.folder/'cuts'/str(cut['n']));cuts=copy.deepcopy(p['cuts']);cuts[-1]['review']=r
    n=sum(x['level']=='fix' for x in r['issues']);return dict(cuts=cuts),f'{n} to fix, {sum(x["level"]=="judge" for x in r["issues"])} for you to judge, {sum(x["level"]=="watch" for x in r["issues"])} to watch.' if r['issues'] else 'No problems found.'
film=lambda p:[revise.basis(p),skill.stamp()]
STAGES={s.name:s for s in[
 Stage('concept',_story.AGENT,_story.inputs,_story.run,['concept']),
 Stage('board','Storyboard Artist',_story.board_inputs,_story.board,['board','voices']),
 Stage('voice',voice.AGENT,voice.inputs,voice.run,['takes']),
 Stage('staging',staging.AGENT,lambda p:staging.inputs(p)+[skill.stamp()],staging.run,['thumbs']),
 Stage('preview',animator.AGENT,film,preview,['preview']),
 Stage('animate',animator.AGENT,film,animate,['render']),
 Stage('edit',editor.AGENT,film,edit,['cuts']),
 Stage('review',review.AGENT,lambda p:[p['cuts'][-1]['n'],p['cuts'][-1]['files']],inspect,['cuts']),
 Stage('deliver',delivery.AGENT,delivery.inputs,delivery.run,['exports'])]}
WEIGHT=dict(concept=3,board=1,voice=16,staging=7,preview=10,animate=46,edit=9,review=7,deliver=1)   # rough share of the time, for one progress bar
LINES=dict(concept=['concept'],film=['board','voice','staging','preview','animate','edit','review'],deliver=['deliver'],preview=['voice','staging','preview'])
TASK=dict(concept='Finding the story',board='Planning every scene',voice='Recording and timing the lines',staging='Checking every scene in the engine',preview='Rendering a motion preview',animate='Animating the full film',edit='Editing, mixing and captioning',review='Inspecting the finished cut',deliver='Packing the approved film')

# ---------------------------------------------------------------- the queue
class Office:
    """One worker, one job at a time, in order. A job that stops leaves everything it finished in place."""
    def __init__(self):self.q=collections.deque();self.cv=threading.Condition();self.now=None;self.thread=None;self.last=0
    def start(self):self.recover();self.thread=threading.Thread(target=self.loop,daemon=True,name='worker');self.thread.start()
    def recover(self):
        """The computer slept, the app quit or power was lost. Say so, and wait for the owner to press Resume."""
        for p in store.all():
            if not self.busy(p):continue
            with store.edit(p['id']) as q:
                for s in (q.get('stages') or {}).values():
                    if s['status']=='working':s['status']='stopped'
                q['job'].update(status='interrupted',error='The studio closed while this was running.',fix='Press Resume. Finished work is kept.',part=None);log(q,AGENT,'Work was interrupted. Everything finished so far is safe.','warn')
    def busy(self,p):return (p.get('job') or {}).get('status') in('queued','working')
    def add(self,pid,kind,**args):
        with store.edit(pid) as p:
            if self.busy(p):raise Bad('This project is already being worked on.')
            self.last=max(time.time(),self.last+.001);p['job']=dict(id=secrets.token_hex(6),kind=kind,args=args,status='queued',stage=None,note='Waiting for its turn',part=None,at=self.last,force=bool(args.get('force')))
            jid=p['job']['id']
        with self.cv:self.q.append((pid,jid));self.cv.notify()
        return p
    def ahead(self,pid):
        """How many films are made before this one."""
        with self.cv:q=[x[0] for x in self.q];return q.index(pid)+bool(self.now) if pid in q else 0
    def cancel(self,pid):
        with self.cv:
            for x in list(self.q):
                if x[0]==pid:self.q.remove(x)
            c=self.now if self.now and self.now.pid==pid else None
        if c:c.cancel()
        else:
            with store.edit(pid) as p:
                if self.busy(p):p['job'].update(status='cancelled',note='Stopped',fix='Press Resume to carry on.')
    def loop(self):
        while True:
            with self.cv:
                while not self.q:self.cv.wait()
                pid,jid=self.q.popleft()
            try:
                with host.awake():self.work(pid,jid)
            except Exception:traceback.print_exc()
            finally:self.now=None
    def work(self,pid,jid):
        try:p=store.load(pid)
        except Bad:return
        if p['job']['id']!=jid or p['job']['status']!='queued':return
        ctx=self.now=Ctx(pid,p['job'])
        with store.edit(pid) as p:p['job'].update(status='working',begun=time.time(),error=None,fix=None)
        def stop(*a):
            with store.edit(pid) as p:self.halt(p,*a)
        try:
            kind=p['job']['kind'];args=p['job']['args']
            if kind=='voices':self.voices(pid,ctx,args)
            elif kind=='takes':self.takes(pid,ctx,args)
            elif kind=='import':self.bring(pid,ctx,args)
            elif kind=='direct':self.direct(pid,ctx,args)
            else:
                if kind in('film','preview') and not concept_ok(p):raise Blocked('The concept is not approved.','Read the concept, then approve it.')
                for n in LINES[kind]:self.stage(pid,ctx,STAGES[n])
            with store.edit(pid) as p:self.finish(p,jid)
        except Cancelled:stop('cancelled','Stopped by you.','Press Resume to carry on from here.')
        except Blocked as e:stop('blocked',str(e),e.fix)
        except Bad as e:stop('blocked',str(e),'')
        except Exception as e:traceback.print_exc();stop('blocked',f'Unexpected problem: {type(e).__name__}: {e}',f'Press Retry. If it happens again, restart {NAME} and press Retry once more.')
    def finish(self,p,jid):
        if p['job']['id']==jid and p['job']['status']=='working':p['job'].update(status='done',note='Done',part=1,ended=time.time());p.pop('focus',None)
    def halt(self,p,status,error,fix):
        j=p['job'];j.update(status=status,error=error,fix=fix,part=None,ended=time.time());st=j.get('stage')
        if st and st in (p.get('stages') or {}) and p['stages'][st]['status']=='working':p['stages'][st].update(status='stopped',note=error)
        log(p,STAGES[st].agent if st in STAGES else AGENT,error,'warn' if status=='cancelled' else 'block')
    def stage(self,pid,ctx,s):
        ctx.check();p=store.load(pid)
        if s.done(p):return
        k=s.key(p);t=time.time()
        with store.edit(pid) as p:
            p.setdefault('stages',{})[s.name]=dict(status='working',agent=s.agent,input=k,at=t);p['job'].update(stage=s.name,note=f'{s.agent} is starting',part=0,beat=t);log(p,s.agent,TASK[s.name],'start',stage=s.name)
        out,note=s.run(p,ctx);ctx.check()
        with store.edit(pid) as p:
            if s.name=='board':p.pop('plan',None)   # new scenes have no direction yet
            carry=studio.follow(p,studio.lines(dict(board=out['board']))) if s.name=='board' else None
            p.update(out)
            if carry:p['studio']=carry   # takes chosen before the scenes existed
            p['stages'][s.name].update(status='done',seconds=round(time.time()-t,1),note=note,input=s.key(p) if s.after else k);log(p,s.agent,note,'done',stage=s.name,seconds=round(time.time()-t,1))
    def voices(self,pid,ctx,a):
        p=store.load(pid);l=next(l for l in bd.lines(p['board']) if l['who']==a['who']);rows=voice.audition(p,ctx,a['who'],l['text'],l['mood'],a['names'],(p.get('voices') or {}).get(a['who']))
        with store.edit(pid) as p:
            q=p.setdefault('auditions',{});q[a['who']]=rows+[r for r in q.get(a['who'],[]) if r['voice']['name'] not in a['names']];log(p,voice.AGENT,f'{len(rows)} voice{"s" if len(rows)!=1 else ""} read a line for you to compare.')
    def takes(self,pid,ctx,a):
        n=studio.record(store.load(pid),ctx,a['todo'])
        with store.edit(pid) as p:log(p,voice.AGENT,f'{n} new take{"s" if n!=1 else ""} for you to listen to.')
    def bring(self,pid,ctx,a):
        m=studio.align(store.load(pid),ctx,a)
        with store.edit(pid) as p:log(p,voice.AGENT,'Your file is ready to listen to.'+(f' Only {round(m*100)}% of the words were found in it, so listen before you choose it.' if m is not None and m<.6 else ''))
    def direct(self,pid,ctx,a):
        """Sonnet's plan for the film or for one shot, put into the scenes, then a real preview of it. Once the plan is saved, a Retry only draws and never asks again."""
        if not concept_ok(store.load(pid)):raise Blocked('The concept is not approved.','Read the concept, then approve it.')
        self.stage(pid,ctx,STAGES['voice']);b,plan=sonnet.direct(store.load(pid),ctx,a.get('scene'),a.get('text') or '')
        with store.edit(pid) as p:
            old={s['id']:s for s in p['board']['scenes']};n=[s['id'] for s in b['scenes'] if old.get(s['id'])!=s];p.update(board=b,plan=plan,edited=True,proposal=None,focus=n);hold(p,'board');unseal(p,'the shots were directed.');p['job'].update(kind='preview',args={},stage=None)
            log(p,sonnet.AGENT,f'{plan["name"]} directed {len(n)} shot{"s" if len(n)!=1 else ""} over {plan["route"]}. '+plan['said'][-1]['did'],'done')
        for n in LINES['preview']:self.stage(pid,ctx,STAGES[n])
office=Office()
def progress(p):
    """How far the whole film is, from 0 to 1."""
    j=p.get('job') or {};st=j.get('stage')
    if p.get('exports') and p['approval'].get('final'):return 1
    if st not in WEIGHT:return 0
    k=list(WEIGHT);return round((sum(WEIGHT[x] for x in k[:k.index(st)])+WEIGHT[st]*(j.get('part') or 0))/sum(WEIGHT.values()),3)

# ---------------------------------------------------------------- approvals and edits
def concept_key(p):
    c=p.get('concept');return keyof({k:c.get(k) for k in('story','choices','title','hook','cover_text','premise','cast','beats','payoff')})[:24] if c else None
def concept_ok(p):
    a=(p.get('approval') or {}).get('concept');return bool(a and a['key']==concept_key(p))
def unseal(p,why):
    """Any change to the film cancels the final approval. The approved cut and its export stay on disk."""
    a=p.setdefault('approval',{})
    if a.get('final'):a['final']=None;log(p,AGENT,f'Final approval cleared: {why}','warn')
def hold(p,*names):
    """Keep work the owner has edited: mark these stages as current so they are not regenerated."""
    for n in names:
        if all(p.get(k) is not None for k in STAGES[n].out):p.setdefault('stages',{}).setdefault(n,dict(agent=STAGES[n].agent,note='',at=time.time())).update(status='done',input=STAGES[n].key(p))
def adopt(p,d):
    """Apply a proposal exactly as shown."""
    old={s['id']:s for s in p['board']['scenes']};p['board']=d['board'];p['voices']=d['voices'];changed=[s['id'] for s in d['board']['scenes'] if old.get(s['id'])!=s]
    p.setdefault('revisions',[]).append(dict(at=time.time(),text=d['text'],summary=d['summary'],by=delegate.by(),scenes=[r['n'] for r in d['rows'] if r['status']!='same'],reused=d['reused'],before=(p.get('cuts') or [{}])[-1].get('n')));p['focus']=changed;p['proposal']=None;hold(p,'board');unseal(p,'the film changed.');log(p,revise.AGENT,d['summary'],'done')
def need_free(p):
    if office.busy(p):raise Bad('Wait for the current work to finish, or stop it first.')
def generator(x):
    """The story settings, or None. They only count where the story generator is installed."""
    if x is None:return None
    if not brain.CLAUDE:raise Bad('This copy has no story generator. Choose a story from the library.')
    from . import history
    return history.clean(x)
def create(topic='',story='',choices=None,format='9:16',history=None,reel=None,say=None,source=None):
    """Start a film from story settings, from a topic, from one story of the library, or from nothing at all."""
    topic=' '.join(str(topic or '').split())[:400]
    if format not in SIZES:raise Bad('This studio makes upright films, 1080 × 1920.')
    if not isinstance(choices or {},dict) or not isinstance(story or '',str):raise Bad('That request was not understood.')
    if story:_story.film(story,**(choices or {}))   # an unknown story or choice is refused before anything is saved
    if shutil.disk_usage(DATA if DATA.exists() else ROOT).free<3_000_000_000:raise Bad('There are less than 3 GB free on this disk. Make room first.')
    if history is not None and (story or topic):raise Bad('Choose either the story settings or a story from the library.')
    if say is not None:
        if story or topic or history is not None or reel is not None:raise Bad('A script for Voice Studio stands on its own.')
        say=studio.new(say);topic=say['title']
    if source is not None and reel is None:raise Bad('That request was not understood.')
    if reel is not None:
        if story or topic or history is not None:raise Bad('A Filipino reel starts from its own script.')
        from .reels import clean;reel=clean(reel);topic=reel['title']
    h=generator(history);s=brain.settings();writer='supplied' if reel or say else 'claude' if h else 'builtin' if story or s['writer']=='claude' else s['writer']
    if h:from .history import name;topic=name(h)
    p=dict(schema=SCHEMA,id=secrets.token_hex(8),title=topic[:60] or 'New film',rev=0,created=time.time(),brief=dict(topic=topic,story=story or '',choices=choices or {},format=format,writer=writer,model=s['local_model'],**({'history':h} if h else {}),**({'reel':reel} if reel else {})),approval={},stages={},events=[])
    if DATA!=(ROOT/'data').resolve():p['test']=True   # made in a separate test folder
    if say:p.update(scratch=True,voices=say['voices'],studio=say['studio']);studio.direct(p)
    if source is not None:studio.hand_over(store.load(source),p,reel)
    log(p,'You','Started a script in Voice Studio.' if say else 'Started a new film.','owner');store.save(p);return p['id']
def another(p,topic=None,story='',choices=None):
    """Look for another story before anything was made."""
    if p.get('cuts') or p.get('board'):raise Bad('This film has scenes already. Start a new film for another story.')
    if p['brief'].get('reel'):raise Bad('This reel is your own script. Start a new reel for another one.')
    if story:_story.film(story,**(choices or {}))
    c=p.get('concept') or {};p['brief'].update(story=story or '',choices=choices or {},**({'topic':' '.join(str(topic).split())[:400]} if topic is not None else {}),skip=[] if story else [*(p['brief'].get('skip') or []),*([c['story']] if c.get('story') else [])]);p['approval']['concept']=None
    if p.get('voices'):p['voices']={k:v for k,v in p['voices'].items() if k==bd.NARRATOR} or None   # the next story has other people
    was=p['brief'].pop('heart',None)   # a draft of the former generator goes on as a history
    if story:p['brief'].pop('history',None);p['brief']['writer']='builtin'
    elif was is not None:p['brief']['history']=generator({})
    elif c.get('script'):p['brief']['told']=[*(p['brief'].get('told') or []),f"{c['title']}: {c['premise']}"][-20:]
def write_concept(p,f):
    """The owner picks another opening or edits the words around the film."""
    c=p.get('concept')
    if not c:raise Bad('There is no concept yet.')
    if not isinstance(f,dict) or not f or not set(f)<={'pick','title','hook','cover_text','description','hashtags'}:raise Bad('That request is not supported.')
    c=copy.deepcopy(c)
    if 'pick' in f:
        if type(f['pick']) is not int or not 0<=f['pick']<len(c['options']):raise Bad('Choose one of the titles.')
        o=c['options'][f['pick']];c.update(pick=f['pick'],title=o['title'],hook=o['hook'],cover_text=_story.cover_words(o['title']))
    for k,lo,hi,name in(('title',3,90,'title'),('hook',12,160,'first line'),('cover_text',2,40,'cover text'),('description',0,900,'description')):
        if k in f:
            x=' '.join(str(f[k]).split())
            if not lo<=len(x)<=hi:raise Bad(f'The {name} needs {lo} to {hi} characters.')
            c[k]=x
    if 'hashtags' in f:
        t=f['hashtags'] if isinstance(f['hashtags'],list) else str(f['hashtags']).split();c['hashtags']=['#'+x for x in (re.sub(r'\W','',str(y)) for y in t[:8]) if x]
    if c==p['concept']:return
    first=c['hook']!=p['concept']['hook']
    if first and p.get('board') and (p.get('cuts') or p.get('revisions') or p.get('edited')):raise Bad('The film has scenes already. Change the first line in the storyboard.')
    if first and c.get('script'):
        from . import history
        history.rehook(c)
    p['concept']=c;p['title']=c['title'];p.setdefault('writer',{})['edited']=True;hold(p,'concept',*([] if first else ['board']))
    if first:p['board']=None
    unseal(p,'the concept changed.');log(p,'You','Changed the concept.','owner')
def approve_concept(p,key):
    if not p.get('concept'):raise Bad('There is no concept to approve yet.')
    if key!=concept_key(p):raise Bad('The concept changed since you opened it. Read it again, then approve.')
    p['approval']['concept']=dict(key=key,at=time.time(),by=delegate.by());log(p,'You',f'Approved the concept “{p["concept"]["title"]}”.','owner')
def approve_cut(p,n,token,watched,notes=None):
    """Bind an approval to one cut's exact files: the owner's after they played it, or the delegate's with a written review."""
    if not concept_ok(p):raise Bad('The concept changed. Approve it again before the final cut.')
    if not p.get('cuts') or p['cuts'][-1]['n']!=n:raise Bad('A newer cut exists. Watch that one before you approve.')
    cut=p['cuts'][-1]
    if cut['basis']!=revise.basis(p):raise Bad('There are changes that are not in this cut yet. Press Update cut first.')
    if not cut.get('review'):raise Bad('The review of this cut has not finished.')
    if token!=delivery.token(cut,p):raise Bad('This page shows an older version. Reload, watch the cut, then approve.')
    done=dict(by=delegate.by(),**(dict(review=delegate.checked(notes)) if delegate.acting() else {}))
    if not delegate.acting() and watched is not True:raise Bad('Play the cut before you approve it.')
    delivery.verify(p,cut);p['approval']['final']=dict(cut=n,token=token,at=time.time(),**done);log(p,'You',f'Approved cut {n} for export.','owner')
def seen(p,n,token):
    """Somebody played this cut from start to end."""
    c=next((c for c in p.get('cuts') or [] if c['n']==n),None)
    if not c or delivery.token(c,p)!=token:raise Bad('A newer cut exists.')
    c.setdefault('seen',time.time())
def edit_board(p,raw):
    """Save scenes edited by hand. Every scene is checked against what the engine can draw."""
    b,bad=bd.check(raw)
    if bad:raise Bad(' '.join(bad[:4]))
    if [c['id'] for c in b['cast']]!=[c['id'] for c in p['board']['cast']]:raise Bad('Characters cannot be added or removed here. Change their look or name.')
    if b==p['board']:return False
    old={s['id']:s for s in p['board']['scenes']};p['focus']=[s['id'] for s in b['scenes'] if old.get(s['id'])!=s];p['board']=b;p['edited']=True;p['proposal']=None;hold(p,'board');unseal(p,'scenes were edited.');log(p,'You',f'Edited {len(p["focus"]) or "the order of"} scene{"s" if len(p["focus"])!=1 else ""}.','owner');return True
def approve_shot(p,i,on):
    s=next((s for s in (p.get('board') or {}).get('scenes') or [] if s['id']==i),None);q=((p.get('plan') or {}).get('shots') or {}).get(i)
    if not s or q is None:raise Bad('That shot has no direction yet.')
    q['ok']=keyof(s) if on else None
def swap_plan(p):
    """Put the scenes from before the direction back, or the directed ones again. Neither is thrown away."""
    q=p.get('plan')
    if not q or not q.get('before'):raise Bad('There is no direction to take back.')
    now=p['board'];p['board']=bd.valid(q['before']);q['before']=now;p['focus']=[];p['edited']=True;p['proposal']=None;hold(p,'board');unseal(p,'the direction was switched.');log(p,'You','Switched the directed scenes '+('on.' if any(s.get('directed') for s in p['board']['scenes']) else 'off.'),'owner')
def edit_voice(p,who,v):
    if who!=bd.NARRATOR and who not in [c['id'] for c in (p.get('board') or {}).get('cast') or []]:raise Bad('That speaker is not in this film.')
    n=voice.check(v)
    filipino=voice.filipino(n)
    if filipino!=bool(p['brief'].get('reel')):raise Bad('The Filipino voices speak only in Filipino Reels.' if filipino else 'This reel is Filipino. Choose one of the Filipino voices.')
    if n!=(p.get('voices') or {}).get(who):p['voices']=dict(p.get('voices') or {},**{who:n});hold(p,'board');unseal(p,'a voice changed.');log(p,'You',f'Chose {voice.label(n)} for {who}.','owner')
def direct_voice(p,op,b):
    """What the owner does in Voice Studio. Returns the takes to record, if any. A film whose sound changed needs a new cut and a new approval."""
    was=scene.chosen(p);todo=None
    if op=='voice_direct':studio.direct(p);todo=studio.plan(p)
    elif op=='voice_take':
        n=b.get('n',1);which=b.get('passages')
        if type(n) is not int or not 1<=n<=3 or which is not None and not (isinstance(which,list) and which and all(isinstance(g,str) for g in which)):raise Bad('Choose passages and one to three takes.')
        todo=studio.plan(p,which,n)
        if not todo:raise Bad('Every passage has a take with this direction. Choose a passage and record another one.' if studio.desk(p)['passages'] else 'Press Direct automatically first.')
    elif op=='voice_line':q=studio.single(p,b.get('line'));todo=studio.plan(p,[q['g']])
    elif op=='voice_set':studio.change(p,b.get('passage'),b.get('fields') if isinstance(b.get('fields'),dict) else {})
    elif op=='voice_said':studio.spell(p,b.get('said'))
    elif op=='voice_use':studio.choose(p,b.get('passage'),b.get('take') or None)
    elif op=='voice_use_all':
        if not studio.choose_all(p):raise Bad('Every passage with a fitting take has one chosen already.')
    elif op=='voice_undo':studio.undo(p)
    elif op=='voice_script':studio.rewrite(p,b.get('script'))
    if scene.chosen(p)!=was:
        if p.get('board'):studio.ready(p);unseal(p,'a voice take changed.')
        log(p,'You','Changed which takes the film plays.' if p.get('board') else 'Changed the chosen takes.','owner')
    return todo
def restore(p,n):
    """Bring an earlier cut's scenes back as the current version. The later cut stays available."""
    if not any(c['n']==n for c in p.get('cuts') or []):raise Bad('Unknown cut.')
    f=read(store.folder(p['id'])/'cuts'/str(n)/'storyboard.json');b=bd.valid(f['board'],f'Cut {n}');old={s['id']:s for s in p['board']['scenes']};p['board'],p['voices']=b,f['voices']
    if f.get('readings') or scene.chosen(p):studio.bring_back(p,f.get('readings') or [])
    p['focus']=[s['id'] for s in b['scenes'] if old.get(s['id'])!=s];p['proposal']=None;p.setdefault('revisions',[]).append(dict(at=time.time(),text=f'Return to cut {n}',summary=f'Scenes from cut {n} restored.',by=delegate.by(),scenes=[],reused=0,before=p['cuts'][-1]['n']));hold(p,'board');unseal(p,f'cut {n} was restored.');log(p,'You',f'Restored the scenes of cut {n}.','owner')
def fresh(p):
    """Is the newest cut made from what is on screen now?"""
    return bool(p.get('cuts')) and p['cuts'][-1]['basis']==revise.basis(p)
def pending(p,tl):
    """Scenes whose pictures are not in the newest cut."""
    was={s['id']:s['key'] for s in p['cuts'][-1]['shots']};size=SIZES[p['brief']['format']];sc=scene.engine_scene(p,tl,size);return [s['id'] for i,s in enumerate(tl['shots']) if was.get(s['id'])!=animator.key(sc,i,size,animator.FINAL)]
