"""Who writes: Claude on the user's own Anthropic API key, a free local model through Ollama, or the built-in storyteller. One question in, one checked JSON answer out. No subscription login is ever used."""
import math
from .core import *
from . import claude_api,host,local_ai
MODELS=['sonnet','opus','haiku']
WRITERS=['auto','claude','local','builtin']
DEFAULT=dict(writer='auto',model='sonnet',look=True,local_model='')
FRESH=60   # seconds a status is good for
_seen={'at':0,'row':None,'bad':None}
def valid(k,v):return k in DEFAULT and type(v) is type(DEFAULT[k]) and (k!='writer' or v in WRITERS) and (k!='model' or v in MODELS) and (k!='local_model' or re.fullmatch(r'[\w.:/@-]{0,200}',v) is not None)
def settings():
    s=dict(DEFAULT);f=DATA/'settings.json'
    if f.exists():
        try:d=read(f)
        except ValueError:d={}
        if isinstance(d,dict):
            if d.get('claude') is False:s['writer']='builtin'   # the on/off switch of older versions
            s.update({k:v for k,v in d.items() if valid(k,v)})
    return s
def configure(**kw):
    s=settings()
    if 'claude' in kw:
        on=kw.pop('claude')
        if type(on) is not bool:raise Bad('Unknown setting.')
        s['writer']='builtin' if not on else 'auto' if s['writer']=='builtin' else s['writer']
    for k,v in kw.items():
        if not valid(k,v):raise Bad('Unknown setting.')
        s[k]=v
    atomic(DATA/'settings.json',s);_seen['at']=0;return s
def key():
    """The key saved by “Add Claude key”. Read when it is needed, handed to Anthropic only, never shown, logged or stored by the app."""
    try:return host.secret_get()
    except Exception:return ''
def _claude():
    k=key()
    if not k:_seen['bad']=None;return dict(ready=False,why='No Claude API key is saved yet.',fix=f'Double-click “{host.KEYFILE}” in the AI Office folder, then press Check again.')
    if _seen['bad']==keyof(k):return dict(ready=False,why='Anthropic did not accept the saved API key.',fix=f'Double-click “{host.KEYFILE}” in the AI Office folder and paste a working key. Then press Check again.')
    return dict(ready=True,why='Uses your own Anthropic API key. Each request is billed to your Anthropic account.',fix='')
def _local(want,wait):
    rows=local_ai.installed(wait);names=[r['name'] for r in rows or []];m=local_ai.pick(rows or [],want);row=dict(ready=bool(m),models=names,model=m or '')
    if m:return dict(row,why=f'{m} writes through Ollama, free and only on {host.HERE}. It is slower and simpler than Claude.',fix='')
    if rows is None:return dict(row,why=f'Ollama is not running on {host.HERE}.',fix='Install or start Ollama (ollama.com), then press Check again.')
    if want:return dict(row,why=f'The local model “{want}” is not installed.',fix='Choose another local model in Settings.')
    if names:return dict(row,why='No installed local model has a size that suits this work.',fix='Install a model with 7 to 14 billion parameters in Ollama, or choose one of yours in Settings.')
    return dict(row,why='Ollama is running, but it has no model for writing.',fix='Install a model with 7 to 14 billion parameters in Ollama, then press Check again.')
def status(fresh=False,again=False):
    """Who writes now, and what is missing for the others. The key itself is never returned. again: give a rejected key one more chance."""
    if again:_seen['bad']=None
    if not (fresh or again) and _seen['row'] and time.time()-_seen['at']<FRESH:return _seen['row']
    s=settings();c=_claude();l=_local(s['local_model'],2 if again else .4);w=s['writer']
    if w=='auto':w='claude' if key_known(c) else 'local' if l['ready'] else 'builtin'   # a rejected key stops the work, it never hands the film to another writer
    if w=='builtin':row=dict(ready=False,why='The built-in storyteller writes. It is free and works offline.' if s['writer']=='builtin' else 'No Claude key is saved and no suitable local model is running, so the built-in storyteller writes. It is free and works offline.',fix='For freer stories choose Claude or a local model in Settings.' if s['writer']=='builtin' else f'For freer stories add a Claude key (double-click “{host.KEYFILE}”) or start Ollama. Then press Check again.',model='')
    else:q=c if w=='claude' else l;row=dict(ready=q['ready'],why=q['why'],fix=q['fix'],model=s['model'] if w=='claude' else l['model'])
    row.update(writer=w,claude=c,local=l);_seen.update(at=time.time(),row=row);return row
def key_known(c):return c['ready'] or _seen['bad'] is not None
def ready():
    """True when a model is the writer. If it cannot be reached right now, ask() stops with a clear reason, and nobody else steps in unnoticed."""
    return status()['writer']!='builtin'
def on(p):
    """The same for one film. A film that a model began is not finished by simpler means just because that model is gone: ask() then says what is missing."""
    return ready() or ((p.get('writer') or {}).get('by') or p.get('by')) in('claude','local') and settings()['writer']!='builtin'
def name():return status()['writer']
def can_search():return status()['writer']=='claude'
def can_see():
    st=status();return st['writer']=='claude' or st['writer']=='local' and st['ready'] and local_ai.sees(st['model'])

