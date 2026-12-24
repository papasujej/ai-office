"""Engine readiness. The engine beside this app is the only animation path, so anything missing here blocks animation and nothing replaces it."""
import functools,os
from .core import *
ENGINE_NAME='Ink 3D engine'
PATH=ENGINE/'CONTRACT.md'   # the rules of the engine: what a scene may contain
CHROME=host.chrome()
def node():return host.tool('node')
@functools.lru_cache(8)
def _version(f,sig):
    try:return re.search(r'(\d+)\.(\d+)\.\d+',subprocess.run([f,'--version'],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=20,**host.flags()).stdout)
    except (OSError,subprocess.SubprocessError):return None
def node_version():
    """(whether the engine can use it, its version as text). Building the engine needs 20.19 or a later 20, or 22.12 and newer."""
    f=node()
    if not f:return False,''
    m=_version(f,os.stat(f).st_mtime_ns)
    if not m:return False,'version unknown'
    v=int(m[1]),int(m[2]);return v[0]==20 and v[1]>=19 or v>=(22,12),m[0]
def gpu():
    """'software' draws without a graphics chip. It is slow and meant for a PC that has none, and for automatic tests."""
    return 'software' if os.environ.get('AI_OFFICE_SOFTWARE')=='1' else 'auto'
@functools.lru_cache(8)
def _stamp(sig):return keyof([[n,digest(ENGINE/n)] for n,_,_ in sig])
def stamp():
    """Identity of the engine build. Part of every shot's cache key, so a changed engine never reuses old frames."""
    if not (ENGINE/'render.mjs').exists():return 'missing'   # need() then names the part before anything is drawn
    fs=[f for f in sorted((ENGINE/'dist').rglob('*')) if f.is_file()]+[ENGINE/'render.mjs']
    return _stamp(tuple((f.relative_to(ENGINE).as_posix(),f.stat().st_mtime_ns,f.stat().st_size) for f in fs))
def version():
    """Fingerprint of the engine's rules. Windows line endings do not make it a different skill."""
    return hashlib.sha256(PATH.read_bytes().replace(b'\r\n',b'\n')).hexdigest() if PATH.exists() else None
def report():
    global CHROME
    rows=[];CHROME=host.chrome()   # a browser installed a moment ago counts
    def add(name,ok,detail,fix='',level='need'):rows.append(dict(name=name,ok=bool(ok),detail=str(detail),fix='' if ok else fix,level=level))
    add('Animation engine',(ENGINE/'dist/index.html').exists() and any((ENGINE/'dist').rglob('*.js')) and (ENGINE/'render.mjs').exists(),ENGINE,f'Build the engine in {ENGINE} (npm run build).')
    add('Engine rules',PATH.exists(),PATH,f'Put the rules file back at {PATH}.')
    add('Playwright',(ENGINE/'node_modules/playwright-core').exists(),ENGINE/'node_modules','Restore the folder node_modules of the engine.')
    good,has=node_version();add('Node.js',good,f'{node()} · {has}' if node() else 'not found','Install Node.js 22.12 or newer from nodejs.org.')
    add('Google Chrome',CHROME.exists(),CHROME,'Install Google Chrome in Applications.')
    add('FFmpeg',host.tool('ffmpeg') and host.tool('ffprobe'),host.tool('ffmpeg') or 'not found','Install FFmpeg.')
    add('Sound',(SOUND/'sounds.py').exists(),SOUND,f'Put the sound folder at {SOUND}.')
    from . import voice
    for v in voice.engines():add(v['name'],v['ok'],v['detail'],v['fix'],v['level'])
    add('Word timing (Whisper)',(MODELS/'whisper/model.bin').exists(),MODELS/'whisper',f'Put the Whisper model at {MODELS/"whisper"}.')
    return dict(name=ENGINE_NAME,path=str(PATH),version=version(),ready=all(r['ok'] for r in rows if r['level']=='need'),items=rows)
def need():
    r=report()
    if not r['ready']:
        miss=[x for x in r['items'] if not x['ok'] and x['level']=='need']
        raise Blocked('Animation needs: '+', '.join(x['name'] for x in miss)+'.',' '.join(x['fix'] for x in miss)+' Your work is saved. Nothing else will be used in its place.')
    return r
