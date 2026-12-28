"""The two outside services this studio may talk to: Google's Gemini API for speech and Anthropic's API for direction. Keys stay on this computer, in the macOS Keychain, the Windows Credential Manager or the environment. No page, project, log or message ever holds one."""
import ctypes,urllib.error,urllib.request
from ctypes import wintypes
from .core import *
SERVICES=dict(
 google=dict(name='Google AI Studio',item='ai-office-gemini',env=('GEMINI_API_KEY','GOOGLE_API_KEY'),base='https://generativelanguage.googleapis.com',where='https://aistudio.google.com/apikey',test='AI_OFFICE_GOOGLE_URL'),
 anthropic=dict(name='the Anthropic API',item='ai-office-anthropic',env=('ANTHROPIC_API_KEY',),base='https://api.anthropic.com',where='https://platform.claude.com/settings/keys',test='AI_OFFICE_ANTHROPIC_URL'))
_keys={}
class Refused(Blocked):
    """The service answered, and the answer was no."""
    def __init__(self,text,fix,code=0,kind='',wait=0):super().__init__(text,fix);self.code=code;self.kind=kind;self.wait=wait   # wait: seconds after which asking again can help, or 0
def base(s):
    """A test may point a service at a stand-in on this computer, and nowhere else: a key never travels to another address."""
    x=os.environ.get(SERVICES[s]['test'],'')
    return x if re.fullmatch(r'http://127\.0\.0\.1:\d+',x) else SERVICES[s]['base']
def testing(s):return base(s)!=SERVICES[s]['base']
def key(s,fresh=False):
    """The key, or an empty string. Asked once every minute at most, so a key added later is found without a restart."""
    at,k=_keys.get(s,(0,''))
    if not fresh and time.time()-at<(600 if k else 60):return k
    q=SERVICES[s];k='stand-in' if testing(s) else next((os.environ[n].strip() for n in q['env'] if os.environ.get(n,'').strip()),'')
    if not k:
        with contextlib.suppress(OSError,subprocess.TimeoutExpired):k=_stored(q['item'])
    _keys[s]=(time.time(),k);return k
class _Credential(ctypes.Structure):
    _fields_=[('Flags',wintypes.DWORD),('Type',wintypes.DWORD),('TargetName',wintypes.LPWSTR),('Comment',wintypes.LPWSTR),('LastWritten',wintypes.FILETIME),('CredentialBlobSize',wintypes.DWORD),('CredentialBlob',ctypes.POINTER(ctypes.c_ubyte)),('Persist',wintypes.DWORD),('AttributeCount',wintypes.DWORD),('Attributes',ctypes.c_void_p),('TargetAlias',wintypes.LPWSTR),('UserName',wintypes.LPWSTR)]
def _vault():
    """The Windows Credential Manager."""
    d=ctypes.WinDLL('advapi32',use_last_error=True);C=ctypes.POINTER(_Credential)
    for f,args,res in((d.CredReadW,[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD,ctypes.POINTER(C)],wintypes.BOOL),(d.CredWriteW,[C,wintypes.DWORD],wintypes.BOOL),(d.CredFree,[ctypes.c_void_p],None)):f.argtypes=args;f.restype=res
    return d
def _security(*args,stdin=None):return subprocess.run(['/usr/bin/security',*args],input=stdin,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=10)
def _stored(item):
    if not host.WIN:
        r=_security('find-generic-password','-s',item,'-w');return r.stdout.strip() if r.returncode==0 else ''
    d=_vault();p=ctypes.POINTER(_Credential)()
    if not d.CredReadW(item,1,0,ctypes.byref(p)):return ''   # 1: CRED_TYPE_GENERIC
    try:c=p.contents;return ctypes.string_at(c.CredentialBlob,c.CredentialBlobSize).decode('utf-16-le',errors='replace').strip()
    finally:d.CredFree(p)
def save(s,k):
    """Keep a key for this user of this computer. It never appears in a file, a log or an argument list."""
    item=SERVICES[s]['item'];k=str(k or '').strip()
    if not re.fullmatch(r'[\w.~+/=-]{20,1000}',k,re.A):raise ValueError('That does not look like a key. Copy the whole key and paste it again.')
    if host.WIN:
        b=k.encode('utf-16-le');blob=(ctypes.c_ubyte*len(b)).from_buffer_copy(b);c=_Credential(Type=1,TargetName=item,CredentialBlobSize=len(b),CredentialBlob=ctypes.cast(blob,ctypes.POINTER(ctypes.c_ubyte)),Persist=2,UserName='ai-office')   # 2: stays on this computer
        if not _vault().CredWriteW(ctypes.byref(c),0):raise OSError(f'Windows did not save the key (error {ctypes.get_last_error()}).')
    else:_security('-i',stdin=f'add-generic-password -U -a ai-office -s {item} -w "{k}"\n')   # read from stdin, so other programs cannot see it
    _keys.pop(s,None)
    if _stored(item)!=k:raise OSError('The key could not be saved. Unlock this computer and try again.')
