"""Idea Producer & Researcher. Turns the brief into a premise, and checks real-world claims before anyone writes."""
from .core import *
from . import brain,room
from .room import *
AGENT='Idea Producer'
BEAT=O('*',name=S('short name such as Hook, Trouble, Turn, Payoff'),happens=S('what we see happen, one sentence, visible actions only'))
SHAPE=dict(title=S('working title, 2 to 6 words'),premise=S('the story in two or three plain sentences'),beats=L(BEAT,5,8),characters=L(O('*',name=S('short original name'),species=E(sc.SPECIES),role=S('who they are, a few words'),nature=S('personality in a few words'),looks=S('colours and clothes in a few words')),1,3),settings=L(O('*',set=E(sc.SETS),light=E(sc.V['lights'])),1,3,'most stories need one'),payoff=S('exactly what the last image shows'),muted=S('how a viewer with the sound off understands the ending'),factual=YES('true only if the story states facts about the real world'),claims=L(S(),0,5,'the central real-world claims that need checking, if factual'),adapted=S('what was changed so the animation tools can stage it, or empty'))
def inputs(p):return p['brief']
def run(p,ctx):
    b=p['brief'];old=[q['title'] for q in store.all() if q['id']!=p['id'] and q.get('title')][:25];fresh=not (b.get('topic') or b.get('script'))
    ctx.note('Finding the story',.2,True)
    ask=[f'Length: about {b["length"]} seconds. Everything must be possible with these tools:',stage_list()]
    if b.get('script'):ask.append('The owner supplied this script'+('. Keep its words exactly; describe the story it already tells' if b.get('keep') else '. Use it as raw material')+':\n'+b['script'])
    if b.get('topic'):ask.append('The owner wants: '+b['topic'])
    if b.get('reference'):ask.append('Reference notes from the owner, for pace and mood only. Do not copy its characters, wording or shots: '+b['reference'].get('notes',''))
    if b.get('cast'):ask.append('Use these existing characters: '+'; '.join(f'{c["name"]} ({c["species"]}, {c.get("role","")}, {c.get("nature","")})' for c in b['cast']))
    if fresh:ask.append('No topic was given. Pitch five fresh ideas (odd engineering, hidden loopholes, counterintuitive physics or a small human moment), then develop the strongest one in the main fields.')
    if not brain.can_search() and b.get('kind')!='fiction':ask.append('Facts cannot be checked on the web here. Tell an original invented story, unless the owner\'s topic or script is about the real world.')
    if old:ask.append('Already made, do not repeat: '+', '.join(old))
    if b.get('redo'):ask.append('The owner rejected the last concept and said: '+b['redo'])
    shape=dict(SHAPE)
    if fresh:shape['pitches']=L(O('*',title=S(),hook=S('one line'),payoff=S('the final image')),5,5)
    d,sec=brain.ask(ctx,AGENT,HOUSE+'\nYou are the Idea Producer. Find the simplest story with the strongest first and last image. Prefer one or two characters and one set. Beats describe actions a cartoon can show, never feelings alone.','\n\n'.join(ask),O(' '.join(k for k in shape if k not in('claims','adapted')),**shape),model=None)
    d['characters']=[dict(c,name=re.sub('[^A-Za-z ]','',c['name']).strip()[:16] or 'Kit') for c in d['characters']];d.setdefault('claims',[]);d.setdefault('adapted','')
    if b.get('kind')=='fiction':d['factual']=False
    return dict(idea=d,title=d['title'],by=brain.name()),f'"{d["title"]}": {d["premise"]}'
CLAIM=O('*',claim=S(),verdict=E(['supported','uncertain','wrong']),note=S('what the sources actually say, one sentence'),sources=L(O('*',title=S(),url=S()),0,3))
def research_inputs(p):return [p['idea'].get('factual'),p['idea'].get('claims')]
def research(p,ctx):
    """Fiction needs no search. Facts are checked on the web with sources saved; anything unclear is flagged, not smoothed over."""
    i=p['idea']
    if not i['factual'] or not i['claims']:return dict(research=dict(needed=False,claims=[],note='Original fiction. It makes no factual claims, so there is nothing to verify.')),'Original story, no factual claims to verify.'
    if not brain.can_search():   # never pretend: without the web every claim stays open, and the script may not state it as fact
        return dict(research=dict(needed=True,claims=[dict(claim=c,verdict='uncertain',note='Not checked. Only Claude can search the web, and this film is written without it.',sources=[]) for c in i['claims']],note='No facts were checked, because this film is written without web search. Unchecked claims are left out or not stated as fact. Check them yourself before you post.')),f'{len(i["claims"])} claims could not be checked without web search. They will not be stated as fact.'
    ctx.note('Checking facts on the web',.3,True)
    d,sec=brain.ask(ctx,'Researcher','You are a careful fact checker. Search the web for each claim. Prefer primary or reference sources. Mark a claim supported only if a source you opened says it. Never invent a source or a link.','Check these claims for a short film:\n'+'\n'.join('- '+c for c in i['claims']),O('*',claims=L(CLAIM,1,6)),tools='WebSearch',timeout=600)
    for c in d['claims']:
        c['sources']=[s for s in c['sources'] if re.match(r'https?://[^\s]+$',s['url'])]
        if c['verdict']=='supported' and not c['sources']:c['verdict']='uncertain'
    said={c['claim'].strip().lower() for c in d['claims']}
    if len(d['claims'])<len(i['claims']):d['claims']+=[dict(claim=c,verdict='uncertain',note='The check gave no answer for this claim.',sources=[]) for c in i['claims'] if c.strip().lower() not in said]
    bad=[c for c in d['claims'] if c['verdict']!='supported'];return dict(research=dict(needed=True,claims=d['claims'],checked=time.time(),note=f'{len(d["claims"])-len(bad)} of {len(d["claims"])} claims supported.'+(' Flagged claims must be softened or left out.' if bad else ''))),f'{len(d["claims"])} claims checked, {len(bad)} flagged.'
