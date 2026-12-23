"""What differs between Windows and the Mac: locks, open files, finding programs, ending programs, file names, rich text and the key store.
Nothing is rendered. Runs on both systems. Lines marked "acted out" play the Windows side with stand-ins and prove nothing about a real PC; the others use the system they run on."""
import ast,contextlib,ctypes,subprocess,sys,threading,time
from types import SimpleNamespace
from tests.common import *
d=isolate('hosts')
from team import intake,skill,voice
from team.core import *
from team import core,editor
PY=[sys.executable,'-B','-c']
def child(code,*args):return subprocess.Popen([*PY,code,*map(str,args)],cwd=ROOT,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,**host.flags())
def soon(fn,limit=8):
    end=time.time()+limit
    while time.time()<end:
        if fn():return True
        time.sleep(.05)
    return bool(fn())
@contextlib.contextmanager
def swap(obj,**new):
    """Put stand-ins in place for a moment."""
    gone=object();old={k:getattr(obj,k,gone) for k in new}
    for k,v in new.items():setattr(obj,k,v)
    try:yield
    finally:
        for k,v in old.items():delattr(obj,k) if v is gone else setattr(obj,k,v)
print(f'{host.NAME}, Python {sys.version.split()[0]}')
ok('The double-click files are named for this system',all(n.endswith('.cmd' if host.WIN else '.command') for n in(host.SETUP,host.OPEN,host.KEYFILE)) and host.HERE==('this PC' if host.WIN else 'this Mac'),host.SETUP)

# ---- locks
f=d/'one.lock';f.write_text('some text',encoding='utf-8');p=child('import sys;from team import host;f=open(sys.argv[1],"a");print(host.lock(f),flush=True);import time;time.sleep(60)',f)
first=p.stdout.readline().strip();mine=open(f,'a',encoding='utf-8');ok('A second program cannot take the lock',first==b'True' and not host.lock(mine),first)
host.stop(p);p.wait();ok('The lock is free again when its owner dies',soon(lambda:host.lock(mine)));other=open(f,'a',encoding='utf-8');ok('The same program cannot take it twice through another file',not host.lock(other))
host.unlock(mine);ok('It can be given back',host.lock(other));other.close();ok('Closing the file gives it back',soon(lambda:host.lock(mine)));mine.close();ok('The locked file kept its text',f.read_text(encoding='utf-8')=='some text')

# ---- replacing and reading files that are in use
a,b=d/'a.txt',d/'b.txt';a.write_text('new',encoding='utf-8');b.write_text('old',encoding='utf-8');h=open(b,encoding='utf-8');threading.Timer(.4,h.close).start();host.replace(a,b);ok('A file that somebody is reading can be replaced',b.read_text(encoding='utf-8')=='new' and not a.exists())
j=d/'state.json';atomic(j,dict(n=0,text='ü → 🙂'));bad=[];stop=threading.Event()
def reader():
    while not stop.is_set():
        try:
            if core.read(j)['text']!='ü → 🙂':bad.append('mixed text')
        except Exception as e:bad.append(repr(e))
ts=[threading.Thread(target=reader) for _ in range(3)];[t.start() for t in ts]
try:
    for n in range(300):atomic(j,dict(n=n,text='ü → 🙂'))
except Exception as e:bad.append('writer '+repr(e))
stop.set();[t.join() for t in ts];ok('300 saves while three readers read: nothing fails, nothing is half written',not bad and core.read(j)['n']==299,bad[:2]);ok('No temporary file stays behind',not list(d.glob('.*.tmp')))
tries=[]
def busy(*x):
    tries.append(x)
    if len(tries)<4:raise PermissionError(13,'in use')
with swap(host,WIN=True),swap(host.os,replace=busy):host.replace('x','y')
ok('Acted out: a file in use is tried again',len(tries)==4)
def never():raise PermissionError(13,'in use')
with swap(host,WIN=True):refused('Acted out: a file that never comes free is reported',lambda:host.again(never,.1),PermissionError)
tries.clear()
with swap(host,WIN=False):refused('On the Mac a real refusal is reported at once',lambda:host.again(lambda:busy(1)),PermissionError);ok('It is not tried again there',len(tries)==1)
x=d/'folder/inside';x.mkdir(parents=True);(x/'file').write_text('x',encoding='utf-8');ok('A folder can be cleared',host.clear(d/'folder') and not (d/'folder').exists());host.drop(d/'not there');host.copy(b,d/'c.txt');ok('Copies are exact',digest(b)==digest(d/'c.txt'))

