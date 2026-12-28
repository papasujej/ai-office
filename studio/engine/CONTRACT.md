# Engine contract

One film = one JSON object. The engine draws any moment of it. Nothing random: same JSON, same picture.
World units are metres, y up, the camera normally stands at +z looking to -z. An adult is 1.45 m tall, a head 0.45 m. Picture 1080 x 1920, 30 fps.

## Film
`{duration, fps, cast:{id:outfit}, cues:[{start,end,text}], shots:[...]}` (seconds). Shots follow each other without gaps.

outfit: `{outfit, hat, hairStyle, glasses, kid, laurel, build:{w,h,leg}, top, pants, shoes, tie, shirt, trim, hatCol, hair, beard, moustache, band, pattern, mark, age, sleeve, footwear, streak, hoodCol, scarf, gloves}`. One person at another age is another cast id with the same skin and mark.
- outfit: overalls suit trench lab toga hoodie vest(hi-vis) pilot school tee dress uniform apron raincoat puffer plaid_shirt sweater polka_dress swimsuit wetsuit parka cardigan
- hat: cap fedora hardhat straw pilot beanie tophat laurel flatcap bowler gendarme hood rainhat trapper headband helmet; hairStyle: hair bald bun long pigtails curly spiky sidelock buns bob ponytail afro sideburns messy braids grey_temples; glasses: goggles aviator round
- pattern: plain plaid dots stripes knit; footwear: boots sneakers rubber shoes barefoot sandals; mark: freckles scar bandage mole blush; age: child teen adult old; sleeve: long short bare
- colours are `#rrggbb`. `vocabulary().outfits` lists all of this for the app

## Shot
```
{id, set, look:{signs:{slot:text}, pal:{slot:colour}}, light, start, end, offset,
 cast:[{who, at:mark|[x,y,z], front, look, pose, size, off, seat, yaw}],
 crowd:{n, look, doing, at, seed, face, marks},
 props:[{id, type, at:mark|prop|[x,y,z]|"who.R", off, turn, size, state, ...type params}],
 state:{set_prop_id:"on|off|open|hidden, or a state the set names itself"},
 acts:[{t, who, do, ...}], camera:[...], fx:[...], in:{kind,for,dir}, out:{kind}, ending:"iris"|"fade", focus:"deep"}
```
Act times are seconds from the start of the shot; `t` may be negative so that the shot opens in the middle of an action.
- crowd.look: town western office casino rich workers farm lab police school harbor kitchen prison old toga. crowd.doing: watch cheer chat work shock laugh panic walk queue gamble dance sleep.
- lights: day gold sunset dawn night rain overcast desert space summer sea winter storm underwater golden_low | indoors: room lamp cool dim neon stage.
- in/out kind: cut dissolve whip wipe push iris. Two shots in the same set that are really one camera flight: cut on the same framing, or whip/push.

### Acts, who = a person (`all`, `crowd` also work)
`face:"name"` may be added to any act; `do:"face"` only changes the face and it stays until the next face. Listeners look at whoever acts and jump at impacts by themselves.
- talk: say shout sing `{for | words:[{w,s,e}], to, mood}` = mouth, gestures and faces
- move: walk run sneak enter exit chase flee `{to, near, for|speed}`; sit stand fall faint lie getup turn_away turn_back jump spin pop hide
- hands: point reach grab put give throw slam knock press push pull bonk pet `{to, item, hand:"L|R|B"}`. `grab to:"bag"` makes the bag follow the hand; `put item:"bag" to:"table"`, `give item:"bag" to:"ann"` (the other one receives by themselves; no `take` needed), `take item:"bag" to:"ann"` = the hand fetches it from her, `throw item to`
- danger: swim wade float_on_back lie_flat crawl climb_out pull_up reach_down hug hold_hand panic_run shiver brace flex recoil pant `{to, speed, depth, dir, up, stay, for, hand}`. A shot may open in the pose swim float_on_back wade crawl lie_flat shiver brace pant. `lie_flat` = on the belly with the head up, legs behind; reach_down, reach, grab, give and push work while lying. `climb_out` from a seat goes head first through the window to `to`. In water the mark lies on the surface, or the set gives `set.water` (a height, or a function of x, z)
- look `{to}`; poses: idle hips listen explain both think shrug cheer shock scared facepalm cry laugh proud plead crossed wave sad crouch dizzy type no yes clap salute thumbs cover_eyes hold_head whisper scratch present count write drink cook dance bow salesman rub sneaky sob sigh gasp
- faces: neutral grin beam smile smugsmile smirk sly bored sleepy stern angry shock nervous think laugh wink calm sad cry worried scared gasp determined furious confused asleep relief disgust awe panic pain cold exhausted hopeful teary yell strain stunned. moods: calm happy excited curious worried afraid sad angry smug shocked determined tired funny disgusted relieved

### Acts, who = a prop id
pop drop_in slide_in fly_in hide shake rattle spin move slide toss(`to`,`for`) fall tilt turn grow shrink rise sink launch drop float swing roll open close on off flicker blink bounce hit. `amount`, `for`, `axis`, `dir`.
### Acts, who = "fx"
sparks poof dust_puff smoke_burst explode debris confetti coins cash papers splash stars sparkle hearts question exclaim notes zzz tears sweat anger lines bolt fire flash `{at, for, size, n, color}`.
### fx (whole shot)
dust fireflies rain snow leaves petals tumble embers bubbles steam smoke birds pigeons butterflies cash_rain confetti_rain, as name or `{kind, at, amount, size, color}`.