# ---- checking an answer ----
def _alike(s):return re.sub(r'[\s_-]+','_',str(s).strip()).casefold()
def fit(v,s,at='',last=False):
    """The value in the asked shape, plus what is wrong with it. Harmless slips are put right: capitals, 3.0 for 3, unknown extra fields. last=True also drops optional fields that are wrong and items beyond the limit."""
    t=s.get('type');here=at or 'answer'
    if t=='object':
        if not isinstance(v,dict):return v,[f'{here} must be an object']
        out={};bad=[];need=s.get('required',[])
        for k,q in s.get('properties',{}).items():
            p=f'{at}.{k}' if at else k
            if v.get(k) is None:
                if k in need:bad.append(f'{p} is missing')
                continue
            x,b=fit(v[k],q,p,last)
            if b and last and k not in need:continue
            out[k]=x;bad+=b
        return out,bad
    if t=='array':
        if not isinstance(v,list):return v,[f'{here} must be a list']
        lo,hi=s.get('minItems',0),s.get('maxItems',0)
        if last and hi:v=v[:hi]
        rows=[fit(x,s['items'],f'{here}[{i}]',last) for i,x in enumerate(v)];bad=[b for _,bs in rows for b in bs]
        if len(v)<lo:bad.append(f'{here} has {len(v)} items, at least {lo} are needed')
        if hi and len(v)>hi:bad.append(f'{here} has {len(v)} items, at most {hi} are allowed')
        return [x for x,_ in rows],bad
    if t=='boolean':
        if isinstance(v,str) and v.strip().lower() in('true','false'):v=v.strip().lower()=='true'
        return v,[] if isinstance(v,bool) else [f'{here} must be true or false']
    if t in('integer','number'):
        if isinstance(v,str):
            with contextlib.suppress(ValueError):v=float(v)
        if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or t=='integer' and v!=int(v):return v,[f'{here} must be a '+('whole number' if t=='integer' else 'number')]
        return int(v) if v==int(v) else v,[]
    if t=='string':
        if isinstance(v,(int,float)) and not isinstance(v,bool):v=str(v)
        if not isinstance(v,str):return v,[f'{here} must be text']
        if 'enum' in s and v not in s['enum']:
            hit=next((o for o in s['enum'] if _alike(o)==_alike(v)),None);return (hit,[]) if hit is not None else (v,[f'{here} is “{v[:40]}”, but must be one of: '+', '.join(s['enum'][:60])])
        return v,[]
    return v,[]
def parse(text,schema,last=False):
    """The JSON object in a text, checked. Returns the object and a list of problems."""
    text=re.sub(r'<think>.*?</think>','',text,flags=re.S);read_=json.JSONDecoder();i=text.find('{');best=None
    for _ in range(20):
        if i<0:break
        try:d,_n=read_.raw_decode(text,i)
        except (ValueError,RecursionError):d=None
        if isinstance(d,dict):
            out,bad=fit(d,schema,last=last)
            if not bad:return out,[]
            best=best or (out,bad);i=text.find('{',_n)
        else:i=text.find('{',i+1)
        if best:break
    return best or ({},['the answer is not complete, valid JSON'])
def count(ctx,u):
    with store.edit(ctx.pid,False) as p:
        c=p.setdefault('usage',dict(calls=0,read=0,wrote=0));c['calls']+=1;c['read']+=sum(u.get(k) or 0 for k in ('input_tokens','cache_read_input_tokens','cache_creation_input_tokens'));c['wrote']+=u.get('output_tokens') or 0
def ask(ctx,agent,system,prompt,schema,tools='',look=(),model=None,timeout=420):
    """One question, one validated JSON answer: (answer, seconds). `look` are pictures the model gets to see. An answer in the wrong shape is sent back once to be put right."""
    ctx.check();st=status()
    if not st['ready']:st=status(again=True)
    if st['writer']=='builtin':raise Blocked(f'{agent} needs Claude or a local model for this.',st['fix'].replace('press Check again','press Retry'))
    if not st['ready']:raise Blocked(f'{agent} cannot write now. '+st['why'],st['fix'].replace('press Check again','press Retry')+' Or choose the built-in storyteller in Settings.')
    w=st['writer'];who='Claude' if w=='claude' else 'the local model';search='WebSearch' in tools
    if search and w!='claude':raise Blocked('A local model cannot search the web.','Choose Claude in Settings for fact checks.')
    if look and not can_see():raise Blocked(f'The local model “{st["model"]}” cannot look at pictures.','Choose Claude or a local model with vision in Settings.')
    pics=[(Path(f).name,Path(f).read_bytes()) for f in look]
    for f in look:prompt=prompt.replace(str(f),Path(f).name)   # the model knows a picture by its name, never by a folder on this computer
    if pics:prompt='The pictures named here are attached to this message. To read one means to look at it.\n\n'+prompt
    t=time.time();say=prompt
    for last in(False,True):
        if w=='claude':
            k=key()
            try:text=claude_api.answer(ctx,k,system,say,schema,pics,search,model or st['model'],time.time()+timeout,lambda u:count(ctx,u))
            except claude_api.Refused:_seen.update(at=0,bad=keyof(k));raise
        else:text=local_ai.answer(ctx,system,say,schema,pics,st['model'],time.time()+timeout*4,lambda u:count(ctx,u))
        d,bad=parse(text,schema,last)
        if not bad:return d,round(time.time()-t,1)
        if text.strip():say=prompt+'\n\nYour last answer had the wrong form:\n'+'\n'.join('- '+b for b in bad[:20])+'\n\nThat answer was:\n'+text[:60000]+'\n\nReturn the complete corrected answer. Keep everything that was right.';search=False
    raise Blocked(f'{agent} did not get a usable answer from {who}: {bad[0][:160]}.','Press Retry.'+(' A larger local model makes this less likely.' if w=='local' else ''))
