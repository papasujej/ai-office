"""Delivery Producer. Packages exactly the files that were approved, and says who approved them. Never publishes anything."""
import datetime,zipfile
from .core import *
from . import host,skill
AGENT='Delivery Producer'
SHELF=Path(os.environ.get('AI_OFFICE_FINISHED') or (REPO/'Finished videos' if DATA==(ROOT/'data').resolve() else DATA/'Finished videos'))
FILES=['clean.mp4','captioned.mp4','subtitles.srt','cover.jpg','scene.json','storyboard.json']
def token(cut,p):
    """Approval is tied to these exact bytes and this exact posting copy."""
    o=p['packaging']['options'][p['packaging']['pick']];return keyof([cut['n'],[[k,cut['files'][k]] for k in FILES],o['title'],o['cover_text'],p['packaging']['description'],p['packaging']['hashtags']])
def verify(p,cut):
    d=store.folder(p['id'])/'cuts'/str(cut['n']);bad=[k for k in FILES if not (d/k).exists() or digest(d/k)!=cut['files'][k]]
    if bad:raise Blocked('These reviewed files changed or are missing: '+', '.join(bad)+'.','Nothing was exported. Press Update cut to build a fresh one, then review it again.')
    return d
def wrote(p):
    """Who came up with the story, in one honest sentence."""
    w=p.get('writer') or {};b=p['brief'];by=w.get('by') or ('claude' if p.get('by')=='claude' else 'you');m=w.get('model')
    s={'builtin':'the built-in writer of AI Office, which builds stories from prepared parts without an AI model','claude':'Claude, an AI model by Anthropic'+(f' ({m})' if m else ''),'local':f'an AI model running on {host.HERE}'+(f' ({m})' if m else ''),'you':'the person who made this film'}.get(by,by)
    return f'- Story and scenes: written by {s}'+(', then changed by hand' if w.get('edited') or any(r.get('by')!='review' for r in p.get('revisions') or []) else '')+'.'+(' The spoken words are the script that was supplied, kept word for word.' if b.get('keep') and b.get('script') else '')
def approval(p,cut):
    a=p['approval']['final'];d=f'{datetime.datetime.fromtimestamp(a["at"]):%d %B %Y at %H:%M}'
    if a.get('by')!='auto':return f'- Cut {cut["n"]}, approved by a person on {d}.'
    return f'- Cut {cut["n"]}, approved automatically on {d}, after measured checks of the finished file (movement, speech, captions, sound level). '+('An AI model also looked at frames of every scene. ' if (cut.get('review') or {}).get('looked') else '')+'No person had watched this film when it was packed. Watch it before you use it.'
def credits(p,cut):
    v=p.get('voices') or {};r=p.get('research') or {};L=[f'# {p["title"]}','','## How it was made','',wrote(p),f'- Animation: original scenes and characters drawn by code with the {skill.NAME} skill (Three.js, MIT licence). No stock footage, no generated images, nobody else\'s characters.',f'- Voices: '+(', '.join(f'{k} spoken by the synthetic voice “{x["name"]}”' for k,x in v.items()) or 'none')+f'. Made on {host.HERE} with '+' and '.join([m for m,on in(('Qwen3-TTS 1.7B (Apache 2.0)',any(x['name'].startswith('nd_') for x in v.values())),('Kokoro-82M (Apache 2.0)',any(not x['name'].startswith('nd_') for x in v.values()))) if on])+'.','- Sound effects, ambience and music: synthesised for this film from code. Nothing is sampled, so there is nothing to clear.',f'- Caption typeface: a font installed with {"Windows" if host.WIN else "macOS"}, drawn into the picture.','- Voices are synthetic. Turn on the platform\'s AI or altered-content label if its rules ask for one.','','## Sources','']
    if r.get('claims'):
        for c in r['claims']:L.append(f'- {c["claim"]} **{c["verdict"]}**. {c["note"]}'+''.join(f'\n  - {s["title"]}: {s["url"]}' for s in c['sources']))
    else:L.append(r.get('note') or 'Original fiction. No factual claims.')
    ref=p['brief'].get('reference')
    if ref:L+=['','## Reference',f'- {ref.get("name") or ref.get("link")}: used for pace and mood notes only. Nothing was copied from it.']
    L+=['','## Technical',f'- {cut["facts"]["captioned"]["seconds"]:.1f} s, {cut["facts"]["captioned"]["width"]} × {cut["facts"]["captioned"]["height"]}, {cut["facts"]["captioned"]["fps"]:.0f} fps, H.264 with AAC stereo, {cut["loudness"]["lufs"]:.1f} LUFS.',f'- Skill file: {skill.version()}',f'- Engine build: {cut["engine"]}',approval(p,cut)];return '\n'.join(L)+'\n'
