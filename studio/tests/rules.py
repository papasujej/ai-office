"""Fast checks, nothing is rendered: health, retired requests, unsupported controls, missing skill, stale pages and local-only access."""
from tests.common import *
d=isolate('rules')
from team import api,producer as P,stagecraft as sc,skill
from team.core import *
old=[m for m in sys.modules if m.split('.')[0] in('anatomy','atlas','atlas_sources','mesh_import','production','soundteam','overlay')]
ok('No retired engine is loaded',not old,old or 'only the Cartoon skill')
text=' '.join(f.read_text(encoding='utf-8') for f in [*ROOT.glob('team/*.py'),ROOT/'server.py',*ROOT.glob('web/*.js')])
ok('No code path into the old studio',not any(w in text for w in('import anatomy','import atlas','import production','from legacy','legacy/anatomy/engine')))
pid=film();cast=[dict(id='pip',name='Pip',species='robot',size=1,look={})]
good=dict(set='porch',light='night',cast=[dict(who='pip',at='center')],lines=[dict(who='narrator',text='It blinked.')],actions=[dict(who='pip',do='look',target='lamp',at=.2)],camera=dict(frame='full',on=['pip'],angle='front',move='push'))
b,bad=sc.board(dict(music='curious',shots=[good]),cast);ok('A supported scene is accepted',not bad,bad)
for name,change in dict(place=dict(set='volcano'),action=dict(actions=[dict(who='pip',do='teleport')]),target=dict(actions=[dict(who='pip',do='look',target='dragon')]),camera=dict(camera=dict(frame='fisheye',on=['pip'],angle='front',move='push')),cue=dict(actions=[dict(who='pip',do='jump',cue='banana')]),sound=dict(sounds=[dict(name='explosion_9000',at=0)])).items():
    _,bad=sc.board(dict(music='curious',shots=[dict(good,**change)]),cast);ok(f'Unsupported {name} is refused in plain words',bool(bad),bad[:1])
