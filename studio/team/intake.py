"""Files the owner brings in: scripts become text, a reference video or picture becomes notes on pace and mood."""
import shutil,zipfile
from xml.etree import ElementTree
from .core import *
from . import brain,editor
from .room import O,S
TEXT={'.txt','.md','.srt','.vtt','.docx','.rtf'};SEEN={'.mp4','.mov','.m4v','.webm','.jpg','.jpeg','.png','.webp','.gif'}
def kind(name):
    e=Path(name).suffix.lower();return 'script' if e in TEXT else 'reference' if e in SEEN else None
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
        r=subprocess.run(['textutil','-convert','txt','-stdout',str(path)],capture_output=True);t=r.stdout.decode(errors='replace')
    else:t=path.read_bytes().decode('utf-8-sig',errors='replace')
    if e in('.srt','.vtt'):t='\n'.join(x for x in t.splitlines() if x.strip() and not re.fullmatch(r'\d+',x.strip()) and '-->' not in x and x.strip()!='WEBVTT')
    t=re.sub(r'\n{3,}','\n\n',t.replace('\r','')).strip()
    if not t:raise Bad('No words were found in that file.')
    if len(t)>6000:raise Bad('That script is longer than 6,000 characters. A one-minute film needs about 900.')
    return t
def strip(path,out):
    """Up to twelve evenly spaced frames on one sheet, plus the cut rhythm, measured on this Mac."""
    out.mkdir(parents=True,exist_ok=True);f=dict(name=path.name)
    if path.suffix.lower() in('.jpg','.jpeg','.png','.webp','.gif'):run('ffmpeg','-v','error','-y','-i',path,'-frames:v','1','-vf','scale=900:900:force_original_aspect_ratio=decrease','-q:v','3',out/'reference.jpg');return dict(f,sheet='reference.jpg',facts='One picture.')
    d=json.loads(run('ffprobe','-v','error','-show_entries','format=duration:stream=codec_type,width,height','-of','json',path));sec=float(d['format'].get('duration') or 0)
    if not sec:raise Bad('That video could not be read.')
    fr=editor.frames(path,[sec*(i+.5)/12 for i in range(12)],out/'ref',240);editor.tile(fr,out/'reference.jpg',6)
    r=subprocess.run(['ffmpeg','-v','info','-t','90','-i',str(path),'-an','-vf',"scale=160:-2,select='gt(scene,0.32)',showinfo",'-f','null','-'],capture_output=True);cuts=r.stderr.decode(errors='replace').count('pts_time:');return dict(f,sheet='reference.jpg',facts=f'{sec:.0f} seconds, {cuts} hard cuts in the first {min(90,sec):.0f} seconds.')
def notes(p,ctx):
    r=p['brief'].get('reference')
    if not r or r.get('notes') or not r.get('sheet') or not brain.ready():return
    ctx.note('Studying the reference',.1,True);f=ctx.folder/'intake'/r['sheet'];d,_=brain.ask(ctx,'Idea Producer','You study reference images for a cartoon studio. Describe only transferable craft. Never name or describe the characters, brand, wording or story, so nothing gets copied.',f'Read {f}. It shows frames of a reference the owner likes, in order. Measured: {r["facts"]} The owner added: "{r.get("wish","")}". Describe pace, framing habits, light, colour and mood in under 90 words.',O('*',notes=S()),tools='Read',look=[f])
    with store.edit(p['id'],False) as q:q['brief']['reference']['notes']=d['notes']
    p['brief']['reference']['notes']=d['notes']
