"""Shared ground: paths, hashing, safe saves, the episode store and the context an agent works in."""
import contextlib,copy,hashlib,json,os,re,secrets,subprocess,threading,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
REPO=ROOT.parent
DATA=Path(os.environ.get('AI_OFFICE_DATA') or ROOT/'data').resolve()
HOME=DATA/'productions'
CAST=DATA/'cast'
ENGINE=ROOT/'engine'
SCHEMA='studio1'
FPS=30
SIZES={'9:16':[1080,1920],'16:9':[1920,1080],'1:1':[1080,1080]}

class Bad(ValueError):
    """The request itself cannot be done. Nothing was changed."""
class Blocked(Exception):
    """Work stopped safely. `fix` tells the owner what to do before pressing Retry."""
    def __init__(self,message,fix=''):
        super().__init__(message);self.fix=fix
class Cancelled(Exception):pass

def keyof(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def digest(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(path):return json.loads(Path(path).read_text())
def atomic(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(f'.{path.name}.{secrets.token_hex(4)}.tmp')
    tmp.write_text(obj if isinstance(obj,str) else json.dumps(obj,indent=1,ensure_ascii=False))
    os.replace(tmp,path)
def run(*args,**kw):
    r=subprocess.run([str(a) for a in args],capture_output=True,**kw)
    if r.returncode:raise Blocked(f'{Path(str(args[0])).name} failed: '+r.stderr.decode(errors='replace').strip()[-500:],'Press Retry. If it fails again, open Agent Activity for the full message.')
    return r.stdout
def slug(text,n=48):return re.sub(r'[^A-Za-z0-9 ]+','',text).strip()[:n].strip() or 'Untitled'

class Store:
    """One folder per episode. state.json is the record; everything else is media it points to."""
    def __init__(self,home=HOME):self.home=home;self.lock=threading.RLock()
    def folder(self,pid):
        if not isinstance(pid,str) or not re.fullmatch('[0-9a-f]{16}',pid):raise Bad('Unknown project.')
        return self.home/pid
    def load(self,pid):
        f=self.folder(pid)/'state.json'
        if not f.exists():raise Bad('Unknown project.')
        p=read(f)
        if p.get('schema')!=SCHEMA or p.get('id')!=pid:raise Bad('This project was made with a different version of AI Office.')
        return p
    def save(self,p):
        p['updated']=time.time();atomic(self.folder(p['id'])/'state.json',p);return p
    @contextlib.contextmanager
    def edit(self,pid,bump=True):
        """bump=True marks a change the owner can see, so a stale browser tab cannot overwrite it."""
        with self.lock:
            p=self.load(pid);yield p
            if bump:p['rev']=p.get('rev',0)+1
            self.save(p)
    def all(self):
        rows=[]
        for f in self.home.glob('*/state.json'):
            try:rows.append(self.load(f.parent.name))
            except Exception:continue
        return sorted(rows,key=lambda p:-p['updated'])
store=Store()

class Ctx:
    """Handed to every agent: report progress, run tools that can be stopped, and notice a cancel."""
    def __init__(self,pid,job):self.pid=pid;self.job=job;self.halt=threading.Event();self.last=0;self.proc=None
    @property
    def folder(self):return store.folder(self.pid)
    def check(self):
        if self.halt.is_set():raise Cancelled()
    def cancel(self):
        self.halt.set();p=self.proc
        if p and p.poll() is None:p.terminate()
    def note(self,text,part=None,force=False):
        self.check();now=time.time()
        if not force and now-self.last<.3:return
        self.last=now
        with store.edit(self.pid,False) as p:
            if p.get('job'):p['job'].update(note=text,part=part,beat=now)
    def log(self,agent,text,kind='done',**extra):
        with store.edit(self.pid,False) as p:log(p,agent,text,kind,**extra)
    def process(self,args,line=None,stdin=None,env=None,cwd=None,timeout=1800):
        """Run a tool, stream its lines, stop it on cancel. Returns (code, stdout, stderr)."""
        self.check()
        p=self.proc=subprocess.Popen([str(a) for a in args],stdin=subprocess.PIPE if stdin is not None else subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,cwd=cwd,text=True,errors='replace')
        err=[];late=threading.Event()
        def stop():late.set();p.terminate()
        clock=threading.Timer(timeout,stop);clock.start()
        drain=threading.Thread(target=lambda:err.append(p.stderr.read()),daemon=True);drain.start()
        if stdin is not None:
            def feed():
                with contextlib.suppress(OSError):p.stdin.write(stdin);p.stdin.close()
            threading.Thread(target=feed,daemon=True).start()
        out=[]
        try:
            for row in p.stdout:
                if line:line(row)
                else:out.append(row)
            p.wait();drain.join(5)
        finally:
            clock.cancel()
            if p.poll() is None:p.terminate();p.wait()
            self.proc=None
        self.check()
        if late.is_set():raise Blocked(f'{Path(str(args[0])).name} took too long and was stopped.','Press Retry.')
        return p.returncode,''.join(out),''.join(err)

def log(p,agent,text,kind='done',**extra):
    p.setdefault('events',[]).append(dict(t=round(time.time(),1),agent=agent,text=text[:600],kind=kind,**extra));p['events']=p['events'][-400:]
