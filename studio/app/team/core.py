"""Shared ground: paths, hashing, safe saves, the episode store and the context an agent works in."""
import contextlib,copy,hashlib,json,os,re,secrets,subprocess,threading,time
from pathlib import Path
from . import host
ROOT=Path(__file__).resolve().parent.parent
REPO=ROOT.parent
# ---- who this program is
NAME='AI Office'
PORT=8791
LABEL='local.aioffice.app3'
LIVE=ROOT/'.none'   # there is no other studio here
def place(name,default):return Path(os.environ.get(name) or default).resolve()
DATA=place('AI_OFFICE_DATA',ROOT/'data')
SHELF=place('AI_OFFICE_FINISHED',REPO.parent/'Finished videos' if DATA==(ROOT/'data').resolve() else DATA/'Finished videos')
ENGINE=place('AI_OFFICE_ENGINE',REPO/'engine')
SOUND=place('AI_OFFICE_SOUND',REPO/'sound')
STORIES=place('AI_OFFICE_STORIES',ROOT/'stories/library.py')   # the story library, plain data. Until it is here, only the short test story is offered
MODELS=place('AI_OFFICE_MODELS',ROOT/'models')
LOCK=place('AI_OFFICE_LOCK',DATA/'render.lock')
for _d in(DATA,SHELF):
    _d.mkdir(parents=True,exist_ok=True)
def environment(name):
    """A Python environment of this app."""
    return next((d/name for d in(ROOT,LIVE) if host.venv_python(d/name).exists()),ROOT/name)
HOME=DATA/'productions'
SCHEMA='next1'
FPS=30
SIZES={'9:16':[1080,1920]}

class Bad(ValueError):
    """The request itself cannot be done. Nothing was changed."""
class Blocked(Exception):
    """Work stopped safely. `fix` tells the owner what to do before pressing Retry."""
    def __init__(self,message,fix=''):
        super().__init__(message);self.fix=fix
class Cancelled(Exception):pass

def keyof(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def digest(path):
    with host.again(lambda:open(path,'rb')) as f:return hashlib.file_digest(f,'sha256').hexdigest()
_io=threading.Lock()   # Windows cannot replace a file while somebody reads it, so inside this program reads and saves take turns
def read(path):
    def take():
        with _io:return Path(path).read_text(encoding='utf-8')
    return json.loads(host.again(take))
def atomic(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(f'.{path.name}.{secrets.token_hex(4)}.tmp')
    tmp.write_text(obj if isinstance(obj,str) else json.dumps(obj,indent=1,ensure_ascii=False),encoding='utf-8',newline='\n')
    def put():
        with _io:os.replace(tmp,path)
    try:host.again(put)
    except OSError:host.drop(tmp);raise
def command(args):
    """A tool may be given by its bare name. It is looked up now, so one installed a moment ago is found."""
    a=[str(x) for x in args]
    if not re.search(r'[\\/]',a[0]):
        f=host.tool(a[0])
        if not f:raise Blocked(f'{dict(ffmpeg="FFmpeg",ffprobe="FFmpeg",node="Node.js").get(a[0],a[0])} was not found on {host.HERE}.','Install it, then press Retry.')
        a[0]=f
    return a
def run(*args,**kw):
    r=subprocess.run(command(args),capture_output=True,**host.flags(),**kw)
    if r.returncode:raise Blocked(f'{Path(str(args[0])).name} failed: '+r.stderr.decode(errors='replace').strip()[-500:],'Press Retry. If it fails again, open Agent Activity for the full message.')
    return r.stdout
def slug(text,n=48):
    """A plain name for a file or folder. Windows keeps a few names, such as CON or LPT1, for itself."""
    s=re.sub(r'[^A-Za-z0-9 ]+','',text).strip()[:n].strip() or 'Untitled';return s+' film' if re.fullmatch(r'(?i)con|prn|aux|nul|(?:com|lpt)[0-9]',s) else s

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
        if p.get('schema')!=SCHEMA or p.get('id')!=pid:raise Bad(f'This project was made with a different version of {NAME}.')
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
        if p:host.stop(p)
    def note(self,text,part=None,force=False):
        self.check();now=time.time()
        if not force and now-self.last<.3:return
        self.last=now
        with store.edit(self.pid,False) as p:
            if p.get('job'):p['job'].update(note=text,part=part,beat=now)
    def log(self,agent,text,kind='done',**extra):
        with store.edit(self.pid,False) as p:log(p,agent,text,kind,**extra)
    def process(self,args,line=None,stdin=None,env=None,cwd=None,timeout=1800,idle=None):
        """Run a tool, stream its lines, stop it on cancel. Returns (code, stdout, stderr).
        timeout limits the whole run, idle limits the time without a line of output. Seconds are counted while the computer is awake."""
        self.check()
        p=self.proc=subprocess.Popen(command(args),stdin=subprocess.PIPE if stdin is not None else subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,cwd=cwd,text=True,encoding='utf-8',errors='replace',**host.flags())
        err=[];late=threading.Event()
        over=threading.Event();ran=quiet=0
        def watch():
            nonlocal ran,quiet
            while not over.wait(.5):
                ran+=.5;quiet+=.5
                if timeout and ran>=timeout or idle and quiet>=idle:late.set();host.stop(p);return
        threading.Thread(target=watch,daemon=True).start()
        drain=threading.Thread(target=lambda:err.append(p.stderr.read()),daemon=True);drain.start()
        if stdin is not None:
            def feed():
                with contextlib.suppress(OSError):p.stdin.write(stdin);p.stdin.close()
            threading.Thread(target=feed,daemon=True).start()
        out=[]
        try:
            for row in p.stdout:
                quiet=0
                if line:line(row)
                else:out.append(row)
            p.wait();drain.join(5)
        finally:
            over.set()
            if p.poll() is None:host.stop(p);p.wait()
            self.proc=None
        self.check()
        if late.is_set():raise Blocked(f'{Path(str(args[0])).name} '+(f'gave no sign of life for {idle/60:.0f} minutes' if idle and quiet>=idle else 'took too long')+' and was stopped.','Press Retry.')
        return p.returncode,''.join(out),''.join(err)
class Bare(Ctx):
    """The same tools for work that belongs to no film, such as asking the engine what it can draw."""
    def __init__(self,folder):super().__init__(None,{});self.at=Path(folder);self.at.mkdir(parents=True,exist_ok=True)
    @property
    def folder(self):return self.at
    def note(self,*a,**k):self.check()
    def log(self,*a,**k):pass

def log(p,agent,text,kind='done',**extra):
    from . import delegate
    if agent=='You' and delegate.acting():agent=delegate.WHO;kind='delegated'
    p.setdefault('events',[]).append(dict(t=round(time.time(),1),agent=agent,text=text[:600],kind=kind,**extra));p['events']=p['events'][-400:]
