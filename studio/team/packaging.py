"""Packaging Producer. Three ways to sell the story, one recommendation, and the promise the ending must keep."""
from .core import *
from . import brain
from .room import *
AGENT='Packaging Producer'
OPT=O('*',title=S('for the post, under 60 characters'),hook_line=S('first spoken sentence, under 12 words'),hook_action=S('what we see in the first two seconds'),cover_text=S('2 to 4 words'),cover_image=S('the frame to use for the cover'),why=S('one sentence'))
def inputs(p):return [p['idea'],p.get('research'),p['brief'].get('redo')]
def run(p,ctx):
    i=p['idea'];ctx.note('Writing titles, hooks and covers',.5,True)
    facts='' if not (p.get('research') or {}).get('claims') else '\nChecked facts: '+'; '.join(f'{c["claim"]} [{c["verdict"]}: {c["note"]}]' for c in p['research']['claims'])+('. No title, hook, cover or description may state a claim that is not supported.' if any(c['verdict']!='supported' for c in p['research']['claims']) else '')
    d,_=brain.ask(ctx,AGENT,HOUSE+'\nYou are the Packaging Producer. Titles promise something specific the video really shows. Never clickbait the video cannot pay off. The three options must differ in angle, not just wording.',
     f'Story: {i["premise"]}\nBeats: '+' | '.join(f'{b["name"]}: {b["happens"]}' for b in i['beats'])+f'\nFinal image: {i["payoff"]}'+facts+(('\nThe script is fixed. Its first sentence is: '+re.split(r'(?<=[.!?])\s',p['brief']['script'])[0]+' Use exactly that as hook_line in every option.') if p['brief'].get('keep') else '')+'\nGive three title, hook and cover combinations, recommend one, and say what the ending must deliver for that promise to feel kept. Also write a two-sentence post description and up to five plain topic hashtags.',
     O('*',options=L(OPT,3,3),pick=INT('index of the recommended option, 0 to 2'),promise=S('what the ending must deliver'),description=S(),hashtags=L(S(),2,5)))
    d['pick']=min(2,max(0,d['pick']));d['recommended']=d['pick'];d['hashtags']=['#'+re.sub('[^A-Za-z0-9]','',h) for h in d['hashtags']];return dict(packaging=d,title=d['options'][d['pick']]['title']),f'Recommends "{d["options"][d["pick"]]["title"]}".'
