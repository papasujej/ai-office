"""A free model on this computer through Ollama. Only 127.0.0.1 is ever asked, and models that would run in a cloud are left out, so nothing leaves the computer."""
import http.client,socket,urllib.parse
from .core import *
SKIP=re.compile(r'qwen|embed|bge-|minilm|rerank|guard|whisper|ocr|moondream|[:-]cloud$',re.I)   # not made for writing, not on this computer, or an engine the owner does not want here
AWAY=re.compile(r'code|math|medgemma|uncensored',re.I)   # can chat, but only as a last choice
KNOWN=['gemma','mistral','ministral','llama','phi']
SIZES_=(8192,12288,16384,24576,32768,49152)
REPLY=7000   # tokens kept free for the answer
_shown={}
class Slow(Exception):"""Time is up."""
class Down(Exception):"""The connection failed or broke off."""
def loopback(name,default):
    """Tests may point the local writer at a stand-in on this computer. Any other address is ignored."""
    u=urllib.parse.urlsplit(os.environ.get(name) or '');return f'http://{u.netloc}' if u.scheme=='http' and u.hostname=='127.0.0.1' and not u.username else default
def talk(ctx,url,body,headers,line,end,quiet=300):
    """POST and hand over the answer line by line until `line` returns True. Works in its own thread: Stop returns at once and closes the line. Returns status, headers, and the text of an error."""
    box={};done=threading.Event();u=urllib.parse.urlsplit(url);data=json.dumps(body,ensure_ascii=False).encode()
    def work():
        c=None
        try:
            c=http.client.HTTPConnection(u.hostname,u.port,timeout=20);c.connect();box['sock']=c.sock
            if box.get('stop'):return
            c.sock.settimeout(quiet);c.request('POST',u.path,data,{'Content-Type':'application/json',**headers});r=c.getresponse();box.update(status=r.status,headers=r.headers)
            if r.status!=200:box['text']=r.read(200_000).decode('utf-8','replace');return
            for row in r:
                if box.get('stop') or line(row.decode('utf-8','replace').strip()):break
        except (OSError,http.client.HTTPException) as e:box['error']=type(e).__name__
        except Exception as e:box['error']=type(e).__name__
        finally:
            done.set()
            if c:
                with contextlib.suppress(Exception):c.close()
    threading.Thread(target=work,daemon=True).start()
    try:
        while not done.wait(.1):
            ctx.check()
            if time.time()>end:raise Slow()
    finally:
        box['stop']=True
        if not done.is_set() and box.get('sock'):
            with contextlib.suppress(Exception):box['sock'].shutdown(socket.SHUT_RDWR)
    ctx.check()
    if box.get('error'):raise Down(box['error'])
    return box.get('status',0),box.get('headers') or {},box.get('text','')
def in_words(schema):return '\n\nAnswer with one JSON object and nothing else: no introduction, no code fence, no comments. Leave out optional fields that do not apply. It must follow this JSON Schema:\n'+json.dumps(schema,ensure_ascii=False,separators=(',',':'))
def base():return loopback('AI_OFFICE_TEST_OLLAMA','http://127.0.0.1:11434')
def quick(path,body=None,wait=.4):
    """A small question with a small answer. None if nobody answers in time."""
    u=urllib.parse.urlsplit(base());c=http.client.HTTPConnection(u.hostname,u.port,timeout=wait)
    try:
        c.request('GET' if body is None else 'POST',path,None if body is None else json.dumps(body).encode(),{} if body is None else {'Content-Type':'application/json'});r=c.getresponse();d=json.loads(r.read(4_000_000));return d if r.status==200 and isinstance(d,dict) else None
    except (OSError,http.client.HTTPException,ValueError):return None
    finally:c.close()
def billions(m):
    """Size of a model in billions of parameters, from its label or roughly from its file."""
    q=re.fullmatch(r'([\d.]+)\s*([BM])',str((m.get('details') or {}).get('parameter_size') or '').strip(),re.I)
    try:return float(q[1])/(1 if q[2].upper()=='B' else 1000)
    except (TypeError,ValueError):return (m.get('size') or 0)/.62e9
