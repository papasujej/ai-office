"""The built-in writer's own stories. Each one is a small original film with moving parts: who, where, which object, which line.
Every scene has a rank. Short films take only the low ranks, long films take them all, and every rank alone still tells the whole story.

S(rank, says, camera, acts, ...)
  says    'feel: words ~ shorter words for very short films', lines split by |, 'B/feel: words' when B speaks
  camera  'frame angle move who,what'
  acts    'who does what @spoken_word +seconds' split by ; and A, B, C are the characters in order
  who     'A place face item:x glow:x' where they start, - for unchanged, ?C only if C is not there yet; leave: who is gone from here on
  add     things that arrive in this scene; put: a new state, place or size of things that are there; full: the size a thing has once it has grown
"""
from . import stagecraft as sc
def S(rank,says,cam,acts='',**k):return dict(k,rank=rank,says=says,cam=cam,acts=acts)
def P(type,at,**k):return dict(k,type=type,at=at)
RED=dict(red='#e2533e',yellow='#f3bf3d',blue='#4a78c8',green='#5f9f4e')
HANDS='human animal robot'
ALL={}
def story(key,sets,roles,words,**k):
    def keep(fn):ALL[key]=dict(k,key=key,sets=sets,roles=roles,words=words.split(),write=fn);return fn
    return keep
def R(role,nature,species=HANDS,**k):return dict(k,role=role,nature=nature,species=species.split())

@story('door',dict(meadow=['day','dawn'],desert=['day']),[R('Someone out for a walk','polite, curious, hard to rattle'),R('A small light from behind the door','shy, earnest, very small','bug')],'door knock house night dark light umbrella noon neighbour neighbor visitor guest open firefly glow lunch')
def door(t):
    a,b=t.a,t.b;field=t.pick('field',['field','meadow']) if t.set=='meadow' else 'desert';noon='morning' if t.light=='dawn' else 'noon';food=t.pick('food',['lunch','soup','a picnic'])
    return dict(music='curious',
     options=[('The Door in the '+field.title(),f'A door stood alone in a {field}.','No house. Just door','It sells the odd picture first.'),('A Door With No House',f'{a} found a door with no house.','Who is inside?','It opens a question that the film answers.'),('It Was Night in There','Somebody had left a door out here.','Night behind the door','It points at the turn without giving it away.')],
     premise=f'{a} finds a door standing alone in a {field} and knocks, because that is what you do. Behind it, it is night, and a small light comes out into the bright day. {a} helps it find enough dark to shine in.',
     beats=[('Hook',f'{a} walks up to a door that stands alone in a {field}.'),('Manners',f'{a} knocks.'),('Turn','The door opens by itself onto darkness.'),('Trouble','A tiny light flies out and cannot be seen in the daylight.'),('Help',f'{a} fetches an umbrella, and the light glows in its shade.','umbrella'),('Payoff',f'After dark somebody knocks from inside, and the {field} fills with small lights.')],
     action=f'{a} walks up to a closed door that stands in a {field} with nothing behind it.',payoff=f'The door stands open at night and the {field} is full of small lights, with {a} in the middle.',muted='The door opens onto dark, one light needs shade by day, and at night many lights come out of the same door.',promise='We see what lives behind the door, and it comes out.',cover='The open door with the small light in front of it.',
     about=f'{a} knocks on a door that has no house. It opens anyway, and somebody very small comes out.',tags=['cartoon','shortfilm','animation','cozy'],
     scenes=[
      S(1,f'curious: {t.hook}','full front push A,door',f'A walk (-.5,.05) +0; A look door +.5; A gag question +1.4',who='A far_left curious',add=dict(door=P('door',(0,-.35),state='closed',color=t.pick('paint',['#c9503a','#3f7f9a','#d9962f'])))),
      S(1,f'playful: {a} knocked, because {a.he} {a.was} raised well. ~ {a} knocked.','medium right hold A,door','A touch door @knocked; door shake @knocked +.25; A nod @raised',snd='thud @knocked +.25'),
      S(3,'hushed: Nobody answered. There was nowhere for anybody to be.','full low push A,door','A look camera @answered; A shrug @nowhere'),
      S(6,f'curious: {a.He} walked all the way around it.|curious: Same {field}, from the back.','wide front hold A,door','A walk (0,-1.1) +0; A walk (.85,-.2) +1.25; A walk (-.75,.8) +2.5'),
      S(1,'startled: Then it opened by itself. ~ It opened.','full front push A,door','A walk (-.75,.8) +0; door open @opened; A recoil @opened +.25; A face surprised @opened +.2',snd='creak @opened',cover=1),
      S(1,f'hushed: Outside, it was {noon}. Inside, it was night. ~ Inside, it was night.','medium front push door,A','A lean +.1; A look door @inside; A face wonder @night'),
      S(5,f'playful: {a} had a list of questions, and forgot all of them.','close left push A','A think @list; A gag dots @forgot'),
      S(1,'curious: Something small came out, looked at the sun, and apologised. ~ Something small came out.','full front push B,A','B appear @small; B fly (.35,1.15,.25) @came; B look sky @sun; B gag sweat @apologised; A look B @came',who='B (0,.95,-.1) worried glow:slow',snd='pop @small'),
      S(6,f'warm: {a} said it was no trouble. Nobody had been using the door.','medium front hold A,B','A wave +.1; A talk @trouble; B nod @using'),
      S(4,f'playful: It had one job, which was to glow.|deadpan: In daylight, that is hard to notice.','close front push B','B blink fast @glow; B look sky @daylight; B gag sweat @hard'),
      S(5,'tense: It tried harder. The sun did not seem worried.','medium low hold B,A','B blink fast +.1; B wobble @harder; A look sky @sun; A shake @worried'),
      S(8,'playful: A passing cloud helped, for about four seconds.','full low tilt_up A,B','A look sky +.1; B look sky @cloud; B on @helped; B gag sweat @four'),
      S(2,f'warm: {a} thought about it, and fetched an umbrella. ~ {a} fetched an umbrella.','full left hold A,umbrella','A think +0; A walk (.3,.35) @fetched; umbrella pop @umbrella; fx puff umbrella @umbrella',add=dict(umbrella=P('umbrella',(.85,.3),state='hidden',color=t.pick('shade',['#d9584a','#3f7f9a','#e0a23b']))),snd='pop @umbrella'),
      S(2,'hushed: Underneath, there was just enough dark. ~ Under it, there was dark.','medium front push B,A','B fly (.85,.62,.55) +0; B blink slow @enough; A face happy @dark; A crouch @dark'),
      S(7,f'warm: So they had {food}, under a very small night.','full right orbit_left A,B',f'A sit +0; A hold cup @{t.first(food)}; B blink slow @small; A look B @night'),
      S(9,'playful: The light took one crumb, out of politeness.','close left push B,A','A sit +0; B hop @crumb; B nod @politeness; A look B +.2'),
      S(8,f'playful: {a} asked what it was like in there.|hushed: Mostly dark, it said. Good neighbours.','medium front hold A,B','A sit +0; A talk @asked; B talk @mostly; B look door @dark; A nod @neighbours'),
      S(3,'warm: By evening, it could manage without help.','full low push B,A','umbrella hide +.2; B fly (.45,1.35,.35) @evening; B on @manage; A look B @manage; A face happy @help',later=1,light='night',state='door closed',who='A (.0,.45) item:none; B (.7,.7,.5)'),
      S(7,f'warm: It thanked {a} by blinking twice, which is formal.','close right push B,A','B look A +.1; B blink reply @blinking; A nod @formal'),
      S(1,'tense: Then somebody knocked. From the inside. ~','medium front snap door,A','door shake @knocked; A recoil @knocked +.2; A look door @knocked +.3; B look door @inside',snd='thud @knocked; thud @knocked +.3',who='A (-.5,.15) surprised',put=dict(umbrella=dict(state='hidden'))),
      S(1,f'warm: {a} opened it. {a.He} {a.was} raised well.~','wide front pull A,door','A walk (-.75,.8) +0; A touch door +.3; door open +.8; fx sparkle door +1; A face wonder +1.1; B spin +1.2; A celebrate +1.9',fx='fireflies',state='door closed',snd='creak +.8; chime +1.2')])

@story('queue',dict(street=['day','dusk'],meadow=['day'],desert=['day']),[R('Someone with a free afternoon','patient, a little too polite'),R('A passer-by','friendly, asks questions'),R('A late arrival','well prepared, trusts signs')],'wait waiting queue line sign patience street stranger strangers friend friends rule rules rain bus stop crowd bored boring town city standing')
def queue(t):
    a,b,c=t.a,t.b,t.c;back=t.pick('back',['THANK YOU','THAT IS ALL','WELL DONE']);said=back.lower();soup=t.pick('soup',['soup','sandwich','cake','holiday'])
    lamp='street_lamp on @nobody; ' if t.set=='street' else '';sign=P('sign',(-1.05,-.3),text='WAIT HERE',scale=.95)
    return dict(music='playful',
     options=[('The Sign Said Wait Here',f'{a} found a sign that said wait here.','WAIT HERE','It names the sign, and the sign is the whole joke.'),('Nobody Knows What This Line Is For',f'Nobody had told {a} what the sign was for.','What is it for?','It asks the question everybody in the film is asking.'),('The Nicest Queue in Town','The sign said wait here. Nobody said why.','Best queue in town','It sells the warm side of the ending.')],
     premise=f'{a} finds a sign that says wait here, so {a.he} waits. {b} and {c} join the line, and nobody wants to admit that nobody knows what it is for. At last {a} looks at the back of the sign.',
     beats=[('Hook',f'{a} finds a sign that says WAIT HERE and stops.'),('Company',f'{b} joins the line and asks what it is for.'),('Bluff',f'{a} says it will be worth it.','worth'),('Trouble',f'{c} arrives with a chair, it rains, and nobody gives up a place.'),('Turn',f'{a} walks round the sign and reads the back.'),('Payoff',f'The back says {back}. They all stay.')],
     action=f'{a} walks up to a sign that says WAIT HERE and stands very still beside it.',payoff=f'All three still stand in line beside the sign, which now shows its other side: {back}.',muted='The sign turns from WAIT HERE to '+back+', and nobody leaves.',promise='We find out what the line was for.',cover='The line of three beside the sign.',
     about=f'A sign says wait here. {a} waits. Then other people start waiting too, and somebody has to look at the back.',tags=['cartoon','shortfilm','deadpan','animation'],
     scenes=[
      S(1,f'curious: {t.hook}','full front push A,sign','A walk (-.3,.1) +0; A look sign +.5; A nod +1.6',who='A right curious',add=dict(sign=sign)),
      S(2,f'playful: So {a} waited. It seemed rude not to. ~ So {a} waited.','medium right hold A,sign','A turn camera +.1; A look sign @rude; A face calm @not'),
      S(5,f'playful: {a.He} had other plans that day.|deadpan: None of them had a sign.','close left push A','A think +.1; A shrug @plans; A look sign @sign'),
      S(7,'proud: An hour is not long, if you stand up straight.','full low rise A','A hop @hour; A lean @long; A face determined @straight'),
      S(1,f'curious: Before long, {b} was waiting too. ~ {b} waited too.','full front pan_right A,B','B walk (.5,.1) +0; A look B +.4; B look sign @too',who='B (1.75,.2) curious'),
      S(3,f'curious: {b} asked what it was for.','medium left push B,A','B look A +.1; B talk @asked; B gag question @for; A look camera @for'),
      S(3,f'tense: {a} did not want to look foolish.|proud: {a.He} said it was worth it.','close front snap A','A face worried +.1; A gag sweat @foolish; A face smug @worth; A nod @worth'),
      S(4,f'playful: Then came {c}, who had brought a chair.','full right hold C,chair','C push chair enter=right +0; B look C +.6; C face smug @chair',who='C (1.6,.3)',add=dict(chair=P('chair',(1.25,-.15)))),
      S(8,f'deadpan: {c} asked nothing. {c} had read the sign.','medium front push C,B','C look sign +.1; C nod @nothing; B look C @read; B shrug @sign'),
      S(7,"proud: By three o'clock, the line had rules.|playful: By four, it had a snack break.",'full front orbit_right A,B,C','A point sign @rules; B nod @rules; A hold cup @snack; B hold cup @snack; A look B @break'),
      S(9,f'curious: {b} left once, to see if it was better elsewhere.|deadpan: It was not.','wide left pan_right B,A','B walk (1.9,1.1) +0; B look right @see; B walk (.5,.1) @elsewhere; A look B @better',who='A - item:none; B - item:none'),
      S(9,f"playful: {a} saved everybody's place, including {a.his} own.",'medium low push A,B','A point (.5,1) +.2; A point sign @including; A face smug @own'),
      S(9,f'curious: {c} asked if this was the end of the line.|warm: {b} said it was the best part.','medium left hold B,C','C talk @asked; B look C +.1; B talk @said; B nod @best; C face happy @part'),
      S(6,f'warm: When it rained, {a} put up an umbrella for three.','full front push A,B,C','A look sky +.1; umbrella pop @umbrella; fx splash umbrella @umbrella; B face happy @three; C nod @three',fx='rain',add=dict(umbrella=P('umbrella',(.45,-.45),scale=1.6,state='hidden')),snd='pop @umbrella'),
      S(8,'playful: Then it stopped. They agreed that they had done that.','medium right hold B,C','umbrella hide +.2; B look sky +.2; B look C @agreed; C nod @agreed; B nod @done',fx=''),
      S(6,f'warm: They talked about work, knees, and one very good {soup}.','close front pan_left A,B','A talk +.1; B look A +.1; B talk @knees; A celebrate @good; B clap @good'),
      S(2,f'tense: At last, {a} looked at the back of the sign. ~ {a} checked the back.','full left push A,sign','A walk (-.65,-.05) +0; A touch sign @back; sign spin for=.9 @back; B lean @back',snd='creak @back'),
      S(1,f'hushed: It said: {said}. ~ The back said: {said}.','medium front push sign,A',f'sign hide +0; signb pop +.1; A recoil @{t.first(said)}; A look signb +.5',who='A (-.45,-.05) surprised',add=dict(signb=P('sign',(-1.05,-.3),text=back,scale=.95,state='hidden')),put=dict(sign=dict(state='hidden')),snd='pop +.1'),
      S(5,'curious: They read it twice.','close right push B,C','B look signb +.1; C look signb +.2; B think @read; C lean @twice'),
      S(7,'warm: It was the kindest thing a sign had ever told them.','full low push A,signb','A look signb +.1; A face happy @kindest; A pat signb @sign'),
      S(4,"B/playful: You're welcome.",'medium left hold B','B look signb +0; B wave +.3; B face happy +.4'),
      S(1,'warm: Nobody went home. ~ Nobody left.','wide front pull A,B,signb',f'A walk (-.3,.1) +0; {lamp}A look B @nobody; B nod +1; A face happy @nobody; C clap +1.6',who='?C (1.75,.2)',cover=1)])

