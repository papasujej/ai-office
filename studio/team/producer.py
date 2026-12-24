"""Executive Producer. Owns the episode record, the approvals and the one-at-a-time work queue. Every other agent is called from here."""
import collections,shutil,textwrap,traceback
from .core import *
from . import animator,brain,cast,delivery,editor,host,ideas,intake,packaging,review,revise,scene,skill,staging,storyboard,storyteller,voice,writer
from . import stagecraft as sc
AGENT='Executive Producer'
AUTO='Automatic mode'   # the name on every decision that no person made

# ---------------------------------------------------------------- stages
class Stage:
    """One agent's turn: what it reads, what it saves. Skipped when nothing it reads has changed, so a retry never repeats finished work."""
    def __init__(self,name,agent,inputs,run,out,after=False):self.name=name;self.agent=agent;self.inputs=inputs;self.run=run;self.out=out;self.after=after
    def key(self,p):return keyof(self.inputs(p))[:20]
    def done(self,p):
        s=(p.get('stages') or {}).get(self.name);return bool(s and s['status']=='done' and s['input']==self.key(p) and all(p.get(k) is not None for k in self.out))
def idea(p,ctx):
    """The best writer that is ready finds the story. Without a thinking model the built-in writer does it, so nobody has to wait for one."""
    if storyteller.active(dict(p,idea={})):
        out,note=storyteller.concept(p,ctx);return dict(out,writer=dict(by='builtin',model='')),note
    st=brain.status();intake.notes(p,ctx);out,note=ideas.run(dict(p,brief=dict(p['brief'],topic=another(p))),ctx);return dict(out,writer=dict(by=st.get('writer') or 'claude',model=st.get('model') or '')),note
def another(p):
    """The topic. For one film of several about the same thing, also what the others already tell, so each gets its own story."""
    t=p['brief'].get('topic') or '';s=p['brief'].get('series')
    if not s or not t:return t
    told=[f'“{q["title"]}”: {q["idea"]["premise"]}' for q in store.all() if q['id']!=p['id'] and (q['brief'].get('series') or {}).get('id')==s['id'] and q.get('idea')]
    return t+f'\n(This is film {s["n"]} of {s["of"]} on this topic. Every film needs its own story, characters and ending.'+(' Already told: '+' '.join(told) if told else '')+')'
def script(p,ctx):return storyteller.script(p,ctx) if storyteller.active(p) else writer.run(p,ctx)
def board(p,ctx):return storyteller.board(p,ctx) if storyteller.active(p) else storyboard.run(p,ctx)
def audition(p,ctx):
    """Pick a voice for the narrator and every speaking character. A voice the owner chose is never replaced."""
    had=p.get('voices') or {};say={};here=voice.available()
    for l in storyboard.lines(p):say.setdefault(l['who'],[]).append(l['text'])
    out={};rows=dict(p.get('auditions') or {});kept=0
    for who,ls in say.items():
        c=next((c for c in p['cast'] if c['id']==who),None);src=c and next((x for x in cast.shelf() if x.get('key')==c.get('from')),None)
        if had.get(who,{}).get('by')=='owner' or who in had and who in rows and had[who]['name'] in here:out[who]=had[who];kept+=1;continue
        if src and (src.get('chosen') or {}).get('name') in here:out[who]=dict(voice.check(src['chosen']),by='library');kept+=1;continue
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
    if out.exists():host.clear(out)   # a leftover of an interrupted attempt at this same number, never a finished cut
    m=editor.assemble(p,ctx,tl,r['files'],out,size);ctx.note('Drawing the cover',.97,True);cover(p,ctx,tl,out)
    atomic(out/'storyboard.json',dict(title=p['title'],format=p['brief']['format'],board=p['board'],cast=p['cast'],voices=p.get('voices'),packaging=p['packaging'],idea=p['idea']))
    d=p.get('render') or {};cut=dict(n=n,at=time.time(),basis=revise.basis(p),engine=skill.stamp(),skill=skill.version(),seconds=tl['duration'],facts=dict(clean=m['clean'],captioned=m['captioned']),loudness=m['loudness'],files={k:digest(out/k) for k in delivery.FILES},made=d.get('made') or [],reused=d.get('reused') or [],note=story(p,n),shots=[dict(id=s['id'],n=s['n'],start=s['start'],length=s['length'],key=k,thumb=(p.get('thumbs') or {}).get(s['id'])) for s,k in zip(tl['shots'],r['keys'])])
    return dict(cuts=(p.get('cuts') or [])+[cut]),f'Cut {n}: {tl["duration"]:.1f} seconds, {m["loudness"]["lufs"]:.1f} LUFS, captions in place.'
