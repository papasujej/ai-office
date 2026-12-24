"""The local web server behind AI Office. Loopback only, same-origin only. Every change goes through dispatch()."""
import shutil,socket,socketserver,sys,traceback
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import parse_qs,unquote,urlparse
from .core import *
from . import brain,cast,delivery,host,intake,producer as P,revise,scene,skill,stagecraft as sc,voice
VERSION='2.0'
WEB=Path(os.environ.get('AI_OFFICE_WEB') or ROOT/'web')
INBOX=DATA/'inbox'
RETIRED={'discover','quote','acquire','preview','cut','retry','save'}
OLD={'renderer','engine','style','mode3d','assets','camera_preset','index','motion','catalog'}
ORDER=['idea','research','packaging','script','cast','audition','board','voice','staging','preview','animate','edit','review','deliver']
def step(p,fresh):
    """Where this film is on the five-step path."""
    if p.get('exports') and (p['approval'].get('final') or {}).get('token')==p['exports'][-1]['token']:return 5
    if p['approval'].get('final'):return 5
    if p.get('proposal') or p.get('cuts') and not fresh:return 4
    if p.get('cuts') and (p['cuts'][-1].get('review') or len(p['cuts'])>1):return 3
    if p.get('idea') and p.get('packaging'):return 2
    return 1
def nxt(p,fresh):
    """The one thing to do next, in the owner's words."""
    j=p.get('job') or {};st=j.get('status');ok=P.concept_ok(p)
    if st in('queued','working'):return dict(op='wait',label='Working…' if st=='working' else 'Waiting for its turn')
    if st in('blocked','interrupted','cancelled') and j.get('kind')!='voices':
        r=dict(op='resume',label='Resume' if st!='blocked' else 'Retry',why=j.get('error'),fix=j.get('fix'))
        if j.get('stage')=='preview' and st=='blocked' and 'motion preview did not pass' in (j.get('error') or ''):r['force']='Continue anyway'
        return r
    if not p.get('idea') or not p.get('packaging'):return dict(op='concept',label='Create the concept')
    if p.get('proposal') and not p['proposal']['empty']:return dict(op='apply',label='Apply this change')
    if not ok:return dict(op='approve',label='Approve & produce' if not p.get('cuts') else 'Approve new concept')
    if not p.get('cuts'):return dict(op='update',label='Produce the film')
    if not fresh:return dict(op='update',label='Update cut')
    if not p['approval'].get('final'):return dict(op='approve_cut',label='Approve & export')
    if not p.get('exports') or p['exports'][-1]['token']!=p['approval']['final']['token']:return dict(op='export',label='Export')
    return dict(op='reveal',label=f'Show in {host.FOLDERS}')
