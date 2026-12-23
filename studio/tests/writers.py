"""The writers, without any outside connection: stand-ins for Anthropic and Ollama on 127.0.0.1, a made-up key, and a temporary data folder. About fifteen seconds."""
import base64,http.server,io,json,os,socketserver,sys,threading,time
from contextlib import redirect_stderr,redirect_stdout
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from tests.common import isolate,ok,refused,done,port
KEY='sk-test-made-up-key-7391'
class Stand(socketserver.ThreadingMixIn,http.server.HTTPServer):
    """A server that plays a list of answers and remembers what it was asked."""
    daemon_threads=True
    def __init__(self):self.plays=[];self.seen=[];self.gets={};self.cut=0;super().__init__(('127.0.0.1',0),Hand);threading.Thread(target=self.serve_forever,daemon=True).start()
    def handle_error(self,*a):pass
    @property
    def url(self):return f'http://127.0.0.1:{self.server_address[1]}'
    def play(self,*rows):self.plays=list(rows);self.seen=[];self.cut=0
class Hand(http.server.BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(self,*a):pass
    def send(self,code,body,kind='application/json',**heads):
        b=body if isinstance(body,bytes) else json.dumps(body).encode();self.send_response(code);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(b)))
        for k,v in heads.items():self.send_header(k.replace('_','-'),str(v))
        self.end_headers();self.wfile.write(b)
    def do_GET(self):
        d=self.server.gets.get(self.path)
        if callable(d):d=d()
        self.send(200 if d is not None else 404,d if d is not None else {})
    def do_POST(self):
        body=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        if self.path in self.server.gets:return self.send(200,self.server.gets[self.path])
        self.server.seen.append(dict(path=self.path,heads=dict(self.headers),body=body,at=time.time()));p=self.server.plays.pop(0) if self.server.plays else dict(code=500,body={})
        if 'code' in p:return self.send(p['code'],p['body'],**p.get('heads',{}))
        self.send_response(200);self.send_header('Content-Type',p['kind']);self.send_header('Transfer-Encoding','chunked');self.end_headers()
        try:
            for row in p['rows']:
                if isinstance(row,(int,float)):
                    for _ in range(int(row*20)):self.push(b': wait\n\n' if 'event' in p['kind'] else b'\n');time.sleep(.05)
                else:self.push(row)
            self.wfile.write(b'0\r\n\r\n')
        except OSError:self.server.cut+=1
    def push(self,b):self.wfile.write(f'{len(b):x}\r\n'.encode()+b+b'\r\n');self.wfile.flush()
def sse(*blocks,stop='end_turn',use=(100,20),wait=0,detail=None,end=True):
    """A streamed Claude message: text in two pieces, everything else whole."""
    ev=lambda d:f'event: {d["type"]}\ndata: {json.dumps(d)}\n\n'.encode();rows=[ev(dict(type='message_start',message=dict(id='m',role='assistant',content=[],usage=dict(input_tokens=use[0],output_tokens=1)))),ev(dict(type='ping')),ev(dict(type='something_new'))]
    if wait:rows.append(wait)
    for i,b in enumerate(blocks):
        if isinstance(b,str):
            rows.append(ev(dict(type='content_block_start',index=i,content_block=dict(type='text',text=''))));n=len(b)//2;rows+=[ev(dict(type='content_block_delta',index=i,delta=dict(type='text_delta',text=x))) for x in(b[:n],b[n:])]
        elif b['type']=='thinking':rows+=[ev(dict(type='content_block_start',index=i,content_block=dict(type='thinking',thinking='',signature=''))),ev(dict(type='content_block_delta',index=i,delta=dict(type='signature_delta',signature=b['signature'])))]
        elif b['type']=='server_tool_use':rows+=[ev(dict(type='content_block_start',index=i,content_block=dict(b,input={})))]+[ev(dict(type='content_block_delta',index=i,delta=dict(type='input_json_delta',partial_json=x))) for x in(json.dumps(b['input'])[:5],json.dumps(b['input'])[5:])]
        else:rows.append(ev(dict(type='content_block_start',index=i,content_block=b)))
        rows.append(ev(dict(type='content_block_stop',index=i)))
    if end:rows+=[ev(dict(type='message_delta',delta=dict(stop_reason=stop,**({'stop_details':detail} if detail else {})),usage=dict(output_tokens=use[1]))),ev(dict(type='message_stop'))]
    return dict(kind='text/event-stream',rows=rows)
