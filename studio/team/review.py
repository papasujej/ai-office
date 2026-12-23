"""Review & Revision Director, part one: inspect the finished files. Everything here is measured from the encoded video and its real audio."""
import math,statistics,sys
import numpy as np
from .core import *
from . import animator,brain,editor,scene,staging,stagecraft as sc
from .room import *
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
AGENT='Review & Revision Director'
def grey(f,w,h,fps=10):
    r=subprocess.run(command(['ffmpeg','-v','error','-i',f,'-vf',f'fps={fps},scale={w}:{h}','-pix_fmt','gray','-f','rawvideo','-']),capture_output=True,**host.flags())
    if r.returncode:raise Blocked('The finished file could not be decoded for review.','Press Retry.')
    return np.frombuffer(r.stdout,np.uint8).reshape(-1,h,w).astype(np.int16)
def issue(kind,level,text,shot=None,t=None,**x):return dict(kind=kind,level=level,text=text,shot=shot['id'] if shot else None,n=shot['n'] if shot else None,t=round(t if t is not None else shot['start'] if shot else 0,2),**x)
def motion(f,tl,size):
    """Is every scene really moving? Is anything black or frozen?"""
    w,h=(54,96) if size[1]>size[0] else (96,54) if size[0]>size[1] else (72,72);g=grey(f,w,h);out=[];rows=[]
    for s in tl['shots']:
        a,b=math.ceil(s['start']*10),min(len(g),int((s['start']+s['length'])*10));x=g[a:b]
        if len(x)<4:continue
        d=np.abs(np.diff(x,axis=0));m=(d>5).mean((1,2));still=best=0
        for v in m:still=still+1 if v<.0012 else 0;best=max(best,still)
        black=float((x.mean((1,2))<5).mean());rows.append(dict(shot=s['id'],moving=round(float(np.median(m))*100,2),still=best/10))
        fades=s['transition'] in('fade','iris') or s.get('ending')
        if black>(.35 if fades else .05):out.append(issue('black','fix',f'Scene {s["n"]} is black for part of its length.',s))
        if best/10>=1.2:out.append(issue('frozen','fix' if best/10>2.2 else 'watch',f'Scene {s["n"]} holds still for {best/10:.1f} seconds.',s))
    if len(g) and g[0].mean()<8:out.append(issue('opening','fix','The film opens on a black frame. The first picture is what people see before they decide to watch.',tl['shots'][0],0,change='Start straight on the picture instead of fading in.'))
    return out,rows
def sound(f,tl):
    """Does the finished audio say the script, in time with the captions, at the right level?"""
    import audio,textkit,difflib
    out=[];want=[(re.sub("[^a-z0-9']",'',w['text'].lower()),s['start']+w['start'],s) for s in tl['shots'] for w in s['said']];facts={}
    if want:
        heard=audio.Ears().words(f,prompt=' '.join(w['text'] for s in tl['shots'] for w in s['said'])[:600]);a=[w[0] for w in want];b=[re.sub("[^a-z0-9']",'',h['w'].lower()) for h in heard];m=difflib.SequenceMatcher(None,a,b,False);off=[]
        for i,j,n in m.get_matching_blocks():
            for k in range(n):
                off.append(heard[j+k]['start']-want[i+k][1])
        hit=len(off)/len(a);mid=statistics.median(off) if off else 9;wide=sorted(abs(x-mid) for x in off)[int(len(off)*.9)] if off else 9;facts.update(words=len(a),understood=round(hit,3),caption_offset=round(mid,3),caption_spread=round(wide,3))
        if hit<.8:out.append(issue('speech','watch',f'Only {hit*100:.0f}% of the words were recognised in the final mix. Listen for a line that is hard to hear.'))
        if abs(mid)>.18:out.append(issue('sync','fix',f'Captions sit {abs(mid):.2f} seconds {"early" if mid>0 else "late"} against the voice.'))
    x=audio.decode(f,16000);h=1600;e=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1));quiet=0
    for i,v in enumerate(e):
        quiet=quiet+1 if v<.0009 else 0
        if quiet==15:t=(i-14)/10;s=next((s for s in tl['shots'] if s['start']<=t<s['start']+s['length']),tl['shots'][-1]);out.append(issue('silence','watch','The sound drops out completely for over 1.5 seconds.',s,t))
    if len(e) and float(np.abs(x).max())<.05:out.append(issue('silence','fix','The film is almost silent.'))
    return out,facts
