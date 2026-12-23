"""Claude over the Messages API, on the user's own Anthropic API key. Standard library only, so nothing else has to be installed. The key is handed in for one request and never kept, logged or shown."""
import base64,http.client,random,socket,ssl,urllib.parse,urllib.request
from .core import *
from . import host
IDS=dict(sonnet='claude-sonnet-5-6',opus='claude-opus-5-6',haiku='claude-haiku-5-5')
VERSION='2026-10-21'
SEARCH=dict(type='web_search_20260318',name='web_search',max_uses=6,allowed_callers=['direct'])   # called directly, so the limit covers the whole answer and no code runs on the way
OPTIONAL=24     # more optional fields than this and the API may refuse to enforce the shape; then it is asked for in words and checked here
TRIES,BACKOFF,QUIET=5,1.0,150   # attempts, seconds before the second one, longest silence on an open line (the API sends a sign of life at least every 30 s)
class Slow(Exception):"""Time is up."""
class Down(Exception):
    """The connection failed or broke off."""
    def __init__(self,why,cert=False):super().__init__(why);self.cert=cert
class Refused(Blocked):"""Anthropic does not accept the key."""
class Shape(Blocked):"""The request itself was not accepted (400)."""

# ---- one request that can be stopped at any moment, shared with local_ai ----
def loopback(name,default):
    """Tests may point a writer at a stand-in on this computer. Any other address is ignored."""
    u=urllib.parse.urlsplit(os.environ.get(name) or '');return f'http://{u.netloc}' if u.scheme=='http' and u.hostname=='127.0.0.1' and not u.username else default
def trust():
    """The certificates this computer trusts, as its own browser does."""
    try:import truststore;return truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    except Exception:return ssl.create_default_context()
def connect(u,wait):
    if u.scheme=='http':return http.client.HTTPConnection(u.hostname,u.port,timeout=wait)   # only ever this computer, so no proxy
    via=None if urllib.request.proxy_bypass(u.hostname) else urllib.request.getproxies().get('https')
    if not via:return http.client.HTTPSConnection(u.hostname,u.port or 443,timeout=wait,context=trust())
    p=urllib.parse.urlsplit(via if '://' in via else 'http://'+via);c=http.client.HTTPSConnection(p.hostname,p.port or 8080,timeout=wait,context=trust());who=f'{urllib.parse.unquote(p.username)}:{urllib.parse.unquote(p.password or "")}' if p.username else ''
    c.set_tunnel(u.hostname,u.port or 443,{'Proxy-Authorization':'Basic '+base64.b64encode(who.encode()).decode()} if who else {});return c
def talk(ctx,url,body,headers,line,end,quiet=QUIET):
    """POST and hand over the answer line by line until `line` returns True. Works in its own thread: Stop returns at once and closes the line. Returns status, headers, and the text of an error."""
    box={};done=threading.Event();u=urllib.parse.urlsplit(url);data=json.dumps(body,ensure_ascii=False).encode()
    def work():
        c=None
        try:
            c=connect(u,20);c.connect();box['sock']=c.sock
            if box.get('stop'):return
            c.sock.settimeout(quiet);c.request('POST',u.path,data,{'Content-Type':'application/json',**headers});r=c.getresponse();box.update(status=r.status,headers=r.headers)
            if r.status!=200:box['text']=r.read(200_000).decode('utf-8','replace');return
            for row in r:
                if box.get('stop') or line(row.decode('utf-8','replace').strip()):break
        except ssl.SSLCertVerificationError:box['error']=('certificate',True)
        except (OSError,http.client.HTTPException) as e:box['error']=(type(e).__name__,False)
        except Exception as e:box['error']=(type(e).__name__,False)   # the name only: a message could repeat a header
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
    if box.get('error'):raise Down(*box['error'])
    return box.get('status',0),box.get('headers') or {},box.get('text','')
def pause(ctx,sec):
    t=time.time()+sec
    while time.time()<t:ctx.check();time.sleep(min(.1,max(0,t-time.time())))

# ---- the shape of the answer ----
def optional(s):
    """How many fields the model may leave out, all levels together."""
    if s.get('type')=='array':return optional(s['items'])
    return sum((k not in s.get('required',[]))+optional(v) for k,v in s.get('properties',{}).items())
