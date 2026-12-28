"""The local web server behind the studio. Loopback only, same-origin only. Every change goes through dispatch()."""
import shutil,socket,socketserver,sys,traceback
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import parse_qs,unquote,urlparse
from .core import *
from . import analytics,brain,delegate,delivery,google,host,producer as P,revise,scene,skill,sonnet,story,studio,voice
from . import board as bd
VERSION='3.2'
WEB=Path(os.environ.get('AI_OFFICE_WEB') or ROOT/'web')
OLD={'renderer','engine','style','mode3d','assets','camera_preset','index','motion','catalog','auto','count'}
def step(p,fresh):
    """Where this film is on the five-step path."""
    if (p.get('approval') or {}).get('final'):return 5
    if p.get('proposal') or p.get('cuts') and not fresh:return 4
    if p.get('cuts') and (p['cuts'][-1].get('review') or len(p['cuts'])>1):return 3
    return 2 if p.get('concept') else 1
def nxt(p,fresh):
    """The one thing to do next, in the owner's words."""
    j=p.get('job') or {};st=j.get('status');ok=P.concept_ok(p)
    if st in('queued','working'):return dict(op='wait',label='Working…' if st=='working' else 'Waiting for its turn')
    if st in('blocked','interrupted','cancelled') and j.get('kind') not in('voices','takes','import','direct'):   # those have their own Retry, so a voice that failed never stands in the way of the film
        r=dict(op='resume',label='Resume' if st!='blocked' else 'Retry',why=j.get('error'),fix=j.get('fix'))
        if j.get('stage')=='preview' and st=='blocked' and 'motion preview did not pass' in (j.get('error') or ''):r['force']='Continue anyway'
        if j.get('kind')=='concept' and p.get('concept') and not ok:r['keep']='Approve this story'
        return r
    if not p.get('concept'):return dict(op='concept',label='Find a story')
    if p.get('proposal') and not p['proposal']['empty']:return dict(op='apply',label='Apply this change')
    if not ok:return dict(op='approve',label='Approve & produce' if not p.get('cuts') else 'Approve new concept')
    if not p.get('cuts'):return dict(op='update',label='Produce the film')
    if not fresh:return dict(op='update',label='Update cut')
    if not p['approval'].get('final'):return dict(op='approve_cut',label='Approve & export')
    if not p.get('exports') or p['exports'][-1]['token']!=p['approval']['final']['token']:return dict(op='export',label='Export')
    return dict(op='reveal',label=f'Show in {host.FOLDERS}')
def view(p):
    """Everything the page needs for one film, computed fresh from the saved record."""
    d=store.folder(p['id']);fresh=P.fresh(p) if p.get('board') else False;r={k:p.get(k) for k in('id','title','rev','created','updated','brief','writer','concept','voices','auditions','board','staging','thumbs','preview','takes','revisions','job','events','exports','hidden','test','scratch')};c=r['concept']
    if c:r['concept']={k:v for k,v in c.items() if k not in('film','board')}   # the page reads scenes from the film's own board
    if (r['brief'] or {}).get('reel'):r['brief']=dict(r['brief'],reel=True)
    pr=p.get('proposal');r['proposal']={k:v for k,v in pr.items() if k not in('board','voices')} if pr else None;r['fresh']=fresh;r['ahead']=P.office.ahead(p['id']);r['progress']=P.progress(p);r['approval']=dict(concept=P.concept_ok(p),concept_key=P.concept_key(p),final=p['approval'].get('final'))
    r['stages']=[dict(name=n,agent=P.STAGES[n].agent,task=P.TASK[n],**{k:v for k,v in ((p.get('stages') or {}).get(n) or {}).items() if k not in('input','agent')}) for n in P.STAGES]
    r['cuts']=[]
    for c in p.get('cuts') or []:
        x={k:c.get(k) for k in('n','at','seconds','facts','loudness','made','reused','note','shots','review','seen','credits','stand_ins')};x['token']=delivery.token(c,p);x['current']=fresh and c is p['cuts'][-1];x['size']=c['facts']['captioned']['bytes'];r['cuts'].append(x)
    if p.get('board'):
        try:
            tl=scene.timeline(p,d);r['timeline']=dict(duration=tl['duration'],shots=[dict(id=s['id'],n=s['n'],start=s['start'],length=s['length'],lines=[{k:l[k] for k in('id','who','text','start','seconds','ready')} for l in s['rows']]) for s in tl['shots']])
            if p.get('cuts') and not fresh:r['pending']=P.pending(p,tl)
        except (Bad,Blocked) as e:r['trouble']=str(e)   # the film stays readable, and the reason is shown
    r['plan']=sonnet.view(p) if not r.get('trouble') else None;r['studio']=studio.view(p);r['step']=step(p,fresh);r['next']=nxt(p,fresh);return r
