"""Delivery Producer. Packages exactly the files that the owner approved. Never publishes anything."""
import datetime,zipfile
from .core import *
from . import host,skill
AGENT='Delivery Producer'
FILES=['clean.mp4','captioned.mp4','subtitles.srt','cover.jpg','scene.json','storyboard.json']
def token(cut,p):
    """Approval is tied to these exact bytes and this exact posting copy."""
    c=p['concept'];return keyof([cut['n'],[[k,cut['files'][k]] for k in FILES],c['title'],c['cover_text'],c['description'],c['hashtags']])
def verify(p,cut):
    d=store.folder(p['id'])/'cuts'/str(cut['n']);bad=[k for k in FILES if not (d/k).exists() or digest(d/k)!=cut['files'][k]]
    if bad:raise Blocked('These reviewed files changed or are missing: '+', '.join(bad)+'.','Nothing was exported. Press Update cut to build a fresh one, then review it again.')
    return d
def wrote(p):
    """Who came up with the story, in one honest sentence."""
    w=p.get('writer') or {};m=w.get('model');s={'builtin':'the built-in story library of this studio, without an AI model','claude':'Claude, an AI model, through the login of the person who made this film','local':f'an AI model running on {host.HERE}'+(f' ({m})' if m else ''),'you':'the person who made this film','supplied':'the person who made this film, with scenes planned by Claude, an AI model'}[w.get('by') or 'you']
    return f'- Story and scenes: written by {s}'+(', then changed by hand' if w.get('edited') or p.get('revisions') else '')+'.'
WORDS=dict(test='approved as a test, not by the owner,',delegate='approved by the Executive Producer under the owner\'s written delegation for this series, not watched by the owner,',owner='approved by the owner')
def signed(p):return 'test' if p.get('test') else p['approval']['final'].get('by') or 'owner'
def approval(p,cut):
    a=p['approval']['final'];return f'- Cut {cut["n"]}, {WORDS[signed(p)]} on {datetime.datetime.fromtimestamp(a["at"]):%d %B %Y at %H:%M}.'
def credits(p,cut):
    from . import voice
    v=p.get('voices') or {};c=p['concept'];L=[f'# {p["title"]}','','## How it was made','',wrote(p),f'- Animation: original scenes and characters drawn by code with the {skill.ENGINE_NAME} (Three.js, MIT licence). No stock footage and no generated images.','- Voices: '+', '.join(f'{k} spoken by the synthetic voice “{voice.label(x)}”' for k,x in v.items())+'. Source of the recordings: '+' and '.join(cut.get('voice_credits') or voice.credits(p,store.folder(p['id'])))+'.','- Sound: mixed here from the recordings credited below, with effects and music that were made by code.']
    if any(s.get('directed') for s in p['board']['scenes']) and (p.get('plan') or {}).get('name'):L.insert(4,f'- Direction: camera, acting and pauses planned by {p["plan"]["name"]}, an AI model.')
    if cut.get('stand_ins'):L.append(f'- Sounds made by code, without a recording: {", ".join(cut["stand_ins"])}.')
    if cut.get('credits'):L+=['','## Sound credits',*(f'- {x}' for x in cut['credits'])]
    L+=['','## Facts','']
    L+=[f'- {x["claim"]} **{x["verdict"]}**. {x.get("note","")}'+(' Sources: '+', '.join(x['sources']) if x.get('sources') else '') for x in c.get('claims') or []] or ['Original fiction. No factual claims.']
    f=cut['facts']['captioned'];L+=['','## Technical',f'- {f["seconds"]:.1f} s, {f["width"]} × {f["height"]}, {f["fps"]:.0f} fps, H.264 with AAC stereo, {cut["loudness"]["lufs"]:.1f} LUFS.',f'- Engine rules: {skill.version()}',f'- Engine build: {cut["engine"]}',approval(p,cut)];return '\n'.join(L)+'\n'
