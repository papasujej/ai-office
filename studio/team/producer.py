"""Executive Producer. Owns the episode record, the approvals and the one-at-a-time work queue. Every other agent is called from here."""
import collections,shutil,textwrap,traceback
from .core import *
from . import animator,brain,cast,delivery,editor,ideas,intake,packaging,plain,review,revise,scene,skill,staging,storyboard,voice,writer
from . import stagecraft as sc
AGENT='Executive Producer'

# ---------------------------------------------------------------- stages
class Stage:
    """One agent's turn: what it reads, what it saves. Skipped when nothing it reads has changed, so a retry never repeats finished work."""
    def __init__(self,name,agent,inputs,run,out,after=False):self.name=name;self.agent=agent;self.inputs=inputs;self.run=run;self.out=out;self.after=after
    def key(self,p):return keyof(self.inputs(p))[:20]
    def done(self,p):
        s=(p.get('stages') or {}).get(self.name);return bool(s and s['status']=='done' and s['input']==self.key(p) and all(p.get(k) is not None for k in self.out))
def idea(p,ctx):intake.notes(p,ctx);return ideas.run(p,ctx)
def audition(p,ctx):
    """Pick a voice for the narrator and every speaking character. A voice the owner chose is never replaced."""
    had=p.get('voices') or {};say={}
    for l in storyboard.lines(p):say.setdefault(l['who'],[]).append(l['text'])
    out={};rows=dict(p.get('auditions') or {});kept=0
    for who,ls in say.items():
        c=next((c for c in p['cast'] if c['id']==who),None);src=c and next((x for x in cast.shelf() if x.get('key')==c.get('from')),None)
        if had.get(who,{}).get('by')=='owner' or who in had and who in rows:out[who]=had[who];kept+=1;continue
        if src and src.get('chosen'):out[who]=dict(voice.check(src['chosen']),by='library');kept+=1;continue
        base={} if who=='narrator' else dict(robot=dict(pitch=1.18,fx='robot'),bug=dict(pitch=1.34,speed=1.05),animal=dict(pitch=1.1)).get(c['species'],dict(pitch=1.12) if c['voice'] in('boy','girl') else {});text=max(ls[:4],key=len)
        rows[who]=voice.audition(p,ctx,who,text,voice.KINDS['narrator' if who=='narrator' else c['voice']],base);out[who]=dict(rows[who][0]['voice'],by='audition')
    return dict(voices=out,auditions=rows),(f'{len(say)-kept} voice{"s" if len(say)-kept!=1 else ""} auditioned. ' if len(say)-kept else 'Voices kept. ')+', '.join(f'{k}: {v["name"].split("_")[1].title()}' for k,v in out.items())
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
    r=animator.render(p,ctx,tl,small,animator.DRAFT,which);short=editor.sub(tl,which);k=keyof([r['keys'],p.get('voices'),[s['sounds'] for s in short['shots']],tl['music'],tl['music_level']])[:16];out=ctx.folder/'previews'/k
    if not (out/'preview.json').exists():
        m=editor.assemble(p,ctx,short,r['files'],out,small);bad,rows=review.motion(out/'clean.mp4',short,small);atomic(out/'preview.json',dict(facts=m,issues=bad,motion=rows))
    f=read(out/'preview.json');bad=[x for x in f['issues'] if x['level']=='fix'];row=dict(key=k,scenes=[i+1 for i in which],shots=[ids[i] for i in which],seconds=short['duration'],facts=f['facts']['captioned'],passed=not bad,issues=f['issues'],at=time.time(),basis=revise.basis(p))
    with store.edit(p['id']) as q:q['preview']=row
    if bad and not (p.get('job') or {}).get('force'):raise Blocked('The motion preview did not pass: '+' '.join(x['text'] for x in bad),'Edit that scene, or press Continue anyway.')
    return dict(preview=row),f'{short["duration"]:.1f} seconds, scenes {which[0]+1} to {which[-1]+1}. Motion check '+('passed.' if not bad else 'overridden.')
def animate(p,ctx):
    tl=scene.timeline(p,ctx.folder);size=SIZES[p['brief']['format']];t=time.time();r=animator.render(p,ctx,tl,size,animator.FINAL)
    return dict(render=dict(keys=r['keys'],made=r['made'],reused=r['reused'],basis=revise.basis(p),seconds=round(time.time()-t,1))),f'{len(r["made"])} scenes rendered at {size[0]} × {size[1]}, {len(r["reused"])} reused.'
