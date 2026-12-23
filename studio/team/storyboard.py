"""Storyboard Director. Turns the script into editable scenes that the animation skill can really perform."""
import math
from .core import *
from . import brain,scene
from .room import *
AGENT='Storyboard Director'
CRAFT='''You are the Storyboard Director. You decide what the viewer sees, scene by scene.
- A scene lasts 2 to 5 seconds and carries one or two script lines. Every script line is used exactly once, in order. Add one or two silent scenes where the picture should do the work, above all for the ending.
- Something moves in the first half second of every scene. Tie actions to spoken words with "cue" so gestures land on the words.
- Show the cause, then the reaction: a character looks at a thing before touching it, and their face changes after it works or fails.
- Vary framing and angle from one scene to the next. Start wide or full to show the place, go close for reactions, use macro only for a small object or a glow.
- "on" lists only what must be in frame. For a hand on a prop, list both the character and the prop and use full or medium.
- Characters keep their place, expression, held item and light states between scenes, so leave "at" and "state" out unless something changed off screen.
- To push or drag a crate, table, ladder or other loose thing, give the character push (walks behind it) or pull (drags it along behind). target is the thing, to is where it ends up; leave to out for its usual place in the set. Add enter "left" or "right" when they bring it in from outside the picture: it then stays out of sight in the scenes before. The thing stays where it was left.
- An added thing stays in the set until the place changes. Put it where it will not stand between the camera and later action, for example far_left, far_right or beside the door, never in front of a switch or lamp someone uses later.
- Picture and words agree: if a line says that someone climbs, walks, grabs or opens something, that scene shows it, starting from where they last stood. Nobody climbs down who was not up on something.
- Keep the light the same from scene to scene in one place, unless "later" says that time has passed.
- A small light such as a firefly only reads against a dark wall or sky. Keep it away from a lit lamp, and give question and answer their own beats: one light blinks, then the other replies. A blinking lamp reads best when it was off before.
- Keep "top" and "high" for things on a floor or table. A thing on a wall is filmed from the front, left, right or low.
- To touch something a character must stand within reach of it. If it is too high, send them to a mark that lifts them first.
- Keep the lower quarter of the frame free of important action, captions sit there.
- The last scene shows the final image long enough to understand with no sound: at least 3 seconds, with music "swell" or "out" if silence is stronger.'''
def places(sets):
    """Exact coordinates, so a character is only asked to touch what it can reach."""
    f=lambda p:'('+','.join(f'{x:g}' for x in[round(v,2) for v in p])+')';out=[]
    for k in sets:
        s=sc.SETS[k];out.append(f'[{k}] {sc.NOTES[k]}\n  marks: '+', '.join(n+f(m) for n,m in s['marks'].items())+('\n  props: '+', '.join(f'{n}{"" if q["type"]==n else ":"+q["type"]}{f(q["at"])}' for n,q in s['props'].items()) if s['props'] else ''))
    return 'Positions are (left-right, height, toward viewer) in metres.\n'+'\n'.join(out)
def reach(c):
    leg,b,_,_=sc.DIMS[c['species']];k=sc.SIZE[c['species']]*c['size'];return round((leg+.8*b)*k,2),round(dict(human=.5,robot=.48,animal=.42,bug=0).get(c['species'],.4)*1.55*k+.13,2)  # the body leans in as the arm stretches; measured in the engine
def people(cast):
    out=[]
    for c in cast:
        y,r=reach(c);out.append(f'- {c["id"]}: {c["name"]}, {c["species"]}, {sc.height(c):.2f} m tall'+(', flies, glows, has no hands' if c['species']=='bug' else f', shoulder at {y} m above their feet, arms reach {r} m')+(f'. {c["nature"]}' if c.get('nature') else ''))
    return '\n'.join(out)
def rate(p,b):
    """Problems a strict editor would send back, beyond unsupported controls."""
    tl=scene.timeline(dict(p,board=b),store.folder(p['id']),b);bad=[f'Scene {x["n"]}: {x["text"]}' for x in tl['notes'] if x['kind']=='words'];run=0;last=None
    for s in tl['shots']:
        if s['length']>6.6 and len(s['lines'])>1:bad.append(f'Scene {s["n"]} runs about {s["length"]:.0f} seconds. Split it or move a line.')
        if not s['actions']:bad.append(f'Scene {s["n"]} has no action. Give someone something visible to do.')
        k=(s['camera']['frame'],s['camera']['angle']);run=run+1 if k==last else 0;last=k
        if run==2:bad.append(f'Scenes {s["n"]-2} to {s["n"]} use the same framing and angle. Change one.')
        kinds={c['id']:c for c in p['cast']};now={c['who']:scene.stand(s,c['at'],c['who'],kinds,{}) for c in s['cast']}
        for a in s['actions']:
            w=a['who']
            if w in now and a['do'] in('walk','run','jump_to','climb','slide','fly'):now[w]=a.get('dest') or scene.stand(s,a['to'],w,kinds,now)
            if w in now and a.get('path'):now[w]=a['path']['b']
            if w in now and a['do'] in sc.HANDY:
                q=scene.prop_xyz(s,a['target'])
                if q:
                    y,r=reach(kinds[w]);d=math.dist((now[w][0],now[w][1]+y,now[w][2]),q)-r-sc.touch(s,a['target'])
                    if d>.15:bad.append(f'Scene {s["n"]}: {w} is {d:.1f} m too far from {a["target"]} to {a["do"]} it. Move them closer first, or to a higher mark.')
    return bad
