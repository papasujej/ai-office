"""It works without an assistant: no key, no paid service, no internet, and Ollama only when it is chosen. A stand-in for Ollama runs on 127.0.0.1."""
import ast,http.server,threading
from tests.common import *
d=isolate('alone')
from team import api,board as bd,brain,local_ai,producer as P,story
from team.core import *
src={f.name:f.read_text(encoding='utf-8') for f in ROOT.glob('team/*.py')}
ok('No file knows an assistant or its key',not [n for n,t in src.items() if re.search(r'anthropic|claude|openai|api[_-]?key|gemini',t,re.I)],[n for n,t in src.items() if re.search(r'anthropic|claude|openai|api[_-]?key|gemini',t,re.I)])
ok('The Keychain is never asked',not [n for n,t in src.items() if re.search(r'keychain|find-generic-password|Cred(Read|Write)W',t,re.I)])
def hosts(t):return {u for u in re.findall(r'https?://([^/\'"\s{:]+)',t)}-{'127.0.0.1','localhost'}
ok('No outside address is ever called',not {n:hosts(t) for n,t in src.items() if hosts(t) and n!='sounds.py'},{n:hosts(t) for n,t in src.items() if hosts(t)})
ok('The library writes unless the owner chooses otherwise',brain.settings()['writer']=='builtin')
import socket as _s
calls=[];real=_s.socket.connect
def spy(self,a):calls.append(a);return real(self,a)
_s.socket.connect=spy
try:
    api.overview();api.options();pid=film();scenes(pid);ok('Opening, choosing and writing a film opens no connection at all',not calls,calls[:2])
finally:_s.socket.connect=real
refused('A writer that does not exist here cannot be chosen',lambda:brain.configure(writer='claude'),Bad)
# Ollama, acted out
B=board();good=dict(asked=0)
class Fake(http.server.BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def out(self,d):b=json.dumps(d).encode();self.send_response(200);self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def do_GET(self):self.out(dict(models=[dict(name='small-writer:8b',size=5_000_000_000,details=dict(parameter_size='8.0B',family='test'),capabilities=['completion'])],version='1'))
    def do_POST(self):
        self.rfile.read(int(self.headers.get('Content-Length') or 0));good['asked']+=1;self.out(dict(message=dict(role='assistant',content='{"nonsense": true}'),done=True,done_reason='stop',prompt_eval_count=1,eval_count=1,capabilities=['completion'],details=dict(parameter_size='8.0B'),model_info={}))
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Fake);threading.Thread(target=srv.serve_forever,daemon=True).start();off=port()
os.environ['AI_OFFICE_TEST_OLLAMA']=f'http://127.0.0.1:{off}';st=brain.status();ok('Without Ollama it says so and stays usable',not st['local']['ready'] and 'not' in st['local']['why'],st['local']['why'])
refused('It cannot be chosen while it is not there',lambda:brain.configure(writer='local'),Bad,'stays on')
os.environ['AI_OFFICE_TEST_OLLAMA']=f'http://127.0.0.1:{srv.server_port}';brain.configure(writer='local');os.environ['AI_OFFICE_TEST_OLLAMA']=f'http://127.0.0.1:{off}';a=P.create(topic='a lost umbrella');p=work(a,'concept');ok('With Ollama chosen but absent, the film waits and nobody else writes it',p['job']['status']=='blocked' and not p.get('concept'),p['job']['error'])
os.environ['AI_OFFICE_TEST_OLLAMA']='http://example.com:11434';ok('A model on another computer is not used',local_ai.base()=='http://127.0.0.1:11434',local_ai.base())
os.environ['AI_OFFICE_TEST_OLLAMA']=f'http://127.0.0.1:{srv.server_port}';st=brain.status();ok('An installed model is found',st['local']['ready'],st['local'])
a=P.create(topic='a lost umbrella');p=work(a,'concept');ok('Useless answers are refused after three tries',p['job']['status']=='blocked' and not p.get('concept') and good['asked']>=3,(good['asked'],p['job']['error'][:120]))
srv.shutdown();done(d)