@story('moonpost',dict(moon=['space']),[R('Runs the only post office on the moon','dutiful, hopeful, lonely without saying so',hat=['captain','cap','none'])],'moon space rocket letter mail post postman postwoman stamp astronaut lonely alone message earth planet mailbox send stars write')
def moonpost(t):
    a=t.a;ask,label=t.pick('ask',[('is anybody there?','IS ANYBODY THERE?'),('what is rain like?','WHAT IS RAIN LIKE?'),('how is everyone?','HOW IS EVERYONE?')]);days=t.pick('days',['nine','eleven','twelve'])
    return dict(music='tender',
     options=[('The Only Post Office on the Moon',f'{a} ran a post office on the moon.','MOON POST','It puts the odd job first.'),('One Letter From the Moon','The moon had one mailbox. It was empty.','One letter','It promises one letter, and the film follows it.'),('Return to Sender, Moon',f'Nobody had ever written to {a}.','Nobody wrote back','It starts from the feeling and ends on the joke.')],
     premise=f'{a} runs the only post office on the moon, and no letter has ever come. So {a.he} writes one and sends it down on the only rocket, which was also the only way home. It comes back. It needs one more stamp.',
     beats=[('Hook',f'{a} checks the only mailbox on the moon. It is empty.'),('Want',f'{a} writes a letter and carries it to the rocket.'),('Trouble',f'The rocket leaves, and {a} sees that it was the only ride home.'),('Wait',f'{a} sits on the moon for {days} days.','days'),('Turn','The rocket lands again with the same letter. It needs a stamp.'),('Payoff',f'{a} gets in and delivers it by hand. A sign says BACK SOON.')],
     action=f'{a} opens the only mailbox on the moon and finds nothing.',payoff='The rocket climbs away with the letter, and beside the mailbox stands a sign that says BACK SOON.',muted=f'The letter goes up, comes back marked as unpaid, and this time {a} leaves with it.',promise='The letter gets delivered.',cover=f'{a} beside the mailbox with the letter.',
     about=f'{a} sends one letter from the moon. It comes back for a very ordinary reason.',tags=['cartoon','moon','shortfilm','animation'],
     scenes=[
      S(1,f'curious: {t.hook}','full front push A,mailbox','A walk (.25,.0) +0; A touch mailbox +.9; A look mailbox +.7',who='A right calm',add=dict(mailbox=P('mailbox',(-.25,-.35),scale=.8)),snd='creak +1.1'),
      S(3,f'sad: {a} checked the mailbox every morning.|sad: Every morning, nothing.','medium left hold A,mailbox','A pat mailbox @checked; A look down @nothing; A face sad @nothing'),
      S(5,f'proud: {a.He} kept the dust tidy, in case of visitors.','full low pan_left A','A stomp @dust; fx puff A @dust; A look right @visitors; A wave @visitors'),
      S(1,f'warm: So {a} wrote a letter. ~','close right push A','A hold pencil +0; A lean @wrote; A hold envelope @letter; A face happy @letter'),
      S(4,f'warm: It said: {ask}|playful: With best wishes, the moon.','medium front push A',f'A look down +.1; text label A "{label}" +.5; A nod @wishes; A look sky @moon',who='A - item:envelope'),
      S(1,f'curious: There was only one way to send it. ~ {a} posted one letter.','full right hold A,rocket','A walk (.75,-.35) +0; A look rocket @one; A drop @one +.9; A point rocket @one +.9',who='A - item:envelope'),
      S(1,'excited: Up it went. ~','wide front tilt_up A,rocket','rocket on +.1; fx smoke rocket +.1; A recoil +.4; rocket launch +.6; A look sky +1; rocket hide +2.6; A wave +1.6',who='A (.2,.35) item:none',snd='rumble +.1; whoosh +.8',seconds=3.0,cover=1),
      S(2,f'sad: It was also the only way home.','close front push A','A look sky +.1; A face worried @only; A gag sweat @home; A look camera @home'),
      S(5,f'deadpan: {a.He} decided not to think about that.|sad: {a.He} thought about it for {days} days.','medium left pan_right A','A think +.1; A sit @thought; A look sky @days; A face sad @days'),
      S(6,f'hushed: The moon had always been quiet.|playful: Now it was being quiet at {a.him}.','wide front push A,mailbox','A sit +0; A look left @always; A look right @quiet; A shrug @now'),
      S(7,f'playful: {a.He} checked the mailbox, just to be fair to it.','medium right push A,mailbox','A walk (.2,.0) +0; A pat mailbox @mailbox; A shake @fair'),
      S(9,f'hushed: {a.He} practised saying hello, then stopped. It echoed.','close left push A','A wave @hello; A talk @saying; A look away @stopped; A gag dots @echoed'),
      S(8,f'hushed: On day six, {a.he} waved at the Earth. It was probably busy.','wide right tilt_up A','A look sky +0; A wave @waved; A shrug @busy'),
      S(9,f'playful: {a.He} said the letter again, from memory. It was still good.','medium left push A','A look up +0; A talk @letter; A nod @still; A face smug @good'),
      S(8,f'sad: {a.He} named the nearest rock. It did not write either.','full front push A,rock','A look rock +.1; A point rock @named; A shake @write',who='A (-.2,-.4)'),
      S(2,f'startled: Then the rocket came back. ~ It came back.','wide low snap A,ship','A look sky +0; ship move (1.05,0,-1.5) for=1.5 +.1; A recoil +1.5; fx smoke ship +1.4; A run (.1,.1) +1.9; ship off +2',later=1,who='A left surprised',add=dict(ship=P('rocket',(1.05,7,-1.5),state='on',scale=.8)),snd='rumble +.3; thud +1.55',seconds=3),
      S(3,f'excited: Inside was a letter.|deadpan: It was {a.his} own.','medium right hold A,ship','A hold envelope @letter; A face joy @letter; A look down @own; A face deadpan @own',who='A (.3,-.15)'),
      S(1,'playful: It needed one more stamp. ~ It came back unstamped.','close front push A','A look down +.1; text label A "1 STAMP MISSING" +.3; A facepalm @needed; A face deadpan @one',who='A (.3,-.15) item:envelope',snd='boing +.4'),
      S(4,f'curious: {a} did not have a stamp.|excited: {a.He} had a rocket.','full left push A,ship','A shake @stamp; A look ship @rocket; A gag idea @rocket; A face happy @rocket'),
      S(8,f'warm: {a.He} left a note, and dusted the mailbox one last time.','medium front hold A,mailbox','A walk (.2,.0) +0; A pat mailbox @dusted; A nod @last'),
      S(9,f'playful: Then {a.he} went back, because the note had a mistake in it.','full right pan_left A,mailbox','A walk (.6,.3) +0; A gag exclaim @back; A walk (.2,.0) @back; A lean @mistake'),
      S(1,f'warm: So {a.he} delivered it by hand. ~ So {a.he} went too.','wide front pull mailbox,ship','A walk (.55,-.7) +0; A vanish +.9; fx puff A +.85; ship on +1.1; fx smoke ship +1.2; ship launch +1.5; back pop +1.9; mailbox bounce +2.4',who='A (.3,-.15) item:envelope',add=dict(back=P('sign',(-1.0,-.1),text='BACK SOON',scale=.75,state='hidden')),snd='rumble +1.1; whoosh +1.6; pop +1.9',seconds=4.4)])