def strict(s):
    """The same shape in the words the API can enforce: list lengths move into the description, required fields come first."""
    s=dict(s)
    if s.get('type')=='array':
        lo,hi=s.pop('minItems',0),s.pop('maxItems',0);s['items']=strict(s['items']);say=f'exactly {lo} items' if lo and lo==hi else ', '.join([f'at least {lo}']*(lo>1)+[f'at most {hi}']*(hi>0))
        if lo:s['minItems']=1
        if say:s['description']='; '.join(x for x in(s.get('description'),say) if x)
    elif s.get('type')=='object':
        need=s.get('required',[]);s['properties']={k:strict(v) for k,v in sorted(s['properties'].items(),key=lambda kv:kv[0] not in need)}
    return s
def in_words(schema):return '\n\nAnswer with one JSON object and nothing else: no introduction, no code fence, no comments. Leave out optional fields that do not apply. It must follow this JSON Schema:\n'+json.dumps(schema,ensure_ascii=False,separators=(',',':'))
def media(b):return 'image/png' if b[:4]==b'\x89PNG' else 'image/gif' if b[:3]==b'GIF' else 'image/webp' if b[8:12]==b'WEBP' else 'image/jpeg'

# ---- reading the stream ----
class Reader:
    """Puts the pieces of a streamed message back together, block by block and unchanged, so a paused answer can be sent back as it came."""
    def __init__(self):self.blocks={};self.parts={};self.stop=None;self.detail=None;self.usage={};self.over=False;self.error=None
    def line(self,row):
        if not row.startswith('data:'):return False
        try:e=json.loads(row[5:])
        except ValueError:return False
        t=e.get('type');i=e.get('index')
        if t=='message_start':self.usage.update({k:v for k,v in ((e.get('message') or {}).get('usage') or {}).items() if v is not None})
        elif t=='content_block_start':self.blocks[i]=dict(e['content_block'])
        elif t=='content_block_delta' and i in self.blocks:
            d=e['delta'];b=self.blocks[i];k=d.get('type')
            if k=='text_delta':b['text']=b.get('text','')+d['text']
            elif k=='thinking_delta':b['thinking']=b.get('thinking','')+d['thinking']
            elif k=='signature_delta':b['signature']=d['signature']
            elif k=='citations_delta':b['citations']=(b.get('citations') or [])+[d['citation']]
            elif k=='input_json_delta':self.parts[i]=self.parts.get(i,'')+d['partial_json']
        elif t=='content_block_stop' and self.parts.get(i):
            with contextlib.suppress(ValueError):self.blocks[i]['input']=json.loads(self.parts[i])
        elif t=='message_delta':
            d=e.get('delta') or {};self.stop=d.get('stop_reason') or self.stop;self.detail=d.get('stop_details') or self.detail;self.usage.update({k:v for k,v in (e.get('usage') or {}).items() if v is not None})
        elif t=='message_stop':self.over=True;return True
        elif t=='error':self.error=e.get('error') or {};return True
        return False
    @property
    def content(self):return [self.blocks[i] for i in sorted(self.blocks)]
    def text(self):
        """What was written after the last search: that is the answer, anything before is chatter around it."""
        out=[]
        for b in self.content:
            if b.get('type')=='text':out.append(b.get('text',''))
            elif b.get('type') not in('thinking','redacted_thinking'):out=[]
        return ''.join(out)
EVENTS=dict(overloaded_error=529,api_error=500,timeout_error=504,rate_limit_error=429,authentication_error=401,billing_error=402,permission_error=403,not_found_error=404)
def stopped(status,err,key):
    """An error from Anthropic in plain words."""
    say=' '.join(str(err.get('message') or '').replace(key,'(key)').split())[:240];kind=err.get('type');code=(err.get('details') or {}).get('error_code');say=say and ' Anthropic says: '+say.rstrip('.')+'.'
    if status==401:return Refused('Anthropic did not accept the saved API key.',f'Double-click “{host.KEYFILE}” in the AI Office folder and paste a working key. Then press Retry.')
    if status==402 or kind=='billing_error' or code=='enforced_spend_limit_reached' or status in(400,403) and re.search(r'\b(?:credit|billing|spend|usage limits?)\b',say.lower()):return Blocked('Your Anthropic account has no credit left or has reached a limit.'+say,'Check your credit and limits at platform.claude.com, then press Retry. Finished work is kept.')
    if status==403:return Blocked('Your Anthropic account does not allow this request.'+say,'Check what this key may use at platform.claude.com, then press Retry.')
    if status==404:return Blocked('This key cannot use the chosen Claude model.'+say,'Choose another model in Settings, then press Retry.')
    if status==413:return Blocked('The request was too large for Claude.','Use a shorter script or a smaller reference, then press Retry.')
    if status==429:return Blocked('Anthropic is limiting how much this key may ask right now.'+say,'Wait a few minutes, then press Retry. Finished work is kept.')
    if status>=500 or status==408:return Blocked('Anthropic is busy or has a problem right now.','Wait a few minutes, then press Retry. Finished work is kept.')
    return Shape('Anthropic did not accept the request.'+say,'Press Retry. If it happens again, choose another model in Settings.')
