"""Sets up AI Office inside this folder on Windows and on the Mac. Safe to run again: finished steps are skipped.
The double-click files start it with Python 3.12. Standard library only, because it runs before anything is installed."""
import argparse,getpass,hashlib,json,os,platform,re,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parent
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
import launch
from team import host
VENV,ENGINE,MODELS,CACHE=ROOT/'.venv',REPO/'engine',ROOT/'models',ROOT/'.setup-cache'   # the engine lies beside the app
SHORT='C:\\AI Office'
# Free space the parts need while they are being installed, in bytes. Measured on a Mac and rounded up.
PARTS,NODE,SPARE=1_000_000_000,150_000_000,1_000_000_000
PROGRAMS=dict(   # name, winget id, page to get it by hand, Homebrew name
 node=('Node.js','OpenJS.NodeJS.LTS','https://nodejs.org','node'),
 ffmpeg=('FFmpeg','Gyan.FFmpeg.Essentials','https://ffmpeg.org/download.html','ffmpeg'),
 chrome=('Google Chrome','Google.Chrome','https://www.google.com/chrome',''),
 runtime=('Microsoft Visual C++ runtime','Microsoft.VCRedist.2015+.x64','https://aka.ms/vs/17/release/vc_redist.x64.exe',''))
class Stop(Exception):
    """The setup cannot go on. The text says why and what to do."""
def say(text=''):print(text,flush=True)
def ask(text):
    try:return input(f'{text} [y/N] ').strip().lower().startswith('y')
    except EOFError:return False
def clean():
    """The environment for every tool that is started here. Downloads kept for a second try stay inside this folder."""
    e={k:v for k,v in os.environ.items() if k.upper() not in('PATH','PYTHONPATH','PYTHONHOME','NODE_OPTIONS')};e.update(PATH=host.path(),PYTHONUTF8='1',PIP_CACHE_DIR=str(CACHE/'pip'),npm_config_cache=str(CACHE/'npm'),npm_config_update_notifier='false',PIP_DISABLE_PIP_VERSION_CHECK='1');return e
def run(args,cwd=ROOT):
    """Run a tool with its messages in this window. Returns its exit code."""
    try:return subprocess.run([str(a) for a in args],cwd=cwd,env=clean()).returncode
    except OSError as e:say(f'  {e}');return 1
def answer(args):
    """What a tool prints, or '' when it does not run."""
    try:r=subprocess.run([str(a) for a in args],env=clean(),stdin=subprocess.DEVNULL,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=60,**host.flags())
    except (OSError,subprocess.SubprocessError):return ''
    return r.stdout if not r.returncode else ''

# ---- can it work here? ----
def computer():
    if host.MAC:
        if platform.machine()!='arm64':raise Stop('AI Office needs a Mac with Apple silicon (M1 or newer).')
    elif host.WIN:
        if 'ARM64' in (platform.machine().upper(),os.environ.get('PROCESSOR_ARCHITECTURE','').upper()):raise Stop('This PC has an ARM processor. AI Office has never been tested on one, so the setup stops here. It needs a PC with an Intel or AMD processor.')
        if sys.getwindowsversion().build<17763:raise Stop('AI Office needs Windows 11, or Windows 10 version 1809 or newer. Run Windows Update first, then run this again.')
    else:raise Stop('AI Office runs on Windows and on Macs with Apple silicon.')
    if sys.version_info[:2]!=(3,12) or sys.maxsize<2**32:raise Stop(f'This needs the 64-bit version of Python 3.12. Double-click "{host.SETUP}" instead of starting this file yourself.')
def inside(folder,parent):
    if not parent:return False
    a,b=(os.path.normcase(os.path.abspath(x)) for x in(folder,parent));return a==b or a.startswith(b.rstrip(os.sep)+os.sep)
def long_paths():
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r'SYSTEM\CurrentControlSet\Control\FileSystem') as k:return winreg.QueryValueEx(k,'LongPathsEnabled')[0]==1
    except OSError:return False