def cover_end(s):
    """The last moment of a scene that still shows a full picture, before an iris or fade closes it."""
    return s['length']-{'iris':1.1,'fade':.65}.get(s.get('ending'),.05)
def cover_spot(p,ctx,tl,s,size):
    """The moment and text position that hide the least: faces clear, the lights that matter lit."""
    L=s['length'];n=9;a,b=L*.12,min(L*.92,cover_end(s));times=[round(a+(b-a)*k/(n-1),3) for k in range(n)];words=revise.cover_text(p).split();lines=max(1,min(4,len(words),round(len(' '.join(words))/9)));tall=min(.17*size[0]/size[1],.264/lines)*(.74+1.06*(lines-1));i=s['n']-1;rows=animator.report(p,ctx,scene.engine_scene(p,tl,size),[dict(index=i,times=times)])[i];best=None
    for r in rows:
        for place,band in(('top',(.12,.14+tall)),('bottom',(.84-tall,.87))):
            bad=0
            for c in r['cast'].values():
                if not c['shown']:continue
                x0,y0,x1,y1=c['box'];f0,f1=y0,y0+(y1-y0)*.5;hit=max(0,min(band[1],f1)-max(band[0],f0))/max(.01,f1-f0);bad+=3*hit+(0 if c['head'] else 1.5)
            for w,(x,y) in r['focus'].items():bad+=1.2*(band[0]<y<band[1])
            score=bad-1.1*sum(r['lit'].values())/max(1,len(r['lit']))-.25*r['t']/L+(.05 if place=='bottom' else 0)
            if best is None or score<best[0]:best=(score,r['t'],place)
    return best[1],best[2]
def cover(p,ctx,tl,out):
    c=p['board'].get('cover') or {};s=next((s for s in tl['shots'] if s['id']==c.get('shot')),tl['shots'][-1]);size=SIZES[p['brief']['format']];at,place=c.get('at'),c.get('place')
    if at is None:t,auto=cover_spot(p,ctx,tl,s,size);at,place=t,place or auto
    animator.stills(p,ctx,tl,[(round(s['start']+min(cover_end(s),at),3),out/'cover.jpg',dict(text=revise.cover_text(p),place=place or 'top'))],size,1.5)
def story(p,n):
    """What is different about this cut, in one line."""
    last=(p.get('cuts') or [{}])[-1].get('at',0);new=[r['summary'] for r in p.get('revisions') or [] if r['at']>last];hand=sum(1 for e in p.get('events') or [] if e['t']>last and e['kind']=='owner' and e['text'].startswith(('Edited ','Chose ','Changed ')))
    return 'First draft' if n==1 else textwrap.shorten(' '.join(new+([f'{hand} edit{"s" if hand>1 else ""} by hand.'] if hand else [])),400,placeholder=' …') or 'Rendered again'
def edit(p,ctx):
    """A new numbered cut every time. Earlier cuts are never touched."""
    tl=scene.timeline(p,ctx.folder);size=SIZES[p['brief']['format']];r=animator.render(p,ctx,tl,size,animator.FINAL);n=max([c['n'] for c in p.get('cuts') or []]+[0])+1;out=ctx.folder/'cuts'/str(n)
    if out.exists():shutil.rmtree(out)   # a leftover of an interrupted attempt at this same number, never a finished cut
    m=editor.assemble(p,ctx,tl,r['files'],out,size);ctx.note('Drawing the cover',.97,True);cover(p,ctx,tl,out)
    atomic(out/'storyboard.json',dict(title=p['title'],format=p['brief']['format'],board=p['board'],cast=p['cast'],voices=p.get('voices'),packaging=p['packaging'],idea=p['idea']))
    d=p.get('render') or {};cut=dict(n=n,at=time.time(),basis=revise.basis(p),engine=skill.stamp(),skill=skill.version(),seconds=tl['duration'],facts=dict(clean=m['clean'],captioned=m['captioned']),loudness=m['loudness'],files={k:digest(out/k) for k in delivery.FILES},made=d.get('made') or [],reused=d.get('reused') or [],note=story(p,n),shots=[dict(id=s['id'],n=s['n'],start=s['start'],length=s['length'],key=k,thumb=(p.get('thumbs') or {}).get(s['id'])) for s,k in zip(tl['shots'],r['keys'])])
    return dict(cuts=(p.get('cuts') or [])+[cut]),f'Cut {n}: {tl["duration"]:.1f} seconds, {m["loudness"]["lufs"]:.1f} LUFS, captions in place.'
