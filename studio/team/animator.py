"""Animator. The one place that starts the skill's engine. Preview, final frames, stills and stage checks use the same saved scene."""
import random
from .core import *
from . import scene,skill
AGENT='Animator'
FINAL=dict(ss=1.5,crf=15);DRAFT=dict(ss=1.25,crf=20)
QUIET=900   # seconds without any progress before the engine counts as stuck; a slow PC may take as long as it needs
def quality(q):
    """Without a graphics chip every extra pixel costs a lot of time, so frames are drawn at their real size."""
    return dict(q,ss=1) if skill.gpu()=='software' else q
@contextlib.contextmanager
def heavy(ctx):
    """One engine at a time on this computer, across every window and process."""
    DATA.mkdir(parents=True,exist_ok=True)
    with open(DATA/'render.lock','a') as f:
        while True:
            if host.lock(f):break
            ctx.note('Waiting for another render to finish');time.sleep(.5)
        try:yield
        finally:host.unlock(f)
def engine(ctx,job,on=None):
    """Run the skill's renderer once. Any failure is reported as it is. There is no second renderer to fall back to."""
    skill.need();f=ctx.folder/'jobs'/f'{secrets.token_hex(6)}.json';atomic(f,dict(job,chrome=str(skill.CHROME),ffmpeg=host.tool('ffmpeg'),gpu=skill.gpu()));rows=[]
    def line(x):
        try:d=json.loads(x)
        except Exception:return
        rows.append(d)
        if on:on(d)
    try:
        with heavy(ctx):code,_,err=ctx.process([skill.node(),ENGINE/'render.mjs',f],line=line,timeout=None,idle=QUIET)
    finally:host.drop(f)
    bad=next((r['message'] for r in rows if r['event']=='error'),None)
    if code or bad or not any(r['event']=='done' for r in rows):raise Blocked('The animation engine stopped: '+(bad or err.strip()[-300:] or f'exit {code}'),'Press Retry. Finished shots are kept and will be reused.')
    return rows
def key(e,cast,frames,size,q):
    """Everything that can change a pixel, and nothing about where the shot sits in the film."""
    who={c['who'] for c in e['cast']};x={k:v for k,v in e.items() if k not in('start','end','id')};return keyof(['shot1',skill.stamp(),x,{k:v for k,v in cast.items() if k in who},frames,size,quality(q),FPS]+(['software'] if skill.gpu()=='software' else []))[:32]
def good(d,k,frames):
    f,m=d/(k+'.mp4'),d/(k+'.json')
    try:r=read(m);return f.exists() and r['frames']==frames and r['hash']==digest(f)
    except Exception:return False
def render(p,ctx,tl,size,q,which=None):
    """Render the shots that changed, reuse the ones that did not."""
    sc=scene.engine_scene(p,tl,size);d=ctx.folder/'shots';d.mkdir(exist_ok=True);which=list(range(len(sc['shots']))) if which is None else which
    keys={i:key(sc['shots'][i],sc['cast'],tl['shots'][i]['frames'],size,q) for i in which};todo=[i for i in which if not good(d,keys[i],tl['shots'][i]['frames'])]
    total=sum(tl['shots'][i]['frames'] for i in todo);state=dict(done=0,at=0)
    if todo:
        ctx.note(f'Starting the engine for {len(todo)} scene{"s" if len(todo)>1 else ""}',0,True)
        def on(r):
            if r['event']=='frame':state['at']=r['frame'];ctx.note(f'Animating scene {r["shot"]+1} · {state["done"]+r["frame"]} of {total} frames',(state['done']+r['frame'])/total)
            if r['event']=='shot':
                i=r['index'];f=d/(keys[i]+'.mp4');n=int(json.loads(run('ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','json',f))['streams'][0]['nb_frames'])
                if n!=tl['shots'][i]['frames']:raise Blocked(f'Scene {i+1} rendered {n} of {tl["shots"][i]["frames"]} frames.','Press Retry.')
                atomic(d/(keys[i]+'.json'),dict(frames=n,hash=digest(f),shot=tl['shots'][i]['id'],size=size));state['done']+=tl['shots'][i]['frames'];state['at']=0
        # a shot that appears twice only needs rendering once
        first={};[first.setdefault(keys[i],i) for i in todo]
        engine(ctx,dict(mode='shots',scene=sc,size=size,fps=FPS,**quality(q),shots=[dict(index=i,file=str(d/(k+'.mp4'))) for k,i in first.items()]),on)
    return dict(files=[d/(keys[i]+'.mp4') for i in which],keys=[keys[i] for i in which],made=[tl['shots'][i]['id'] for i in todo],reused=[tl['shots'][i]['id'] for i in which if i not in todo],scene=sc)
def stills(p,ctx,tl,rows,size,ss=1.25):
    """rows: [(time, file, cover or None)]"""
    engine(ctx,dict(mode='stills',scene=scene.engine_scene(p,tl,size),size=size,ss=ss,stills=[dict(t=t,file=str(f),cover=c) for t,f,c in rows]))
def report(p,ctx,sc,samples):
    return {r['index']:r['samples'] for r in engine(ctx,dict(mode='report',scene=sc,size=[270,480] if sc['size'][1]>sc['size'][0] else [480,int(480*sc['size'][1]/sc['size'][0])],ss=1,samples=samples))if r['event']=='report' for r in r['shots']}
def sheet(ctx,rows):
    """rows: [(name, look, file)]: reusable model sheet per character."""
    engine(ctx,dict(mode='sheet',sheets=[{'name':n,'def':d,'file':str(f)} for n,d,f in rows]))