def cover_lines(rows,script):
    """Every script line exactly once and in order, whatever came back."""
    seen=set();n=len(script);notes=[]
    for r in rows:
        keep=[]
        for i in r.get('lines') or []:
            if isinstance(i,int) and 0<i<=n and i not in seen:seen.add(i);keep.append(i)
        r['lines']=sorted(keep)
    order=[i for r in rows for i in r['lines']]
    if order!=sorted(order):
        it=iter(sorted(order))
        for r in rows:r['lines']=[next(it) for _ in r['lines']]
    for i in range(1,n+1):
        if i in seen:continue
        k=next((x for x in range(len(rows)-1,-1,-1) if rows[x]['lines'] and rows[x]['lines'][-1]<i),0);rows[k]['lines']=sorted(rows[k]['lines']+[i]);seen.add(i);notes.append(f'Line {i} was missing and is now in scene {k+1}.')
    return notes
def brief(p,script):
    o=p['packaging']['options'][p['packaging']['pick']];sets=list(dict.fromkeys(x['set'] for x in p['idea']['settings']))
    return f'''Story: {p["idea"]["premise"]}
Opening image: {o["hook_action"]}
Final image: {p["idea"]["payoff"]}. {p["idea"]["muted"]}
The ending must deliver: {p["packaging"]["promise"]}

Cast (use these ids):
{people(p["cast"])}

{places(sets)}

{acts_list()}

Script lines:
'''+'\n'.join(f'{n+1}. {"" if l["who"]=="narrator" else "["+l["who"]+" speaks] "}{l["text"]}'+(f' (owner\'s direction: {l["note"]})' if l.get('note') else '') for n,l in enumerate(script))
def steady(b):
    """One place keeps one light until time passes: a drafted scene that jumps gets the light of the scene before it."""
    notes=[];last=None
    for i,s in enumerate(b['shots']):
        if last and last['set']==s['set'] and not s.get('later') and last['light']!=s['light']:notes.append(f'Scene {i+1} now keeps the {last["light"]} light of scene {i}.');s['light']=last['light']
        last=s
    return notes
def lines(p):
    ids={c['name'].lower():c['id'] for c in p['cast']}|{c['id']:c['id'] for c in p['cast']};return [dict(l,who=ids.get(l['who'].lower(),'narrator')) for l in p['script']['lines']]
def inputs(p):return [p['script'],p['cast'],p['idea'],p['packaging']['promise'],p['packaging']['options'][p['packaging']['pick']]['hook_action'],p['brief']['length'],p['brief']['format']]
def run(p,ctx):
    script=lines(p);ctx.note('Planning the scenes',.2,True)
    top=O('*',mood=E(sc.MOODS),cover=INT('number of the scene that makes the best cover image'),shots=L(shot_shape(False),6,24))
    d,_=brain.ask(ctx,AGENT,HOUSE+'\n'+CRAFT,brief(p,script)+f'\n\nPlan {max(8,round(p["brief"]["length"]/4))} to {round(p["brief"]["length"]/2.9)} scenes for a {p["brief"]["length"]}-second {"vertical" if p["brief"]["format"]=="9:16" else p["brief"]["format"]} film.',top,timeout=600)
    rows=d['shots'];notes=cover_lines(rows,script);b,bad=sc.board(dict(music=d['mood'],shots=[unflat(r,script) for r in rows]),p['cast']);bad=bad+(rate(p,b) if b['shots'] else []);sent=0
    while bad and sent<2:
        sent+=1;ctx.note(f'Fixing {len(bad)} staging problem{"s" if len(bad)>1 else ""}',.5+.2*sent,True)
        nums=sorted({int(m) for x in bad for m in re.findall(r'Scenes? (\d+)',x)});nums=[n for n in nums if n<=len(rows)]
        if not nums:break
        try:f,_=brain.ask(ctx,AGENT,HOUSE+'\n'+CRAFT,brief(p,script)+'\n\nCurrent plan, one line per scene:\n'+'\n'.join(f'{i+1}. {r["purpose"]} [lines {r["lines"]}] {r["frame"]} {r["angle"]} on {",".join(r["on"])}; ends with '+(', '.join(f'{a["who"]} {a["do"]} {a.get("to") or a.get("target") or a.get("face") or ""}'.strip() for a in r['actions'][-3:])) for i,r in enumerate(rows))+'\n\nThese scenes have problems:\n'+'\n'.join('- '+x for x in bad)+'\n\nFull data of the scenes to fix:\n'+'\n'.join(f'Scene {n}: '+json.dumps(rows[n-1],ensure_ascii=False) for n in nums)+'\n\nReturn a corrected version of each of these scenes and nothing else. To split a scene, return two entries with the same number.',O('*',fixed=L(O('*',scene=INT(),shot=shot_shape(False)),1,len(nums)*2)),timeout=600)
        except Blocked:
            if sent>1:break
            raise
        by={}
        for x in f['fixed']:by.setdefault(x['scene'],[]).append(x['shot'])
        new=[]
        for i,r in enumerate(rows):new+=by.get(i+1) if i+1 in nums and by.get(i+1) else [r]
        notes+=cover_lines(new,script);b2,bad2=sc.board(dict(music=d['mood'],shots=[unflat(r,script) for r in new]),p['cast']);bad2=bad2+(rate(p,b2) if b2['shots'] else [])
        if len(bad2)<=len(bad):rows,b,bad=new,b2,bad2
        else:break
    if not b['shots']:raise Blocked('The storyboard came back empty.','Press Retry.')
    notes+=steady(b);b['shots'][0]['transition']='cut'   # the first frame has to stop the scroll, so a drafted film never opens on black
    b['cover']=dict(shot=b['shots'][min(len(b['shots']),max(1,d['cover']))-1]['id']);return dict(board=b,board_by=brain.name(),board_notes=[x for x in notes+bad][:20]),f'{len(b["shots"])} scenes.'+(f' {len(bad)} staging notes left for the stage check.' if bad else '')
