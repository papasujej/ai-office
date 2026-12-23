"""Character & Continuity Artist. One reusable reference per character: proportions, palette, clothing, manner and voice type, plus a model sheet."""
from .core import *
from . import animator,brain,skill
from .room import *
AGENT='Character & Continuity Artist'
KINDS=['man','woman','boy','girl','elder','small','gruff']
HEX=re.compile('^#[0-9a-fA-F]{6}$')
# Which controls each kind of character really has. The editor and the writing model are only offered these.
SUPPORT=dict(human=['hair','hairColor','hat','hatColor','outfit','extra','eyes'],robot=['hat','hatColor'],animal=['ears','hat','hatColor','outfit','extra'],bug=[])
PARTS=dict(human='head = skin, body = main clothing, accent = second clothing colour and shoes, limb = sleeves',robot='head = face plate, body = shell, accent = hands, feet and antenna light, limb = joints',animal='head = fur, body = clothing, accent = second clothing colour, limb = arms and legs',bug='head = face, body = shell, accent = glow colour')
PLAIN=dict(human=dict(head='#fbf0dc',body='#3f9c96',accent='#ee8b3a',limb='#3a211c'),robot=dict(head='#f6e7c6',body='#3f9c96',accent='#ee8b3a',limb='#4a4a55'),animal=dict(head='#e8a35a',body='#4a5aa0',accent='#f3bf3d',limb='#c9803c'),bug=dict(head='#f3e2b8',body='#5a3a2c',accent='#d8ff6a',limb='#3a211c'))
SHELF=['#3f9c96','#d9583f','#4a5aa0','#e8a72e','#7a4f9c','#5f8f3e']
def taken():
    r={'narrator','fx','text','camera','end'}|set(sc.GAZE)
    for s in sc.SETS.values():r|=set(s['marks'])|set(s['props'])
    return r|set(sc.PROPS)
def ident(name,used):
    b=re.sub('[^a-z]','',name.lower())[:12] or 'kit';i=b;n=2
    while i in used:i=f'{b[:10]}{n}';n+=1
    used.add(i);return i
def look(species,raw,index=0):
    """Keep only controls this species supports, with safe values for anything missing."""
    d=dict(PLAIN[species]);d.update(body=SHELF[index%len(SHELF)] if index and species!='bug' else d['body'])
    for k in sc.COLOURS:
        if HEX.match(str(raw.get(k) or '')) and (k not in('hairColor','hatColor') or k in SUPPORT[species]):d[k]=raw[k].lower()
    for k in SUPPORT[species]:
        if k in sc.LOOKS and raw.get(k) in sc.LOOKS[k]:d[k]=raw[k]
    if species=='animal':d.setdefault('ears','cat');d.setdefault('outfit','none')
    if species=='human':d.setdefault('outfit','shirt')
    return d
def clean(rows):
    """Check a cast list from the model, the editor or the library."""
    if not isinstance(rows,list) or not 1<=len(rows)<=5:raise Bad('A film needs one to five characters.')
    used=taken();out=[]
    for n,c in enumerate(rows):
        if not isinstance(c,dict) or c.get('species') not in sc.SPECIES:raise Bad('Choose human, robot, animal or bug.')
        name=' '.join(re.sub('[^A-Za-z ]','',str(c.get('name') or '')).split())[:16]
        if not name:raise Bad('Every character needs a name.')
        i=c.get('id');i=i if isinstance(i,str) and re.fullmatch('[a-z]{1,12}[0-9]{0,2}',i) and i not in used else ident(name,used);used.add(i)
        try:size=round(min(1.4,max(.6,float(c.get('size') or 1))),2)
        except (TypeError,ValueError):raise Bad('Size must be a number.')
        out.append(dict(id=i,name=name,species=c['species'],size=size,role=str(c.get('role') or '')[:120],nature=str(c.get('nature') or '')[:160],voice=c.get('voice') if c.get('voice') in KINDS else ('small' if c['species'] in('robot','bug') else 'man'),look=look(c['species'],c.get('look') or {},n),**({'from':c['from']} if re.fullmatch('[0-9a-f]{12}',str(c.get('from') or '')) else {})))
    return out