def safe(clean,capt,tl,cues,size):
    """Subtract the clean frame from the captioned one: what is left is where captions really are."""
    if not cues:return [],{}
    pick=[cues[round(i*(len(cues)-1)/7)] for i in range(min(8,len(cues)))];w,h=size[0]//2,size[1]//2;box=[1,1,0,0];miss=0
    for c in pick:
        t=(c['start']+c['end'])/2;f=[np.frombuffer(run('ffmpeg','-v','error','-ss',f'{t:.3f}','-i',x,'-frames:v','1','-vf',f'scale={w}:{h}','-pix_fmt','gray','-f','rawvideo','-'),np.uint8).reshape(h,w).astype(int) for x in(clean,capt)]
        d=np.abs(f[0]-f[1])>60;ys,xs=np.where(d.sum(1)>3)[0],np.where(d.sum(0)>3)[0]
        if not len(ys):miss+=1;continue
        box=[min(box[0],xs[0]/w),min(box[1],ys[0]/h),max(box[2],(xs[-1]+1)/w),max(box[3],(ys[-1]+1)/h)]
    out=[];facts=dict(caption_box=[round(float(v),3) for v in box],caption_checks=len(pick))
    if miss:out.append(issue('caption','fix',f'{miss} of {len(pick)} caption checks found no caption on screen.'))
    if size[1]>size[0] and (box[3]>.80 or box[2]>.90 or box[0]<.06):out.append(issue('caption','fix','Captions leave the safe area.'))
    return out,facts
def seek(p,ctx,tl,size):
    """Jumping to any moment must give the same picture as playing to it. (largest difference of one pixel, share of pixels that clearly differ)"""
    T=tl['duration'];r=animator.engine(ctx,dict(mode='seek',scene=scene.engine_scene(p,tl,size),size=[270,480] if size[1]>size[0] else [480,270],ss=1,times=[round(T*k,3) for k in(.05,.35,.6,.95)]))
    r=[x for x in r if x['event']=='seek'];return max((v for x in r for v in x['max'])),max((v for x in r for v in x['share']))
SAME=.0003   # some graphics chips draw a few edge pixels differently each time. A pose that is really off changes far more than 3 pixels in 10,000
LOOKED=O('*',scenes=L(O('scene level problem change',scene=INT(),level=E(['fix','judge']),problem=S('what is visibly wrong, one sentence'),change=S('the smallest storyboard change that fixes it, as an instruction')),0,6),muted=YES('would a viewer understand the ending with the sound off'),payoff=S('what the last scenes show, one sentence'))
def glimpses(s,last=False):
    """Two telling frames of a scene: when an effect is at its height, when a hand should be touching something. The ending gets two more."""
    L=s['length'];top=L-{'iris':1.05,'fade':.6}.get(s.get('ending'),.06);fx=[a for a in s['actions'] if a['who']=='fx'];hand=[a for a in s['actions'] if a['do'] in sc.HANDY or a.get('path')];held=lambda a:a['t']+a['path']['ap']+a['path']['run']*.55 if a.get('path') else a['t']+max(.42,min(a_len(a),1.2)*.6)
    early=min(top,fx[0]['t']+.14) if fx else L*.3;late=min(top,held(hand[-1])) if hand else L*.82
    if abs(late-early)<L*.2:   # too close together: keep the moment that proves something and look elsewhere for the other
        keep=late if hand else early;early,late=keep,min(top,L*.85 if keep<L*.5 else L*.2)
    pair=sorted((early,late));return pair+[min(top-.05,max(pair[1]+.05,(pair[1]+top)/2)),top] if last else pair