def bad(code,kind='invalid_request_error',say='No.',error_code=None,**heads):return dict(code=code,body=dict(type='error',error=dict(type=kind,message=say,**({'details':dict(error_code=error_code)} if error_code else {}))),heads=heads)
def nd(text,wait=0,**end):return dict(kind='application/x-ndjson',rows=([wait] if wait else [])+[json.dumps(dict(message=dict(role='assistant',content=x),done=False)).encode()+b'\n' for x in(text[:7],text[7:])]+[json.dumps(dict(message=dict(content=''),done=True,**{'done_reason':'stop','prompt_eval_count':50,'eval_count':9,**end})).encode()+b'\n'])
A,L=Stand(),Stand()
d=isolate('writers',AI_OFFICE_TEST_ANTHROPIC=A.url,AI_OFFICE_TEST_OLLAMA=L.url,ANTHROPIC_API_KEY='left-over-from-another-tool')
from team import brain,cast,claude_api,host,ideas,local_ai,storyboard
from team.core import SCHEMA,Bad,Blocked,Cancelled,Ctx,DATA,store
from team.room import E,INT,NUM,O,S,YES
from team.room import L as many
saved=[''];host.secret_get=lambda *a:saved[0];claude_api.BACKOFF=.05   # the real key store is never touched
store.save(dict(id='a'*16,schema=SCHEMA,title='Test',brief={},events=[]));ctx=Ctx('a'*16,{});out=io.StringIO();told=[]
SHAPE=O('title mood rows',title=S('two words'),mood=E(['calm','very odd']),rows=many(O('*',n=INT()),2,3),size=NUM())
GOOD=dict(title='Night lamp',mood='calm',rows=[dict(n=1),dict(n=2)]);TEXT=json.dumps(GOOD)
def ask(**k):
    with redirect_stdout(out),redirect_stderr(out):return brain.ask(k.pop('ctx',ctx),'Tester','You are a tester.',k.pop('prompt','Go.'),k.pop('schema',SHAPE),**k)
def stops(name,word,fix='',**k):
    try:ask(**k)
    except Blocked as e:told.append(str(e)+e.fix);return ok(name,word.lower() in str(e).lower() and fix.lower() in e.fix.lower(),f'{e} | {e.fix}'[:200])
    return ok(name,False,'it was accepted')
def use(key=KEY,**kw):saved[0]=key;brain.configure(**{'writer':'auto','local_model':'','model':'sonnet',**kw});brain._seen.update(at=0,bad=None);local_ai._shown.clear();return brain.status()
def model(name,b,at='2026-06-01',**k):return dict(name=name,model=name,modified_at=at,size=int(b*.62e9),details=dict(family=k.pop('family','x'),parameter_size=f'{b}B'),**k)

# settings
f=DATA/'settings.json';f.write_text(json.dumps(dict(claude=False,model='opus',look=False)),encoding='utf-8');s=brain.settings();ok('Old settings still load, and Claude switched off means the built-in storyteller',s==dict(writer='builtin',model='opus',look=False,local_model=''),s)
f.write_text(json.dumps(dict(claude=True,model='haiku')),encoding='utf-8');ok('Claude switched on in an old file means automatic',brain.settings()['writer']=='auto' and brain.settings()['model']=='haiku')
f.write_text(json.dumps(dict(writer='nobody',model=3,junk=1)),encoding='utf-8');ok('Nonsense in the file is ignored',brain.settings()==brain.DEFAULT);f.write_text('{broken',encoding='utf-8');ok('A broken file does not stop the app',brain.settings()==brain.DEFAULT)
ok('configure(claude=False) still works',brain.configure(claude=False)['writer']=='builtin');brain.configure(claude=True)
for k in(dict(writer='x'),dict(model='gpt'),dict(look=1),dict(local_model='a b\n'),dict(key='x')):refused(f'Refuses {k}',lambda:brain.configure(**k),Bad)