# stage logic that every scene depends on
from team import plain,revise,scene,storyboard
two=lambda act:dict(music='curious',shots=[dict(good,actions=[]),dict(good,actions=[act]),dict(good,actions=[dict(who='pip',do='climb',to='on_crate')])])
b,bad=sc.board(two(dict(who='pip',do='push',target='crate',enter='left')),cast);r,_=scene.resolve(b,cast);q=r[1]['actions'][0]['path'];home=scene.base(r[0],'crate')
ok('A crate that is brought in is not there before',not bad and r[0]['state'].get('crate')=='hidden' and 'crate' not in r[1]['state'],bad)
ok('It is pushed to its place and stays there',q['q']==[round(x,3) for x in home] and q['p'][0]<q['q'][0] and r[2]['moved']['crate']==q['q'],q)
ok('The character walks behind it, hands in reach',q['b'][0]<q['q'][0] and abs((q['b'][0]-q['a'][0])-(q['q'][0]-q['p'][0]))<.01)
b,bad=sc.board(two(dict(who='pip',do='pull',target='crate',enter='left')),cast);r,_=scene.resolve(b,cast);ok('Dragging puts the character in front',not bad and r[1]['actions'][0]['path']['b'][0]>r[1]['actions'][0]['path']['q'][0])
b,bad=sc.board(two(dict(who='pip',do='push',target='chair',to='door')),cast);r,_=scene.resolve(b,cast);ok('Climbing follows where a thing was left',not bad and r[2]['end']['xyz']['pip'][1]>.4 and r[1]['end']['moved']['chair']!=scene.base(r[0],'chair'),bad)
_,bad=sc.board(two(dict(who='pip',do='push',target='lamp')),cast);ok('A fixed lamp cannot be pushed',bool(bad),bad[:1])
one=dict(cast=cast,board=sc.board(dict(music='curious',shots=[dict(good,actions=[dict(who='pip',do='nod',cue='blinked')])]),cast)[0]);new=copy.deepcopy(one['board']);new['shots'][0]['lines'][0]['text']='The lamp went dark.';new['shots'][0]['actions'][0]['cue']='dark'
n=revise.keep_words(one,x:=copy.deepcopy(new),'In scene 1 film the lamp from the front');ok('A note about the picture leaves approved words alone',n==[1] and x['shots'][0]['lines'][0]['text']=='It blinked.' and x['shots'][0]['actions'][0]['cue']=='blinked')
ok('A note about words may change them',revise.keep_words(one,new,'In scene 1 say the lamp went dark')==[])
# One place keeps one light, whoever writes the scenes
night=copy.deepcopy(one);night['board']['shots']=[dict(copy.deepcopy(one['board']['shots'][0]),id=f'x{i}',light=l) for i,l in enumerate(('night','day','night'))]
_,drift=scene.resolve(night['board'],cast);ok('A light that jumps within one place is reported',[x['n'] for x in drift if x['kind']=='light']==[2,3],[x['text'] for x in drift][:1])
told=copy.deepcopy(night['board']);said=storyboard.steady(told);ok('A drafted jump is corrected and told',[s['light'] for s in told['shots']]==['night']*3 and len(said)==1,said)
later=copy.deepcopy(night['board']);later['shots'][1]['later']=True;storyboard.steady(later);ok('Time may pass between scenes',later['shots'][1]['light']=='day')
moved=copy.deepcopy(night['board']);moved['shots'][0]['light']='dawn';revise.keep_light(night,moved,'have Bolt wave in scene 1');ok('A note about something else keeps the light',moved['shots'][0]['light']=='night')
moved['shots'][0]['light']='dawn';revise.keep_light(night,moved,'make scene 1 happen at dawn');ok('A note about the time of day may change it',moved['shots'][0]['light']=='dawn')
walk=lambda t,**k:scene.resolve(sc.board(dict(music='curious',shots=[dict(good,actions=[dict(who='pip',do='climb',to='on_crate')]),dict(good,lines=[dict(who='narrator',text=t)],**k)]),cast)[0],cast)[1]
ok('Climbing down from a crate is fine',not [x for x in walk('Pip climbed down again.',actions=[dict(who='pip',do='climb',to='center')],cast=[dict(who='pip',at='on_crate')]) if x['kind']=='words'])
floor=scene.resolve(sc.board(dict(music='curious',shots=[dict(good,lines=[dict(who='narrator',text='He climbed down, satisfied.')]),dict(good,lines=[dict(who='narrator',text='Then he climbed back up.')])]),cast)[0],cast)[1];ok('Words that climb while the character stands on the floor are reported',[x['n'] for x in floor if x['kind']=='words']==[1,2],[x['text'] for x in floor if x['kind']=='words'][:1])
ok('Stage names are said in plain words',sc.human('the crate goes to under_lamp, then glim to far_left beside toolbox1',[dict(id='glim',name='Glim')])=='the crate goes under the lamp, then Glim to the far left beside toolbox')
g=plain.direct('drags the crate in from the left, then waves',r[1],cast)[0];ok('Plain words work without Claude too',[a['do'] for a in g]==['pull','wave'] and g[0].get('enter')=='left',g[:1])
# what the stage check and the reviewer look at
from team import review,staging
flat=dict(camera=dict(on=['crate','pip'],frame='medium'),said=[1],set='porch',props=[],cast=[dict(who='pip')]);view=lambda w,y:[dict(cast={'pip':dict(shown=True,box=[.3,.2,.6,.6],head=True,inside=1)},focus={w:[.5,y]},clear={},reach={})]
ok('Captions over a big crate are fine, over a small switch they are not',not staging.judge(flat,view('crate',.72),{'pip':cast[0]},True)[1] and staging.judge(dict(flat,camera=dict(on=['switch','pip'],frame='medium')),view('switch',.72),{'pip':cast[0]},True)[1]==['captions cover the switch'])
g=review.glimpses(dict(length=3.07,actions=[dict(who='pip',do='press',t=.22,len=.7)]));ok('The reviewer looks while the hand is on the switch',.5<g[0]<.8 and g[1]>2,g)
ok('The cover is taken before a closing effect starts',P.cover_end(dict(length=5.8,ending='iris'))<4.8 and P.cover_end(dict(length=5.8))>5.7)
s=Server()
c,h=s.get('/api/health');ok('Health check answers',c==200 and h['ok'] and h['app']=='AI Office' and h['skill_ready'],h)
for op in('preview','cut','acquire','quote','discover'):
    c,r=s.post(op=op,id=pid);ok(f'Retired request “{op}” is refused',c==410 and r.get('retired'),r.get('error','')[:70])