def folder():
    """Places where the installation would break later. Better to say it now."""
    p=str(REPO.parent);odd=next((c for c in '#?*%' if c in p),None)
    if odd:raise Stop(f'The path to this folder has a "{odd}" in it, which the animation engine cannot use:\n  {p}\nRename that folder, then run this again.')
    move=f'\nMove the whole AI Office folder to a short place on this PC such as {SHORT}, then run this again.'
    if host.WIN:
        if p.startswith('\\\\'):raise Stop(f'This folder is on a network drive:\n  {p}{move}')
        if any(inside(p,os.environ.get(n)) for n in('OneDrive','OneDriveConsumer','OneDriveCommercial')):raise Stop(f'This folder is inside OneDrive, which would upload several gigabytes and lock files while a film is made:\n  {p}{move}\nThe Desktop and Documents folders are often part of OneDrive too.')
        if any(inside(p,os.environ.get(n)) for n in('ProgramFiles','ProgramFiles(x86)','SystemRoot')):raise Stop(f'Windows protects this folder, so films could not be saved in it:\n  {p}{move}')
        if len(p)>80 and not long_paths():raise Stop(f'The path to this folder is too long for Windows ({len(p)} characters, 80 at most):\n  {p}{move}')
        if not p.isascii():say(f'Note: the path to this folder has letters outside the English alphabet:\n  {p}\nSome parts may not work from here. If the check at the end fails, move the folder to {SHORT}.\n')
    try:
        with tempfile.TemporaryFile(dir=ROOT):pass
    except OSError:raise Stop(f'This folder cannot be changed:\n  {p}'+(move if host.WIN else '\nMove the whole AI Office folder to your home folder, then run this again.'))
def size(n):return f'{n/1e9:.1f} GB' if n>=1e9 else f'{max(1,round(n/1e6))} MB'
def room(need,what='the setup'):
    free=shutil.disk_usage(ROOT).free
    if free<need+SPARE:raise Stop(f'There is not enough free disk space for {what}. It needs about {size(need+SPARE)} and {size(free)} is free. Make room, then run this again.')

# ---- programs made by others ----
def node_ok(text):
    """The engine builder needs Node.js 20.19 or newer, or 22.12 or newer. Not 21."""
    m=re.match(r'v(\d+)\.(\d+)',text.strip());v=(int(m[1]),int(m[2])) if m else (0,0);return v>=(22,12) or (20,19)<=v<(21,0)
def runtime_ok():
    """The word timing needs Microsoft's C++ runtime on Windows. Many PCs have it from another program, some have an old one."""
    if not Path(os.environ.get('SystemRoot') or 'C:\\Windows','System32','msvcp140.dll').exists():return False
    for k in('SOFTWARE\\Microsoft','SOFTWARE\\WOW6432Node\\Microsoft'):
        m=re.match(r'v?14\.(\d+)',host.registry('HKEY_LOCAL_MACHINE',k+r'\VisualStudio\14.0\VC\Runtimes\X64','Version'))
        if m and int(m[1])>=40:return True
    return False
def missing():
    """[(program, what is wrong, True when an older one is there)] for everything that has to be installed first."""
    out=[];n=host.tool('node');v=answer([n,'--version']).strip() if n else ''
    if not n:out.append(('node','not found',False))
    elif not node_ok(v):out.append(('node',f'{v or "the one here does not start"} is too old. 22.12 or newer is needed' if v else 'the one on this computer does not start',True))
    f=host.tool('ffmpeg')
    if not f or not host.tool('ffprobe'):out.append(('ffmpeg','not found',False))
    elif 'libx264' not in answer([f,'-hide_banner','-encoders']):out.append(('ffmpeg','the one on this computer does not start or cannot make H.264 video',True))
    if not host.chrome().is_file():out.append(('chrome','not found. It draws the frames',False))
    if host.WIN and not runtime_ok():out.append(('runtime','missing or too old. The word timing needs it',False))
    return out
def hint(todo):
    """Winget cannot replace a program that somebody installed in another way."""
    return ''.join(f'\n{PROGRAMS[k][0]} on this PC is at {host.tool(k)}. Update it there, or remove it and run this again.' for k,_,old in todo if old and k in('node','ffmpeg'))