def inputs(p):return [p['idea']['characters'],p['brief'].get('cast')]
def run(p,ctx):
    """Reused characters keep their saved reference exactly. New ones are designed once and then stay fixed."""
    from . import storyteller
    kept={c['name'].lower():c for c in p['brief'].get('cast') or []};new=[c for c in p['idea']['characters'] if c['name'].lower() not in kept];made={}
    if new and brain.on(p):
        ctx.note('Designing the characters',.3,True)
        shape=O('name head body accent limb size voice',name=S(),head=S('#rrggbb'),body=S('#rrggbb'),accent=S('#rrggbb'),limb=S('#rrggbb'),hairColor=S('#rrggbb'),hatColor=S('#rrggbb'),hair=E(sc.LOOKS['hair']),hat=E(sc.LOOKS['hat']),outfit=E(sc.LOOKS['outfit']),extra=E(sc.LOOKS['extra']),ears=E(sc.LOOKS['ears']),eyes=E(sc.LOOKS['eyes']),size=NUM('0.75 to 1.25, 1 is normal for the species'),voice=E(KINDS,'the voice type that suits them'))
        d,_=brain.ask(ctx,AGENT,HOUSE+'\nYou are the Character Artist. Design flat, bold cartoon characters that read at thumbnail size: one strong body colour, one contrasting accent, saturated but not neon. Different characters need clearly different silhouettes and colours.',
         'Design these characters:\n'+'\n'.join(f'- {c["name"]}: {c["species"]}, {c["role"]}. {c["nature"]}. {c["looks"]}. ({PARTS[c["species"]]}. Options: {", ".join(SUPPORT[c["species"]]) or "colours only"})' for c in new)+f'\nThey live in: '+', '.join(f'{x["set"]} at {x["light"]}' for x in p['idea']['settings'])+'. Keep them easy to see against that.',O('*',cast=L(shape,len(new),len(new))))
        made={x['name'].lower():x for x in d['cast']}
    rows=[]
    for c in p['idea']['characters']:
        k=kept.get(c['name'].lower())
        if k:rows.append(k);continue
        m=made.get(c['name'].lower()) or storyteller.design(p,c);rows.append(dict(name=c['name'],species=c['species'],role=c['role'],nature=c['nature'],size=m.get('size',1),voice=m.get('voice'),look=m))
    rows=clean(rows);sheets(ctx,rows);return dict(cast=rows),f'{", ".join(c["name"] for c in rows)}: reference sheet{"s" if len(rows)>1 else ""} drawn.'
def sheet_name(c):return f'{c["id"]}-{keyof([skill.stamp(),c["species"],c["size"],c["look"],c["name"]])[:12]}.jpg'
def sheets(ctx,rows,folder=None):
    d=(folder or ctx.folder)/'cast';d.mkdir(parents=True,exist_ok=True);todo=[c for c in rows if not (d/sheet_name(c)).exists()]
    if todo:ctx.note('Drawing character sheets',.7,True);animator.sheet(ctx,[(c['name'],dict(c['look'],species=c['species'],size=c['size']),d/sheet_name(c)) for c in todo])
# ---- the reusable library ----
def shelf():
    rows=[]
    for f in sorted(CAST.glob('*/character.json'),key=lambda f:-f.stat().st_mtime):
        try:rows.append(read(f))
        except Exception:continue
    return rows
def keep(p,who):
    """Save a character for future films, with its sheet."""
    import shutil
    c=next((c for c in p['cast'] if c['id']==who),None)
    if not c:raise Bad('Unknown character.')
    k=keyof([c['name'],c['species']])[:12];d=CAST/k;d.mkdir(parents=True,exist_ok=True);s=store.folder(p['id'])/'cast'/sheet_name(c)
    if s.exists():shutil.copyfile(s,d/'sheet.jpg')
    v=(p.get('voices') or {}).get(who);atomic(d/'character.json',dict(c,key=k,saved=time.time(),film=p['title'],chosen={x:v[x] for x in('name','speed','pitch','fx')} if v else None));return k
