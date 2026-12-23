"""Files the owner brings in: scripts become text, a reference video or picture becomes notes on pace and mood."""
import zipfile
from xml.etree import ElementTree
from .core import *
from . import brain,editor
from .room import O,S
TEXT={'.txt','.md','.srt','.vtt','.docx','.rtf'};SEEN={'.mp4','.mov','.m4v','.webm','.jpg','.jpeg','.png','.webp','.gif'}
def kind(name):
    e=Path(name).suffix.lower();return 'script' if e in TEXT else 'reference' if e in SEEN else None
# parts of an RTF file that hold settings, pictures or notes instead of the text itself
SKIP=set('fonttbl colortbl stylesheet info pict object objdata listtable listoverridetable rsidtbl filetbl revtbl themedata colorschememapping datastore latentstyles xmlnstbl mmathPr generator header headerl headerr headerf footer footerl footerr footerf footnote annotation atnid atnauthor fldinst bkmkstart bkmkend xe tc listtext pntext nonshppict shpinst'.split())
SAYS=dict(par='\n',line='\n',sect='\n',page='\n',row='\n',softline='\n',tab='\t',cell='\n',emdash='\u2014',endash='\u2013',lquote='\u2018',rquote='\u2019',ldblquote='\u201c',rdblquote='\u201d',bullet='\u2022',emspace=' ',enspace=' ',qmspace=' ')
RTF=re.compile(r"\\([A-Za-z]{1,32})(-?\d{1,10})? ?|\\'([0-9A-Fa-f]{2})|\\(.)|([{}])|([^\\{}]+)",re.S)
def rtf(data):
    """The words of a rich text file, read here without any other program. Formatting, pictures and notes are left out."""
    if len(data)>20_000_000:raise Bad('That document is too large.')
    x=data.decode('latin-1');at=x.find('{\\rtf',0,64);out=[];raw=bytearray();page='cp1252';stack=[];skip=False;uc=1;left=n=0   # one character per byte, so counting stays exact
    if at<0:raise Bad('That document could not be read. Save it as text and try again.')
    def say(t=''):
        if raw:out.append(raw.decode(page,'replace'));raw.clear()
        if t:out.append(t)
    while m:=RTF.match(x,at):
        at=m.end();n+=1;word,num,code,sign,brace,text=m.groups()
        if n>2_000_000 or len(stack)>1000:raise Bad('That document is too complicated. Save it as text and try again.')
        if text is not None:   # characters that only stand in for a \\u character are dropped
            text=text.replace('\r','').replace('\n','');k=min(left,len(text));left-=k
            if not skip:raw+=text[k:].encode('latin-1')
        elif code:
            if left:left-=1
            elif not skip:raw.append(int(code,16))
        elif brace=='{':left=0;stack.append((skip,uc))
        elif brace:
            left=0
            if stack:skip,uc=stack.pop()
            if not stack:break
        elif sign:
            if sign=='*':skip=True
            elif left:left-=1
            elif not skip:
                if sign in '\\{}':raw+=sign.encode()
                elif sign in '\r\n':say('\n')
                elif sign in '~_':say({'~':' ','_':'-'}[sign])
        else:
            left=0;v=int(num or 0)
            if word=='bin':at+=max(0,v)
            elif word in SKIP:skip=True
            elif word=='uc':uc=min(20,max(0,v))
            elif word=='u' and num:
                left=uc
                if not skip and -32768<=v<=65535:say(chr(v%65536))
            elif word in('ansicpg','mac','pc','pca'):
                name={'mac':'mac_roman','pc':'cp437','pca':'cp850'}.get(word,f'cp{v}')
                try:'a'.encode(name);say();page=name
                except LookupError:pass
            elif not skip and word in SAYS:say(SAYS[word])
    say();return ''.join(out).encode('utf-16-le','surrogatepass').decode('utf-16-le','replace').replace('\u2028','\n')