# who writes
st=use('');ok('No key and no Ollama: the built-in storyteller',(st['writer'],st['ready'],brain.ready())==('builtin',False,False) and 'key' in st['fix'].lower());stops('Then a question to a model is refused clearly','needs claude or a local model')
CLOUD=[model('huge:480b-cloud',480),model('far:9b',9,remote_host='https://ollama.com:443',remote_model='far')];ODD=[model('nomic-embed-text:latest',.137,family='nomic-bert'),model('tiny:1b',1.2)]
L.gets['/api/tags']=dict(models=CLOUD+ODD);st=use('');ok('Cloud, embedding and tiny models are never chosen by themselves',st['writer']=='builtin' and st['local']['models']==['tiny:1b'],st['local'])
L.gets['/api/tags']=dict(models=CLOUD+ODD+[model('coder-thing:7b',7),model('qwen9:8b',8),model('gemma7:27b',27),model('other:12b',12)]);L.gets['/api/show']=dict(capabilities=['completion','vision','thinking'],model_info={'x.context_length':32768})
st=use('');ok('No key, Ollama with a suitable model: the local model',(st['writer'],st['ready'],st['model'])==('local',True,'qwen9:8b'),st['local']['models'])
st=use();ok('With a key: Claude first',(st['writer'],st['ready'],st['model'])==('claude',True,'sonnet') and st['local']['ready'] and brain.can_search() and brain.can_see())
st=use('',writer='claude');ok('Claude chosen without a key is not ready and says why',(st['writer'],st['ready'])==('claude',False) and 'key' in st['why'].lower());stops('A question then names the key file','no claude api key',host.KEYFILE)
st=use(writer='local',local_model='gemma7:27b');ok('A local model can be chosen by hand',(st['writer'],st['model'])==('local','gemma7:27b'));st=use(writer='local',local_model='gone:7b');ok('A missing local model is named',not st['ready'] and 'gone:7b' in st['why'])
ok('Built-in stays built-in, key or not',use(writer='builtin')['writer']=='builtin' and not brain.ready())
quiet=claude_api.loopback('NOPE','x')=='x'
for u in('http://example.com:80','https://127.0.0.1','http://127.0.0.1.evil.com','http://a@127.0.0.1:1'):os.environ['X_T']=u;quiet=quiet and claude_api.loopback('X_T','x')=='x'
ok('The test address can only be this computer',quiet)
hang=port()
import socket
sock=socket.socket();sock.bind(('127.0.0.1',hang));sock.listen(8);os.environ['AI_OFFICE_TEST_OLLAMA']=f'http://127.0.0.1:{hang}';brain._seen['at']=0;t=time.time();st=brain.status();ok('A silent Ollama does not slow the page',time.time()-t<.8 and not st['local']['ready'],f'{time.time()-t:.2f} s');t=time.time();brain.status();ok('The next look costs nothing',time.time()-t<.02);sock.close();os.environ['AI_OFFICE_TEST_OLLAMA']=L.url

# Claude
use();A.play(sse(dict(type='thinking',thinking='',signature='s'),TEXT));r,sec=ask();q=A.seen[0];b=q['body']
ok('Claude answers',r==GOOD and isinstance(sec,float),r)
ok('Asked over the Messages API with the saved key only',q['path']=='/v1/messages' and q['heads'].get('x-api-key')==KEY and q['heads'].get('anthropic-version')=='2026-10-21' and 'left-over' not in json.dumps(q))
sch=b['output_config']['format']['schema'];ok('The shape is one the API accepts',sch['properties']['rows']['minItems']==1 and 'maxItems' not in json.dumps(sch) and 'at least 2, at most 3' in sch['properties']['rows']['description'] and list(sch['properties'])[-1]=='size' and not {'temperature','top_p','thinking'}&set(b),sch['properties']['rows'])
ok('Tokens are counted',store.load(ctx.pid)['usage']==dict(calls=1,read=100,wrote=20),store.load(ctx.pid)['usage'])
for m,i in(('opus','claude-opus-5-6'),('haiku','claude-haiku-5-5'),('sonnet','claude-sonnet-5-6')):
    use(model=m);A.play(sse(TEXT));ask();ok(f'{m} is {i}',A.seen[0]['body']['model']==i)