@story('quietjar',dict(kitchen=['night','cool']),[R('Collects quiet','careful, private, kinder than expected'),R('The neighbour with a bell','loud, cheerful, tired underneath')],'quiet silence silent noise noisy loud sleep asleep insomnia jar bell neighbour neighbor kitchen music drum peace rest night morning practise practice calm collect')
def quietjar(t):
    a,b=t.a,t.b;day=t.pick('day',['Friday','Thursday','Sunday']);jar=P('jar',(.12,.7,.95),color=t.pick('lid',['#c9903c','#d9583f','#4a78c8']));side='A (.8,1.4)'
    return dict(music='tender',
     options=[('Quiet, in a Jar',f'{a} kept the quiet in a jar.','Quiet in a jar','It says exactly what is in the jar.'),('The Last Spoonful of Quiet','This jar was full of quiet.','One spoon left','It promises that the jar will run low.'),('The Neighbour Got a Bell',f'{a} collected quiet. The good kind.','Then came the bell','It leads with the trouble next door.')],
     premise=f'{a} catches quiet before sunrise and keeps it in a jar. Then {b} next door takes up the bell, and {a} uses the jar a little every day. When {b} cannot sleep, {a} has one spoonful left and has to decide who gets it.',
     beats=[('Hook',f'{a} guards a jar that is labelled quiet.'),('Trouble',f'{b} arrives with a bell and rings it badly.'),('Fix',f'{a} opens the jar and everything goes still.','opened'),('Worse','The jar is nearly empty.','spoonful'),('Turn',f'{b} comes back at night and cannot sleep. {a} slides the jar across the table.'),('Payoff',f'In the morning {b} is asleep and the jar is full again.')],
     action=f'{a} leans over a jar on a kitchen table as if it might wake up.',payoff=f'{b} sleeps in the morning light, and the jar on the table sparkles, full again.',muted=f'A label shows the jar run low. {a} gives it to {b}, and it fills up by itself while {b} sleeps.',promise='We see what happens to the last of the quiet.',cover=f'{a} and the jar of quiet.',
     about=f'{a} keeps quiet in a jar. {b} has just bought a bell.',tags=['cartoon','quiet','shortfilm','cozy'],
     scenes=[
      S(1,f'hushed: {t.hook}','medium front push A,jar','A look jar +0; A pat jar +.4; text label jar "QUIET" +.6; fx sparkle jar +1.2',who=side+' calm',add=dict(jar=jar)),
      S(3,f'hushed: {a} caught it at four in the morning, before the birds.','full right hold A,jar','A look window +.1; A reach jar @caught; A look camera @birds; A nod @birds'),
      S(5,'tense: You hold very still. Then you close the lid, fast.','close left push A,jar','A crouch +.1; A press jar @close; fx puff jar @close; A face smug @fast',snd='click @close'),
      S(7,'proud: Good quiet has almost no bubbles in it.','medium low push A,jar','A hold magnifier +0; A lean @quiet; fx sparkle jar @bubbles; A nod @bubbles'),
      S(9,'playful: Cheap quiet has a hum.','close front hold A','A look camera +.1; A shake @cheap; A shrug @hum',who='A - item:none'),
      S(1,f'startled: Then {b} next door took up the bell. ~ Then {b} got a bell.','full front snap B,bell','B press bell +.3; bell shake @bell; A recoil @bell +.2; B face joy @bell; bell shake @bell +.7',later=1,light='day',who='B (-1.1,.95) happy',add=dict(bell=P('bell',(-1.55,.35),scale=1.15)),snd='ding @bell; ding @bell +.7',cover=1),
      S(6,'playful: It was a small bell. Nobody had told it.','medium left push bell,B','bell bounce @small; bell shake @nobody; B pat bell @told',snd='ding @nobody'),
      S(4,f'deadpan: {b} practised daily. {b} did not improve.','full right orbit_left A,B','B press bell +.1; bell shake +.3; A cower @daily; bell shake @improve; A face angry @improve',snd='ding +.3; ding @improve'),
      S(2,f'hushed: {a} opened the jar, just a little. ~ {a} opened the jar.','close front push jar,A','A touch jar @opened; fx sparkle jar @jar; A face calm @jar',music='out',snd='click @opened'),
      S(3,'hushed: Everything stopped.|playful: Even the clock looked embarrassed.','wide front hold A,B','B look jar +.1; B face wonder @stopped; A look clock @clock; A nod @embarrassed'),
      S(8,f'warm: {a.He} enjoyed it for eleven whole minutes.','medium right push A','A sit +0; A face calm +.1; A hold cup @enjoyed; A look up @minutes'),
      S(6,'tense: It worked all week.|curious: But every day, the jar had less in it.','medium front push A,jar','A nod @worked; A look jar @less; A think @less; A face worried @less',who=side+' item:none'),
      S(2,f'tense: By {day}, there was one spoonful left. ~ Soon there was one spoonful.','close left push jar,A','A look jar +0; text label jar "1 SPOONFUL LEFT" +.3; A face worried @one; A gag sweat @spoonful'),
      S(7,f'curious: {a.He} thought about asking {b} to stop.|deadpan: {a.He} could hear how that would sound.','close right hold A','A think @thought; A look B @stop; A shrug @hear'),
      S(1,f'sad: That night, {b} knocked. {b} could not sleep. ~ {b} could not sleep.','full front pan_left B,A','B walk (-1.1,.95) +0; A look B +.5; B gag dots @sleep; B wobble @sleep',later=1,light='night',who=side+' surprised; B (-1.9,.2) tired',put=dict(bell=dict(state='hidden')),snd='thud +.2'),
      S(4,f'sad: It was too noisy inside {b.his} head.','close left push B','B face tired +0; B facepalm @noisy; B shiver @head'),
      S(5,f'hushed: {a} looked at {b}.|hushed: {a.He} looked at the jar.','medium front hold A,B','A look B @looked; A look jar @jar; A think @jar'),
      S(1,f'warm: {a} gave {b} the last of it. ~','full right push A,B,jar','A touch jar +.1; jar move (-.5,.7,.95) for=.9 +.6; B look jar +.9; B face wonder @last; fx sparkle jar @last +.2',snd='scrape +.6'),
      S(8,'warm: It was not much. It was the good kind, from Tuesday.','close front push jar,B','fx sparkle jar +.2; B lean @much; B face calm @good; A nod @tuesday'),
      S(3,f'hushed: {b} slept right there on the floor, with great feeling.','medium left push B','B sit +0; B sleep @slept; B gag zzz @floor; A look B @floor'),
      S(7,f'warm: {a} sat close by, and listened to nothing at all.','full low hold A,B','B sit +0; B sleep +0; A sit +.1; A look B @close; A face calm @nothing'),
      S(1,f'warm: In the morning, the jar was full again. ~ The jar refilled itself.','medium front push jar,A','B sit +0; B sleep +0; A look jar +.3; jar bounce @full; fx sparkle jar @full; text label jar "FULL" @full; A face wonder @full; fx sparkle jar @full +1.3',later=1,light='day',who=side+'; B (-1.1,.95) asleep',snd='chime @full')])

@story('nothing',dict(workshop=['warm','day'],lab=['cool','day']),[R('An inventor','stubborn, proud, slowly persuaded',hat=['hardhat','none','cap']),R('The neighbour from upstairs','cross for a moment, then not')],'machine machines invention inventor invent robot engineer workshop lab laboratory science scientist busy work working job lazy nothing rest technology computer factory broken repair fix tool')
def nothing(t):
    a,b=t.a,t.b;goal=t.pick('goal',['toast','rain','fresh ideas','good luck','breakfast']);yrs=t.pick('years',['nine','six','eleven']);hide='button hidden' if t.set=='lab' else ''
    where='A machine' if t.a.kind!='robot' else 'A (1.15,-.2)'
    return dict(music='playful',
     options=[('The Machine That Did Nothing',f'{a} built a machine that did nothing.','DOES NOTHING','It promises nothing and keeps the promise.'),(f'It Was Supposed to Make {goal.title()}',f'The machine took {yrs} years. It did nothing.',f'No {goal}','It leads with the failed plan.'),('Please Do Not Improve It',f'{a} switched it on. It did nothing.','Do not improve it','It hints that the failure is worth keeping.')],
     premise=f'{a} builds a machine to make {goal}, and it does nothing at all. {b} comes to complain and sits down in front of it instead. It turns out that nothing was the one thing nobody else was making.',
     beats=[('Hook',f'{a} switches on a large machine. Nothing happens.'),('Try',f'{a} tightens every screw, and still nothing happens.','tightened'),('Trouble',f'{b} storms in to complain.'),('Turn',f'{b} stops, looks at the machine and sits down.'),('Rethink',f'{a} puts up a sign that says DOES NOTHING.','sign'),('Payoff',f'{a} sits down beside {b}, and both of them do nothing.')],
     action=f'{a} presses the start button on a large machine and waits. Nothing happens.',payoff=f'{a} and {b} sit side by side in front of the humming machine, eyes closed, next to a sign that says DOES NOTHING.',muted='Everybody who stands in front of the machine sits down and relaxes, and the sign tells us why.',promise='We find out what a machine that does nothing is good for.',cover=f'{a} beside the machine that does nothing.',
     about=f'{a} built a machine for {goal}. It has never made any. Business is very calm.',tags=['cartoon','invention','shortfilm','deadpan'],
     scenes=[
      S(1,f'curious: {t.hook}','full front push A,machine','A press machine +.3; machine on +.6; A look machine +1; A gag question +1.6',who=where+' determined',state=(hide+', ' if hide else '')+'machine off',snd='click +.5; buzz +.7'),
      S(2,f'deadpan: It was supposed to make {goal}.','medium left push A,machine',f'A look machine +.1; A think @supposed; A shrug @{t.first(goal)}'),
      S(3,f'tense: {a} tightened everything.|deadpan: It still did nothing, but more firmly.','medium right hold A,machine','A hold wrench +0; A fix machine @tightened; A look camera @firmly; A face deadpan @firmly',snd='ratchet @tightened'),
      S(5,f'startled: {a.He} hit it once, as a professional.','close left snap A,machine','A press machine @hit; machine shake @hit +.2; A face determined +0; A nod @professional',who='A - item:none',snd='thud @hit +.2'),
      S(6,f'curious: {a.He} read the instructions.|playful: {a.He} had written them, so they were no help.','close front push A','A hold book +0; A look down @read; A shake @written; A gag sweat @help'),
      S(9,'curious: There was one small light on the front.|deadpan: The light meant nothing as well.','macro front push machine','machine blink slow @light; A look machine +.2; A shrug @meant',who='A - item:none'),
      S(7,f'playful: {a.He} asked it nicely. Then {a.he} left the room and came back.','full right pan_left A,machine','A pat machine @nicely; A walk left @left; A walk machine @came; A look machine @back',who='A - item:none'),
      S(6,f'sad: After a week, {a.he} owned the quietest failure in town.','full low push A,machine','A look machine +.1; A face sad @failure; A sit @failure'),
      S(1,f'tense: {b} came to complain about the noise. ~ {b} came to complain.','full front pan_right B,A','B walk (-.35,.1) +0; B stomp @complain; A look B +.4; A face worried @complain; B face angry +0',who='B (-1.8,.1) angry',snd='thud @complain'),
      S(8,f'playful: {b} had prepared a speech.|deadpan: It was mostly the word honestly.','close left push B','B talk +.1; B point machine @speech; B stomp @honestly'),
      S(2,f'hushed: There was no noise. {b} stood in it.','medium right push B,machine','B look machine +.1; B face curious @noise; B face calm @stood; B lean @stood'),
      S(1,f'warm: Then {b} sat down. ~ {b} sat down instead.','full left hold B,machine','B sit @sat; B face calm @sat; A look B @sat; A gag question @down',cover=1),
      S(4,f"warm: Nobody else in {b.his} day was making nothing.",'close front push B','B sit +0; B face calm +0; B look up @nobody; B nod @nothing'),
      S(6,f'B/warm: Could it do that again tomorrow?','medium front hold B,A','B sit +0; B look A +0; A recoil @again; A look machine @tomorrow'),
      S(3,f'curious: {a} was about to apologise.|hushed: {a.He} listened to it instead.','close right push A,machine','A talk +.1; A look machine @listened; A lean @listened; A face wonder @instead'),
      S(5,'tense: Everything else in there ticked, or hummed, or needed something.','wide front orbit_left A,B','B sit +0; A look left @ticked; A look right @hummed; A look down @needed'),
      S(8,'warm: This needed nothing. It was very good at it.','medium low push machine,A','machine blink slow +.1; A pat machine @nothing; A face happy @good'),
      S(2,f'proud: So {a.he} put up a sign.','full front push A,sign','A walk (.2,-.05) +0; sign pop @sign; fx puff sign @sign; A point sign @sign +.3',add=dict(sign=P('sign',(-.5,-.75),text='DOES NOTHING',scale=.9,state='hidden')),snd='pop @sign'),
      S(4,'deadpan: Business has been slow ever since.|playful: That is the point.','medium left hold A,sign','A look sign +.1; A look camera @slow; A nod @point; A face smug @point'),
      S(9,f'warm: The next day, {b} brought {b.his} own chair.','full right pan_right B,chair','B push chair enter=left +0; A look B +.5; A wave @own',later=1,who='A (.75,-.1); B (-1.5,.4) happy',add=dict(chair=P('chair',(-.45,.05)))),
      S(7,f'proud: {a} wrote down every setting, so nobody could improve it.','close left push A','A hold pencil +0; A look machine @setting; A nod @nobody; A face determined @improve',who='A (.75,-.1)'),
      S(1,f'warm: Then {a} switched it on, and did nothing too. ~ Then {a} joined in.','full front pull A,B,machine','B sit +0; B sleep +.4; A sit @too; machine blink slow +.2; A sleep @too +.7; A gag zzz @too +1.1',who='A (.6,-.05) calm item:none; B (-.3,.15) calm',snd='buzz +.3')])

