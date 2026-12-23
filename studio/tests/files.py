"""Bringing things in: text, Word, rich text and subtitle scripts, picture and video references, links, and files that must be refused. Nothing is rendered."""
import io,zipfile
from tests.common import *
d=isolate('files')
from team import brain,intake
from team.core import *
brain.configure(claude=False)
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main';LINES=SCRIPT.split('\n')
def docx(body):
    f=io.BytesIO()
    with zipfile.ZipFile(f,'w') as z:z.writestr('word/document.xml',body)
    return f.getvalue()
word=docx(f'<?xml version="1.0"?><w:document xmlns:w="{W}"><w:body>'+''.join(f'<w:p><w:r><w:t>{l}</w:t></w:r></w:p>' for l in LINES)+'</w:body></w:document>')
rtf=('{\\rtf1\\ansi '+'\\par '.join(LINES)+'}').encode()
srt='\n'.join(f'{i+1}\n00:00:0{i},000 --> 00:00:0{i+1},000\n{l}\n' for i,l in enumerate(LINES)).encode()
s=Server();up=lambda name,data:s.call('/api/upload?name='+urllib.parse.quote(name),data,{'Content-Type':'application/octet-stream'})
import urllib.parse
for name,data in{'my script.txt':SCRIPT.encode(),'script.md':b'\xef\xbb\xbf'+SCRIPT.encode(),'script.docx':word,'script.rtf':rtf,'script.srt':srt,'notepad.txt':SCRIPT.replace('\n','\r\n').encode('utf-16')}.items():
    c,r=up(name,data);ok(f'{name} is read as a script',c==200 and r['kind']=='script' and [x for x in r['text'].split('\n') if x.strip()]==LINES,r.get('text',r)[:60] if c==200 else r)
token=r['token'];c,r=s.post(op='create',files=[token],length=15,keep=True);ok('A film opens from an uploaded script',c==200,r)
c,v=s.get('/api/p/'+r['id']);ok('The script is kept word for word',v['brief']['keep'] and [x for x in v['brief']['script'].split('\n') if x]==LINES)
cmd('ffmpeg','-v','error','-y','-f','lavfi','-i','color=red:s=360x640:d=1:r=30','-f','lavfi','-i','color=blue:s=360x640:d=1:r=30','-f','lavfi','-i','color=yellow:s=360x640:d=1:r=30','-filter_complex','concat=n=3:v=1','-pix_fmt','yuv420p',d/'ref.mp4',check=True)
cmd('ffmpeg','-v','error','-y','-f','lavfi','-i','testsrc=s=800x600','-frames:v','1',d/'ref.png',check=True)
for name,fact in(('ref.mp4','3 seconds, 2 hard cuts'),('ref.png','One picture')):
    c,r=up(name,(d/name).read_bytes());t=r.get('token');c2,q=s.post(op='create',topic='A robot and a lamp',files=[t],wish='The fast cuts',length=15);c3,v=s.get('/api/p/'+q.get('id','x'))
    ok(f'{name} becomes a reference, measured on {host.HERE}',c==c2==c3==200 and v['brief']['reference']['facts'].startswith(fact) and v['brief']['reference']['wish']=='The fast cuts',v.get('brief',{}).get('reference',{}).get('facts'))
    c,x=s.get(f'/media/{q["id"]}/intake/reference.jpg',raw=True);ok(f'{name} can be seen in the project',c==200 and x[:2]==b'\xff\xd8')
c,q=s.post(op='create',topic='A robot and a lamp',link='https://example.com/a-film',wish='The mood',length=15);c,v=s.get('/api/p/'+q['id']);ok('A link is kept as a note and never opened',v['brief']['reference']['link']=='https://example.com/a-film' and 'sheet' not in v['brief']['reference'],v['brief']['reference'].get('notes'))
c,r=s.post(op='create',topic='x',link='file:///etc/passwd');ok('Only web links are accepted',c==400,r.get('error'))
for name,data,why in(('tool.sh',b'echo hi','another file type'),('empty.txt',b'   ','an empty script'),('long.txt',b'word '*2000,'a script that is far too long'),('broken.docx',b'not a zip','a broken document'),('bomb.docx',docx('<!DOCTYPE x [<!ENTITY a "b">]><x>&a;</x>'),'a document with hidden entities')):
    c,r=up(name,data);ok(f'Refused: {why}',c==400 and r.get('error'),r.get('error'))
c,r=up('../../../outside.txt',SCRIPT.encode());ok('A file name cannot leave the inbox',c==200 and '/' not in r['name'] and not (d.parent/'outside.txt').exists(),r.get('name'))
c,r=s.post(op='create',files=['../../settings']);ok('Only real uploads can be used',c==400,r.get('error'))
c,r=s.post(op='create',topic='',length=15);c,v=s.get('/api/p/'+r['id'])
for _ in range(300):
    c,v=s.get('/api/p/'+r['id'])
    if (v.get('job') or {}).get('status') not in('queued','working'):break
    time.sleep(.1)
ok('Without a model and without a topic the built-in storyteller finds an idea, and its name is on it',v['job']['status']=='done' and (v.get('idea') or {}).get('by')=='builtin',v['job'].get('error') or v['title'])
s.stop();done(d)