def posting(p):
    if p['concept'].get('reel'):
        from . import reels
        return reels.posting(p)
    c=p['concept'];return f'TITLE\n{c["title"]}\n\nDESCRIPTION\n{c["description"]}\n\nHASHTAGS\n{" ".join(c["hashtags"])}\n\nCOVER TEXT\n{c["cover_text"]}\n\nPost it yourself. This studio never publishes.\n'
def approved(p):
    a=(p.get('approval') or {}).get('final')
    if not a:raise Bad('Approve this cut first.')
    cut=next((c for c in p['cuts'] if c['n']==a['cut']),None)
    if not cut or token(cut,p)!=a['token']:raise Bad('The approval belongs to an earlier version. Watch the current cut and approve it.')
    return a,cut
def inputs(p):return [(p.get('approval') or {}).get('final')]
def run(p,ctx):
    a,cut=approved(p);ctx.note('Checking the approved files',.1,True);d=verify(p,cut);name=slug(p['title'],40);by={'owner':'the owner'}.get(signed(p),signed(p));out=ctx.folder/'exports'/a['token'][:16];tmp=ctx.folder/'exports'/('.'+secrets.token_hex(5))
    for x in list((ctx.folder/'exports').glob('.*')):host.clear(x)   # left by an attempt that was cut short
    tmp.mkdir(parents=True)
    ctx.note('Packing',.4,True)
    for src,dst in(('captioned.mp4',f'{name} - captions.mp4'),('clean.mp4',f'{name} - clean.mp4'),('subtitles.srt',f'{name}.srt'),('cover.jpg','Cover.jpg'),('storyboard.json','Editable project.json'),('scene.json','Engine scene data.json')):host.copy(d/src,tmp/dst)
    atomic(tmp/'Posting copy.txt',posting(p));atomic(tmp/'Credits and sources.md',credits(p,cut))
    rows={f.name:digest(f) for f in sorted(tmp.iterdir())}
    for src,dst in(('captioned.mp4',f'{name} - captions.mp4'),('clean.mp4',f'{name} - clean.mp4')):
        if rows[dst]!=cut['files'][src]:raise Blocked('A file changed while it was being packed.','Press Retry.')
    atomic(tmp/'Manifest.json',dict(title=p['title'],project=p['id'],cut=cut['n'],approved=a['at'],approved_by=by,token=a['token'],files=rows,video=cut['facts']['captioned'],loudness=cut['loudness'],engine=dict(name=skill.ENGINE_NAME,rules=skill.version(),build=cut['engine'])))
    z=tmp/f'{name}.zip'
    with zipfile.ZipFile(z,'w',zipfile.ZIP_STORED) as f:
        for x in sorted(tmp.iterdir()):
            if x!=z:f.write(x,x.name)
    if (out/'Manifest.json').exists():host.clear(tmp)   # the same approved bytes were already exported
    else:
        if out.exists():host.clear(out)
        host.replace(tmp,out)
    shelf=SHELF/name
    if shelf.exists() and (not (shelf/'Manifest.json').exists() or read(shelf/'Manifest.json').get('token')!=a['token']):shelf=SHELF/f'{name} - cut {cut["n"]} {a["token"][:6]}'
    if not shelf.exists():
        half=SHELF/f'.{a["token"][:12]}';host.clear(half);half.mkdir(parents=True)   # copied under another name first, so a folder in Finished videos is always complete
        for x in out.iterdir():host.copy(x,half/x.name)
        host.replace(half,shelf)
    row=dict(cut=cut['n'],token=a['token'],at=time.time(),dir=out.name,folder=str(shelf),by=by,files=[dict(name=x.name,bytes=x.stat().st_size) for x in sorted(out.iterdir())]);rest=[e for e in p.get('exports') or [] if e['token']!=a['token']];return dict(exports=rest+[row]),f'Packed {len(row["files"])} files in {shelf.name}. Ready to post by hand.'
