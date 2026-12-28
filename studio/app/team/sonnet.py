"""Animation Director. Claude Sonnet 5.6 reads the recorded scene and decides camera, blocking, expressions, gestures, pauses and transitions, timed to the voice.
The answer is a shot plan. One shot is one scene of the storyboard, so the plan is applied to the film's own scenes: the same data makes the preview, the film and the export, and none of them asks a model again."""
import copy
from .core import *
from . import board as bd,cloud,scene
try:from . import claude
except ImportError:claude=None   # the copy for other people has no Claude login
from .brain import S_,E,L,O
AGENT='Animation Director';MODEL='claude-sonnet-5-6';NAME='Claude Sonnet 5.6';EFFORT='medium';TRIES=3;MOST=32000   # tokens in one answer
CUTS=2;STILL=3.4   # plain cuts allowed in a film, and seconds without any new cue in a scene
TAIL=1.2   # seconds that pauses may add to a film, besides a tenth of its length

RULES='''You are the animation director of a 3D cartoon Short, 1080 x 1920. The narration is already recorded. You get every scene with the exact second of every word, and you direct what the audience sees: camera, framing, blocking, expressions, gestures, silences, transitions and continuity. You never change, add or drop a word, and the recordings stay as they are.

What good direction is here
- Find the emotional turn of the story first. Everything before it builds a feeling, and everything after it lives with the consequence. Quiet moments must be quiet and big moments big. A film in which every second shouts has no big moment.
- Every shot has one purpose: one thing the audience learns or feels. Show what the words say while they are said. A thing that the words name is in the scene, large enough to recognise on a phone, and in the picture on that word.
- Act the thought, not the word. A person takes something in, then reacts, then decides: eyes first, then the face, then the body. Put a beat of 0.2 to 0.5 seconds between them. Faces change slowly in quiet moments: a "face" act with "for" 0.6 to 1.5 blends over that many seconds, and a "look" act with "for" turns the eyes slowly.
- If the story names a thing and the list has that very thing, use it in place of a stand-in, and give the same thing the same kind, size and words in every scene.
- Subtext beats mugging. Someone who hides pain smiles while the eyes are sad. Someone who found out a lie goes still. Quiet resolve is calm, stern or determined with a still body, never furious. Keep yell, panic, crying, furious, gasp and hands on the head for the one or two moments that earn them.
- Use the silences. When a character realises that someone lied: hold the camera still, let the smile fade during the pause, then push in as they look up. The pause after a line belongs to that line, and its acts and camera cues can lie inside it.
- Pick faces by what they look like in the list, not by their names. A face stays exactly as you set it until you change it. A serious or hurt person who keeps still is sad, neutral, think or stern.
- To look up, a person must first look down: "look":"down" on the stage, then a "look" act to the other person with "for" 0.5 or more, seen in a face picture.
- One gesture at a time. Give it room to finish, about 0.7 seconds, before the next. In a held close picture a face change or a look is enough.
- The listener acts too. When one person speaks or does something, decide what the other person's face does, a beat later.

Camera
- The camera moves for a reason. "hold" stands still, for tension and for reading a face. "creep" is a slow straight push, for a realisation. push, pull, left, right, rise and orbit are livelier flights for energy, scale and changes of place. handheld and crash_in are for shock, once in a film.
- Wide shows who is where, mid and full show what bodies do, face shows a thought, macro shows a thing. Choose by what the words need. Never the same size twice in a row with the same subject.
- "on" lists only what must be in the picture. For a thing in a hand use the thing alone (macro) or the person (mid). Two people in one picture: use front, high or low with full or wide, and keep them on marks side by side. The picture is tall and narrow, so people more than 1.6 metres apart only fit in a wide picture. "over_left" and "over_right" put a shoulder in front and easily hide a face.
- A key starts a quick move of "move" seconds from the last picture to the new one. 0.45 is lively, 1.0 to 2.0 is gentle. Let important pictures stand: at least 0.8 seconds after the move has ended.
- A viewer scrolls on after about three seconds in which nothing new happens. In every stretch of 3 seconds there is a new picture, a new action or a clear change of face. A hold is not empty: something happens inside it.
- The first picture and the last picture of the film are mid size or closer: a face that is small on a phone moves nobody. A thing on a table never stands between the lens and a handover.
- One handover is one act: "give" by the owner of the thing. The other person receives it by themselves and holds it from then on. "take" is only for fetching a thing that nobody offers.
- "put" bends the whole body over the table: show the person and the table together in that picture, or let the thing stay in the hand.
- "reach" toward somebody who is more than a step away throws the whole body sideways out of a close picture. To offer a thing, keep it in the hand and let the look and the face do the asking, or step closer first.
- A picture that is held for longer than a second and a half creeps in very slowly (drift "creep") unless full stillness is the point, and somebody in it breathes, blinks or changes their face.
- The first second shows the conflict or the strange thing, large and clear. The last picture gives the feeling that stays, and answers the question of the film.
- The very first frame must work as a still, on a phone, without sound: the strange thing already happening, the subject whole enough to recognise, with its face if it has one, and beside it the one detail that does not fit. Never a close-up that crops away what makes it strange, and never the moment before it happens.
- Give the viewer something to spot: when the words point at a detail ("watch his feet"), that detail moves in the picture on that word.
- Every sentence has a visible action of its own. A sentence that only explains is shown as a thing that happens: the cause, the gap, the part that fits.
- When a drawing becomes the real thing, or a place returns changed, use the same size, angle and position, so that the viewer sees only the difference.
- Movement has a reason: no zoom and no cut only to look busy. A still thing may be held for a moment when its emptiness is the point.
- The film ends as its last action lands: the foot comes down, the door closes. The last picture repeats the first one with the one thing that changed. Nothing follows it.
- Captions stand at about two thirds of the height. Keep faces, feet and the thing that matters above them, and clear of the right edge low in the picture, where the buttons of the app are.

Continuity
- A person stays on the same side of the picture through a scene and across scenes in the same place, unless the story moves them. The same place keeps the same furniture, things and light until the story changes them. What somebody holds at the end of a shot is still there at the start of the next one in the same place and moment.
- A face at the start of a shot continues the feeling at the end of the shot before it.
- Change the place only when the story does. If two scenes in a row are the same moment, direct them in the same place.

Transitions, "in" of a shot: how we come from the shot before into this one
- push moves on in the same moment, wipe goes to a new place or time, dissolve lets time pass or keeps a feeling, whip is a jolt, cut is a hard blow on the first word. iris closes a chapter. At most two cuts and one whip in the whole film. For the first shot use "none".
- "for" is its length: 0.3 to 0.5 normally, 0.6 to 0.9 for a dissolve.

How to write a shot
- "stage": everybody in the shot at its start, each on a different mark. "face" is the face at the start, "pose" the pose at the start ("stand" normally), "look" is who or what they look at first, or "".
- "props": everything you add to the place, complete, with things the scene has now that should stay. "at" is a mark, another thing to stand on, or a hand such as "mia.R". "off" [x,y,z] in metres shifts it. A thing in a hand has size 0.3 to 0.7 of its normal size unless it is small by nature. Nothing can lie on a thing that is in a hand: two cups go one in each hand, never on a carried tray. Several small things on a table need different "off" values. "flat" lays a paper down.
- "lines": every line of the scene with its id, in order. "pause" is the silence after it in seconds, 0 to 2.5.
- "when" is either one word exactly as it stands in that line, or "+" and the seconds from the start of that line, such as "+1.35". Seconds may lie inside the pause after the line. Cues in one line are in order of time.
- "acts": 1 to 5 for a line. "who" is a person, a thing or a part of the place, "to" a person, thing, mark, "camera", "front", "down", "up", "left", "right" or "away". "item" is the thing for put, give and throw. "face" may go with any act; the act "face" only changes the face. "for" is seconds, 0 for the usual length. An act needs no words of its own: the narrator speaks and mouths stay closed, unless somebody in the scene says the line.
- "camera": 1 to 3 keys for a line. The first key of a shot is its opening picture.
- "burst": drawn effects. Usually none, and never in a quiet moment.
- "purpose" is one plain sentence for the owner: what this shot makes the audience feel and how. "continuity" is one plain sentence: what carries over from the shot before.
- "approach" is two or three plain sentences about the whole film: the turn, and how picture and silence build to it.

Use only names from the lists. Answer with the plan only.'''

