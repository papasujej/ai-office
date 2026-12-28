"""Editor & Captioner. Joins shots, lays the mix, burns captions and checks the files that will be reviewed."""
from .core import *
from . import animator,scene
AGENT='Editor & Captioner'
SAFE=dict(bottom=.80,right=.88,left=.12)
def sub(tl,which):
    """The same shots as a short film of their own, for the motion preview."""
    shots=copy.deepcopy([tl['shots'][i] for i in which]);t=0
    for s in shots:s['start']=round(t/FPS,4);t+=s['frames']
    return dict(tl,all=tl.get('all') or tl['shots'],shots=shots,frames=t,duration=round(t/FPS,4))
def probe(f):
    d=json.loads(run('ffprobe','-v','error','-show_streams','-show_format','-of','json',f));v=next(s for s in d['streams'] if s['codec_type']=='video');a=next((s for s in d['streams'] if s['codec_type']=='audio'),None)
    n,m=map(int,v['r_frame_rate'].split('/'));return dict(width=v['width'],height=v['height'],fps=n/m,frames=int(v['nb_frames']),video=v['codec_name'],pixels=v['pix_fmt'],seconds=round(float(d['format']['duration']),3),audio=a and a['codec_name'],rate=a and int(a['sample_rate']),channels=a and a['channels'],audio_seconds=a and round(float(a['duration']),3),bytes=int(d['format']['size']))
def expect(f,size,tl):
    r=probe(f)
    if [r['width'],r['height']]!=size or r['fps']!=FPS or r['frames']!=tl['frames'] or r['audio']!='aac' or abs(r['audio_seconds']-tl['duration'])>.08:raise Blocked(f'{Path(f).name} did not pass its file check ({r["width"]}×{r["height"]}, {r["frames"]} of {tl["frames"]} frames, audio {r["audio_seconds"]} s).','Press Retry.')
    return r
def joined(files):
    """FFmpeg's list of files to join. Forward slashes work on both systems, and an apostrophe leaves the quotes for a moment."""
    return ''.join("file '"+Path(f).as_posix().replace("'","'\\''")+"'\n" for f in files)
def assemble(p,ctx,tl,files,out,size):
    """files are finished shots in order. Returns facts measured from the encoded result."""
    out.mkdir(parents=True,exist_ok=True);ctx.note('Mixing speech, effects and music',.1,True);sc=scene.engine_scene(p,tl,size);loud=mix(p,ctx,tl,sc,out/'mix.wav')
    ctx.note('Joining scenes',.4,True);lst=out/'list.txt';lst.write_text(joined(files),encoding='utf-8',newline='\n')
    run('ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',lst,'-i',out/'mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',out/'clean.mp4');host.drop(lst)
    clean=expect(out/'clean.mp4',size,tl);n=tl['frames']
    if sc['cues']:
        animator.engine(ctx,dict(mode='captions',scene=sc,size=size,fps=FPS,input=str(out/'clean.mp4'),output=str(out/'captioned.mp4')),lambda r:ctx.note('Burning in captions',.5+.45*r['frame']/n) if r['event']=='frame' else None)
    else:shutil_copy(out/'clean.mp4',out/'captioned.mp4')
    cap=expect(out/'captioned.mp4',size,tl);atomic(out/'subtitles.srt',scene.srt(tl));atomic(out/'scene.json',sc);host.drop(out/'mix.wav');return dict(clean=clean,captioned=cap,loudness=loud)
def shutil_copy(a,b):
    import shutil;shutil.copyfile(a,b)
def soundman():
    """The sound designer's module: team/sounds.py once it has the new interface, otherwise the one in the sound folder."""
    import importlib.util,inspect,sys
    if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
    for f in(ROOT/'team/sounds.py',SOUND/'sounds.py'):
        if not f.exists() or not re.search(r'^def mix\(scene,lines,out',f.read_text(encoding='utf-8'),re.M):continue
        q=importlib.util.spec_from_file_location('studio_sounds',f);m=importlib.util.module_from_spec(q);q.loader.exec_module(m);return m
    raise Blocked('The sound part of the studio is missing.',f'Put sounds.py at {SOUND}, then press Retry.')
def mix(p,ctx,tl,sc,out):
    """Speech, effects and music in one file. Returns the loudness and the credits that the recordings ask for."""
    lines=[dict(path=str(ctx.folder/'takes'/(r['key']+'.wav')),start=round(s['start']+r['start'],4),soft='take' in r,**({'speaker':True} if r.get('speaker') else {})) for s in tl['shots'] for r in s['rows']]
    r=soundman().mix(sc,lines,out,mood=tl['mood'],seed=p['id'],gain=tl['effects']);r.pop('log',None);return r
def frames(f,times,out,width=300,label=True):
    """Contact sheet cut from the encoded file itself, for the reviewer and the timeline."""
    out.mkdir(parents=True,exist_ok=True);rows=[]
    for i,t in enumerate(times):
        g=out/f'f{i:02d}.jpg';run('ffmpeg','-v','error','-y','-ss',f'{t:.3f}','-i',f,'-frames:v','1','-vf',f'scale={width}:-2','-q:v','3',g);rows.append(g)
    return rows
def tile(files,out,cols=6):
    n=len(files);cols=min(cols,n);r=(n+cols-1)//cols
    args=sum((['-i',str(f)] for f in files),[]);g=''.join(f'[{i}:v]setsar=1[v{i}];' for i in range(n))+''.join(f'[v{i}]' for i in range(n))+f'concat=n={n}:v=1:a=0,tile={cols}x{r}:padding=6:color=0x17101c'
    run('ffmpeg','-v','error','-y',*args,'-filter_complex',g,'-frames:v','1','-q:v','3',out);return out