### Camera keys
`{t, on:[ids of people, props or marks], size, from, drift, move, shift, lift, turn, roll, zoom, blur}`: at time t a quick eased move (`move` s, default .45) starts to a picture of `on`, followed by a slow drift.
size macro face mid full wide aerial · from front left right side_left side_right low low_left low_right high high_left high_right top behind over_left over_right · drift push pull left right rise sink orbit_left orbit_right follow dive(from high above down to `on`) track arc crash_in reveal handheld hold (the camera stands still) creep (a straight, slow push without swing).
A new key at least every 2.2 s; alternate wide, face, macro, never two mids in a row. Named points for looks and targets: up down left right sky away front camera action.

## Sets: `src/sets/<file>.js`
```js
import {tex,signMat,printMat,shine,glass,glow,beam,V} from '../kit.js'; import {windowAt,doorAt,awning,storefront,boardwalk,porch,fence,tree,bush,bunting,lampPost,litter} from '../arch.js';
export default {name:{doc:'one line for the writer', indoor:true, dof:1, signs:{slot:'DEFAULT TEXT'}, build(k,S,o){...}}}
```
`k` is a Kit: box pad cyl ball dome cone ring lathe cut lump plane card rope bar many group into tick (read kit.js; `sets/town.js` is the model). Colours as '#rrggbb' or `tex('planks','#b98a55',{n:4})`. `k.group(x,y,z,ry,{live:true})` for parts that move, `k.tick((t,stage)=>...)` moves them (pure function of t). All else is baked into few meshes.
`states:{thing:'low half high'}` beside `doc` names the states of the set's own things; the app offers and checks exactly these (`vocabulary().sets[x].states`). `S.outer=[V,V]` = the wider room for the camera when its subject has left the inner `bounds` (a car seen from outside).
S: `mark(name,x,y,z,{yaw,u,seat})` `prop(name,type,x,y,z,ry,params)` `wall(x0,y0,z0,x1,y1,z1)` = blocks the camera, `bounds(x0,y0,z0,x1,y1,z1)` = the camera stays inside, `sign(slot,default)`, `pal(slot,default)`, `S.sun`, `S.haze`, `S.ground=(x,z)=>y`.
Every set needs
- marks `a b c d` (acting spots about 1.2 m apart, in front of the main thing, `yaw` only when the camera should come from another side), `crowd1..crowd6` or more (behind and beside, never between a..d and the camera), `enter_left enter_right near far`, places for things (`table`, `counter`, `desk`, `floor`, `shelf`), seats with `seat` height, `view_<prop>` with yaw when a prop faces sideways
- a foreground: large things close to the lens at the edges (z 3 to 6), and layered depth behind (windows with something outside, a corridor, hills)
- `S.sign('time', ...)` + mark `view_time` = the board for a jump in time. Its default text must not tell of a jump. The app puts the jump there and opens on it.
- a mark in the water has `{water:1}`: people there swim unless the shot gives another pose; who falls or walks to it ends up swimming. `S.level(t,S)` = height of rising water: whoever sits floats up with it. A held thing stays above the water.
- `tide(k,S,water,{y,drop,z,from,h})` (sets/outdoor_land.js) = a sea that drains and returns: prop `sea`, state `in` or `out`, act `open` drains it, act `close` sends it back as one wave. The set draws its own floor below, and gives marks on it.
- a paper (rules_list, newspaper_cutting, kids_drawing) placed at a mark of a set that already has one of that kind hangs in its place. rules_list: several sentences in `text` become the lines.
- whatever stands between the lens and the back of a set (the front seats of a car) steps aside while the picture is of somebody behind it.
- 3 to 6 readable signs with a joke or a fact, at least 5 colour families, 3 or more things that always move (fan, clock, flame, curtain, flag, screen, steam, animal)
- real construction: skirting, trim, frames, mullions, panels, brackets, worn surfaces, clutter with a story. Never a bare box. Period lettering.
- under about 260 draw calls and 700k triangles, builds in under 1.5 s.
- **One building, five places** (sets/church.js, San Guillermo in Bacolor): `church` (today), `church_1995` (inside, half buried), `church_section` (cut open from the side: prop `lahar` low/high, act open lays the deposits and moves the year board on), `church_below` (old doorway under today's one: props `then_ring`, `now_ring`), `church_old` (before the eruption). Same arch and measures in all five. The doorway below is a drawn scheme, not a survey.
## Props: `src/props/<file>.js`
`type:{doc, build(k,p){...return {anchor:[x,y,z], radius, top, grip, lit:[meshes], part, act(t,open,lv,prop), light:{color,power,range,halo}}}}`. Origin on the floor under the prop. anchor = where hands and eyes aim; radius = size for the camera (a macro shot shows 4.4 radii); rests = optional point where things hang on it, instead of the top. top = height where other things stand; grip = where the hand holds it. `act` gets open 0..1 for open/close. Printed props take `p.text`, `p.sub`. Hero props are seen filling the whole picture: give them small print, screws, scratches, stitching.
## Look
Only people are 2D. Everything else is real 3D with ink lines made by the renderer. Never paint outlines, never use Math.random or Date.