# What each face really looks like, read from pictures of all of them. The names alone mislead: “teary” streams tears and “relief” closes the eyes.
LOOKS=dict(neutral='open eyes, straight small mouth: composed, gives nothing away',grin='wide open-mouthed happy grin',beam='laughing with closed eyes',smile='small dark friendly eyes, warm smile',smugsmile='content smile with closed eyes',smirk='half-closed eyes, crooked smile, pleased with itself',sly='one eye narrowed, crooked smile, scheming',bored='flat closed eyes, tired of it',sleepy='nearly asleep',stern='lowered brows, frown: anger held in',angry='lowered brows, glaring, tight mouth',shock='wide eyes, small round open mouth',nervous='wide eyes, unsure mouth, sweat: caught out',think='one brow up, small doubtful mouth: something does not add up',laugh='roaring with laughter',wink='winks with a big laugh',calm='open eyes, faint gentle smile',sad='open eyes, raised inner brows, downturned mouth, no tears: quiet hurt, the face for a silent realisation',cry='sobbing with streams of tears',worried='raised inner brows, small frown, a drop of sweat',scared='wide eyes, chattering teeth, sweat',gasp='wide eyes, mouth wide open',determined='lowered brows, straight closed mouth: firm resolve, looks angry',furious='glaring, bared teeth',confused='one eye narrowed, crooked mouth, comic',asleep='asleep',relief='closed eyes, gentle smile, a drop of sweat',disgust='narrowed eyes, sour mouth',awe='wide eyes, small smile, rosy cheeks',panic='wide eyes, shouting mouth, sweat',pain='eyes squeezed shut, clenched teeth',cold='shivering, blue nose and cheeks',exhausted='heavy eyes, panting, sweat',hopeful='shining eyes, small smile',teary='shining eyes with tears running down: open crying, once in a film at most',yell='shouting in anger',strain='effort, eyes squeezed shut',stunned='one eye wide, one small, mouth open: comic, silly')
def _pairs(v):
    N=dict(type='number');none=lambda x:E(['',*x])
    act=O('',who=S_,do=S_,when=S_,to=S_,item=S_,face=none(v['faces']),**{'for':N})
    cam=O('',on=L(S_,1,3),size=E(v['camera']['sizes']),drift=E(v['camera']['drifts']),when=S_,move=N,**{'from':E(v['camera']['angles'])})
    line=O('',id=S_,pause=N,acts=L(act,1,5),camera=L(cam,1,3),burst=L(O('',do=E(v['bursts']),at=S_,when=S_),0,1),sound=S_)
    prop=O('',id=S_,type=S_,at=S_,off=L(N,3,3),size=N,flat=dict(type='boolean'),text=S_)
    return O('',id=S_,purpose=S_,continuity=S_,set=E(v['sets']),light=E(v['lights']),**{'in':O('',kind=E(['none',*bd.MIX]),**{'for':N})},stage=L(O('',who=S_,at=S_,pose=S_,face=E(v['faces']),look=S_),0,bd.MOST['stage']),props=L(prop,0,10),lines=L(line,1,bd.MOST['lines']))
