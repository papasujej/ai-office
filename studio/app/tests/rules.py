"""Fast checks, nothing is rendered: health, retired requests, approvals, a missing engine, stale pages and local-only access."""
from tests.common import *
d=isolate('rules');pid=film()
from team import api,delivery,producer as P
from team.core import *
text=''.join(f.read_text(encoding='utf-8') for f in ROOT.glob('team/*.py'));ok('No code path into the old studio',not any(w in text for w in('import anatomy','import atlas','import production','from legacy','studio/rick','DirectorTimeline')))
ok('The cover is taken before a closing effect starts',P.cover_end(dict(length=5.8),dict(ending='iris'))<4.8 and P.cover_end(dict(length=5.8),{})>5.5)
refused('Nobody else can approve on your behalf',lambda:api.dispatch(dict(op='approve',id='0'*16,rev=0,key='x',by='delegate')),Exception)
refused('Automatic approval cannot be asked for',lambda:api.dispatch(dict(op='create',topic='x',auto=True)),Exception)
s=Server()
c,h=s.get('/api/health');ok('Health check answers',c==200 and h['ok'] and h['app']=='AI Office' and h['skill_ready'],h)
for op in('preview','cut','acquire','quote','discover'):
    c,r=s.post(op=op,id=pid);ok(f'Retired request “{op}” is refused',c==400 and 'not supported' in r.get('error',''),r.get('error','')[:70])
for k in('renderer','engine','style','camera_preset'):
    c,r=s.post(op='create',topic='x',**{k:'anatomy'});ok(f'A request naming another “{k}” is refused',c==410)
c,r=s.get('/api');ok('Refused requests start nothing',len(r['projects'])==1 and not (r['projects'][0].get('job') or {}).get('status')=='working')
c,v=s.get(f'/api/p/{pid}');rev=v['rev'];ok('A project opens',c==200 and v['title']=='The Bell That Would Not Ring',v['next']['op'])
c,r=s.post(op='concept',id=pid,rev=rev-1,fields=dict(title='Old page'));ok('A stale page cannot overwrite newer work',c==409 and r.get('stale'))
key=v['approval']['concept_key'];c,r=s.post(op='concept',id=pid,rev=rev,fields=dict(cover_text='One quiet bell'));ok('Changing the concept cancels its approval',c==200 and not r['approval']['concept'])
c,q=s.post(op='approve',id=pid,rev=r['rev'],key=key);ok('An old concept approval is not accepted',c==400,q.get('error','')[:80])
c,q=s.post(op='update',id=pid,rev=r['rev']);ok('Nothing renders without concept approval',c==400,q.get('error','')[:60])
c,q=s.post(op='export',id=pid);ok('Nothing exports without final approval',c==400,q.get('error','')[:60])
for h,n in(({'Host':'evil.example'},'another host name'),({'Origin':'https://evil.example'},'another website'),({'Sec-Fetch-Site':'cross-site'},'a cross-site page')):
    c,r=s.call('/api',dict(op='check'),h);ok(f'Requests from {n} are blocked',c==403)
for path in('/media/'+pid+'/state.json','/media/'+pid+'/../../settings.json','/team/core.py','/../server.py','/data/settings.json'):
    c,_=s.get(path);ok(f'Private file {path[-24:]} is not served',c==404)
c,_=s.call('/api',b'{'+b' '*500_000,{});ok('Oversized requests are refused',c==413)
for path in('/api/analytics','/api/stories','/api/options','/api/storage','/'):
    c,_=s.call(path,raw=True);ok(f'{path} answers',c==200)
s.stop()
# the engine goes missing: the studio must still open, name the gap and offer Retry, and nothing else may render
gone=d/'moved-away';s=Server(AI_OFFICE_ENGINE=str(gone));c,h=s.get('/api/health');ok('Without the engine the studio still opens',c==200 and h['ok'] and not h['skill_ready'])
c,a=s.get('/api');miss=[i for i in a['skill']['items'] if not i['ok'] and i['level']=='need'];ok('The exact missing part is named',miss and str(gone) in miss[0]['fix'],miss and miss[0]['fix'][:120])
c,v=s.get(f'/api/p/{pid}');c,r=s.post(op='approve',id=pid,rev=v['rev'],key=v['approval']['concept_key'])
for _ in range(200):
    c,v=s.get(f'/api/p/{pid}')
    if v['job']['status'] not in('queued','working'):break
    time.sleep(.1)
ok('Work stops with a clear reason',v['job']['status']=='blocked' and 'ngine' in (v['job']['error'] or ''),v['job']['error']);ok('No picture was made by anything else',not list((d/'productions'/pid).rglob('*.mp4')));ok('Retry is offered',v['next']['op']=='resume',v['next']['label'])
s.stop();done(d)