def plain_text(b):
    """A text file from any editor: UTF-8, what Windows calls Unicode, or an older Windows file."""
    if b[:2] in(b'\xff\xfe',b'\xfe\xff'):return b.decode('utf-16',errors='replace')
    try:return b.decode('utf-8-sig')
    except UnicodeDecodeError:return b.decode('cp1252',errors='replace')
def script(path):
    e=path.suffix.lower()
    if e=='.docx':
        try:
            with zipfile.ZipFile(path) as z:
                if z.getinfo('word/document.xml').file_size>20_000_000:raise Bad('That document is too large.')
                x=z.read('word/document.xml')
            if b'<!DOCTYPE' in x or b'<!ENTITY' in x:raise Bad('That document could not be read.')
            w='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}';t='\n'.join(''.join(n.text or '' for n in q.iter(w+'t')) for q in ElementTree.fromstring(x).iter(w+'p'))
        except (KeyError,zipfile.BadZipFile,ElementTree.ParseError):raise Bad('That document could not be read. Save it as text and try again.')
    elif e=='.rtf':
        t=rtf(path.read_bytes())
    else:t=plain_text(path.read_bytes())
    if e in('.srt','.vtt'):t='\n'.join(x for x in t.splitlines() if x.strip() and not re.fullmatch(r'\d+',x.strip()) and '-->' not in x and x.strip()!='WEBVTT')
    t=re.sub(r'\n{3,}','\n\n',t.replace('\r','')).strip()
    if not t:raise Bad('No words were found in that file.')
    if len(t)>6000:raise Bad('That script is longer than 6,000 characters. A one-minute film needs about 900.')
    return t
def strip(path,out):
    """Up to twelve evenly spaced frames on one sheet, plus the cut rhythm, measured on this computer."""
    out.mkdir(parents=True,exist_ok=True);f=dict(name=path.name)
    if path.suffix.lower() in('.jpg','.jpeg','.png','.webp','.gif'):run('ffmpeg','-v','error','-y','-i',path,'-frames:v','1','-vf','scale=900:900:force_original_aspect_ratio=decrease','-q:v','3',out/'reference.jpg');return dict(f,sheet='reference.jpg',facts='One picture.')
    d=json.loads(run('ffprobe','-v','error','-show_entries','format=duration:stream=codec_type,width,height','-of','json',path));sec=float(d['format'].get('duration') or 0)
    if not sec:raise Bad('That video could not be read.')
    fr=editor.frames(path,[sec*(i+.5)/12 for i in range(12)],out/'ref',240);editor.tile(fr,out/'reference.jpg',6)
    r=subprocess.run(command(['ffmpeg','-v','info','-t','90','-i',path,'-an','-vf',"scale=160:-2,select='gt(scene,0.32)',showinfo",'-f','null','-']),capture_output=True,**host.flags());cuts=r.stderr.decode(errors='replace').count('pts_time:');return dict(f,sheet='reference.jpg',facts=f'{sec:.0f} seconds, {cuts} hard cuts in the first {min(90,sec):.0f} seconds.')
def notes(p,ctx):
    r=p['brief'].get('reference')
    if not r or r.get('notes') or not r.get('sheet') or not brain.can_see():return
    ctx.note('Studying the reference',.1,True);f=ctx.folder/'intake'/r['sheet'];d,_=brain.ask(ctx,'Idea Producer','You study reference images for a cartoon studio. Describe only transferable craft. Never name or describe the characters, brand, wording or story, so nothing gets copied.',f'Read {f}. It shows frames of a reference the owner likes, in order. Measured: {r["facts"]} The owner added: "{r.get("wish","")}". Describe pace, framing habits, light, colour and mood in under 90 words.',O('*',notes=S()),tools='Read',look=[f])
    with store.edit(p['id'],False) as q:q['brief']['reference']['notes']=d['notes']
    p['brief']['reference']['notes']=d['notes']