@story('teastain',dict(ship=['day','dawn','dusk']),[R('The captain','brave, sentimental, holds a cup badly',hat=['captain'],title='Captain'),R('The first mate','loyal, observant, bad at bad news',hat=['beanie','none'])],'ship boat sea ocean sail sailing sailor captain pirate pirates island map treasure voyage travel journey adventure explorer coffee tea cocoa stain spill mistake crew lost water cup storm')
def teastain(t):
    a,b=t.a,t.b;tea=t.pick('drink',['tea','coffee','cocoa','soup']);days=t.pick('days',['nine','twelve','eight']);kin=t.pick('kin',['mother','aunt','dentist'])
    return dict(music='grand',
     options=[('The Island That Was '+tea.title(),f"Captain {a}'s island was a {tea} stain.",'ISLAND?','It gives away the stain, so the wait is about who says it.'),('A New Island on the Map',f'Captain {a} spilled {tea} on the map.','Land ahoy, maybe','It starts with the accident itself.'),('The First Mate Knew','There was a new island on the map.','Somebody tell him' if a.he=='he' else 'Somebody say it','It is told from the side of the one who knows.')],
     premise=f'Captain {a} spills {tea} on the map and takes the stain for an island. {b} knows, and cannot find the moment to say so. {days.capitalize()} days later they arrive at nothing, and {b} has to make an island quickly.',
     beats=[('Hook',f'Captain {a} spills a cup over the map.'),('Want',f'{a} sees an island in the stain and sets sail.'),('Secret',f'{b} knows what it is and says nothing.'),('Trouble','They sail for days toward the stain.'),('Turn','They arrive. There is only sea.'),('Fix',f'{b} pushes a crate into the middle of the deck and puts a plant on it.'),('Payoff',f'{a} celebrates with another cup, and spills it on the map.')],
     action=f'Captain {a} tips a cup over a map and stares at the stain.',payoff=f'{a} holds up the map with a second fresh stain, and {b} covers {b.his} face.',muted='A spill makes the first island, and the same spill makes the second one.',promise='They reach the island on the map, one way or another.',cover=f'{a} with the map, {b} looking worried.',
     about=f'Captain {a} is sailing to an island. {b} washed the cup and knows what it really is.',tags=['cartoon','sea','shortfilm','animation'],
     scenes=[
      S(1,f'curious: {t.hook}','medium front push A','A look down +.1; A wobble +.2; fx splash A +.7; A recoil +.8; A hold map +1.4; A look down +1.6',who='A (.35,.1) happy item:cup',snd='splash +.7'),
      S(4,f'excited: {a} did not see a spill. {a.He} saw land.','close left push A','A hold map +0; A look down +.1; A face wonder @saw; A gag exclaim @land; text label A "LAND?" @land',who='A - item:map'),
      S(1,f'proud: {a} set sail at once. ~ {a} sailed there.','full right pan_right A','A run wheel +0; A point right @once; A face determined @once',snd='whoosh +.5'),
      S(2,f'hushed: {b} knew. {b} had washed that cup. ~ {b} knew.','close front push B','B look A +.1; B gag sweat @knew; B look camera @cup',who='B (-.5,.2) worried'),
      S(3,f'deadpan: {b.He} planned to mention it after lunch.','medium left hold B,A','B look A +.1; B think @mention; B nod @lunch'),
      S(5,f'playful: That was {days} days ago. There had been several lunches.','full front pan_left B,A','B look camera +.1; B hold cup @days; B shrug @several; A look right +.2',later=1),
      S(6,f'proud: {a} named the island after {a.his} {kin}.|playful: {a.He} practised the speech.','medium low push A','A look right +0; A raise @named; A talk @practised; B facepalm @speech',who='A - item:map; B - item:none'),
      S(9,f'tense: {b} wrote the truth down, and dropped it overboard.','full left hold B','B walk (-1.7,.3) +0; B hold envelope +.1; B drop @dropped; fx splash (-2.6,.2,.4) @overboard; B look left @overboard',snd='splash @overboard'),
      S(7,'tense: There was a storm.|proud: They steered straight for the stain.','full front handheld A,B','A wobble +.1; B cower @storm; A point right @straight; A face determined @straight; fx flash (.0,3,-2) @storm',later=1,light='storm',fx='rain',who='A wheel determined item:none; B (-.4,.1) worried',snd='rumble @storm'),
      S(8,f'deadpan: The stain did not get any closer. {b} had expected that.','close right push B','B look A +.1; B face deadpan +.2; B shake @closer; B nod @expected'),
      S(8,f'playful: {b} tried to wipe it off the map one night.|deadpan: Now the island had a bay.','close left push B','B hold map +0; B look down @wipe; B shiver @night; B facepalm @bay',light='$',fx='',later=1,who='B (-.5,.2) worried item:map; A wheel item:none'),
      S(9,f'warm: Every evening, {a} raised a cup to the island.|playful: {b} moved the map a little further away.','medium right pan_left A,B','A hold cup +0; A raise @raised; B look A +.2; B hold map @map; B walk (-1.1,.1) @further'),
      S(1,'excited: Then they arrived. ~','wide front pull A,B','A run (.3,.7) +0; A look right +.6; A raise @arrived; B walk (-.45,.35) +.2',later=1,light='$',fx='',who='A wheel joy item:map; B (-.6,-.1) worried'),
      S(1,'hushed: There was nothing there. ~ There was only sea.','full left push A,B','A look left +.1; A look right +.7; A face sad @nothing; B look down @there'),
      S(3,f'tense: {b} opened {b.his} mouth. {b.He} had {days} days of words in it.','close front push B','B look A +.1; B talk @mouth; B gag dots @words; A look B @days'),
      S(4,f'sad: {a} looked at the map again. It smelled of {tea}.','medium right push A',f'A hold map +0; A look down @looked; A lean @smelled; A face deadpan @{tea}'),
      S(6,'hushed: Nobody spoke for a while. The sea was polite about it.','wide low hold A,B','A look down +.1; B look A @while; B look away @polite'),
      S(2,f'curious: So {b} fetched a crate and a plant. ~ {b} fetched a crate.','full front pan_right B,crate','B push box enter=left +0; plant pop @plant; A look box +.8; A face curious +.8',who='A (.75,.3) sad item:map; B (-1.6,.4)',add=dict(box=P('crate',(-.05,.15)),plant=P('plant',(-.05,.52,.15),scale=.75,state='hidden')),snd='pop @plant',alias=dict(crate='box'),cover=1),
      S(2,f'warm: It was a small island. It was on board.|proud: They named it.','medium front push A,box','A walk (.6,.2) +0; A hold flag @board; A raise @named; B clap @named; A face joy @named',who='B (-.75,.2) happy',put=dict(plant=dict(state='on')),music='swell'),
      S(7,'proud: It had one tree, and excellent views.','close left orbit_right box,B','B point plant @tree; plant bounce @tree; B look left @views; A nod @views',put=dict(plant=dict(state='on'))),
      S(8,f'playful: The {kin} was very moved, by post.','full right hold A,B','A nod +.1; A talk @moved; B nod @post',who='A - item:none'),
      S(1,f'playful: {a} celebrated with {tea}. Now there were two. ~ {"Then "+a.name+" spilled more" if "coffee" in t.hook or "tea" in t.hook or "cocoa" in t.hook else "The island was "+tea}.','medium front push A,B','A hold cup +0; A celebrate +.2; fx splash A +1.3; A hold map +1.8; text label A "ISLAND 2" +2; A gag exclaim +2.2; B facepalm +2.2; A face wonder +1.9',who='A (.6,.2) joy; B (-.75,.2) happy',put=dict(plant=dict(state='on')),snd='splash +1.3',seconds=4)])

@story('shade',dict(desert=['day']),[R('Sells shade','patient, proud of the shop'),R('Sells lamps','optimistic, bad at timing')],'desert shop store sell selling seller business customer customers money price sun hot heat summer shade umbrella lamp lamps light night partner partners rival rivals trade market work')
def shade(t):
    a,b=t.a,t.b;miles=t.pick('miles',['ninety','forty','sixty']);new=t.pick('new',['OPEN DAY AND NIGHT','SHADE AND LIGHT','ALWAYS OPEN']);um=P('umbrella',(-.55,-.35),scale=1.55,color=t.pick('cloth',['#d9584a','#3f7f9a','#7a4f9c']))
    return dict(music='playful',
     options=[('Shade for Sale',f'{a} sold shade in the desert.','SHADE','It is the shop sign, and the shop is the story.'),('The Slowest Shop in the Desert','Business was slow at the shade shop.','No customers yet','It opens on the empty shop.'),('She Sold Lamps at Noon' if b.he=='she' else 'He Sold Lamps at Noon' if b.he=='he' else 'Lamps for Sale, at Noon','One umbrella. One sign. No customers.','Lamps? At noon?','It leads with the arrival of the wrong customer.')],
     premise=f'{a} sells shade under one umbrella in an empty desert. The first visitor in years is {b}, who sells lamps, at noon. Neither can use what the other has, until the sun goes down.',
     beats=[('Hook',f'{a} waits for customers under one umbrella in an empty desert.'),('Arrival',f'{b} walks up with a lamp.'),('Trouble','It is noon. Nobody needs a lamp, and nobody can pay for shade.'),('Kindness',f'{b} sits at the edge of the shade, and {a} pretends not to see.','pretended'),('Turn','Night falls, and shade is worth nothing.'),('Payoff',f'{b} lights the lamp under the umbrella and they change the sign.')],
     action=f'{a} stands under an umbrella in an empty desert, next to a sign that says SHADE.',payoff=f'At night the umbrella glows like a lamp in the empty desert, with {a} and {b} under it and a new sign: {new}.',muted='By day the umbrella works and the lamp does not. By night it is the other way round, and the sign changes.',promise='The slowest shop in the desert finds a way to stay open.',cover=f'{a} and {b} under the glowing umbrella.',
     about=f'{a} sells shade. {b} sells lamps. They meet at noon.',tags=['cartoon','desert','shortfilm','deadpan'],
     scenes=[
      S(1,f'curious: {t.hook}','full front push A,sign','A look left +.1; A look right +.8; A wave +1.3',who='A (-.45,.15) happy',add=dict(umbrella=um,sign=P('sign',(-1.3,.05),text='SHADE',scale=.85))),
      S(4,'proud: It was a good shop. It was cool, and tidy, and empty.','wide left pan_right A,umbrella','A pat sign +.1; A look up @cool; A shrug @empty',who='A (-.75,.2)'),
      S(6,f'deadpan: The nearest customer lived {miles} miles away.','wide low push A','A look right +.1; A raise @nearest; A wave @miles',who='A (-.45,.15)'),
      S(5,'playful: The cactus had been offered a discount.|deadpan: It was thinking about it.','medium right push A,cactus','A look cactus +.1; A point cactus @discount; cactus shake @thinking; A nod @thinking'),
      S(8,f'playful: {a} swept the sand off the sand.','close front hold A','A look down +0; A stomp +.1; fx puff A @sand; A nod @off'),
      S(1,f'excited: On Tuesday, somebody came. ~ Then {b} came.','full front pan_left B,A','B walk (.8,.2) +0; A look B +.4; A hop @came; A face joy +.5',who='B (2.3,.4) happy item:lantern'),
      S(1,f'deadpan: {b} sold lamps. It was noon. ~ {b} sold lamps.','medium left push B','B hold lantern +0; B raise +.2; A look sky @noon; B look sky @noon; B face worried @noon',cover=1),
      S(3,f'deadpan: {a} did not need a lamp.|sad: {b} could not pay for shade.','full right hold A,B','A shake @need; B look umbrella @pay; B shrug @shade; A face sad @shade'),
      S(5,"playful: They admired each other's prices.",'close front pan_right A,B','A look B +.1; A nod @admired; B nod @prices'),
      S(6,f'playful: So {b} sat at the very edge of the shade, where it is free.','full left push B,A','B walk (.3,.35) +0; B sit @sat; B look A @free; A look B @edge',who='B - item:none'),
      S(7,f'warm: {a} pretended not to see. {a.He} tilted the umbrella a little.','medium front hold A,B','B sit +0; A look away +.1; umbrella tilt @tilted; B look up @tilted; B face happy @little',snd='creak @tilted'),
      S(8,'warm: It was the closest either of them had come to a sale.','close right push B,A','B sit +0; A look B +.1; B look A @closest; A face calm @sale'),
      S(9,f'curious: {b} asked if it got busy later.|deadpan: {a} said it got dark.','medium low hold A,B','B sit +0; B talk @asked; A look sky @said; A nod @dark'),
      S(1,'hushed: Then the sun went down. ~ Night came.','wide front pull A,B','A look sky +.1; B look sky +.2; A shiver +.9; A face worried +.9',later=1,light='night',who='A (-.45,.15) calm; B (.3,.35) calm item:none'),
      S(2,'sad: Nobody buys shade at night.','medium right push A,umbrella','A look umbrella +.1; A face sad @shade; A shrug @night'),
      S(2,f'warm: {b} lit one lamp, and put it under the umbrella. ~ {b} lit a lamp.','full front push B,A,lamp','B crouch @lit; lamp pop @lamp; lamp on @lamp; A look lamp @lamp +.2; A face wonder @lamp +.3',add=dict(lamp=P('lantern',(-.02,.3),state='hidden',scale=1.2)),snd='click @lamp'),
      S(4,'warm: It lit the two of them, and the sign, and most of the cactus.','wide left orbit_right A,B','A look B @two; B look sign @sign; A look cactus @cactus; B face happy @most',put=dict(lamp=dict(state='on'))),
      S(8,'playful: Some small lights flew in, just to look around.','medium front push lamp,B','B look up +.1; A look right @flew; B point (.6,1.6,.4) @lights; A nod @look',fx='fireflies',put=dict(lamp=dict(state='on'))),
      S(7,'hushed: They watched the road. There was no road, so they watched that.','full low hold A,B','A sit +0; B sit +0; A look right @road; B look right @no; A look B @that',put=dict(lamp=dict(state='on'))),
      S(6,'proud: For the first time, the shop could be seen from far away.','wide front pull A,B,umbrella','A look right +.1; A face joy @seen; B hop @seen; A raise @far',put=dict(lamp=dict(state='on'))),
      S(1,'warm: So they changed the sign.','full front pull A,B,signb','sign hide +.1; signb pop +.35; fx puff signb +.35; A look signb +.6; B clap +1; A face joy +.8; A celebrate +1.6',who='A (-.45,.15); B (.45,.35)',put=dict(lamp=dict(state='on')),add=dict(signb=P('sign',(-1.3,.05),text=new,scale=.95,state='hidden')),snd='pop +.35')])