def programs(auto,agreed):
    todo=missing()
    if not todo:return
    say('These free programs are missing or need an update:')
    for k,why,_ in todo:say(f'  {PROGRAMS[k][0]}: {why}')
    say()
    if host.MAC:
        rows=[('install',[PROGRAMS[k][3] for k,_,old in todo if not old and PROGRAMS[k][3]]),('upgrade',[PROGRAMS[k][3] for k,_,old in todo if old])];lines=[f'  brew {verb} '+' '.join(names) for verb,names in rows if names];text=''
        if lines:text=('' if host.tool('brew') else 'Install Homebrew from https://brew.sh first.\n')+'Install or update them with this command in Terminal, then run this again:\n\n'+'\n'.join(lines)
        if any(k=='chrome' for k,*_ in todo):text+=('\n\n' if text else '')+'Install Google Chrome in Applications (https://www.google.com/chrome), then run this again. It draws the frames.'
        brew=[[host.tool('brew'),verb,*names] for verb,names in rows if names] if host.tool('brew') else []
        if not brew or auto or not ask('Install them now with Homebrew?'):raise Stop(text)
        for x in brew:run(x)
        left=missing()
        if left:raise Stop('Still not ready: '+', '.join(f'{PROGRAMS[k][0]} ({why})' for k,why,_ in left)+'.'+('\nInstall Google Chrome in Applications: https://www.google.com/chrome' if any(k=='chrome' for k,*_ in left) else '')+'\nThen run this again.')
        return say()
    get=lambda k:['install','--id',PROGRAMS[k][1],'--exact','--source','winget'];byhand=lambda rows:'\n'.join(f'  {PROGRAMS[k][0]}: {PROGRAMS[k][2]}' for k,*_ in rows)
    winget=host.tool('winget') or os.path.join(os.environ.get('LOCALAPPDATA') or '','Microsoft','WindowsApps','winget.exe')
    if not answer([winget,'--version']):raise Stop(f'winget, the installer tool of Windows, was not found. Open the Microsoft Store, search for "App Installer", install or update it, then run this again.\n\nOr install the programs yourself:\n{byhand(todo)}')
    if auto:raise Stop('With --yes the setup never installs programs by itself. Install them with:\n\n'+'\n'.join('  winget '+' '.join(get(k)) for k,*_ in todo))
    if not agreed:
        say('The setup can install them for you with winget, the installer tool of Windows.\nEach program comes from its maker under its own license. Windows may ask for permission, and winget may\nshow license terms. Read those and answer them yourself. The programs stay installed for all your apps.')
        if not ask('Install them now?'):raise Stop(f'Nothing was installed. You can also install them yourself, then run this again:\n{byhand(todo)}')
    for k,*_ in todo:say(f'\nInstalling {PROGRAMS[k][0]}');run([winget,*get(k)])
    left=missing()
    if left:raise Stop('Still not ready: '+', '.join(f'{PROGRAMS[k][0]} ({why})' for k,why,_ in left)+f'.{hint(left)}\nIf an installation just finished, restart the PC and run this again. Otherwise install it yourself:\n{byhand(left)}')
    say()

# ---- downloads ----
def listed(name):
    """The rows of models.txt: fingerprint, bytes, file, address."""
    rows=[l.split() for l in (ROOT/name).read_text(encoding='utf-8').splitlines() if l.strip() and not l.startswith('#')];return [(s,int(n),f,u) for s,n,f,u in rows]
def digest(f):
    with host.again(lambda:open(f,'rb')) as h:return hashlib.file_digest(h,'sha256').hexdigest()
def bytes_of(f):return f.stat().st_size if f.is_file() else 0
def curl():
    f=Path(os.environ.get('SystemRoot') or 'C:\\Windows','System32','curl.exe') if host.WIN else Path('/usr/bin/curl');return str(f) if f.exists() else host.tool('curl')
