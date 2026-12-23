"""Creative reasoning through Claude, on the user's own Anthropic API key, which stays in the macOS Keychain. No subscription login is used. Off or offline: the app asks for manual input."""
import os,shutil,time
from .core import *
BIN=os.environ.get('AI_OFFICE_CLAUDE') or shutil.which('claude') or str(Path.home()/'.local/bin/claude')
MODELS=['sonnet','opus','haiku']
_seen={'at':0,'row':None}
def settings():
    s=dict(claude=True,model='sonnet',look=True)
    f=DATA/'settings.json'
    if f.exists():s.update({k:v for k,v in read(f).items() if k in s})
    return s
def configure(**kw):
    s=settings()
    for k,v in kw.items():
        if k not in s or type(v) is not type(s[k]) or (k=='model' and v not in MODELS):raise Bad('Unknown setting.')
        s[k]=v
    atomic(DATA/'settings.json',s);_seen['at']=0;return s
def key():
    """The key saved by \"Add Claude key.command\". It is handed to Claude Code only and is never shown, logged or stored in a file."""
    r=subprocess.run(['/usr/bin/security','find-generic-password','-s','AI Office','-a','anthropic','-w'],capture_output=True,text=True);return r.stdout.strip() if not r.returncode else ''
def env():
    e={k:v for k,v in os.environ.items() if not k.startswith(('ANTHROPIC_','CLAUDE'))}  # nothing left over from another tool or session
    e['PATH']=f"{Path.home()}/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin";k=key()
    if k:e['ANTHROPIC_API_KEY']=k
    return e
def status(fresh=False):
    """Whether Claude can be asked. The key itself is never returned."""
    if not fresh and _seen['row'] and time.time()-_seen['at']<120:return _seen['row']
    s=settings()
    if not s['claude']:row=dict(ready=False,why='Claude is turned off in Settings.',fix='Turn Claude on in Settings, or write by hand.')
    elif not Path(BIN).exists():row=dict(ready=False,why='Claude Code is not installed.',fix='Install Claude Code (claude.com/claude-code), or write by hand.')
    elif not key():row=dict(ready=False,why='No Claude API key is saved yet.',fix='Double-click “Add Claude key” in the AI Office folder, then press Check again. Or write by hand.')
    else:row=dict(ready=True,why='Uses your own Anthropic API key. Each request is billed to your Anthropic account.',fix='')
    row['model']=s['model'];_seen.update(at=time.time(),row=row);return row
def ready():return status()['ready']
def ask(ctx,agent,system,prompt,schema,tools='',look=(),model=None,timeout=420):
    """One question, one validated JSON answer. Runs in an empty folder with tools off unless a role needs web search or to look at frames."""
    st=status()
    if not st['ready']:raise Blocked(f'{agent} needs Claude. '+st['why'],st['fix'])
    room=DATA/'brain';room.mkdir(parents=True,exist_ok=True)
    args=[BIN,'-p','--model',model or st['model'],'--output-format','json','--json-schema',json.dumps(schema),'--no-session-persistence','--safe-mode','--strict-mcp-config','--system-prompt',system,'--tools',tools]
    if tools:args+=['--allowedTools',tools]
    for f in look:args+=['--add-dir',str(Path(f).parent)]
    t=time.time();code,out,err=ctx.process(args,stdin=prompt,env=env(),cwd=room,timeout=timeout)
    try:d=json.loads(out)
    except Exception:d={}
    if isinstance(d,list):d=next((x for x in d if x.get('type')=='result'),{})
    text=str(d.get('result') or err or out)[:300]
    u=d.get('usage') or {}
    with store.edit(ctx.pid,False) as p:
        c=p.setdefault('usage',dict(calls=0,read=0,wrote=0));c['calls']+=1;c['read']+=sum(u.get(k,0) or 0 for k in ('input_tokens','cache_read_input_tokens','cache_creation_input_tokens'));c['wrote']+=u.get('output_tokens',0) or 0
    if code or d.get('is_error') or not isinstance(d.get('structured_output'),dict):
        low=text.lower()
        if 'limit' in low and ('usage' in low or 'reached' in low or 'hit' in low):raise Blocked('Your Anthropic account has reached a limit. '+text,'Check your limits and credit at platform.claude.com, then press Retry. Finished work is kept.')
        if 'api key' in low or 'login' in low or 'auth' in low or '401' in low:
            _seen['at']=0;raise Blocked('Anthropic did not accept the saved API key.','Double-click “Add Claude key” in the AI Office folder and paste a working key. Then press Retry.')
        raise Blocked(f'{agent} did not get a usable answer from Claude. '+text,'Check your connection, then press Retry.')
    return d['structured_output'],round(time.time()-t,1)