def view(p):
    """Everything the page needs for one film, computed fresh from the saved record."""
    d=store.folder(p['id']);fresh=P.fresh(p) if p.get('board') and p.get('packaging') else False;r={k:p.get(k) for k in('id','title','rev','created','updated','brief','writer','idea','research','packaging','script','cast','voices','auditions','board','board_by','board_notes','staging','thumbs','preview','revisions','job','events','usage','exports','hidden','test')}
    pr=p.get('proposal');r['proposal']={k:v for k,v in pr.items() if k not in('board','voices')} if pr else None;r['fresh']=fresh;r['auto']=P.auto(p);r['ahead']=P.office.ahead(p['id']);r['progress']=P.progress(p);r['approval']=dict(concept=P.concept_ok(p),concept_key=P.concept_key(p),final=p['approval'].get('final'))
    r['stages']=[dict(name=n,agent=P.STAGES[n].agent,task=P.TASK[n],**{k:v for k,v in ((p.get('stages') or {}).get(n) or {}).items() if k not in('input','agent')}) for n in ORDER]
    r['cuts']=[]
    for c in p.get('cuts') or []:
        x={k:c.get(k) for k in('n','at','seconds','facts','loudness','made','reused','note','shots','review','seen')};x['token']=delivery.token(c,p);x['current']=fresh and c is p['cuts'][-1];x['size']=c['facts']['captioned']['bytes'];r['cuts'].append(x)
    if p.get('cast'):r['sheets']={c['id']:n for c in p['cast'] if (d/'cast'/(n:=cast.sheet_name(c))).exists()}
    if p.get('board'):
        tl=scene.timeline(p,d);r['timeline']=dict(duration=tl['duration'],ready=tl['ready'],shots=[dict(id=s['id'],n=s['n'],start=s['start'],length=s['length'],talk=s['talk'],voice=s['voice'],actions=[dict(id=a['id'],t=a['t'],len=a['len']) for a in s['actions']],cast=[dict(who=c['who'],at=c['at'],face=c.get('face'),carried=bool(c.get('carried'))) for c in s['cast']],state=s['state'],lines=[dict(id=l['id'],who=l['who'],text=l['text']) for l in s['lines']]) for s in tl['shots']])
        if p.get('cuts') and not fresh:
            was={s['id']:s['key'] for s in p['cuts'][-1]['shots']};size=SIZES[p['brief']['format']];e=scene.engine_scene(p,tl,size);r['pending']=[s['id'] for s,x in zip(tl['shots'],e['shots']) if was.get(s['id'])!=P.animator.key(x,e['cast'],s['frames'],size,P.animator.FINAL)]
    r['step']=step(p,fresh);r['next']=nxt(p,fresh);return r
def row(p):
    fresh=P.fresh(p) if p.get('board') and p.get('packaging') else False;j=p.get('job') or {};c=(p.get('cuts') or [None])[-1];t=p.get('thumbs') or {};b=p.get('board');img=f'/media/{p["id"]}/cuts/{c["n"]}/cover.jpg' if c else f'/media/{p["id"]}/thumbs/{t[b["shots"][0]["id"]]}' if b and t.get(b['shots'][0]['id']) else None
    return dict(id=p['id'],title=p['title'],updated=p['updated'],step=step(p,fresh),status=j.get('status'),note=j.get('note') if j.get('status') in('queued','working') else j.get('error'),image=img,seconds=c and c['seconds'],cuts=len(p.get('cuts') or []),next=nxt(p,fresh)['label'],exported=bool(p.get('exports')),test=bool(p.get('test')),auto=P.auto(p),ahead=P.office.ahead(p['id']),progress=P.progress(p),by=(p['approval'].get('final') or {}).get('by'),seen=bool(c and c.get('seen')))
def who(fresh=False):
    """Who writes, and what every other writer still needs. The page never receives a key."""
    s=brain.status(fresh);return dict(writer=s,claude=s)
def overview():
    return dict(app='AI Office',version=VERSION,projects=[row(p) for p in store.all() if not p.get('hidden')],skill=skill.report(),**who(),settings=brain.settings(),library=[dict(c,sheet=f'/library/{c["key"]}/sheet.jpg' if (CAST/c['key']/'sheet.jpg').exists() else None) for c in cast.shelf()])
def options():return dict(sc.public(),support=cast.SUPPORT,parts=cast.PARTS,voice_kinds=cast.KINDS,voices=voice.VOICES,available=list(voice.available()),formats=list(SIZES),lengths=list(P.LENGTHS),many=P.MANY,models=brain.MODELS,system=host.NAME,here=host.HERE,folders=host.FOLDERS,files=dict(setup=host.SETUP,open=host.OPEN,key=host.KEYFILE))
def files_in(tokens):
    out=[]
    for t in tokens or []:
        if not isinstance(t,str) or not re.fullmatch('[0-9a-f]{16}',t):raise Bad('That upload was not found. Add the file again.')
        f=next(iter((INBOX/t).glob('*')),None)
        if not f:raise Bad('That upload was not found. Add the file again.')
        out.append(f)
    return out