def setup(s):
    """How the owner adds a key. It is typed without being shown, and goes straight to the system's own safe place for passwords."""
    q=SERVICES[s];return dict(where=q['where'],how=f'Then double-click “{host.KEYFILE}” in the AI Office folder and paste the key there.',command='')
def steps(s):x=setup(s);return ' '.join(t for t in(x['how'],x['command']) if t)
def missing(s):
    return Refused(f'{SERVICES[s]["name"][0].upper()+SERVICES[s]["name"][1:]} has no key on {host.HERE}.',f'Make a key at {SERVICES[s]["where"]}. {steps(s)} Then press Retry.',401,'no_key')
def clean(s,text):
    k=_keys.get(s,(0,''))[1];text=' '.join(str(text or '').split());return (text.replace(k,'…') if len(k)>8 else text)[:300]
def _why(s,e):
    """The service's own words, made safe to show, with what to do about it."""
    raw=b''
    with contextlib.suppress(OSError):raw=e.read(20000)
    try:d=json.loads(raw)
    except ValueError:d={}
    d=d[0] if isinstance(d,list) and d else d;x=d.get('error') if isinstance(d,dict) else None;x=x if isinstance(x,dict) else {}
    kind=str(x.get('type') or x.get('status') or x.get('code') or '');text=clean(s,x.get('message') or e.reason);n=SERVICES[s]['name'];say=lambda a,b,w=0:Refused(a,b,e.code,kind,w)
    if e.code==401 or (e.code==400 and 'api key' in text.lower()):
        _keys.pop(s,None);return say(f'{n} did not accept the key.',f'Make a new key at {SERVICES[s]["where"]} and store it in place of the old one. {steps(s)} Then press Retry.')   # and that key is found at the next try
    if e.code==402:return say(f'{n} needs payment details or credit. {text}','This studio never turns on billing. Decide that on the service’s own page.')
    if e.code==403:return say(f'This key may not do that at {n}. {text}','Check the key’s project and restrictions on the service’s own page.')
    if e.code==404:return say(f'{n} does not offer that to this key. {text}','Nothing else was used in its place.')
    if e.code==429:
        t=raw.decode('utf-8','replace');m=re.search(r'"retryDelay"\s*:\s*"([\d.]+)s"',t) or re.fullmatch(r'()?([\d.]+)',(e.headers or {}).get('retry-after') or '');wait=float(m[m.lastindex]) if m else 0
        daily=re.search(r'per.?day|daily',t,re.I);return say(f'{n} has reached its {"daily " if daily else ""}limit. {text}',('The limit starts again tomorrow.' if daily else 'Wait a few minutes.')+' Then press Retry. Finished work is kept, and nothing is recorded twice.',0 if daily or not 0<wait<=70 else wait+1)
    if e.code>=500:return say(f'{n} is having trouble. {text}','Press Retry in a few minutes. Finished work is kept.')
    return say(f'{n} refused the request. {text}','Press Retry. If it happens again, the text above says what is wrong.')
def call(s,path,body=None,headers={},timeout=120,open_=False,tries=3):
    """One request. A busy service is asked again twice. Returns the answer as a dictionary, or the open reply for reading as it arrives."""
    k=key(s)
    if not k:raise missing(s)
    auth={'x-goog-api-key':k} if s=='google' else {'x-api-key':k,'anthropic-version':'2026-10-21'}
    for i in range(tries):
        r=urllib.request.Request(base(s)+path,data=None if body is None else json.dumps(body).encode(),headers={'Content-Type':'application/json','User-Agent':'ai-office',**auth,**headers})
        try:
            f=urllib.request.build_opener(_Stay).open(r,timeout=timeout)
            if open_:return f
            with f:return json.loads(f.read())
        except urllib.error.HTTPError as e:
            why=_why(s,e)
            if e.code not in(500,502,503,504,529) or i==tries-1:raise why from None
        except (urllib.error.URLError,TimeoutError,ConnectionError) as e:
            if i==tries-1:raise Refused(f'{SERVICES[s]["name"][0].upper()+SERVICES[s]["name"][1:]} could not be reached.','Check your internet connection, then press Retry.') from None
        except ValueError:raise Refused(f'{SERVICES[s]["name"][0].upper()+SERVICES[s]["name"][1:]} sent an answer that could not be read.','Press Retry.') from None
        time.sleep(0 if testing(s) else 2*(i+1))
class _Stay(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a):return None   # a redirect would carry the key to another address