def a_len(a):return float(a.get('len') or 0)
def look(p,ctx,f,tl,out):
    """The model that writes looks at frames cut from the finished film. Only asked for clear mistakes."""
    times=[];rows=[]
    for s in tl['shots']:
        for t in glimpses(s,s is tl['shots'][-1]):times.append(round(min(tl['duration']-.05,s['start']+t),3));rows.append(s)
    port=SIZES[p['brief']['format']][1]>SIZES[p['brief']['format']][0];wide=6 if port else 4;per=wide*(2 if port else 3);sheets=[];fr=editor.frames(f,times,out/'frames',250 if port else 380)
    for i in range(0,len(fr),per):sheets.append(editor.tile(fr[i:i+per],out/f'look-{i//per}.jpg',wide))
    d,_=brain.ask(ctx,AGENT,'You review finished cartoon shorts frame by frame. Report only clear, visible mistakes that a viewer would notice: a character missing or hidden, a hand nowhere near the thing it should touch, the wrong light on or off, a cropped face, a reaction that contradicts the story. Style, colour and simplicity are deliberate. The pictures are small stills: a light that blinks or is broken is dark in some of them, the same lamp looks dull when it is off, and coloured light tints the wall. Those are not mistakes. Look at the picture again before you report anything. If a scene is fine, do not mention it. An empty list is a good answer.',
     'Read '+(' then '.join(str(x) for x in sheets))+f'.\nEach scene has two frames side by side, earlier then later, in reading order, {wide} frames per row. The last scene has four, ending with the very last frame. An effect or a touch lasts only a moment, so one frame that shows it is enough. Scenes:\n'+'\n'.join(f'{s["n"]}. {s["purpose"]} | '+(' '.join(l["text"] for l in s["lines"]) or 'no speech')+' | '+', '.join(f'{a["who"]} {a["do"]} {a.get("to") or a.get("target") or a.get("face") or a.get("pattern") or ""}'.strip() for a in s['actions']) for s in tl['shots'])+f'\n\nThe ending must deliver: {p["packaging"]["promise"]}',LOOKED,tools='Read',look=sheets,timeout=300)
    res=[];first=len(p.get('cuts') or [])<=1   # an opinion about a still may start the one automatic correction of a first draft; later it is only advice
    for x in d['scenes']:
        s=next((s for s in tl['shots'] if s['n']==x['scene']),None)
        if s:res.append(issue('picture',x['level'] if first else 'judge',sc.human(x['problem'],p['cast']),s,change=sc.human(x['change'],p['cast'])))
    return res,dict(muted_ending=d['muted'],ending=d['payoff'])
def inspect(p,ctx,tl,cut,folder,eyes=True):
    size=SIZES[p['brief']['format']];found=[];facts={};ctx.note('Checking motion in every scene',.1,True);a,rows=motion(folder/'clean.mp4',tl,size);found+=a;facts['motion']=rows
    ctx.note('Listening to the finished mix',.35,True);a,f=sound(folder/'captioned.mp4',tl);found+=a;facts.update(f)
    ctx.note('Measuring caption positions',.6,True);a,f=safe(folder/'clean.mp4',folder/'captioned.mp4',tl,scene.cues(tl),size);found+=a;facts.update(f)
    facts['seek'],facts['seek_share']=seek(p,ctx,tl,size)
    if facts['seek_share']>SAME:found.append(issue('seek','fix','The animation is not repeatable when jumping to a frame.'))
    want=p['brief']['length'];T=tl['duration']
    if not want*.8-2<=T<=want*1.2+2:found.append(issue('length','judge',f'The film runs {T:.0f} seconds. You asked for about {want}.'))
    if tl['shots'][-1]['length']<2.4:found.append(issue('ending','watch',f'The last scene is only {tl["shots"][-1]["length"]:.1f} seconds. Consider holding it longer.',tl['shots'][-1]))
    seen=False
    if eyes and brain.settings()['look'] and brain.can_see():
        ctx.note('Looking at frames from every scene',.8,True)
        try:a,f=look(p,ctx,folder/'captioned.mp4',tl,folder);found+=a;facts.update(f);seen=True
        except Blocked as e:found.append(issue('picture','judge',f'The visual check could not run ({e}). Watch the cut yourself.'))
    else:found.append(issue('picture','judge','Pictures were measured but not looked at. Watch the cut yourself.')) if eyes else None
    return dict(issues=sorted(found,key=lambda x:({'fix':0,'judge':1,'watch':2}[x['level']],x['t'])),facts=facts,looked=seen,at=time.time())