def shape(v,n=0):return O('',approach=S_,shots=L(_pairs(v),1,n or bd.MOST['scenes']))
def plain(x):
    """The part of a schema that the service enforces. The rest is checked here."""
    if isinstance(x,dict):return {k:plain(y) for k,y in x.items() if k not in('minItems','maxItems','minimum','maximum','pattern')}
    return [plain(y) for y in x] if isinstance(x,list) else x

# ---------------------------------------------------------------- asking
def login(fresh=False):return claude.status(fresh) if claude else dict(ready=False,why='',fix='')
def route():
    """Which door is open: the official API when its key is on this computer, else the owner's signed-in Claude login. Always the same model."""
    if cloud.key('anthropic'):return 'api'
    return 'login' if login()['ready'] else None
DOOR=dict(api='the Anthropic API',login='your signed-in Claude login')
def status():
    """For the page. It asks nothing over the internet."""
    r=route();x=dict(ready=bool(r),model=NAME,route=DOOR.get(r,''),api=r=='api',**cloud.setup('anthropic'))
    return dict(x,why='' if r else 'Sonnet needs a key for the Anthropic API'+(' or a signed-in Claude login.' if claude else '. You can direct every scene by hand without it.'))
def access():
    """Does this key really have the model? One free request."""
    if route()=='api':d=cloud.call('anthropic',f'/v1/models/{MODEL}',timeout=30);return dict(status(),checked=d.get('id')==MODEL)
    x=login(True)
    if not x['ready']:raise Blocked('Sonnet cannot be reached. '+(x['why'] or status()['why']),(x['fix']+' Or a' if claude else 'A')+f'dd a key for the Anthropic API: make one at {cloud.setup("anthropic")["where"]}. {cloud.steps("anthropic")}')
    return dict(status(),checked=False,why='The login is ready. It shows which model answered only after the first answer.')