# ---- finding programs
for n in('ffmpeg','ffprobe','node'):t=host.tool(n);ok(f'{n} is found with its full path',t and Path(t).is_absolute() and Path(t).exists(),t)
ok('An unknown program is not found',host.tool('no-such-program-9000') is None);refused('A missing program is named, with what to do',lambda:core.run('no-such-program-9000','-v'),Blocked,'was not found on '+host.HERE)
with contextlib.suppress(Blocked):core.run('ffmpeg','-version')
t=d/'late';t.mkdir();old=os.environ['PATH'];os.environ['PATH']=old+os.pathsep+str(t);n='late-program-9000';ok('Not there yet',host.tool(n) is None)
g=t/(n+('.cmd' if host.WIN else ''));g.write_text('@echo off\r\n' if host.WIN else '#!/bin/sh\n',encoding='utf-8');g.chmod(0o755);ok('A program installed a moment ago is found without a restart',host.tool(n) and Path(host.tool(n)).name.lower()==g.name.lower());g.unlink();ok('A removed one is forgotten',host.tool(n) is None);os.environ['PATH']=old
rows=[p for p in host.path().split(os.pathsep)];ok('No folder is searched twice',len(rows)==len({os.path.normcase(p) for p in rows}),len(rows))
reg={('HKEY_LOCAL_MACHINE','Path'):os.pathsep.join(['/machine/tools','/machine/tools']),('HKEY_CURRENT_USER','Path'):'/user/tools'}
with swap(host,WIN=True,registry=lambda root,key,name=None:reg.get((root,name),'')):rows=host.path().split(os.pathsep);ok('Acted out: tools from a fresh installer are searched, once each',rows.count('/machine/tools')==1 and '/user/tools' in rows)
if host.WIN:ok('The registry gives a search path',bool(host.registry('HKEY_LOCAL_MACHINE',r'SYSTEM\CurrentControlSet\Control\Session Manager\Environment','Path')));ok('A missing registry entry is simply empty',host.registry('HKEY_CURRENT_USER','Software\\No such thing 9000')=='')
ok('The browser is always named, even when it is missing',isinstance(host.chrome(),Path),f'{host.chrome()} · {"there" if host.chrome().exists() else "not there"}')
pf=d/'pf';keep={k:os.environ.get(k) for k in('AI_OFFICE_CHROME','ProgramFiles','ProgramFiles(x86)','LOCALAPPDATA')};os.environ.pop('AI_OFFICE_CHROME',None);os.environ.update({'ProgramFiles':str(pf),'ProgramFiles(x86)':str(pf/'x86'),'LOCALAPPDATA':str(pf/'local')})
edge,chrome=pf/'x86/Microsoft/Edge/Application/msedge.exe',pf/'local/Google/Chrome/Application/chrome.exe'
with swap(host,WIN=True,registry=lambda *a:''):
    none=host.chrome();edge.parent.mkdir(parents=True);edge.touch();only=host.chrome();chrome.parent.mkdir(parents=True);chrome.touch();both=host.chrome()
    ok('Acted out: Chrome first, Edge if there is no Chrome, a clear name if there is neither',none.name=='chrome.exe' and not none.exists() and only==edge and both==chrome)
    os.environ['AI_OFFICE_CHROME']=str(d/'my browser.exe');ok('A chosen browser wins',host.chrome()==d/'my browser.exe')
for k,v in keep.items():os.environ.pop(k,None) if v is None else os.environ.__setitem__(k,v)

# ---- ending programs together with what they started
TICK='import sys,time\nwhile True:\n    open(sys.argv[1],"a",encoding="utf-8").write(".");time.sleep(.03)'
# like the engine: on the Mac it is asked to finish and ends its own helper, on Windows it gets no chance to
BOSS='import signal,subprocess,sys,time\nc=subprocess.Popen([sys.executable,"-B","-c",sys.argv[1],sys.argv[2]])\nif sys.platform!="win32":signal.signal(signal.SIGTERM,lambda *a:(c.kill(),c.wait(),sys.exit(143)))\nprint("up",flush=True)\ntime.sleep(60)'
def quiet(f):
    """True when nothing writes to the file any more."""
    time.sleep(.3);n=f.stat().st_size;time.sleep(.6);return f.stat().st_size==n
