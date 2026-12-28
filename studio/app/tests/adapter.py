"""From a story to the scenes of the engine: checked names, camera, transitions, captions, cover, and which shots a change draws again. Nothing is rendered."""
from tests.common import *
d=isolate('adapter')
from team import animator,board as bd,revise,scene,story,producer as P
from team.core import *
V=bd.vocabulary();B=board();n=len(B['scenes'])
ok('The test story becomes scenes the engine accepts',n>=2 and bd.check(B,V)==(B,[]))
def wrong(name,word,fn):
    b=copy.deepcopy(B);fn(b);_,bad=bd.check(b,V);ok(f'An unknown {name} is refused by name',any(word in x for x in bad),bad[:1])
L=lambda b:b['scenes'][0]['lines'][0]
wrong('place','atlantis',lambda b:b['scenes'][0].update(set='atlantis'));wrong('light','disco',lambda b:b['scenes'][0].update(light='disco'));wrong('action','moonwalk',lambda b:L(b)['acts'][0].update(do='moonwalk'));wrong('person','ghost',lambda b:L(b)['acts'][0].update(who='ghost'));wrong('target','nowhere',lambda b:L(b)['acts'][0].update(to='nowhere'));wrong('camera angle','under',lambda b:L(b)['camera'][0].update({'from':'under'}));wrong('thing','rocket9',lambda b:b['scenes'][0]['props'].append(dict(id='rocket9',type='rocket9',at='a')));wrong('feeling','bored9',lambda b:L(b).update(mood='bored9'));wrong('setting','wobble',lambda b:L(b)['acts'][0].update(wobble=2))
wrong('transition','explode',lambda b:b['scenes'][1].update({'in':dict(kind='explode')}))
try:story.film('no_such_story');ok('An unknown story is refused',False)
except Bad as e:ok('An unknown story is refused',True,e)
pid=film();p=scenes(pid);home=store.folder(pid);tl=scene.timeline(p,home);S9=[1080,1920]
def keys(b=None,**x):
    q=dict(copy.deepcopy(p),**x)
    if b:q['board']=b
    sc=scene.engine_scene(q,scene.timeline(q,home),S9);return [animator.key(sc,i,S9,animator.FINAL) for i in range(len(sc['shots']))]
sc=scene.engine_scene(p,tl,S9);ok('Shots follow each other without a gap',sc['shots'][0]['start']==0 and all(abs(a['end']-b['start'])<.04 for a,b in zip(sc['shots'],sc['shots'][1:])) and abs(sc['shots'][-1]['end']-tl['duration'])<.04,[(s['start'],s['end']) for s in sc['shots']])
ok('Every camera picture lies inside its shot, in order',all(s['camera'] and [k['t'] for k in s['camera']]==sorted(k['t'] for k in s['camera']) for s in sc['shots']))
cues=scene.cues(tl);ok('Captions are short, in order, and say every word',[w for c in cues for w in re.findall(r"[\w']+",c['text'].lower())]==[w for l in bd.lines(p['board']) for w in re.findall(r"[\w']+",l['text'].lower())] and all(a['end']<=b['start']+.001 for a,b in zip(cues,cues[1:])) and max(len(c['text'].split()) for c in cues)<=4,len(cues))
def grouped(t,out=(),i=0):
    w=t.split();out=[]
    for k in scene.phrases(w):out.append(' '.join(w[i:i+k]));i+=k
    return out
