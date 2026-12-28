"""Opens and closes AI Office on Windows and on the Mac. Standard library only.
  launch.py open [--no-browser]   start the local service if needed and open the page
  launch.py stop                  end the service
  launch.py busy                  for the Mac app: 0 a film is being made, 1 nothing is, 3 it does not answer
AI_OFFICE_PORT is for tests only. With it the service is started directly, also on the Mac."""
import contextlib,csv,hashlib,json,os,re,signal,socket,subprocess,sys,time,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
from team import host
from team.core import DATA,LABEL as JOB,NAME,PORT as HOME_PORT,environment
PORT=int(os.environ.get('AI_OFFICE_PORT') or HOME_PORT)
URL=f'http://127.0.0.1:{PORT}'
AGENT=host.MAC and not os.environ.get('AI_OFFICE_PORT')   # on the Mac launchd runs the service
LOG,ERRORS=DATA/'office-session.log',DATA/'office-session-error.log'
def say(text):print(text,flush=True)
def ask(text):
    try:return sys.stdin.isatty() and input(f'{text} [y/N] ').strip().lower().startswith('y')
    except EOFError:return False
def version():
    m=re.search(r"^VERSION='([^']+)'",(ROOT/'team/api.py').read_text(encoding='utf-8'),re.M);return m[1] if m else ''
STAMP=ROOT/'.setup-done'
def stamp():
    """What the setup worked with: the engine sources and the lists of parts. An update changes it, so an old engine is never used by accident."""
    h=hashlib.sha256();engine=ROOT.parent/'engine'
    for f in [ROOT/'requirements.txt',ROOT/'models.txt',*(engine/n for n in('package-lock.json','index.html','vite.config.js')),*sorted((engine/'src').rglob('*'))]:
        if f.is_file():h.update(f.relative_to(ROOT.parent).as_posix().encode()+b'\0'+f.read_bytes().replace(b'\r\n',b'\n')+b'\0')
    return h.hexdigest()
def set_up():
    try:return host.venv_python(ROOT/'.venv').exists() and STAMP.read_text(encoding='utf-8').strip()==stamp()
    except OSError:return False

# ---- what is running ----
def get(path):
    """The answer of this app on this computer, never through a proxy, or None."""
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(URL+path,timeout=4) as r:return json.loads(r.read())
    except (OSError,ValueError):return None
def health():
    d=get('/api/health');return d if isinstance(d,dict) and d.get('app')==NAME else None
def taken():
    """Does anything answer on the port?"""
    with contextlib.suppress(OSError):
        socket.create_connection(('127.0.0.1',PORT),2).close();return True
    return False
def running_here():
    """The service holds a lock in its data folder while it lives, so this tells whether the one from this folder runs."""
    f=DATA/'office.lock'
    if not f.exists():return False
    with contextlib.suppress(OSError):
        with open(f,'a') as h:
            free=host.lock(h)
            if free:host.unlock(h)
            return not free
    return False
def busy():
    """Is a film being made right now?"""
    d=get('/api');return isinstance(d,dict) and any(p.get('status') in('queued','working') for key in ('projects','scripts') for p in d.get(key) or [])
def listener():
    """Process number of the program that listens on the port, or None."""
    if host.WIN:
        exe=Path(os.environ.get('SystemRoot') or 'C:\\Windows','System32','netstat.exe');text=output([exe,'-ano','-p','TCP'])
        for row in text.splitlines():
            c=row.split()   # the word for LISTENING depends on the language of Windows, the empty far end does not
            if len(c)>=5 and c[1] in(f'127.0.0.1:{PORT}',f'0.0.0.0:{PORT}') and c[2].endswith(':0') and c[-1].isdigit():return int(c[-1])
        return None
    r=output(['/usr/sbin/lsof','-nP',f'-iTCP:{PORT}','-sTCP:LISTEN','-t']).split();return int(r[0]) if r else None
def output(args):
    try:return subprocess.run([str(a) for a in args],stdin=subprocess.DEVNULL,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=20,**host.flags()).stdout
    except (OSError,subprocess.SubprocessError):return ''
def program(pid):
    """The name of another program, for the message."""
    if not pid:return ''
    if not host.WIN:return Path(output(['/bin/ps','-p',str(pid),'-o','comm=']).strip()).name
    r=next(csv.reader(output(['tasklist','/FI',f'PID eq {pid}','/FO','CSV','/NH']).strip().splitlines()),[]);return r[0] if len(r)>1 else ''

# ---- stop and start ----
def until(test,seconds):
    end=time.monotonic()+seconds
    while not test():
        if time.monotonic()>end:return False
        time.sleep(.25)
    return True
