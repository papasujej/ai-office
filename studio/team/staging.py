"""Stage check. Loads the real scenes in the skill's engine, measures who is in frame, hidden, cropped, under the captions or out of reach, and corrects cameras and positions before any long render."""
import math
from .core import *
from . import animator,scene,storyboard,stagecraft as sc
AGENT='Character & Continuity Artist'
EYES,MOUTH=dict(human=.2,robot=.24,animal=.22,bug=.28),dict(human=.3,robot=.36,animal=.33,bug=.42)
CAPTION=(.675,.77)   # the band captions use on a vertical frame
WIDER=dict(macro='close',close='medium',medium='full',full='wide',wide='wide')
def moments(s):
    """Times worth checking: early, middle, late, and the instant of every reach."""
    L=s['length'];t={round(L*k,3) for k in(.12,.5,.92)}
    for a in s['actions']:
        if a['do'] in sc.HANDY:t.add(round(min(L-.03,a['t']+.42),3))
    return sorted(t)[:7]
def judge(s,rows,kinds,port):
    """Score one scene from measured positions. Returns (penalty, plain-language problems)."""
    n=max(1,len(rows));dim=lambda w:sum(r.get('clear',{}).get(w,1)<.5 for r in rows)/n
    bad={};things=sc.options(s,list(kinds.values()))['props'];small=lambda w:sc.V['kinds'].get(things.get(w),{}).get('radius',0)<.4;on=s['camera']['on'];frame=s['camera']['frame'];tight=frame in('close','macro');cap=port and any(True for _ in s['said'])
    def add(k,w,text):
        v=bad.get(k);bad[k]=(max(w,v[0]) if v else w,text)
    for r in rows:
        for w in on:
            c=r['cast'].get(w)
            if c:
                if not c['shown']:continue
                x0,y0,x1,y1=c['box'];sp=kinds[w]['species'];face=[y0+(y1-y0)*k[sp] for k in(EYES,MOUTH)]
                if not c['head']:add(('hid',w),3,f'{kinds[w]["name"]}\'s face is hidden or out of frame')
                elif c.get('body') is not None and c['body']<.5:add(('body',w),1.8,f'{kinds[w]["name"]} is mostly hidden behind something')
                if c['inside']<(.3 if tight else .72):add(('crop',w),1.6*(1-c['inside']),f'{kinds[w]["name"]} is cut off')
                if not tight and y0<.015:add(('top',w),.8,f'{kinds[w]["name"]}\'s head touches the top')
                if cap and any(CAPTION[0]-.01<f<CAPTION[1] for f in face):add(('cap',w),1.4,f'captions cover {kinds[w]["name"]}\'s face')
                if not tight and (x0<.015 or x1>.985):add(('edge',w),.5,f'{kinds[w]["name"]} is pushed to the edge')
                if x1-x0<.055 and frame!='wide':add(('tiny',w),1,f'{kinds[w]["name"]} is very small')
            elif w in r['focus']:
                x,y=r['focus'][w]
                if not(.04<x<.96 and .04<y<.97):add(('out',w),2,f'the {w.replace("_"," ")} is out of frame')
                elif dim(w)>.5:add(('block',w),1.8,f'the {w.replace("_"," ")} is hidden behind something')
                elif cap and small(w) and CAPTION[0]<y<CAPTION[1]:add(('capp',w),.7,f'captions cover the {w.replace("_"," ")}')
        if r.get('front',0)>.16:add(('front',),1+2*r['front'],'something stands between the camera and the scene')
        if r.get('near',0)>.3:add(('near',),1.3,'something close to the camera blocks the view')
    return round(sum(v[0] for v in bad.values()),3),[v[1] for v in bad.values()]
def gaps(s,rows,kinds):
    out=[]
    for a in s['actions']:
        if a['do'] in sc.HANDY and a['who'] in kinds:
            r=min(rows,key=lambda r:abs(r['t']-min(s['length']-.03,a['t']+.42)));g=r['reach'].get(a['who'],0)
            if g>.08+sc.touch(s,a['target']):out.append((a,g))
    return out
