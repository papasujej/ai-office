"""Every difference between Windows and the Mac lives here. Standard library only, imports nothing from the app, loads on both systems."""
import contextlib,ctypes,errno,os,re,shutil,subprocess,sys,time
from ctypes import wintypes
from pathlib import Path
WIN=os.name=='nt'
MAC=sys.platform=='darwin'
NAME='Windows' if WIN else 'Mac'
HERE='this PC' if WIN else 'this Mac'
SETUP,OPEN,KEYFILE=(n+('.cmd' if WIN else '.command') for n in('Set up AI Office','Open AI Office','Add Claude key'))
FOLDERS='File Explorer' if WIN else 'Finder'
SECRET='AI Office/anthropic'
NO_WINDOW,NEW_GROUP=0x08000000,0x00000200   # CREATE_NO_WINDOW, CREATE_NEW_PROCESS_GROUP

# ---- finding programs ----
def registry(root,key,name=None):
    """One text value from the Windows registry with %NAMES% filled in, or ''."""
    import winreg
    try:
        with winreg.OpenKey(getattr(winreg,root),key) as k:v,_=winreg.QueryValueEx(k,name)
        return winreg.ExpandEnvironmentStrings(v) if isinstance(v,str) else ''
    except OSError:return ''
def _under(name,*parts):
    """A folder below one that Windows names in the environment, for example ProgramFiles."""
    v=os.environ.get(name);return [os.path.join(v,*parts)] if v else []
def path():
    """The search path plus the places these tools are usually installed. On Windows also what an installer added a moment ago."""
    rows=os.environ.get('PATH','').split(os.pathsep)
    if WIN:
        for root,key in(('HKEY_LOCAL_MACHINE',r'SYSTEM\CurrentControlSet\Control\Session Manager\Environment'),('HKEY_CURRENT_USER','Environment')):rows+=registry(root,key,'Path').split(os.pathsep)
        rows+=_under('LOCALAPPDATA','Microsoft','WinGet','Links')+_under('ProgramFiles','WinGet','Links')+_under('ProgramFiles','nodejs')+_under('ProgramFiles','ffmpeg','bin')+_under('SystemDrive',os.sep,'ffmpeg','bin')+_under('ProgramData','chocolatey','bin')+_under('USERPROFILE','scoop','shims')
    else:rows+=['/opt/homebrew/bin','/usr/local/bin',str(Path.home()/'.local/bin'),'/usr/bin','/bin','/usr/sbin','/sbin']
    out={}
    for r in rows:
        r=r.strip().strip('"')
        if r:out.setdefault(os.path.normcase(r),r)
    return os.pathsep.join(out.values())
_found={}
def tool(name):
    """Full path of ffmpeg, ffprobe, node and the like, or None. Remembered only while the file is still there."""
    k=(name,os.environ.get('PATH'));f=_found.get(k)
    if not f or not os.path.exists(f):f=_found[k]=shutil.which(name,path=path())
    return f
def chrome():
    """The browser that draws the frames. On Windows Edge will do, because it is the same engine."""
    if os.environ.get('AI_OFFICE_CHROME'):return Path(os.environ['AI_OFFICE_CHROME'])
    if not WIN:
        f=Path('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome');own=Path.home()/str(f)[1:];return own if own.exists() and not f.exists() else f
    rows=[]
    for exe,rest in(('chrome.exe',('Google','Chrome','Application')),('msedge.exe',('Microsoft','Edge','Application'))):
        for root in('HKEY_CURRENT_USER','HKEY_LOCAL_MACHINE'):
            v=registry(root,'SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\App Paths\\'+exe).strip('"')
            if v:rows.append(Path(v))
        rows+=[Path(p) for n in('ProgramFiles','ProgramFiles(x86)','LOCALAPPDATA') for p in _under(n,*rest,exe)]
    return next((f for f in rows if f.is_file()),Path(os.environ.get('ProgramFiles') or 'C:\\Program Files','Google','Chrome','Application','chrome.exe'))
def venv_python(folder):return Path(folder)/('Scripts/python.exe' if WIN else 'bin/python')

# ---- processes ----
def flags():
    """Extra arguments for Popen and run, so no black window flashes up on Windows."""
    return dict(creationflags=NO_WINDOW) if WIN else {}