def message(ctx,key,body,end):
    """One finished message. Short trouble is waited out, everything else ends in plain words."""
    if not re.fullmatch('[!-~]{4,1000}',key or ''):raise stopped(401,{},'-')   # a header must never carry anything else
    base=loopback('AI_OFFICE_TEST_ANTHROPIC','https://api.anthropic.com');head={'x-api-key':key,'anthropic-version':VERSION,'Accept':'text/event-stream','User-Agent':'ai-office'}
    for n in range(TRIES):
        r=Reader();wait=BACKOFF*2**n*random.uniform(.8,1.2)
        try:status,heads,text=talk(ctx,base+'/v1/messages',dict(body,stream=True),head,r.line,end)
        except Slow:raise Blocked('Claude took too long and was stopped.','Press Retry. Finished work is kept.')
        except Down as e:
            if e.cert:raise Blocked('A safe connection to Anthropic was not possible, because its certificate could not be checked.','Check the date and time of this computer, and any security software that filters the internet. Then press Retry.')
            if n>=2 or time.time()+wait>end:raise Blocked('Anthropic could not be reached.','Check your internet connection, then press Retry. Finished work is kept.')
            pause(ctx,wait);continue
        if status==200 and r.over and not r.error:return r
        if status==200 and not r.error:status,err=500,{}   # the line went dead halfway
        elif status==200:err=r.error;status=EVENTS.get(err.get('type'),400)
        else:
            try:err=json.loads(text).get('error') or {}
            except (ValueError,AttributeError):err={}
            if not isinstance(err,dict):err={}
        hint=str(heads.get('x-should-retry') or '').lower();again=hint=='true' or hint!='false' and (status in(408,409,429) or status>=500)
        if (err.get('details') or {}).get('error_code')=='enforced_spend_limit_reached':again=False
        with contextlib.suppress(ValueError,TypeError):wait=max(0,float(heads.get('retry-after')))
        if not again or n==TRIES-1 or wait>120 or time.time()+wait>end:raise stopped(status,err,key)
        pause(ctx,wait)
def answer(ctx,key,system,prompt,schema,pics=(),search=False,model='sonnet',end=0,spent=lambda u:None):
    """The text of one answer that should be JSON of the given shape. '' means: nothing usable, ask again."""
    exact=optional(schema)<=OPTIONAL
    while True:
        content=[b for name,data in pics for b in(dict(type='text',text=f'Picture {name}:'),dict(type='image',source=dict(type='base64',media_type=media(data),data=base64.b64encode(data).decode())))]+[dict(type='text',text=prompt if exact else prompt+in_words(schema))]
        body=dict(model=IDS.get(model,model),max_tokens=32000 if exact else 64000,system=system,messages=[dict(role='user',content=content)],output_config=dict(effort='medium',**({'format':dict(type='json_schema',schema=strict(schema))} if exact else {})))
        if search:body['tools']=[SEARCH]
        try:
            for _ in range(5):
                r=message(ctx,key,body,end);spent(r.usage)
                if r.stop!='pause_turn':break
                body['messages']=body['messages']+[dict(role='assistant',content=r.content)]   # a long search pauses; sent back unchanged it goes on
            break
        except Shape:
            if not exact:raise
            exact=False   # the shape could not be enforced: ask in words instead, it is checked here either way
    if r.stop=='refusal':
        why=' '.join(str((r.detail or {}).get('explanation') or '').split())[:240];raise Blocked('Claude declined to write this.'+(' '+why if why else ''),'Change the topic or the wording, then press Retry.')
    if r.stop in('max_tokens','model_context_window_exceeded'):raise Blocked('Claude ran out of room before the answer was complete.','Press Retry. If it happens again, choose a shorter film or a shorter script.')
    if r.stop=='pause_turn':raise Blocked('The search took too many rounds and was stopped.','Press Retry.')
    return r.text() if r.stop=='end_turn' else ''