@story('shyplant',dict(lab=['cool','day'],bedroom=['day','warm'],workshop=['day','warm']),[R('Keeps one plant','impatient, tender, talks to things')],'plant plants garden gardener grow growing flower seed tree nature green patience watch watching look shy secret biology leaf leaves water pot home')
def shyplant(t):
    a=t.a;days=t.pick('days',['nine','six','twelve']);topic=t.pick('book',['taller plants','famous trees','ladders']);pot=P('plant',(.3,-.3),full=1.9,color=t.pick('pot',['#cf6d45','#4a78c8','#e0a23b']));hide='button hidden' if t.set=='lab' else '';spot='A (-.4,.25)'
    return dict(music='curious',
     options=[('It Only Grew When Nobody Looked',f'The plant only grew when nobody looked.','Do not look','It states the rule, and then the film plays with it.'),(f'{a} and the Shy Plant',f'{a} had a plant that would not grow.','The shy plant','It names the two characters.'),('Look Away for One Second','The plant was waiting for a private moment.','Look away','It asks the viewer to do what the story needs.')],
     premise=f"{a} wants to see {a.his} plant grow and stares at it for {days} days. It only grows when {a.he} looks away. So {a} has to turn round, keep talking and trust the leaves.",
     beats=[('Hook',f'{a} stares at a small pot plant. It does nothing.'),('Try',f'{a} gives it water, compliments and a book.','compliments'),('Turn',f'{a} looks away for a moment and the plant shoots up.'),('Trouble','Every time the plant is watched, it stops.'),('Trust',f'{a} turns away on purpose and talks about the day.'),('Payoff',f'The big plant reaches over and pats {a} on the shoulder.')],
     action=f'{a} stares hard at a small pot plant from very close up.',payoff=f'{a} faces us and smiles, and behind {a.him} the plant is huge and leans in like a friend.',muted=f'The plant grows only in the moments when {a} looks away.',promise='We see the plant grow, even if it would rather we did not.',cover=f'{a} looks at us while the plant towers behind.',
     about=f'{a} has watched a plant for {days} days. The plant has noticed.',tags=['cartoon','plants','shortfilm','cozy'],
     scenes=[
      S(1,f'curious: {t.hook}','full front push A,pot','A lean +.1; A look pot +0; A crouch +1.2; A gag dots +1.6',who=spot+' curious',state=hide,add=dict(pot=pot)),
      S(2,f'deadpan: {a} had been watching it for days.|deadpan: It did nothing.','close left push A,pot','A look pot +0; A think @watching; A face tired @nothing'),
      S(4,f'warm: {a.He} gave it water. {a.He} gave it compliments.','medium right hold A,pot','A hold bucket +0; A lean @water; fx splash pot @water; A drop @compliments; A pat pot @compliments',snd='splash @water'),
      S(6,f'warm: {a.He} read to it, from a book about {topic}.','medium front push A,pot',f'A sit +0; A hold book +0; A look down @read; A look pot @{t.first(topic)}'),
      S(8,f'playful: {a.He} measured it twice.|deadpan: It was still the size of a plant.','close low push pot,A','A lean +.1; A look pot @measured; A shake @still; A shrug @size',who=spot+' item:none'),
      S(8,f'playful: {a.He} sang. It is possible that the plant shrank.','full left orbit_right A,pot','A raise +.1; A gag note @sang; A celebrate @sang; pot shake @shrank'),
      S(1,f'curious: Then {a} looked away for a second. ~ {a} looked away.','full front hold A,pot','A turn camera @looked; A look left @looked; pot grow @away +.2; A gag note @away',who=spot+' item:none',snd='boing @away +.2'),
      S(1,f'startled: When {a.he} looked back, it was bigger. ~ It grew.','medium right snap A,pot','A look pot +.3; A recoil +.45; A face surprised +.45; A gag question +1'),
      S(9,f'playful: {a.He} wrote this down.|deadpan: The plant pretended to be furniture.','close front hold A,pot','A hold pencil +0; A look down @wrote; A look pot @pretended; A face curious @furniture'),
      S(3,f'tense: {a.He} looked. It stopped.|playful: {a.He} looked away. It did not.','full left push A,pot','A look pot +.1; A turn camera @away; A look left @away; pot grow @did; A gag exclaim @did +.4',who=spot+' item:none',snd='boing @did'),
      S(6,'deadpan: This went on until Thursday.','wide front pan_left A,pot','A look pot +.1; A turn camera +.7; A look pot @thursday; A face tired @thursday'),
      S(5,f'playful: {a.He} tried to look casually. The plant knew.','close right push A','A look camera +0; A gag note @casually; A look pot @plant; A gag sweat @knew'),
      S(7,f'tense: {a.He} tried one eye.|playful: {a.He} tried a very quiet magnifying glass.','medium low hold A,pot','A lean +.1; A hold magnifier @magnifying; A crouch @quiet; pot shake @glass'),
      S(2,f'tense: So {a.he} made a hard decision, and turned around. ~ So {a.he} turned around.','full front push A,pot','A face determined +0; A look pot +.1; A turn camera @turned; A look camera @turned; pot grow @around +.3',who='A (-.45,.45) item:none',snd='creak @around +.3'),
      S(4,f'tense: {a.He} heard leaves. {a.He} did not look.|sad: It was awful.','close front push A','A look camera +0; A shiver @leaves; A gag sweat @look; A face worried @awful'),
      S(9,'playful: Something creaked. Something rustled. Something was showing off.','full low push pot,A','A look camera +0; pot shake @creaked; pot shake @rustled; pot bounce @showing; A cower @rustled',snd='creak @creaked; rattle @rustled'),
      S(3,f'warm: {a.He} told it about {a.his} day instead.','medium left hold A,pot','A look camera +0; A talk +.1; A shrug @day; A face calm @instead'),
      S(9,'playful: It was a long day. It had a part two.','close right push A','A look camera +0; A talk @long; A raise @part; A look down @two'),
      S(7,f'hushed: Nobody had asked about {a.his} day in a while.|playful: The plant had not asked either.','medium front push A','A look down @asked; A face sad @while; A shrug @plant; A look camera @either'),
      S(1,f'warm: Then a leaf patted {a.him} on the shoulder. ~ It patted {a.his} shoulder.','full front push A,pot','A look camera +0; pot tilt @patted; A recoil @patted; A face surprised @patted; A face love @shoulder',who='A (-.35,.3) calm',cover=1,snd='pop @patted'),
      S(2,f'hushed: {a.He} did not turn around.','medium front push A,pot','A look camera +0; A face happy +.3; pot bounce @turn; A gag heart @around; pot shake +2.2',who='A (-.35,.3) happy',seconds=3.6)])

@story('balloon',dict(porch=['day','dusk'],bedroom=['day','warm'],meadow=['day','dawn']),[R('Lives alone, mostly','reserved, loyal, a creature of habit')],'balloon balloons friend friendship lonely alone goodbye loss party birthday gift ageing aging old air float floating fly week monday friday time tired guest visitor child children height short tall')
def balloon(t):
    a=t.a;col=t.pick('colour',['red','yellow','blue','green']);h=t.high;top,eye,low=h*1.18+.28,max(.62,h*.8),max(.45,h*.42);z=.88 if h<1 else 1.0;B=lambda c,x=.55,zz=0:(x,c-1.5*z,zz);say='floor' if t.set!='meadow' else 'grass';noun=t.pick('meal',['soup','pancake','biscuit'])
    bal=lambda c,**k:dict(balloon=dict(at=B(c),**k))
    return dict(music='tender',
     options=[(f'The {col.title()} Balloon Came to Stay',f'A {col} balloon came to stay with {a}.','It came to stay','It treats the balloon as a guest, and so does the film.'),('Eye to Eye on Wednesday',f'Nobody had invited the {col} balloon.','Eye to eye','It points at the quiet middle of the story.'),('Above Him Again' if a.he=='he' else 'Above Her Again' if a.he=='she' else 'Above It All Again',f'A {col} balloon moved in with {a}.','One week','It hints at the last image without explaining it.')],
     premise=f'A {col} balloon drifts in and stays with {a}. Every day it floats a little lower: above {a.him}, then eye to eye, then near the {say}. {a} cannot lift it back up, so {a.he} finds another way to look up at it.',
     beats=[('Hook',f'A {col} balloon drifts in and stops above {a}.'),('Company',f'{a} puts up a FOUND sign. Nobody comes.','sign'),('Friends',f'{a} talks to the balloon and it nods along.','nodded'),('Trouble','By the middle of the week they are eye to eye.'),('Worse',f'By Friday {a} is looking down at it.'),('Payoff',f'{a} lies down on the {say}, and the balloon is above {a.him} again.')],
     action=f'A {col} balloon drifts in from the side and stops right above {a}.',payoff=f'{a} lies on the {say} and looks up at the low balloon, which is above {a.him} again.',muted=f'The balloon sinks from scene to scene, until {a} lies down to be under it.',promise=f'{a} and the balloon end the way they began.',cover=f'{a} and the {col} balloon, eye to eye.',
     about=f'A {col} balloon comes to stay with {a} for a week. It gets a little lower every day.',tags=['cartoon','balloon','shortfilm','tender'],
     scenes=[
      S(1,f'curious: {t.hook}','full front push A,balloon',f'balloon move {B(top)} for=1.4 +0; A look balloon +.3; A gag question +1.6',who='A (-.1,.1) curious',add=dict(balloon=P('balloon',B(top+.4,2.1),scale=z,color=RED[col]))),
      S(4,f'warm: {a} put up a sign. Found, one balloon.','full left hold A,sign','A look sign +.1; sign pop @sign; fx puff sign @sign; A nod @balloon',add=dict(sign=P('sign',(-.95,-.45),text='FOUND 1 BALLOON',scale=.8,state='hidden')),snd='pop @sign'),
      S(5,'deadpan: Nobody came. The balloon seemed fine with that.','wide front pan_right A,balloon','A look left +.1; A look right @nobody; balloon bounce @fine; A shrug @fine'),
      S(2,f"warm: On Monday, it floated above {a}'s head.",'medium low tilt_up A,balloon','A look balloon +.1; balloon bounce @floated; A face happy @above'),
      S(6,f'playful: It nodded at everything {a.he} said.','close right push A,balloon','A talk +.1; balloon bounce @nodded; balloon bounce @said; A nod @said'),
      S(7,f'playful: {a} told it about work.|deadpan: It was a very good listener, or a balloon.','medium front orbit_left A,balloon','A talk @told; A look balloon @work; balloon bounce @listener; A look camera @balloon'),
      S(8,f'warm: On Tuesday, it came along for a walk, there and back.','wide right pan_left A,balloon',f'A walk (-.75,.1) +0; balloon move {B(top*.93,-.2)} for=1.3 +.1; A walk (-.1,.1) @there; balloon move {B(top*.93)} for=1.3 @there',later=1),
      S(7,'warm: In the evenings, they sat in silence.|playful: The balloon was better at it.','full front push A,balloon','A sit +0; A look balloon @silence; A look camera @better; balloon bounce @balloon'),
      S(9,f'playful: {a} read to it. It liked the short words.','close left push A,balloon','A hold book +0; A look down @read; balloon bounce @liked; A nod @short'),
      S(1,f'hushed: On Wednesday, it looked {a.him} in the eye. ~ Wednesday, they were level.','close front push A,balloon','A look balloon +.1; A recoil +.5; balloon bounce +1; A face curious +.5',later=1,who='A (-.1,.1) calm',put=bal(eye),cover=1),
      S(5,f'hushed: {a} did not mention it. Neither of them did.','medium left hold A,balloon','A look camera +.1; A look balloon @neither; A gag dots @did'),
      S(6,f'playful: {a.He} stood up straighter.|warm: The balloon did not take it personally.','full low push A,balloon','A hop @straighter; A face determined +.1; balloon bounce @personally; A look balloon @balloon'),
      S(9,f'deadpan: On Thursday, it was exactly at {noun} height.','close right push balloon,A',f'A hold cup +0; A look balloon @thursday; balloon bounce @{noun}',later=1,put=bal((eye+low)/2)),
      S(8,f'warm: {a.He} blew at it, from underneath.|sad: It was very polite about it.','medium front hold A,balloon','A crouch +.1; A lean @blew; balloon rise hi=.15 @blew; A look balloon @polite',who='A - item:none'),
      S(1,f'sad: By Friday, {a.he} {a.was} looking down. ~ Friday, {a.he} looked down.','full front push A,balloon','A look balloon +.1; A face sad @looking; balloon bounce @down',later=1,who='A (-.1,.1) worried item:none',put=bal(low)),
      S(3,'sad: The string lay in a heap. It had nothing left to hold.','close left push balloon','A look down +.1; balloon bounce @heap; A shake @nothing'),
      S(7,f'sad: It was tired. {a} knew the feeling.','medium right hold A,balloon','A look balloon +.1; A crouch @tired; A face tired @feeling'),
      S(6,f'tense: {a} held it up for a while. It got heavier, somehow.','full low push A,balloon','A raise for=2.6 +.1; balloon rise hi=.45 @held; A shiver @heavier; A gag sweat @heavier'),
      S(9,f'warm: {a.He} took the sign away. This was between them now.','full left pan_left A,sign','A walk (-.35,-.05) +0; sign hide @sign; fx puff sign @sign; A look balloon @between',put=dict(sign=dict(state='on'))),
      S(4,f'curious: A balloon does not go up twice.|hushed: {a} thought about that.','close front push A','A look balloon +.1; A think @thought; A look up @that; A gag idea @that',who='A (.1,.1)'),
      S(1,f'warm: So {a} lay down. ~ So {a} lay down.|warm: And it was above {a.him} again. ~','full front pull A,balloon',f'A look balloon +0; A fall @lay; balloon move {B(max(.78,low+.22),.1-h*.62,.05)} for=1.2 @lay +.3; A look up @lay +.35; A face happy @above; balloon bounce @again; balloon bounce @again +1.3',who='A (.1,.1) calm item:none',put=dict(sign=dict(state='hidden')),seconds=4.6)])