def stop(proc):
    """End a process and everything it started. On the Mac it is asked to finish, and the engine then closes its own browser and encoder."""
    if proc is None or proc.poll() is not None:return
    if not WIN:return proc.terminate()
    exe=os.path.join(os.environ.get('SystemRoot') or 'C:\\Windows','System32','taskkill.exe')
    with contextlib.suppress(OSError,subprocess.SubprocessError):subprocess.run([exe,'/PID',str(proc.pid),'/T','/F'],stdin=subprocess.DEVNULL,capture_output=True,timeout=20,**flags())
    if proc.poll() is None:
        with contextlib.suppress(OSError):proc.kill()
@contextlib.contextmanager
def awake():
    """Keep the computer from falling asleep while work runs. If that fails, the work goes on."""
    if WIN:
        ask=was=None
        try:   # this belongs to the thread that asks, so begin and end are in the same `with`
            ask=ctypes.WinDLL('kernel32').SetThreadExecutionState;ask.argtypes=[ctypes.c_uint32];ask.restype=ctypes.c_uint32;was=ask(0x80000001)   # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
        except Exception:pass
        try:yield
        finally:
            if was:
                with contextlib.suppress(Exception):ask(0x80000000|was)
        return
    p=None
    with contextlib.suppress(OSError):p=subprocess.Popen(['/usr/bin/caffeinate','-i','-w',str(os.getpid())],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:yield
    finally:
        if p:p.terminate();p.wait()
def utf8():
    """Text for a console or a log is UTF-8 everywhere. A program started without a window has neither, and must not trip over that."""
    for n in('stdout','stderr'):
        s=getattr(sys,n)
        if s is None:setattr(sys,n,open(os.devnull,'w',encoding='utf-8'))
        elif hasattr(s,'reconfigure'):s.reconfigure(encoding='utf-8',errors='replace')

# ---- files ----
def _at(file,mode):
    """Windows locks a range of bytes from the current position. Everybody uses the first byte, even in a file opened for appending."""
    import msvcrt
    fd=file.fileno();was=os.lseek(fd,0,os.SEEK_CUR);os.lseek(fd,0,os.SEEK_SET)
    try:msvcrt.locking(fd,mode,1)
    finally:os.lseek(fd,was,os.SEEK_SET)
def lock(file):
    """Take the only lock on an open, writable file. False at once if somebody else has it. Closing the file or the end of the process gives it back."""
    try:
        if WIN:import msvcrt;_at(file,msvcrt.LK_NBLCK)
        else:import fcntl;fcntl.flock(file,fcntl.LOCK_EX|fcntl.LOCK_NB)
        return True
    except OSError:return False
def unlock(file):
    """Give the lock back now. Windows may take a moment when a file is only closed."""
    with contextlib.suppress(OSError):
        if WIN:import msvcrt;_at(file,msvcrt.LK_UNLCK)
        else:import fcntl;fcntl.flock(file,fcntl.LOCK_UN)
def again(fn,wait=4):
    """Windows refuses to touch a file that somebody has open, usually for a few milliseconds. Try again until it works or time is up."""
    end=time.monotonic()+wait;nap=.005
    while True:
        try:return fn()
        except OSError as e:
            if not WIN or time.monotonic()>end or not (isinstance(e,PermissionError) or e.errno==errno.ENOTEMPTY):raise
        time.sleep(nap);nap=min(.1,nap*1.6)
def replace(src,dst):again(lambda:os.replace(src,dst))
def drop(f):
    """Delete a temporary file. One that stays behind is untidy, never a reason to stop."""
    with contextlib.suppress(OSError):again(lambda:Path(f).unlink(missing_ok=True),2)
def clear(folder,wait=10):
    """Delete a whole folder. True when it is gone."""
    with contextlib.suppress(OSError):again(lambda:shutil.rmtree(folder),wait)
    return not Path(folder).exists()
def copy(src,dst):
    """An APFS clone takes no extra disk space. A normal copy everywhere else."""
    if MAC and not subprocess.run(['/bin/cp','-c',str(src),str(dst)],capture_output=True).returncode:return
    shutil.copyfile(src,dst)
def narrow(path,most=200):
    """A spelling of this path that older C libraries can open: plain letters and not too long. '' when Windows has none."""
    p=str(path)
    if not WIN or p.isascii() and len(p)<=most:return p
    with contextlib.suppress(Exception):
        ask=ctypes.WinDLL('kernel32').GetShortPathNameW;ask.argtypes=[wintypes.LPCWSTR,wintypes.LPWSTR,wintypes.DWORD];ask.restype=wintypes.DWORD
        b=ctypes.create_unicode_buffer(1024);n=ask(p,b,1024)   # a drive can have short names switched off; then this gives the long one back
        if 0<n<1024 and b.value.isascii() and len(b.value)<=most:return b.value
    return ''
def shared(folder,name):
    """A copy of a small data folder in a place whose path every library can open, made once. '' when there is no such place."""
    for root in(os.environ.get('ProgramData'),os.environ.get('PUBLIC')):
        if not root or not root.isascii():continue
        to=Path(root,'AI Office',name)
        if to.is_dir():return str(to)
        half=to.with_name(f'.{name}.{os.getpid()}')   # copied under another name first, so the real one is always complete
        try:half.parent.mkdir(parents=True,exist_ok=True);shutil.copytree(folder,half);replace(half,to)
        except OSError:clear(half,2)
        if to.is_dir():return str(to)
    return ''
def reveal(folder):
    if WIN:os.startfile(str(folder))
    else:subprocess.Popen(['/usr/bin/open',str(folder)])

# ---- the Anthropic key: only in the Keychain or the Windows Credential Manager ----
class _Credential(ctypes.Structure):
    _fields_=[('Flags',wintypes.DWORD),('Type',wintypes.DWORD),('TargetName',wintypes.LPWSTR),('Comment',wintypes.LPWSTR),('LastWritten',wintypes.FILETIME),('CredentialBlobSize',wintypes.DWORD),('CredentialBlob',ctypes.POINTER(ctypes.c_ubyte)),('Persist',wintypes.DWORD),('AttributeCount',wintypes.DWORD),('Attributes',ctypes.c_void_p),('TargetAlias',wintypes.LPWSTR),('UserName',wintypes.LPWSTR)]
def _vault():
    d=ctypes.WinDLL('advapi32',use_last_error=True);C=ctypes.POINTER(_Credential)
    for f,args,res in((d.CredReadW,[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD,ctypes.POINTER(C)],wintypes.BOOL),(d.CredWriteW,[C,wintypes.DWORD],wintypes.BOOL),(d.CredDeleteW,[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD],wintypes.BOOL),(d.CredFree,[ctypes.c_void_p],None)):f.argtypes=args;f.restype=res
    return d
def _keychain(*args,stdin=None):return subprocess.run(['/usr/bin/security',*args],input=stdin,capture_output=True,text=True,encoding='utf-8',errors='replace')
def secret_get(target=SECRET):
    """The saved key, or '' when there is none."""
    if not WIN:
        service,account=target.rsplit('/',1);r=_keychain('find-generic-password','-s',service,'-a',account,'-w');return r.stdout.strip() if not r.returncode else ''
    d=_vault();p=ctypes.POINTER(_Credential)()
    if not d.CredReadW(target,1,0,ctypes.byref(p)):return ''   # 1: CRED_TYPE_GENERIC
    try:c=p.contents;b=ctypes.string_at(c.CredentialBlob,c.CredentialBlobSize) if c.CredentialBlobSize else b''
    finally:d.CredFree(p)
    return b.decode('utf-16-le' if b'\0' in b else 'utf-8',errors='replace').strip()
def secret_set(value,target=SECRET):
    """Save the key for this user of this computer. It never appears in a file, a log or an argument list."""
    value=str(value or '').strip()
    if not re.fullmatch(r'[!-~]{8,1000}',value) or re.search(r'["\'\\]',value):raise ValueError('That does not look like a key. Copy the whole key and paste it again.')
    if not WIN:
        service,account=target.rsplit('/',1);_keychain('-i',stdin=f'add-generic-password -U -s "{service}" -a "{account}" -w "{value}"\n')   # read from stdin, so other programs cannot see it
        if secret_get(target)!=value:raise OSError('The Keychain did not save the key. Unlock your Mac and try again.')
        return
    b=value.encode('utf-16-le');blob=(ctypes.c_ubyte*len(b)).from_buffer_copy(b);c=_Credential(Type=1,TargetName=target,CredentialBlobSize=len(b),CredentialBlob=ctypes.cast(blob,ctypes.POINTER(ctypes.c_ubyte)),Persist=2,UserName=target.rsplit('/',1)[-1])   # 2: stays on this computer
    if not _vault().CredWriteW(ctypes.byref(c),0):raise OSError(f'Windows did not save the key (error {ctypes.get_last_error()}). Try again.')
def secret_delete(target=SECRET):
    """Remove the key. Nothing happens when there is none."""
    if WIN:_vault().CredDeleteW(target,1,0)
    else:service,account=target.rsplit('/',1);_keychain('delete-generic-password','-s',service,'-a',account)
