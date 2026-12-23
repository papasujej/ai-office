"""Automatic films: from one request to the exported package without another step, and every place where that has to stop.
Without an argument nothing is rendered: the heavy stages are stand-ins, the queue, the writer, the gates and the packing are real.
With the argument "render" it makes one real 15 second film from nothing with the built-in writer. That takes several minutes."""
import sys
from tests.common import *
REAL='render' in sys.argv[1:]
d=isolate('auto')
from team import api,brain,cast,claude_api,delivery,revise,storyboard,voice
from team import producer as P
from team.core import *
brain.configure(writer='builtin')
def drain(limit=200):
    """The worker thread's loop, run here until nothing is waiting. Returns the order in which films had their turns."""
    order=[]
    while P.office.q and len(order)<limit:
        a,j=P.office.q.popleft();order.append(a);P.office.work(a,j);P.office.now=None
    return order
load=store.load
final=lambda p:p['approval'].get('final')

if REAL:
    # ---- B: one real film
    t0=time.time();pid=api.perform(dict(op='create',auto=True,length=15))['id'];drain();p=load(pid);j=p['job'];ok('One request makes a finished film',j['status']=='done' and len(p.get('exports') or [])==1,f'{j["status"]}: {j.get("error") or p["title"]}, {time.time()-t0:.0f} s')
    if not p.get('exports'):
        for e in p['events'][-12:]:print('   ',e)
        print('Its files are in',d);done(d,True);sys.exit(1)
    x=p['exports'][-1];out=Path(x['folder']);names={f.name for f in out.iterdir()};tail=' - captions.mp4';n=next(f.name[:-len(tail)] for f in out.iterdir() if f.name.endswith(tail));need={f'{n}{tail}',f'{n} - clean.mp4',f'{n}.srt','Cover.jpg','Posting copy.txt','Credits and sources.md','Manifest.json','Editable scenes.json','Engine scene data.json',f'{n}.zip'};ok('Every file is in Finished videos',need<=names,sorted(need-names) or out.name)
    for k in('captions','clean'):q=probe(out/f'{n} - {k}.mp4');ok(f'The {k} film is complete',(q['width'],q['height'],q['fps'],q['video'],q['audio'])==(1080,1920,30,'h264','aac') and 9<=q['seconds']<=24 and abs(q['frames']/30-q['seconds'])<.1,q)
    c=p['cuts'][-1];ok('The review left nothing to fix',not [i for i in c['review']['issues'] if i['level']=='fix'],[i['text'] for i in c['review']['issues']]);text=(out/'Credits and sources.md').read_text(encoding='utf-8');ok('The credits say who wrote it and that nobody watched it','built-in writer' in text and 'approved automatically' in text and 'No person had watched' in text);ok('The exported bytes are the reviewed bytes',digest(out/f'{n}{tail}')==c['files']['captioned.mp4'])
    print('Watch it here:',out);done(d,True);sys.exit()

# ---- A: stand-ins for everything that needs the engine, a voice or a browser
plan={}   # film -> stage -> what goes wrong there: a list is used up one by one, anything else happens every time
class PowerCut(BaseException):pass
made=[]
def stand_in(name,fn):
    def run(p,ctx):
        made.append((p['id'],name));todo=plan.get(p['id'],{}).get(name);what=(todo.pop(0) if todo else None) if isinstance(todo,list) else todo
        if what:what(p,ctx)
        return fn(p,ctx)
    P.STAGES[name].run=run
def cut_(p,ctx):
    n=len(p['cuts'])+1;f=ctx.folder/'cuts'/str(n);f.mkdir(parents=True,exist_ok=True)
    for k in delivery.FILES:(f/k).write_bytes(json.dumps(dict(file=k,film=p['id'],cut=n)).encode())
    facts=dict(seconds=15.0,width=1080,height=1920,fps=30,bytes=100)
    return dict(cuts=p['cuts']+[dict(n=n,at=time.time(),basis=revise.basis(p),engine='stand-in',skill='stand-in',seconds=15.0,facts=dict(clean=facts,captioned=facts),loudness=dict(lufs=-14.0),files={k:digest(f/k) for k in delivery.FILES},made=[],reused=[],note='',shots=[])]),'cut'