for k in('renderer','engine','style','camera_preset'):
    c,r=s.post(op='create',topic='x',**{k:'anatomy'});ok(f'A request naming another “{k}” is refused',c==410)
c,r=s.get('/api');ok('Refused requests start nothing',len(r['projects'])==1 and not (r['projects'][0].get('job') or {}).get('status')=='working')
c,v=s.get(f'/api/p/{pid}');rev=v['rev'];ok('A project opens',c==200 and v['title']=='The Test Lamp',v['next']['op'])
c,r=s.post(op='concept',id=pid,rev=rev-1,fields=dict(title='Old page'));ok('A stale page cannot overwrite newer work',c==409 and r.get('stale'))
key=v['approval']['concept_key'];c,r=s.post(op='concept',id=pid,rev=rev,fields=dict(premise='A different story about a lamp that answers.'));ok('Changing the story cancels concept approval',c==200 and not r['approval']['concept'])
c,q=s.post(op='approve',id=pid,rev=r['rev'],key=key);ok('An old concept approval is not accepted',c==400,q.get('error','')[:80])
c,q=s.post(op='update',id=pid,rev=r['rev']);ok('Nothing renders without concept approval',c==400,q.get('error','')[:60])
c,q=s.post(op='export',id=pid);ok('Nothing exports without final approval',c==400,q.get('error','')[:60])
for h,n in(({'Host':'evil.example'},'another host name'),({'Origin':'https://evil.example'},'another website'),({'Sec-Fetch-Site':'cross-site'},'a cross-site page')):
    c,r=s.call('/api',dict(op='check'),h);ok(f'Requests from {n} are blocked',c==403)
for path in('/media/'+pid+'/state.json','/media/'+pid+'/../../settings.json','/team/core.py','/../server.py','/data/settings.json'):
    c,_=s.get(path);ok(f'Private file {path[-24:]} is not served',c==404)
c,_=s.call('/api',b'{'+b' '*500_000,{});ok('Oversized requests are refused',c==413)
s.stop()
# the skill file goes missing: the editor must still open, name the gap and offer Retry, and nothing else may render
gone=d/'moved-away'/'SKILL.md';s=Server(AI_OFFICE_SKILL=str(gone));c,h=s.get('/api/health');ok('Without the skill the studio still opens',c==200 and h['ok'] and not h['skill_ready'])
c,a=s.get('/api');miss=[i for i in a['skill']['items'] if not i['ok'] and i['level']=='need'];ok('The exact missing part is named',len(miss)==1 and str(gone) in miss[0]['fix'],miss and miss[0]['fix'][:120])
c,v=s.get(f'/api/p/{pid}');c,r=s.post(op='approve',id=pid,rev=v['rev'],key=v['approval']['concept_key'])
for _ in range(400):
    c,v=s.get(f'/api/p/{pid}')
    if v['job']['status'] not in('queued','working'):break
    time.sleep(.2)