def inspect(p,ctx):
    cut=p['cuts'][-1];tl=scene.timeline(p,ctx.folder);r=review.inspect(p,ctx,tl,cut,ctx.folder/'cuts'/str(cut['n']));cuts=copy.deepcopy(p['cuts']);cuts[-1]['review']=r
    n=sum(x['level']=='fix' for x in r['issues']);return dict(cuts=cuts),f'{n} to fix, {sum(x["level"]=="judge" for x in r["issues"])} for you to judge, {sum(x["level"]=="watch" for x in r["issues"])} to watch.' if r['issues'] else 'No problems found.'
film=lambda p:[revise.basis(p),skill.stamp()]
STAGES={s.name:s for s in[
 Stage('idea','Idea Producer',lambda p:{k:v for k,v in ideas.inputs(p).items() if k!='auto'},idea,['idea'],after=True),   # who approves is not part of the story, and notes on a reference are added while it runs
 Stage('research','Researcher',ideas.research_inputs,ideas.research,['research']),
 Stage('packaging',packaging.AGENT,packaging.inputs,packaging.run,['packaging']),
 Stage('script',writer.AGENT,writer.inputs,script,['script']),
 Stage('cast',cast.AGENT,cast.inputs,cast.run,['cast']),
 Stage('audition',voice.AGENT,lambda p:[p['script'],[c['id'] for c in p['cast']]],audition,['voices']),
 Stage('board',storyboard.AGENT,storyboard.inputs,board,['board']),
 Stage('voice',voice.AGENT,voice.inputs,voice.run,['takes']),
 Stage('staging',staging.AGENT,lambda p:staging.inputs(p)+[skill.stamp()],lambda p,ctx:stage_check(p,ctx),['thumbs'],after=True),
 Stage('preview',animator.AGENT,film,preview,['preview']),
 Stage('animate',animator.AGENT,film,animate,['render']),
 Stage('edit',editor.AGENT,film,edit,['cuts']),
 Stage('review',review.AGENT,lambda p:[p['cuts'][-1]['n'],p['cuts'][-1]['files']],inspect,['cuts']),
 Stage('deliver',delivery.AGENT,delivery.inputs,delivery.run,['exports'])]}
WEIGHT=dict(idea=4,research=2,packaging=2,script=2,cast=3,audition=3,board=5,voice=8,staging=9,preview=10,animate=36,edit=8,review=7,deliver=1)   # rough share of the time, for one progress bar
LINES=dict(concept=['idea','research','packaging'],film=['script','cast','audition','board','voice','staging','preview','animate','edit','review'],deliver=['deliver'])
def stage_check(p,ctx):
    """New storyboards are corrected freely. After the owner has edited, only scenes the writing model just changed may be corrected; the rest is only reported."""
    free=p.get('free')
    if free is None:return staging.run(p,ctx)
    b,notes,ch=staging.check(p,ctx,set(free) or {'none'}) if free else (p['board'],[],[]);rest=[s['id'] for s in p['board']['shots'] if s['id'] not in free];_,more,_=staging.check(dict(p,board=b),ctx,set(rest),fix=False) if rest else (0,[],0);seen=set();notes=[x for x in notes+more if not((x['n'],x['text']) in seen or seen.add((x['n'],x['text'])))];return dict(board=b,staging=notes,thumbs=staging.thumbs(dict(p,board=b),ctx)),f'{len(ch)} corrected, {sum(x["level"]=="warn" for x in notes)} to watch.'