issues={}
def review_(p,ctx):c=copy.deepcopy(p['cuts']);c[-1]['review']=dict(issues=issues.get(p['id'],[]),looked=False);return dict(cuts=c),'reviewed'
name=next(iter(voice.available()),None) or next(iter(voice.VOICES))
stand_in('audition',lambda p,ctx:(dict(voices={l['who']:dict(name=name,speed=1,pitch=1,fx='',by='audition') for l in storyboard.lines(p)}),'voices'))
stand_in('voice',lambda p,ctx:(dict(takes={}),'takes'))
stand_in('staging',lambda p,ctx:(dict(board=p['board'],staging=[],thumbs={}),'checked'))
stand_in('preview',lambda p,ctx:(dict(preview=dict(key='0'*16,scenes=[1],shots=[],seconds=6,facts={},passed=True,issues=[],at=time.time(),basis=revise.basis(p))),'preview'))
stand_in('animate',lambda p,ctx:(dict(render=dict(keys=[],made=[],reused=[],basis=revise.basis(p),seconds=1)),'animated'))
cast.sheets=lambda *a,**k:None   # no drawings either
stand_in('edit',cut_);stand_in('review',review_)
def make(**k):
    a=api.perform(dict(op='create',**{'auto':True,'length':15,**k}));return a['ids'] if k.get('count') else a['id']
def boom(text):
    def go(p,ctx):raise Blocked(text,'Do something.')
    return go
def cut_power(p,ctx):raise PowerCut
def restart():
    """The program ended without a word and starts again."""
    P.office=type(P.office)();P.office.recover()
def crash():
    try:drain()
    except PowerCut:return True
    return False

# ---- the straight way
a=make();ok('An automatic film needs one request',len(P.office.q)==1 and load(a)['brief']['auto'] is True);drain();p=load(a);ok('It goes all the way to the export',p['job']['status']=='done' and len(p['cuts'])==1 and len(p.get('exports') or [])==1,p['job'].get('error') or p['title'])
if not p.get('exports'):
    for e in p['events'][-8:]:print('   ',e)
    done(d);sys.exit(1)
ok('Both approvals are marked as automatic',p['approval']['concept']['by']==p['approval']['final']['by']=='auto');text=json.dumps(p['events'],ensure_ascii=False);ok('The log says Automatic mode and never You','"Automatic mode"' in text and '"You"' not in text)
out=Path(p['exports'][-1]['folder']);text=(out/'Credits and sources.md').read_text(encoding='utf-8');ok('The credits are honest','approved automatically' in text and 'No person had watched' in text and 'built-in writer' in text and 'approved by a person' not in text);ok('So are the manifest and the posting text',read(out/'Manifest.json')['approved_by']=='automatic mode' and 'No person has watched' in (out/'Posting copy.txt').read_text(encoding='utf-8'))
v=api.view(p);ok('The page is told: finished, automatic, not watched',v['next']['op']=='reveal' and host.FOLDERS in v['next']['label'] and v['auto'] and v['approval']['final']['by']=='auto' and not v['cuts'][-1].get('seen') and v['progress']==1,v['next'])
n=len(made);restart();ok('A finished film is not started again after a restart',not P.office.q and len(made)==n)
# ---- a person watches it later
tok=delivery.token(p['cuts'][-1],p);api.perform(dict(op='seen',id=a,cut=1,token=tok));ok('Playing it is remembered, and is not an approval',bool(load(a)['cuts'][-1].get('seen')) and final(load(a))['by']=='auto')
refused('An approval needs somebody who watched',lambda:api.perform(dict(op='approve_cut',id=a,rev=load(a)['rev'],cut=1,token=tok)),Bad,'play')
refused('The page cannot claim to be automatic mode',lambda:api.perform(dict(op='approve_cut',id=a,rev=load(a)['rev'],cut=1,token=tok,by='auto')),Bad,'not supported')
api.perform(dict(op='approve_cut',id=a,rev=load(a)['rev'],cut=1,token=tok,watched=True));drain();p=load(a);text=(out/'Credits and sources.md').read_text(encoding='utf-8');ok('A person can approve the same cut later, and the papers follow',final(p)['by']=='owner' and 'approved by a person' in text and read(out/'Manifest.json')['approved_by']=='a person' and len(p['exports'])==1)