f=d/'tick';p=child(BOSS,TICK,f);p.stdout.readline();up=soon(lambda:f.exists() and f.stat().st_size>3);host.stop(p);p.wait(10);ok('Stopping a program also ends what it started',up and quiet(f));host.stop(p);host.stop(None);ok('Stopping something that already ended is harmless',True)
asked=[]
with swap(host,WIN=True),swap(subprocess,run=lambda a,**k:asked.append((a,k))):host.stop(SimpleNamespace(pid=4242,poll=lambda:None if not asked else 1))
ok('Acted out: Windows ends the whole family of programs, without a window',asked and Path(asked[0][0][0].replace(chr(92),'/')).name=='taskkill.exe' and asked[0][0][1:]==['/PID','4242','/T','/F'] and asked[0][1].get('creationflags')==host.NO_WINDOW,asked and asked[0][0])
f=d/'tick2';ctx=Ctx('0'*16,{});refused('A tool that takes too long is stopped',lambda:ctx.process([*PY,BOSS,TICK,f],timeout=3),Blocked,'took too long');ok('Its helper is gone too',f.exists() and quiet(f))
refused('A tool that falls silent is stopped',lambda:Ctx('0'*16,{}).process([*PY,'import time;print(1,flush=True);time.sleep(60)'],timeout=None,idle=1.5),Blocked,'no sign of life')
rows=[];code,_,_=Ctx('0'*16,{}).process([*PY,'import time\nfor i in range(8):print(i,flush=True);time.sleep(.5)'],line=rows.append,timeout=None,idle=2.5);ok('A slow tool that keeps reporting may finish',code==0 and len(rows)==8,len(rows))
f=d/'tick3';ctx=Ctx('0'*16,{});threading.Thread(target=lambda:(soon(lambda:f.exists() and f.stat().st_size>3),ctx.cancel()),daemon=True).start();t0=time.time();refused('Cancel stops a running tool',lambda:ctx.process([*PY,BOSS,TICK,f]),Cancelled);ok('Within a few seconds, helper included',time.time()-t0<20 and quiet(f),f'{time.time()-t0:.1f} s')
code,out,_=Ctx('0'*16,{}).process([*PY,'import sys;sys.stdout.buffer.write(sys.stdin.buffer.read())'],stdin='ü → 🙂');ok('Text goes to a tool and back unchanged',code==0 and out=='ü → 🙂',out)
with host.awake():pass
ok('Keeping the computer awake starts and ends cleanly',True);calls=[]
def state(v):calls.append(v);return 0x80000000
with swap(host,WIN=True),swap(ctypes,WinDLL=lambda *a,**k:SimpleNamespace(SetThreadExecutionState=state)):
    with host.awake():pass
ok('Acted out: Windows is asked to stay awake, then released',calls==[0x80000001,0x80000000],[hex(c) for c in calls])
with swap(host,WIN=True),swap(ctypes,WinDLL=never):
    with host.awake():calls.append('work')
ok('Acted out: the work goes on if that is refused',calls[-1]=='work')

import audio
def short(answer):
    def ask(p,b,n):b.value=answer;return len(answer)
    return lambda *a,**k:SimpleNamespace(GetShortPathNameW=ask)