def left_of(name):return sum(max(0,n-bytes_of(MODELS/(f+'.part'))) for _,n,f,_ in listed(name) if bytes_of(MODELS/f)!=n)
def fetch(name):
    """Download each listed file, check its size and fingerprint and only then put it in place."""
    tool=curl()
    if not tool:raise Stop('curl was not found. It is a normal part of '+('Windows. Run Windows Update, then run this again.' if host.WIN else 'macOS.'))
    for sum_,n,file,url in listed(name):
        f=MODELS/file;part=f.with_name(f.name+'.part')
        if bytes_of(f)==n and digest(f)==sum_:say(f'  have {file}');continue
        f.parent.mkdir(parents=True,exist_ok=True)
        if bytes_of(part)>n:host.drop(part)
        if bytes_of(part)<n:
            say(f'  getting {file} ({size(n)})')
            # The file is named from inside its own folder, so any letters in the path are fine.
            go=lambda:run([tool,'-fL','--retry','3','--connect-timeout','30','--speed-limit','1000','--speed-time','60','-C','-','--progress-bar','-o',part.name,url],f.parent)
            code=go()
            if code==33:host.drop(part);code=go()   # this server cannot continue a half-finished download
            if code:raise Stop(f'The download of {file} stopped (curl code {code}). Check your connection and run this again. It continues where it left off.')
        if bytes_of(part)!=n or digest(part)!=sum_:host.drop(part);raise Stop(f'{file} did not match its fingerprint and was thrown away. Run this again.')
        host.replace(part,f)

# ---- the steps ----
def venv(home,wanted,what):
    py=host.venv_python(home)
    if answer([py,'-c','import sys;print(sys.version_info[:2]==(3,12))']).strip()!='True' or not answer([py,'-m','pip','--version']):
        if run([sys.executable,'-m','venv','--clear',home]):raise Stop(f'Python could not prepare its own folder ({home.name}). If AI Office is open, close it. Then run this again.')
    if run([py,'-m','pip','install','-q','-r',ROOT/wanted]):raise Stop(f'{what} could not be installed. The lines above say why. Check your connection and run this again. Finished downloads are kept.'+(' If a file was in use or access was denied, wait a minute first, because an antivirus program may still be checking the new files.' if host.WIN else ''))
def engine_parts():
    """True when the installed parts are the ones listed for this version, and the installation was finished."""
    try:
        want,got=(json.loads((ENGINE/f).read_text(encoding='utf-8'))['packages'] for f in('package-lock.json','node_modules/.package-lock.json'))
        return all(got.get(k,{}).get('version')==v.get('version') and (ENGINE/k/'package.json').is_file() for k,v in want.items() if k and not v.get('optional'))
    except (OSError,ValueError,KeyError):return False
def npm(node):
    """npm without its .cmd file, which Windows would run through another command window."""
    f=Path(node).parent/'node_modules/npm/bin/npm-cli.js';return [node,f] if host.WIN and f.is_file() else [host.tool('npm') or 'npm']
def engine():
    """Built again on every run, so an update never leaves an old engine behind. It takes a second or two."""
    node=host.tool('node');built=lambda:not run([node,'node_modules/vite/bin/vite.js','build'],ENGINE) and (ENGINE/'dist/index.html').is_file()
    if engine_parts() and built():return
    if run([*npm(node),'ci','--ignore-scripts','--no-audit','--no-fund','--loglevel=error'],ENGINE):raise Stop('The parts of the animation engine could not be installed. The lines above say why. Check your connection and run this again.')
    if not built():raise Stop('The animation engine could not be built. The lines above say why. Delete the folder studio/engine/node_modules and run this again.')
def self_check():
    """Runs with the installed Python: load the word timing and list what the studio itself still misses."""
    try:
        import audio
        audio.Ears()
    except Exception as e:say(f'  The word timing does not work: {type(e).__name__}: {e}');return 1
    from team import skill
    bad=[r for r in skill.report()['items'] if not r['ok'] and r.get('level')=='need']
    for r in bad:say(f'  {r["name"]}: {r["fix"]}')
    if bad:return 1
    say('  Word timing and animation parts are in place. Starting the animation engine once. Without a graphics chip this takes a few minutes.')
    from team import board
    from team.core import Blocked
    try:board.vocabulary()   # the page needs this list to open. Read now, it is there at once the first time
    except Blocked as e:say(f'  The animation engine does not start: {e} {e.fix}');return 1
    say('  The animation engine works.');return 0