def other(names):raise Blocked(f'{NAME} was asked, but {", ".join(names) or "an unnamed model"} answered. The answer was thrown away.','Nothing was changed. Press Retry later.')
def api(ctx,system,prompt,schema,told):
    """The official Messages API, read as it is written, so a long answer can be stopped."""
    body=dict(model=MODEL,max_tokens=MOST,stream=True,system=system,messages=[dict(role='user',content=prompt)],output_config=dict(effort=EFFORT,format=dict(type='json_schema',schema=plain(schema))))
    parts={};stop=None;use={};seen=0
    with cloud.call('anthropic','/v1/messages',body,timeout=240,open_=True) as f:
        for raw in f:
            ctx.check()
            if not raw.startswith(b'data:'):continue
            try:d=json.loads(raw[5:])
            except ValueError:continue
            t=d.get('type')
            if t=='message_start':
                m=d.get('message') or {};use.update(m.get('usage') or {})
                if m.get('model')!=MODEL:other([str(m.get('model') or '')])
            elif t=='content_block_start' and (d.get('content_block') or {}).get('type')=='text':parts[d['index']]=''
            elif t=='content_block_delta' and (d.get('delta') or {}).get('type')=='text_delta' and d.get('index') in parts:
                parts[d['index']]+=d['delta']['text'];seen+=len(d['delta']['text'])
            elif t=='message_delta':stop=(d.get('delta') or {}).get('stop_reason') or stop;use.update(d.get('usage') or {})
            elif t=='error':raise Blocked('The Anthropic API stopped in the middle of the answer. '+cloud.clean('anthropic',(d.get('error') or {}).get('message')),'Press Retry.')
    told['in']=told.get('in',0)+sum(use.get(k) or 0 for k in('input_tokens','cache_read_input_tokens','cache_creation_input_tokens'));told['out']=told.get('out',0)+(use.get('output_tokens') or 0)
    if stop=='refusal':raise Blocked(f'{NAME} declined to direct this story.','No other model was used. Change the wording of the story, or direct the scenes by hand.')
    if stop=='max_tokens':raise Blocked('The shot plan was too long for one answer.','Direct fewer scenes at a time: revise one shot, or split the film.')
    if stop!='end_turn' or not parts:return None   # the answer did not fit the form, so it is asked again
    try:return json.loads(parts[max(parts)])
    except ValueError:return None
def ask(ctx,system,prompt,schema,told):
    r=told.setdefault('route',route())
    if not r:raise Blocked('Sonnet cannot be reached. '+status()['why'],('Sign in: open Terminal and run: claude auth login. Or a' if claude else 'A')+f'dd a key for the Anthropic API: make one at {cloud.setup("anthropic")["where"]}. {cloud.steps("anthropic")}')
    if r=='api':
        d=api(ctx,system,prompt,schema,told)
        d=d if d is not None else api(ctx,system,prompt,schema,told)
        if d is None:raise Blocked(f'{NAME} answered twice in a form that cannot be read.','Nothing was changed. Press Retry later.')   # each answer may cost money
        return d
    seen={};d=claude.ask(ctx,MODEL,EFFORT,system,prompt,schema,told=seen);m=seen.get('models') or {}
    if not any(k.split('[')[0]==MODEL for k in m):other(list(m))
    q=next(x for k,x in m.items() if k.split('[')[0]==MODEL)
    told['in']=told.get('in',0)+sum(q.get(k) or 0 for k in('inputTokens','cacheReadInputTokens','cacheCreationInputTokens'));told['out']=told.get('out',0)+(q.get('outputTokens') or 0);return d

# ---------------------------------------------------------------- what the director is told
def now(s,rows):
    """One scene as it is: its pictures, and its words with their seconds from the start of their line."""
    out=[f'Scene {s["id"]}, place {s["set"]}, light {s["light"]}, comes in with {(s.get("in") or {}).get("kind","none")}.','People: '+('; '.join(f'{w} on {q.get("at")}, {q.get("pose") or "stand"}, {q.get("face") or "neutral"}' for w,q in s['stage'].items()) or 'nobody')+'.']
    things=[*s['props'],*(q for l in s['lines'] for q in l['props'])]
    if things:out.append('Things: '+json.dumps(things,ensure_ascii=False))
    for l,r in zip(s['lines'],rows):
        out.append(f'Line {l["id"]}, {l["who"]}, spoken {l["mood"]}, {r["seconds"]:.2f} s, then {scene.pause(l):.2f} s of silence: '+' '.join(f'{w["text"]}[{w["start"]-r["start"]:.2f}]' for w in r['words']))
        out.append('  now: '+json.dumps(dict(acts=l['acts'],camera=l['camera']),ensure_ascii=False,separators=(',',':')))
    return '\n'.join(out)