FIELDS=dict(create={'topic','script','keep','length','format','cast','wish','link','files','kind','auto','count'},auto={'id','rev','on'},seen={'id','cut','token'},concept={'id','rev','fields'},redo={'id','rev','note'},approve={'id','rev','key'},resume={'id','force'},stop={'id'},scenes={'id','rev','board'},voice={'id','rev','who','voice'},audition={'id','who','names'},look={'id','rev','cast'},note={'id','rev','text'},tidy={'id','rev'},apply={'id','rev','proposal'},discard={'id','rev'},update={'id','rev'},restore={'id','rev','cut'},approve_cut={'id','rev','cut','token','watched','review'},export={'id'},reveal={'id','token'},live={'id','board'},keep_cast={'id','who'},drop_cast={'key'},hide={'id'},settings={'writer','local_model','claude','model','look'},check=set())
def dispatch(b):
    if not isinstance(b,dict):raise Bad('That request was not understood.')
    return perform(b)
def perform(b):
    op=b.get('op');rest=set(b)-{'op'}
    if op in RETIRED or rest&OLD:raise Retired('That animation engine is retired. This studio animates only with the Cartoon skill. Nothing was started.')
    if op not in FIELDS or not rest<=FIELDS[op]:raise Bad('That request is not supported.')
    if op=='create':
        ids=P.create_many(b.get('count',1),topic=b.get('topic'),script=b.get('script'),keep=b.get('keep',True),length=b.get('length',50),format=b.get('format','9:16'),cast_keys=b.get('cast') or (),wish=b.get('wish'),link=b.get('link'),files=files_in(b.get('files')),kind=b.get('kind') or 'auto',auto=b.get('auto',False))
        for i in ids:P.office.add(i,'concept')
        return dict(id=ids[0],ids=ids)
    if op=='settings':return dict(settings=brain.configure(**{k:b[k] for k in rest}),**who(True))
    if op=='check':return dict(skill=skill.report(),**who(True))
    if op=='drop_cast':
        k=b.get('key')
        if not isinstance(k,str) or not re.fullmatch('[0-9a-f]{12}',k) or not (CAST/k).exists():raise Bad('Unknown character.')
        to=DATA/'cast-removed'/f'{k}-{int(time.time())}';to.parent.mkdir(parents=True,exist_ok=True);host.replace(CAST/k,to);return dict(ok=True)
    pid=b.get('id');p=store.load(pid)
    if op=='stop':P.office.cancel(pid);return dict(ok=True)
    if op=='live':
        q=copy.deepcopy(p);bad=[]
        if b.get('board'):
            x,bad=sc.board(b['board'],p['cast'])
            if bad:raise Bad(' '.join(bad[:4]))
            q['board']=x
        tl=scene.timeline(q,store.folder(pid));return dict(scene=scene.engine_scene(q,tl,SIZES[q['brief']['format']]),shots=[dict(id=s['id'],start=s['start'],length=s['length'],voice=s['voice']) for s in tl['shots']])
    if op=='reveal':
        e=next((e for e in p.get('exports') or [] if e['token']==b.get('token')),None)
        if not e:raise Bad('That export was not found.')
        f=Path(e['folder']);f=f if f.exists() else store.folder(pid)/'exports'/e['dir'];host.reveal(f);return dict(folder=str(f))
    if op=='keep_cast':return dict(key=cast.keep(p,b.get('who')))
    if op=='seen':
        with store.edit(pid,False) as p:P.seen(p,b.get('cut'),b.get('token'))
        return view(store.load(pid))
    if op=='auto':   # allowed while the film is being made: the next approval then waits, or no longer does
        with store.edit(pid) as p:
            if b.get('rev')!=p['rev']:raise Stale('This film moved on in the meantime. Please try again.')
            job=P.set_auto(p,b.get('on'))
        if job:P.office.add(pid,job)
        return view(store.load(pid))
    if op=='hide':
        with store.edit(pid) as p:P.need_free(p);p['hidden']=not p.get('hidden')
        return dict(ok=True)
    if op=='resume':
        j=p.get('job') or {}
        if j.get('status') not in('blocked','interrupted','cancelled'):raise Bad('Nothing is waiting to resume.')
        if j['kind']=='film' and not P.concept_ok(p) and not P.auto(p):raise Bad('Approve the concept first.')
        P.office.add(pid,j['kind'],**dict(j.get('args') or {},force=bool(b.get('force'))));return view(store.load(pid))
    if op=='audition':
        P.need_free(p);here=voice.available();names=[n for n in b.get('names') or [] if isinstance(n,str) and n in here][:3]
        if b.get('who') not in (p.get('voices') or {}) or not names:raise Bad('Choose a speaker and up to three voices.')
        P.office.add(pid,'voices',who=b['who'],names=names);return view(store.load(pid))
    if op=='export':
        P.need_free(p);delivery.approved(p);P.office.add(pid,'deliver');return view(store.load(pid))
    job=None
    with store.edit(pid) as p:
        P.need_free(p)
        if b.get('rev')!=p['rev']:raise Stale('This film changed in another window or by the team. The page has been refreshed, please try again.')
        if op=='concept':P.write_concept(p,b.get('fields') or {})
        elif op=='redo':p['brief']['redo']=str(b.get('note') or 'Try a different idea.')[:500];p['approval']['concept']=None;job='concept'
        elif op=='approve':P.approve_concept(p,b.get('key'));job='film'
        elif op=='scenes':P.edit_board(p,b.get('board') or {})
        elif op=='voice':P.edit_voice(p,b.get('who'),b.get('voice'))
        elif op=='look':P.edit_cast(p,b.get('cast'))
        elif op=='note':
            if not p.get('board'):raise Bad('There are no scenes to revise yet.')
            P.by_hand(p);job=('note',dict(text=str(b.get('text') or '')))
        elif op=='tidy':
            ids=P.flagged(p)
            if not ids:raise Bad('No scene is flagged.')
            P.by_hand(p);job=('note',dict(text='Improve the framing of the scenes the stage check flagged.',scenes=ids))
        elif op=='apply':
            d=p.get('proposal')
            if not d or d['id']!=b.get('proposal'):raise Bad('That proposal is no longer open.')
            if d['base']!=keyof([p['board'],p.get('voices')]):p['proposal']=None;raise Bad('The scenes changed after this proposal was made. Ask again.')
            P.adopt(p,d,'owner');job='film' if P.concept_ok(p) else None
        elif op=='discard':p['proposal']=None
        elif op=='update':
            if not P.concept_ok(p):raise Bad('Approve the concept first.')
            job='film'
        elif op=='restore':P.restore(p,b.get('cut'))
        elif op=='approve_cut':P.approve_cut(p,b.get('cut'),b.get('token'),b.get('watched'),b.get('review'));job='deliver'
    if job:P.office.add(pid,*(job if isinstance(job,tuple) else (job,{}))[:1],**(job[1] if isinstance(job,tuple) else {}))
    return view(store.load(pid))