def options(s):
    """Cameras to try, nearest to the director's choice first."""
    c=s['camera'];out=[dict(c)]
    for lift in(.05,.1,-.05,-.09,.18):out.append(dict(c,lift=lift))
    for sh in(.12,-.12):out.append(dict(c,shift=sh))
    calm=c['move'] if c['move'] in('push','pull','hold','handheld') else 'push'
    for f in(c['frame'],WIDER[c['frame']]):
        for a in dict.fromkeys([c['angle'],'front','left','right','low','high']):
            for lift,mv in((0,c['move']),(.1,c['move']),(0,calm)):
                x={k:v for k,v in c.items() if k not in('lift','shift')};x.update(frame=f,angle=a,move=mv)
                if lift:x['lift']=lift
                if x not in out:out.append(x)
    return out[:30]
def closer(p,s,a,kinds):
    """A standing place in this set from which the character can really touch the target."""
    w=a['who'];q=scene.prop_xyz(s,a['target']) or (s['end']['xyz'].get(a['target']) if a['target'] in kinds else None)
    if not q:return None
    if a['target'] in kinds:q=[q[0],q[1]+sc.height(kinds[a['target']])*.6,q[2]]
    y,r=storyboard.reach(kinds[w]);now=scene.stand(s,next(c for c in s['cast'] if c['who']==w)['at'],w,kinds,{});best=None
    for n,m in sc.SETS[s['set']]['marks'].items():
        d=math.dist((m[0],m[1]+y,m[2]),q)-r-sc.touch(s,a['target'])
        if d<=.04 and 'railing' not in n and 'over' not in n and 'near' not in n:
            k=math.dist(now,m)
            if best is None or k<best[0]:best=(k,n)
    if best:return best[1]
    for g in sorted({now[1],sc.SETS[s['set']]['marks']['center'][1]}):
        dy=q[1]-(g+y)
        if abs(dy)<r*.96:
            flat=math.sqrt((r*.93)**2-dy*dy);side=-1 if now[0]<q[0] else 1;z=min(now[2],q[2]+max(.18,flat*.55));dx=math.sqrt(max(0,flat*flat-(z-q[2])**2)) if abs(z-q[2])<flat else 0
            if abs(z-q[2])>=flat:z=q[2]+flat*.75;dx=flat*.6
            return [round(q[0]+side*max(.12,dx),2),round(g,2),round(z,2)]
    return None