def brief(p,tl,v):
    c=p.get('concept') or {};b=p['board'];used=list(dict.fromkeys(s['set'] for s in b['scenes']))
    spots=lambda k:', '.join(f'{m} ({q["at"][0]:g}, {q["at"][2]:g}'+(f', {q["at"][1]:g} high' if q['at'][1]>.05 else '')+')' for m,q in v['sets'][k]['marks'].items() if not m.startswith('crowd') and isinstance(q,dict) and q.get('at'))
    return [f'Title: {c.get("title") or p.get("title")}\nStory: {c.get("premise") or ""}\nThe film runs {tl["duration"]:.1f} seconds.','People: '+'; '.join(f'{x["id"]} = {x["name"]}, {x.get("role") or ""}' for x in b['cast'])]+bd.listing(v)[:4]+['What the faces look like:\n'+'\n'.join(f'- {k}: {LOOKS.get(k,k)}' for k in v['faces']),'Marks of the places in this film, in metres: x to the right, z towards the camera of "front":\n'+'\n'.join(f'- {k}: {spots(k)}' for k in used),'The scenes now:\n\n'+'\n\n'.join(now(s,t['rows']) for s,t in zip(b['scenes'],tl['shots']))]
def shown(s,note):
    """One directed shot in the form of an answer, so it can be read and changed."""
    q=s.get('in') or {};w=lambda a:a['on_word'] if a.get('on_word') else f'+{a["t"]:g}' if a.get('t') is not None else '';g=lambda a,*k:{x:a.get(x,'') for x in k}
    return dict(id=s['id'],purpose=note.get('purpose',''),continuity=note.get('continuity',''),set=s['set'],light=s['light'],**{'in':dict(kind=q.get('kind','none'),**{'for':q.get('for',0)})},stage=[dict(who=i,at=x.get('at'),pose=x.get('pose') or 'stand',face=x.get('face') or 'neutral',look=x.get('look') or '') for i,x in s['stage'].items()],
        props=[dict(id=x['id'],type=x['type'],at=x.get('at'),off=x.get('off') or [0,0,0],size=x.get('size',1),flat=bool(x.get('flat')),text=x.get('text','')) for x in s['props']],
        lines=[dict(id=l['id'],pause=scene.pause(l),acts=[dict(g(a,'who','do','to','item','face'),when=w(a),**{'for':a.get('for',0)}) for a in l['acts']],camera=[dict(g(k,'on','size','from','drift'),when=w(k),move=k.get('move',.45)) for k in l['camera']],burst=[dict(do=a['do'],at=a.get('at',''),when=w(a)) for a in l['burst']],sound=l.get('sound','')) for l in s['lines']])

# ---------------------------------------------------------------- the plan becomes scenes
def cue(x,text,at):
    """“drawer” or “+1.35”: a word of the line, or seconds from its start."""
    x=str(x or '').strip()
    if not x:return {}
    if m:=re.fullmatch(r'\+?(-?\d+(?:\.\d+)?)s?',x):
        if x[0]=='+' or bd.cue_index(x,text.split()) is None:return dict(t=round(float(m[1]),3))
    x=x.lstrip('+')
    if bd.cue_index(x,text.split()) is None:raise ValueError(f'{at}: “{x[:30]}” is not a word of that line. Use a word of the line, or seconds such as "+1.2".')
    return dict(on_word=x)
def build(old,d):
    """One planned shot as a scene. Words, moods and voices come from the scene, never from the answer."""
    at=f'Shot {old["id"]}';ids=[l['id'] for l in old['lines']]
    if [l['id'] for l in d['lines']]!=ids:raise ValueError(f'{at} must have the lines {", ".join(ids)}, in this order.')
    same=d['set']==old['set'];s={k:copy.deepcopy(old[k]) for k in('id','beat','ending') if old.get(k)};s.update(set=d['set'],light=d['light'],directed=True)
    if same:s.update({k:copy.deepcopy(old[k]) for k in('look','state','crowd','fx','focus') if old.get(k)})
    if d['in']['kind']!='none':s['in']=dict(kind=d['in']['kind'],**({'for':min(1.5,max(.1,d['in']['for']))} if d['in']['for'] else {}))
    s['stage']={}
    for x in d['stage']:
        if x['who'] in s['stage']:raise ValueError(f'{at}: {x["who"]} is on the stage twice.')
        before=old['stage'].get(x['who']) or {};s['stage'][x['who']]={**{k:y for k,y in before.items() if k in('size','front','yaw','off') and same and before.get('at')==x['at']},'at':x['at'],'face':x['face'],**({'pose':x['pose']} if x['pose'] not in('','stand') else {}),**({'look':x['look']} if x['look'] else {})}
    was={q['id']:q for q in [*old['props'],*(q for l in old['lines'] for q in l['props'])]};s['props']=[]
    for x in d['props']:
        q=was.get(x['id']) or {};q={k:y for k,y in q.items() if q.get('type')==x['type'] and k not in('off','size','flat','text')}
        s['props'].append({**q,'id':x['id'],'type':x['type'],'at':x['at'],**({'off':x['off']} if any(x['off']) else {}),**({'size':x['size']} if x['size'] and x['size']!=1 else {}),**({'flat':True} if x['flat'] else {}),**({'text':x['text']} if x['text'] else {})})
    s['lines']=[]
    for l,x in zip(old['lines'],d['lines']):
        n=f'{at}, line {l["id"]}';text=l['text'];keep=lambda a,*k:{i:a[i] for i in k if a.get(i) not in('',None,0)}
        row={**{k:l[k] for k in('id','who','text','mood','speaker','fx') if l.get(k)},'pause':round(min(2.5,max(0,x['pause'])),2),'props':[]}
        row['acts']=[dict(keep(a,'who','do','to','item','face','for'),**cue(a['when'],text,n)) for a in x['acts']]
        row['camera']=[dict(on=k['on'],size=k['size'],drift=k['drift'],move=min(3,max(.05,k['move'] or .45)),**{'from':k['from']},**cue(k['when'],text,n)) for k in x['camera']]
        row['burst']=[dict(keep(a,'do','at'),**cue(a['when'],text,n)) for a in x['burst']]
        if x['sound']:row['sound']=x['sound'][:120]
        s['lines'].append(row)
    return s