def close_studio(auto):
    """Windows cannot replace parts that are in use."""
    if not host.WIN or not launch.running_here():return
    if launch.busy() and (auto or not ask('AI Office is making a film. Stop it for the setup? You can continue the film afterwards.')):raise Stop('AI Office is still making a film. Run this again when it is finished.')
    say('Closing AI Office for the setup.')
    if not launch.stop():raise Stop('AI Office could not be closed. Restart the PC and run this again.')
def setup(a):
    computer();folder();programs(a.yes,a.tools_agreed);close_studio(a.yes);launch.STAMP.unlink(missing_ok=True)
    room(left_of('models.txt')+(0 if host.venv_python(VENV).exists() else PARTS)+(0 if engine_parts() else NODE));n=4
    say(f'1 of {n}  Python parts (a few quiet minutes the first time)');venv(VENV,'requirements.txt','The Python parts')
    say(f'2 of {n}  Animation engine');engine()
    say(f'3 of {n}  Word timing (about 150 MB)');fetch('models.txt')
    say(f'{n} of {n}  Checking that it works')
    if run([host.venv_python(VENV),'-B',ROOT/'install.py','--self-check']):raise Stop('Everything was installed, but the check above failed.'+(f' If this folder is not in a short place such as {SHORT}, move it there.' if host.WIN else '')+' Run this again. If it fails again, report the lines above.')
    launch.STAMP.write_text(launch.stamp(),encoding='utf-8');shutil.rmtree(CACHE,ignore_errors=True);(ROOT/'data').mkdir(exist_ok=True)
    from team import cloud
    if not a.yes and not cloud.key('google',True):
        say('\nOne thing is left: the voices.')
        try:key()
        except Stop as e:say(f'{e}\nYou can do this later. Double-click "{host.KEYFILE}".')
    say(f'\nAI Office is ready. Double-click "{host.OPEN}" to start.')
def key():
    """Save this person's own key. It is typed hidden and goes straight to the Credential Manager or the Keychain. A Google key gives the voices. An Anthropic key, which costs money, is optional and lets Claude direct."""
    from team import cloud,google
    from team.core import Blocked
    say(f'AI Office speaks with Google voices, and for that it needs your own Google key. It is free.\n\n  1. Open {cloud.SERVICES["google"]["where"]} and sign in with a Google account.\n  2. Choose "Create API key" and copy the key.\n  3. Paste it here and press Enter. Nothing appears while you paste.'+(' If Ctrl+V does not work, click the right mouse button.' if host.WIN else '')+'\n\nThe key is like a password, so never share it or show it in a video. To skip this step, only press Enter.\n')
    try:v=getpass.getpass('Key: ').strip()
    except EOFError:v=''
    if not v:raise Stop('No key was saved. Until there is one, AI Office opens but cannot record new voices.')
    s='anthropic' if v.startswith('sk-ant-') else 'google'
    try:cloud.save(s,v)
    except (OSError,ValueError,subprocess.SubprocessError) as e:raise Stop(f'No key was saved. {e}')
    say('Saved. Checking it with one free request.')
    try:google.access() if s=='google' else cloud.call(s,'/v1/models?limit=1',timeout=30)
    except Blocked as e:raise Stop(f'The key is saved, but the check failed. {e} {e.fix}')
    say('The key works.\nTo remove it later: '+('Credential Manager, Windows Credentials' if host.WIN else 'the Keychain Access app')+f', entry "{cloud.SERVICES[s]["item"]}".')
def main():
    host.utf8();p=argparse.ArgumentParser(description='Sets up AI Office inside this folder.')
    p.add_argument('--yes',action='store_true',help='ask nothing, for automatic tests. Never installs programs by itself')
    p.add_argument('--key',action='store_true',help='save your own Google key for the voices')
    p.add_argument('--tools-agreed',action='store_true',help=argparse.SUPPRESS);p.add_argument('--self-check',action='store_true',help=argparse.SUPPRESS);a=p.parse_args()
    try:
        if a.self_check:return self_check()
        key() if a.key else setup(a);return 0
    except Stop as e:say(f'\n{e}');return 1
    except KeyboardInterrupt:say('\nStopped.' if a.key else '\nStopped. Run this again at any time. It continues where it left off.');return 1
if __name__=='__main__':sys.exit(main())
