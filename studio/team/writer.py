"""Scriptwriter. Writes the narration, or keeps the owner's own words exactly."""
from .core import *
from . import brain
from .room import *
AGENT='Scriptwriter'
def split(text,names=()):
    """The owner's script, line by line and word for word. [Brackets] are directions, NAME: marks a speaker."""
    out=[]
    for row in text.replace('\r','').split('\n'):
        row=row.strip()
        if not row:continue
        who='narrator';m=re.match(r'^([A-Za-z][A-Za-z ]{0,18}):\s+(.*)$',row)
        if m:
            q=next((i for i,n in names if n.lower()==m[1].strip().lower()),None)
            if q or m[1].strip().lower()=='narrator':who,row=q or 'narrator',m[2]
        note=' '.join(re.findall(r'\[([^\]]+)\]',row));row=re.sub(r'\s*\[[^\]]*\]\s*',' ',row).strip()
        for part in re.split(r'(?<=[.!?…]["”’])\s+|(?<=[.!?…])\s+',row):
            ws=part.split()
            while ws:
                cut=len(ws)
                if cut>24:cut=next((k for k in range(24,9,-1) if ws[k-1][-1] in ',;:'),22)
                out.append(dict(who=who,text=' '.join(ws[:cut]),**({'note':note} if note else {})));note='';ws=ws[cut:]
        if note:out.append(dict(who=who,text='',note=note))
    return out
def inputs(p):
    o=p['packaging']['options'][p['packaging']['pick']];return [p['brief'].get('script') if p['brief'].get('keep') else '',p['idea'],p.get('research'),o['hook_line'],o['hook_action'],p['packaging']['promise'],p['brief']['length']]
def run(p,ctx):
    b=p['brief'];i=p['idea'];o=p['packaging']['options'][p['packaging']['pick']]
    if b.get('keep') and b.get('script'):
        rows=split(b['script'],[(c['name'],c['name']) for c in i['characters']]);return dict(script=dict(lines=[r for r in rows if r['text']],notes=[r['note'] for r in rows if r.get('note')],kept=True)),f'Kept your script word for word, {len(rows)} lines.'
    goal=round((b['length']-9)*2.75);names=[c['name'] for c in i['characters']];ctx.note('Writing the script',.4,True)
    facts='' if not (p.get('research') or {}).get('claims') else '\nFacts, with verdicts. State only supported ones as fact: '+'; '.join(f'{c["claim"]} [{c["verdict"]}: {c["note"]}]' for c in p['research']['claims'])+('. Leave every other claim out, or let someone in the story wonder about it. Never say it as a fact.' if any(c['verdict']!='supported' for c in p['research']['claims']) else '')
    def go(extra=''):
        return brain.ask(ctx,AGENT,HOUSE+'\nYou are the Scriptwriter. Write for the ear. Past tense, deadpan, specific. The narrator says what the picture cannot show; never describe what is already obvious on screen. Use commas and full stops only. Give each line the "feel" it should be read with, following the story: vary it, build to the turn, and let the ending land softly.',
         f'Story: {i["premise"]}\nBeats: '+' | '.join(f'{x["name"]}: {x["happens"]}' for x in i['beats'])+f'\nFinal image: {i["payoff"]}\nThe ending must deliver: {p["packaging"]["promise"]}'+facts+f'\nFirst line, or very close to it: "{o["hook_line"]}"\n\nWrite {goal-12} to {goal+8} words in total, as 12 to 17 lines. One sentence per line, 4 to 14 words. Keep track of where everyone is: a line may only say that someone climbs down, comes back or goes inside if the lines before put them there. The last line must be short and leave the final image to do the work. Characters ({", ".join(names)}) may speak at most two very short lines, only if it is funnier than the narrator.'+extra,
         O('*',lines=L(O('*',who=S('narrator or a character name'),text=S(),feel=E(sc.FEELS)),8,20),mood=E(sc.MOODS)))[0]
    d=go();n=sum(len(l['text'].split()) for l in d['lines'])
    if not goal*.75<=n<=goal*1.3:d=go(f'\n\nYour last draft had {n} words. Stay between {goal-12} and {goal+8}.');n=sum(len(l['text'].split()) for l in d['lines'])
    rows=[]
    for l in d['lines']:
        t=' '.join(l['text'].replace('—',', ').replace('–',', ').split());t=re.sub(r'\s+,',',',t)
        if re.search('[A-Za-z]',t):rows.append(dict(who=next((x for x in names if x.lower()==l['who'].strip().lower()),'narrator'),text=t[:1].upper()+t[1:],**({'feel':l['feel']} if l.get('feel') in sc.FEELS else {})))
    return dict(script=dict(lines=rows,mood=d['mood'],words=n,kept=False)),f'{len(rows)} lines, {n} words.'