# ---- several at once, two of them with problems
ids=make(count=3,topic='A lighthouse that is afraid of the dark');ok('Three films make three projects',len(set(ids))==3 and [x[0] for x in P.office.q]==ids);ok('Each knows how many come first',[P.office.ahead(i) for i in ids]==[0,1,2])
issues[ids[0]]=[dict(level='fix',n=2,text='Nothing moves in this scene.',kind='still')];plan[ids[1]]=dict(preview=[boom('The motion preview did not pass: Nothing moves.')]);order=drain();x,y,z=map(load,ids);ok('They are made in order',order==ids)
ok('A cut with something to fix waits for eyes and says why',x['job']['status']=='eyes' and 'needs your eyes' in x['job']['error'] and 'Nothing moves' in x['job']['error'] and not final(x) and not x.get('exports'),x['job']['error']);ok('The page then offers the normal approval',api.view(x)['next']['op']=='approve_cut',api.view(x)['next'])
ok('A failed motion preview stops that film too',y['job']['status']=='blocked' and 'needs your eyes' in y['job']['error'] and not y['cuts'],y['job']['error']);ok('The next film is finished all the same',z['job']['status']=='done' and len(z.get('exports') or [])==1,z['job'].get('error'))
ok('Same topic, different stories',len({q['idea']['premise'] for q in(x,y,z)})==3,[q['title'] for q in(x,y,z)])
refused('Automatic mode cannot approve a cut with something to fix',lambda:P.approve_cut(copy.deepcopy(x),1,delivery.token(x['cuts'][-1],x),None,by='auto'),P.Eyes,'eyes')
api.perform(dict(op='approve_cut',id=ids[0],rev=x['rev'],cut=1,token=delivery.token(x['cuts'][-1],x),watched=True));drain();x=load(ids[0]);ok('A person who watched it may approve it anyway',final(x)['by']=='owner' and len(x['exports'])==1)
z['cuts'][-1]['files']['clean.mp4']='0'*64;refused('Changed files are never approved',lambda:P.approve_cut(z,1,delivery.token(z['cuts'][-1],z),None,by='auto'),Blocked,'changed')
for bad in(0,11,2.5,True,'3'):refused(f'{bad!r} films are refused',lambda:make(count=bad),Bad,'from 1 to 10')
refused('A script makes one film',lambda:make(count=2,script=SCRIPT),Bad,'script')

# ---- manual films, and switching
m=make(auto=False);drain();p=load(m);ok('A manual film waits for the concept',p['job']['status']=='done' and not p['approval'].get('concept') and api.view(p)['next']['op']=='approve' and not p.get('script'),api.view(p)['next']);api.perform(dict(op='approve',id=m,rev=p['rev'],key=P.concept_key(p)));drain();p=load(m);ok('Then it waits for the final cut',len(p['cuts'])==1 and not final(p) and api.view(p)['next']['op']=='approve_cut');ok('The person who approved is on record',p['approval']['concept']['by']=='owner')
refused('An old page cannot switch it',lambda:api.perform(dict(op='auto',id=m,rev=p['rev']-1,on=True)),api.Stale);n=len(made);api.perform(dict(op='auto',id=m,rev=p['rev'],on=True));drain();p=load(m);ok('Switching to automatic finishes it, without making anything twice',final(p) and final(p)['by']=='auto' and len(p['exports'])==1 and len(p['cuts'])==1 and len(made)==n,len(made)-n)
m=make();plan[m]=dict(animate=[lambda p,ctx:api.perform(dict(op='auto',id=p['id'],rev=load(p['id'])['rev'],on=False))]);drain();p=load(m);ok('Switched to manual while it is being made, the final cut waits',p['job']['status']=='done' and len(p['cuts'])==1 and not final(p) and not p.get('exports'))
m=make();plan[m]=dict(edit=[boom('Stop here.')]);drain();p=load(m);b=copy.deepcopy(p['board']);b['shots'].pop();api.perform(dict(op='scenes',id=m,rev=p['rev'],board=b));p=load(m);ok('A change by hand switches automatic off',not p['brief']['auto'] and any('changed by hand' in e['text'] for e in p['events']));api.perform(dict(op='update',id=m,rev=p['rev']));drain();p=load(m);ok('and the final cut waits for that person',len(p['cuts'])==1 and not final(p))
s=make(script=SCRIPT);drain();p=load(s);spoken=[l['text'] for l in storyboard.lines(p)] if p.get('script') else [];ok('A supplied script goes through word for word',p['job']['status']=='done' and ' '.join(spoken).split()==SCRIPT.split(),p['job'].get('error') or spoken)
r=make(auto=False);drain();one=load(r)['idea']['premise'];api.perform(dict(op='redo',id=r,rev=load(r)['rev'],note='Something else.'));drain();p=load(r);ok('Asking for another idea brings another one',p['job']['status']=='done' and p['idea']['premise']!=one,p['title'])

p=load(a);who=next(iter(p['voices']));away=[n for n in voice.VOICES if n not in voice.available()]+['no_such_voice'];refused('Only voices of this computer can be auditioned',lambda:api.perform(dict(op='audition',id=a,who=who,names=away[:3])),Bad,'voices')
heard=[];old=voice.audition;voice.audition=lambda p,ctx,who,text,names,base:heard.extend(names) or [dict(voice=dict(name=n)) for n in names];P.office.add(a,'voices',who=who);drain();voice.audition=old;ok('Without a choice it auditions voices that are here',heard and set(heard)<=set(voice.available()),heard)