odd='C:\\Users\\José\\AI Office\\data';keep={k:os.environ.get(k) for k in('ProgramData','PUBLIC')};src=d/'José'/'espeak-ng-data';src.mkdir(parents=True);(src/'phontab').write_text('x',encoding='utf-8')
if not host.WIN:ok('On the Mac paths and voices stay as they are',host.narrow('/Users/José/x')=='/Users/José/x' and audio.speech_data() is None)
with swap(host,WIN=True):
    ok('Acted out: a plain path is used as it is',host.narrow('C:\\AI Office')=='C:\\AI Office')
    with swap(ctypes,WinDLL=short('C:\\Users\\JOS~1\\AIOFFI~1\\data')):ok('Acted out: a path with an accent gets its short name',host.narrow(odd)=='C:\\Users\\JOS~1\\AIOFFI~1\\data')
    import espeakng_loader
    with swap(ctypes,WinDLL=short(odd)):
        os.environ.update(ProgramData=str(d/'program data'),PUBLIC='');to=host.shared(src,'espeak-test');ok('Acted out: without short names the data is copied once to a plain place',host.narrow(odd)=='' and to and to.isascii() and (Path(to)/'phontab').exists() and host.shared(src,'espeak-test')==to and len(list(Path(to).parent.iterdir()))==1,to)
        with swap(espeakng_loader,get_data_path=lambda:str(src)),swap(ctypes,WinDLL=short('C:\\JOS~1')):
            c=audio.speech_data();ok('Acted out: eSpeak is given the copy, by a path that stays plain',c and str(Path(c.data_path).resolve()).isascii() and (Path(c.data_path)/'phontab').exists())
            os.environ['ProgramData']='';refused('Acted out: if no place works, it says what to do',audio.speech_data,Blocked,'cannot be used from this folder')
for k,v in keep.items():os.environ.pop(k,None) if v is None else os.environ.__setitem__(k,v)

# ---- names and lists of files
for n in('CON','prn','Aux','NUL','com1','LPT9'):ok(f'“{n}” is not used as a file name',slug(n).lower()!=n.lower() and slug(n).startswith(n),slug(n))
ok('Ordinary titles keep their name',slug('Console wars')=='Console wars' and slug('Com 10')=='Com 10' and slug('What? A lamp: part 2...')=='What A lamp part 2');ok('No name ends in a dot or a space',all(slug(t)==slug(t).rstrip(' .') for t in('The end. ','...','a'*47+' bcd','CON '*20)))
odd=d/"it's a tést 100%";odd.mkdir();parts=[odd/'a.mp4',odd/'b.mp4']
for f,c in zip(parts,('red','blue')):core.run('ffmpeg','-v','error','-y','-f','lavfi','-i',f'color={c}:s=64x64:d=0.5:r=30','-pix_fmt','yuv420p',f)
lst=odd/'list.txt';lst.write_text(editor.joined(parts),encoding='utf-8',newline='\n');core.run('ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',lst,'-c','copy',odd/'both.mp4');ok('Scenes are joined in a folder with an apostrophe, an accent and a percent sign',probe(odd/'both.mp4')['frames']==30)

# ---- rich text without any other program
R=lambda t:intake.rtf(t.encode('latin-1'))
for name,t,want in(
 ('Paragraphs, lines and tabs',r'{\rtf1\ansi One\par Two\line Three\tab Four}','One\nTwo\nThree\tFour'),
 ('Line breaks in the file itself mean nothing','{\\rtf1 One\r\n two\\par\r\nThree}','One two\nThree'),
 ('Old Windows letters',r"{\rtf1\ansi\ansicpg1252 caf\'e9 \'93hi\'94 it\'92s}",'café “hi” it’s'),
 ('Characters with a stand-in',r"{\rtf1\ansi\uc1 it\u8217's \u8220\'93hi\u8221\'94 \u-3913?}",'it’s “hi” '+chr(65536-3913)),
 ('Stand-ins of another length',r'{\rtf1{\uc0 a\u233 b}{\uc3 \u233 abcd}\u233 ef}','aébédéf'),
 ('Emoji in two halves',r'{\rtf1 ok \u-10179?\u-8640?!}','ok '+chr(0x1F640)+'!'),
 ('Brackets and backslashes',r'{\rtf1 a \{b\} c\\d}','a {b} c\\d'),
 ('Fonts, colours, styles, details and pictures stay out',r'{\rtf1{\fonttbl{\f0 Arial;}}{\colortbl;\red0;}{\stylesheet{\s1 Heading;}}{\info{\title Secret}{\author Someone}}{\*\generator Word;}{\pict\pngblip 89504e47}\f0\fs24 Only this.}','Only this.'),
 ('Raw picture data cannot confuse it','{\\rtf1 a{\\pict\\bin5 }}{{\\ }b}','ab'),
 ('Bold and nested groups',r'{\rtf1 {\b Bold {\i both}} plain}','Bold both plain'),
 ('Dashes and curly quotes',r'{\rtf1 a\emdash b \ldblquote c\rdblquote}','a—b “c”'),
 ('Another code page',r"{\rtf1\ansi\ansicpg1251 \'cf\'f0\'e8}",'При'),
 ('Tables, one cell per line',r'{\rtf1 \trowd a\cell b\cell\row c\uc0\u8232 d}','a\nb\n\nc\nd'),
 ('A file cut short',r'{\rtf1 Half a li','Half a li')):ok(name,R(t)==want,repr(R(t)))