# ---------------------------------------------------------------- the queue
class Office:
    """One worker, one job at a time, in order. A job that stops leaves everything it finished in place."""
    def __init__(self):self.q=collections.deque();self.cv=threading.Condition();self.now=None;self.thread=None;self.last=0
    def start(self):self.recover();self.thread=threading.Thread(target=self.loop,daemon=True,name='worker');self.thread.start()
    def recover(self):
        """The computer slept, the app quit or power was lost. Automatic films carry on by themselves, in the order they were queued. For the others: say so, and wait for the owner to press Resume."""
        rows=[p for p in store.all() if self.busy(p)];rows.sort(key=lambda p:(p['job']['status']!='working',p['job'].get('at') or 0))
        for p in rows:
            with store.edit(p['id']) as q:
                j=q['job'];was=j['status']
                for s in (q.get('stages') or {}).values():
                    if s['status']=='working':s['status']='stopped'
                if auto(q) and j['kind'] in LINES and (was=='queued' or self.again(q)):
                    j.update(status='queued',note='Waiting for its turn',part=None);self.q.append((q['id'],j['id']))
                    if was=='working':log(q,AUTO,'Work was interrupted. Finished work is kept, and the film carries on by itself.','warn')
                    continue
                three=auto(q) and j['kind'] in LINES;j.update(status='interrupted',error='This film was interrupted three times at the same point, so it waits for you.' if three else 'The studio closed while this was running.',fix='Press Resume to try again. Finished work is kept.' if three else 'Press Resume. Finished work is kept.',part=None);log(q,AGENT,'Work was interrupted. Everything finished so far is safe.','warn')
    def again(self,p):
        """May an automatic film start again by itself? At most twice in a row without getting any further."""
        j=p['job'];d=store.folder(p['id']);at=[sorted(n for n,s in (p.get('stages') or {}).items() if s['status']=='done'),[len(p.get(k) or []) for k in('cuts','exports')],[len(list((d/k).glob('*.json'))) for k in('takes','shots')],j['kind']]
        n=(j.get('woken') or 0)+1 if j.get('mark')==at else 1;j.update(mark=at,woken=n);return n<=2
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
        try:
            kind=p['job']['kind'];args=p['job']['args']
            if kind=='note':self.propose(pid,ctx,args['text'],args.get('scenes'))
            elif kind=='voices':self.voices(pid,ctx,args)
            else:
                while kind:
                    if kind=='film' and not self.agreed(pid):break
                    for n in LINES[kind]:self.stage(pid,ctx,STAGES[n])
                    if kind=='film':self.polish(pid,ctx)
                    kind=self.onward(pid,ctx,kind)
            with store.edit(pid) as p:self.finish(p,jid)
        except Cancelled:
            with store.edit(pid) as p:self.halt(p,'cancelled','Stopped by you.','Press Resume to carry on from here.')
        except Eyes as e:
            with store.edit(pid) as p:self.halt(p,'eyes',str(e),e.fix)
        except Blocked as e:
            with store.edit(pid) as p:
                if self.shaky(p,str(e)):return
                self.halt(p,'blocked',('This film needs your eyes. ' if auto(p) and 'motion preview did not pass' in str(e) else '')+str(e),e.fix)
        except Bad as e:
            with store.edit(pid) as p:self.halt(p,'blocked',str(e),'')
        except Exception as e:
            traceback.print_exc()
            with store.edit(pid) as p:
                if self.shaky(p,f'{type(e).__name__}: {e}',True):return
                self.halt(p,'blocked',f'Unexpected problem: {type(e).__name__}: {e}','Press Retry. If it happens again, restart AI Office and press Retry once more.')
    def shaky(self,p,why,odd=False):
        """A tool that died during heavy work, for example because the computer slept. An automatic film tries that step again before it bothers anyone."""
        j=p['job']
        if not auto(p) or j.get('stage') not in LINES['film'][4:]+LINES['deliver'] or not(odd or re.match(r'The animation engine stopped|\S+ took too long|\S+ failed:',why)) or not self.again(p):return False
        s=(p.get('stages') or {}).get(j['stage'])
        if s:s['status']='stopped'
        j.update(status='queued',note='Trying again',part=None);log(p,AUTO,f'{why[:240]} Trying again by itself.','warn')
        with self.cv:self.q.appendleft((p['id'],j['id']));self.cv.notify()
        return True
    def agreed(self,pid):
        """The first gate. Automatic mode approves the concept itself. Otherwise nothing is produced until the owner has."""
        with store.edit(pid) as p:
            if auto(p) and shutil.disk_usage(DATA).free<2_000_000_000:raise Blocked(f'There is less than 2 GB of free space on {host.HERE}, so this film was not started.','Free some disk space, then press Retry.')
            if not concept_ok(p) and auto(p):approve_concept(p,concept_key(p),'auto')
            return concept_ok(p)
    def onward(self,pid,ctx,kind):
        """What an automatic film does next without being asked. The second gate is here: only a cut whose review left nothing to fix is approved."""
        ctx.check()
        with store.edit(pid) as p:
            if not auto(p) or kind not in('concept','film'):return self.finish(p,p['job']['id'])   # closed in the same moment, so switching to automatic now starts a new job
            if kind=='concept':to='film'
            else:
                to='deliver';cut=p['cuts'][-1];p['job'].update(note='Checking the finished files',part=None)
                if (p['approval'].get('final') or {}).get('token')!=delivery.token(cut,p):approve_cut(p,cut['n'],delivery.token(cut,p),None,by='auto')
            p['job'].update(kind=to,args={},force=False);return to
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
            p.update(out)
            if s.name=='idea' and 'packaging' in out:   # the built-in writer delivers the whole concept at once
                hold(p,'research','packaging');p['stages']['research']['note']=(p.get('research') or {}).get('note','');p['stages']['packaging']['note']='Written together with the story.'
            p['stages'][s.name].update(status='done',seconds=round(time.time()-t,1),note=note,input=s.key(p) if s.after else k);log(p,s.agent,note,'done',stage=s.name,seconds=round(time.time()-t,1))
    def polish(self,pid,ctx):
        """One automatic round for clear mistakes in a first draft. After that, changes are the owner's call."""
        p=store.load(pid);cut=p['cuts'][-1];fix=[x for x in cut['review']['issues'] if x['level']=='fix' and x.get('change')]
        if not fix or p.get('polished') or any(c.get('review') for c in p['cuts'][:-1]) or not brain.ready():return
        with store.edit(pid) as p:p['polished']=True;p['job'].update(stage='review',note='Correcting what the review found',part=0);log(p,review.AGENT,f'{len(fix)} clear mistakes found. Correcting them now.','start',stage='review')
        try:d=revise.propose(p,ctx,' '.join(f'In scene {x["n"]}: {x["change"]}' for x in fix[:5])[:1500])
        except Blocked as e:
            if not auto(p):raise
            ctx.log(review.AGENT,f'The automatic correction could not be written. {e}','warn');return   # the gate then says what is left to fix
        if d['empty'] or d['concept'] or len([r for r in d['rows'] if r['status']!='sound'])>8:
            ctx.log(review.AGENT,'The correction would have changed too much, so it is left for you to judge.','warn');return
        with store.edit(pid) as p:adopt(p,d,'review')
        for n in LINES['film'][4:]:self.stage(pid,ctx,STAGES[n])
    def propose(self,pid,ctx,text,scenes=None):
        with store.edit(pid) as p:p['job'].update(stage='review');log(p,revise.AGENT,f'Trying better camera positions for {len(scenes)} scenes.' if scenes else f'Reading your note: “{text[:160]}”','start')
        d=reframe(store.load(pid),ctx,text,scenes) if scenes else revise.propose(store.load(pid),ctx,text)
        with store.edit(pid) as p:p['proposal']=d;log(p,revise.AGENT,d['summary'] if not d['empty'] else 'That note would not change the film.','done')
    def voices(self,pid,ctx,a):
        p=store.load(pid);who=a['who'];names=a.get('names') or voice.KINDS['narrator'][:3];text=next((l['text'] for s in p['board']['shots'] for l in s['lines'] if l['who']==who),None) if p.get('board') else next((l['text'] for l in storyboard.lines(p) if l['who']==who),None)
        rows=voice.audition(p,ctx,who,text or 'This is how I would tell the story.',names,(p.get('voices') or {}).get(who))
        with store.edit(pid) as p:
            q=p.setdefault('auditions',{});old=[r for r in q.get(who,[]) if r['voice']['name'] not in names];q[who]=rows+old;log(p,voice.AGENT,f'{len(rows)} more voices read a line for {who}.')
