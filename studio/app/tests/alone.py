"""It works alone: opening, choosing and writing need no key, no paid service and no internet, and Ollama is used only when it is chosen. One file (team/cloud.py) may talk to the two services the owner asked for, and only for a recording or a direction that was asked for. The story generator is an extra part (team/claude.py). Where it is installed, only that file starts the Claude program, and only for a story that was asked for. Where it is missing, the library writes. Stand-ins take the place of Ollama and of the Claude program."""
import ast,http.server,threading
from tests.common import *
d=isolate('alone')
# a stand-in that is signed out and writes down what it was given. Set before the app is loaded, so the real program is never started
FAKE=d/'claude';SEEN=d/'claude-was-started';FAKE.write_text(f'#!/bin/sh\nenv >> "{SEEN}"\necho \'{{"loggedIn":false}}\'\nexit 1\n',encoding='utf-8');FAKE.chmod(0o755);os.environ.update(AI_OFFICE_CLAUDE=str(FAKE),ANTHROPIC_API_KEY='only-a-test')
from team import api,board as bd,brain,local_ai,producer as P,story
from team.core import *
src={f.name:f.read_text(encoding='utf-8') for f in ROOT.glob('team/*.py')}
KEYS=r'api[_-]?key|x-goog|sk-ant|bearer';x=[(n,l.strip()[:80]) for n,s in src.items() if n!='cloud.py' for l in s.splitlines() if re.search(KEYS,l,re.I)]
ok('Only one file knows about keys',not x,x)
ok('Only that file asks the Keychain',[n for n,t in src.items() if re.search(r'find-generic-password|Cred(Read|Write)W',t,re.I)]==['cloud.py'])
def hosts(t):return {u for u in re.findall(r'https?://([^/\'"\s{:]+)',t)}-{'127.0.0.1','localhost',r'127\.0\.0\.1'}
ok('Only the two services are named, in that file alone',{n for n,t in src.items() if hosts(t) and n!='sounds.py'}=={'cloud.py'} and hosts(src['cloud.py'])=={'generativelanguage.googleapis.com','api.anthropic.com','aistudio.google.com','platform.claude.com'},hosts(src['cloud.py']))
web=''.join(f.read_text(encoding='utf-8') for f in ROOT.glob('web/*') if f.suffix in('.js','.html'));ok('The page never handles a key',not re.search(KEYS+'|type=.password',web,re.I) and 'googleapis' not in web and 'api.anthropic' not in web)
HERE=(ROOT/'team/claude.py').exists();ok('The app knows whether the story generator is installed',brain.CLAUDE==HERE,HERE)
ok('Without a choice the story generator writes where it is installed, otherwise the library',brain.settings()['writer']==('claude' if HERE else 'builtin'),brain.settings()['writer'])
import traceback
starts=[];Real=subprocess.Popen
class Popen(Real):
    """Notes every start of the Claude program, and which files asked for it."""
    def __init__(self,args,*a,**k):
        if str(args if isinstance(args,(str,Path)) else args[0])==str(FAKE):starts.append({Path(x.filename).name for x in traceback.extract_stack()})
        super().__init__(args,*a,**k)
subprocess.Popen=Popen
import socket as _s
calls=[];real=_s.socket.connect
def spy(self,a):calls.append(a);return real(self,a)
_s.socket.connect=spy
try:
    api.overview();o=api.options();pid=film();scenes(pid);a=P.create(topic='a lost umbrella');work(a,'concept');ok('Opening, choosing and writing a film from the library opens no connection at all',not calls,calls[:2])
    ok('A topic without story settings is a matter for the library',store.load(a)['brief']['writer']=='builtin' and 'history' not in store.load(a)['brief'])
    ok('None of that starts the Claude program',not starts and not SEEN.exists(),len(starts))
    if HERE:
        ok('The page offers the story generator',bool(o['history']));p=work(P.create(history={}),'concept')
        ok('A story from the generator waits for the login, and the library does not step in',p['job']['status']=='blocked' and 'signed out' in p['job']['error'] and not p.get('concept') and p['brief']['writer']=='claude',p['job']['error'])
        ok('Only claude.py starts the program',bool(starts) and all('claude.py' in x for x in starts),len(starts))
        ok('The program gets no key, and the app itself opens no connection',SEEN.exists() and 'only-a-test' not in SEEN.read_text(encoding='utf-8') and not calls,calls[:2])
    else:
        ok('The page does not offer a story generator',o['history'] is None);refused('Story settings are refused in plain words',lambda:P.create(history={}),Bad,'no story generator')
        ok('Settings do not mention it','claude' not in brain.status());refused('Claude cannot be chosen as the writer',lambda:brain.configure(writer='claude'),Bad)
        ok('The program is never started',not starts and not SEEN.exists())
finally:_s.socket.connect=real;subprocess.Popen=Real
refused('A writer that does not exist here cannot be chosen',lambda:brain.configure(writer='gpt'),Bad)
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
