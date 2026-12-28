"""Stop, power cut and resume with the real server: finished work must survive and nothing may run twice. About two minutes."""
from tests.common import *
d=isolate('interrupt',GEMINI_API_KEY='stand-in');turn();Google(words=True);pid=film();s=Server();home=d/'productions'/pid;t0=time.time()
state=lambda:s.get(f'/api/p/{pid}')[1]
def until(fn,limit=150):
    end=time.time()+limit*(40 if os.environ.get('AI_OFFICE_SOFTWARE')=='1' else 1)   # without a graphics chip everything takes much longer
    while time.time()<end:
        v=state()
        if fn(v):return v
        time.sleep(.15)
    return state()
c,v=s.post(op='update',id=pid,rev=state()['rev']);ok('Production starts',c==200 and v['job']['status'] in('queued','working'));c,r=s.post(op='update',id=pid,rev=state()['rev']);ok('The same film cannot be started twice',c==400,r.get('error'))
until(lambda v:v['job']['stage'] in('voice','staging'));s.post(op='stop',id=pid);v=until(lambda v:v['job']['status'] not in('queued','working'),30);ok('Stop works and says what to do next',v['job']['status']=='cancelled' and v['next']['op']=='resume',v['job'].get('fix'))
takes={x.name:x.stat().st_mtime_ns for x in (home/'takes').glob('*.wav')} if (home/'takes').exists() else {};c,v=s.post(op='resume',id=pid);ok('Resume carries on',c==200)
shots=lambda:{x.name:x.stat().st_mtime_ns for x in (home/'shots').glob('*.mp4') if x.with_suffix('.json').exists()} if (home/'shots').exists() else {}
v=until(lambda v:v['job']['stage']=='animate' and len([k for k in shots()])>=1 and v['preview'] or v['job']['status'] not in('queued','working'));time.sleep(1.5);s.kill();had=shots();ok('The power is cut while scenes are being animated',v['job']['stage']=='animate',f'{len(had)} finished pieces on disk')
s=Server();v=state();ok('After a restart the film waits, unharmed',v['job']['status']=='interrupted' and v['next']['op']=='resume' and not v['cuts'],v['job']['error'])
c,v=s.post(op='resume',id=pid);v=until(lambda v:v['job']['status'] not in('queued','working'));ok('Resume finishes the film',v['job']['status']=='done' and len(v['cuts'])==1,v['job'].get('error') or f'{v["cuts"][0]["seconds"]:.1f} s film' if v['cuts'] else str(v['job'])[:400])
now=shots();ok('Finished pieces were reused, not made again',had and all(now.get(k)==m for k,m in had.items()),f'{len(had)} kept, {len(now)-len(had)} new');ok('Recorded lines were reused',all((home/'takes'/k).stat().st_mtime_ns==m for k,m in takes.items()),len(takes))
q=probe(home/'cuts/1/captioned.mp4');ok('The recovered film is complete',(q['width'],q['height'],q['fps'],q['audio'])==(1080,1920,30,'aac') and abs(q['frames']/30-v['cuts'][0]['seconds'])<.05,q)
code,part=s.call(f'/media/{pid}/cuts/1/captioned.mp4',headers={'Range':'bytes=100-299'},raw=True);ok('The player can jump inside the file',code==206 and len(part)==200)
s.stop();print(f'{time.time()-t0:.0f} s');done(d)