class Eyes(Blocked):
    """An automatic film that a person has to look at. Its cut is finished and every normal tool is available."""
office=Office()
def auto(p):return bool(p['brief'].get('auto'))
def by_hand(p):
    """Whoever changes a film by hand decides about it from then on."""
    if (p.get('job') or {}).get('status')=='eyes':p['job'].update(status='done',error=None,fix=None)
    if auto(p):p['brief']['auto']=False;log(p,AUTO,'Switched off for this film, because it was changed by hand. It waits for your approval from here.','warn')
def set_auto(p,on):
    """Switch between automatic and manual at any time. Returns the work to start, if there is any."""
    if type(on) is not bool:raise Bad('Choose automatic or manual.')
    if on and p.get('proposal') and not p['proposal']['empty']:raise Bad('Apply or discard the open change first.')
    if on and office.busy(p) and p['job']['kind'] not in LINES:raise Bad('Wait for the current work to finish first.')
    if on!=auto(p):p['brief']['auto']=on;log(p,'You','Switched to automatic. The rest happens without you.' if on else 'Switched to manual. The next approval waits for you.','owner')
    if not on or office.busy(p):return None
    if not p.get('idea') or not p.get('packaging'):return 'concept'
    a=p['approval'].get('final')
    if not a or not fresh(p) or not concept_ok(p):return 'film'
    return None if any(e['token']==a['token'] for e in p.get('exports') or []) else 'deliver'