def installed(wait=.4):
    """Chat models on this computer, best first, or None when Ollama is not running."""
    d=quick('/api/tags',wait=wait)
    if d is None:return None
    rows=[]
    for m in d.get('models') or []:
        n=str(m.get('name') or m.get('model') or '');fam=str((m.get('details') or {}).get('family') or '')
        if not n or m.get('remote_host') or m.get('remote_model') or SKIP.search(n+' '+fam) or 'bert' in fam or m.get('capabilities') and 'completion' not in m['capabilities']:continue
        b=billions(m);rows.append(dict(name=n,b=round(b,1),fits=6.5<=b<=15 and (m.get('size') or 0)<=12e9,at=str(m.get('modified_at') or ''),away=bool(AWAY.search(n)),known=next((i for i,k in enumerate(KNOWN) if k in n.lower()),len(KNOWN))))
    rows.sort(key=lambda r:r['at'],reverse=True);return sorted(rows,key=lambda r:(not r['fits'],r['away'],r['known'],abs(r['b']-10)))
def pick(rows,want=''):
    """The chosen model, or the best one that is big enough to write and small enough for an ordinary computer."""
    if want:return next((r['name'] for r in rows if r['name'] in(want,want+':latest')),None)
    return next((r['name'] for r in rows if r['fits']),None)
def show(model):
    if model not in _shown:
        d=quick('/api/show',dict(model=model),3)
        if d is None:return dict(caps=[],room=0)
        _shown[model]=dict(caps=d.get('capabilities') or [],room=next((int(v) for k,v in (d.get('model_info') or {}).items() if k.endswith('.context_length') and isinstance(v,(int,float))),0))
    return _shown[model]
def answer(ctx,system,prompt,schema,model,end):
    """The text of one answer. The shape is enforced by Ollama and also shown to the model, which cannot see it otherwise."""
    info=show(model);text=prompt+in_words(schema)
    need=int(len((system+text).encode())/3.2);top=min(info['room'] or 32768,SIZES_[-1]);room=min(top,next((s for s in SIZES_ if s>=need+REPLY),top))
    if need+2500>room:raise Blocked(f'This step is too long for the local model “{model}”.','Choose a larger local model in Settings, or make a shorter film. Then press Retry.')
    out=[];last={}
    def line(row):
        if not row:return False
        try:d=json.loads(row)
        except ValueError:return False
        if d.get('error'):last['error']=str(d['error']);return True
        out.append((d.get('message') or {}).get('content') or '')
        if d.get('done'):last.update(d);return True
        return False
    body=dict(model=model,stream=True,format=schema,keep_alive=0,truncate=False,shift=False,options=dict(num_ctx=room,num_predict=room-need,temperature=.6),messages=[dict(role='system',content=system),dict(role='user',content=text)])   # keep_alive 0: the memory is needed for the animation. truncate and shift off: an error is better than a silently shortened question
    if 'thinking' in info['caps']:body['think']=False
    try:status,_,err=talk(ctx,base()+'/api/chat',body,{},line,end,quiet=max(1,end-time.time()))
    except Slow:raise Blocked('The local model took too long and was stopped.','Choose a smaller local model in Settings, then press Retry. Finished work is kept.')
    except Down:raise Blocked('Ollama stopped answering.','Start Ollama, then press Retry. Finished work is kept.')
    if status!=200:
        try:err=str(json.loads(err).get('error') or '')
        except (ValueError,AttributeError):err=''
        last['error']=err or f'error {status}'
    if status==404:_shown.pop(model,None);raise Blocked(f'The local model “{model}” is not installed any more.','Choose another one in Settings, then press Retry.')
    if last.get('error'):raise Blocked('The local model could not answer. Ollama says: '+' '.join(last['error'].split())[:240],'Close other large programs or choose a smaller local model in Settings, then press Retry.')
    if not last.get('done'):raise Blocked('Ollama stopped in the middle of an answer.','Press Retry. Finished work is kept.')
    if last.get('done_reason')=='length':raise Blocked('The local model ran out of room before the answer was complete.','Press Retry, or choose a larger local model or a shorter film.')
    return ''.join(out)
