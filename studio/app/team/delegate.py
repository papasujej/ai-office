"""The owner's delegation for one series, from their written launch brief. It lets the Executive Producer choose concepts and approve cuts of the films listed in
delegation.json, and of nothing else. Every such act is logged as delegated, never as the owner's. The owner ends it by setting "active" to false.
Without that file, as in this copy, nothing is delegated and every film waits for its owner."""
import datetime
from .core import *
FILE=LIVE/'data/delegation.json' if DATA==(ROOT/'data').resolve() else DATA/'delegation.json';WHO='Executive Producer (delegated)';now=threading.local()
OPS={'concept','redo','approve','scenes','voice','note','apply','discard','update','restore','approve_cut'}
def grant():
    try:g=read(FILE);return g if isinstance(g,dict) else {}
    except Exception:return {}
def running(g):
    """Is the owner's permission switched on and not over? An end date that cannot be read counts as over."""
    m=re.match(r'(\d{4})-(\d\d)-(\d\d) (\d\d):(\d\d) Asia/Manila',str(g.get('ends') or ''))
    try:end=datetime.datetime(*map(int,m.groups()),tzinfo=datetime.timezone(datetime.timedelta(hours=8)))
    except (AttributeError,ValueError):return False
    return g.get('active') is True and datetime.datetime.now(datetime.timezone.utc)<end
def covers(pid):g=grant();return running(g) and pid in (g.get('films') or [])
def acting():return getattr(now,'on',False)
def by():return 'delegate' if acting() else 'owner'
@contextlib.contextmanager
def act(op,pid=None):
    """One request in the name of the delegate. Starting a film needs a running series, everything else a film listed in it."""
    if op!='create' and op not in OPS:raise Bad('That request is not supported.')
    if not (running(grant()) if op=='create' else covers(pid)):raise Bad('This film is not part of a delegated series. The owner decides here.')
    now.on=True
    try:yield
    finally:now.on=False
def checked(text):
    t=' '.join(str(text or '').split())
    if len(t)<80:raise Bad("Write down what was checked in this exact cut before approving it on the owner's behalf.")
    return t[:3000]