ok('Rendering stops with a clear reason',v['job']['status']=='blocked' and 'Cartoon skill' in (v['job']['error'] or ''),v['job']['error']);ok('No picture was made by anything else',not list((d/'productions'/pid).rglob('*.mp4')));ok('Retry is offered',v['next']['op']=='resume',v['next']['label'])
gone.parent.mkdir();shutil.copyfile(ROOT.parent/'.claude/skills/ink_cartoon_explainer/SKILL.md',gone);c,r=s.post(op='check');ok('Retry finds the skill again',r['skill']['ready']);s.stop()
# how lines are read
from team import scene as _sc,stagecraft as _st,voice as _vo
_p=dict(voices={'narrator':dict(name='bm_fable',speed=1,pitch=1,fx='')});_l=dict(who='narrator',text='Hello there.')
ok('A line without a delivery keeps its old recording',_sc.take_key(_p,_l)==_sc.keyof(['take3','Hello there.','bm_fable',1,1,''])[:24]);ok('A new delivery asks for a new recording',_sc.take_key(_p,dict(_l,feel='hushed'))!=_sc.take_key(_p,_l))
ok('Every delivery offered has a sound',set(_st.FEELS)==set(_vo.DELIVERY))
# the designed narrator: passages, cutting and a missing model
import numpy as _np
_ls=[(str(i),'one two three four five six seven',None) for i in range(16)];_ps=_vo.passages(_ls);ok('A script is read in short passages, in order, with every line once',[l for q in _ps for l in q]==_ls and max(sum(len(l[1].split()) for l in q) for q in _ps)<=56)
_t=_np.arange(24000)/24000;_s=.3*_np.sin(_t*2000);_x=_np.concatenate([_s,_np.zeros(12000),_s,_np.zeros(24000),_s]);_w=[dict(start=a,end=a+1) for a in(0,1.5,3.5)];_c=_vo.split(_x,_w,[1,1,1])
ok('A reading is cut in the silence between lines and nothing is lost',sum(map(len,_c))==len(_x) and abs(len(_c[0])/24000-1.25)<.06 and abs(len(_c[0])/24000+len(_c[1])/24000-3)<.06,[round(len(c)/24000,2) for c in _c])
_q=_vo.QWEN;_vo.QWEN=_q/'missing'
with _vo.Booth(d) as _b:refused('A missing narrator is named and no other voice steps in',lambda:_b.narrate([('k','Hello there.',None)],{'k'},dict(name='nd_alistair',speed=1,pitch=1,fx='')),_vo.Blocked,'not installed')
refused('A narrator that is not installed cannot be chosen',lambda:_vo.check(dict(name='nd_alistair')),Bad,'not installed')
ok('Without it, clear local voices audition for the narrator',len(_vo.KINDS['narrator'])>=3 and all(n in _vo.available() for k in _vo.KINDS.values() for n in k) and not set(_vo.available())&set(_vo.NARRATORS),_vo.KINDS['narrator'])
_vo.QWEN=_q
ok('New films start with a designed narrator where one is installed',(_vo.KINDS['narrator'][0] in _vo.NARRATORS)==_vo.installed(),_vo.KINDS['narrator'])
# only the person at the keyboard approves
from team import api as _api,brain as _br
refused('Nobody else can approve on your behalf',lambda:_api.dispatch(dict(op='approve',id='0'*16,rev=0,key='x',by='delegate')),Exception,'not supported')
# Claude runs only on the user's own API key, never on a subscription login
import os as _os
_k=_br.key;_br.key=lambda:'';_old=_os.environ.get('ANTHROPIC_API_KEY');_os.environ['ANTHROPIC_API_KEY']='left-over';_br.configure(writer='claude');_st=_br.status(True);ok('Without a saved key Claude is off, whatever other tools left behind, and says how to add one',not _st['ready'] and 'key' in _st['fix'].lower(),_st['fix'])
_os.environ.pop('ANTHROPIC_API_KEY') if _old is None else _os.environ.update(ANTHROPIC_API_KEY=_old)
_br.key=lambda:'test-key';ok('With a saved key Claude can be asked',_br.status(True)['ready'] and _br.status()['writer']=='claude');ok('The key never appears in what the page receives','test-key' not in str(_br.status(True))+str(_api.overview()));_br.key=_k
done(d)