def posting(p):
    o=p['packaging']['options'][p['packaging']['pick']];return f'TITLE\n{o["title"]}\n\nDESCRIPTION\n{p["packaging"]["description"]}\n\nHASHTAGS\n{" ".join(p["packaging"]["hashtags"])}\n\nCOVER TEXT\n{o["cover_text"]}\n\nPost it yourself. This studio never publishes.\n'+('No person has watched this film yet. Watch it before you post it.\n' if p['approval']['final'].get('by')=='auto' else '')
def approved(p):
    a=(p.get('approval') or {}).get('final')
    if not a:raise Bad('Approve this cut first.')
    cut=next((c for c in p['cuts'] if c['n']==a['cut']),None)
    if not cut or token(cut,p)!=a['token']:raise Bad('The approval belongs to an earlier version. Watch the current cut and approve it.')
    return a,cut
def inputs(p):return [(p.get('approval') or {}).get('final')]
def run(p,ctx):
    a,cut=approved(p);ctx.note('Checking the approved files',.1,True);d=verify(p,cut);name=slug(p['title'],40);by='automatic mode' if a.get('by')=='auto' else 'a person';out=ctx.folder/'exports'/a['token'][:16];tmp=ctx.folder/'exports'/('.'+secrets.token_hex(5))
    for x in list((ctx.folder/'exports').glob('.*')):host.clear(x)   # left by an attempt that was cut short
    tmp.mkdir(parents=True)
    ctx.note('Packing',.4,True)
    for src,dst in(('captioned.mp4',f'{name} - captions.mp4'),('clean.mp4',f'{name} - clean.mp4'),('subtitles.srt',f'{name}.srt'),('cover.jpg','Cover.jpg'),('storyboard.json','Editable scenes.json'),('scene.json','Engine scene data.json')):host.copy(d/src,tmp/dst)
    atomic(tmp/'Posting copy.txt',posting(p));atomic(tmp/'Credits and sources.md',credits(p,cut))
    rows={f.name:digest(f) for f in sorted(tmp.iterdir())}
    for src,dst in(('captioned.mp4',f'{name} - captions.mp4'),('clean.mp4',f'{name} - clean.mp4')):
        if rows[dst]!=cut['files'][src]:raise Blocked('A file changed while it was being packed.','Press Retry.')
    atomic(tmp/'Manifest.json',dict(title=p['title'],project=p['id'],cut=cut['n'],approved=a['at'],approved_by=by,token=a['token'],files=rows,video=cut['facts']['captioned'],loudness=cut['loudness'],skill=dict(name=skill.NAME,version=skill.version(),engine=cut['engine'])))
    z=tmp/f'{name}.zip'
    with zipfile.ZipFile(z,'w',zipfile.ZIP_STORED) as f:
        for x in sorted(tmp.iterdir()):
            if x!=z:f.write(x,x.name)
    was=read(out/'Manifest.json').get('approved_by','a person') if (out/'Manifest.json').exists() else None
    if was==by:host.clear(tmp)   # the same approved bytes were already exported
    else:
        if out.exists():host.clear(out)   # the same film, now approved by somebody else: the papers have to say so
        host.replace(tmp,out)
    shelf=SHELF/name
    if shelf.exists() and (not (shelf/'Manifest.json').exists() or read(shelf/'Manifest.json').get('token')!=a['token']):shelf=SHELF/f'{name} - cut {cut["n"]} {a["token"][:6]}'
    if not shelf.exists():
        half=SHELF/f'.{a["token"][:12]}';host.clear(half);half.mkdir(parents=True)   # copied under another name first, so a folder in Finished videos is always complete
        for x in out.iterdir():host.copy(x,half/x.name)
        host.replace(half,shelf)
    elif was and was!=by:
        for x in out.iterdir():
            if x.suffix in('.md','.json','.txt','.zip'):n=shelf/f'.{x.name}.new';host.copy(x,n);host.replace(n,shelf/x.name)
    row=dict(cut=cut['n'],token=a['token'],at=time.time(),dir=out.name,folder=str(shelf),by=by,files=[dict(name=x.name,bytes=x.stat().st_size) for x in sorted(out.iterdir())]);rest=[e for e in p.get('exports') or [] if e['token']!=a['token']];return dict(exports=rest+[row]),f'Packed {len(row["files"])} files in {shelf.name}. Ready to post by hand.'