def progress(p):
    """How far the whole film is, from 0 to 1."""
    j=p.get('job') or {};st=j.get('stage')
    if p.get('exports') and p['approval'].get('final'):return 1
    if st not in WEIGHT:return 0
    k=list(WEIGHT);return round((sum(WEIGHT[x] for x in k[:k.index(st)])+WEIGHT[st]*(j.get('part') or 0))/sum(WEIGHT.values()),3)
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
    if by!='review':by_hand(p)
    old={s['id']:s for s in p['board']['shots']};changed=[s['id'] for s in d['board']['shots'] if old.get(s['id'])!=s];p['board']=d['board'];p['voices']=d['voices'];c=d.get('concept') or {}
    if c:
        o=p['packaging']['options'][p['packaging']['pick']]
        for k,v in c.items():
            if k=='title':o['title']=v;p['title']=v
            elif k in('hook_line','cover_text'):o[k]=v
            elif k=='promise':p['packaging']['promise']=v
            else:p['idea'][k]=v
    p.setdefault('revisions',[]).append(dict(at=time.time(),text=d['text'],summary=d['summary'],by=by,scenes=[r['n'] for r in d['rows'] if r['status'] in('changed','added','carried')],reused=d['reused'],before=(p.get('cuts') or [{}])[-1].get('n')));p['free']=p.get('free') if by=='review' else changed if d['by'] in('claude','local') else [];p['focus']=changed;p['proposal']=None;hold(p,'script','cast','audition','board');unseal(p,'the film changed.');log(p,revise.AGENT,d['summary'],'done')
def need_free(p):
    if office.busy(p):raise Bad('Wait for the current work to finish, or stop it first.')
