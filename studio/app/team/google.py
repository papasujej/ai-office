"""Google's voices, through the official Gemini API behind Google AI Studio. The only thing in this studio that makes speech.
What is sent: the words to speak, one short direction, the name of the voice and the name of the model. Nothing about the film or its owner."""
import base64,urllib.parse
from concurrent.futures import ThreadPoolExecutor
from .core import *
from . import cloud
MODELS={'gemini-3.8-flash-tts':'Best performance','gemini-3.8-flash-lite-tts':'Lighter and cheaper'};MODEL=next(iter(MODELS))
VOICES=dict(Puck='upbeat',Achird='friendly',Sadachbia='lively',Laomedeia='upbeat',Zubenelgenubi='casual',Fenrir='excitable',Leda='youthful',Zephyr='bright',Autonoe='bright',Aoede='breezy',Callirrhoe='easy-going',Umbriel='easy-going',Sulafat='warm',Vindemiatrix='gentle',Achernar='soft',Enceladus='breathy',Algieba='smooth',Despina='smooth',Gacrux='mature',Algenib='gravelly',Charon='informative',Rasalgethi='informative',Sadaltager='knowledgeable',Schedar='even',Iapetus='clear',Erinome='clear',Kore='firm',Orus='firm',Alnilam='firm',Pulcherrima='forward')
SEEN=DATA/'google.json'   # what this account could use when it was last checked
def ready():return bool(cloud.key('google'))
def body(text,style,voice,model):
    """One request, exactly as the documentation of the Interactions API describes it."""
    part=dict(type='text',text=text.replace('<',' ').replace('>',' '))
    if style:part['annotations']=[dict(type='speech_metadata',style=style)]
    return dict(model=model,input=[dict(type='user_input',content=[part])],response_format=dict(type='audio'),generation_config=dict(speech_config=[dict(voice=voice)]))
def sound(d):
    """The recording inside an answer."""
    for s in d.get('steps') or []:
        for c in (s.get('content') or []) if s.get('type')=='model_output' else []:
            if c.get('type')=='audio' and c.get('data'):
                try:raw=base64.b64decode(c['data'],validate=True)
                except ValueError:continue
                if raw[:4]==b'RIFF' and raw[8:12]==b'WAVE':return raw
    raise Blocked('Google answered without a recording.','Press Retry. If it happens again, change the words or the direction of this line.')
def say(text,style,voice,model=MODEL,check=lambda:None,note=lambda s:None):
    """One reading as the bytes of a WAV file. Stop works while Google is still speaking, and a limit per minute is waited out."""
    def patient(job):
        while not job.done():check();time.sleep(.1)
        return job.result()
    pool=ThreadPoolExecutor(1)
    try:
        for i in range(4):
            try:return sound(patient(pool.submit(cloud.call,'google','/v1beta/interactions',body(text,style,voice,model),timeout=180)))
            except cloud.Refused as e:
                if not e.wait or i==3:raise
                note(f'Google asks for a pause of {round(e.wait)} seconds');end=time.monotonic()+e.wait
                while time.monotonic()<end:check();time.sleep(.2)
    finally:pool.shutdown(wait=False)
def access():
    """Ask Google which voices and models this key can use, and keep the answer for the page. This makes no speech."""
    names,token=[],''
    for _ in range(10):
        d=cloud.call('google','/v1beta/voices?page_size=1000'+('&page_token='+urllib.parse.quote(token) if token else ''),timeout=30);names+=[str(v.get('display_name') or v.get('id') or '') for v in d.get('voices') or []];token=d.get('next_page_token')
        if not token:break
    can={}
    for m in MODELS:
        try:cloud.call('google','/v1beta/models/'+m,timeout=30);can[m]=True
        except cloud.Refused as e:
            if e.code not in(403,404):raise
            can[m]=False
    have={n.lower() for n in names};r=dict(at=time.time(),models=can,voices=[v for v in VOICES if v.lower() in have],listed=len(names));atomic(SEEN,r);return r
def seen():
    with contextlib.suppress(OSError,ValueError):return read(SEEN)
    return None