def stop():
    """End the app that answers on the port. Any other program on it is left alone."""
    if AGENT:output(['/bin/launchctl','remove',JOB]);until(lambda:not health(),12)
    if health():
        pid=listener()
        if not pid:return False
        if host.WIN:output([Path(os.environ.get('SystemRoot') or 'C:\\Windows','System32','taskkill.exe'),'/PID',pid,'/T','/F'])
        else:
            with contextlib.suppress(OSError):os.kill(pid,signal.SIGTERM)
    return until(lambda:not taken() and not running_here(),12)
def start():
    """Start the service so that it keeps running after this window closes. Returns the process, or None when launchd owns it."""
    DATA.mkdir(parents=True,exist_ok=True)
    for f in(LOG,ERRORS):
        with contextlib.suppress(OSError):
            if f.stat().st_size>5_000_000:f.unlink()
    if AGENT:
        output(['/bin/launchctl','remove',JOB]);until(lambda:JOB not in output(['/bin/launchctl','list']),10)
        subprocess.run(['/bin/launchctl','submit','-l',JOB,'-o',str(LOG),'-e',str(ERRORS),'--',str(ROOT/'studio'),'serve'],check=False);return None
    e={k:v for k,v in os.environ.items() if k.upper() not in('PYTHONPATH','PYTHONHOME')};e.update(HF_HUB_OFFLINE='1',PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1')
    # A hidden console of its own: nothing appears, the tools it starts stay hidden too, and closing this window does not end it.
    how=dict(creationflags=host.NO_WINDOW|host.NEW_GROUP) if host.WIN else dict(start_new_session=True)
    with open(LOG,'ab') as o,open(ERRORS,'ab') as x:return subprocess.Popen([str(host.venv_python(environment('.venv'))),'-B','server.py',str(PORT)],cwd=ROOT,env=e,stdin=subprocess.DEVNULL,stdout=o,stderr=x,close_fds=True,**how)
def trouble(seen=0):
    """Why it did not start, in words that help. `seen` is where this attempt begins in the log."""
    text=''
    with contextlib.suppress(OSError):text=ERRORS.read_bytes()[seen:].decode('utf-8','replace')[-1500:].strip()
    if '10013' in text:return f'Windows keeps port {PORT} for something else at the moment. Restart the PC and try again.'
    return 'AI Office did not start.'+(f'\nIts log ends with:\n  {text.splitlines()[-1]}' if text else '')+f'\nRun "{host.SETUP}" again. It repairs most problems. The whole log is {ERRORS}'
def show():
    if host.WIN:os.startfile(URL+'/')
    else:subprocess.run(['/usr/bin/open',URL+'/'],check=False)
def open_(browser=True):
    if not set_up():say(f'{NAME} is not set up yet, or it was updated. Double-click "{host.SETUP}" first.');return 1
    want,now,mine=version(),health(),running_here()
    if now and (not mine or now.get('version')!=want):
        v=now.get('version') or 'unknown';film=' It is making a film, which you can continue later.' if busy() else ''
        if not mine:
            if not ask(f'AI Office {v} is already running from another folder.{film} Close it and open version {want} from this folder?'):say('Opening the one that is already running.');browser and show();return 0
        elif film and not ask(f'AI Office was updated from {v} to {want}, but the older one is still running.{film} Close it now?'):say(f'Opening the older version. Open {NAME} again when the film is finished.');browser and show();return 0
        say(f'Starting {NAME} {want}')
        if not stop():say(f'The other {NAME} could not be closed. Restart {host.HERE} and try again.');return 1
        now=None
    if not now:
        if not mine or not until(health,3):   # a second double-click only waits for the first
            if taken() and not health():
                if AGENT:output(['/bin/launchctl','remove',JOB]);until(lambda:not taken(),8)   # a very old version has no health page
                if taken():name=program(listener());say(f'Another program{f" ({name})" if name else ""} uses port {PORT}, which {NAME} needs. Close it or restart {host.HERE}, then try again.');return 1
            before=ERRORS.stat().st_size if ERRORS.exists() else 0;p=start()
            if not until(lambda:health() or p and p.poll() is not None and not running_here(),90) or not health():say(trouble(before if ERRORS.exists() and ERRORS.stat().st_size>=before else 0));return 1
    if browser:show()
    say(f'AI Office is open at {URL}');return 0
def main(a):
    host.utf8();op=a[0] if a else 'open'
    if op=='open':return open_('--no-browser' not in a)
    if op=='stop':
        if not health() and not running_here():say('AI Office is not running.');return 0
        ok=stop();say('AI Office is closed.' if ok else f'AI Office could not be closed. Restart {host.HERE}.');return 0 if ok else 1
    if op=='busy':return 1 if not taken() else 3 if not isinstance(get('/api'),dict) else 0 if busy() else 1
    say('Use open or stop.');return 2
if __name__=='__main__':sys.exit(main(sys.argv[1:]))
