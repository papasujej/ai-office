"""Skill readiness. The cartoon skill is the only animation path, so anything missing here blocks animation and nothing replaces it."""
import functools,os
from .core import *
NAME='ink_cartoon_explainer'
PATH=Path(os.environ.get('AI_OFFICE_SKILL') or REPO/'.claude/skills'/NAME/'SKILL.md')
TESTED='15fd99d1cb7bb0c596c59e6b3528097a8c286ee5127485078461bf340b05fefe'
CHROME=host.chrome()
MODELS=ROOT/'models'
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
    fs=[f for f in sorted((ENGINE/'dist').rglob('*')) if f.is_file()]+[ENGINE/'render.mjs']
    return _stamp(tuple((f.relative_to(ENGINE).as_posix(),f.stat().st_mtime_ns,f.stat().st_size) for f in fs))
def version():
    """Fingerprint of the skill's text. Windows line endings do not make it a different skill."""
    return hashlib.sha256(PATH.read_bytes().replace(b'\r\n',b'\n')).hexdigest() if PATH.exists() else None
def report():
    global CHROME
    rows=[];CHROME=host.chrome();again=f'Run “{host.SETUP}” again.'   # a browser installed a moment ago counts
    def add(name,ok,detail,fix='',level='need'):rows.append(dict(name=name,ok=bool(ok),detail=detail,fix='' if ok else fix,level=level))
    v=version()
    add('Cartoon skill',v,f'{PATH}'+(' · changed since it was last tested' if v and v!=TESTED else ''),f'Put the skill file back at {PATH}. A fresh copy of AI Office has it. Then press Retry.')
    built=(ENGINE/'dist/index.html').exists() and any((ENGINE/'dist').rglob('*.js')) and (ENGINE/'render.mjs').exists() and (ENGINE/'vocabulary.json').exists()
    add('Animation engine built from the skill',built,'studio/engine',again)
    add('Three.js and Playwright',(ENGINE/'node_modules/three').exists() and (ENGINE/'node_modules/playwright-core').exists(),'studio/engine/node_modules',again)
    good,has=node_version();add('Node.js',good,f'{node()} · {has}' if node() else 'not found',(f'Node.js {has} is too old. ' if has[:1].isdigit() else '')+f'Install Node.js 22.12 or newer from nodejs.org, then run “{host.SETUP}” again.')
    add('Google Chrome or Microsoft Edge' if host.WIN else 'Google Chrome',CHROME.exists(),str(CHROME),'Install Google Chrome from google.com/chrome.' if host.WIN else 'Install Google Chrome in Applications.')
    add('FFmpeg',host.tool('ffmpeg') and host.tool('ffprobe'),host.tool('ffmpeg') or 'not found',f'Install FFmpeg, or run “{host.SETUP}” again.')
    add('Local voice (Kokoro)',(MODELS/'kokoro/kokoro-v1.0.onnx').exists() and (MODELS/'kokoro/voices-v1.0.bin').exists(),'studio/models/kokoro',again)
    add('Word timing (Whisper)',(MODELS/'whisper/model.bin').exists(),'studio/models/whisper',again)
    from . import voice
    if voice.POSSIBLE:add('Narrator voice (Qwen3-TTS)',voice.installed(),'studio/models/qwen-tts',f'{again[:-1]} and say yes to the narrator. Until then, films use one of the other voices.','voice')
    return dict(name=NAME,path=str(PATH),version=v,tested=v==TESTED,ready=all(r['ok'] for r in rows if r['level']=='need'),items=rows)
def need():
    r=report()
    if not r['ready']:
        miss=[x for x in r['items'] if not x['ok'] and x['level']=='need']
        raise Blocked('Animation needs: '+', '.join(x['name'] for x in miss)+'.',' '.join(x['fix'] for x in miss)+' Your work is saved. Nothing else will be used in its place.')
    return r