@story('neareststar',dict(meadow=['night'],desert=['night']),[R('Watches one star','devoted, hopeful, easily moved'),R('The star, more or less','bright, punctual, very small','bug'),R('A professor of stars','exact, tired, kind in the end',title='Professor',extra=['glasses'])],'star stars sky telescope astronomy astronomer night space science scientist professor discovery wish firefly glow bug insect love wave dream galaxy planet universe moon light')
def neareststar(t):
    a,b,c=t.a,t.b,t.c;yr=t.pick('time',['a year','a whole winter','two summers']);town=t.pick('who',['everyone','the academy','the newspaper'])
    lens='(.42,1.42,.22)'
    return dict(music='tender',
     options=[('The Closest Star Ever Found',f'{a} had found a star of {a.his} own.','The closest star','It is true by the end, in a way nobody expects.'),('Waving at a Star',f'Every night, {a} waved at one star.','It waved back','It starts with the odd habit and pays it off.'),('Something Is Wrong With This Star','Nobody else could see this star.','Which star?','It asks why only one person can see it.')],
     premise=f'{a} waves at the same bright star every night and finally tells {town}. Professor {c} comes to check, and finds it sitting on the end of the telescope. It is a small glowing bug, and it has been watching {a} too.',
     beats=[('Hook',f'{a} looks through a telescope and waves at the sky.'),('Want',f'{a} wants somebody to believe in the star.'),('Trouble',f'Professor {c} arrives to check.'),('Turn','The star is a small glowing bug on the end of the telescope.'),('Low point',f'{a} thinks about all that waving.','waving'),('Payoff',f'{a} waves anyway, and the bug blinks back.')],
     action=f'{a} looks into a telescope, then waves at the night sky.',payoff=f'{a} and the glowing bug face each other over the telescope, and it blinks back.',muted=f'The star in the telescope turns out to be a bug on the lens, and it answers the wave.',promise=f'The star answers {a}.',cover='The glowing bug on the end of the telescope.',
     about=f'{a} has been waving at one star for {yr}. Professor {c} has come to look at it.',tags=['cartoon','stars','shortfilm','cozy'],
     scenes=[
      S(1,f'hushed: {t.hook}','full front push A,scope','A lean +0; A touch scope +.2; A look sky +1; A wave +1.2; A face happy +1.2',who='A (-.6,.2) calm',add=dict(scope=P('telescope',(.05,.1)))),
      S(3,f'warm: {a} had watched it for {yr}.|proud: It was bright, and very punctual.','medium left hold A,scope','A touch scope +.1; A look scope +.1; A nod @bright; A look sky @punctual'),
      S(4,f'playful: It twinkled whenever {a.he} coughed.|warm: {a.He} took this as friendship.','close right push A','A wobble @coughed; A look sky @coughed; A gag heart @friendship; A face love @friendship'),
      S(5,'proud: It had never missed a night.|deadpan: That should have been a clue.','wide low push A,scope','A look sky +.1; A raise @never; A look camera @clue; A shrug @clue'),
      S(7,f'warm: {a.He} kept a cup of cocoa ready, in case it dropped by.','medium front pan_right A','A hold cup +0; A look sky @cocoa; A raise @case'),
      S(9,f'playful: {a.He} had drawn it forty times. It came out a bit round.','close left push A','A hold pencil +0; A look down @drawn; A shrug @round; A look sky @round'),
      S(2,f'excited: So {a} told {town}. ~ {a} told {town}.','full front snap A','A celebrate +.1; A talk @told; A gag exclaim @told',who='A (-.6,.2) joy item:none'),
      S(2,f'curious: Professor {c} came to check. ~ {c} came to check.','full right pan_left C,A','C walk (.95,.3) +0; A look C +.4; A wave @came; C look scope @check',who='C (2.2,.4) deadpan'),
      S(6,f'curious: {c} asked for its name.|playful: {a} said they were not that close yet.','medium front hold A,C','C talk +.1; C look A @asked; A look down @not; A gag sweat @close'),
      S(9,f'proud: {c} had forty years of training.|deadpan: None of it covered this.','close low push C','C look sky +.1; C raise @forty; C think @covered; C face tired @this'),
      S(3,f'tense: {c} cleaned the lens. The star moved over.','close front push C,scope','C touch scope @cleaned; C lean @cleaned; C recoil @moved; C face surprised @moved',who='C (.85,.3)'),
      S(1,'hushed: The star was sitting on the glass. ~ It was sitting on the lens.','macro front push B','B look camera +.3; B blink slow @sitting; B gag exclaim +1.1; A recoil +.9',who=f'B {lens} worried glow:on; A (-.6,.2) surprised',cover=1,snd='chime +.2'),
      S(5,'playful: It was very small, for a star.','medium left push B,C','C lean +.1; C look B +.1; B wobble @small; C gag dots @star'),
      S(2,f'warm: It had always thought {a} was a moon.','close right push B,A','B look A +.1; A look B +.2; B gag heart @moon; A face surprised @moon'),
      S(4,f'sad: Nobody spoke. That is a lot of waving to think about.','full front hold A,B,C','A look down +.1; A face sad @waving; C look A @lot; C look down @think'),
      S(7,f'curious: {c} asked it a few questions.|playful: It blinked at every one.','medium front orbit_right C,B','C talk +.1; C look B +0; B blink reply @blinked; C nod @every'),
      S(6,f'warm: Then {c} put the notebook away. Some things are bad for science.','close left push C','C hold book +0; C drop @away; C look A @things; C face calm @science'),
      S(8,f'playful: {c} moved the chart a little. The sky had one more.','full low hold C,A','C hold map +0; C look sky @sky; C nod @more; A look C @chart',who='C - item:none'),
      S(1,f'warm: {a} waved anyway.','medium right push A,B','A look B +0; A wave @waved; A face happy @anyway; B look A +.2',who=f'A (-.6,.2) calm; B {lens}'),
      S(1,'warm: It was still the closest star anybody had found. ~ It blinked back.','close front push B,A','A look B +0; B on +0; B blink reply @closest; B hop @star; A face love @found; A gag heart @found; B blink slow @found +1',who='C - item:none',seconds=3.8)])

@story('streetlamp',dict(street=['night']),[R('Applies for the job of street lamp','small, serious, very proud','bug'),R('Lives at number nine','clumsy, polite'),R('Lives next door','reserved, funny once you know them')],'lamp street light lights firefly bug insect moth night dark town city small tiny job work neighbour neighbor neighbours neighbors broken repair community glow road walk')
def streetlamp(t):
    a,b,c=t.a,t.b,t.c;yrs=t.pick('years',['eleven','six','nine']);part=t.pick('part',['knee','roof','sister','boiler'])
    return dict(music='tender',
     options=[('The Smallest Street Lamp',f'The street lamp stopped on a Monday.','Smallest lamp','It names the smallest worker in the street.'),('A Firefly Takes the Night Shift',f'{a} applied to be a street lamp.','Night shift','It leads with the job.'),('Nobody Reported the Lamp','The lamp went out without a word.','Leave it broken','It asks why a town would like a broken lamp.')],
     premise=f'The street lamp breaks and {a}, a firefly, takes over. The light is so small that {b} and {c} have to stand close together to see, and they start to talk. Then the real lamp is repaired.',
     beats=[('Hook','The street lamp flickers and goes dark.'),('Want',f'{a} flies up and takes the job.'),('Trouble',f'The light is tiny, and {b} walks into the bench.','bench'),('Turn',f'{b} and {c} have to stand close, so they talk.'),('Worse','The real lamp is repaired and everybody starts to go home.'),('Payoff',f'The lamp goes out again. They come back to {a}, and nobody reports it.')],
     action='A street lamp flickers and goes dark while a tiny firefly watches.',payoff=f'Under the dead street lamp, {b} and {c} stand close together in the small glow of {a}.',muted='A big light sends people home. A small light brings them together.',promise='The street decides which lamp it wants.',cover=f'{a} glowing beside the dark street lamp.',
     about=f'The street lamp is broken. {a} is one inch tall and would like the job.',tags=['cartoon','firefly','shortfilm','cozy'],
     scenes=[
      S(1,f'curious: {t.hook}','wide front push street_lamp,A','street_lamp flicker +.1; street_lamp off +1.2; A look street_lamp +.2; A gag exclaim +1.4',who='A (.55,1.5,.4) curious glow:slow',state='street_lamp on',snd='buzz +.1; zap +1.2'),
      S(1,f'proud: {a} took the job. ~ {a} took over.','medium low push A','A fly (.7,1.75,.35) +0; A on @took; A face determined @took; fx sparkle A @took',state='street_lamp off'),
      S(3,'deadpan: It was a small light.|deadpan: It was a large street.','wide right pull A','A on +0; A look left @small; A look right @large; A wobble @street'),
      S(4,f'proud: {a} started at dusk, with no breaks and no ladder.','close front hold A','A on +0; A nod @dusk; A shake @breaks; A look down @ladder'),
      S(8,'playful: There was no uniform. It was mostly attitude.','close left push A','A on +0; A face smug @uniform; A spin @attitude'),
      S(2,f'startled: {b} walked into the bench. ~ {b} hit the bench.','full front pan_left B,bench','B walk (-1.05,-.15) +0; bench shake @bench; B recoil @bench +.1; B face surprised @bench; A look B @bench',who='B (.4,.5) calm',snd='thud @bench'),
      S(5,f'playful: {b} apologised to the bench.|curious: Then {b.he} came closer, to see.','medium right hold B,A','B nod @apologised; B look A @then; B walk (.2,.35) @came'),
      S(7,f'tense: {a} tried to look taller. That is hard to do in the air.','close low push A','A fly (.7,1.95,.35) +0; A blink fast @taller; A fly (.7,1.75,.35) @hard; A gag sweat @air'),
      S(1,f'warm: {b} had to stand very close. ~ {b} came closer.','medium front push B,A','B walk (.35,.4) +0; B look A +.3; B face wonder @close; A blink slow @close',who='B (.0,.35) curious'),
      S(3,f'warm: So did {c}. They said good evening.','full left pan_right B,C,A','C walk (1.1,.4) +0; B look C @evening; C wave @good; B wave @evening',who='C (2.2,.5) calm'),
      S(7,f'playful: {c} had lived next door for {yrs} years.|deadpan: They had never met.','medium front hold B,C','B look C +.1; C look B @lived; B gag exclaim @never; C shrug @met'),
      S(4,'hushed: Under the old lamp, nobody had ever stopped.','wide front push B,C,street_lamp','B look street_lamp +.1; C look street_lamp @lamp; B shrug @nobody; C nod @stopped'),
      S(6,f"warm: They talked about the weather, then {b}'s {part}, then everything.",'close right orbit_left B,C',f'B talk +.1; C nod @weather; C talk @{part}; B clap @everything'),
      S(9,f'playful: {c} fetched two cups. Nobody asked from where.','medium low push B,C','C hold cup @cups; B hold cup @cups +.3; B look C @nobody; C face smug @where',snd='pop @cups'),
      S(8,f'hushed: {a} tried not to listen. {a} was at work.','close left push A','A on +0; A look away +.1; A look B @listen; A look away @work'),
      S(2,'startled: On Thursday, the lamp was repaired. ~ Then the lamp was repaired.','wide front snap street_lamp,B,C','street_lamp on @repaired; B look street_lamp @repaired; C look street_lamp @repaired; A recoil @repaired; fx flash street_lamp @repaired',later=1,who='A (.7,1.75,.35) glow:slow; B (.35,.4) calm item:none; C (1.1,.4) calm item:none',state='street_lamp off',snd='zap @repaired'),
      S(5,'deadpan: It was bright, and very professional.|sad: Everybody could see the way home.','full right pan_left B,C','B look street_lamp +.1; B nod @bright; C look right @everybody; B look left @home'),
      S(9,f'sad: {b} said, well, that is better. Nobody agreed out loud.','close front hold B,C','B talk +.1; C look down @better; B look down @nobody'),
      S(4,'sad: So they started to go home.','wide left pull B,C','B walk (-.95,.6) +.1; C walk (1.9,.7) +.1; A look B +.3; A face sad @home'),
      S(3,f'sad: {a} switched off, to be polite.','close right push A','A look street_lamp +.1; A off @off; A face sad @off; A look down @polite',who='A (.7,1.75,.35) sad glow:slow'),
      S(2,'startled: Then the lamp went out, all by itself.','full front hold street_lamp,A','street_lamp flicker +.1; street_lamp off @out; A look street_lamp +.1; A gag exclaim @out; A on @itself',who='A - glow:off',snd='buzz +.1; zap @out'),
      S(1,'warm: Nobody has reported it. ~ Nobody fixed the lamp.','full front push A,B,C','B walk (.35,.4) +0; C walk (1.1,.4) +0; A on +0; A blink slow +1.2; B look A +1; C look A +1.1; B face happy +1; C face happy +1.2',who='A (.7,1.75,.35) happy; B (-.4,.5) calm; C (1.75,.5) calm',state='street_lamp off',cover=1,seconds=3.8)])