A.play(sse('{"title": "Night'),sse(TEXT));r,_=ask();ok('Broken JSON is sent back once and put right',r==GOOD and len(A.seen)==2 and 'wrong form' in json.dumps(A.seen[1]['body']['messages']) and '{\\"title' in json.dumps(json.dumps(A.seen[1]['body']['messages'])).replace('\\\\\\"','\\"'))
A.play(sse(json.dumps(dict(GOOD,rows=[dict(n=1)]))),sse(json.dumps(dict(GOOD,rows=[dict(n=1)]))));stops('Too few items twice: a clear stop','at least 2')
A.play(sse('Sure!\n```json\n'+json.dumps(dict(title='A',mood='Very_Odd',rows=[dict(n='1'),dict(n=2.0,extra=1)],size=None))+'\n```'));r,_=ask();ok('Harmless slips are put right without asking again',r==dict(title='A',mood='very odd',rows=[dict(n=1),dict(n=2)]),r)
A.play(sse('',stop='schema_enforcement_failed'),sse(TEXT));r,_=ask();ok('An answer that missed the shape is asked for again',r==GOOD and A.seen[0]['body']==A.seen[1]['body'])
A.play(sse('I can',stop='refusal',detail=dict(type='refusal',category='bio',explanation='This is not allowed.')));stops('A refusal is told as one','declined','wording')
A.play(sse('{"ti',stop='max_tokens'));stops('A cut-off answer is not used','ran out of room','shorter')
A.play(bad(401,'authentication_error','invalid x-api-key '+KEY));stops('A rejected key: how to replace it','did not accept',host.KEYFILE);st=brain.status();ok('Automatic does not switch to another writer after that',(st['writer'],st['ready'],brain.ready(),st['local']['ready'])==('claude',False,True,True),st['why'])
A.play(bad(401,'authentication_error'));stops('Retry asks Anthropic again, never somebody else','did not accept');ok('and it was one request',len(A.seen)==1 and not L.seen)
A.play(sse(TEXT));saved[0]=KEY+'-new';brain.status(True);ok('A new key works at once',ask()[0]==GOOD and brain.status()['ready']);use()
A.play(bad(429,'rate_limit_error',retry_after=1),bad(529,'overloaded_error'),sse(TEXT));t=time.time();r,_=ask();ok('Busy, then fine: waits as told and goes on',r==GOOD and len(A.seen)==3 and A.seen[1]['at']-A.seen[0]['at']>=1,f'{time.time()-t:.1f} s')
A.play(*[bad(429,'rate_limit_error')]*9);stops('Busy for too long: a clear stop','limiting','few minutes');ok('after a limited number of tries',len(A.seen)==claude_api.TRIES,len(A.seen))
A.play(bad(429,'rate_limit_error','Monthly cap.','enforced_spend_limit_reached'));stops('A spending limit is not retried','limit','platform.claude.com');ok('one request only',len(A.seen)==1)
A.play(bad(402,'billing_error'));stops('A billing problem is named','no credit','platform.claude.com');A.play(*[bad(400,say='Your credit balance is too low to access the Anthropic API.')]*2);stops('No credit is named','no credit','platform.claude.com')
A.play(bad(404,'not_found_error','model: x'));stops('An unavailable model is named','cannot use the chosen','settings')
A.play(bad(400,say='Schema is too complex for compilation.'),sse(TEXT));r,_=ask();ok('A shape the API cannot enforce is asked for in words',r==GOOD and 'format' not in A.seen[1]['body']['output_config'] and 'JSON Schema' in json.dumps(A.seen[1]['body']))
A.play(sse(TEXT,end=False),sse(TEXT));ok('A line that goes dead halfway is tried again',ask()[0]==GOOD and len(A.seen)==2)
A.play(dict(kind='text/event-stream',rows=[b'event: error\ndata: {"type":"error","error":{"type":"overloaded_error","message":"Overloaded"}}\n\n']),sse(TEXT));ok('An error inside the stream is tried again',ask()[0]==GOOD and len(A.seen)==2)
A.play(sse(TEXT,wait=6));t=time.time();stops('Too slow: stopped','too long',timeout=.6);ok('in time',time.time()-t<1.5,f'{time.time()-t:.1f} s');time.sleep(.5);ok('and that line is closed too',A.cut==1,A.cut)
A.play(sse(TEXT,wait=8));c=Ctx(ctx.pid,{});threading.Timer(.5,c.halt.set).start();t=time.time();refused('Stop ends a running question',lambda:ask(ctx=c),Cancelled);ok('within a second',time.time()-t<1.2,f'{time.time()-t:.2f} s');time.sleep(.5);ok('and the line is closed',A.cut==1,A.cut)
A.play(*[bad(529,'overloaded_error',retry_after=30)]*3);c=Ctx(ctx.pid,{});threading.Timer(.4,c.halt.set).start();t=time.time();refused('Stop also ends the wait between tries',lambda:ask(ctx=c),Cancelled);ok('at once',time.time()-t<1)
os.environ['AI_OFFICE_TEST_ANTHROPIC']=f'http://127.0.0.1:{port()}';stops('Offline is told plainly','could not be reached','internet');os.environ['AI_OFFICE_TEST_ANTHROPIC']=A.url
saved[0]='bad\nkey: '+KEY;brain.status(True);A.play();stops('A key with odd characters is never sent','did not accept');ok('nothing went out',not A.seen);use()