class Stale(Bad):pass
class Retired(Bad):pass
TYPES={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.json':'application/json','.svg':'image/svg+xml','.png':'image/png','.jpg':'image/jpeg','.woff2':'font/woff2','.mp4':'video/mp4','.wav':'audio/wav','.srt':'text/plain; charset=utf-8','.md':'text/plain; charset=utf-8','.txt':'text/plain; charset=utf-8','.zip':'application/zip'}   # said here, because Windows takes its own list from the registry and that can be wrong
RESERVED=re.compile(r'(?i)(con|prn|aux|nul|com\d|lpt\d)(\.|$)')   # names Windows keeps for devices
ALLOW=re.compile(r'(thumbs/[0-9a-f]{24}\.jpg|cast/[a-z0-9]{1,16}-[0-9a-f]{12}\.jpg|takes/[0-9a-f]{24}\.wav|previews/[0-9a-f]{16}/(clean|captioned)\.mp4|cuts/\d{1,4}/(clean\.mp4|captioned\.mp4|cover\.jpg|subtitles\.srt)|intake/reference\.jpg|exports/[0-9a-f]{16}/[^/]{1,90})')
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
            if u.path=='/api/upload':return self.upload(n,parse_qs(u.query).get('name',[''])[0])
            if u.path!='/api' or self.headers.get_content_type()!='application/json':return self.reply(dict(error='Refused.'),403)
            if not 0<n<=400_000:return self.reply(dict(error='That request is too large.'),413)
            x=self.rfile.read(n);self.unread=0
            try:b=json.loads(x)
            except ValueError:raise Bad('That request was not understood.')
            self.reply(dispatch(b))
        except Stale as e:self.reply(dict(error=str(e),stale=True),409)
        except Retired as e:self.reply(dict(error=str(e),retired=True),410)
        except (Bad,Blocked) as e:self.reply(dict(error=str(e),fix=getattr(e,'fix','')),400)
        except ConnectionError:pass
        except Exception as e:traceback.print_exc();self.reply(dict(error=f'Unexpected problem: {type(e).__name__}.'),500)
    def upload(self,n,name):
        name=re.sub(r'[^A-Za-z0-9 ._()-]','_',Path(unquote(name)).name)[-80:].lstrip('.') or 'file'
        name='_'+name if RESERVED.match(name) else name
        if not intake.kind(name):raise Bad('Use a text, Word, subtitle, picture or video file.')
        if not 0<n<=300_000_000:raise Bad('Files can be up to 300 MB.')
        if shutil.disk_usage(ROOT).free<n+3_000_000_000:raise Bad('There is not enough free disk space for that file.')
        t=secrets.token_hex(8);f=INBOX/t/name;f.parent.mkdir(parents=True)
        with open(f,'wb') as o:
            left=n
            while left:
                x=self.rfile.read(min(left,1<<20))
                if not x:break
                o.write(x);left-=len(x);self.unread=left
        if left:self.unread=0;f.unlink();raise Bad('The upload was cut short. Try again.')
        r=dict(token=t,name=name,kind=intake.kind(name))
        if r['kind']=='script':r['text']=intake.script(f)
        self.reply(r)
    do_HEAD=lambda self:self.do_GET()
    def do_GET(self):
        try:
            if not self.valid():return self.reply(dict(error='Refused.'),403)
            u=urlparse(self.path);p=unquote(u.path)
            if p=='/api/health':return self.reply(dict(ok=True,app='AI Office',version=VERSION,skill_ready=skill.report()['ready']))
            if p=='/api':return self.reply(overview())
            if p=='/api/options':return self.reply(options())
            m=re.fullmatch('/api/p/([0-9a-f]{16})',p)
            if m:
                q=store.load(m[1]);since=parse_qs(u.query).get('since',[''])[0]
                return self.reply(dict(same=True)) if since==str(q['updated']) else self.reply(view(q))
            m=re.fullmatch('/media/([0-9a-f]{16})/(.+)',p)
            if m and ALLOW.fullmatch(m[2]) and '..' not in m[2]:return self.file(store.folder(m[1])/m[2],m[2].startswith(('thumbs/','cast/','takes/')))
            m=re.fullmatch('/library/([0-9a-f]{12})/sheet.jpg',p)
            if m:return self.file(CAST/m[1]/'sheet.jpg')
            m=re.fullmatch(r'/engine/((?:assets/)?[A-Za-z0-9._-]+)?',p)
            if m:return self.file(ENGINE/'dist'/(m[1] or 'index.html'))
            if p=='/':return self.file(WEB/'index.html')
            m=re.fullmatch(r'/([a-z0-9-]+\.(?:js|css|svg|png|jpg|woff2))',p)
            if m:return self.file(WEB/m[1])
            self.reply(dict(error='Not found.'),404)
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
def serve(port=8790):
    DATA.mkdir(parents=True,exist_ok=True);lock=open(DATA/'office.lock','a')
    if not host.lock(lock):sys.exit('AI Office is already running.')
    try:s=Web(('127.0.0.1',port),Handler)
    except OSError:sys.exit(f'Port {port} is used by another program on {host.HERE}. Close it, then open AI Office again.')
    P.office.start();print(f'AI Office on http://127.0.0.1:{port}',flush=True)
    try:s.serve_forever()
    finally:lock.close()