mac=r'''{\rtf1\ansi\ansicpg1252\cocoartf2822
\cocoatextscaling0\cocoaplatform0{\fonttbl\f0\fswiss\fcharset0 Helvetica;}
{\colortbl;\red255\green255\blue255;}
{\*\expandedcolortbl;;}
\paperw11900\paperh16840\margl1440\margr1440\vieww11520\viewh8400\viewkind0
\pard\tx720\pardirnatural\partightenfactor0

\f0\fs24 \cf0 A tiny robot\'92s lamp.\
It waited.}''';ok('A TextEdit file',R(mac)=='A tiny robot’s lamp.\nIt waited.',repr(R(mac)))
word=r'{\rtf1\adeflang1025\ansi\ansicpg1252\uc1\deff0{\fonttbl{\f0\fbidi \froman\fcharset0\fprq2{\*\panose 02020603050405020304}Times New Roman;}}{\*\rsidtbl \rsid1}{\header\pard Page top\par}\pard\plain \ltrpar\ql {\rtlch\fcs1 \af0 \ltrch\fcs0 \insrsid1 First line.}{\par }{\field{\*\fldinst HYPERLINK "http://x.example"}{\fldrslt linked words}}\par }';ok('A Word file',R(word)=='First line.\nlinked words\n',repr(R(word)))
refused('Something that is not rich text',lambda:R('hello'),Bad,'could not be read');refused('Endless brackets',lambda:R('{\\rtf1 '+'{'*5000),Bad,'too complicated');refused('A giant file',lambda:intake.rtf(b'{\\rtf1 '+b' '*20_000_001),Bad,'too large')
t0=time.time();R('{\\rtf1{\\pict '+('89504e47'*16+'\n')*60000+'}done}');ok('A large picture is skipped quickly',time.time()-t0<5,f'{time.time()-t0:.2f} s')
ok('Text files from older Windows programs',intake.plain_text('It’s é'.encode('utf-16'))==intake.plain_text('It’s é'.encode('cp1252'))==intake.plain_text(b'\xef\xbb\xbf'+'It’s é'.encode())=='It’s é')

# ---- voices without the Apple-only narrator
with swap(voice,POSSIBLE=False):
    items=[i['name'] for i in skill.report()['items']];ok('A PC is not told that the Apple-only narrator is missing',not any('Narrator' in n for n in items),items)
    ok('Every voice offered there can speak there',not set(voice.available())&set(voice.NARRATORS) and all(n in voice.available() for k in voice.KINDS.values() for n in k) and len(voice.available())>15,voice.KINDS['narrator']);refused('Choosing the Apple-only narrator there is explained',lambda:voice.check(dict(name='nd_alistair')),Bad,'Apple silicon')
os.environ['AI_OFFICE_SOFTWARE']='1';soft=skill.gpu();os.environ.pop('AI_OFFICE_SOFTWARE');ok('Drawing without a graphics chip can be asked for',(soft,skill.gpu())==('software','auto'))

from team import animator
e=dict(cast=[dict(who='a')],set='porch');k=animator.key(e,{},30,[1080,1920],animator.FINAL)
with swap(skill,gpu=lambda:'software'):ok('Then frames are drawn at their real size, and kept apart from the others',animator.quality(animator.FINAL)==dict(ss=1,crf=15) and animator.key(e,{},30,[1080,1920],animator.FINAL)!=k)
ok('With a graphics chip finished scenes keep their name',k==keyof(['shot1',skill.stamp(),dict(e),{},30,[1080,1920],animator.FINAL,FPS])[:32] and animator.quality(animator.DRAFT)==animator.DRAFT)
for v,good in(('v18.20.4',0),('v20.18.1',0),('v20.19.0',1),('v21.7.3',0),('v22.11.0',0),('v22.12.0',1),('v24.1.0',1)):
    skill._version.cache_clear()
    with swap(subprocess,run=lambda *a,**k:SimpleNamespace(stdout=v+'\n')):ok(f'Node.js {v} is {"accepted" if good else "refused"}',skill.node_version()==(bool(good),v[1:]),skill.node_version())