# pictures and the web
png=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==');p1,p2=d/'look-0.png',d/'look-1.jpg';p1.write_bytes(png);p2.write_bytes(b'\xff\xd8\xff\xe0jpeg')
A.play(sse(TEXT));ask(prompt=f'Read {p1} then {p2}.',tools='Read',look=[p1,p2]);m=A.seen[0]['body']['messages'][0]['content'];ok('Pictures are sent with their names',[x['type'] for x in m]==['text','image','text','image','text'] and 'look-0.png' in m[0]['text'] and m[1]['source']==dict(type='base64',media_type='image/png',data=base64.b64encode(png).decode()) and m[3]['source']['media_type']=='image/jpeg');ok('and no folder of this computer is named',str(d) not in json.dumps(m) and 'Read look-0.png then look-1.jpg.' in m[-1]['text'],m[-1]['text'][-60:]);ok('Reading pictures needs no tool','tools' not in A.seen[0]['body'])
first=[dict(type='thinking',thinking='',signature='abc'),'Let me look. {"title":"no"}',dict(type='server_tool_use',id='t1',name='web_search',input=dict(query='lamps')),dict(type='web_search_tool_result',tool_use_id='t1',content=[dict(type='web_search_result',url='https://example.org/a',title='A',encrypted_content='zzz')])]
A.play(sse(*first,stop='pause_turn'),sse(TEXT));r,_=ask(tools='WebSearch');b=A.seen[0]['body'];ok('Fact checks use the web search with a low limit',b['tools'][0]['name']=='web_search' and b['tools'][0]['max_uses']<=8,b['tools'])
back=A.seen[1]['body']['messages'];ok('A paused search goes on where it stopped',r==GOOD and len(back)==2 and back[1]['role']=='assistant' and back[1]['content'][2]['input']==dict(query='lamps') and back[1]['content'][3]==first[3] and back[1]['content'][0]['signature']=='abc')
A.play(sse(*first,'{"title":'),sse(TEXT));ask(tools='WebSearch');ok('Putting the form right does not search again','tools' not in A.seen[1]['body'])
P=dict(id=ctx.pid,brief={},idea=dict(factual=True,claims=['Lamps are warm.','Moths see red.']))
A.play(sse(json.dumps(dict(claims=[dict(claim='Lamps are warm.',verdict='supported',note='Yes.',sources=[dict(title='A',url='https://example.org/a')])]))));r,_=ideas.research(P,ctx);v=[c['verdict'] for c in r['research']['claims']];ok('A claim the check forgot stays uncertain',v==['supported','uncertain'],v)

# the large storyboard shape
big=O('*',mood=S(),shots=many(storyboard.shot_shape(False),1,24));shot=dict(purpose='p',set=list(storyboard.sc.SETS)[0],light=list(storyboard.sc.V['lights'])[0],frame=list(storyboard.sc.FRAMES)[0],on=['kit'],angle=list(storyboard.sc.ANGLES)[0],move=list(storyboard.sc.CAMERA)[0],cast=[],lines=[1],actions=[dict(who='kit',do='wave',at=.2)],transition=list(storyboard.sc.CUTS)[0])
A.play(sse(json.dumps(dict(mood='x',shots=[shot]))));r,_=ask(schema=big);b=A.seen[0]['body'];ok('The storyboard is asked for in words and checked here',r['shots']==[shot] and 'format' not in b['output_config'] and b['max_tokens']==64000,f'{claude_api.optional(big)} optional fields')
A.play(*[sse(json.dumps(dict(mood='x',shots=[dict(shot,actions=[dict(who='kit',do='wave',face='nonsense')])])))]*2);r,_=ask(schema=big);ok('A wrong optional detail is dropped the second time, not the film',r['shots'][0]['actions']==[dict(who='kit',do='wave')] and len(A.seen)==2)