def inspect(p,ctx):
    cut=p['cuts'][-1];tl=scene.timeline(p,ctx.folder);r=review.inspect(p,ctx,tl,cut,ctx.folder/'cuts'/str(cut['n']));cuts=copy.deepcopy(p['cuts']);cuts[-1]['review']=r
    n=sum(x['level']=='fix' for x in r['issues']);return dict(cuts=cuts),f'{n} to fix, {sum(x["level"]=="judge" for x in r["issues"])} for you to judge, {sum(x["level"]=="watch" for x in r["issues"])} to watch.' if r['issues'] else 'No problems found.'
film=lambda p:[revise.basis(p),skill.stamp()]
STAGES={s.name:s for s in[
 Stage('idea','Idea Producer',ideas.inputs,idea,['idea']),
 Stage('research','Researcher',ideas.research_inputs,ideas.research,['research']),
 Stage('packaging',packaging.AGENT,packaging.inputs,packaging.run,['packaging']),
 Stage('script',writer.AGENT,writer.inputs,writer.run,['script']),
 Stage('cast',cast.AGENT,cast.inputs,cast.run,['cast']),
 Stage('audition',voice.AGENT,lambda p:[p['script'],[c['id'] for c in p['cast']]],audition,['voices']),
 Stage('board',storyboard.AGENT,storyboard.inputs,lambda p,ctx:storyboard.run(p,ctx) if brain.ready() else layout(p,ctx),['board']),
 Stage('voice',voice.AGENT,voice.inputs,voice.run,['takes']),
 Stage('staging',staging.AGENT,lambda p:staging.inputs(p)+[skill.stamp()],lambda p,ctx:stage_check(p,ctx),['thumbs'],after=True),
 Stage('preview',animator.AGENT,film,preview,['preview']),
 Stage('animate',animator.AGENT,film,animate,['render']),
 Stage('edit',editor.AGENT,film,edit,['cuts']),
 Stage('review',review.AGENT,lambda p:[p['cuts'][-1]['n'],p['cuts'][-1]['files']],inspect,['cuts']),
 Stage('deliver',delivery.AGENT,delivery.inputs,delivery.run,['exports'])]}
LINES=dict(concept=['idea','research','packaging'],film=['script','cast','audition','board','voice','staging','preview','animate','edit','review'],deliver=['deliver'])
def stage_check(p,ctx):
    """New storyboards are corrected freely. After the owner has edited, only scenes Claude just changed may be corrected; the rest is only reported."""
    free=p.get('free')
    if free is None:return staging.run(p,ctx)
    b,notes,ch=staging.check(p,ctx,set(free) or {'none'}) if free else (p['board'],[],[]);rest=[s['id'] for s in p['board']['shots'] if s['id'] not in free];_,more,_=staging.check(dict(p,board=b),ctx,set(rest),fix=False) if rest else (0,[],0);seen=set();notes=[x for x in notes+more if not((x['n'],x['text']) in seen or seen.add((x['n'],x['text'])))];return dict(board=b,staging=notes,thumbs=staging.thumbs(dict(p,board=b),ctx)),f'{len(ch)} corrected, {sum(x["level"]=="warn" for x in notes)} to watch.'