skill._version.cache_clear();ok('The installed Node.js is measured',skill.node_version()[1][:1].isdigit(),skill.node_version())

# ---- the key store, with an entry of its own that is removed again
T=f'AI Office test {secrets.token_hex(4)}/throwaway';K='sk-test-'+secrets.token_hex(20)+'-Az_09';assert T!=host.SECRET
try:
    ok('Nothing is saved at first',host.secret_get(T)=='');host.secret_set(K,T);ok('A key is saved and read back',host.secret_get(T)==K);host.secret_set(f'  {K}2\n',T);ok('A new key takes the place of the old one',host.secret_get(T)==K+'2')
finally:host.secret_delete(T)
ok('It can be removed',host.secret_get(T)=='');host.secret_delete(T);ok('Removing it twice is harmless',True)
for v,why in(('','nothing'),('short','a word'),('two words in here','a sentence'),('sk-"quote-123456','quotes'),('sk-line\nbreak-123','two lines')):refused(f'{why} is not taken for a key',lambda:host.secret_set(v,T),ValueError,'does not look like a key')
if host.MAC:
    seen=[]
    def spy(*args,stdin=None):seen.append(args);return SimpleNamespace(returncode=0,stdout=K)
    with swap(host,_keychain=spy):host.secret_set(K,T)
    ok('The key is never part of a command line',seen and K not in str(seen),seen[0])
box={}
class Vault:
    """The Windows Credential Manager, acted out with the same structures."""
    def CredReadW(self,name,kind,flags,out):
        if name not in box:return 0
        out._obj.contents=box[name][0];return 1
    def CredWriteW(self,ref,flags):
        c=ref._obj;box[c.TargetName]=(c,ctypes.string_at(c.CredentialBlob,c.CredentialBlobSize),c.Type,c.Persist);return 1
    def CredDeleteW(self,name,kind,flags):return int(box.pop(name,None) is not None)
    def CredFree(self,p):box['freed']=box.get('freed',0)+1
with swap(host,WIN=True,_vault=Vault):host.secret_set(K,T);raw=box[T][1:];got=host.secret_get(T);host.secret_delete(T);ok('Acted out: the key goes through the Windows structures and back',got==K and raw==(K.encode('utf-16-le'),1,2) and box=={'freed':1} and host.secret_get(T)=='')

# ---- habits that break on Windows, looked for in the source
def habits(f):
    out=[]
    for n in ast.walk(ast.parse(f.read_text(encoding='utf-8'))):
        if isinstance(n,(ast.Import,ast.ImportFrom)) and 'fcntl' in [a.name for a in n.names]:out.append((n.lineno,'fcntl'))
        if not isinstance(n,ast.Call):continue
        name=n.func.attr if isinstance(n.func,ast.Attribute) else getattr(n.func,'id','');keys={k.arg:k.value for k in n.keywords};first=n.args[0] if n.args else None;owner=getattr(getattr(n.func,'value',None),'id','')
        if None in keys and name!='open':keys.setdefault('encoding',None)
        if name in('read_text','write_text') and 'encoding' not in keys:out.append((n.lineno,name+' without utf-8'))
        if name=='open' and owner in('','os') and isinstance(n.func,ast.Name) and 'encoding' not in keys:
            mode=n.args[1] if len(n.args)>1 else keys.get('mode');mode=getattr(mode,'value','r')
            if 'b' not in str(mode) and mode!='a':   # 'a' without text is how lock files are opened
               out.append((n.lineno,'open without utf-8'))
        if name in('run','Popen') and owner=='subprocess':
            if 'text' in keys and 'encoding' not in keys:out.append((n.lineno,name+' without utf-8'))
            if isinstance(first,ast.List) and first.elts and getattr(first.elts[0],'value',None) in('ffmpeg','ffprobe','node','open','cp','textutil'):out.append((n.lineno,f'{first.elts[0].value} by its bare name'))
    return out
found=[(f.relative_to(ROOT).as_posix(),*x) for f in sorted([*ROOT.glob('*.py'),*ROOT.glob('team/*.py'),*ROOT.glob('tests/*.py')]) if f.name!='host.py' for x in habits(f)];ok('No file relies on Mac-only habits',not found,found)
done(d)