def row(p):
    fresh=P.fresh(p) if p.get('board') else False;j=p.get('job') or {};c=(p.get('cuts') or [None])[-1];t=p.get('thumbs') or {};b=p.get('board');first=b and t.get(b['scenes'][0]['id']);img=f'/media/{p["id"]}/cuts/{c["n"]}/cover.jpg' if c else f'/media/{p["id"]}/thumbs/{first}' if first else None
    return dict(id=p['id'],title=p['title'],updated=p['updated'],step=step(p,fresh),status=j.get('status'),note=j.get('note') if j.get('status') in('queued','working') else j.get('error'),image=img,seconds=c and c['seconds'],cuts=len(p.get('cuts') or []),next=nxt(p,fresh)['label'],exported=bool(p.get('exports')),test=bool(p.get('test')),reel=bool(p['brief'].get('reel')),ahead=P.office.ahead(p['id']),progress=P.progress(p),seen=bool(c and c.get('seen')))
def overview():return dict(app=NAME,version=VERSION,projects=[row(p) for p in store.all() if not p.get('hidden') and not p.get('scratch')],scripts=[dict(id=p['id'],title=p['title'],updated=p['updated'],status=(p.get('job') or {}).get('status'),passages=len(p['studio']['passages']),chosen=len(scene.chosen(p)),voice=voice.label(p['voices']['narrator'])) for p in store.all() if p.get('scratch') and not p.get('hidden')],skill=skill.report(),settings=brain.settings())
def options():
    v=bd.vocabulary();here=voice.available();gen=None
    if brain.CLAUDE:
        from . import history
        gen=history.options()
    return dict(history=gen,reels=None,studio=dict(studio.options(),**voice.status()),director=sonnet.status(),sets={k:dict(doc=s.get('doc',''),marks=list(s['marks']),props=list(s['props'])) for k,s in v['sets'].items()},**{k:list(v[k]) for k in('lights','props','acts','faces','moods','fx','bursts')},camera=v['camera'],transitions=bd.MIX,endings=bd.ENDINGS,music=bd.MUSIC,crowds=bd.CROWDS,doing=bd.DOING,prop_acts=list(bd.PROP_ACTS),voices=[dict(name=k,label=x,ready=k in here,narrator=k in voice.narrators(),filipino=voice.filipino(k),now=not voice.retired(k)) for k,x in voice.everyone().items()],system=host.NAME,here=host.HERE,folders=host.FOLDERS)
def storage():
    size=lambda d:sum(f.stat().st_size for f in d.rglob('*') if f.is_file()) if d.exists() else 0
    return dict(free=shutil.disk_usage(ROOT).free,films=[dict(id=p['id'],title=p['title'],bytes=size(store.folder(p['id']))) for p in store.all()],finished=size(SHELF),data=str(DATA),shelf=str(SHELF))
