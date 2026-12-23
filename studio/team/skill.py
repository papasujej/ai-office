"""Skill readiness. The cartoon skill is the only animation path, so anything missing here blocks animation and nothing replaces it."""
import functools,os,shutil
from .core import *
NAME='ink_cartoon_explainer'
PATH=Path(os.environ.get('AI_OFFICE_SKILL') or REPO/'.claude/skills'/NAME/'SKILL.md')
TESTED='15fd99d1cb7bb0c596c59e6b3528097a8c286ee5127485078461bf340b05fefe'
CHROME=Path(os.environ.get('AI_OFFICE_CHROME') or '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
MODELS=ROOT/'models'
def node():return shutil.which('node')
@functools.lru_cache(8)
def _stamp(sig):return keyof([[n,digest(ENGINE/n)] for n,_,_ in sig])
def stamp():
    """Identity of the engine build. Part of every shot's cache key, so a changed engine never reuses old frames."""
    fs=[f for f in sorted((ENGINE/'dist').rglob('*')) if f.is_file()]+[ENGINE/'render.mjs']
    return _stamp(tuple((str(f.relative_to(ENGINE)),f.stat().st_mtime_ns,f.stat().st_size) for f in fs))
def version():return digest(PATH) if PATH.exists() else None
def report():
    rows=[]
    def add(name,ok,detail,fix='',level='need'):rows.append(dict(name=name,ok=bool(ok),detail=detail,fix='' if ok else fix,level=level))
    v=version()
    add('Cartoon skill',v,f'{PATH}'+(' · changed since it was last tested' if v and v!=TESTED else ''),f'Put the skill file back at {PATH}. A fresh copy of AI Office has it. Then press Retry.')
    built=(ENGINE/'dist/index.html').exists() and any((ENGINE/'dist').rglob('*.js')) and (ENGINE/'render.mjs').exists() and (ENGINE/'vocabulary.json').exists()
    add('Animation engine built from the skill',built,'studio/engine',f'Run Set up AI Office again, or rebuild it: cd "{ENGINE}" && node node_modules/vite/bin/vite.js build')
    add('Three.js and Playwright',(ENGINE/'node_modules/three').exists() and (ENGINE/'node_modules/playwright-core').exists(),'studio/engine/node_modules','Run Set up AI Office again.')
    add('Node.js',node(),node() or 'not found','Install Node.js 18 or newer.')
    add('Google Chrome',CHROME.exists(),str(CHROME),'Install Google Chrome in Applications.')
    add('FFmpeg',shutil.which('ffmpeg') and shutil.which('ffprobe'),shutil.which('ffmpeg') or 'not found','Install FFmpeg.')
    add('Local voice (Kokoro)',(MODELS/'kokoro/kokoro-v1.0.onnx').exists() and (MODELS/'kokoro/voices-v1.0.bin').exists(),'studio/models/kokoro','Run Set up AI Office again.')
    add('Word timing (Whisper)',(MODELS/'whisper/model.bin').exists(),'studio/models/whisper','Run Set up AI Office again.')
    from .voice import installed
    add('Narrator voice (Qwen3-TTS)',installed(),'studio/models/qwen-tts','Run Set up AI Office again and say yes to the narrator. Until then, choose another voice under Cast.','voice')
    return dict(name=NAME,path=str(PATH),version=v,tested=v==TESTED,ready=all(r['ok'] for r in rows if r['level']=='need'),items=rows)
def need():
    r=report()
    if not r['ready']:
        miss=[x for x in r['items'] if not x['ok'] and x['level']=='need']
        raise Blocked('Animation needs: '+', '.join(x['name'] for x in miss)+'.',' '.join(x['fix'] for x in miss)+' Your work is saved. Nothing else will be used in its place.')
    return r