def merge(b,made):return dict(copy.deepcopy(b),scenes=[made.get(s['id'],s) for s in b['scenes']])
def timing(p,b,made,tl,most):
    """What the rules of time say about the new shots."""
    bad=[];new=scene.timeline(p,store.folder(p['id']),b);last=len(b['scenes'])-1
    for i,(s,t) in enumerate(zip(b['scenes'],new['shots'])):
        if s['id'] not in made:continue
        at=f'Shot {s["id"]}';cues=[0,t['length']]
        for l,r in zip(s['lines'],t['rows']):
            end=r['start']+r['seconds']+scene.pause(l)+(.5 if i==last else 0);before=-1
            for kind in('acts','camera'):
                for x in l[kind]:
                    if x.get('t') is None and not x.get('on_word'):continue
                    k=scene.when(x,r,0);cues.append(k)
                    if k>end+.05:bad.append(f'{at}: a cue at +{x["t"]:g} comes after line {l["id"]} and its silence, which end at +{end-r["start"]:.2f}.')
            keys=sorted(scene.when(k,r,r['start']) for k in l['camera'])
            if any(y-x<.5 for x,y in zip(keys,keys[1:])):bad.append(f'{at}, line {l["id"]}: two camera keys are less than 0.5 seconds apart.')
        cues.sort();gap,k=max((y-x,x) for x,y in zip(cues,cues[1:]))
        if gap>STILL:bad.append(f'{at}: nothing new happens for {gap:.1f} seconds from second {k:.1f} of the shot. Add a new picture, an action or a slow change of face there.')
        places=[(q.get('at'),tuple(q.get('off') or ())) for q in s['stage'].values() if isinstance(q.get('at'),str)]
        if len(set(places))<len(places):bad.append(f'{at}: two people stand on the same mark.')
        hand={q['id'] for q in s['props'] if re.search(r'\.[LR]$',str(q.get('at')))}   # the engine leaves behind on the floor what lies on a carried thing
        bad+=[f'{at}: “{q["id"]}” lies on “{q["at"]}”, which is in a hand. Nothing can be carried on a thing in a hand. Put “{q["id"]}” in a hand itself.' for q in s['props'] if isinstance(q.get('at'),str) and q['at'] in hand]
    cut=[s['id'] for s in b['scenes'][1:] if (s.get('in') or {}).get('kind','cut')=='cut']
    if len(cut)>CUTS and any(i in made for i in cut):bad.append(f'The film has {len(cut)} plain cuts ({", ".join(cut)}). At most {CUTS} are allowed.')
    limit=min(max(most,tl['duration']),tl['duration']*1.1+TAIL)
    if new['duration']>limit:bad.append(f'The silences make the film {new["duration"]:.1f} seconds long. It may be {limit:.1f} at most. Shorten pauses.')
    return bad
