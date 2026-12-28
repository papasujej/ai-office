"""One short film from concept to export: first cut, a changed scene, reuse, reopening, approvals and delivery. Spoken words from a stand-in for Google, and real rendering, about three minutes."""
import re,zipfile
from tests.common import *
d=isolate('flow',GEMINI_API_KEY='stand-in');turn();Google(words=True)
from team import board as bd,delivery,producer as P,revise,scene
from team.core import *
t0=time.time();pid=film();p=work(pid,'film');home=store.folder(pid)
if not ok('The film is produced',p['job']['status']=='done' and len(p['cuts'])==1,p['job'].get('error') or f'{time.time()-t0:.0f} s'):done(d,True)
one=p['cuts'][0];f1=home/'cuts/1'
for n in('clean','captioned'):
    q=probe(f1/f'{n}.mp4');ok(f'{n}.mp4 is a real 1080 × 1920, 30 fps film with sound',(q['width'],q['height'],q['fps'],q['video'],q['audio'])==(1080,1920,30,'h264','aac') and abs(q['frames']/30-one['seconds'])<.05,q)
ok('Loudness is right for phones',-15<=one['loudness']['lufs']<=-13 and one['loudness']['true_peak']<=-1,one['loudness'])
r=one['review'];b=r['facts']['caption_box'];ok('The finished file was inspected',not [i for i in r['issues'] if i['level']=='fix'],[i['text'][:80] for i in r['issues']]);ok('Captions follow the voice',abs(r['facts']['caption_offset'])<=.12 and r['facts']['understood']>=.8,{k:r['facts'][k] for k in('caption_offset','understood')});ok('Captions stay above the bottom fifth and clear of the right edge',b[3]<=.8 and b[2]<=.89,b)
ok('Any frame can be redrawn exactly',r['facts'].get('seek_share',1)<=.0003,r['facts'].get('seek_share'));ok('Every scene moves',all(m['still']<=1.5 for m in r['facts']['motion']));ok('The whole film passed the motion check',r['facts']['flow']['pass'])
pv=p['preview'];ok('A short motion preview came first',4<=pv['seconds']<=11 and pv['passed'],f'{pv["seconds"]:.1f} s')
# one wish about the last scene
sums={x.name:digest(x) for x in f1.iterdir() if x.is_file()};n=len(p['board']['scenes']);last=p['board']['scenes'][-1]['id'];engine=P.skill.stamp()
q=revise.propose(p,f'scene {n} closer')
with store.edit(pid) as x:P.adopt(x,q)
p=work(pid,'film');two=p['cuts'][-1]
if engine==P.skill.stamp():ok('Only the changed scene was animated again',two['made']==[last] and len(two['reused'])==n-1,(two['made'],two['reused']))
else:print('NOTE the engine was rebuilt during this run, so reuse could not be measured')
ok('The new preview shows the changed scene',last in p['preview']['shots']);ok('The earlier cut is untouched',all(digest(f1/k)==v for k,v in sums.items()))
def md5(f,a,n):return cmd('ffmpeg','-v','error','-ss',f'{a:.3f}','-i',f,'-frames:v',n,'-an','-vf','scale=270:-1','-f','md5','-').stdout
at=lambda c,i:next(x['start'] for x in c['shots'] if x['id']==i)+.09;L=next(x for x in two['shots'] if x['id']==last)
ok('The picture of the changed scene is different',md5(f1/'clean.mp4',at(one,last)+.9,30)!=md5(home/'cuts/2/clean.mp4',at(two,last)+.9,30));ok('Reused scenes are the same picture in both cuts',all(md5(f1/'clean.mp4',at(one,x),40)==md5(home/'cuts/2/clean.mp4',at(two,x),40) for x in two['reused']),len(two['reused']))
back=subprocess.run([sys.executable,'-B','-c',f'from team.core import store,keyof;p=store.load("{pid}");print(keyof(p["board"]),len(p["cuts"]))'],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',**host.flags()).stdout.split();ok('Reopening the project keeps the change',back==[keyof(p['board']),'2'],back)
# approvals belong to exact files, and here they are test approvals in the isolated folder
tok=lambda p,k=-1:delivery.token(p['cuts'][k],p)
def approve(n,t,w=True):
    with store.edit(pid) as q:P.approve_cut(q,n,t,w)
refused('An older cut cannot be approved',lambda:approve(1,tok(p,0)),Bad,'newer');refused('A stale page cannot approve',lambda:approve(2,'0'*64),Bad,'older version');refused('Approval needs the cut to be watched',lambda:approve(2,tok(p),False),Bad,'play')
v=home/'cuts/2/captioned.mp4';raw=v.read_bytes();v.write_bytes(raw+b'x');refused('A file changed after review cannot be approved',lambda:approve(2,tok(p)),Blocked,'changed');v.write_bytes(raw);approve(2,tok(p))
p=store.load(pid);board=copy.deepcopy(p['board']);b2=copy.deepcopy(board);b2['scenes'][0]['lines'][-1]['pause']=.9
with store.edit(pid) as q:P.edit_board(q,b2)
p=store.load(pid);ok('Any edit cancels the final approval',not p['approval']['final'] and not P.fresh(p));refused('A cancelled approval cannot be exported',lambda:delivery.approved(p),Bad);refused('Unbuilt changes cannot be approved',lambda:approve(2,tok(p)),Bad,'not in this cut')
with store.edit(pid) as q:P.edit_board(q,board)
approve(2,tok(store.load(pid)));p=work(pid,'deliver');e=p['exports'][-1];out=Path(e['folder']);names=[x['name'] for x in e['files']];ok('The approved cut is exported',p['job']['status']=='done' and len(names)>=9 and out.is_relative_to(d),names)
man=read(out/'Manifest.json');cap=next(x for x in names if x.endswith('captions.mp4'));cl=next(x for x in names if x.endswith('clean.mp4'));ok('Exported films are the exact approved files',man['files'][cap]==digest(v)==digest(out/cap) and man['files'][cl]==digest(home/'cuts/2/clean.mp4')==digest(out/cl))
srt=next(out.glob('*.srt')).read_text(encoding='utf-8');ts=[int(h)*3600+int(m)*60+int(s)+int(ms)/1000 for h,m,s,ms in re.findall(r'(\d\d):(\d\d):(\d\d),(\d{3})',srt)];ok('Subtitles are in order and inside the film',len(ts)>=6 and ts==sorted(ts) and ts[-1]<=two['seconds']+.05,f'{len(ts)//2} captions')
cr=(out/'Credits and sources.md').read_text(encoding='utf-8');ok('Every recorded sound is credited',all(x in cr for x in two['credits']),two['credits']);ok('Posting text and the editable project are included',p['title'] in (out/'Posting copy.txt').read_text(encoding='utf-8') and read(out/'Editable project.json') and read(out/'Engine scene data.json'))
with zipfile.ZipFile(next(out.glob('*.zip'))) as z:ok('The ZIP opens cleanly',z.testzip() is None and len(z.namelist())>=8,len(z.namelist()))
# going back to the first cut
kept={x.name:digest(x) for x in (home/'cuts/2').iterdir() if x.is_file()}
with store.edit(pid) as q:P.restore(q,1)
p=store.load(pid);ok('Going back brings the earlier scenes and cancels the approval',p['board']['scenes']==read(f1/'storyboard.json')['board']['scenes'] and not p['approval']['final'] and not P.fresh(p))
p=work(pid,'film');three=p['cuts'][-1]
if engine==P.skill.stamp():ok('The restored cut is built only from finished scenes',three['n']==3 and not three['made'] and len(three['reused'])==n,(three['made'],three['reused']))
else:print('NOTE the engine was rebuilt during this run, so reuse could not be measured')
ok('The later cut is still there',all(digest(home/'cuts/2'/k)==v for k,v in kept.items()))
print(f'{time.time()-t0:.0f} s');done(d)
