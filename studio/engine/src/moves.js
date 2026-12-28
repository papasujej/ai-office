// Movement vocabulary: timing curves, poses, short body moves, speech shapes and planted-foot walks.
export const C = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, t) => a + (b - a) * t, TAU = Math.PI * 2;
export const ss = (x, a = 0, b = 1) => { const t = C((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const hump = (x, a, b) => (x <= a || x >= b ? 0 : Math.sin(Math.PI * (x - a) / (b - a)) ** 2);
export const ring = (x, f, k) => (x <= 0 ? 0 : Math.sin(TAU * f * x) * Math.exp(-k * x) * ss(x, 0, 0.04));
export const hash = (s, n = 0) => { let h = 2166136261 ^ Math.imul(n + 1, 16777619); for (const c of String(s)) h = Math.imul(h ^ c.charCodeAt(0), 16777619); h ^= h >>> 13; h = Math.imul(h, 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
export const SIZE = { adult: { BW: 66, BH: 225, LL: 255 }, kid: { BW: 62, BH: 170, LL: 175 }, teen: { BW: 60, BH: 202, LL: 222 }, old: { BW: 68, BH: 214, LL: 226 } };
/** Proportions of one person: age (child teen adult old; kid = child) and the build multipliers. The same person can return years later. */
export const sizeOf = (o) => { const s = SIZE[o.age === "child" || (o.kid && (!o.age || o.age === "child")) ? "kid" : o.age] ?? SIZE.adult, b = o.build || {}; return { BW: s.BW * (b.w ?? 1), BH: s.BH * (b.h ?? 1), LL: s.LL * (b.leg ?? 1) }; };

// ---------- easing ----------
export const jerk = (t) => { t = C(t); return t * t * t * (t * (6 * t - 15) + 10); };
export const pose = (t) => jerk((t - 0.12) / 0.62) - 0.07 * hump(t, 0, 0.26) + 0.055 * hump(t, 0.56, 1);   // small move back, over the mark, settle
export const reachE = (t) => jerk((t - 0.1) / 0.9) - 0.05 * hump(t, 0, 0.3);                                  // same start, but never past the object

/** Keys {t, d, v, e}. Each key starts from what is showing at that moment, so nothing ever jumps, whatever the order. */
export const fold = (keys, t, first, blend, ctx) => { let n = -1; for (let i = 0; i < keys.length && keys[i].t <= t; i++) n = i; if (n < 0) return first;
  const val = (k) => (typeof k.v === "function" ? k.v(ctx) : k.v); let j = n; while (j > 0 && t < keys[j].t + keys[j].d) j--;
  let v = first; for (let i = j; i <= n; i++) { const k = keys[i], u = k.d > 0 ? (t - k.t) / k.d : 1; v = u >= 1 ? val(k) : blend(v, val(k), (k.e ?? jerk)(u)); } return v; };
export const num = (a, b, t) => { const o = { ...a }; for (const k in b) o[k] = mix(a[k] ?? 0, b[k], t); return o; };
export const pair = (a, b, t) => (t <= 0 ? a : t >= 1 ? b : { a, b, t }), arm = (a, b, t) => ({ a, b, t });

// ---------- vocabulary: what a performance is made of ----------
export const REST = { lean: 0, hx: 0, hy: 0, sq: 0, tilt: 0, nx: 0, ny: 0, sit: 0, seat: 0, roll: 0, back: 0, spread: 0 };
export const POSES = {
  idle: { L: "hang", R: "hang" }, hips: { L: "hip", R: "hip", b: { lean: -2 } }, listen: { L: "hang", R: "hip", b: { tilt: 5, lean: 2 } }, explain: { L: "hang", R: "give", b: { lean: 3, tilt: 3 }, kick: "dip" }, both: { L: "give", R: "give", b: { lean: 2 }, kick: "dip" },
  think: { L: "hip", R: "chin", face: "think", gaze: [0.7, -0.9], b: { tilt: -6, lean: -2 } }, shrug: { L: "shrug", R: "shrug", face: "confused", b: { tilt: 9, ny: 9 }, kick: "dip" }, cheer: { L: "up", R: "up", face: "grin", b: { lean: -2 }, kick: "hop" },
  shock: { L: "cheek", R: "cheek", face: "gasp", b: { lean: -7, ny: -6, spread: 14 }, kick: "jolt" }, scared: { L: "mouth", R: "mouth", face: "scared", b: { hy: 18, ny: 10, lean: -4 }, kick: "tremble" }, facepalm: { L: "hip", R: "facepalm", face: "bored", b: { tilt: 8, ny: 8 }, kick: "dip" },
  cry: { L: "eyes", R: "eyes", face: "cry", b: { ny: 12, lean: 5 }, kick: "sob" }, laugh: { L: "hold", R: "hip", face: "laugh", b: { lean: -8, tilt: -7 }, kick: "giggle" }, proud: { L: "hip", R: "hip", face: "smugsmile", b: { lean: -5, ny: -6, tilt: -4 } },
  plead: { L: "plead", R: "plead", face: "worried", b: { hy: 24, lean: 6, tilt: 5 } }, crossed: { L: "cross", R: "cross", face: "stern", b: { lean: -3, tilt: -2 } }, wave: { R: "wave", face: "grin", b: { tilt: 5 }, kick: "wave" }, sad: { L: "hang", R: "hang", face: "sad", b: { ny: 13, lean: 5, tilt: 6 } },
  crouch: { L: "hold", R: "hold", b: { hy: 74, ny: 6, spread: 22 } }, dizzy: { L: "head", R: "hang", face: "confused", b: { tilt: 9, lean: 5 }, kick: "sway" }, type: { L: "type", R: "type", b: { lean: 5 } }, no: { face: "stern", kick: "no" }, yes: { face: "calm", kick: "nod" }, jump: { L: "up", R: "up", kick: "hop" },
};
// Short moves on top of the pose, x = seconds from the moment the action reads. All start and end at zero.
export const KICKS = {
  dip: (x) => ({ hy: 9 * hump(x, -0.22, 0.02) - 5 * hump(x, 0, 0.3) }), nod: (x) => ({ ny: 11 * ring(x + 0.05, 2.1, 4.5), tilt: 2 * ring(x + 0.05, 2.1, 4.5) }), no: (x) => ({ turn: 0.62 * ring(x + 0.06, 1.9, 2.4), tilt: -2.5 * ring(x + 0.06, 1.9, 2.4) }),
  jolt: (x) => ({ hy: 20 * hump(x, -0.17, 0.01), sq: 0.05 * hump(x, -0.17, 0.01) - 0.06 * hump(x, -0.03, 0.2) + 0.03 * hump(x, 0.17, 0.42), air: 34 * hump(x, -0.02, 0.26), ny: -9 * hump(x, -0.02, 0.4) }),
  hop: (x) => ({ hy: 26 * hump(x, -0.24, 0.02) + 20 * hump(x, 0.33, 0.62), sq: 0.045 * hump(x, -0.24, 0.02) - 0.04 * hump(x, 0, 0.3) + 0.04 * hump(x, 0.33, 0.6), air: 74 * hump(x, -0.02, 0.4) }),
  tremble: (x) => { const e = ss(x, 0, 0.15) * (1 - ss(x, 0.7, 1.1)); return { hx: 2.6 * e * Math.sin(TAU * 9 * x), tilt: 0.7 * e * Math.sin(TAU * 7.3 * x) }; }, sob: (x) => { const e = ss(x, 0.1, 0.3) * (1 - ss(x, 1.4, 1.9)); return { ny: 5 * e * Math.sin(TAU * 2.6 * x), hy: 3 * e * Math.sin(TAU * 2.6 * x - 0.7) }; },
  giggle: (x) => { const e = ss(x, 0, 0.12) * (1 - ss(x, 0.75, 1.2)); return { hy: 5 * e * Math.sin(TAU * 4.6 * x), ny: 4 * e * Math.sin(TAU * 4.6 * x - 0.8), tilt: 1.8 * e * Math.sin(TAU * 2.3 * x) }; }, wave: (x) => { const e = ss(x, 0, 0.12) * (1 - ss(x, 0.95, 1.25)); return { Rx: 20 * e * Math.sin(TAU * 2.7 * x) }; },
  sway: (x) => { const e = ss(x, 0, 0.3) * (1 - ss(x, 1.5, 2)); return { lean: 6 * e * Math.sin(TAU * 0.9 * x), tilt: 6 * e * Math.sin(TAU * 0.9 * x - 0.9), hx: 10 * e * Math.sin(TAU * 0.9 * x) }; },
};
export const MOODS = { calm: ["calm", "neutral", "smile"], happy: ["smile", "grin", "calm", "beam"], excited: ["grin", "awe", "beam"], curious: ["think", "awe", "calm", "confused"], worried: ["worried", "nervous", "sad"], afraid: ["scared", "worried", "shock"], sad: ["sad", "worried", "cry"], angry: ["angry", "stern", "furious"], smug: ["smirk", "sly", "smugsmile"], shocked: ["gasp", "shock", "scared"], determined: ["determined", "stern", "smirk"], tired: ["sleepy", "bored", "sad"], funny: ["sly", "grin", "smirk"], disgusted: ["disgust", "stern", "confused"], relieved: ["relief", "smile", "calm"] };
export const CUES = { no: "stern", never: "determined", but: "think", wait: "shock", suddenly: "shock", what: "confused", why: "think", how: "think", impossible: "shock", gone: "worried", dead: "scared", sorry: "sad", please: "worried", finally: "relief", secret: "sly", ha: "laugh", haha: "laugh", yes: "grin", great: "grin", help: "scared", run: "scared", stop: "furious" };

// ---------- speech ----------
const SHAPE = { a: [0.95, 0.62], e: [0.6, 0.9], i: [0.55, 1], o: [0.85, 0.12], u: [0.55, 0.05], y: [0.4, 0.95], m: [0, 0.5], b: [0, 0.5], p: [0, 0.5], f: [0.12, 0.8], v: [0.12, 0.8], w: [0.3, 0] };
/** words [{w, s, e}] in seconds. Letters are enough: one open shape for each vowel group, lips shut on m b p. */
export const mouthKeys = (words) => { const K = []; words.forEach((w, i) => { const L = [...w.w.toLowerCase().replace(/[^a-z]/g, "")], sh = []; L.forEach((c, j) => { if (!SHAPE[c]) return; if ("aeiouy".includes(c) && "aeiouy".includes(L[j - 1] ?? "-")) return; if (c === "e" && j === L.length - 1 && sh.length) return; sh.push(SHAPE[c]); }); if (!sh.length) sh.push([0.4, 0.6]);
  const room = Math.max(1, Math.min(sh.length, Math.floor((w.e - w.s) / 0.065))), pick = sh.length > room ? sh.filter((x) => x[0] > 0.3).slice(0, room) : sh, use = pick.length ? pick : sh.slice(0, room); if (!i || w.s - words[i - 1].e > 0.1) K.push([w.s - 0.05, 0, 0.5]); use.forEach((x, j) => K.push([w.s + (j + 0.5) / use.length * (w.e - w.s), ...x])); const nx = words[i + 1]; if (!nx || nx.s - w.e > 0.1) K.push([w.e + 0.05, 0, 0.5]); }); return K; };
export const mouthAt = (K, t) => { if (!K.length || t <= K[0][0] || t >= K[K.length - 1][0]) return { talk: 0, wide: 0.5 }; let i = 0; while (K[i + 1][0] < t) i++; const u = ss(t, K[i][0], K[i + 1][0]); return { talk: mix(K[i][1], K[i + 1][1], u), wide: mix(K[i][2], K[i + 1][2], u) }; };
/** A new face every 0.3 to 0.8 seconds, on the word that carries the meaning, two frames early. */
export const lineFaces = (words, mood = "calm") => { const F = MOODS[mood] ?? [mood], out = []; let last = -9, n = 0; words.forEach((w, i) => { const k = w.w.toLowerCase().replace(/[^a-z]/g, ""), cue = CUES[k], heavy = !i || cue || k.length > 6 || /[,.!?;:]$/.test(words[i - 1].w), gap = w.s - last; if (gap < 0.3 || !(heavy || gap > 0.62)) return; out.push({ t: w.s - 0.07, face: cue ?? F[n++ % F.length] }); last = w.s; }); return out; };

// ---------- walking on planted feet ----------
/** One walk from A to B. Footfalls are fixed points on the ground; the body passes over them. */
export const makeWalk = (from, to, t0, speed, run, unit) => { const dx = to[0] - from[0], dz = to[1] - from[1], D = Math.hypot(dx, dz) || 1e-6, dir = [dx / D, dz / D], N = Math.max(1, Math.round(D / (unit * (run ? 232 : 122)))), step = D / N, v = speed ?? (run ? 2.3 : 1.05), ramp = Math.min(0.28, D / v / 2), T = D / v + ramp;
  const dist = (t) => { const x = C(t - t0, 0, T), q = (y) => (y <= 0 ? 0 : y >= ramp ? y - ramp / 2 : y * y / (2 * ramp)); return C(v * (q(x) - q(x - (T - ramp))), 0, D); };
  return { t0, t1: t0 + T, from, to, dir, D, N, step, run, dist }; };
export const footAt = (W, p, f, first) => { // f 0 or 1; returns distance along the path, height in units, toe pitch
  const u = p / W.step, ov = W.run ? 0.02 : 0.09; let at = 0, y = 0, toe = 0; for (let k = f === first ? 1 : 2; k <= W.N + 1; k += 2) { const a = Math.max(0, k - 1.5 + ov), b = Math.min(W.N, k - 0.5 - ov), land = Math.min(k, W.N) * W.step; if (u <= a) break; if (u >= b) { at = land; continue; } const v = (u - a) / (b - a), e = jerk(v * 0.94 + 0.03); at = mix(at, land, C((e - 0.0003) / 0.9994)); y = (W.run ? 82 : 34) * Math.sin(Math.PI * Math.pow(v, 0.85)); toe = -0.6 * Math.sin(Math.PI * C(v * 1.6)) + 0.45 * hump(v, 0.55, 1.35); break; } return { at, y, toe }; };

export const dress = (p, f) => (p && typeof p === "object" && "a" in p && "b" in p ? { a: dress(p.a, f), b: dress(p.b, f), t: p.t } : f(p));
export const nudge = (p, dx) => (typeof p === "string" ? { p, d: [dx, -Math.abs(dx) * 0.15] } : "a" in p ? { a: nudge(p.a, dx), b: nudge(p.b, dx), t: p.t } : p.to ? { ...p, to: [p.to[0] + dx, p.to[1]] } : p.p ? { ...p, d: [(p.d?.[0] ?? 0) + dx, p.d?.[1] ?? 0] } : p);
/** Small looks away and back, each within two frames, with its own rhythm for every character. */
export const darts = (who, t) => { let s = -hash(who, 3), i = 0, from = [0, 0], to = [0, 0], t0 = -9; while (s <= t) { t0 = s; from = to; const q = hash(who, 200 + i); to = q < 0.5 ? [0, 0] : [(hash(who, 400 + i) - 0.5) * 1.1, (hash(who, 600 + i) - 0.5) * 0.5]; s += 0.55 + 1.5 * hash(who, 800 + i); i++; } const u = ss(t, t0, t0 + 0.066); return [mix(from[0], to[0], u), mix(from[1], to[1], u)]; };
/** Four-frame blinks at uneven gaps of 1.2 to 3.4 seconds. */
export const blinks = (who, t) => { let s = 0.4 + 1.4 * hash(who, 9), i = 0; while (s + 0.2 < t) { s += 1.2 + 2.2 * hash(who, 1000 + i); i++; } const x = t - s; return x <= 0 || x >= 0.15 ? 0 : ss(x, 0, 0.055) * (1 - ss(x, 0.075, 0.15)); };
