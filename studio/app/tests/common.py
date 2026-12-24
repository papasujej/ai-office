"""Shared by the tests. Every run gets its own temporary data folder, so no test can touch a real project, approval or export."""
import json,os,shutil,signal,socket,subprocess,sys,tempfile,time,urllib.error,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
from team import host   # reads no settings, so it may come before isolate()
host.utf8()
count=[0,0]
def isolate(name,**env):
    d=Path(tempfile.mkdtemp(prefix=f'ai-office-{name}-')).resolve();os.environ.update(AI_OFFICE_DATA=str(d),AI_OFFICE_FINISHED=str(d/'Finished videos'),HF_HUB_OFFLINE='1',**{'AI_OFFICE_STORIES':str(d/'no-library.py'),**env})
    os.chdir(ROOT);return d
def ok(name,cond,detail=''):
    count[0 if cond else 1]+=1;print(('PASS ' if cond else 'FAIL ')+name+(f' · {detail}' if detail!='' else ''),flush=True);return bool(cond)
def refused(name,fn,kind=Exception,word=''):
    try:fn()
    except kind as e:return ok(name,word.lower() in str(e).lower(),str(e)[:150])
    return ok(name,False,'it was accepted')
def done(d=None,keep=False):
    print(f'{count[0]} passed, {count[1]} failed',flush=True)
    keep=keep or os.environ.get('AI_OFFICE_TEST_KEEP')=='1'   # an automatic run wants to look at the film afterwards
    if d and not keep and not count[1]:host.clear(d)
    elif d:print('Test files kept in',d)
    sys.exit(1 if count[1] else 0)
def board():
    """The scenes of the short test story, checked and ready."""
    from team import board as bd,story
    b,bad=bd.check(story.convert(story.film('test_bell'),bd.vocabulary()));assert not bad,bad;return b
def film(approve=True):
    """The short test story up to its concept. The approval is a test approval in the isolated folder."""
    from team import producer as P
    from team.core import store
    pid=P.create(story='test_bell');work(pid,'concept')
    if approve:
        with store.edit(pid) as p:P.approve_concept(p,P.concept_key(p))
    return pid
def scenes(pid):
    """Write its scenes and voices without recording or rendering anything."""
    from team import producer as P,story
    from team.core import Ctx,store
    p=store.load(pid);ctx=Ctx(pid,dict(id='t'));ctx.note=lambda *a,**k:None;out,_=story.board(p,ctx)
    with store.edit(pid) as q:q.update(out)
    return store.load(pid)
def turn():
    """One heavy job at a time on this computer: the engine's own lock does this for the app, and AI_OFFICE_TURN names a folder that other work here waits for."""
    import atexit
    t=os.environ.get('AI_OFFICE_TURN')
    if not t:return
    while True:
        try:os.mkdir(t);break
        except FileExistsError:time.sleep(3)
    atexit.register(os.rmdir,t)
def work(pid,kind,**args):
    """Run one job to its end in this process, exactly as the worker thread would."""
    from team import producer as P
    from team.core import store
    P.office.add(pid,kind,**args);a,j=P.office.q.popleft();P.office.work(a,j);return store.load(pid)
def cmd(name,*args,**kw):
    """Run ffmpeg or ffprobe the way the studio finds them."""
    return subprocess.run([host.tool(name) or name,*map(str,args)],capture_output=True,**host.flags(),**kw)
def probe(f):
    d=json.loads(cmd('ffprobe','-v','error','-count_packets','-show_entries','stream=codec_type,codec_name,width,height,r_frame_rate,nb_read_packets,sample_rate,channels:format=duration','-of','json',f,check=True).stdout);v=next(s for s in d['streams'] if s['codec_type']=='video');a=next((s for s in d['streams'] if s['codec_type']=='audio'),None);return dict(width=v['width'],height=v['height'],fps=eval(v['r_frame_rate']),frames=int(v['nb_read_packets']),video=v['codec_name'],audio=a and a['codec_name'],rate=a and int(a['sample_rate']),channels=a and a['channels'],seconds=float(d['format']['duration']))
def port():
    with socket.socket() as s:s.bind(('127.0.0.1',0));return s.getsockname()[1]
class Server:
    """The real server in its own process, on a free port."""
    def __init__(self,**env):
        self.port=port();self.log=open(Path(os.environ['AI_OFFICE_DATA'])/'server.log','a',encoding='utf-8');own=dict(creationflags=host.NO_WINDOW|host.NEW_GROUP) if host.WIN else dict(start_new_session=True);self.p=subprocess.Popen([sys.executable,'-B','server.py',str(self.port)],cwd=ROOT,env={**os.environ,**env},stdout=self.log,stderr=self.log,**own)
        for _ in range(300):
            if self.p.poll() is not None:break
            try:self.get('/api/health');break
            except OSError:time.sleep(.1)
    def call(self,path,body=None,headers={},raw=False):
        r=urllib.request.Request(f'http://127.0.0.1:{self.port}{path}',data=None if body is None else body if isinstance(body,bytes) else json.dumps(body).encode(),headers={'Content-Type':'application/json',**headers})
        try:
            with urllib.request.urlopen(r,timeout=30) as f:d=f.read();return f.status,d if raw else json.loads(d)
        except urllib.error.HTTPError as e:
            d=e.read()
            try:return e.code,json.loads(d)
            except ValueError:return e.code,d
    def get(self,path,**k):return self.call(path,**k)
    def post(self,**b):return self.call('/api',b)
    def kill(self):
        """Power cut: the server, the browser it drives and the encoder all vanish at once."""
        if host.WIN:host.stop(self.p)
        else:
            # the browser runs in a process group of its own, so everything below the server is listed first
            kids={}
            for r in subprocess.run(['ps','-axo','pid=,ppid='],capture_output=True,text=True,encoding='utf-8').stdout.splitlines():a,b=map(int,r.split());kids.setdefault(b,[]).append(a)
            below=[self.p.pid]
            for x in below:below+=kids.get(x,[])
            try:os.killpg(self.p.pid,signal.SIGKILL)
            except ProcessLookupError:pass
            for x in below[1:]:
                try:os.kill(x,signal.SIGKILL)
                except ProcessLookupError:pass
        self.p.wait();self.log.close()   # Windows cannot delete a file that is still open
    def stop(self):
        host.stop(self.p)
        try:self.p.wait(8);self.log.close()
        except subprocess.TimeoutExpired:self.kill()