def sight(p,ctx,b,made):
    """Look through the real camera at every new picture: is what it names really there, or cropped, hidden or tiny?"""
    from . import animator
    tl=scene.timeline(p,ctx.folder,b);es=scene.engine_scene(dict(p,board=b),tl,[270,480]);ask=[];spans={}
    for i,s in enumerate(b['scenes']):
        if s['id'] not in made:continue
        k=es['shots'][i]['camera'];ends=[*[x['t'] for x in k[1:]],tl['shots'][i]['length']];spans[i]=[(x,x['t']+min((e-x['t'])*.5,(x.get('move') or .45)+.1),x['t']+(e-x['t'])*.88,e) for x,e in zip(k,ends)];ask.append(dict(index=i,times=[round(t,2) for _,a,z,_ in spans[i] for t in(a,z)]))
    rows,_=animator.report(p,ctx,es,ask);bad=[]
    for i,q in spans.items():
        s=b['scenes'][i];props={x['id'] for x in s['props']};r=rows[i]
        for n,(k,_,_,e) in enumerate(q):
            two=r[2*n:2*n+2];at=f'Shot {s["id"]}, picture {k["size"]} {k["from"]} on {" and ".join(k["on"])} at second {k["t"]:.1f}'
            for x in k['on']:
                if x in s['stage']:
                    see=[(y['cast'].get(x) or {}) for y in two]
                    if not any(y.get('in') for y in see):bad.append(f'{at}: {x} is outside the picture.')
                    elif not any(y.get('seen') for y in see):bad.append(f'{at}: something or somebody hides the face of {x}. Use another angle, another mark, or film {x} alone.')
                elif x in props:
                    see=[(y.get('things') or {}).get(x) for y in two];ok=[y for y in see if y and y['seen']]
                    if not ok:bad.append(f'{at}: {x} is hidden or outside the picture. Film it alone, from high, or place it elsewhere.')
                    elif k['size'] in('macro','face') and max(y['tall'] for y in ok)<.07:bad.append(f'{at}: {x} is too small to recognise. Film it alone as macro, or make it larger.')
            peek=[w for w in s['stage'] if w not in k['on'] and k['size'] in('face','mid') and all((y['cast'].get(w) or {}).get('in') and not y['cast'][w].get('seen') for y in two)]
            if peek:bad.append(f'{at}: {" and ".join(peek)} peeks out from behind {k["on"][0]}. Use another angle, so that {" and ".join(peek)} is either clearly in the picture or not at all.')
            if min(y['clear'] for y in two)<.5:bad.append(f'{at}: something stands in front of the camera. Use another angle.')
            if all(y.get('wall') for y in two):bad.append(f'{at}: the camera stands inside a wall. Use another angle.')
    return list(dict.fromkeys(bad))

# ---------------------------------------------------------------- the two jobs: a whole film, and one shot
def approved(p):
    """Shots the owner has approved and that have not changed since."""
    ok={i:x.get('ok') for i,x in ((p.get('plan') or {}).get('shots') or {}).items()};return {s['id'] for s in (p.get('board') or {}).get('scenes') or [] if ok.get(s['id']) and ok[s['id']]==keyof(s)}
