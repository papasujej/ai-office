"""Voices: the owner's choice stays, feelings and pauses arrive, and nobody steps in for a voice that is missing. Nothing is recorded."""
from tests.common import *
d=isolate('voices')
import numpy as np
from team import api,brain,scene,voice
from team.core import *
import audio;real_times=audio.word_times
G=Google();Ears.use()
ok('Google’s thirty voices can be chosen, and nothing else',len(voice.narrators())==30==len(voice.filipinos()) and set(voice.available())==set(voice.narrators())|set(voice.filipinos()) and all(k[:3] in('gg_','gf_') for k in voice.available()))
ok('A new studio starts with one of them',brain.settings()['narrator']==voice.USUAL and voice.choose()['narrator']['name']==voice.USUAL)
brain.configure(narrator='gg_puck');pid=film();p=scenes(pid);ok('A film uses the chosen voice',p['voices']['narrator']['name']=='gg_puck')
brain.configure(narrator='gg_kore');ok('A later choice leaves earlier films alone',store.load(pid)['voices']['narrator']['name']=='gg_puck');ok('The speech model is saved with the voice',store.load(pid)['voices']['narrator']['stamp']=='gemini-3.8-flash-tts')
refused('A voice nobody knows is refused',lambda:brain.configure(narrator='gg_nobody'),Bad);refused('A model that is not Google’s is refused',lambda:voice.check(dict(name='gg_kore',stamp='other-tts')),Bad)

# ---- The old engines are gone, and none of their voices speaks again
# ---- No line is ever spoken by Qwen
OLD=['nd_alistair','nd_walter','nd_jonah','nd_clara','vx_pip','fl_andres','am_michael'];source=''.join(f.read_text(encoding='utf-8') for f in(ROOT/'team').glob('*.py'))
ok('Their programs, model lists and packages are gone from the app',not any((ROOT/n).exists() for n in('team/reader.py','team/voicestudio.py','team/voxcpm.py','requirements-narrator.txt','models-narrator.txt')) and not re.search(r'mlx|qwen-tts|venv-narrator|kokoro_onnx|espeakng',source+(ROOT/'audio.py').read_text(encoding='utf-8'),re.I) and not re.search('kokoro|voxcpm|phonemizer|espeak|mlx',(ROOT/'requirements.txt').read_text(encoding='utf-8')+(ROOT/'models.txt').read_text(encoding='utf-8'),re.I))
ok('None of its voices is offered anywhere',not [n for n in OLD if n in voice.available() or n in voice.narrators()] and len(voice.engines())==1,voice.engines())
ok('Their names are still known, so older films say who speaks',[voice.label(n) for n in OLD]==['Alistair','Walter','Jonah','Clara','Pip','Andres','Michael'])
refused('They cannot be chosen in Settings',lambda:brain.configure(narrator='nd_alistair'),Bad);refused('They cannot be put into a film',lambda:voice.check(dict(name='nd_alistair')),Bad,'no longer uses')
had=len(G.asked)
with voice.Booth(d) as b:
    for n in OLD:refused(f'A new line for {voice.label(n)} is refused',lambda:b.record([('k','Hello there.','calm')],{'k'},dict(name=n,speed=1,pitch=1)),Blocked,'no longer uses')
ok('It is refused before anything is sent',len(G.asked)==had)
atomic(DATA/'settings.json',dict(read(DATA/'settings.json'),narrator='nd_alistair'))
ok('An old setting is kept as it is, not quietly recast',brain.settings()['narrator']=='nd_alistair');refused('A new film then waits for the owner to choose',voice.choose,Blocked,'no longer uses')
brain.configure(narrator='gg_puck');ok('Choosing another narrator puts it right',voice.choose()['narrator']['name']=='gg_puck')
from team import local_ai
asked=local_ai.quick;local_ai.quick=lambda path,*a,**k:dict(models=[dict(name=n,size=5_000_000_000,details=dict(family=f,parameter_size='8B')) for n,f in(('qwen3:8b','qwen3'),('my-writer:8b','qwen2'),('gemma3:12b','gemma3'))])
try:ok('The local writer never offers it either, under any name',[r['name'] for r in local_ai.installed()]==['gemma3:12b'],local_ai.installed())
finally:local_ai.quick=asked