# Ollama
use('');L.play(nd(TEXT));r,_=ask();b=L.seen[0]['body'];ok('The local model answers',r==GOOD and L.seen[0]['path']=='/api/chat',r)
ok('It gets the shape, enough room and gives its memory back',b['format']==SHAPE and b['keep_alive']==0 and b['options']['num_ctx']>=8192 and b['truncate'] is False and b['think'] is False and 'JSON Schema' in b['messages'][1]['content'],b['options'])
L.play(nd('{"title":'),nd(TEXT));ok('Broken JSON is put right here too',ask()[0]==GOOD and len(L.seen)==2)
L.play(nd(TEXT,done_reason='length'));stops('A cut-off local answer is not used','ran out of room')
L.play(dict(code=500,body=dict(error='model requires more system memory')));stops('Too little memory is named','more system memory','smaller')
L.play(dict(code=404,body=dict(error='not found')));stops('A deleted model is named','not installed any more','settings')
L.play(nd(TEXT,wait=8));c=Ctx(ctx.pid,{});threading.Timer(.5,c.halt.set).start();t=time.time();refused('Stop ends the local model too',lambda:ask(ctx=c),Cancelled);ok('within a second',time.time()-t<1.2);time.sleep(.5);ok('and Ollama is told to stop',L.cut==1)
L.play(nd(TEXT));ask(look=[p1],prompt=f'Read {p1}.');m=L.seen[0]['body']['messages'][1];ok('A model with vision gets the pictures',brain.can_see() and m['images']==[base64.b64encode(png).decode()] and str(d) not in m['content'])
L.gets['/api/show']=dict(capabilities=['completion'],model_info={'x.context_length':8192});local_ai._shown.clear();ok('A model without vision cannot look',not brain.can_see());L.play();stops('and is not asked to','cannot look',look=[p1]);ok('nothing was sent',not L.seen)
stops('Too long for a small model is told before it starts','too long for the local model','larger',prompt='word '*9000);local_ai._shown.clear()
stops('A local model does not pretend to search','cannot search',tools='WebSearch');r,n=ideas.research(P,ctx);ok('Without the web every claim stays uncertain, and nobody is asked',{c['verdict'] for c in r['research']['claims']}=={'uncertain'} and 'no facts were checked' in r['research']['note'].lower() and not L.seen,n)
use('',writer='local');L.gets.pop('/api/tags');brain._seen['at']=0;stops('Ollama closed: told plainly','not running','retry')

film=dict(id=ctx.pid,writer=dict(by='local',model='x'),brief={},idea=dict(settings=[],characters=[dict(name='Kit',species='human',role='hero',nature='shy',looks='tall')]));use('');refused('Automatic, and Ollama is closed in the middle of a film: it stops, no defaults step in',lambda:cast.run(film,ctx),Blocked,'needs claude or a local model');brain.configure(writer='builtin');ok('Unless the built-in storyteller was chosen',not brain.on(film));brain.configure(writer='auto')

# the key
use();A.play(sse(TEXT));ask();text=out.getvalue()+' '.join(told)+json.dumps(brain.status(True))+json.dumps(brain.settings())+''.join(f.read_text(encoding='utf-8',errors='replace') for f in d.rglob('*') if f.is_file() and f.suffix not in('.png','.jpg'))
ok('The key is in no project, setting, message or output',KEY not in text and 'left-over' not in text,f'{len(told)} messages read')
code=''.join((Path(brain.__file__).parent/f).read_text(encoding='utf-8') for f in('brain.py','claude_api.py','local_ai.py'));ok('No trace of a subscription login or another program','AI_OFFICE_CLAUDE' not in code and 'ANTHROPIC_API_KEY' not in code and 'subprocess' not in code)
done(d)