def direct(p,ctx,only=None,text=''):
    """(new board, new plan). Approved shots are never touched, and with “only” no other shot is."""
    v=bd.vocabulary();b=p['board'];tl=scene.timeline(p,ctx.folder);late=[r for s in tl['shots'] for r in s['rows'] if not r['ready']]
    if late:raise Blocked(f'{len(late)} line{"s have" if len(late)!=1 else " has"} no recording yet, so there is nothing to time the pictures to.','Record or import the voice first. Then press Direct with Sonnet.')
    keep=approved(p);old=p.get('plan') or {};notes=old.get('shots') or {};todo=[only] if only else [s['id'] for s in b['scenes'] if s['id'] not in keep]
    if only in keep:raise Blocked('This shot is approved.','Take back its approval first, then revise it.')
    if not todo:raise Blocked('Every shot is approved, so there is nothing to direct.','Take back the approval of a shot first.')
    by={s['id']:s for s in b['scenes']};most=((p.get('concept') or {}).get('script') or {}).get('most',60);told={};head=brief(p,tl,v)
    if only:
        i=[s['id'] for s in b['scenes']].index(only);near=[s for s in b['scenes'][max(0,i-1):i+2]]
        head+=['The shot plan of this shot and its neighbours now:\n'+json.dumps([shown(s,notes.get(s['id']) or {}) for s in near],ensure_ascii=False,separators=(',',':')),f'Revise only shot {only}. The owner of the film says: “{text}”\nDo what the owner asks, and keep everything else in this shot as it is. All other shots stay as they are, so fit this one to them. Answer with this one shot. "approach" is one sentence that says what you changed.']
    else:head.append(f'Direct the shots {", ".join(todo)}.'+(f' These shots are approved and stay exactly as they are: {", ".join(sorted(keep))}. Fit the others to them.' if keep else '')+(f'\nThe owner of the film says: “{text}”' if text else ''))
    got={};words='';fixes=[];only_sight=False;best=None
    for n in range(TRIES):
        part=.05+.3*n;ctx.note(f'{NAME} is directing '+('the shot' if only else 'the film') if not n else f'{NAME} is correcting {len(todo)} shot{"s" if len(todo)!=1 else ""}, try {n+1} of {TRIES}',part,True)
        again=['Your last answer for these shots:\n'+json.dumps([got[i] for i in todo if i in got],ensure_ascii=False,separators=(',',':')),f'It was tried in the real engine and has these mistakes. Give only the shots {", ".join(todo)} again, complete, with these mistakes corrected and the direction otherwise kept:\n- '+'\n- '.join(fixes[:18])] if fixes else []
        d=ask(ctx,RULES,'\n\n'.join([*head,*again]),shape(v,len(todo)),told);ctx.check()
        try:
            words=words or ' '.join(str(d['approach']).split())[:700]
            got.update({x['id']:x for x in d['shots'] if x['id'] in todo or x['id'] in got})
            wrong=[]
        except (KeyError,TypeError,AttributeError):wrong=['The answer was not a readable shot plan.']
        want=[only] if only else [s['id'] for s in b['scenes'] if s['id'] not in keep];made={};lost=[i for i in want if i not in got]
        if lost:wrong.append(f'These shots are missing: {", ".join(lost)}.')
        for i in want:
            if i not in got:continue
            try:made[i]=build(by[i],got[i])
            except ValueError as e:wrong.append(str(e))
            except (KeyError,TypeError,AttributeError):wrong.append(f'Shot {i} was not readable.')
        see=[]
        if not wrong:
            new,bad=bd.check(merge(b,made),v);wrong=[re.sub(r'^Scene (\d+)',lambda m:f'Shot {b["scenes"][int(m[1])-1]["id"]}',x) for x in bad]
            if not wrong:
                wrong=timing(p,new,made,tl,most)
                if not any('comes after line' in x for x in wrong):ctx.note('Looking through the camera at every new picture',part+.2,True);see=sight(p,ctx,new,made)
                if not wrong and (best is None or len(see)<len(best[1])):best=(new,see,dict(got))
        fixes=wrong+see
        if not fixes:break
        hit={i for i in want if any(re.search(rf'\b{re.escape(i)}\b',x) for x in fixes)};todo=[i for i in want if i in hit or i in lost] or want
    if not best:raise Blocked('The shot plan did not fit the engine. '+' '.join(fixes[:2]),'Nothing was changed. Press Direct with Sonnet to try again.')
    new,see,got=best;at=time.time();rows={i:dict(x) for i,x in notes.items() if i in by}
    for s in new['scenes']:
        if s['id'] in got and s!=by[s['id']]:x=got[s['id']];rows[s['id']]=dict(purpose=' '.join(x['purpose'].split())[:400],continuity=' '.join(x['continuity'].split())[:400],look=[y for y in see if y.startswith(f'Shot {s["id"]},')],at=at)
    plan=dict(model=MODEL,name=NAME,route=DOOR[told['route']],used=dict(i=told.get('in',0),o=told.get('out',0)),at=at,approach=old.get('approach','') if only else words,shots=rows,before=old.get('before') or b,said=[*(old.get('said') or []),dict(at=at,shot=only,text=text,did=words)][-30:])
    return new,plan
def view(p):
    """The plan for the page: what each shot is for, and its cues in seconds of the shot. The cues are read from the scenes, so an edit by hand shows here at once."""
    q=p.get('plan')
    if not q or not p.get('board'):return None
    ok=approved(p);out=[]
    tl=scene.timeline(p,store.folder(p['id']))
    for s,t in zip(p['board']['scenes'],tl['shots']):
        rows=[];x=(q['shots'].get(s['id']) or {})
        for l,r in zip(s['lines'],t['rows']):
            for kind in('camera','acts','burst'):
                n=len(l[kind])
                for i,a in enumerate(l[kind]):rows.append(dict(t=round(scene.when(a,r,r['start']+r['seconds']*i/max(1,n)),2),kind=kind,word=a.get('on_word') or '',what=a))
        rows.sort(key=lambda a:a['t']);out.append(dict(id=s['id'],n=t['n'],start=t['start'],length=t['length'],directed=bool(s.get('directed')),ok=s['id'] in ok,purpose=x.get('purpose',''),continuity=x.get('continuity',''),look=x.get('look') or [],**{'in':(s.get('in') or {}).get('kind','')},cues=rows))
    return dict({k:q.get(k) for k in('name','route','used','at','approach','said')},undo=bool(q.get('before')),on=any(s.get('directed') for s in p['board']['scenes']),shots=out)