LENGTHS=(15,90)
def create(topic='',script='',keep=True,length=50,format='9:16',cast_keys=(),wish='',link='',files=(),kind='auto',auto=False,series=None):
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
    if type(auto) is not bool:raise Bad('Choose automatic or manual.')
    pid=secrets.token_hex(8);d=store.folder(pid);b=dict(topic=topic,script=script,keep=bool(keep) if script else False,length=int(length),format=format,cast=use,kind=kind,auto=auto,**({'series':series} if series else {}))
    for f in list(files)[:3]:
        f=Path(f);k=intake.kind(f.name)
        if k=='script':b['script']=intake.script(f);b['keep']=bool(keep)
        elif k=='reference':b['reference']=dict(intake.strip(f,d/'intake'),wish=str(wish or '')[:400])
        else:raise Bad('Use a text, Word, subtitle, picture or video file.')
    if link:
        if not re.match(r'https?://[^\s]{4,500}$',str(link)):raise Bad('That link does not look right.')
        b.setdefault('reference',{}).update(link=str(link),wish=str(wish or '')[:400]);b['reference'].setdefault('notes','' if b['reference'].get('sheet') else (str(wish or '')[:400] or 'The owner linked a reference. It was not opened or downloaded.'))
    p=dict(schema=SCHEMA,id=pid,title=(slug(topic.split('\n')[0],60) if topic else 'New film')+(f' {series["n"]}' if series else ''),rev=0,created=time.time(),brief=b,stages={},approval={},cuts=[],revisions=[],events=[]);log(p,AGENT,'New film opened.'+(' It will be made automatically.' if auto else '')+(' Your script will be kept word for word.' if b['keep'] else ''));store.save(p)
    return pid
MANY=10
def create_many(count=1,**kw):
    """One film, or several different ones about the same topic or none. Each is a project of its own."""
    if type(count) is not int or not 1<=count<=MANY:raise Bad(f'Choose from 1 to {MANY} films.')
    if count>1 and (str(kw.get('script') or '').strip() or any(intake.kind(Path(f).name)=='script' for f in kw.get('files') or ())):raise Bad('A script makes one film. For several films, leave the script out.')
    g=secrets.token_hex(4);return [create(**kw,series=dict(id=g,n=i+1,of=count) if count>1 else None) for i in range(count)]
def write_concept(p,f):
    """The owner writes or edits the concept. Works with or without a thinking model."""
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
    was=concept_key(p);p['idea'],p['packaging'],p['title']=i,k,title;p.setdefault('research',dict(needed=False,claims=[],note='Written by you. No facts were checked.'));p['writer']=dict(by='you',model='') if new else dict(p.get('writer') or {},edited=True);by_hand(p);hold(p,'idea','research','packaging')
    if concept_key(p)!=was and (p.get('approval') or {}).get('concept'):p['approval']['concept']=None;log(p,AGENT,'The concept changed, so it needs your approval again.','warn')
    if p.get('cuts'):unseal(p,'the title or concept changed.')
    log(p,'You','Edited the concept.','owner')
def approve_concept(p,key,by='owner'):
    if not p.get('idea') or not p.get('packaging'):raise Bad('There is no concept to approve yet.')
    if key!=concept_key(p):raise Bad('The concept changed since you opened it. Read it again, then approve.')
    p['approval']['concept']=dict(key=key,at=time.time(),by=by);o=p['packaging']['options'][p['packaging']['pick']];p['title']=o['title'];log(p,*((AUTO,f'The concept “{o["title"]}” goes into production. No person approved it.','auto') if by=='auto' else ('You',f'Approved the concept “{o["title"]}”.','owner')))
def approve_cut(p,n,token,watched,notes=None,by='owner'):
    """Bind an approval to one cut's exact files. A person must have watched it. Automatic mode must have a review that left nothing to fix."""
    if not concept_ok(p):raise Bad('The concept changed. Approve it again before the final cut.')
    if not p.get('cuts') or p['cuts'][-1]['n']!=n:raise Bad('A newer cut exists. Watch that one before you approve.')
    cut=p['cuts'][-1]
    if cut['basis']!=revise.basis(p):raise Bad('There are changes that are not in this cut yet. Press Update cut first.')
    if not cut.get('review'):raise Bad('The review of this cut has not finished.')
    if token!=delivery.token(cut,p):raise Bad('This page shows an older version. Reload, watch the cut, then approve.')
    if by=='auto':
        if not auto(p):raise Bad('This film is not automatic.')
        bad=[(f'Scene {x["n"]}: ' if x.get('n') and not x['text'].startswith('Scene') else '')+x['text'] for x in cut['review']['issues'] if x['level']=='fix']
        if bad:raise Eyes(f'This film needs your eyes. The review of cut {n} found {len(bad)} thing{"s" if len(bad)>1 else ""} to fix. '+' '.join(bad[:3])+(f' And {len(bad)-3} more.' if len(bad)>3 else ''),'Nothing was exported. Watch the cut, then ask for a change, or approve it yourself if it looks right to you.')
    elif watched is not True:raise Bad('Play the cut before you approve it.')
    delivery.verify(p,cut);p['approval']['final']=dict(cut=n,token=token,at=time.time(),by=by);log(p,*((AUTO,f'Cut {n} passed the measured checks and is exported. No person has watched it.','auto') if by=='auto' else ('You',f'Approved cut {n} for export.','owner')))