# ---- Without Google the film waits, and nobody steps in
v=voice.check(dict(name='gg_puck'))
for how,word in(('down','trouble'),('badkey','did not accept'),('daily','daily limit')):
    G.how=how
    with voice.Booth(d) as b:refused(f'The line waits and says why ({how})',lambda:b.record([('k','Hello there.','calm')],{'k'},v),Blocked,word)
G.how='ok'
with voice.Booth(d) as b:b.record([('k'*24,'Hello there my friend.','sad')],{'k'*24},v)
c=read(d/'takes'/('k'*24+'.json'));q=G.asked[-1];ok('A line is recorded with its feeling as direction, never as spoken words',q['text']=='Hello there my friend.' and voice.MOOD['sad'] in q['style'] and c['made']['provider']=='Google' and len(c['words'])==4,(q['text'],q['style']))

from team import board as bd
ok('Every feeling of the engine has a way of speaking',set(bd.vocabulary()['moods'])<=set(voice.MOOD),sorted(set(bd.vocabulary()['moods'])-set(voice.MOOD)))
v=dict(name='nd_alistair',speed=1,pitch=1);l=dict(who='narrator',text='Hello there.',mood='calm');P_=dict(voices=dict(narrator=v))
k=scene.take_key(P_,l);ok('Another feeling asks for a new recording',scene.take_key(P_,dict(l,mood='angry'))!=k);ok('Another voice asks for a new recording',scene.take_key(dict(voices=dict(narrator=dict(v,name='nd_walter'))),l)!=k);ok('A longer pause after a line does not',scene.take_key(P_,dict(l,pause=1.5))==k)
R=voice.RATE;t=np.arange(R)/R;tone=.3*np.sin(t*2000);x=np.concatenate([tone,np.zeros(int(.9*R)),tone]);usual=len(voice.tighten(x))/R;keep=voice.breath('Nothing… not even a clink.',.24);a=len(voice.tighten(x,keep+.1,keep))/R if isinstance(keep,(int,float)) else len(voice.tighten(x,*keep))/R
ok('A pause the story asks for inside a line stays longer than a stray gap',a>usual+.05,(round(usual,2),round(a,2),keep));ok('A plain line keeps the usual spacing',voice.breath('A plain line.',.24)==.24 or voice.breath('A plain line.',.24)!=keep)
class Skips:
    """Whisper as it sometimes behaves: with the text as a hint it leaves the first sentence out."""
    def words(self,w,prompt=None):
        said='Inside sat a year of receipts. Every single one said profit.'.split();h=[dict(w=x,start=i*.4,end=i*.4+.3,p=1) for i,x in enumerate(said)];return h[6:] if prompt else h
fake_times,audio.word_times=audio.word_times,real_times;b=voice.Booth(d);b.e=Skips();w,r=b.hear('x.wav','Inside sat a year of receipts. Every single one said profit.',dict(name='gg_achird'),5);audio.word_times=fake_times
ok('A sentence that the hint hides is listened for again, so the lines are cut where they end',r==1 and abs(w[5]['end']-2.3)<.01 and abs(w[6]['start']-2.4)<.01,(r,w[5],w[6]))
from types import SimpleNamespace as NS
P2=dict(voices=dict(narrator=dict(v,name='gg_achird')),board=dict(scenes=[dict(id='s1',lines=[dict(l,id='l1')])]));k2=scene.take_key(P2,l);f=d/'takes'/(k2+'.wav');f.write_bytes((d/'takes'/('k'*24+'.wav')).read_bytes())
for m,want in((0.0,['Hello there.']),(None,[]),(1.0,[])):
    (d/'takes'/(k2+'.json')).write_text(json.dumps(dict(match=m,hash=voice.digest(f))),encoding='utf-8');r=voice.run(P2,NS(folder=d,note=lambda *a:None,check=lambda:None));ok(f'A line with a score of {m} is '+('named as unclear' if want else 'not called unclear'),r[0]['takes']['unclear']==want and ('not recognised' in r[1])==bool(want),r)
done(d)
