"""One short film from script to export, without Claude: first cut, a half-second change, reuse, reopening, approvals and delivery. About two minutes."""
import hashlib,re,zipfile
from tests.common import *
d=isolate('flow')
from team import animator,delivery,producer as P,revise,scene,stagecraft as sc
from team.core import *
t0=time.time();pid=film();p=work(pid,'film');home=store.folder(pid)
if not ok('The film is produced without Claude',p['job']['status']=='done' and len(p['cuts'])==1,p['job'].get('error') or f'{time.time()-t0:.0f} s'):done(d,True)
said=[l['text'] for s in p['board']['shots'] for l in s['lines']];ok('The supplied script is kept word for word',' '.join(said).split()==SCRIPT.split())
one=p['cuts'][0];f1=home/'cuts/1'
for n in('clean','captioned'):
    q=probe(f1/f'{n}.mp4');ok(f'{n}.mp4 is a real 1080 × 1920, 30 fps film with sound',(q['width'],q['height'],q['fps'],q['video'],q['audio'])==(1080,1920,30,'h264','aac') and abs(q['frames']/30-one['seconds'])<.05,q)
ok('Loudness is right for phones',-15<=one['loudness']['lufs']<=-13 and one['loudness']['true_peak']<=-1,one['loudness'])
r=one['review'];ok('The finished file was inspected',not [i for i in r['issues'] if i['level']=='fix'],[i['text'][:80] for i in r['issues']]);ok('Captions follow the voice',abs(r['facts']['caption_offset'])<=.12 and r['facts']['understood']>=.8,{k:r['facts'][k] for k in('caption_offset','understood')});b=r['facts']['caption_box'];ok('Captions stay above the bottom fifth and clear of the right edge',b[3]<=.8 and b[2]<=.9,b);ok('Any frame can be redrawn',r['facts']['seek_share']<=.0003,{k:r['facts'][k] for k in('seek','seek_share')});ok('Every scene moves',all(m['moving']>0 for m in r['facts']['motion']),[m['moving'] for m in r['facts']['motion']])
pv=p['preview'];ok('A 6 to 10 second motion preview came first',4<=pv['seconds']<=11 and pv['passed'],f'{pv["seconds"]:.1f} s')
# half a second later, one reaction, by hand
sums={x.name:digest(x) for x in f1.iterdir() if x.is_file()};shots=len(p['board']['shots']);i=next(k for k in range(shots) if p['board']['shots'][k]['actions']);raw=copy.deepcopy(p['board']);a=raw['shots'][i]['actions'][0];before=scene.timeline(p,home)['shots'][i]['actions'];a['at']=round(a['at']+.5,2);sid=raw['shots'][i]['id'];old=next(x['t'] for x in before if x['id']==a['id'])
with store.edit(pid) as q:P.edit_board(q,raw)
p=work(pid,'film');two=p['cuts'][-1];tl=scene.timeline(p,home);new=next(x['t'] for x in tl['shots'][i]['actions'] if x['id']==a['id']);ok('The reaction moved by half a second',abs(new-old-.5)<.02 or tl['shots'][i]['length']-new<.1,f'{old:.2f} → {new:.2f} s')
ok('Only the changed scene was animated again',two['n']==2 and sid in two['made'] and len(two['made'])<=2 and len(two['reused'])>=shots-2,f'{len(two["made"])} made, {len(two["reused"])} reused');ok('The new preview shows the changed scene',sid in p['preview']['shots'])
ok('The earlier cut is untouched',all(digest(f1/k)==v for k,v in sums.items()))
def md5(f,a,n):return cmd('ffmpeg','-v','error','-ss',f'{a:.3f}','-i',f,'-frames:v',n,'-an','-vf','scale=270:-1','-f','md5','-').stdout
s=tl['shots'][i];ok('The picture of the changed scene is different',md5(f1/'clean.mp4',s['start']+.1,60)!=md5(home/'cuts/2/clean.mp4',s['start']+.1,60))
at=lambda c,i:next(x['start'] for x in c['shots'] if x['id']==i)+.09
ok('Reused scenes are the same picture in both cuts, wherever they now start',two['reused'] and all(md5(f1/'clean.mp4',at(one,x),40)==md5(home/'cuts/2/clean.mp4',at(two,x),40) for x in two['reused']),len(two['reused']))
back=subprocess.run([sys.executable,'-B','-c',f'from team.core import store;p=store.load("{pid}");print([a["at"] for s in p["board"]["shots"] for a in s["actions"] if a["id"]=="{a["id"]}"][0],len(p["cuts"]))'],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',**host.flags()).stdout.split();ok('Reopening the project keeps the change',back==[str(a['at']),'2'],back)
# approvals belong to exact files
tok=lambda p,k=-1:delivery.token(p['cuts'][k],p)
def approve(n,t,w=True):
    with store.edit(pid) as q:P.approve_cut(q,n,t,w)
refused('An older cut cannot be approved',lambda:approve(1,tok(p,0)),Bad,'newer');refused('A stale page cannot approve',lambda:approve(2,'0'*64),Bad,'older version');refused('Approval needs the cut to be watched',lambda:approve(2,tok(p),False),Bad,'play')
v=home/'cuts/2/captioned.mp4';raw_=v.read_bytes();v.write_bytes(raw_+b'x');refused('A file changed after review cannot be approved',lambda:approve(2,tok(p)),Blocked,'changed');v.write_bytes(raw_);approve(2,tok(p))
p=store.load(pid);board=copy.deepcopy(p['board']);b2=copy.deepcopy(board);b2['shots'][0]['tail']=.6
with store.edit(pid) as q:P.edit_board(q,b2)
p=store.load(pid);ok('Any edit cancels the final approval',not p['approval']['final'] and not P.fresh(p));refused('A cancelled approval cannot be exported',lambda:delivery.approved(p),Bad);refused('Unbuilt changes cannot be approved',lambda:approve(2,tok(p)),Bad,'not in this cut')
with store.edit(pid) as q:P.edit_board(q,board)
approve(2,tok(store.load(pid)));p=work(pid,'deliver');e=p['exports'][-1];out=Path(e['folder']);names=[x['name'] for x in e['files']];ok('The approved cut is exported',p['job']['status']=='done' and len(names)>=9,names)
man=read(out/'Manifest.json');ok('Exported films are the exact approved files',man['files']['The Test Lamp - captions.mp4']==digest(v) and man['files']['The Test Lamp - clean.mp4']==digest(home/'cuts/2/clean.mp4') and digest(out/'The Test Lamp - captions.mp4')==digest(v))
srt=(out/'The Test Lamp.srt').read_text(encoding='utf-8');ts=[int(h)*3600+int(m)*60+int(s)+int(ms)/1000 for h,m,s,ms in re.findall(r'(\d\d):(\d\d):(\d\d),(\d{3})',srt)];ok('Subtitles are in order and inside the film',len(ts)>=6 and ts==sorted(ts) and ts[-1]<=two['seconds']+.05,f'{len(ts)//2} captions');ok('Posting text, credits and scene data are included',CONCEPT['title'] in (out/'Posting copy.txt').read_text(encoding='utf-8') and 'synthetic' in (out/'Credits and sources.md').read_text(encoding='utf-8') and read(out/'Editable scenes.json')['board']['shots'])
with zipfile.ZipFile(next(out.glob('*.zip'))) as z:ok('The ZIP opens cleanly',z.testzip() is None and len(z.namelist())>=8,len(z.namelist()))
# going back to the first cut
kept={x.name:digest(x) for x in (home/'cuts/2').iterdir() if x.is_file()}
with store.edit(pid) as q:P.restore(q,1)
p=store.load(pid);ok('Going back brings the earlier scenes and cancels the approval',p['board']['shots']==read(f1/'storyboard.json')['board']['shots'] and not p['approval']['final'] and not P.fresh(p))
p=work(pid,'film');three=p['cuts'][-1];ok('The restored cut is built only from finished scenes',three['n']==3 and not three['made'] and len(three['reused'])==shots,f'{len(three["made"])} made, {len(three["reused"])} reused')
ok('It shows the same pictures as the first cut',all(md5(f1/'clean.mp4',at(one,s['id']),40)==md5(home/'cuts/3/clean.mp4',at(three,s['id']),40) for s in one['shots']));ok('The later cut is still there',all(digest(home/'cuts/2'/k)==v for k,v in kept.items()))
# opening and closing effects
ctx=Ctx(pid,dict(id='t'));ctx.note=lambda *a,**k:None;q=copy.deepcopy(store.load(pid));q['board']['shots'][0]['transition']='fade';q['board']['shots'][-1]['ending']='iris';tl=scene.timeline(q,home);fs=[d/'f0.jpg',d/'f1.jpg',d/'f2.jpg',d/'f3.jpg'];T=tl['duration'];animator.stills(q,ctx,tl,[(0,fs[0],None),(.9,fs[1],None),(T-1.2,fs[2],None),(T-.04,fs[3],None)],[270,480],1)
lum=lambda f:sum(x:=cmd('ffmpeg','-v','error','-i',f,'-vf','scale=32:-1','-pix_fmt','gray','-f','rawvideo','-').stdout)/len(x);L=[round(lum(f),1) for f in fs];ok('Fade in and iris out really happen',L[0]<4<L[1] and L[3]<4<L[2],L)
print(f'{time.time()-t0:.0f} s');done(d)