FIELDS=dict(create={'topic','story','choices','format','history','say','from'},voice_direct={'id','rev'},voice_take={'id','rev','passages','n'},voice_set={'id','rev','passage','fields'},voice_said={'id','rev','said'},voice_use={'id','rev','passage','take'},voice_use_all={'id','rev'},voice_undo={'id','rev'},voice_line={'id','rev','line'},voice_import={'id','rev','passage','line','audio'},preview_voice={'name','text','say','stamp'},voices_check=set(),voice_script={'id','rev','script'},direct={'id','rev','scene','text'},shot_ok={'id','rev','scene','on'},plan_swap={'id','rev'},director_check=set(),seen={'id','cut','token'},concept={'id','rev','fields'},redo={'id','rev','topic','story','choices'},approve={'id','rev','key'},resume={'id','force'},stop={'id'},scenes={'id','rev','board'},voice={'id','rev','who','voice'},audition={'id','who','names'},note={'id','rev','text'},apply={'id','rev','proposal'},discard={'id','rev'},update={'id','rev'},restore={'id','rev','cut'},approve_cut={'id','rev','cut','token','watched','review'},export={'id'},reveal={'id','token'},hide={'id'},settings={'writer','local_model','narrator'},writers=set(),check=set(),numbers={'row'},import_numbers={'text','seven'},drop_numbers={'title'})
VOICE={k for k in FIELDS if k.startswith('voice_')}
def dispatch(b):
    if not isinstance(b,dict):raise Bad('That request was not understood.')
    if 'by' not in b:return perform(b)
    b=dict(b)
    if b.pop('by')!='delegate':raise Bad('That request is not supported.')
    with delegate.act(b.get('op'),b.get('id')):return perform(b)