def check(p,ctx,which=None,fix=True):
    """Measure every scene (or only `which` ids), fix what can be fixed by moving the camera or the character, report the rest."""
    b=copy.deepcopy(p['board']);kinds={c['id']:c for c in p['cast']};size=SIZES[p['brief']['format']];port=size[1]>size[0];notes=[];changed=[]
    pick=lambda tl:[i for i,s in enumerate(tl['shots']) if which is None or s['id'] in which]
    def measure(tl,idx):
        q=dict(p,board=b);sc_=scene.engine_scene(q,tl,size);return animator.report(q,ctx,sc_,[dict(index=i,times=moments(tl['shots'][i])) for i in idx])
    tl=scene.timeline(dict(p,board=b),ctx.folder,b);idx=pick(tl);ctx.note('Checking positions in the engine',.1,True);rows=measure(tl,idx)
    if fix:
        moved=False
        for i in idx:
            s=tl['shots'][i]
            for a,g in gaps(s,rows[i],kinds):
                at=closer(p,s,a,kinds);raw=next(x for x in b['shots'] if x['id']==s['id'])
                if at is None:notes.append(dict(shot=s['id'],n=s['n'],level='warn',text=f'{kinds[a["who"]]["name"]} cannot reach the {a["target"].replace("_"," ")} from anywhere in this set, so the hand stops {g:.1f} m short.'));continue
                here=next(c for c in s['cast'] if c['who']==a['who']);walked=[x for x in s['actions'] if x['who']==a['who'] and x['do'] in('walk','run','climb','jump_to','slide') and x['t']<a['t']];act=next(x for x in raw['actions'] if x['id']==a['id'])
                if walked:next(x for x in raw['actions'] if x['id']==walked[-1]['id'])['to']=at
                else:
                    k=scene.stand(s,at,a['who'],kinds,{});d=scene.travel(scene.stand(s,here['at'],a['who'],kinds,{}),k,'walk');up=k[1]-scene.stand(s,here['at'],a['who'],kinds,{})[1]>.2
                    if a['t']>=d*.8 or i==0:raw['actions'].insert(0,dict(id=sc.newid('a',{x['id'] for x in raw['actions']}),who=a['who'],do='climb' if up else 'walk',to=at,at=0,**({'seconds':round(max(.5,a['t']-.1),2)} if a['t']>.6 else {})))
                    else:
                        c=next((c for c in raw['cast'] if c['who']==a['who']),None)
                        if c is None:c=dict(who=a['who']);raw['cast'].append(c)
                        c['at']=at
                moved=True;changed.append(s['id']);notes.append(dict(shot=s['id'],n=s['n'],level='fixed',text=f'Moved {kinds[a["who"]]["name"]} within reach of the {a["target"].replace("_"," ")}.'))
        if moved:tl=scene.timeline(dict(p,board=b),ctx.folder,b);rows=measure(tl,idx)
    ctx.note('Trying better camera positions',.45,True);left={};todo=[]
    for i in idx:
        sco,bad=judge(tl['shots'][i],rows[i],kinds,port);left[i]=(sco,bad)
        if sco>=.7 and fix:todo.append(i)
    if todo:
        q=dict(p,board=b);base=scene.engine_scene(q,tl,size);var=[];plan=[]
        for i in todo:
            for c in options(tl['shots'][i]):e=dict(base['shots'][i],camera=c,id=f'v{len(var)}');L=e['end']-e['start'];e['start']=var[-1]['end'] if var else 0;e['end']=round(e['start']+L,4);plan.append((i,c));var.append(e)
        rep=animator.report(q,ctx,dict(base,shots=var,duration=var[-1]['end']),[dict(index=k,times=moments(tl['shots'][plan[k][0]])) for k in range(len(var))]);best={}
        for k,(i,c) in enumerate(plan):
            s=dict(tl['shots'][i],camera=c);sco,bad=judge(s,rep[k],kinds,port);cost=sco+.02*(k-plan.index((i,options(tl['shots'][i])[0])))
            if i not in best or cost<best[i][0]:best[i]=(cost,sco,bad,c)
        for i in todo:
            cost,sco,bad,c=best[i];s=tl['shots'][i]
            if sco<left[i][0]-.3:
                raw=next(x for x in b['shots'] if x['id']==s['id']);was=left[i][1];raw['camera']=c;left[i]=(sco,bad);changed.append(s['id']);notes.append(dict(shot=s['id'],n=s['n'],level='fixed',text='Adjusted the camera: '+', '.join(was)+'.'))
    for i in idx:
        if left[i][0]>=.7:notes.append(dict(shot=tl['shots'][i]['id'],n=i+1,level='warn',text='Check framing: '+', '.join(left[i][1])+'.'))
    return b,notes+[dict(x,level='warn' if x['kind'] in('words','light') else 'info') for x in tl['notes']],sorted(set(changed))
def thumb_key(e,cast,size):
    who={c['who'] for c in e['cast']};from . import skill
    return keyof(['thumb1',skill.stamp(),{k:v for k,v in e.items() if k not in('start','end','id')},{k:v for k,v in cast.items() if k in who},round(e['end']-e['start'],3),size])[:24]
def thumbs(p,ctx):
    """One real frame per scene for the timeline. Unchanged scenes keep theirs."""
    tl=scene.timeline(p,ctx.folder);size=SIZES[p['brief']['format']];sc_=scene.engine_scene(p,tl,size);d=ctx.folder/'thumbs';d.mkdir(exist_ok=True);rows=[];out={}
    for s,e in zip(tl['shots'],sc_['shots']):
        k=thumb_key(e,sc_['cast'],size);out[s['id']]=k+'.jpg'
        if not (d/(k+'.jpg')).exists():rows.append((round(s['start']+min(s['length']-.05,max(.45,s['length']*.62)),3),d/(k+'.jpg'),None))
    if rows:ctx.note(f'Drawing {len(rows)} storyboard frames',.85,True);small=[size[0]//3,size[1]//3];animator.stills(p,ctx,tl,rows,small,1.5)
    return out
def inputs(p):return [p['board'],p['cast'],p.get('voices'),p['brief']['format']]
def run(p,ctx):
    b,notes,changed=check(p,ctx);q=dict(p,board=b);t=thumbs(q,ctx);n=[x for x in notes if x['level']=='fixed'];w=[x for x in notes if x['level']=='warn']
    return dict(board=b,staging=notes,thumbs=t),f'{len(b["shots"])} scenes measured in the engine. {len(n)} corrected, {len(w)} to watch.'
