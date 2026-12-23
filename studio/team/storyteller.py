"""The built-in writer. Free, offline, no model: a complete original story from nothing, a topic, or the owner's own script."""
from .core import *
from . import writer
from . import stagecraft as sc
AGENT='Built-in Writer'
def active(p):
    """Does the built-in writer do this film? Only films it began, or films no model has begun while none is chosen. A rejected key never lands here."""
    from . import brain
    return (p.get('idea') or {}).get('by')=='builtin' or brain.status()['writer']=='builtin' and not brain.on(p)
def concept(p,ctx):raise Blocked('The built-in writer is still being installed.','Write the concept yourself, or press Retry later.')
def script(p,ctx):
    b,i=p['brief'],p['idea']
    if b.get('script'):rows=writer.split(b['script'],[(c['name'],c['name']) for c in i['characters']])
    else:rows=[dict(who='narrator',text=x['happens']) for x in i['beats']]
    return dict(script=dict(lines=[r for r in rows if r['text']],notes=[r['note'] for r in rows if r.get('note')],kept=bool(b.get('script')))),f'{len(rows)} lines.'
def board(p,ctx):
    from . import storyboard
    s=p['idea']['settings'][0];who=[c['id'] for c in p['cast']];rows=[]
    for n,l in enumerate(storyboard.lines(p)):
        w=l['who'] if l['who'] in who else who[n%len(who)]
        rows.append(dict(set=s['set'],light=s['light'],cast=[dict(who=x) for x in who],camera=dict(frame=['full','medium','close'][n%3],angle=['front','left','right'][n%3],on=[w]),lines=[l],actions=[dict(who=w,do='look',target='camera' if n%2 else 'up',at=.1),dict(who=w,do='nod',at=.9)]))
    rows[-1]['seconds']=3.2;b,bad=sc.board(dict(music='playful',shots=rows),p['cast']);b['cover']=dict(shot=b['shots'][-1]['id']);return dict(board=b,board_by='builtin',board_notes=bad[:20]),f'{len(rows)} scenes.'
