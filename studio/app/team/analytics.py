"""Numbers from YouTube Studio, typed in or imported by the owner, and one measurable suggestion for each film. Nothing is looked up, estimated or filled in."""
import csv,datetime,io,statistics
from .core import *
FILE='analytics.json';DAYS=7;ENOUGH=300;OTHERS=4   # views before a film says anything, and films before "usual" means something
FIELDS=dict(views=('Views',0,1e10),engaged=('Engaged views',0,1e10),watched=('Average percentage viewed',0,1000),subscribers=('Subscribers',-1e7,1e8))
HEAD=dict(title=r'video title|title|film',views=r'views',engaged=r'engaged views',watched=r'average percentage viewed ?(?:\(%\))?',subscribers=r'subscribers',days=r'days',posted=r'video publish time|posted|published')
_lock=threading.Lock()
def rows():
    f=DATA/FILE
    if not f.exists():return []
    d=read(f)
    if not isinstance(d,list):raise Bad('The saved YouTube numbers are not readable. The file was left as it is.')
    return d
def number(x,k):
    name,lo,hi=FIELDS[k]
    if x is None or x=='':return None
    try:n=float(str(x).replace(',','').replace('%','').strip()) if not isinstance(x,bool) else None
    except ValueError:n=None
    if n is None or n!=n or not lo<=n<=hi:raise Bad(f'{name}: “{str(x)[:20]}” is not a possible number.')
    return round(n,2) if k=='watched' else int(n) if n==int(n) else _bad(name)
def _bad(name):raise Bad(f'{name} must be a whole number.')
def clean(r):
    title=' '.join(str(r.get('title') or '').split())[:120]
    if not title:raise Bad('Give the title of the film.')
    out=dict(title=title,**{k:number(r.get(k),k) for k in FIELDS},days=DAYS)
    if out['views'] is None:raise Bad(f'“{title}” has no views. Views are needed.')
    if out['engaged'] is not None and out['engaged']>out['views']:raise Bad(f'“{title}” has more engaged views than views. Check the numbers.')
    if r.get('days') not in(None,'') and str(r['days']).strip()!=str(DAYS):raise Bad(f'“{title}” covers {r["days"]} days. Use the first {DAYS} days for every film, or they cannot be compared.')
    if r.get('posted'):
        x=str(r['posted']).strip()
        for f in('%Y-%m-%d','%b %d, %Y'):
            with contextlib.suppress(ValueError):out['posted']=datetime.datetime.strptime(x,f).strftime('%Y-%m-%d');break
        else:raise Bad(f'The date “{x[:20]}” is not readable. Write it like 2027-01-31.')
        if (datetime.date.today()-datetime.date.fromisoformat(out['posted'])).days<DAYS:raise Bad(f'“{title}” has not been online for {DAYS} full days yet.')
    if r.get('film'):store.load(r['film']);out['film']=r['film']
    return out
def save(new):
    """One row for each film. Typing a film again corrects its row."""
    with _lock:
        old=rows();by={r.get('film') or r['title'].lower():r for r in old}
        for r in new:by[r.get('film') or r['title'].lower()]=dict(r,at=time.time())
        atomic(DATA/FILE,list(by.values()))
def remove(title):
    with _lock:
        old=rows();left=[r for r in old if r['title']!=title]
        if len(left)==len(old):raise Bad('That film has no numbers.')
        atomic(DATA/FILE,left)
def parse(text,seven=False):
    """Rows of a table exported from YouTube Studio. Its totals row is left out. Nothing is saved if one row is wrong."""
    if not isinstance(text,str) or len(text)>300_000:raise Bad('That table is too large.')
    if seven is not True:raise Bad(f'Confirm first that the table covers the first {DAYS} days of every film.')
    first=text.lstrip('\ufeff').split('\n',1)[0];table=list(csv.reader(io.StringIO(text.lstrip('\ufeff')),delimiter='\t' if '\t' in first else ';' if first.count(';')>first.count(',') else ','))
    if len(table)<2:raise Bad('That table has no rows.')
    at={k:next((i for i,h in enumerate(table[0]) if re.fullmatch(p,h.strip().lower())),None) for k,p in HEAD.items()}
    if at['title'] is None or at['views'] is None:raise Bad('The table needs the columns “Video title” and “Views”.')
    out=[]
    for n,r in enumerate(table[1:],2):
        if not any(x.strip() for x in r) or r[0].strip().lower()=='total':continue
        q={k:r[i] for k,i in at.items() if i is not None and i<len(r)}
        if not q.get('title','').strip():continue   # a video that was deleted
        try:out.append(clean(q))
        except Bad as e:raise Bad(f'Row {n}: {e} Nothing was imported.')
    if not out:raise Bad('No film was found in that table.')
    return out
def rate(r):return r['engaged']/r['views']*100 if r.get('engaged') is not None and r['views'] else None
def advise(r,every):
    """One suggestion with a number to beat, or an honest “too little to say”. The usual value is the median of the other films."""
    if r['views']<ENOUGH:return dict(ready=False,text=f'Too little to say. {r["views"]:,} views in {DAYS} days, and at least {ENOUGH} are needed.')
    rest=[x for x in every if x is not r and x['views']>=ENOUGH];usual={}
    for k,f in(('stayed',rate),('watched',lambda x:x.get('watched')),('subs',lambda x:x['subscribers']/x['views']*1000 if x.get('subscribers') is not None else None)):
        v=[y for x in rest if (y:=f(x)) is not None];mine=f(r)
        if mine is not None and len(v)>=OTHERS:usual[k]=(mine,statistics.median(v))
    if not usual:return dict(ready=False,text=f'Too little to compare. This needs {OTHERS} other films with at least {ENOUGH} views and the same numbers filled in. There {"is" if len(rest)==1 else "are"} {len(rest)} so far.')
    k=min(usual,key=lambda k:usual[k][0]/usual[k][1] if usual[k][1]>0 else 9);mine,med=usual[k];gap=mine/med if med>0 else 9
    name,do=dict(stayed=('engaged views out of all views','Change one thing in the first scene of the next film: show the odd result before the first word ends.'),watched=('average percentage viewed','Make the next film about a tenth shorter by cutting its slowest scene, and keep the rest the same.'),subs=('subscribers for each 1,000 views','End the next film on the same main character as this one, so there is a reason to come back.'))[k];unit='' if k=='subs' else ' %';d=2 if k=='subs' else 1
    if gap>=.95:return dict(ready=True,text=f'No weak spot. The lowest value is {name}: {mine:.{d}f}{unit}, your usual is {med:.{d}f}{unit}. Repeat the opening style of this film once and see whether it stays above {med:.{d}f}{unit}.',measure=k,value=round(mine,2),beat=round(med,2))
    return dict(ready=True,text=f'Weakest point: {name}, {mine:.{d}f}{unit} against your usual {med:.{d}f}{unit}. {do} It worked if the next film gets above {med:.{d}f}{unit} in its first {DAYS} days. This is a test, not a proven cause.',measure=k,value=round(mine,2),beat=round(med,2))
def view():
    every=rows();return dict(days=DAYS,enough=ENOUGH,rows=[dict(r,stayed=None if rate(r) is None else round(rate(r),1),advice=advise(r,every)) for r in sorted(every,key=lambda r:(r.get('posted') or '',r['at']),reverse=True)],films=[dict(id=p['id'],title=p['title']) for p in store.all() if p.get('exports') and not p.get('hidden')])