def perform(b):
    op=b.get('op');rest=set(b)-{'op'}
    if rest&OLD:raise Retired('That is not part of this studio. It animates only with its own engine, and only you approve. Nothing was started.')
    if not isinstance(op,str) or op not in FIELDS or not rest<=FIELDS[op]:raise Bad('That request is not supported.')
    if op=='create':
        i=P.create(b.get('topic'),b.get('story'),b.get('choices'),b.get('format','9:16'),b.get('history'),None,b.get('say'),b.get('from'))
        if b.get('say') is not None:P.office.add(i,'takes',todo=studio.plan(store.load(i)))
        else:P.office.add(i,'concept')
        return dict(id=i)
    if op=='settings':return dict(settings=brain.configure(**{k:b[k] for k in rest}))
    if op=='preview_voice':return voice.preview(b.get('name'),b.get('text'),b.get('say'),b.get('stamp') or google.MODEL)
    if op=='voices_check':google.access();return dict(studio=voice.status())
    if op=='director_check':return dict(director=sonnet.access())
    if op=='writers':return brain.status()
    if op=='check':return dict(skill=skill.report())
    if op=='numbers':
        if not isinstance(b.get('row'),dict):raise Bad('That request was not understood.')
        analytics.save([analytics.clean(b['row'])]);return analytics.view()
    if op=='import_numbers':analytics.save(analytics.parse(b.get('text'),b.get('seven')));return analytics.view()
    if op=='drop_numbers':analytics.remove(b.get('title'));return analytics.view()
    pid=b.get('id');p=store.load(pid)
    if op=='stop':P.office.cancel(pid);return dict(ok=True)
    if op=='reveal':
        e=next((e for e in p.get('exports') or [] if e['token']==b.get('token')),None)
        if not e:raise Bad('That export was not found.')
        f=Path(e['folder']);f=f if f.exists() else store.folder(pid)/'exports'/e['dir'];host.reveal(f);return dict(folder=str(f))
    if op=='seen':
        with store.edit(pid,False) as p:P.seen(p,b.get('cut'),b.get('token'))
        return view(store.load(pid))
    if op=='hide':
        with store.edit(pid) as p:P.need_free(p);p['hidden']=not p.get('hidden')
        return dict(ok=True)
    if op=='resume':
        j=p.get('job') or {}
        if j.get('status') not in('blocked','interrupted','cancelled'):raise Bad('Nothing is waiting to resume.')
        P.office.add(pid,j['kind'],**dict(j.get('args') or {},force=b.get('force') is True));return view(store.load(pid))
    if op=='audition':
        P.need_free(p);here=voice.available();names=b.get('names');who=b.get('who')
        if not isinstance(names,list) or len(names)>6 or any(not isinstance(n,str) or n not in here for n in names):raise Bad('Choose up to six installed voices. No other voice will be substituted.')
        if not p.get('board') or who not in [l['who'] for l in bd.lines(p['board'])] or not names:raise Bad('Choose a speaker of this film and up to six installed voices.')
        P.office.add(pid,'voices',who=who,names=names);return view(store.load(pid))
    if op=='export':P.need_free(p);delivery.approved(p);P.office.add(pid,'deliver');return view(store.load(pid))
    job=None;args={}
    if p.get('scratch') and op not in VOICE|{'voice'}:raise Bad('This is a script for Voice Studio, not a film.')
    with store.edit(pid) as p:
        P.need_free(p)
        if b.get('rev')!=p['rev']:raise Stale('This film changed in another window or by the team. The page has been refreshed, please try again.')
        if op=='voice_import':job='import';args=studio.bring(p,b.get('passage'),b.get('line'),b.get('audio'))
        elif op in VOICE:
            todo=P.direct_voice(p,op,b)
            if todo:job='takes';args=dict(todo=todo)
        elif op=='direct':
            i,t=b.get('scene'),' '.join(str(b.get('text') or '').split())[:1000]
            if not p.get('board'):raise Bad('There are no scenes to direct yet.')
            if not P.concept_ok(p):raise Bad('Approve the concept first.')
            if i is not None and i not in [s['id'] for s in p['board']['scenes']]:raise Bad('That shot is not in this film.')
            if i is not None and not t:raise Bad('Say in plain words what should change in this shot.')
            job='direct';args=dict(scene=i,text=t)
        elif op=='shot_ok':P.approve_shot(p,b.get('scene'),b.get('on') is True)
        elif op=='plan_swap':P.swap_plan(p)
        elif op=='concept':P.write_concept(p,b.get('fields') or {})
        elif op=='redo':P.another(p,b.get('topic'),b.get('story'),b.get('choices'));job='concept'
        elif op=='approve':P.approve_concept(p,b.get('key'));job='film'
        elif op=='scenes':
            if not p.get('board'):raise Bad('There are no scenes yet.')
            P.edit_board(p,b.get('board') or {})
        elif op=='voice' and p.get('scratch'):studio.cast(p,b.get('who'),b.get('voice'))
        elif op=='voice':P.edit_voice(p,b.get('who'),b.get('voice'))
        elif op=='note':
            if not p.get('board'):raise Bad('There are no scenes to revise yet.')
            p['proposal']=revise.propose(p,b.get('text'))
        elif op=='apply':
            d=p.get('proposal')
            if not d or d['id']!=b.get('proposal'):raise Bad('That proposal is no longer open.')
            if d['base']!=keyof([p['board'],p['voices']]):raise Bad('The scenes changed after this proposal was made. Ask again.')
            P.adopt(p,d);job='film' if P.concept_ok(p) else None
        elif op=='discard':p['proposal']=None
        elif op=='update':
            if not P.concept_ok(p):raise Bad('Approve the concept first.')
            job='film'
        elif op=='restore':P.restore(p,b.get('cut'))
        elif op=='approve_cut':P.approve_cut(p,b.get('cut'),b.get('token'),b.get('watched'),b.get('review'));job='deliver'
    if job:P.office.add(pid,job,**args)
    return view(store.load(pid))
