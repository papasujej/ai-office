"""Stage check. Loads the real scenes in the engine and measures who is in the picture before any long render. It reports, and never changes a scene by itself."""
from .core import *
from . import animator,scene,board as bd
AGENT='Character & Continuity Artist'
def looks(s,L):
    """Moments worth measuring: a little after every new camera picture, at most eight."""
    t=[min(L-.05,k['t']+min(.6,(b-k['t'])*.6)) for k,b in zip(s['camera'],[*[k['t'] for k in s['camera'][1:]],L])];n=len(t);return [round(max(.05,x),3) for x in (t if n<=8 else [t[round(i*(n-1)/7)] for i in range(8)])]
def judge(p,s,rows,n):
    names={c['id']:c['name'] for c in p['board']['cast']};out=[]
    def add(text):
        if text not in [x['text'] for x in out]:out.append(dict(shot=s['id'],n=n,level='warn',text=text))
    for who in names:
        want=[r for r in rows if who in next((k['on'] for k in reversed(s['camera']) if k['t']<=r['t']+.01),[])];hit=[r for r in want if (q:=r['cast'].get(who)) and q['in'] and (q['seen'] or q['tall']>.9)]
        if want and len(hit)*2<len(want):add(f'{names[who]} is out of the picture or hidden in {len(want)-len(hit)} of {len(want)} moments that are about them.')
    if sum(r.get('clear',1)<.45 for r in rows)*2>len(rows):add('Something stands between the camera and the scene.')
    if sum(bool(r.get('wall')) for r in rows)*2>len(rows):add('The camera is inside a wall.')
    if sum(r['bright']<.06 for r in rows)*2>len(rows):add('The picture is almost black.')
    return out
def inputs(p):return [p['board'],p.get('voices'),(p.get('takes') or {}).get('lines'),*([scene.chosen(p)] if scene.chosen(p) else [])]
def run(p,ctx):
    tl=scene.timeline(p,ctx.folder);size=SIZES[p['brief']['format']];sc=scene.engine_scene(p,tl,size);samples=[dict(index=i,times=looks(s,t['length'])) for i,(s,t) in enumerate(zip(sc['shots'],tl['shots']))]
    ctx.note('Measuring every scene in the engine',.1,True);got,warn=animator.report(p,ctx,sc,samples);notes=[x for i,s in enumerate(sc['shots']) for x in judge(p,s,got[i],i+1)]+[dict(shot=None,n=None,level='warn',text='The engine says: '+w[:200]) for w in warn]
    d=ctx.folder/'thumbs';d.mkdir(exist_ok=True);names={};todo=[]
    for i,t in enumerate(tl['shots']):
        k=animator.key(sc,i,[270,480],animator.DRAFT)[:24];names[t['id']]=k+'.jpg'
        if not (d/(k+'.jpg')).exists():todo.append((round(t['start']+t['length']*.55,3),d/(k+'.jpg'),None))
    if todo:ctx.note(f'Drawing {len(todo)} scene pictures',.6,True);animator.stills(p,ctx,tl,todo,[270,480],1,sc)
    return dict(staging=notes,thumbs=names),f'{len(tl["shots"])} scenes measured, {len(notes)} thing{"s" if len(notes)!=1 else ""} to look at.'
