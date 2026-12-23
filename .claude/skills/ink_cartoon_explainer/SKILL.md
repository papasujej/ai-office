---
name: ink_cartoon_explainer
description: How AI Office animates. Flat ink-outlined cartoon characters act inside painted 3D sets, timed to a spoken narration. Use when changing the animation engine, its sets, props or characters, or when planning scenes for it.
---

# Ink cartoon explainer

This is the only animation style in AI Office. The engine is `studio/engine/`. If something is missing, stop and name it. Never replace animation with still pictures or another renderer.

## Look

- Characters are flat 2D drawings with a thick, uneven dark outline, big readable faces and thin bendy limbs. They stand inside a 3D set and cast shadows in it.
- Sets are simple 3D shapes with painted surfaces and ink edges. Every set works from more than one camera angle.
- Light tells the mood. Put warm practical lamps against cool rooms and keep faces readable.
- Characters, places and stories are original. No brands, real people or characters from other works.

## Story

- Open on something already happening. The viewer should have a question within two seconds.
- One idea in each scene, usually two to five seconds long.
- The narrator stays calm while the picture gets sillier. End on a turn that the first scene set up.

## Timing

- Record the narration first. Actions, camera moves and sounds hang on spoken words, so a changed line moves them with it.
- `setTime(t)` must draw the same frame every time, whether time runs forwards, backwards or jumps.
- Leave a short pause before a reveal and after a joke.

## What a scene can use

`studio/engine/vocabulary.json` lists every set, prop, action, face, light and camera move. The storyboard, the editor and the checks read the same list. Add something there and in `studio/engine/src/` together, then rebuild:

    cd studio/engine && node node_modules/vite/bin/vite.js build

## Before calling a film finished

- Look at real frames from every scene: nobody cut off, hidden by a prop or floating.
- Captions stay inside the safe area and match the words that are heard.
- Watch it once muted. The story should still make sense.
- Final sound is about -14 LUFS and peaks below -1 dBTP.