# ---- a rejected key stops the film. Nobody else writes it unnoticed
old=(brain.key,P.ideas.run)
def reject(p,ctx):brain._seen.update(at=0,bad=keyof('test-key'));raise claude_api.Refused('Anthropic did not accept the saved API key.','Add a working key, then press Retry.')
brain.key=lambda:'test-key';P.ideas.run=reject;brain.configure(writer='auto');ids=make(count=2);order=drain();rows=[load(i) for i in ids];ok('A rejected key stops each film with the reason, never the built-in writer',order==ids and all(q['job']['status']=='blocked' and 'did not accept' in q['job']['error'] and not q.get('idea') for q in rows),rows[0]['job']['error'])
ok('Check again does not call a rejected key good',not api.perform(dict(op='check'))['writer']['ready']);brain.key,P.ideas.run=old;brain._seen.update(at=0,bad=None);brain.configure(writer='builtin')

# ---- interruptions
f=make();g=make();plan[f]=dict(animate=[cut_power]);ok('The power goes while a film is made',crash() and load(f)['job']['status']=='working');restart();ok('Both films are in the queue again, in order',[x[0] for x in P.office.q]==[f,g]);drain();ok('Both are finished without help',all(load(i)['job']['status']=='done' and load(i).get('exports') for i in(f,g)));ok('Finished steps were not repeated',made.count((f,'voice'))==1 and made.count((f,'animate'))==2)
f=make();plan[f]=dict(animate=cut_power);crash();n=0
while n<9:
    restart()
    if not P.office.q:break
    n+=1;crash()
j=load(f)['job'];ok('Without progress it tries again twice, then waits and says so',n==2 and j['status']=='interrupted' and 'three times' in j['error'] and api.view(load(f))['next']['op']=='resume',f'{n}: {j["error"]}');plan.pop(f);api.perform(dict(op='resume',id=f));drain();ok('Resume then finishes it',len(load(f).get('exports') or [])==1)
f=make(auto=False);drain();api.perform(dict(op='approve',id=f,rev=load(f)['rev'],key=P.concept_key(load(f))));plan[f]=dict(voice=[cut_power]);crash();restart();j=load(f)['job'];ok('A manual film waits after an interruption, as before',j['status']=='interrupted' and not P.office.q,j['error'])
gone='The animation engine stopped: gone';f=make();plan[f]=dict(animate=[boom(gone),boom(gone)]);drain();ok('A tool that dies is started again by itself',load(f)['job']['status']=='done' and made.count((f,'animate'))==3)
f=make();plan[f]=dict(animate=boom(gone));drain();ok('but not forever',load(f)['job']['status']=='blocked' and made.count((f,'animate'))==3,load(f)['job']['error'])
f=make();api.perform(dict(op='stop',id=f));ok('A waiting film can be stopped',load(f)['job']['status']=='cancelled' and not P.office.q);restart();ok('It stays stopped after a restart',not P.office.q);api.perform(dict(op='resume',id=f));drain();ok('and can be resumed',len(load(f).get('exports') or [])==1)

# ---- what the page gets
o=api.overview();q=api.options();ok('The page knows the system, the writer and the voices',o['writer']['writer']=='builtin' and q['here']==host.HERE and q['folders']==host.FOLDERS and q['files']['key']==host.KEYFILE and set(q['available'])<=set(q['voices']) and q['many']==10,q['system']);ok('Every row carries its state',all({'auto','ahead','progress','seen','by'}<=set(x) for x in o['projects']))
import http.client,threading
s=api.Web(('127.0.0.1',0),api.Handler);threading.Thread(target=s.serve_forever,daemon=True).start()
def head(path):
    c=http.client.HTTPConnection('127.0.0.1',s.server_port,timeout=5);c.request('GET',path);r=c.getresponse();r.read();c.close();return r.status,r.getheader('Content-Type') or '',r.getheader('Content-Security-Policy') or ''
rows=[head(x) for x in('/','/app.js','/app.css')];ok('Pages, scripts and styles have fixed types',[x[1].split(';')[0] for x in rows]==['text/html','text/javascript','text/css'],[x[:2] for x in rows]);ok('The strict page policy is unchanged',"default-src 'self'" in rows[0][2] and 'unsafe' not in rows[0][2])
def refuse(path,n,kind='application/json',**heads):
    c=http.client.HTTPConnection('127.0.0.1',s.server_port,timeout=20)
    try:c.request('POST',path,b' '*n,{'Content-Type':kind,**heads});r=c.getresponse();r.read();return r.status
    except OSError as e:return type(e).__name__
    finally:c.close()
got=[[refuse('/api',5_000_000) for _ in range(15)],[refuse('/api',5_000_000,'text/plain') for _ in range(15)],[refuse('/api',5_000_000,Origin='https://evil.example') for _ in range(15)],[refuse('/api/upload?name=a.exe',5_000_000) for _ in range(15)]];ok('A refused request always gets its answer, never a cut connection',[set(x) for x in got]==[{413},{403},{403},{400}],[sorted(map(str,set(x))) for x in got])
try:api.Web(('127.0.0.1',s.server_port),api.Handler).server_close();two=True
except OSError:two=False
ok('A second studio cannot take the same port',not two);s.shutdown();s.server_close()
done(d)