class Stale(Bad):pass
class Retired(Bad):pass
TYPES={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.json':'application/json','.svg':'image/svg+xml','.png':'image/png','.jpg':'image/jpeg','.woff2':'font/woff2','.mp4':'video/mp4','.wav':'audio/wav','.srt':'text/plain; charset=utf-8','.md':'text/plain; charset=utf-8','.txt':'text/plain; charset=utf-8','.zip':'application/zip'}   # said here, because Windows takes its own list from the registry and that can be wrong
RESERVED=re.compile(r'(?i)(con|prn|aux|nul|com\d|lpt\d)(\.|$)')   # names Windows keeps for devices
ALLOW=re.compile(r'(thumbs/[0-9a-f]{24}\.jpg|takes/[0-9a-f]{24}\.wav|previews/[0-9a-f]{16}/(clean|captioned)\.mp4|cuts/\d{1,4}/(clean\.mp4|captioned\.mp4|cover\.jpg|subtitles\.srt)|exports/[0-9a-f]{16}/[^/]{1,90})')
class Handler(BaseHTTPRequestHandler):
    server_version='AIOffice';sys_version='';unread=0   # bytes of the request that nobody has read yet
    def log_message(self,*a):pass
    def end_headers(self):
        self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'self'; img-src 'self' blob: data:; media-src 'self' blob:; frame-ancestors 'self'; base-uri 'none'; form-action 'none'; object-src 'none'");super().end_headers()
    def drain(self):
        """Read and drop what is left of a refused request, up to 8 MB. Closing with unread bytes would cut the connection before the answer arrives."""
        left=min(self.unread,8<<20);self.unread=0;self.close_connection=True;end=time.monotonic()+5;was=self.connection.gettimeout();self.connection.settimeout(1)
        with contextlib.suppress(OSError):
            while left>0 and time.monotonic()<end:
                x=self.rfile.read1(min(left,1<<16))
                if not x:break
                left-=len(x)
        with contextlib.suppress(OSError):self.connection.settimeout(was)
    def reply(self,d,code=200,kind='application/json'):
        if self.unread:self.drain()
        d=d if isinstance(d,bytes) else json.dumps(d,ensure_ascii=False).encode();self.send_response(code);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(d)));self.send_header('Cache-Control','no-store');self.end_headers()
        if self.command!='HEAD':self.wfile.write(d)
    def valid(self):
        """Only this computer, only this page. Blocks other sites from talking to the studio."""
        h=f'127.0.0.1:{self.server.server_port}';return self.headers.get('Host')==h and self.headers.get('Origin',f'http://{h}')==f'http://{h}' and self.headers.get('Sec-Fetch-Site','same-origin') in('same-origin','none')
    def do_POST(self):
        try:
            u=urlparse(self.path);n=self.headers.get('Content-Length') or '0';n=self.unread=int(n) if re.fullmatch(r'\d{1,15}',n) else 0
            if not self.valid():return self.reply(dict(error='Refused.'),403)
            if u.path!='/api' or self.headers.get_content_type()!='application/json':return self.reply(dict(error='Refused.'),403)
            big=self.headers.get('X-Import')=='1'   # one request is larger: a sound file of the owner
            if not 0<n<=(28_000_000 if big else 400_000):return self.reply(dict(error='That request is too large.'),413)
            x=self.rfile.read(n);self.unread=0
            try:b=json.loads(x)
            except ValueError:raise Bad('That request was not understood.')
            if n>400_000 and not (isinstance(b,dict) and b.get('op')=='voice_import'):return self.reply(dict(error='That request is too large.'),413)
            self.reply(dispatch(b))
        except Stale as e:self.reply(dict(error=str(e),stale=True),409)
        except Retired as e:self.reply(dict(error=str(e),retired=True),410)
        except (Bad,Blocked) as e:self.reply(dict(error=str(e),fix=getattr(e,'fix','')),400)
        except ConnectionError:pass
        except Exception as e:traceback.print_exc();self.reply(dict(error=f'Unexpected problem: {type(e).__name__}.'),500)
    do_HEAD=lambda self:self.do_GET()
    def do_GET(self):
        try:
            if not self.valid():return self.reply(dict(error='Refused.'),403)
            u=urlparse(self.path);p=unquote(u.path)
            if p=='/api/health':return self.reply(dict(ok=True,app=NAME,version=VERSION,skill_ready=skill.report()['ready']))
            if p=='/api':return self.reply(overview())
            if p=='/api/options':return self.reply(options())
            if p=='/api/stories':return self.reply(dict(source='library' if story.source()==STORIES else 'test',stories=story.shelf()))
            if p=='/api/analytics':return self.reply(analytics.view())
            if p=='/api/storage':return self.reply(storage())
            m=re.fullmatch('/api/p/([0-9a-f]{16})',p)
            if m:
                q=store.load(m[1]);since=parse_qs(u.query).get('since',[''])[0]
                return self.reply(dict(same=True)) if since==str(q['updated']) else self.reply(view(q))
            m=re.fullmatch('/media/([0-9a-f]{16})/(.+)',p)
            if m and ALLOW.fullmatch(m[2]) and '..' not in m[2]:return self.file(store.folder(m[1])/m[2],m[2].startswith(('thumbs/','takes/')))
            m=re.fullmatch('/media/voices/([0-9a-f]{24}\\.wav)',p)
            if m:return self.file(DATA/'voices'/m[1],True)
            m=re.fullmatch(r'/engine/((?:assets/)?[A-Za-z0-9._-]+)?',p)
            if m:return self.file(ENGINE/'dist'/(m[1] or 'index.html'))
            if p=='/':return self.file(WEB/'index.html')
            m=re.fullmatch(r'/([a-z0-9-]+\.(?:js|css|svg|png|jpg|woff2))',p)
            if m:return self.file(WEB/m[1])
            self.reply(dict(error='Not found.'),404)
        except Blocked as e:self.reply(dict(error=str(e),fix=e.fix),409)
        except Bad as e:self.reply(dict(error=str(e)),404)
        except ConnectionError:pass
        except Exception as e:traceback.print_exc();self.reply(dict(error=f'Unexpected problem: {type(e).__name__}.'),500)
    def file(self,f,keep=False):
        if not f.is_file():return self.reply(dict(error='Not found.'),404)
        n=f.stat().st_size;kind=TYPES.get(f.suffix.lower(),'application/octet-stream');a,b,code=0,n-1,200;m=re.fullmatch(r'bytes=(\d*)-(\d*)',self.headers.get('Range') or '')
        if m and (m[1] or m[2]):
            a,b=(int(m[1]),min(n-1,int(m[2]) if m[2] else n-1)) if m[1] else (max(0,n-int(m[2])),n-1);code=206
            if a>b or a>=n:self.send_response(416);self.send_header('Content-Range',f'bytes */{n}');self.send_header('Content-Length','0');return self.end_headers()
        self.send_response(code);self.send_header('Content-Type',kind);self.send_header('Accept-Ranges','bytes');self.send_header('Content-Length',str(b-a+1));self.send_header('Cache-Control','private, max-age=86400' if keep else 'no-cache')
        if code==206:self.send_header('Content-Range',f'bytes {a}-{b}/{n}')
        if f.suffix in('.zip','.md') or f.parent.parent.name=='exports':self.send_header('Content-Disposition','attachment; filename="'+re.sub('[^A-Za-z0-9 ._-]','_',f.name)+'"')
        self.end_headers()
        if self.command=='HEAD':return
        with open(f,'rb') as h:
            h.seek(a);left=b-a+1
            while left:
                x=h.read(min(left,1<<18))
                if not x:break
                self.wfile.write(x);left-=len(x)
class Web(ThreadingHTTPServer):
    """One studio per port. On Windows the usual address reuse would let a second program answer on the same port, so it is asked for alone."""
    daemon_threads=True;allow_reuse_address=not host.WIN
    def server_bind(self):
        if host.WIN:self.socket.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        socketserver.TCPServer.server_bind(self);self.server_name,self.server_port=self.server_address[:2]   # no name lookup, which can take seconds
def serve(port=PORT):
    DATA.mkdir(parents=True,exist_ok=True);lock=open(DATA/'office.lock','a')
    if not host.lock(lock):sys.exit(NAME+' is already running.')
    try:s=Web(('127.0.0.1',port),Handler)
    except OSError:sys.exit(f'Port {port} is used by another program on {host.HERE}. Close it, then open {NAME} again.')
    P.office.start();print(f'{NAME} on http://127.0.0.1:{port}',flush=True)
    try:s.serve_forever()
    finally:lock.close()