@story('indoorrain',dict(bedroom=['night','cool']),[R('Would like to sleep','tired, fair, soft-hearted'),R('Fixes pipes','practical, thorough, seen it all',hat=['cap','hardhat'],outfit=['overalls'])],'rain weather storm cloud wet water leak plumber pipe pipes ceiling roof bedroom bed sleep umbrella bucket flood garden drought dry summer drip house room')
def indoorrain(t):
    a,b=t.a,t.b;um=P('umbrella',(-.45,.0),scale=1.35 if t.high<1.3 else 1.75,color=t.pick('cloth',['#d9584a','#e0a23b','#5f9f4e']));n=t.pick('dry',['all summer','since April','for months'])
    d=P('door',(1.62,-1.36),state='closed',color='#c9503a',scale=.95);home='bed'
    return dict(music='curious',
     options=[('The Rain That Came Inside',f"It was raining in {a}'s bedroom.",'Rain. Indoors.','It is the first picture in five words.'),('It Only Rained on One Bed',f'{a} slept with an umbrella.','One wet bedroom','It asks why somebody needs an umbrella in bed.'),('How to Show the Rain Out','It rained all night. Only in here.','Show it the door','It hints at the polite way it ends.')],
     premise=f"It rains in {a}'s bedroom and nowhere else. {b} comes to fix the leak and finds no pipes, only weather. The rain is lost, so {a} opens the door and lets it go, and then the room is too quiet to sleep in.",
     beats=[('Hook',f'{a} stands under an umbrella in {a.his} own bedroom. It is raining.'),('Try',f'{a} puts out buckets. They fill.','bucket'),('Help',f'{b} arrives with tools and looks up. There are no pipes.'),('Turn',f'{a} opens the door and the rain leaves.'),('Outside','The rain falls on a dry meadow, and everybody is glad.','garden'),('Payoff',f'{a} cannot sleep in the quiet, until one drip lands in the bucket.')],
     action=f'{a} stands in {a.his} own bedroom under an umbrella, in heavy rain.',payoff=f'{a} sleeps in a dry room, next to a bucket that catches one single drip.',muted='The rain leaves through the door, and one drop stays behind and lands in the bucket.',promise=f'{a} finally gets some sleep.',cover=f'{a} under the umbrella in the rainy bedroom.',
     about=f"It is raining in {a}'s bedroom and nowhere else. {b} has brought a wrench.",tags=['cartoon','rain','shortfilm','cozy'],
     scenes=[
      S(1,f'deadpan: {t.hook}','full front push A,umbrella','A look up +.1; A shiver +.5; A look camera +1.3; A face deadpan +1.3',who='A (-.3,.15) tired',fx='rain',state='books hidden',add=dict(umbrella=um,door=d),snd='drip +.3; drip +1.2',cover=1),
      S(7,f'deadpan: {a} had not ordered any rain.','close left push A','A look up +0; A shake +.2; A gag question @ordered'),
      S(3,'curious: Outside the window, it was perfectly dry.','medium right pan_right A,window','A walk by_window +0; A look window +.7; A face curious @dry'),
      S(4,f'playful: {a} put out a bucket.|warm: The rain seemed to appreciate it.','full left hold A,bucket','A walk (-.2,.2) +0; bucket pop @bucket; fx splash bucket @rain; A nod @appreciate',add=dict(bucket=P('bucket',(.45,.35),state='hidden')),snd='pop @bucket; drip @rain'),
      S(6,f'deadpan: By midnight, {a.he} owned three buckets and a small tide.','full low push A,bucket','pail pop @three; tub pop @buckets; fx splash tub @tide; A look down @tide; A gag sweat @tide',put=dict(bucket=dict(state='on')),add=dict(pail=P('bucket',(.95,.1),state='hidden',color='#d9a04a',scale=.85),tub=P('bucket',(-1.0,.75),state='hidden',color='#5a8fb0',scale=1.15)),snd='pop @three; pop @buckets'),
      S(8,'playful: The smallest bucket worked the hardest.','macro front push pail','fx splash pail +.2; pail shake @hardest; fx splash pail @hardest; A clap +.8',put=dict(pail=dict(state='on'),tub=dict(state='on')),snd='drip +.2; drip @hardest'),
      S(2,f'curious: Then came {b}, who fixed pipes. ~ {b} came to fix it.','full front pan_left B,A','B walk (.75,.55) +0; A look B +.4; A point up @pipes; B look up @fixed',who='A (-.3,.15); B (1.9,.6) calm item:toolbox'),
      S(3,f'deadpan: {b} looked up. There were no pipes.|hushed: There was weather.','medium low tilt_up B','B look up +.1; B think @pipes; B face surprised @weather; A shrug @weather',who='B - item:none'),
      S(5,f'playful: {b} tapped it with a wrench, to be thorough.','close right push B','B hold wrench +0; B raise @tapped; fx splash B @tapped +.3; B nod @thorough',snd='drip @tapped'),
      S(6,f'deadpan: {b} charged nothing.|deadpan: It was not a plumbing matter.','medium front hold A,B','B talk +.1; B shake @nothing; A nod @matter; A look up @matter',who='B - item:none'),
      S(7,f'warm: {b} said that rain like this is usually lost.','close left push B,A','B talk +.1; B look up @rain; A look B @lost; A face sad @lost'),
      S(4,f'sad: The gardens had waited for it {n}.|warm: It must have taken a wrong turn.','full right orbit_left A,B','A look door +.1; A look up @wrong; A face sad @gardens; B shrug @turn'),
      S(8,f'sad: {a} felt bad. {a.He} had called it a leak.','close front push A','A look down +.1; A facepalm @leak; A gag sweat @leak'),
      S(1,f'warm: So {a} opened the door. ~ {a} opened the door.','full front pan_right A,door','A walk (1.0,-.15) +0; B walk (-.5,.1) +0; A touch door @door; door open @door +.2; A look up +2.1',who='A - determined',snd='creak @door +.2'),
      S(1,'hushed: The rain thought about it, and left. ~ The rain left.','medium front hold A,door','fx splash door +.2; A turn left +.2; A wave +.6; fx splash door +.9; A nod @left',fx='',who='A (1.0,-.15) calm',put=dict(door=dict(state='open')),snd='splash +.2; whoosh +.5'),
      S(9,f'playful: {b} took a step back, because you do.','medium right push B,door','B walk (.45,.6) +0; B look door +.2; B nod @do'),
      S(3,'excited: In the morning, every garden in town was loud with it.','wide front pull B','B run (.1,.2) +0; B celebrate +.7; B look sky @loud; B spin @loud',set='meadow',light='dawn',fx='rain',who='B (-1.3,.1) joy item:none',snd='splash +.8'),
      S(4,f'hushed: That night, the room was dry.|sad: It was also very quiet.','full left push A','A look up +.1; A look left @dry; A face sad @quiet',set='bedroom',light='$',later=1,leave='B',fx='',who=f'A {home} calm',put=dict(umbrella=dict(state='hidden'),pail=dict(state='hidden'),tub=dict(state='hidden'),door=dict(state='closed'),bucket=dict(state='on',at=(-.42,.35)))),
      S(9,f'hushed: {a.He} listened to the ceiling. The ceiling had nothing.','close front tilt_up A','A look up +.1; A lean @listened; A shrug @nothing'),
      S(7,f'deadpan: {a.He} turned the lamp off, then on again. It did not help.','medium right hold A,lamp','A look lamp +0; lamp off @off; lamp on @on; A shake @help',snd='click @off; click @on'),
      S(5,f'sad: {a} lay awake, and missed it.','close left push A','A sit +0; A look up +.2; A face sad @missed; A gag dots @missed'),
      S(1,f'warm: But it had left {a.him} one drip. ~ It left {a.him} one drip.','full front push A,bucket','A sit +0; fx splash bucket @drip; bucket shake @drip +.1; A look bucket @drip +.1; A face calm @drip +.5; A sleep @drip +1.2; A gag zzz @drip +1.8; fx splash bucket @drip +1.9',who=f'A {home} sad',leave='B',later=1,light='$',fx='',put=dict(umbrella=dict(state='hidden'),pail=dict(state='hidden'),tub=dict(state='hidden'),door=dict(state='closed'),bucket=dict(state='on',at=(-.42,.35))),snd='drip @drip; drip @drip +1; drip @drip +1.9',seconds=4.6)])