def layout(p,ctx):
    """Without Claude: a plain, rule-based layout that says so. The owner edits it like any other storyboard."""
    script=storyboard.lines(p);notes=[l.get('note') for l in script];sets=p['idea']['settings'];cams=[('full','front','push'),('medium','left','hold'),('close','front','push'),('full','right','pan_right'),('medium','front','orbit_left'),('full','low','push')];shots=[]
    first=[c['id'] for c in p['cast']]
    for n,l in enumerate(script):
        st=sets[min(len(sets)-1,n*len(sets)//len(script))];f,a,m=cams[n%len(cams)];s=dict(purpose=(l.get('note') or l['text'])[:80],set=st['set'],light=st['light'],camera=dict(frame=f,angle=a,move=m,on=first[:2] if f in('full','wide') else first[:1]),cast=[dict(who=i) for i in first] if not n else [],lines=[dict(who=l['who'],text=l['text'])],actions=[],props=[],state={},transition='cut',tail=1.4 if n==len(script)-1 else .3)
        acts,lost,_,_=plain.direct((l.get('note') or '')+'. '+l['text'],dict(s,cast=[dict(who=i) for i in first]),p['cast'])
        if l['who'] in first:acts=[dict(who=l['who'],do='talk',at=0)]+acts
        s['actions']=acts or [dict(who=first[n%len(first)],do='look',target='camera' if n%2 else 'up',at=.2),dict(who=first[n%len(first)],do='nod',at=1)]
        s['camera']['on']=list(dict.fromkeys([x['who'] for x in acts if x['who'] in first]+s['camera']['on']))[:2];shots.append(s)
    b,bad=sc.board(dict(music='curious',shots=shots),p['cast']);b['cover']=dict(shot=b['shots'][-1]['id']);return dict(board=b,board_by='layout',board_notes=bad[:20]),f'{len(b["shots"])} scenes laid out by simple rules, no model used. Edit them before you rely on them.'

# ---------------------------------------------------------------- the queue
class Office:
    """One worker, one job at a time, in order. A job that stops leaves everything it finished in place."""
    def __init__(self):self.q=collections.deque();self.cv=threading.Condition();self.now=None;self.thread=None;self.dead=False
    def start(self):self.recover();self.thread=threading.Thread(target=self.loop,daemon=True,name='worker');self.thread.start()
    def recover(self):
        """The Mac slept, the app quit or power was lost: say so, and wait for the owner to press Resume."""
        for p in store.all():
            if (p.get('job') or {}).get('status') in('queued','working'):
                with store.edit(p['id']) as q:
                    q['job'].update(status='interrupted',error='The studio closed while this was running.',fix='Press Resume. Finished work is kept.',part=None)
                    for s in (q.get('stages') or {}).values():
                        if s['status']=='working':s['status']='stopped'
                    log(q,AGENT,'Work was interrupted. Everything finished so far is safe.','warn')
    def busy(self,p):return (p.get('job') or {}).get('status') in('queued','working')
    def add(self,pid,kind,**args):
        with store.edit(pid) as p:
            if self.busy(p):raise Bad('This project is already being worked on.')
            p['job']=dict(id=secrets.token_hex(6),kind=kind,args=args,status='queued',stage=None,note='Waiting for its turn',part=None,at=time.time(),force=bool(args.get('force')))
            jid=p['job']['id']
        with self.cv:self.q.append((pid,jid));self.cv.notify()
        return p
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
            try:self.work(pid,jid)
            except Exception:traceback.print_exc()
            finally:self.now=None
    def work(self,pid,jid):
        try:p=store.load(pid)
        except Bad:return
        if p['job']['id']!=jid or p['job']['status']!='queued':return
        ctx=self.now=Ctx(pid,p['job'])
        with store.edit(pid) as p:p['job'].update(status='working',begun=time.time(),error=None,fix=None)
        try:
            kind=p['job']['kind'];args=p['job']['args']
            if kind=='note':self.propose(pid,ctx,args['text'],args.get('scenes'))
            elif kind=='voices':self.voices(pid,ctx,args)
            else:
                for n in LINES[kind]:self.stage(pid,ctx,STAGES[n])
                if kind=='film':self.polish(pid,ctx)
            with store.edit(pid) as p:p['job'].update(status='done',note='Done',part=1,ended=time.time());p.pop('focus',None)
        except Cancelled:
            with store.edit(pid) as p:self.halt(p,'cancelled','Stopped by you.','Press Resume to carry on from here.')
        except Blocked as e:
            with store.edit(pid) as p:self.halt(p,'blocked',str(e),e.fix)
        except Bad as e:
            with store.edit(pid) as p:self.halt(p,'blocked',str(e),'')
        except Exception as e:
            traceback.print_exc()
            with store.edit(pid) as p:self.halt(p,'blocked',f'Unexpected problem: {type(e).__name__}: {e}','Press Retry. If it happens again, open this project in Claude Code and paste the message.')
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
            p.update(out);p['stages'][s.name].update(status='done',seconds=round(time.time()-t,1),note=note,input=s.key(p) if s.after else k);log(p,s.agent,note,'done',stage=s.name,seconds=round(time.time()-t,1))
    def polish(self,pid,ctx):
        """One automatic round for clear mistakes in a first draft. After that, changes are the owner's call."""
        p=store.load(pid);cut=p['cuts'][-1];fix=[x for x in cut['review']['issues'] if x['level']=='fix' and x.get('change')]
        if not fix or p.get('polished') or any(c.get('review') for c in p['cuts'][:-1]) or not brain.ready():return
        with store.edit(pid) as p:p['polished']=True;p['job'].update(stage='review',note='Correcting what the review found',part=0);log(p,review.AGENT,f'{len(fix)} clear mistakes found. Correcting them now.','start',stage='review')
        d=revise.propose(p,ctx,' '.join(f'In scene {x["n"]}: {x["change"]}' for x in fix[:5])[:1500])
        if d['empty'] or d['concept'] or len([r for r in d['rows'] if r['status']!='sound'])>8:
            ctx.log(review.AGENT,'The correction would have changed too much, so it is left for you to judge.','warn');return
        with store.edit(pid) as p:adopt(p,d,'review')
        for n in LINES['film'][4:]:self.stage(pid,ctx,STAGES[n])
    def propose(self,pid,ctx,text,scenes=None):
        with store.edit(pid) as p:p['job'].update(stage='review');log(p,revise.AGENT,f'Trying better camera positions for {len(scenes)} scenes.' if scenes else f'Reading your note: “{text[:160]}”','start')
        d=reframe(store.load(pid),ctx,text,scenes) if scenes else revise.propose(store.load(pid),ctx,text)
        with store.edit(pid) as p:p['proposal']=d;log(p,revise.AGENT,d['summary'] if not d['empty'] else 'That note would not change the film.','done')
    def voices(self,pid,ctx,a):
        p=store.load(pid);who=a['who'];names=a.get('names') or list(voice.VOICES)[:3];text=next((l['text'] for s in p['board']['shots'] for l in s['lines'] if l['who']==who),None) if p.get('board') else next((l['text'] for l in storyboard.lines(p) if l['who']==who),None)
        rows=voice.audition(p,ctx,who,text or 'This is how I would tell the story.',names,(p.get('voices') or {}).get(who))
        with store.edit(pid) as p:
            q=p.setdefault('auditions',{});old=[r for r in q.get(who,[]) if r['voice']['name'] not in names];q[who]=rows+old;log(p,voice.AGENT,f'{len(rows)} more voices read a line for {who}.')
office=Office()
def flagged(p):
    ids={s['id'] for s in (p.get('board') or {}).get('shots') or []};return [i for i in dict.fromkeys(x['shot'] for x in p.get('staging') or [] if x['level']=='warn' and x.get('kind') not in('words','light')) if i in ids]
def reframe(p,ctx,text,ids):
    """Let the stage check correct the scenes it flagged, shown first as a proposal like any other change."""
    b,notes,_=staging.check(p,ctx,set(ids));v=p.get('voices') or {};say=[f'Scene {x["n"]}: {x["text"][0].lower()+x["text"][1:]}' for x in notes if x['level']=='fixed'];left=[f'Scene {x["n"]}: {x["text"]}' for x in notes if x['level']=='warn']
    return dict(id=secrets.token_hex(6),text=text,summary=' '.join(say) or 'No better camera position was found.',by='stage',board=b,voices=v,concept={},unsupported=left[:6],empty=b==p['board'],base=keyof([p['board'],p.get('voices')]),at=time.time(),**revise.compare(p,b,v))
TASK=dict(idea='Finding the story',research='Checking facts',packaging='Writing titles, hooks and covers',script='Writing the script',cast='Designing the cast',audition='Auditioning voices',board='Planning every scene',voice='Recording and timing the lines',staging='Checking every scene in the engine',preview='Rendering a motion preview',animate='Animating the full film',edit='Editing, mixing and captioning',review='Inspecting the finished cut',deliver='Packing the approved film')

# ---------------------------------------------------------------- approvals and edits
def concept_key(p):
    if not p.get('idea') or not p.get('packaging'):return None
    k=p['packaging'];o=k['options'][k['pick']];return keyof([{x:p['idea'].get(x) for x in('title','premise','beats','characters','settings','payoff')},{x:o[x] for x in('title','hook_line','hook_action','cover_text','cover_image')},k['promise']])[:24]
def concept_ok(p):
    a=(p.get('approval') or {}).get('concept');return bool(a and a['key']==concept_key(p))
def unseal(p,why):
    """Any change to the film cancels the final approval. The approved cut and its export stay on disk."""
    a=p.setdefault('approval',{})
    if a.get('final'):a['final']=None;log(p,AGENT,f'Final approval cleared: {why}','warn')
def hold(p,*names):
    """Keep work the owner has edited: mark these stages as current so they are not regenerated."""
    for n in names:
        s=p.setdefault('stages',{}).setdefault(n,dict(status='done',agent=STAGES[n].agent,note='',at=time.time()))
        if all(p.get(k) is not None for k in STAGES[n].out):s.update(status='done',input=STAGES[n].key(p))
def adopt(p,d,by):
    """Apply a proposal exactly as shown."""
    old={s['id']:s for s in p['board']['shots']};changed=[s['id'] for s in d['board']['shots'] if old.get(s['id'])!=s];p['board']=d['board'];p['voices']=d['voices'];c=d.get('concept') or {}
    if c:
        o=p['packaging']['options'][p['packaging']['pick']]
        for k,v in c.items():
            if k=='title':o['title']=v;p['title']=v
            elif k in('hook_line','cover_text'):o[k]=v
            elif k=='promise':p['packaging']['promise']=v
            else:p['idea'][k]=v
    p.setdefault('revisions',[]).append(dict(at=time.time(),text=d['text'],summary=d['summary'],by=by,scenes=[r['n'] for r in d['rows'] if r['status'] in('changed','added','carried')],reused=d['reused'],before=(p.get('cuts') or [{}])[-1].get('n')));p['free']=p.get('free') if by=='review' else changed if d['by']=='claude' else [];p['focus']=changed;p['proposal']=None;hold(p,'script','cast','audition','board');unseal(p,'the film changed.');log(p,revise.AGENT,d['summary'],'done')
def need_free(p):
    if office.busy(p):raise Bad('Wait for the current work to finish, or stop it first.')
LENGTHS=(15,90)
def create(topic='',script='',keep=True,length=50,format='9:16',cast_keys=(),wish='',link='',files=(),kind='auto'):
    """Start a film from a topic, a script, a file, a reference, or nothing at all."""
    topic,script=str(topic or '').strip()[:1200],str(script or '').strip()
    if len(script)>6000:raise Bad('Keep the script under 6,000 characters.')
    if format not in SIZES:raise Bad('Choose 9:16, 16:9 or 1:1.')
    if not isinstance(length,(int,float)) or not LENGTHS[0]<=length<=LENGTHS[1]:raise Bad('Choose a length from 15 to 90 seconds.')
    if kind not in('auto','fiction'):raise Bad('Unknown story type.')
    shelf={c['key']:c for c in cast.shelf()};use=[]
    for k in list(cast_keys)[:4]:
        if k not in shelf:raise Bad('That character is no longer in the library.')
        use.append({x:shelf[k][x] for x in('name','species','size','role','nature','voice','look')}|{'from':k})
    pid=secrets.token_hex(8);d=store.folder(pid);b=dict(topic=topic,script=script,keep=bool(keep) if script else False,length=int(length),format=format,cast=use,kind=kind)
    for f in list(files)[:3]:
        f=Path(f);k=intake.kind(f.name)
        if k=='script':b['script']=intake.script(f);b['keep']=bool(keep)
        elif k=='reference':b['reference']=dict(intake.strip(f,d/'intake'),wish=str(wish or '')[:400])
        else:raise Bad('Use a text, Word, subtitle, picture or video file.')
    if link:
        if not re.match(r'https?://[^\s]{4,500}$',str(link)):raise Bad('That link does not look right.')
        b.setdefault('reference',{}).update(link=str(link),wish=str(wish or '')[:400]);b['reference'].setdefault('notes','' if b['reference'].get('sheet') else (str(wish or '')[:400] or 'The owner linked a reference. It was not opened or downloaded.'))
    p=dict(schema=SCHEMA,id=pid,title=slug(topic.split('\n')[0],60) if topic else 'New film',rev=0,created=time.time(),brief=b,stages={},approval={},cuts=[],revisions=[],events=[]);log(p,AGENT,'New film opened.'+(' Your script will be kept word for word.' if b['keep'] else ''));store.save(p)
    return pid
def write_concept(p,f):
    """The owner writes or edits the concept. Works with or without Claude."""
    T=lambda k,n,d='':' '.join(str(f.get(k) if f.get(k) is not None else d).split())[:n];i=copy.deepcopy(p.get('idea') or {});k=copy.deepcopy(p.get('packaging') or {});new=not i
    title=T('title',80,p['title']);premise=T('premise',900,i.get('premise',''))
    if not title or not premise:raise Bad('A concept needs a title and a story.')
    beats=[dict(name=str(b.get('name') or 'Beat')[:24],happens=' '.join(str(b.get('happens') or '').split())[:260]) for b in(f.get('beats') if f.get('beats') is not None else i.get('beats') or []) if str(b.get('happens') or '').strip()][:10]
    if not beats:raise Bad('Add at least one story beat.')
    ch=f.get('characters') if f.get('characters') is not None else i.get('characters');out=[]
    for c in ch or []:
        n=re.sub('[^A-Za-z ]','',str(c.get('name') or '')).strip()[:16]
        if not n or c.get('species') not in sc.SPECIES:raise Bad('Every character needs a name and a kind.')
        out.append(dict(name=n,species=c['species'],role=str(c.get('role') or '')[:120],nature=str(c.get('nature') or '')[:160],looks=str(c.get('looks') or '')[:200]))
    if not 1<=len(out)<=4 or len({c['name'].lower() for c in out})<len(out):raise Bad('Use one to four characters with different names.')
    st=[dict(set=s['set'],light=s['light']) for s in(f.get('settings') if f.get('settings') is not None else i.get('settings') or []) if s.get('set') in sc.SETS and s.get('light') in sc.V['lights']][:3]
    if not st:raise Bad('Choose a place for the story.')
    i.update(title=title,premise=premise,beats=beats,characters=out,settings=st,payoff=T('payoff',400,i.get('payoff') or beats[-1]['happens']),muted=i.get('muted') or '',factual=bool(i.get('factual')),claims=i.get('claims') or [],adapted=i.get('adapted') or '')
    if new:k=dict(options=[],pick=0,promise='',description='',hashtags=[],recommended=None)
    n=f.get('pick',k['pick']);n=n if isinstance(n,int) and 0<=n<max(1,len(k['options'])) else 0
    if not k['options']:k['options']=[dict(title=title,hook_line='',hook_action='',cover_text='',cover_image='',why='Written by you.')]
    if n!=k['pick'] and 'title' not in f:title=k['options'][n]['title']
    k['pick']=n;o=k['options'][n];o.update(title=title,hook_line=T('hook_line',160,o['hook_line']),hook_action=T('hook_action',300,o['hook_action'] or beats[0]['happens']),cover_text=T('cover_text',28,o['cover_text'] or title),cover_image=T('cover_image',300,o['cover_image'] or i['payoff']));i['title']=title
    k['promise']=T('promise',400,k['promise'] or i['payoff']);k['description']=T('description',600,k['description'] or premise)
    if f.get('hashtags') is not None:k['hashtags']=['#'+re.sub('[^A-Za-z0-9]','',h) for h in f['hashtags'] if re.sub('[^A-Za-z0-9]','',str(h))][:6]
    was=concept_key(p);p['idea'],p['packaging'],p['title']=i,k,title;p.setdefault('research',dict(needed=False,claims=[],note='Written by you. No facts were checked.'));hold(p,'idea','research','packaging')
    if concept_key(p)!=was and (p.get('approval') or {}).get('concept'):p['approval']['concept']=None;log(p,AGENT,'The concept changed, so it needs your approval again.','warn')
    if p.get('cuts'):unseal(p,'the title or concept changed.')
    log(p,'You','Edited the concept.','owner')
def approve_concept(p,key):
    if not p.get('idea') or not p.get('packaging'):raise Bad('There is no concept to approve yet.')
    if key!=concept_key(p):raise Bad('The concept changed since you opened it. Read it again, then approve.')
    p['approval']['concept']=dict(key=key,at=time.time());o=p['packaging']['options'][p['packaging']['pick']];p['title']=o['title'];log(p,'You',f'Approved the concept “{o["title"]}”.','owner')
def approve_cut(p,n,token,watched,notes=None):
    """Bind the owner's approval to one cut's exact files."""
    if not concept_ok(p):raise Bad('The concept changed. Approve it again before the final cut.')
    if not p.get('cuts') or p['cuts'][-1]['n']!=n:raise Bad('A newer cut exists. Watch that one before you approve.')
    cut=p['cuts'][-1]
    if cut['basis']!=revise.basis(p):raise Bad('There are changes that are not in this cut yet. Press Update cut first.')
    if not cut.get('review'):raise Bad('The review of this cut has not finished.')
    if token!=delivery.token(cut,p):raise Bad('This page shows an older version. Reload, watch the cut, then approve.')
    if watched is not True:raise Bad('Play the cut before you approve it.')
    delivery.verify(p,cut);p['approval']['final']=dict(cut=n,token=token,at=time.time());log(p,'You',f'Approved cut {n} for export.','owner')
def edit_board(p,raw):
    """Save scenes edited by hand. Every scene is checked against what the skill supports."""
    b,bad=sc.board(raw,p['cast'])
    if bad:raise Bad(' '.join(bad[:4]))
    was=p.get('board') or dict(shots=[]);c=raw.get('cover') or was.get('cover') or {};ids=[s['id'] for s in b['shots']];b['cover']=dict(shot=c.get('shot') if c.get('shot') in ids else ids[-1],**({'at':sc.num(c['at'],0,20,0,'Cover time',bad)} if c.get('at') is not None else {}),**({'place':c['place']} if c.get('place') in('top','bottom') else {}))
    if b==was:return False
    old={s['id']:s for s in was['shots']};p['focus']=[s['id'] for s in b['shots'] if old.get(s['id'])!=s];p['free']=[];p['board']=b;p['proposal']=None;hold(p,'script','cast','audition','board');unseal(p,'scenes were edited.');log(p,'You',f'Edited {len(p["focus"]) or "the order of"} scene{"s" if len(p["focus"])!=1 else ""}.','owner');return True
def edit_voice(p,who,v):
    if who not in (p.get('voices') or {}):raise Bad('That speaker is not in this film.')
    n=dict(voice.check(v),by='owner')
    if {k:n[k] for k in('name','speed','pitch','fx')}!={k:p['voices'][who][k] for k in('name','speed','pitch','fx')}:p['voices'][who]=n;p['free']=[];hold(p,'audition');unseal(p,'a voice changed.');log(p,'You',f'Chose {voice.VOICES[n["name"]].split(" ·")[0]} for {who}.','owner')
def edit_cast(p,rows):
    """Change how a character looks. Ids stay, so scenes keep working."""
    new=cast.clean(rows)
    if [c['id'] for c in new]!=[c['id'] for c in p['cast']] or [c['species'] for c in new]!=[c['species'] for c in p['cast']]:raise Bad('Characters cannot be swapped here. Change their look, size or name.')
    if new!=p['cast']:p['cast']=new;p['free']=[];hold(p,'cast','audition','board');unseal(p,'a character changed.');log(p,'You','Changed a character.','owner')
def restore(p,n):
    """Bring an earlier cut's scenes back as the current version. The later cut stays available."""
    if not any(c['n']==n for c in p.get('cuts') or []):raise Bad('Unknown cut.')
    f=read(store.folder(p['id'])/'cuts'/str(n)/'storyboard.json');old={s['id']:s for s in p['board']['shots']};p['board'],p['cast'],p['voices']=f['board'],f['cast'],f['voices'];p['focus']=[s['id'] for s in p['board']['shots'] if old.get(s['id'])!=s];p['free']=[];p['proposal']=None;p.setdefault('revisions',[]).append(dict(at=time.time(),text=f'Return to cut {n}',summary=f'Scenes from cut {n} restored.',by='owner',scenes=[],reused=0,before=p['cuts'][-1]['n']));hold(p,'script','cast','audition','board');unseal(p,f'cut {n} was restored.');log(p,'You',f'Restored the scenes of cut {n}.','owner')
def fresh(p):
    """Is the newest cut made from what is on screen now?"""
    return bool(p.get('cuts')) and p['cuts'][-1]['basis']==revise.basis(p)