def seen(p,n,token):
    """Somebody played this cut from start to end."""
    c=next((c for c in p.get('cuts') or [] if c['n']==n),None)
    if not c or delivery.token(c,p)!=token:raise Bad('A newer cut exists.')
    c.setdefault('seen',time.time())
def edit_board(p,raw):
    """Save scenes edited by hand. Every scene is checked against what the skill supports."""
    b,bad=sc.board(raw,p['cast'])
    if bad:raise Bad(' '.join(bad[:4]))
    was=p.get('board') or dict(shots=[]);c=raw.get('cover') or was.get('cover') or {};ids=[s['id'] for s in b['shots']];b['cover']=dict(shot=c.get('shot') if c.get('shot') in ids else ids[-1],**({'at':sc.num(c['at'],0,20,0,'Cover time',bad)} if c.get('at') is not None else {}),**({'place':c['place']} if c.get('place') in('top','bottom') else {}))
    if b==was:return False
    by_hand(p);old={s['id']:s for s in was['shots']};p['focus']=[s['id'] for s in b['shots'] if old.get(s['id'])!=s];p['free']=[];p['board']=b;p['proposal']=None;hold(p,'script','cast','audition','board');unseal(p,'scenes were edited.');log(p,'You',f'Edited {len(p["focus"]) or "the order of"} scene{"s" if len(p["focus"])!=1 else ""}.','owner');return True
def edit_voice(p,who,v):
    if who not in (p.get('voices') or {}):raise Bad('That speaker is not in this film.')
    n=dict(voice.check(v),by='owner')
    if {k:n[k] for k in('name','speed','pitch','fx')}!={k:p['voices'][who][k] for k in('name','speed','pitch','fx')}:by_hand(p);p['voices'][who]=n;p['free']=[];hold(p,'audition');unseal(p,'a voice changed.');log(p,'You',f'Chose {voice.VOICES[n["name"]].split(" ·")[0]} for {who}.','owner')
def edit_cast(p,rows):
    """Change how a character looks. Ids stay, so scenes keep working."""
    new=cast.clean(rows)
    if [c['id'] for c in new]!=[c['id'] for c in p['cast']] or [c['species'] for c in new]!=[c['species'] for c in p['cast']]:raise Bad('Characters cannot be swapped here. Change their look, size or name.')
    if new!=p['cast']:by_hand(p);p['cast']=new;p['free']=[];hold(p,'cast','audition','board');unseal(p,'a character changed.');log(p,'You','Changed a character.','owner')
def restore(p,n):
    """Bring an earlier cut's scenes back as the current version. The later cut stays available."""
    if not any(c['n']==n for c in p.get('cuts') or []):raise Bad('Unknown cut.')
    by_hand(p);f=read(store.folder(p['id'])/'cuts'/str(n)/'storyboard.json');old={s['id']:s for s in p['board']['shots']};p['board'],p['cast'],p['voices']=f['board'],f['cast'],f['voices'];p['focus']=[s['id'] for s in p['board']['shots'] if old.get(s['id'])!=s];p['free']=[];p['proposal']=None;p.setdefault('revisions',[]).append(dict(at=time.time(),text=f'Return to cut {n}',summary=f'Scenes from cut {n} restored.',by='owner',scenes=[],reused=0,before=p['cuts'][-1]['n']));hold(p,'script','cast','audition','board');unseal(p,f'cut {n} was restored.');log(p,'You',f'Restored the scenes of cut {n}.','owner')
def fresh(p):
    """Is the newest cut made from what is on screen now?"""
    return bool(p.get('cuts')) and p['cuts'][-1]['basis']==revise.basis(p)