@story('rockstar',dict(stage=['warm','dusk']),[R('An actor','ambitious, dramatic, a good loser in the end'),R('The director','emotional, sure of everything',hat=['none','beanie'],extra=['scarf','glasses'])],'actor actress actors theatre theater stage play acting drama film movie audition show rock stone famous fame audience art artist role part perform performance director competition win lose talent')
def rockstar(t):
    a,b=t.a,t.b;play=t.pick('play',['a mountain','a long winter','an old wall']);prop=t.pick('chair',['chair','ladder']);rock=P('rock',(.35,-.1),scale=.95)
    return dict(music='grand',
     options=[('The Rock Got the Part',f'{a} lost the part to a rock.','The rock won','It tells you who won before you ask.'),('Best Actor in Town','The best actor in town was a rock.','Best actor','It is the review the rock would want.'),(f'{a} Plays the Rock',f'The rock got the part. {a} did not.','Be the rock','It points at how the loser gets a turn.')],
     premise=f'{a} auditions for a play and loses to a rock. {a.He} shouts and cries, and the rock stays better at staying still. On opening night the rock is gone, and only one person knows the part.',
     beats=[('Hook',f'{b} gives the leading part to a rock. {a} stands beside it.'),('Try',f'{a} shouts and cries.','shouting'),('Worse','The rock does nothing, and it is perfect.'),('Turn','On opening night, the rock is missing.'),('Chance',f'{a} walks to the empty spot and sits down like a rock.'),('Payoff','The real rock is in the front row, watching.')],
     action=f'{b} points past {a}, at a rock on the stage.',payoff=f'{a} sits perfectly still in the middle of the stage, and the rock watches from the front.',muted=f'{a} takes the empty place of the rock, and the rock turns up to watch.',promise=f'{a} gets to play the part.',cover=f'{a} next to the rock on the stage.',
     about=f'{a} wanted the leading part. {b} gave it to a rock. The rock was very good.',tags=['cartoon','theatre','shortfilm','deadpan'],
     scenes=[
      S(1,f'deadpan: {t.hook}','full front push A,rock,B','B point rock +.1; A look rock +.6; A recoil +.8; A face sad +1.3; B nod +1.2',who='A (-.45,.1) happy; B (1.2,.15) joy',add=dict(rock=rock)),
      S(3,f'deadpan: The play was about {play}. It was fair, in a way.','medium left hold B,rock',f'B pat rock +.1; B talk @{t.first(play)}; A shrug @fair',who='B (.95,.1)'),
      S(4,f'proud: {a} had prepared for weeks.|deadpan: The rock had prepared for longer.','full right pan_left A,rock','A raise +.1; A talk @weeks; A look rock @rock; A face deadpan @longer'),
      S(2,f'excited: {a} tried shouting. {a.He} tried crying. ~ {a} tried harder.','close left push A','A talk +.1; A stomp +.5; A face angry +.1; A face sad @crying; A facepalm @crying',snd='thud +.5'),
      S(3,'hushed: The rock did nothing, beautifully.','medium front push rock','A look rock +.1; B clap @beautifully; fx sparkle rock @beautifully'),
      S(5,f'sad: {b} wept. {b} asked the rock to do less.','close right push B,rock','B face love +0; B facepalm @wept; B talk @asked; B point rock @less'),
      S(6,'hushed: It did less. Nobody knew how.','macro front push rock','A look rock +.1; B lean @less; B shake @nobody'),
      S(8,'playful: The critics called it solid.','medium low hold B,rock','B hold book +.1; B nod @critics; A shake @solid'),
      S(7,f'startled: {a} fell over, for no reason. It did not help.','full left snap A,rock','A fall @fell; B look A @over; B shrug @help',who='B - item:none',snd='thud @fell'),
      S(9,f'curious: {a} asked it for advice.|deadpan: It gave {a.him} a long, hard look.','close front push A,rock','A crouch +.1; A talk @advice; A look rock +.1; A recoil @long'),
      S(8,'playful: At lunch, the rock sat alone. In character.','full front pull rock,A','A walk (-.75,.3) +0; A hold cup +.1; A look rock @alone; A shake @character'),
      S(4,'deadpan: It had one line. The line was a pause.','medium right push rock,B','B look rock +.1; B raise @line; B gag dots @pause',who='A (-.45,.1) item:none'),
      S(1,'startled: On opening night, the rock was gone. ~ Then it went missing.','full front snap B,A','B run (.75,.1) +0; B gag exclaim @gone; B look left +.7; B look right +1.1; A look (.35,.3,-.1) +.6; B face worried +.4',later=1,who='A (-.75,.2) calm item:none; B (1.6,.2) worried item:none',put=dict(rock=dict(state='hidden')),music='out'),
      S(5,f'deadpan: It had been moved, to make room for a {prop}.','medium left hold B,seat','B point seat +.1; seat bounce @moved; B facepalm @room',add=dict(seat=P(prop,(1.35,-.55)))),
      S(9,f'sad: {b} cried again. {b} cried easily, for a director.','close right push B','B face sad +0; B facepalm @cried; B wobble @easily'),
      S(3,f'tense: {b} looked at {a}.|tense: {a} looked at the empty spot.','medium front pan_left A,B','B look A +.1; A look B +.3; A look (.35,.3,-.1) @empty; A face determined @spot'),
      S(1,f'hushed: {a} knew the part. ~ {a} played the rock.','full left push A','A walk (.2,.05) +0; A nod @knew; A crouch +1; A face deadpan @part',who='A (-.6,.15) determined'),
      S(3,f'hushed: {a.He} sat down, and did not move for two hours.','full front push A','A sit @sat; A face deadpan @sat; B look A @move; B face wonder @hours',who='A (.2,.05) deadpan; B (1.2,.2)'),
      S(6,f'hushed: Somebody coughed. {a} was magnificent.','close front hold A','A sit +0; A face deadpan +0; B wobble @coughed; B look A @magnificent; fx sparkle A @magnificent'),
      S(7,f'tense: In the second act, {a.his} nose itched.|proud: Nobody ever knew.','close left push A','A sit +0; A face deadpan +0; A gag sweat @itched; A shiver @itched; A face calm @knew'),
      S(2,f'warm: It was the best night of {a.his} life.','full right orbit_left A,B','A sit +0; A face deadpan +0; B celebrate @best; fx confetti A @best; A face happy @life',music='swell',snd='chime @best'),
      S(1,'warm: The rock watched from the front. It did not blink. ~ The rock watched.','full front pull A,rock','A sit +0; A look rock +.6; fx sparkle rock +.8; A face happy @watched; B clap +.8; A gag heart +2',who='A (-.35,-.05) deadpan; B (-1.25,.1) joy',put=dict(rock=dict(state='on',at=(.65,.75),scale=.95),seat=dict(state='hidden')),cover=1,seconds=4)])

@story('twosorries',dict(meadow=['day'],street=['day'],desert=['day']),[R('One half of an argument','stubborn, sorry, bad at saying it'),R('The other half','just as stubborn, just as sorry')],'sorry apology apologise apologize argument argue fight friends friend friendship neighbour neighbor neighbours neighbors brother brothers sister sisters forgive forgiveness sign wind fire campfire quarrel couple love bucket ladder umbrella silence wood')
def twosorries(t):
    a,b=t.a,t.b;thing=t.pick('thing',['bucket','ladder','gear']);who=t.pick('gust',['wind','weather']);x=P(thing,(0,-.55),scale=.9)
    A0,B0='A (-.95,.0)','B (.95,.0)';off=dict(signa=dict(state='hidden'),signb=dict(state='hidden'))
    return dict(music='playful',
     options=[('Two Very Large Apologies',f'{a} and {b} had stopped talking.','SORRY','It promises two apologies and shows both.'),(f'It Started With a {thing.title()}',f'{a} owed {b} an apology.',f'About a {thing}','It leads with the silly cause.'),('Neither of Them Could See It','Neither of them wanted to say it first.','Look up','It hints at the thing they both miss.')],
     premise=f'{a} and {b} fall out over a {thing} and stop talking. Each makes a bigger and bigger sign to say sorry, and the signs get so big that neither can see the other one. Then the {who} takes a side.',
     beats=[('Hook',f'{a} and {b} stand back to back with a {thing} between them.'),('Want',f'{a} puts up a small SORRY sign.'),('Worse',f'{b} does not react, so the sign gets bigger.'),('Reveal',f'On the other side, {b} has made a SORRY sign too.'),('Turn',f'The {who} knocks both signs over.'),('Payoff','They sit together at a fire made of the two signs.')],
     action=f'{a} and {b} turn away from each other with a {thing} standing between them.',payoff=f'{a} and {b} sit together at night by a warm fire, where the two signs used to be.',muted='Two SORRY signs block the view, fall over, and end up as firewood for two friends.',promise='They find out that both of them are sorry.',cover=f'{a} and {b} behind two SORRY signs.',
     about=f'{a} and {b} are both sorry. They have each made a sign about it. That is the problem.',tags=['cartoon','friendship','shortfilm','deadpan'],
     scenes=[
      S(1,f'deadpan: {t.hook}',f'full front push A,B',f'A turn left +.1; B turn right +.2; A look B +1.1; A look away +1.8; B look A +1.9',who=A0+' angry; '+B0+' angry',add=dict(thing=x)),
      S(3,f'playful: It was about a {thing}. It is always about a {thing}.','medium low push thing,A',f'thing shake @{thing}; A look thing +.2; B look thing @always; A shrug @always',alias={thing:'thing'}),
      S(1,f'warm: So {a} made a sign. ~ {a} made a sign.','medium left push A,signa','A look signa +.1; signa pop @sign; fx puff signa @sign; A nod @sign +.5; A face calm @sign',add=dict(signa=P('sign',(-.42,.3),text='SORRY',scale=.62,state='hidden',turn=12)),snd='pop @sign'),
      S(4,f'tense: {b} did not answer.|curious: {a} decided it was too small.','full right hold A,B','B turn right +.1; A look B @answer; A think @decided; A look signa @small',put=dict(signa=dict(state='on'))),
      S(2,f'proud: Then {a.he} made a bigger one. ~ Then a bigger one.','full left push A,signa','A look signa +.1; signa grow @bigger; A celebrate @bigger; A face determined +0',snd='boing @bigger'),
      S(6,'proud: It could be read from the next town.','wide front pull signa,A','A point signa +.1; A look right @town; A face smug @read'),
      S(3,f'sad: {b} still said nothing. That hurt a little.','close front push A','A look right +.1; A face sad @nothing; A gag dots @hurt'),
      S(7,f'hushed: {a} stood behind it, and waited to be forgiven.','medium right pan_right A,signa','A walk (-.8,-.15) +0; A look signa @behind; A think @waited'),
      S(5,f'playful: {a} could not see {b} anymore.|deadpan: The sign was in the way.','full low hold A,signa','A lean +.1; A hop @see; A look right +.1; A shrug @way'),
      S(8,f'tense: {a} thought about shouting it. That seemed a bit loud for a sorry.','close right push A','A think @thought; A look right @shouting; A shake @loud; A gag sweat @sorry'),
      S(1,f'startled: On the other side, {b} had made one too. ~ So did {b}.','full front pan_right B,signb','B look signb +.1; signb pop +.15; B pat signb @made; B face sad +.2; B look left +1.6',who=B0+' sad',add=dict(signb=P('sign',(.45,.28),text='SORRY',scale=1.05,state='hidden',turn=-10)),snd='pop +.15',cover=1),
      S(4,'playful: It said sorry as well, in better handwriting.','medium left push signb,B','B look signb +.1; B pat signb @well; B face smug @better',put=dict(signb=dict(state='on'))),
      S(8,f'deadpan: {b} waited too. {b} was very patient, for somebody wrong.','close right push B','B look left +.1; B think @waited; B nod @patient; B gag sweat @wrong'),
      S(7,'hushed: They stood there all afternoon, being sorry at some wood.','wide front hold A,B','A look signa +.1; B look signb +.2; A lean @afternoon; B lean @sorry; A shake @wood',put=dict(signb=dict(state='on'))),
      S(6,f'playful: {a} added please. {b} added very.','full front push A,B','A press signa @please; text label signa "PLEASE" @please; B press signb @very; text label signb "VERY" @very',who='A (-.8,.1); B (.9,.05)',put=dict(signb=dict(state='on'))),
      S(9,f'deadpan: The {thing} stayed out of it.','close low push thing',f'thing bounce @{thing}; thing shake @out; A look thing +.2',alias={thing:'thing'}),
      S(1,f'startled: Then came the {who}. ~','full front handheld A,B','A look left +.1; B look left +.2; signa shake +.4; signb shake +.5; signa fall +1; signb fall +1.2; A recoil +1.1; B recoil +1.3; signa hide +1.8; signb hide +2',fx='leaves',who=A0+' sad; '+B0+' sad',put=dict(signa=dict(state='on'),signb=dict(state='on')),snd='whoosh +.1; thud +1.5; thud +1.7',seconds=2.9),
      S(2,f'hushed: Now there was nothing between them but a {thing}.','medium front push A,B',f'A look B +.1; B look A +.2; A face surprised +.3; B face surprised +.4; A gag exclaim @nothing; B look thing @{thing}',fx='',put=off,who=A0+'; '+B0,alias={thing:'thing'}),
      S(5,f'warm: {b} waved first. {a} says it was a tie.','full left orbit_left A,B','B wave @waved; A wave @waved +.2; A face happy @tie; B face happy @first; A nod @tie',put=off),
      S(7,'curious: Neither of them remembered who started it.','close right pan_left A,B','A think +.1; B shrug @remembered; A shrug @started; B face happy @started',put=off),
      S(8,'warm: They picked up the big one together.','full front hold A,B','A walk (-.5,.25) +0; B walk (.5,.25) +0; A crouch @picked; B crouch @picked; A look B @together',put=off),
      S(9,f'warm: {a} had brought two cups. That was a kind of sign, too.','medium right push A,B','A hold cup @cups; B hold cup @cups +.4; A raise @kind; B nod @too',who='A (-.6,.2) happy; B (.6,.2) happy',put=off),
      S(1,'warm: The signs made an excellent fire. ~ The signs made good firewood.','full front push A,B,fire','A sit +0; B sit +0; A look B +.8; B look A +1; A face happy +.9; B face happy +1.1; B nod +1.6; A gag heart +2.2',later=1,light='night',fx='embers',who='A (-.7,.15) calm; B (.7,.15) calm',put=dict(off,thing=dict(state='hidden')),add=dict(fire=P('campfire',(0,-.05),scale=.9)),seconds=4)])