ok('Captions keep words together that belong together',grouped('and a friend in Denmark built it from LEGO.')==['and a friend','in Denmark','built it','from LEGO.'] and grouped('it had to stay off the ground to heal.')==['it had to stay','off the ground','to heal.'],grouped('and a friend in Denmark built it from LEGO.'))
ok('It is planned at 30 frames a second, 1080 by 1920',FPS==30 and SIZES[p['brief']['format']]==[1080,1920])
# a third scene, so that a change has both a neighbour and a stranger
b3=copy.deepcopy(p['board']);x=copy.deepcopy(b3['scenes'][0]);x['id']='third';x['in']=dict(kind='cut') if 'cut' in bd.MIX else x.get('in');[l.update(id=f'third{i}') for i,l in enumerate(x['lines'])];b3['scenes'].insert(1,x);b3,bad=bd.check(b3,V);assert not bad,bad
b3['scenes'][1]['in']=dict(kind='cut');b3['scenes'][2]['in']=dict(kind='dissolve');b3,bad=bd.check(b3,V);ok('Transitions of the engine are accepted',not bad,bad)
K=keys(b3);ok('The same scenes keep the same names',K==keys(copy.deepcopy(b3)) and len(set(K))==3)
c=copy.deepcopy(b3);k=c['scenes'][2]['lines'][-1]['camera'][-1];k['size']='mid' if k['size']!='mid' else 'full';N=keys(c);ok('A change in the last scene draws only that scene',[a!=b for a,b in zip(K,N)]==[False,False,True])
c=copy.deepcopy(b3);k=c['scenes'][1]['lines'][-1]['camera'][-1];k['size']='mid' if k['size']!='mid' else 'full';N=keys(c);ok('A scene that blends out of a changed one is drawn again too',[a!=b for a,b in zip(K,N)]==[False,True,True])
c=copy.deepcopy(b3);c['scenes'][0]['lines'][-1]['pause']=1.7;N=keys(c);ok('A longer pause moves later scenes without drawing them again',N[0]!=K[0] and N[2]==K[2],[a!=b for a,b in zip(K,N)])
c=copy.deepcopy(b3);c['mood']='tense' if b3['mood']!='tense' else 'tender';ok('Other music draws nothing again',keys(c)==K)
# the feeling and the pauses of the story reach the scenes
f=story.film('test_bell');told=[c['mood'] for q in f['beats'] for c in q['clauses']];ok('Every line keeps the feeling the story gave it',[l['mood'] for l in bd.lines(p['board'])]==told,told)
ok('A written pause is kept as written',scene.pause(dict(text='Wait.',pause=1.4))==1.4)
# notes in plain words
def note(t):
    q=revise.propose(p,t);return q
q=note('scene 2 closer');ok('A note changes only the scene it names',[r['n'] for r in q['rows']]==[2] and q['board']['scenes'][0]==p['board']['scenes'][0],q['summary'])
q=note('scene 1 at night; make it cooler');ok('The part that is not understood is told, not guessed',q['unsupported']==['make it cooler'] and q['board']['scenes'][0]['light']=='night')
q=note('longer pause after scene 1');ok('A longer pause is longer by the clock',q['after']>q['before']+.3,(q['before'],q['after']))
before=p['board']['scenes'][0]['lines'][0]['text'];w=before.split()[0];q=note(f'change "{before}" to "{w} a new line."');ok('Quoted words are replaced and recorded again',q['board']['scenes'][0]['lines'][0]['text']==f'{w} a new line.' and q['takes']>=1)
for t,word in(('make it cooler','do not understand'),('scene 9 closer','no scene 9'),('x','3 to 600')):refused(f'“{t}” changes nothing',lambda:note(t),Bad,word)
q=revise.propose(dict(p,board=b3),'remove scene 2');ok('A scene can be removed',[r['status'] for r in q['rows'] if r['id']=='third']==['removed'] and len(q['board']['scenes'])==2)
q=revise.propose(dict(p,board=b3),'move scene 3 before scene 1');ok('A scene can be moved',q['board']['scenes'][0]['id']==b3['scenes'][2]['id'] and q['moved'])
# what the library writes and the engine must not misread
f=copy.deepcopy(story.film('test_bell'));old=next(iter(f['cast']));c0=f['beats'][0]['clauses'][0];f['cast']={'left' if k==old else k:x for k,x in f['cast'].items()}
for q in f['beats']:
    for c in q['clauses']:
        story.rename(c,old,'left');c['stage']={'left' if k==old else k:x for k,x in (c.get('stage') or {}).items()} or None
        if c.get('speaker')==old:c['speaker']='left'
b,bad=bd.check(story.convert(f,V),V);ok('A person called “left” is not taken for a direction',not bad and any(x['id']=='left_one' for x in b['cast']),bad[:2])
wrong('distance','stop at',lambda b:L(b)['acts'].append(dict(who=b['cast'][0]['id'],do='walk',to='a',near='b')))
done(d)
