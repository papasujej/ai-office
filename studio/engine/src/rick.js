// ---------------- Ricks Clips style character renderer — LOCKED STYLE (matched to Ricks Clips frames) ----------------
// White round head (slightly wider than tall), THICK near-black brown brush outline heavier at the bottom (~6% of head width),
// pear-shaped pill body with clothes painted on, chunky brown limbs with small dark hands, small dark shoe ovals,
// big expressive face: dark oval / dash / ring / half-lid / >< eyes, thick arched brows high on the forehead,
// wide dark D-grin with a white tooth row, heavy frowns. Hats sit on the crown so the brows always show.
// Units: head radius = 100. Origin = between the feet on the ground (0, 0); pose "sit" origin = the seat. Up is negative y.
// Usage: rick(ctx2d, outfitObject, { pose, expr, look, L, R, propL, propR, headTilt }) after ctx.translate(x, y) + ctx.scale(s, s).

const LINE = "#2e211d", HEAD = "#f8f6f2", HEAD_SH = "#d8d1c8", LW = 6;
const D2R = Math.PI / 180;
const mulc = (hex, k) => { const n = parseInt(hex.slice(1), 16), c = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((v, i) => Math.max(0, Math.min(255, Math.round(v * (Array.isArray(k) ? k[i] : k))))); return "#" + c.map((v) => v.toString(16).padStart(2, "0")).join(""); };

// path helpers
const P = (g, pts, close = true) => { g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); if (close) g.closePath(); };
const fillLine = (g, fill, lw = LW, col = LINE) => { if (fill) { g.fillStyle = fill; g.fill(); } if (lw) { g.lineWidth = lw; g.strokeStyle = col; g.lineJoin = "round"; g.lineCap = "round"; g.stroke(); } };
const ell = (g, x, y, rx, ry, fill, lw = LW, rot = 0) => { g.beginPath(); g.ellipse(x, y, Math.abs(rx), Math.abs(ry), rot, 0, Math.PI * 2); fillLine(g, fill, lw); };
const line = (g, pts, lw = LW, col = LINE) => { P(g, pts, false); g.lineWidth = lw; g.strokeStyle = col; g.lineCap = "round"; g.lineJoin = "round"; g.stroke(); };
const qc = (a, c, b, n = 14) => { const o = []; for (let i = 0; i <= n; i++) { const t = i / n, s = 1 - t; o.push([s * s * a[0] + 2 * s * t * c[0] + t * t * b[0], s * s * a[1] + 2 * s * t * c[1] + t * t * b[1]]); } return o; };
const sup = (cx, cy, rx, ry, nT = 2.6, nB = 2.6, n = 64) => { const o = []; for (let i = 0; i < n; i++) { const t = i / n * Math.PI * 2, c = Math.cos(t), s = Math.sin(t), e = 2 / (s < 0 ? nT : nB); o.push([cx + rx * Math.sign(c) * Math.abs(c) ** e, cy + ry * Math.sign(s) * Math.abs(s) ** e]); } return o; };
const clip = (g, pts, fn) => { g.save(); P(g, pts); g.clip(); fn(); g.restore(); };
const softShade = (g, pts, cx, cy, r, base, sh) => { const gr = g.createRadialGradient(cx - 0.35 * r, cy - 0.4 * r, 0.1 * r, cx, cy, 1.25 * r); gr.addColorStop(0, base); gr.addColorStop(0.62, base); gr.addColorStop(1, sh); P(g, pts); g.fillStyle = gr; g.fill(); };


const inkRing = (g, pts, w0 = 7, k = 0.6, ang = Math.PI * 0.32, col = LINE) => {
  const n = pts.length; let cx = 0, cy = 0; for (const [x, y] of pts) { cx += x / n; cy += y / n; }
  const out = [], inn = [];
  pts.forEach((q, i) => { const a = pts[(i + n - 1) % n], b = pts[(i + 1) % n]; let nx = b[1] - a[1], ny = a[0] - b[0]; const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l;
    const h = 0.5 * w0 * (1 + k * Math.cos(Math.atan2(q[1] - cy, q[0] - cx) - ang)) * (1 + 0.08 * Math.sin(i * 1.7));
    out.push([q[0] + nx * h, q[1] + ny * h]); inn.push([q[0] - nx * h, q[1] - ny * h]); });
  g.beginPath(); out.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); inn.reverse().forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath();
  g.fillStyle = col; g.fill("evenodd");
};
// tapered brush stroke for limbs
const limbStroke = (g, pts, w0, w1, col = LINE) => { const n = pts.length; for (let i = 0; i < n - 1; i++) { const t = i / (n - 1); line(g, [pts[i], pts[i + 1]], w0 + (w1 - w0) * t, col); } };

// ---------- faces (measured from his close-ups; units: head radius 100) ----------
const FC = "#2b1f1c";
const EYES = {
  dot: (g, x, y) => ell(g, x, y, 8, 12.5, FC, 0),
  dash: (g, x, y) => line(g, [[x - 15, y], [x + 15, y]], 8, FC),
  ring: (g, x, y) => { ell(g, x, y, 18, 18, "#fff", 6); ell(g, x, y, 5, 5, FC, 0); },
  half: (g, x, y, s) => { g.save(); g.beginPath(); g.rect(x - 20, y - 2, 40, 30); g.clip(); ell(g, x, y - 1, 10, 11, FC, 0); g.restore(); line(g, [[x - 13, y - 2], [x + 13, y - 2]], 6, FC); },
  smug: (g, x, y, s) => { g.save(); g.beginPath(); g.rect(x - 20, y, 40, 30); g.clip(); ell(g, x + 2, y + 1, 10, 9, FC, 0); g.restore(); line(g, qc([x - 14, y + 2], [x, y - 3], [x + 14, y + 1]), 6, FC); },
  happy: (g, x, y) => line(g, qc([x - 15, y + 5], [x, y - 11], [x + 15, y + 5]), 7.5, FC),
  wink: (g, x, y) => line(g, qc([x - 14, y - 2], [x, y + 8], [x + 14, y - 2]), 7.5, FC),
  chev: (g, x, y, s) => line(g, [[x + 13 * s, y - 10], [x - 11 * s, y], [x + 13 * s, y + 10]], 7.5, FC),
};
// brow: [innerDy, outerDy, arch] ; arched thick strokes well above the eyes
const FACES = {
  neutral:   { eyes: ["dot", "dot"],   brows: [[0, 0, 6], [0, 0, 6]],       mouth: "small" },
  grin:      { eyes: ["dot", "dot"],   brows: [[-4, -2, 9], [-4, -2, 9]],   mouth: "grin" },
  beam:      { eyes: ["dash", "dash"], brows: [[-6, -4, 9], [-6, -4, 9]],   mouth: "grin" },
  smile:     { eyes: ["dot", "dot"],   brows: [[-3, -1, 7], [-3, -1, 7]],   mouth: "smile" },
  smugsmile: { eyes: ["happy", "happy"], brows: [[-4, -2, 7], [-4, -2, 7]], mouth: "smile" },
  smirk:     { eyes: ["smug", "smug"], brows: [[3, -1, 4], [-6, -10, 8]],   mouth: "smirk" },
  sly:       { eyes: ["smug", "dot"],  brows: [[6, 0, 3], [-8, -12, 9]],    mouth: "smirk" },
  bored:     { eyes: ["dash", "dash"], brows: [[-2, 0, 7], [-2, 0, 7]],     mouth: "flat" },
  sleepy:    { eyes: ["dash", "dash"], brows: [[2, 4, 3], [2, 4, 3]],       mouth: "tiny" },
  stern:     { eyes: ["half", "half"], brows: [[8, -3, 2], [8, -3, 2]],     mouth: "frown" },
  angry:     { eyes: ["half", "half"], brows: [[12, -6, 0], [12, -6, 0]],   mouth: "tinyfrown" },
  shock:     { eyes: ["ring", "ring"], brows: [[-10, -8, 8], [-10, -8, 8]], mouth: "o" },
  nervous:   { eyes: ["ring", "ring"], brows: [[-12, 2, 4], [-12, 2, 4]],   mouth: "squiggle", sweat: true },
  think:     { eyes: ["dot", "dot"],   brows: [[-8, 0, 6], [4, -6, 6]],     mouth: "tinyfrown" },
  laugh:     { eyes: ["chev", "chev"], brows: [[-6, -4, 8], [-6, -4, 8]],   mouth: "open" },
  wink:      { eyes: ["wink", "dot"],  brows: [[0, -2, 7], [-6, -8, 9]],    mouth: "grin" },
};
const RMOUTH = {
  small: (g, x, y) => line(g, [[x - 9, y + 2], [x + 9, y + 2]], 6.5, FC),
  tiny: (g, x, y) => line(g, [[x - 5, y + 4], [x + 6, y + 2]], 6, FC),
  flat: (g, x, y) => line(g, [[x - 14, y + 4], [x + 14, y + 3]], 6.5, FC),
  smile: (g, x, y) => line(g, qc([x - 30, y - 6], [x, y + 18], [x + 30, y - 6]), 7, FC),
  smirk: (g, x, y) => line(g, qc([x - 22, y + 6], [x + 4, y + 12], [x + 26, y - 6]), 7, FC),
  frown: (g, x, y) => line(g, qc([x - 30, y + 18], [x, y - 12], [x + 30, y + 18]), 7.5, FC),
  tinyfrown: (g, x, y) => { P(g, [...qc([x - 12, y + 8], [x, y - 2], [x + 12, y + 8]), ...qc([x + 12, y + 8], [x, y + 4], [x - 12, y + 8])]); fillLine(g, FC, 5, FC); },
  o: (g, x, y) => ell(g, x, y + 8, 11, 13, FC, 0),
  squiggle: (g, x, y) => { const p = []; for (let i = 0; i <= 10; i++) p.push([x - 10 + i * 2, y + 6 + 2.6 * Math.sin(i * 1.6)]); line(g, p, 4.5, FC); },
  grin: (g, x, y) => { const top = qc([x - 50, y - 8], [x, y + 4], [x + 50, y - 8], 18), bot = qc([x + 50, y - 8], [x, y + 60], [x - 50, y - 8], 18);
    P(g, [...top, ...bot]); fillLine(g, FC, 0);
    g.save(); P(g, [...top, ...bot]); g.clip(); g.fillStyle = "#ffffff"; for (let i = -3; i <= 3; i++) { const tx = x + i * 13; g.fillRect(tx - 5, y - 10, 10, 14); } g.restore();
    P(g, [...top, ...bot]); fillLine(g, null, 6, FC); },
  open: (g, x, y) => { const top = qc([x - 42, y - 6], [x, y + 2], [x + 42, y - 6], 18), bot = qc([x + 42, y - 6], [x, y + 80], [x - 42, y - 6], 18);
    P(g, [...top, ...bot]); fillLine(g, FC, 0); g.save(); P(g, [...top, ...bot]); g.clip(); g.fillStyle = "#fff"; for (let i = -2; i <= 2; i++) g.fillRect(x + i * 12 - 5, y - 10, 10, 13); ell(g, x + 4, y + 34, 18, 10, "#d8566a", 0); g.restore(); P(g, [...top, ...bot]); fillLine(g, null, 6, FC); },
};
const face = (g, cx, cy, expr, look = 0, o = {}) => {
  const F = FACES[expr] ?? FACES.neutral, ey = cy - 10, ex = 27, lx = look * 8;
  [-1, 1].forEach((s, i) => {
    const ek = o.blink && !['dash', 'happy', 'chev', 'wink'].includes(F.eyes[i]) ? 'dash' : F.eyes[i];
    EYES[ek](g, cx + s * ex + lx, ey, s);
    if (!o.noBrows) { const [di, dout, arch] = F.brows[i], by = ey - 38, a = [cx + s * 12 + lx, by + di], b = [cx + s * 46 + lx, by + dout];
      line(g, qc(a, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - arch], b), 7.5, o.browCol ?? FC); }
  });
  if (F.sweat) { P(g, [[cx + 62, cy - 52], [cx + 54, cy - 36], [cx + 62, cy - 28], [cx + 70, cy - 36]]); fillLine(g, "#8fd0f5", 3.5, FC); }
  const mx = cx + lx * 0.6, my = cy + 28;
  if (o.moustache) { for (const s of [-1, 1]) { P(g, [...qc([mx + s * 2, my - 12], [mx + s * 22, my - 18], [mx + s * 34, my - 2]), ...qc([mx + s * 34, my - 2], [mx + s * 38, my - 14], [mx + s * 30, my - 16]), [mx + s * 36, my - 12], ...qc([mx + s * 30, my - 6], [mx + s * 16, my - 4], [mx + s * 2, my - 4])]); fillLine(g, o.moustache, 3, FC); } }
  RMOUTH[o.talk ? (o.talk > 0.5 ? 'o' : 'small') : F.mouth](g, mx, my + (o.moustache ? 4 : 0));
  if (o.goatee) { P(g, [[mx - 9, my + 18], [mx + 9, my + 18], [mx + 5, my + 38], [mx, my + 44], [mx - 5, my + 38]]); fillLine(g, o.goatee, 3, FC); }
};

// ---------- hats & hair ----------
const HATS = {
  cap: (g, cx, cy, o) => { const c = o.hatCol ?? "#d9433a"; g.save(); g.translate(cx, cy); g.rotate(-7 * D2R);
    const dome = [[-80, -60], ...qc([-80, -60], [-88, -132], [0, -132]), ...qc([0, -132], [88, -132], [80, -60]), ...qc([80, -60], [0, -78], [-80, -60])];
    softShade(g, dome, 0, -100, 90, c, mulc(c, 0.7)); clip(g, dome, () => { for (const dx of [-38, 0, 38]) { g.setLineDash([6, 5]); line(g, qc([dx * 0.15, -128], [dx * 1.05, -112], [dx * 1.5, -66]), 2.6, mulc(c, 1.35)); g.setLineDash([]); line(g, qc([dx * 0.15, -128], [dx * 1.05, -112], [dx * 1.5, -66]), 2, mulc(c, 0.62)); } });
    inkRing(g, dome, 9, 0.3, Math.PI * 0.5, FC); ell(g, 0, -131, 9, 6, mulc(c, 0.85), 4);
    const vis = [...qc([-70, -70], [0, -82], [78, -70]), ...qc([78, -70], [10, -40], [-70, -70])];
    softShade(g, vis, 0, -64, 70, mulc(c, 0.9), mulc(c, 0.65)); g.setLineDash([6, 5]); line(g, qc([-56, -66], [8, -52], [64, -66]), 2.4, mulc(c, 1.35)); g.setLineDash([]); inkRing(g, vis, 8, 0.3, Math.PI * 0.5, FC); g.restore(); },
  hair: (g, cx, cy, o) => { const c = o.hair ?? "#3a2a22"; const pts = [...qc([cx - 99, cy - 10], [cx - 112, cy - 120], [cx - 10, cy - 116]), ...qc([cx - 10, cy - 116], [cx + 108, cy - 118], [cx + 99, cy - 20]), ...qc([cx + 99, cy - 20], [cx + 70, cy - 64], [cx + 20, cy - 66]), ...qc([cx + 20, cy - 66], [cx - 40, cy - 48], [cx - 58, cy - 74]), ...qc([cx - 58, cy - 74], [cx - 80, cy - 40], [cx - 99, cy - 10])]; softShade(g, pts, cx, cy - 70, 100, c, mulc(c, 0.7)); P(g, pts); fillLine(g, null); line(g, qc([cx - 30, cy - 100], [cx + 20, cy - 108], [cx + 60, cy - 90]), 4, mulc(c, 1.5)); },
  fedora: (g, cx, cy, o) => { const c = o.hatCol ?? "#3e3943", b = o.band ?? "#7c2630"; g.save(); g.translate(cx, cy - 18); g.rotate(-6 * D2R); const cr = [[-92, -48], ...qc([-92, -48], [-96, -150], [-60, -150]), ...qc([-60, -150], [0, -134], [60, -150]), ...qc([60, -150], [96, -150], [92, -48])]; softShade(g, cr, 0, -100, 100, c, mulc(c, 0.7)); clip(g, cr, () => { g.fillStyle = b; g.fillRect(-120, -82, 240, 30); line(g, [[-120, -82], [120, -82]], 2.5); }); P(g, cr); fillLine(g, null); line(g, qc([-40, -136], [0, -124], [40, -136]), 3, mulc(c, 0.6)); const br = [...qc([-150, -44], [0, -70], [150, -50]), ...qc([150, -50], [0, -14], [-150, -44])]; softShade(g, br, 0, -40, 150, mulc(c, 1.05), mulc(c, 0.72)); P(g, br); fillLine(g, null); g.restore(); },
  hardhat: (g, cx, cy, o) => { const c = o.hatCol ?? "#f5c02e"; const d = [[cx - 102, cy - 30], ...qc([cx - 102, cy - 30], [cx - 104, cy - 140], [cx, cy - 138]), ...qc([cx, cy - 138], [cx + 104, cy - 140], [cx + 102, cy - 30])]; softShade(g, d, cx, cy - 90, 100, c, mulc(c, [0.8, 0.7, 0.55])); clip(g, d, () => { g.fillStyle = mulc(c, [1.04, 1.02, 0.86]); g.fillRect(cx - 14, cy - 150, 28, 130); }); P(g, d); fillLine(g, null); P(g, [[cx - 122, cy - 32], [cx + 122, cy - 32], [cx + 116, cy - 16], [cx - 116, cy - 16]]); fillLine(g, mulc(c, 0.9)); },
  straw: (g, cx, cy, o) => { const c = "#e9c86f"; const br = sup(cx, cy - 40, 172, 30, 2, 2); softShade(g, br, cx, cy - 40, 170, c, mulc(c, [0.8, 0.72, 0.6])); clip(g, br, () => { for (let i = -10; i <= 10; i++) line(g, [[cx + i * 18, cy - 70], [cx + i * 22, cy - 10]], 1.6, "#c99b42"); }); P(g, br); fillLine(g, null); const cr = [[cx - 82, cy - 46], ...qc([cx - 82, cy - 46], [cx - 84, cy - 132], [cx, cy - 130]), ...qc([cx, cy - 130], [cx + 84, cy - 132], [cx + 82, cy - 46])]; softShade(g, cr, cx, cy - 90, 90, c, mulc(c, [0.8, 0.72, 0.6])); clip(g, cr, () => { g.fillStyle = "#c0392b"; g.fillRect(cx - 100, cy - 78, 200, 22); }); P(g, cr); fillLine(g, null); },
  pilot: (g, cx, cy, o) => { const c = "#28324f"; const top = [[cx - 92, cy - 40], [cx - 118, cy - 112], ...qc([cx - 118, cy - 112], [cx, cy - 140], [cx + 118, cy - 112]), [cx + 92, cy - 40]]; softShade(g, top, cx, cy - 90, 110, c, mulc(c, 0.7)); P(g, top); fillLine(g, null); P(g, [[cx - 94, cy - 64], [cx + 94, cy - 64], [cx + 92, cy - 40], [cx - 92, cy - 40]]); fillLine(g, "#1a2238"); line(g, [[cx - 90, cy - 58], [cx + 90, cy - 58]], 3.5, "#e5c158"); P(g, [...qc([cx - 80, cy - 42], [cx, cy - 52], [cx + 80, cy - 42]), ...qc([cx + 80, cy - 42], [cx, cy - 14], [cx - 80, cy - 42])]); fillLine(g, "#14182a"); ell(g, cx, cy - 92, 10, 10, "#e5c158", 3); for (const s of [-1, 1]) { P(g, [[cx + s * 8, cy - 96], [cx + s * 40, cy - 104], [cx + s * 34, cy - 88], [cx + s * 8, cy - 86]]); fillLine(g, "#e5c158", 2.5); } },
  beanie: (g, cx, cy, o) => { const c = o.hatCol ?? "#c0392b"; const d = [[cx - 101, cy - 34], ...qc([cx - 101, cy - 34], [cx - 104, cy - 150], [cx, cy - 146]), ...qc([cx, cy - 146], [cx + 104, cy - 150], [cx + 101, cy - 34])]; softShade(g, d, cx, cy - 90, 100, c, mulc(c, 0.7)); clip(g, d, () => { for (let i = -6; i <= 6; i++) line(g, [[cx + i * 16, cy - 40], [cx + i * 13, cy - 150]], 2, mulc(c, 0.8)); }); P(g, d); fillLine(g, null); P(g, sup(cx, cy - 40, 106, 20, 2.2, 2.2)); fillLine(g, mulc(c, 0.88)); ell(g, cx, cy - 152, 18, 16, mulc(c, 1.15)); },
  tophat: (g, cx, cy, o) => { const c = "#24222a"; P(g, [[cx - 68, cy - 70], [cx - 74, cy - 230], [cx + 74, cy - 230], [cx + 68, cy - 70]]); fillLine(g, c); g.fillStyle = "#7c2630"; g.fillRect(cx - 69, cy - 104, 138, 26); line(g, [[cx - 69, cy - 104], [cx + 69, cy - 104]], 2.5); line(g, [[cx - 69, cy - 78], [cx + 69, cy - 78]], 2.5); P(g, sup(cx, cy - 70, 112, 16, 2, 2)); fillLine(g, c); line(g, [[cx - 50, cy - 210], [cx - 46, cy - 120]], 5, "#4a4752"); },
  laurel: (g, cx, cy) => { for (const s of [-1, 1]) for (let i = 0; i < 7; i++) { const a = (205 + i * 20) * D2R, x = cx + s * -Math.cos(a) * 98, y = cy - 20 + Math.sin(a) * 92; ell(g, x, y, 15, 7, i % 2 ? "#79a53e" : "#5f8a30", 2.6, s * (0.7 + i * 0.3)); } },
  bald: (g, cx, cy, o) => { for (const s of [-1, 1]) ell(g, cx + s * 94, cy - 6, 20, 30, o.hair ?? "#f2f0ea", 3.5); },
  bun: (g, cx, cy, o) => { HATS.hair(g, cx, cy, o); },
  long: (g, cx, cy, o) => { HATS.hair(g, cx, cy, o); },
  pigtails: (g, cx, cy, o) => { HATS.hair(g, cx, cy, o); },
  curly: (g, cx, cy, o) => { const c = o.hair ?? "#1e1714"; for (let i = 0; i < 9; i++) { const a = (195 + i * 19) * D2R; ell(g, cx + Math.cos(a) * 92, cy - 30 + Math.sin(a) * 86, 30, 28, i % 2 ? c : mulc(c, 1.2), 3.5); } },
  spiky: (g, cx, cy, o) => { const c = o.hair ?? "#f2f0ea", pts = []; for (let i = 0; i <= 12; i++) { const a = (188 + i * 164 / 12) * D2R, r = i % 2 ? 100 : 140; pts.push([cx + Math.cos(a) * r, cy - 22 + Math.sin(a) * r * 0.95]); } softShade(g, pts, cx, cy - 80, 120, c, mulc(c, 0.8)); P(g, pts); fillLine(g, null); },
};
const HAIR_BEHIND = {
  bun: (g, cx, cy, o) => ell(g, cx + 10, cy - 116, 40, 34, o.hair ?? "#2b211c"),
  long: (g, cx, cy, o) => { const c = o.hair ?? "#6b4226", pts = sup(cx, cy + 40, 110, 128, 2.2, 3); softShade(g, pts, cx, cy, 130, c, mulc(c, 0.7)); P(g, pts); fillLine(g, null); },
  pigtails: (g, cx, cy, o) => { for (const s of [-1, 1]) { ell(g, cx + s * 118, cy + 6, 30, 46, o.hair ?? "#5a3b2a", LW, s * -0.4); ell(g, cx + s * 96, cy - 30, 9, 9, "#e2453c", 3); } },
  curly: (g, cx, cy, o) => { const c = o.hair ?? "#1e1714"; for (let i = 0; i < 12; i++) { const a = (150 + i * 22) * D2R; ell(g, cx + Math.cos(a) * 108, cy - 10 + Math.sin(a) * 100, 36, 34, c, 3.5); } },
};

// ---------- clothes painted on the pill body ----------
const OUTFIT = {
  overalls: (g, b, o) => { const sl = o.top ?? "#f2b733"; for (const sd of [-1, 1]) { P(g, sup(b.cx + sd * (b.w / 2 - 6), b.y0 + 44, 26, 40, 2, 2)); fillLine(g, mulc(sl, 0.92), 3); }
    OUTFIT._overalls(g, b, o);
    g.setLineDash([7, 6]); line(g, [[b.cx - 30, b.y0 + 72], [b.cx + 30, b.y0 + 72], [b.cx + 30, b.y0 + 116], [b.cx - 30, b.y0 + 116], [b.cx - 30, b.y0 + 72]], 2.2, "#f2c14e"); line(g, [[b.x0 - 10, b.y0 + 124], [b.x1 + 10, b.y0 + 128]], 2.2, "#f2c14e"); g.setLineDash([]);
    for (let i = 0; i < 3; i++) line(g, qc([b.cx - 40 + i * 30, b.y1 - 70], [b.cx - 36 + i * 30, b.y1 - 40], [b.cx - 42 + i * 30, b.y1 - 12]), 2.2, mulc(o.pants ?? "#5d86b8", 0.75)); },
  _overalls: (g, b, o) => { g.fillStyle = o.top ?? "#f2b733"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40); const den = o.pants ?? "#5d86b8"; P(g, [[b.cx - 46, b.y0 + 62], [b.cx + 46, b.y0 + 62], [b.cx + 50, b.y0 + 116], [b.x1 + 20, b.y0 + 120], [b.x1 + 20, b.y1 + 20], [b.x0 - 20, b.y1 + 20], [b.x0 - 20, b.y0 + 120], [b.cx - 50, b.y0 + 116]]); fillLine(g, den, 3); for (const s of [-1, 1]) { line(g, [[b.cx + s * 40, b.y0 + 64], [b.cx + s * 52, b.y0 - 5]], 14, LINE); line(g, [[b.cx + s * 40, b.y0 + 64], [b.cx + s * 52, b.y0 - 5]], 9, den); ell(g, b.cx + s * 38, b.y0 + 70, 6, 6, "#e5c158", 2.5); } P(g, [[b.cx - 26, b.y0 + 80], [b.cx + 26, b.y0 + 80], [b.cx + 26, b.y0 + 112], [b.cx - 26, b.y0 + 112]]); fillLine(g, mulc(den, 0.92), 2.5); g.setLineDash([5, 5]); line(g, [[b.cx - 22, b.y0 + 84], [b.cx + 22, b.y0 + 84]], 1.6, "#e5c158"); g.setLineDash([]); if (o.patch) { P(g, [[b.cx - 12, b.y0 + 88], [b.cx + 12, b.y0 + 88], [b.cx + 12, b.y0 + 108], [b.cx - 12, b.y0 + 108]]); fillLine(g, o.patch, 2); } },
  suit: (g, b, o) => { const c = o.top ?? "#2b2f3d"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40); P(g, [[b.cx - 30, b.y0 - 10], [b.cx + 30, b.y0 - 10], [b.cx, b.y0 + 96]]); fillLine(g, o.shirt ?? "#f6f3ee", 3); if (o.tie) { P(g, [[b.cx - 7, b.y0 + 8], [b.cx + 7, b.y0 + 8], [b.cx + 12, b.y0 + 74], [b.cx, b.y0 + 90], [b.cx - 12, b.y0 + 74]]); fillLine(g, o.tie, 3); } for (const s of [-1, 1]) { P(g, [[b.cx + s * 30, b.y0 - 10], [b.cx + s * 60, b.y0 + 4], [b.cx + s * 38, b.y0 + 44], [b.cx + s * 6, b.y0 + 110]]); fillLine(g, mulc(c, 1.15), 3); } if (o.trim) for (const s of [-1, 1]) line(g, [[b.cx + s * 31, b.y0 - 6], [b.cx + s * 5, b.y0 + 108]], 3, o.trim); ell(g, b.cx, b.y0 + 132, 4.5, 4.5, LINE, 0); ell(g, b.cx, b.y0 + 168, 4.5, 4.5, LINE, 0); },
  trench: (g, b, o) => { OUTFIT.suit(g, b, { ...o, top: o.top ?? "#c09257" }); g.fillStyle = mulc(o.top ?? "#c09257", 0.75); g.fillRect(b.x0 - 20, b.y0 + 150, b.w + 40, 16); line(g, [[b.x0 - 20, b.y0 + 150], [b.x1 + 20, b.y0 + 150]], 2.5); line(g, [[b.x0 - 20, b.y0 + 166], [b.x1 + 20, b.y0 + 166]], 2.5); for (const s of [-1, 1]) for (const k of [118, 186]) ell(g, b.cx + s * 26, b.y0 + k, 5, 5, "#4a3222", 2); },
  lab: (g, b, o) => { OUTFIT.suit(g, b, { ...o, top: "#f4f6f8", shirt: o.shirt ?? "#8dbbe4" }); P(g, [[b.cx + 22, b.y0 + 96], [b.cx + 52, b.y0 + 96], [b.cx + 52, b.y0 + 120], [b.cx + 22, b.y0 + 120]]); fillLine(g, "#e9edf1", 2.5); line(g, [[b.cx + 30, b.y0 + 86], [b.cx + 30, b.y0 + 104]], 4, "#3d6fb5"); line(g, [[b.cx + 41, b.y0 + 84], [b.cx + 41, b.y0 + 104]], 4, "#c0392b"); },
  toga: (g, b, o) => { g.fillStyle = "#f3eee2"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40); P(g, [[b.x0 - 20, b.y0 + 4], [b.x0 + 10, b.y0 - 20], [b.x1 + 20, b.y1 - 40], [b.x1 + 20, b.y1 + 10]]); fillLine(g, o.sash ?? "#6b3c8f", 3); for (let i = 0; i < 3; i++) line(g, qc([b.x0, b.y0 + 70 + i * 40], [b.cx - 10, b.y0 + 84 + i * 40], [b.cx + 30, b.y0 + 110 + i * 40]), 2.2, "#cfc6b2"); },
  hoodie: (g, b, o) => { const c = o.top ?? "#3f8f6f"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40); P(g, sup(b.cx, b.y0 + 4, 52, 20, 2, 2)); fillLine(g, mulc(c, 0.86), 3); for (const s of [-1, 1]) line(g, [[b.cx + s * 12, b.y0 + 18], [b.cx + s * 14, b.y0 + 62]], 3, "#f4f1ea"); P(g, [[b.cx - 44, b.y0 + 140], [b.cx + 44, b.y0 + 140], [b.cx + 52, b.y0 + 186], [b.cx - 52, b.y0 + 186]]); fillLine(g, mulc(c, 0.92), 3); if (o.print) ell(g, b.cx, b.y0 + 96, 20, 20, o.print, 3); },
  vest: (g, b, o) => { g.fillStyle = o.top ?? "#5c6b7a"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40); for (const s of [-1, 1]) { P(g, [[b.cx + s * 12, b.y0 - 20], [b.cx + s * 90, b.y0 - 20], [b.cx + s * 90, b.y1 + 20], [b.cx + s * 10, b.y1 + 20]]); fillLine(g, "#ff8a1f", 3); } for (const y of [b.y0 + 100, b.y0 + 140]) { g.fillStyle = "#eef3f5"; g.fillRect(b.x0 - 20, y, b.w + 40, 12); line(g, [[b.x0 - 20, y], [b.x1 + 20, y]], 2); line(g, [[b.x0 - 20, y + 12], [b.x1 + 20, y + 12]], 2); } },
  pilot: (g, b, o) => { OUTFIT.suit(g, b, { ...o, top: "#28324f", tie: "#1a2238", trim: "#e5c158" }); for (const s of [-1, 1]) { P(g, [[b.cx + s * 40, b.y0 - 2], [b.cx + s * 74, b.y0 + 4], [b.cx + s * 72, b.y0 + 16], [b.cx + s * 40, b.y0 + 12]]); fillLine(g, "#e5c158", 2.5); } },
  school: (g, b, o) => { g.fillStyle = o.top ?? "#ffffff"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40); for (const s of [-1, 1]) { P(g, [[b.cx, b.y0 + 4], [b.cx + s * 34, b.y0 - 6], [b.cx + s * 24, b.y0 + 22]]); fillLine(g, "#ffffff", 2.5); } if (o.tie) { P(g, [[b.cx - 7, b.y0 + 8], [b.cx + 7, b.y0 + 8], [b.cx + 11, b.y0 + 70], [b.cx, b.y0 + 84], [b.cx - 11, b.y0 + 70]]); fillLine(g, o.tie, 3); } g.fillStyle = o.pants ?? "#3b5b9a"; g.fillRect(b.x0 - 20, b.y1 - 46, b.w + 40, 80); line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 3); if (o.backpack) for (const s of [-1, 1]) line(g, [[b.cx + s * 50, b.y0 - 10], [b.cx + s * 56, b.y1 - 50]], 12, o.backpack); },
  tee: (g, b, o) => { g.fillStyle = o.top ?? "#4f7fb8"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40); line(g, qc([b.cx - 26, b.y0 - 4], [b.cx, b.y0 + 20], [b.cx + 26, b.y0 - 4]), 3); g.fillStyle = o.pants ?? "#3b3f52"; g.fillRect(b.x0 - 20, b.y1 - 46, b.w + 40, 80); line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 3); },
};

// ---------- props (thin outline style) ----------
const PROPS = {
  pipe: (g, x, y) => { line(g, qc([x, y], [x + 22, y + 14], [x + 40, y + 14]), 9); line(g, qc([x, y], [x + 22, y + 14], [x + 40, y + 14]), 5, "#3a271c"); P(g, [[x + 34, y - 10], [x + 60, y - 10], [x + 57, y + 20], [x + 46, y + 26], [x + 37, y + 20]]); fillLine(g, "#6a3f22", 3.5); ell(g, x + 47, y - 10, 13, 4, "#ff8a3d", 3); },
  clipboard: (g, x, y) => { P(g, [[x - 28, y - 40], [x + 28, y - 40], [x + 28, y + 34], [x - 28, y + 34]]); fillLine(g, "#b07a45", 3.5); P(g, [[x - 21, y - 30], [x + 21, y - 30], [x + 21, y + 27], [x - 21, y + 27]]); fillLine(g, "#fff", 2); for (let i = 0; i < 4; i++) line(g, [[x - 14, y - 18 + i * 11], [x + 14, y - 18 + i * 11]], 2, "#8a8a9a"); },
  flask: (g, x, y) => { const f = [[x - 7, y - 40], [x + 7, y - 40], [x + 7, y - 18], [x + 26, y + 18], [x - 26, y + 18], [x - 7, y - 18]]; P(g, f); fillLine(g, "#e9f6ff", 0); clip(g, f, () => { g.fillStyle = "#55e08a"; g.fillRect(x - 30, y - 2, 60, 24); }); P(g, f); fillLine(g, null, 3.5); ell(g, x + 6, y - 54, 6, 6, "#9cf0b8", 2.5); ell(g, x - 4, y - 70, 4, 4, "#9cf0b8", 2.5); },
  pitchfork: (g, x, y) => { line(g, [[x, y + 150], [x, y - 140]], 9); line(g, [[x, y + 150], [x, y - 140]], 5, "#a8743f"); line(g, [[x - 22, y - 140], [x + 22, y - 140]], 6); for (const dx of [-22, 0, 22]) line(g, [[x + dx, y - 140], [x + dx, y - 186]], 4.5); },
  wrench: (g, x, y) => { line(g, [[x, y], [x + 10, y - 60]], 13); line(g, [[x, y], [x + 10, y - 60]], 8, "#b6bec7"); ell(g, x + 12, y - 70, 17, 17, "#b6bec7", 3.5); ell(g, x + 12, y - 82, 7, 9, "#7a4a12", 0); },
  briefcase: (g, x, y) => { P(g, [[x - 36, y + 8], [x + 36, y + 8], [x + 36, y + 56], [x - 36, y + 56]]); fillLine(g, "#5a3524", 3.5); line(g, qc([x - 12, y + 8], [x, y - 10], [x + 12, y + 8]), 4); P(g, [[x - 5, y + 20], [x + 5, y + 20], [x + 5, y + 30], [x - 5, y + 30]]); fillLine(g, "#e5c158", 2); },
  scroll: (g, x, y) => { P(g, sup(x, y, 11, 36, 4, 4)); fillLine(g, "#f2e2b8", 3); for (const s of [-1, 1]) ell(g, x, y + s * 36, 15, 6, "#d9c08a", 3); },
  phone: (g, x, y) => { P(g, sup(x, y, 12, 22, 4, 4)); fillLine(g, "#22232b", 3); P(g, sup(x, y - 1, 9, 17, 4, 4)); fillLine(g, "#7cc4ff", 0); },
  book: (g, x, y) => { P(g, [[x - 32, y - 22], [x, y - 16], [x + 32, y - 22], [x + 32, y + 22], [x, y + 28], [x - 32, y + 22]]); fillLine(g, "#fff", 3); line(g, [[x, y - 16], [x, y + 28]], 2.5); },
  magnifier: (g, x, y) => { line(g, [[x, y], [x + 20, y - 24]], 10); line(g, [[x, y], [x + 20, y - 24]], 6, "#5a3524"); ell(g, x + 34, y - 44, 22, 22, "rgba(200,235,255,0.6)", 4.5); },
  coffee: (g, x, y) => { P(g, [[x - 14, y - 20], [x + 14, y - 20], [x + 11, y + 20], [x - 11, y + 20]]); fillLine(g, "#fff", 3); g.fillStyle = "#b0784a"; g.fillRect(x - 12, y - 6, 24, 10); P(g, [[x - 17, y - 27], [x + 17, y - 27], [x + 17, y - 19], [x - 17, y - 19]]); fillLine(g, "#5a3524", 2.5); },
  coin: (g, x, y) => { ell(g, x, y, 22, 22, "#f2c14e", 3.5); ell(g, x, y, 15, 15, null, 2); },
};

// ---------- the character ----------
// o: { kid, top, pants, shoes, outfit, tie, shirt, trim, hat, hatCol, band, hair, hairStyle, glasses, beard, moustache, goatee, backpack, sash, print, patch, laurel }
// opts: { pose: "stand"|"sit", expr, look, L, R, propL, propR, lean, headTilt, flip }
const rickBody = (g, o, opts = {}) => {
  const { pose = "stand", expr = "neutral", look = 0, L = "hang", R = "hang", propL = null, propR = null, headTilt = 0, weight = 1 } = opts;
  const kid = !!o.kid, BW = kid ? 62 : 66, BH = kid ? 170 : 225, LL = kid ? 175 : 255;
  const bodyBot = pose === "sit" ? 0 : -LL, bodyTop = bodyBot - BH;
  const hcy = bodyTop - 92 + 30, hcx = 0;
  const legCol = FC, limb = 11.5 * weight;
  const b = { cx: 0, x0: -BW, x1: BW, y0: bodyTop, y1: bodyBot, w: 2 * BW, h: BH };
  // legs
  if (pose === "sit") {
    for (const s of [-1, 1]) { const hx = s * 22, kx = s * 30, ky = bodyBot + 8, fy = bodyBot + LL * 0.66; limbStroke(g, qc([hx, bodyBot - 10], [kx + s * 2, ky - 4], [kx, ky + 6], 6), limb, limb, legCol); limbStroke(g, qc([kx, ky + 6], [kx + s * 4, (ky + fy) / 2], [kx + s * 2, fy], 10), limb, limb * 0.92, legCol); ell(g, kx + s * 12, fy + 2, 19 * weight, 9.5 * weight, o.shoes ?? FC, 0); }
  } else {
    for (const s of [-1, 1]) { const ph = opts.walk == null ? 0 : Math.sin(2 * Math.PI * (opts.walk + (s > 0 ? 0.5 : 0))), up = Math.max(0, ph) * 34, sw = ph * 10;
      const hx = s * 24, fx = hx + s * 2 + sw, fy = -6 - up; limbStroke(g, qc([hx, bodyBot - 10], [hx + s * 4 + sw * 0.5 + up * 0.4 * s, bodyBot + LL * 0.5 - up * 0.3], [fx, fy], 12), limb, limb * 0.92, legCol); ell(g, fx + s * 12, fy + 1, 19 * weight, 9.5 * weight, o.shoes ?? FC, 0); }
  }
  // backpack / long hair behind
  if (o.backpack) { P(g, sup(0, bodyTop + BH * 0.42, BW + 20, BH * 0.4, 3, 3)); fillLine(g, o.backpack, LW); }
  // arms (behind-the-body ones first)
  const sh = (s) => [s * (BW - 8), bodyTop + 52];
  const ARM = {
    hang: (s) => [sh(s), [s * (BW + 16), bodyTop + 120], [s * (BW + 12), bodyTop + 190]],
    hip: (s) => [sh(s), [s * (BW + 50), bodyTop + 110], [s * (BW - 2), bodyTop + 150]],
    wave: (s) => [sh(s), [s * (BW + 52), bodyTop + 20], [s * (BW + 62), bodyTop - 70]],
    up: (s) => [sh(s), [s * (BW + 40), bodyTop - 20], [s * (BW + 34), bodyTop - 110]],
    point: (s) => [sh(s), [s * (BW + 60), bodyTop + 50], [s * (BW + 120), bodyTop + 34]],
    hold: (s) => [sh(s), [s * (BW + 26), bodyTop + 130], [s * (BW - 30), bodyTop + 118]],
    holdUp: (s) => [sh(s), [s * (BW + 40), bodyTop + 120], [s * (BW + 34), bodyTop + 50]],
    staff: (s) => [sh(s), [s * (BW + 30), bodyTop + 120], [s * (BW + 34), bodyTop + 96]],
    chin: (s) => [sh(s), [s * (BW + 20), bodyTop + 110], [s * 20, hcy + 92]],
    mouth: (s) => [sh(s), [s * (BW + 34), bodyTop + 90], [s * 44, hcy + 56]],
    cross: (s) => [sh(s), [s * (BW + 10), bodyTop + 110], [-s * 26, bodyTop + 96]],
    thumb: (s) => [sh(s), [s * (BW + 44), bodyTop + 80], [s * (BW + 70), bodyTop + 34]],
  };
  const front = new Set(["hold", "chin", "mouth", "cross"]);
  const armPts = (s, pose) => { if (pose && typeof pose === 'object') { const A = (ARM[pose.a] ?? ARM.hang)(s), B = (ARM[pose.b] ?? ARM.hang)(s), t = pose.t; return A.map((p, i) => [p[0] + (B[i][0] - p[0]) * t, p[1] + (B[i][1] - p[1]) * t]); } return (ARM[pose] ?? ARM.hang)(s); };
  const pname = (p) => (p && typeof p === 'object' ? (p.t < 0.5 ? p.a : p.b) : p);
  const drawArm = (s, pose0, prop) => {
    const [a, k, h] = armPts(s, pose0), pose = pname(pose0);
    limbStroke(g, qc(a, k, h, 10), limb, limb * 0.9);
    if (prop && PROPS[prop] && prop !== "pipe") PROPS[prop](g, h[0], h[1]);
    ell(g, h[0], h[1], 10.5 * weight, 10.5 * weight, FC, 0);
    if (pose === "point") line(g, [[h[0], h[1]], [h[0] + s * 22, h[1] - 3]], 7, FC);
    if (pose === "thumb") line(g, [[h[0], h[1]], [h[0] + s * 4, h[1] - 22]], 7, FC);
  };
  [[-1, L, propL], [1, R, propR]].forEach(([s, p, pr]) => { if (!front.has(pname(p))) drawArm(s, p, pr); });
  // body pill
  const bcy = (bodyTop + bodyBot) / 2, pill = sup(0, bcy, BW, BH / 2, 2.2, 2.5).map(([x, y]) => [x * (1 + 0.13 * (y - bcy) / (BH / 2)), y]);
  g.save(); P(g, pill); g.clip(); (OUTFIT[o.outfit ?? "tee"])(g, b, o);
  const shg = g.createLinearGradient(-BW, 0, BW, 0); shg.addColorStop(0, "rgba(255,255,255,0.10)"); shg.addColorStop(0.55, "rgba(0,0,0,0)"); shg.addColorStop(1, "rgba(30,15,40,0.22)"); g.fillStyle = shg; g.fillRect(-BW - 10, bodyTop - 10, 2 * BW + 20, BH + 20);
  g.restore();
  inkRing(g, pill, 11 * weight, 0.35, Math.PI * 0.5, FC);
  [[-1, L, propL], [1, R, propR]].forEach(([s, p, pr]) => { if (front.has(pname(p))) drawArm(s, p, pr); });
  // head
  g.save(); if (headTilt) { g.translate(hcx, hcy + 90); g.rotate(headTilt * D2R); g.translate(-hcx, -(hcy + 90)); }
  if (HAIR_BEHIND[o.hairStyle] && !["hardhat", "pilot"].includes(o.hat)) HAIR_BEHIND[o.hairStyle](g, hcx, hcy, o);
  const hp = sup(hcx, hcy, 102, 95, 2.05, 2.25, 80);
  softShade(g, hp, hcx, hcy, 100, HEAD, HEAD_SH); inkRing(g, hp, 12 * weight, 0.35, Math.PI * 0.5, FC);
  if (o.beard) { const bc = o.beard, top = hcy + 62;
    const bp = [[hcx - 72, top - 18], ...qc([hcx - 72, top - 18], [hcx - 92, top + 70], [hcx - 40, top + 104]), ...qc([hcx - 40, top + 104], [hcx - 20, top + 92], [hcx, top + 118]), ...qc([hcx, top + 118], [hcx + 20, top + 92], [hcx + 40, top + 104]), ...qc([hcx + 40, top + 104], [hcx + 92, top + 70], [hcx + 72, top - 18]), ...qc([hcx + 72, top - 18], [hcx, top + 20], [hcx - 72, top - 18])];
    softShade(g, bp, hcx, top + 40, 90, bc, mulc(bc, 0.82)); inkRing(g, bp, 9 * weight, 0.3, Math.PI * 0.5, FC);
    for (const dx of [-36, -12, 12, 36]) line(g, qc([hcx + dx, top + 34], [hcx + dx * 1.15, top + 62], [hcx + dx * 0.9, top + 88]), 3, mulc(bc, 0.78)); }
  g.save(); g.translate(hcx, hcy - 8); g.scale(1.2, 1.2); g.translate(-hcx, -(hcy - 8));
  face(g, hcx, hcy, expr, look, { blink: opts.blink, talk: opts.talk, moustache: o.moustache, goatee: o.goatee, browCol: o.beard && o.hairStyle === "bald" ? "#9a958c" : LINE });
  g.restore();
  
  if (o.glasses === "goggles") { line(g, [[hcx - 100, hcy + 6], [hcx + 100, hcy + 6]], 9, "#3b3f52"); for (const s of [-1, 1]) ell(g, hcx + s * 30, hcy + 10, 22, 20, "rgba(190,232,255,0.55)", 5); }
  else if (o.glasses === "aviator") { for (const s of [-1, 1]) { P(g, [[hcx + s * 6, hcy - 4], [hcx + s * 54, hcy - 6], [hcx + s * 50, hcy + 20], [hcx + s * 30, hcy + 28], [hcx + s * 10, hcy + 16]]); fillLine(g, "#2a2f3a", 3.5); } line(g, [[hcx - 6, hcy - 2], [hcx + 6, hcy - 2]], 3.5); }
  else if (o.glasses === "round") { for (const s of [-1, 1]) ell(g, hcx + s * 30, hcy + 10, 20, 18, "rgba(255,255,255,0.25)", 4); line(g, [[hcx - 10, hcy + 8], [hcx + 10, hcy + 8]], 4); }
  const hk = o.hat ?? o.hairStyle ?? (o.hair ? "hair" : null);
  const FIT = { cap: [14, 1], fedora: [30, 0.9], hardhat: [28, 0.84], straw: [30, 0.95], pilot: [16, 0.86], beanie: [26, 0.84], tophat: [24, 0.95], hair: [10, 1], bun: [10, 1], long: [10, 1], pigtails: [10, 1], spiky: [6, 1], curly: [10, 1] };
  if (hk && HATS[hk]) { const [dy, sx] = FIT[hk] ?? [0, 1]; g.save(); g.translate(hcx, hcy - dy); g.scale(sx, 1); HATS[hk](g, 0, 0, o); g.restore(); }
  if (o.laurel) HATS.laurel(g, hcx, hcy, o);
  if (propL === "pipe" || propR === "pipe") PROPS.pipe(g, hcx + 30, hcy + 30);
  g.restore();
};
export const SIT_LIFT = (kid) => 0; // in pose "sit" the origin is the seat (bottom of the body)

// squash & stretch around the feet; everything else lives in rickBody
export const rick = (g, o, opts = {}) => { const q = opts.squash || 0; if (!q) return rickBody(g, o, opts); g.save(); g.scale(1 + q, 1 - q); rickBody(g, o, opts); g.restore(); };


// ---------- story additions, same locked look (thick FC ink, soft shade, painted detail) ----------
OUTFIT.dress = (g, b, o) => {
  const c = o.top ?? "#8a4f7d"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  // white collar, buttons, belt, skirt pleats
  for (const s of [-1, 1]) { P(g, [[b.cx, b.y0 + 6], [b.cx + s * 40, b.y0 - 6], [b.cx + s * 30, b.y0 + 26]]); fillLine(g, "#f6f1e6", 3); }
  for (const k of [50, 80]) ell(g, b.cx, b.y0 + k, 5, 5, "#f6f1e6", 2.5);
  g.fillStyle = mulc(c, 0.7); g.fillRect(b.x0 - 20, b.y0 + 108, b.w + 40, 14); line(g, [[b.x0 - 20, b.y0 + 108], [b.x1 + 20, b.y0 + 108]], 2.5); line(g, [[b.x0 - 20, b.y0 + 122], [b.x1 + 20, b.y0 + 122]], 2.5);
  for (let i = -2; i <= 2; i++) line(g, [[b.cx + i * 22, b.y0 + 130], [b.cx + i * 30, b.y1 + 10]], 2.2, mulc(c, 0.72));
};
HATS.flatcap = (g, cx, cy, o) => { const c = o.hatCol ?? "#6b5a48"; g.save(); g.translate(cx, cy - 12); g.rotate(-5 * D2R);
  const top = [[-84, -62], ...qc([-84, -62], [-92, -128], [10, -126]), ...qc([10, -126], [104, -120], [96, -62]), ...qc([96, -62], [10, -74], [-84, -62])];
  softShade(g, top, 0, -100, 95, c, mulc(c, 0.7)); clip(g, top, () => { for (let i = -5; i <= 5; i++) line(g, [[i * 18, -130], [i * 20, -60]], 1.6, mulc(c, 0.8)); });
  inkRing(g, top, 9, 0.3, Math.PI * 0.5, FC); ell(g, 6, -124, 8, 5, mulc(c, 0.85), 3.5);
  const vis = [...qc([-66, -66], [10, -78], [86, -66]), ...qc([86, -66], [20, -46], [-66, -66])]; softShade(g, vis, 0, -60, 70, mulc(c, 0.9), mulc(c, 0.62)); inkRing(g, vis, 8, 0.3, Math.PI * 0.5, FC); g.restore(); };
HATS.bowler = (g, cx, cy, o) => { const c = o.hatCol ?? "#2a2428"; g.save(); g.translate(cx, cy - 14); g.rotate(-4 * D2R);
  const dome = [[-74, -70], ...qc([-74, -70], [-80, -170], [0, -168]), ...qc([0, -168], [80, -170], [74, -70])];
  softShade(g, dome, 0, -120, 85, c, mulc(c, 0.6)); clip(g, dome, () => { g.fillStyle = "#4a2a2e"; g.fillRect(-90, -96, 180, 22); line(g, [[-30, -150], [-20, -110]], 6, mulc(c, 1.8)); }); inkRing(g, dome, 9, 0.3, Math.PI * 0.5, FC);
  const br = sup(0, -70, 112, 15, 2, 2); softShade(g, br, 0, -70, 110, mulc(c, 1.1), mulc(c, 0.7)); inkRing(g, br, 8, 0.3, Math.PI * 0.5, FC); g.restore(); };
HATS.gendarme = (g, cx, cy, o) => { const c = "#26304d"; g.save(); g.translate(cx, cy - 10);
  const top = [[-82, -62], [-90, -146], ...qc([-90, -146], [0, -158], [90, -146]), [82, -62]]; softShade(g, top, 0, -110, 95, c, mulc(c, 0.65));
  clip(g, top, () => { g.fillStyle = "#b52a32"; g.fillRect(-100, -150, 200, 16); g.fillStyle = "#e5c158"; g.fillRect(-100, -86, 200, 8); }); inkRing(g, top, 9, 0.3, Math.PI * 0.5, FC);
  ell(g, 0, -114, 11, 13, "#e5c158", 4);
  const vis = [...qc([-70, -64], [0, -72], [70, -64]), ...qc([70, -64], [0, -40], [-70, -64])]; softShade(g, vis, 0, -58, 70, "#141826", "#0b0d16"); inkRing(g, vis, 8, 0.3, Math.PI * 0.5, FC); g.restore(); };
OUTFIT.uniform = (g, b, o) => { OUTFIT.suit(g, b, { ...o, top: "#26304d", tie: "#141826", trim: "#e5c158" }); for (const k of [120, 150, 180]) ell(g, b.cx, b.y0 + k, 5, 5, "#e5c158", 2.5); P(g, [[b.cx + 30, b.y0 + 40], [b.cx + 52, b.y0 + 40], [b.cx + 52, b.y0 + 62], [b.cx + 41, b.y0 + 70], [b.cx + 30, b.y0 + 62]]); fillLine(g, "#e5c158", 2.5); };
OUTFIT.apron = (g, b, o) => { OUTFIT.tee(g, b, o); P(g, [[b.cx - 46, b.y0 + 40], [b.cx + 46, b.y0 + 40], [b.cx + 56, b.y1 + 20], [b.cx - 56, b.y1 + 20]]); fillLine(g, "#f1ece0", 3); line(g, [[b.cx - 46, b.y0 + 40], [b.cx - 40, b.y0 - 10]], 3); line(g, [[b.cx + 46, b.y0 + 40], [b.cx + 40, b.y0 - 10]], 3); P(g, [[b.cx - 22, b.y0 + 110], [b.cx + 22, b.y0 + 110], [b.cx + 22, b.y0 + 140], [b.cx - 22, b.y0 + 140]]); fillLine(g, "#e6dfd0", 2.5); };
PROPS.envelope = (g, x, y) => { P(g, [[x - 34, y - 22], [x + 34, y - 22], [x + 34, y + 22], [x - 34, y + 22]]); fillLine(g, "#efe3c4", 4, FC); line(g, [[x - 34, y - 22], [x, y + 4], [x + 34, y - 22]], 3.5, FC); ell(g, x, y + 4, 7, 7, "#b52a32", 2.5); P(g, [[x - 20, y - 30], [x + 18, y - 30], [x + 18, y - 22], [x - 20, y - 22]]); fillLine(g, "#7fae5a", 2.5, FC); };
PROPS.bill = (g, x, y) => { P(g, [[x - 26, y - 30], [x + 26, y - 30], [x + 30, y + 190], [x - 22, y + 196]]); fillLine(g, "#fbf6e8", 4, FC); for (let i = 0; i < 12; i++) line(g, [[x - 16, y - 14 + i * 16], [x + 16 + (i % 3) * 3, y - 14 + i * 16]], 3, "#8a8a9a"); g.fillStyle = "#c0392b"; g.font = "bold 30px sans-serif"; g.fillText("$$$", x - 22, y + 184); ell(g, x, y - 32, 30, 8, "#e8dfc8", 3.5); };
PROPS.cash = (g, x, y) => { for (let i = 0; i < 3; i++) { P(g, [[x - 34, y - 14 + i * 7], [x + 34, y - 18 + i * 7], [x + 36, y + 10 + i * 7], [x - 32, y + 14 + i * 7]]); fillLine(g, "#8fbf6a", 3.5, FC); } ell(g, x, y + 4, 9, 9, "#5f8a3c", 2.5); };
PROPS.cigar = (g, x, y) => { line(g, [[x, y], [x + 34, y + 6]], 11, FC); line(g, [[x, y], [x + 34, y + 6]], 6.5, "#7a4a2a"); ell(g, x + 36, y + 6, 5, 5, "#ff8a3d", 0); };

// ---------------- rick_act.js: acting edition of the kit's own character ----------------
// Append after rick.js and rick_ext.js (same way build_toon.py joins them). It uses their painters and helpers
// (OUTFIT, HATS, HAIR_BEHIND, PROPS, softShade, sup, qc, ell, line, clip, mulc, FC) and changes nothing in them.
// act(g, outfit, opts) takes every stock option of rick() and adds: turn, gaze, wide, lean, hip, breath, neck, feet, sit, back, only,
// arm targets {to:[x,y]}, face blends {a,b,t}. It returns the positions of hands, eyes, mouth, crown and feet, so 3D props can follow.
// Units as in rick.js: head radius 100, origin between the soles, up is negative y.
const A_WHITE = "#ffffff", A_SHADE = "#e4ddec", TAU = Math.PI * 2;
const aclamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), alerp = (a, b, t) => a + (b - a) * t;
const asm = (x, a = 0, b = 1) => { const t = aclamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };

// Brush outline with slow width changes. The stock ring changes width from point to point, which looks faceted up close.
const brush = (g, pts, w0, k = 0.35, ang = Math.PI * 0.5, col = FC, seed = 0) => {
  const n = pts.length; let cx = 0, cy = 0; for (const [x, y] of pts) { cx += x / n; cy += y / n; }
  const out = [], inn = [];
  pts.forEach((p, i) => { const a = pts[(i + n - 1) % n], b = pts[(i + 1) % n], th = i / n * TAU; let nx = b[1] - a[1], ny = a[0] - b[0]; const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l;
    const h = 0.5 * w0 * (1 + k * Math.cos(Math.atan2(p[1] - cy, p[0] - cx) - ang)) * (1 + 0.06 * Math.sin(2 * th + 0.9 + seed) + 0.035 * Math.sin(5 * th + 2.1 + seed));
    out.push([p[0] + nx * h, p[1] + ny * h]); inn.push([p[0] - nx * h, p[1] - ny * h]); });
  g.beginPath(); out.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); inn.reverse().forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath();
  g.fillStyle = col; g.fill("evenodd");
};

// ---------- faces as numbers, so that every brow and mouth can blend ----------
// mouth: w half width, cy corner height, top and bot = curve heights, sk = slant, rd = roundness, te = teeth, to = tongue, gr = gritted
const M_ = (w, cy, top, bot, o = {}) => ({ w, cy, top, bot, sk: 0, rd: 0, te: 0, to: 0, gr: 0, kx: 0, ...o });
const MOUTHS = {
  small: M_(9, 2, 2, 2), tiny: M_(5.5, 3, 3, 3, { sk: 1 }), flat: M_(14, 3.5, 3.5, 3.5), smile: M_(30, -6, 18, 18), smirk: M_(24, 0, 12, 12, { sk: 6, kx: 4 }),
  frown: M_(30, 18, -12, -12), tinyfrown: M_(13, 9, -3, 1), o: M_(11, 8, -18, 34, { rd: 1 }), grin: M_(50, -8, 4, 60, { te: 1 }), open: M_(42, -6, 2, 80, { te: 1, to: 1 }),
  sad: M_(21, 15, -7, -7), cry: M_(27, 14, -16, 34, { rd: 0.55, to: 0.6 }), grit: M_(25, 6, -12, 26, { rd: 0.9, gr: 1 }), wobble: M_(17, 9, 1, 1, { sk: -2.5 }), gasp: M_(17, 10, -30, 62, { rd: 1, to: 0.5 }), smallsmile: M_(17, -1, 10, 10),
};
const B2 = (i, o, a) => [[i, o, a], [i, o, a]];
const LOOKS = {
  neutral: ["dot", "dot", B2(0, 0, 6), "small"], grin: ["dot", "dot", B2(-4, -2, 9), "grin"], beam: ["dash", "dash", B2(-6, -4, 9), "grin"], smile: ["dot", "dot", B2(-3, -1, 7), "smile"],
  smugsmile: ["happy", "happy", B2(-4, -2, 7), "smile"], smirk: ["smug", "smug", [[3, -1, 4], [-6, -10, 8]], "smirk"], sly: ["smug", "dot", [[6, 0, 3], [-8, -11, 9]], "smirk"], bored: ["dash", "dash", B2(-2, 0, 7), "flat"],
  sleepy: ["dash", "dash", B2(2, 4, 3), "tiny"], stern: ["half", "half", B2(8, -3, 2), "frown"], angry: ["half", "half", B2(12, -6, 0), "tinyfrown"], shock: ["ring", "ring", B2(-10, -8, 8), "o"],
  nervous: ["ring", "ring", B2(-12, 2, 4), "wobble"], think: ["dot", "dot", [[-8, 0, 6], [4, -6, 6]], "tinyfrown"], laugh: ["chev", "chev", B2(-6, -4, 8), "open"], wink: ["wink", "dot", [[0, -2, 7], [-6, -8, 9]], "grin"],
  // new, built from the same parts
  calm: ["dot", "dot", B2(1, 1, 6), "smallsmile"], sad: ["dot", "dot", B2(-10, 6, 3), "sad"], cry: ["wink", "wink", B2(-12, 6, 2), "cry"], worried: ["dot", "dot", B2(-9, 3, 4), "tinyfrown"], scared: ["ring", "ring", B2(-14, 1, 3), "grit"],
  gasp: ["ring", "ring", B2(-13, -11, 9), "gasp"], determined: ["dot", "dot", B2(9, -4, 1), "flat"], furious: ["half", "half", B2(14, -8, 0), "grit"], confused: ["dot", "dot", [[6, 1, 3], [-9, -11, 8]], "wobble"], asleep: ["wink", "wink", B2(2, 4, 4), "tiny"],
  relief: ["wink", "wink", B2(-7, 1, 6), "smallsmile"], disgust: ["smug", "smug", [[8, -2, 2], [-3, -7, 6]], "wobble"], awe: ["ring", "ring", B2(-9, -7, 9), "smallsmile"],
};
export const LOOK_NAMES = Object.keys(LOOKS);
const lookOf = (n) => { const L = LOOKS[n] ?? LOOKS.neutral; return { eyes: [L[0], L[1]], brows: L[2], m: MOUTHS[L[3]], shut: 0 }; };
const mixM = (a, b, t) => { const o = {}; for (const k in a) o[k] = alerp(a[k], b[k], t); return o; };
/** expr: a name, or {a, b, t}. Brows and mouth blend as numbers. Different eyes change under a very short blink. */
const faceOfExpr = (e) => { if (!e || typeof e === "string") return lookOf(e || "neutral"); const A = faceOfExpr(e.a), B = faceOfExpr(e.b), t = aclamp(e.t), same = A.eyes[0] === B.eyes[0] && A.eyes[1] === B.eyes[1];
  return { eyes: t < 0.5 ? A.eyes : B.eyes, brows: A.brows.map((r, i) => r.map((v, j) => alerp(v, B.brows[i][j], t))), m: mixM(A.m, B.m, t), shut: Math.max(alerp(A.shut, B.shut, t), same ? 0 : asm(1 - Math.abs(2 * t - 1), 0, 0.9)) }; };

const drawEye = (g, kind, x, y, s, lid, gx, gy) => {
  const lidable = kind === "dot" || kind === "ring" || kind === "half" || kind === "smug";
  if (lidable && lid > 0.86) return line(g, [[x - 14, y + 2], [x + 14, y + 2]], 7.5, FC);
  const k = lidable ? 1 - 0.84 * lid : 1;
  if (kind === "dot") return ell(g, x + gx * 4, y + gy * 4 + 2 * lid, 8 + 3 * lid, 12.5 * k, FC, 0);
  if (kind === "ring") { ell(g, x, y + 2 * lid, 18, 18 * k, "#fff", 6); return ell(g, x + gx * 8, y + gy * 8 * k + 2 * lid, 5.2, 5.2 * Math.max(k, 0.5), FC, 0); }
  if (kind === "half" || kind === "smug") { const px = x + gx * 5, hh = 11 * k, y0 = kind === "half" ? y - 2 : y + 1; g.save(); g.beginPath(); g.rect(x - 22, y0, 44, 30); g.clip(); ell(g, px, y0 + 1, 10, hh, FC, 0); g.restore();
    return line(g, kind === "half" ? [[x - 13, y0], [x + 13, y0]] : qc([x - 14, y0 + 1], [x, y0 - 4], [x + 14, y0]), 6, FC); }
  EYES[kind](g, x, y, s);
};
const drawMouth = (g, x, y, m) => {
  const c1 = m.w * (1 / 3 + 2 / 3 * m.rd), yl = y + m.cy + m.sk, yr = y + m.cy - m.sk, ty = y + m.cy + 2 / 3 * (m.top - m.cy), by = y + m.cy + 2 / 3 * (m.bot - m.cy), open = 0.75 * (by - ty);
  const top = () => g.bezierCurveTo(x - c1 + m.kx, ty, x + c1 + m.kx, ty, x + m.w, yr), bot = () => g.bezierCurveTo(x + c1 + m.kx, by, x - c1 + m.kx, by, x - m.w, yl);
  g.lineJoin = g.lineCap = "round"; g.strokeStyle = FC;
  if (open < 1.5) { g.beginPath(); g.moveTo(x - m.w, yl); top(); g.lineWidth = 6.8; g.stroke(); return; }
  g.beginPath(); g.moveTo(x - m.w, yl); top(); bot(); g.closePath(); g.fillStyle = FC; g.fill();
  const mid = (ty + by) / 2, edge = y + m.cy + 0.75 * (ty - y - m.cy);
  g.save(); g.clip();
  const kt = aclamp(m.te) * asm(open, 7, 20), kg = aclamp(m.gr), low = y + m.cy + 0.75 * (by - y - m.cy);
  if (m.to > 0.02) ell(g, x + 3, low + 2, m.w * 0.5 * aclamp(m.to + 0.2), open * 0.3 * aclamp(m.to), "#d8566a", 0);
  if (kt > 0.02) { g.fillStyle = "#fff"; const n = m.w > 34 ? 3 : 1, dx = n === 3 ? 13 : 12.5; for (let i = -n; i <= n; i++) g.fillRect(x + i * dx - dx * 0.42, Math.min(yl, yr, edge) - 6, dx * 0.84, 6 + kt * Math.min(12, 3 + open * 0.3)); }
  if (kg > 0.02) { const hh = (by - ty) * 0.5 * kg; g.fillStyle = "#fff"; g.fillRect(x - m.w, mid - hh, 2 * m.w, 2 * hh); if (kg > 0.4) { for (let i = -3; i <= 3; i++) line(g, [[x + i * m.w * 0.29, mid - hh], [x + i * m.w * 0.29, mid + hh]], 2.6, FC); line(g, [[x - m.w, mid + 1], [x + m.w, mid + 1]], 2.6, FC); } }
  g.restore();
  g.beginPath(); g.moveTo(x - m.w, yl); top(); bot(); g.closePath(); g.lineWidth = 6; g.strokeStyle = FC; g.stroke();
};
/** Talking keeps the mood: the corners stay where the face put them, only the opening moves. talk 0..1, wide 0..1 (0 = oo, 1 = ee). */
const talkMouth = (m, talk, wide) => { const k = asm(talk, 0, 0.22), c = m.cy; if (k <= 0) return m;
  const t = { w: alerp(11, 25, wide) + 5 * talk * wide, cy: alerp(c, 3, 0.45), top: 2 - 13 * talk * (1 - 0.55 * wide), bot: 8 + 48 * talk, sk: m.sk * 0.6, rd: alerp(0.95, 0.42, wide), te: aclamp(wide * 1.5) * 0.9, to: asm(talk, 0.45, 0.85) * 0.9, gr: 0, kx: m.kx * 0.5 }; return mixM(m, t, k); };

const EYE_Y = -4, BROW_UP = 34, MOUTH_Y = 30, FS = 1.2;                   // the reference sets brows closer to the eyes and the face a little lower than the stock file
const drawFace = (g, cx, cy, F, q, o) => {
  const T = q.turn, fx = T * 25 + q.look * 8, [gx, gy] = q.gaze, lid = Math.max(q.blink, F.shut), ey = cy + EYE_Y, narrow = (s) => 1 - 0.2 * Math.max(0, s * T);
  [-1, 1].forEach((s, i) => { const k = narrow(s), ex = cx + fx + s * 27 * k; drawEye(g, F.eyes[i], ex, ey, s, lid, gx, gy);
    const [di, dout, arch] = F.brows[i], by = ey - BROW_UP + 3 * lid + gy * 2, inside = (x, y) => { const v = (y - cy + 8) * FS - 8, r = (102 * Math.sqrt(Math.max(0, 1 - (v / 96) ** 2)) - 17) / FS; return cx + aclamp(x - cx, -r, r); };
    const a = [inside(cx + fx + s * 11 * k, by + di), by + di], b = [inside(cx + fx + s * 45 * k, by + dout - 3), by + dout]; line(g, qc(a, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - arch], b), 7.5, o.browCol); });
  const mx = cx + fx * 0.92, my = cy + MOUTH_Y; let m = talkMouth(F.m, q.talk, q.wide);
  if (o.moustache) { m = { ...m, cy: m.cy + 7, top: m.top + 7, bot: m.bot + 7 }; }
  drawMouth(g, mx, my, m);
  if (o.moustache) { const lift = -0.12 * (m.cy - 9); for (const s of [-1, 1]) { P(g, [...qc([mx, my - 11 - lift], [mx + s * 20, my - 19 - lift], [mx + s * 39, my - 4 - lift]), ...qc([mx + s * 39, my - 4 - lift], [mx + s * 18, my + 3 - lift], [mx, my - 1 - lift])]); fillLine(g, o.moustache, 3.4, FC); } }
  if (o.goatee) { const y0 = my + 20 + Math.min(9, Math.max(0, 0.5 * (m.bot - 20))); P(g, [...qc([mx - 11, y0], [mx, y0 + 5], [mx + 11, y0]), ...qc([mx + 11, y0], [mx + 6, y0 + 24], [mx, y0 + 27]), ...qc([mx, y0 + 27], [mx - 6, y0 + 24], [mx - 11, y0])]); fillLine(g, o.goatee, 3.4, FC); }
  return { fx, ey, mx, my };
};

// ---------- hats: raised and flattened until the brows show, still as wide as the head ----------
// [lift, width, height]
const FIT_ACT = { cap: [20, 1.06, 1], fedora: [32, 0.92, 1], hardhat: [55, 0.92, 0.86], straw: [59, 0.98, 0.94], pilot: [42, 0.9, 1], beanie: [44, 0.86, 0.94], tophat: [26, 0.97, 0.9], flatcap: [10, 1.04, 1], bowler: [10, 1, 1], gendarme: [28, 1.02, 0.94], hair: [10, 1, 1], bun: [10, 1, 1], long: [10, 1, 1], pigtails: [10, 1, 1], curly: [12, 1, 1] };
const spikyHair = (g, cx, cy, o) => { const c = o.hair ?? "#5a3b2a", pts = [], n = 9; for (let i = 0; i <= n * 2; i++) { const a = (183 + i * 174 / (n * 2)) * D2R, r = i % 2 ? 128 + 10 * Math.sin(i * 2.1) : 103; pts.push([cx + Math.cos(a + (i % 2 ? 0.07 : 0)) * r, cy + Math.sin(a + (i % 2 ? 0.07 : 0)) * r * 0.97]); }
  const low = [...qc([cx + 101, cy - 8], [cx + 88, cy - 58], [cx + 40, cy - 66]), ...qc([cx + 40, cy - 66], [cx + 18, cy - 84], [cx - 6, cy - 62]), ...qc([cx - 6, cy - 62], [cx - 40, cy - 80], [cx - 60, cy - 58]), ...qc([cx - 60, cy - 58], [cx - 92, cy - 44], [cx - 101, cy - 8])];
  const all = [...pts, ...low]; softShade(g, all, cx, cy - 80, 120, c, mulc(c, 0.72)); P(g, all); fillLine(g, null, 7, FC); };
const BACK_TOP = { overalls: "#f2b733", suit: "#2b2f3d", trench: "#c09257", lab: "#f4f6f8", toga: "#f3eee2", hoodie: "#3f8f6f", vest: "#ff8a1f", pilot: "#28324f", school: "#ffffff", tee: "#4f7fb8", dress: "#8a4f7d", uniform: "#26304d", apron: "#4f7fb8" };
const paintBack = (g, b, o) => { const k = o.outfit ?? "tee", c = ["lab", "pilot", "uniform", "vest", "toga"].includes(k) ? BACK_TOP[k] : (o.top ?? BACK_TOP[k] ?? BACK_TOP.tee); g.fillStyle = c; g.fillRect(b.x0 - 30, b.y0 - 20, b.w + 60, b.h + 40);
  if (k === "overalls") { const den = o.pants ?? "#5d86b8"; P(g, [[b.x0 - 20, b.y0 + 112], [b.x1 + 20, b.y0 + 112], [b.x1 + 20, b.y1 + 20], [b.x0 - 20, b.y1 + 20]]); fillLine(g, den, 3); for (const s of [-1, 1]) { line(g, [[b.cx + s * 34, b.y0 + 114], [b.cx - s * 44, b.y0 - 8]], 13, FC); line(g, [[b.cx + s * 34, b.y0 + 114], [b.cx - s * 44, b.y0 - 8]], 8.5, den); } }
  else if (["tee", "school", "apron", "hoodie"].includes(k)) { if (k !== "hoodie") { g.fillStyle = o.pants ?? (k === "school" ? "#3b5b9a" : "#3b3f52"); g.fillRect(b.x0 - 20, b.y1 - 46, b.w + 40, 80); line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 3); } if (k === "apron") line(g, [[b.x0 - 20, b.y0 + 120], [b.x1 + 20, b.y0 + 120]], 8, "#f1ece0"); if (k === "hoodie") { P(g, sup(b.cx, b.y0 + 24, 44, 34, 2, 2)); fillLine(g, mulc(c, 0.86), 3); } }
  else if (k === "vest") for (const y of [b.y0 + 100, b.y0 + 140]) { g.fillStyle = "#eef3f5"; g.fillRect(b.x0 - 20, y, b.w + 40, 12); line(g, [[b.x0 - 20, y], [b.x1 + 20, y]], 2); line(g, [[b.x0 - 20, y + 12], [b.x1 + 20, y + 12]], 2); }
  else { line(g, [[b.cx, b.y0 + 40], [b.cx, b.y1 + 10]], 2.6, mulc(c, 0.6)); if (k === "trench" || k === "dress") { g.fillStyle = mulc(c, 0.75); g.fillRect(b.x0 - 20, b.y0 + 140, b.w + 40, 14); } } };

// ---------- arms: named poses plus free targets ----------
// Offsets are in body space: x outward from the body side (or from the middle when mid is set), y down from the shoulders' top line.
export const ARM_POSES = {
  hang: { k: [24, 118], h: [20, 192] }, hip: { k: [58, 104], h: [6, 150] }, wave: { k: [54, 22], h: [74, -80] }, up: { k: [66, -8], h: [62, -120] }, point: { k: [60, 50], h: [120, 34], finger: 1 },
  hold: { k: [32, 142], h: [-26, 122] }, holdUp: { k: [46, 122], h: [42, 44] }, staff: { k: [36, 124], h: [40, 96] }, cross: { k: [36, 128], h: [40, 104], mid: -1, dy: 13 }, thumb: { k: [46, 82], h: [72, 32], finger: 2 },
  chin: { k: [52, 132], h: [24, 24], mid: 1 }, mouth: { k: [58, 104], h: [24, -18], mid: 1 }, cheek: { k: [72, 86], h: [86, -22], mid: 1 }, facepalm: { k: [84, 60], h: [16, -72], mid: 1 }, eyes: { k: [84, 50], h: [34, -66], mid: 1 }, head: { k: [104, -6], h: [84, -128], mid: 1 }, ear: { k: [78, 44], h: [106, -56], mid: 1 },
  shrug: { k: [36, 122], h: [70, 58] }, clap: { k: [34, 124], h: [9, 76], mid: 1 }, plead: { k: [26, 134], h: [10, 92], mid: 1 }, type: { k: [28, 136], h: [30, 150], mid: 1 }, behind: { k: [30, 120], h: [-34, 158], back: 1 }, give: { k: [52, 104], h: [96, 78] },
};
const ARM_LEN = 172, ARM_MAX = 226;                                       // natural length, and the longest rubber stretch before the hand gives up
export const REACH = ARM_MAX;

/**
 * Draws the character and returns anchors in the same units (after lean, hip, squash).
 * Stock options: pose expr look L R propL propR headTilt weight blink talk walk squash.
 * New: turn -1..1 (face), side 0..1 (body seen from the side; left out = legs follow turn, shoulders stay wide), gaze [x,y], wide 0..1, lean deg, hip [dx,dy], breath -1..1, neck [dx,dy], feet [[x,y],[x,y]], sit {h, k, turn}, back bool, only "body"|"arms".
 * L and R take a pose name, {p, d:[dx,dy], back}, {a,b,t}, or {to:[x,y], finger, elbow, back} with `to` in card units.
 */
export const act = (g, o, opts = {}) => {
  const q = { pose: "stand", expr: "neutral", look: 0, L: "hang", R: "hang", propL: null, propR: null, headTilt: 0, weight: 1, blink: 0, talk: 0, wide: 0.5, turn: 0, gaze: [0, 0], lean: 0, hip: [0, 0], breath: 0, neck: [0, 0], squash: 0, feet: null, sit: null, back: false, only: null, walk: null, side: null, toe: null, ...opts };
  q.blink = +q.blink || 0; q.talk = +q.talk || 0;
  if (o.hairStyle === "bald" && !o.hair) o = { ...o, hair: "#aaa298" };     // side hair in grey, so that it does not read as white ears
  const kid = !!o.kid, bd = o.build || {}, BW = (kid ? 62 : 66) * (bd.w ?? 1), BH = (kid ? 170 : 225) * (bd.h ?? 1) + 2 * q.breath, LL = (kid ? 175 : 255) * (bd.leg ?? 1), T = aclamp(q.turn, -1, 1), Ta = q.side == null ? asm(Math.abs(T), 0.12, 0.6) : aclamp(q.side), Sh = aclamp(q.side ?? 0), Ts = aclamp(T / 0.12, -1, 1);
  const sq = q.squash, SX = 1 + sq, SY = 1 - sq, wt = q.weight, limb = 11.5 * wt;
  if (q.pose === "sit" && !q.sit) q.sit = { h: 0, k: 1, hang: 1 };
  const sit = q.sit, sk = sit ? aclamp(sit.k ?? 1) : 0, st = sit ? (sit.turn ?? T) : 0;
  if (q.walk != null && !q.feet) { const front = Math.abs(T) < 0.12, w = gait(q.walk, { dir: T || 1, front }); q.feet = w.feet; q.toe = w.toe; if (!front) q.side ??= 1; q.hip = [q.hip[0], q.hip[1] + w.hip]; }
  const px = q.hip[0], py = alerp(-LL, -(sit?.h ?? 0), sk) + q.hip[1], th = q.lean * D2R, cT = Math.cos(th), sT = Math.sin(th);
  const top = -BH, hcy = top - 62 + q.neck[1], hcx = q.neck[0], ha = q.headTilt * D2R, cH = Math.cos(ha), sH = Math.sin(ha), pv = [hcx, hcy + 90];
  const B = ([x, y]) => [px + x * cT - y * sT, py + x * sT + y * cT], H = ([x, y]) => { const dx = x - pv[0], dy = y - pv[1]; return B([pv[0] + dx * cH - dy * sH, pv[1] + dx * sH + dy * cH]); }, S = ([x, y]) => [x * SX, y * SY];
  const inBody = (fn) => { g.save(); g.translate(px, py); g.rotate(th); fn(); g.restore(); }, inHead = (fn) => inBody(() => { g.translate(pv[0], pv[1]); g.rotate(ha); g.translate(-pv[0], -pv[1]); fn(); });
  const body = q.only !== "arms", arms = q.only !== "body";
  g.save(); if (sq) g.scale(SX, SY);

  // hair that falls behind goes behind everything (the stock file paints long hair over the chest)
  const hatCovers = ["hardhat", "pilot"].includes(o.hat);
  if (body && HAIR_BEHIND[o.hairStyle] && !hatCovers && !q.back) inHead(() => HAIR_BEHIND[o.hairStyle](g, hcx, hcy, o));

  // ---- legs: from the hips to wherever the feet are ----
  const rest = [[-34, 0], [34, 0]], feet = q.feet ?? rest, foot = [];
  const legs = () => [-1, 1].forEach((s, i) => {
    const hx = s * 24 * Math.min(1.25, bd.w ?? 1) * (1 - 0.35 * Ta), a = B([hx, -10]), [fx, fy] = feet[i], an = [fx, fy - 6], N = 14, path = [];
    const d = Math.hypot(an[0] - a[0], an[1] - a[1]), len = LL * 1.012, sag = d < len ? Math.sqrt(1.5 * d * (len - d)) : 0, kd = s * (1 - Ta) + Ts * Ta, mid = [(a[0] + an[0]) / 2 + kd * Math.min(sag, alerp(50 * asm(len - d, 10, 75), 125, Ta)), (a[1] + an[1]) / 2 + 0.1 * sag];
    const walkP = qc(a, mid, an, N);
    if (sk > 0) { const kx = a[0] * 1.15 + s * 12 * (1 - Math.abs(st)) + st * 92, ky = py + (sit.hang ? 12 : 4) + 10 * (1 - Math.abs(st)), ff = q.feet ? an : [kx + s * 3 + st * 5, sit.hang ? py + LL * 0.66 : -6], k0 = [alerp(a[0], kx, 0.55), a[1] + (ky - a[1]) * 0.2 - 2], half = N / 2;
      const sitP = [...qc(a, k0, [kx, ky], half), ...qc([kx, ky], [kx + s * 2 + st * 4, (ky + ff[1]) / 2], ff, half).slice(1)]; for (let j = 0; j <= N; j++) path.push([alerp(walkP[j][0], sitP[j][0], sk), alerp(walkP[j][1], sitP[j][1], sk)]); } else path.push(...walkP);
    const e = path[N], toe = s * (1 - Ta) + Ts * Ta, tl = q.toe?.[i] ?? 0; limbStroke(g, path, limb, limb * 0.92, FC); g.save(); g.translate(e[0], e[1] + 6); g.rotate(-tl * toe * 0.9); ell(g, toe * 12, -5, 19 * wt, 9.5 * wt, o.shoes ?? FC, 0); g.restore(); foot[i] = [e[0], e[1] + 6]; });
  if (body && sk < 0.5) legs();

  if (body && o.backpack && !q.back) inBody(() => { P(g, sup(-T * 20, top + BH * 0.42, BW + 20, BH * 0.4, 3, 3)); fillLine(g, o.backpack, LW); });

  // ---- arms ----
  const spec = (s, p) => {
    if (p && typeof p === "object" && !Array.isArray(p) && "a" in p) { const A = spec(s, p.a), C = spec(s, p.b), t = p.t, e = 4 * t * (1 - t), dx = C.h[0] - A.h[0], dy = C.h[1] - A.h[1], bulge = 0.14 * Math.hypot(dx, dy) * e; // hands travel on arcs, a little outward
      return { sh: A.sh, k: [alerp(A.k[0], C.k[0], t) + s * bulge, alerp(A.k[1], C.k[1], t)], h: [A.h[0] + dx * t + s * bulge, A.h[1] + dy * t], finger: t < 0.5 ? A.finger * (1 - 2 * t) : C.finger * (2 * t - 1), kind: t < 0.5 ? A.kind : C.kind, back: t < 0.5 ? A.back : C.back, gap: alerp(A.gap, C.gap, t), thin: alerp(A.thin, C.thin, t) }; }
    const sx = s * (BW - 8) * (1 - 0.42 * Sh), sh = B([sx, top + 52]);
    if (Array.isArray(p) || (p && p.to)) { const to = p.to ?? p, X = to[0] / SX, Y = to[1] / SY; let dx = X - sh[0], dy = Y - sh[1]; const d0 = Math.hypot(dx, dy) || 1, d = Math.min(d0, ARM_MAX); dx *= d / d0; dy *= d / d0;
      const hh = [sh[0] + dx, sh[1] + dy], sag = d < ARM_LEN ? Math.sqrt(1.5 * Math.max(d, 24) * (ARM_LEN - d)) : 0, n = [-dy / d, dx / d], want = n[0] * s * 0.9 + n[1] * 0.75, side = p.elbow ?? aclamp(want / 0.3, -1, 1), up = p.elbow == null ? asm(-dy, -10, 80) : 0, m = Math.min(sag, 100), ex = alerp(n[0] * side, s * 0.62, up), ey = alerp(n[1] * side, 0.78, up);
      return { sh, k: [(sh[0] + hh[0]) / 2 + ex * m, (sh[1] + hh[1]) / 2 + ey * m], h: hh, finger: p.finger ? 1 : 0, kind: 1, back: !!p.back, gap: Math.max(0, d0 - ARM_MAX), thin: Math.min(1, ARM_LEN / Math.max(d, ARM_LEN) + 0.12) }; }
    const nm = typeof p === "object" && p ? p.p : p, a = ARM_POSES[nm] ?? ARM_POSES.hang, [ox, oy] = p?.d ?? [0, 0], free = a === ARM_POSES.hang, X = (x) => (free ? sx + s * (x + 8) * (1 - 0.85 * Sh) : s * (BW + x)), hx = a.mid ? s * a.mid * a.h[0] + T * 16 * (a.h[1] < 40 ? 1 : 0) : X(a.h[0]), onHead = a.h[1] < 40 && a.mid, pt = [hx, top + a.h[1] + s * (a.dy ?? 0)];
    const k = B([X(a.k[0]), top + a.k[1] + s * (a.dy ?? 0)]), h = onHead ? H([pt[0] + hcx, pt[1] + q.neck[1]]) : B(pt); // d = [dx, dy] moves the hand of a named pose, the elbow follows half way
    return { sh, k: [k[0] + ox * 0.45, k[1] + oy * 0.45], h: [h[0] + ox, h[1] + oy], finger: a.finger ? 1 : 0, kind: a.finger || 1, back: !!(a.back || p?.back), gap: 0, thin: 1 }; };
  const A = [spec(-1, q.L), spec(1, q.R)];
  const drawArm = (s, a, prop) => { const pts = qc(a.sh, a.k, a.h, 14), [x, y] = a.h, e = pts[12], fd = Math.atan2(y - e[1], x - e[0]); limbStroke(g, pts, limb * a.thin, limb * 0.9 * a.thin, FC);
    if (prop && prop !== "pipe") { const pr = typeof prop === "string" ? { kind: prop } : prop; if (PROPS[pr.kind]) { const [ox, oy] = PROP_GRIP[pr.kind] ?? [0, 0], z = pr.s ?? 1.15; g.save(); g.translate(x, y); g.rotate((pr.rot ?? 0) * D2R); g.scale(z * (s < 0 ? -1 : 1), z); PROPS[pr.kind](g, ox, oy); g.restore(); } }
    ell(g, x, y, 10.8 * wt, 10.8 * wt, FC, 0);
    if (a.finger > 0.02) { const l = 23 * a.finger; if (a.kind === 2) line(g, [[x, y], [x + s * 4, y - l]], 7, FC); else line(g, [[x, y], [x + Math.cos(fd) * l, y + Math.sin(fd) * l]], 7, FC); } };
  const go = (behind) => { if (arms) [[-1, A[0], q.propL], [1, A[1], q.propR]].forEach(([s, a, pr]) => { if (a.back === behind) drawArm(s, a, pr); }); };
  go(true);

  // ---- body ----
  if (body) inBody(() => {
    const cyb = top / 2, pill = sup(0, cyb, BW, BH / 2, 2.2, 2.5, 100).map(([x, y]) => [x * (1 + 0.13 * (y - cyb) / (BH / 2)), y]), b = { cx: 0, x0: -BW, x1: BW, y0: top, y1: 0, w: 2 * BW, h: BH };
    g.save(); P(g, pill); g.clip(); g.save(); g.translate(T * 13, 0); q.back ? paintBack(g, b, o) : (OUTFIT[o.outfit] ?? OUTFIT.tee)(g, b, o); g.restore();
    const sg = g.createLinearGradient(-BW, 0, BW, 0); sg.addColorStop(0, "rgba(255,255,255,0.12)"); sg.addColorStop(0.5, "rgba(0,0,0,0)"); sg.addColorStop(1, "rgba(30,15,40,0.30)"); g.fillStyle = sg; g.fillRect(-BW - 14, top - 10, 2 * BW + 28, BH + 20); g.restore(); brush(g, pill, 11.5 * wt, 0.35, Math.PI * 0.4, FC, 1.7); });
  if (body && sk >= 0.5) legs();

  // ---- head ----
  let fc = { fx: 0, ey: hcy + EYE_Y, mx: hcx, my: hcy + MOUTH_Y };
  if (body) inHead(() => {
    const hp = sup(hcx, hcy, 102, 95, 2.05, 2.25, 120); softShade(g, hp, hcx, hcy, 100, A_WHITE, A_SHADE); brush(g, hp, 12 * wt, 0.38, Math.PI * 0.42, FC);
    const hk = o.hat ?? o.hairStyle ?? (o.hair ? "hair" : null), hatOn = (k) => { const [dy, sx, sy] = FIT_ACT[k] ?? [0, 1, 1]; g.save(); g.translate(hcx, hcy - dy); g.scale(sx, sy); k === "spiky" ? spikyHair(g, 0, dy, o) : HATS[k](g, 0, 0, o); g.restore(); };
    if (q.back) { // seen from behind: hair or bare head, hat without its peak
      const hc = o.hairStyle === "bald" ? null : (o.hair ?? "#3a2a22"); if (hc && (o.hair || o.hairStyle)) { const pts = sup(hcx, hcy - 3, 99, 91, 2.05, 2.25, 100); softShade(g, pts, hcx, hcy - 20, 100, hc, mulc(hc, 0.7)); brush(g, hp, 12 * wt, 0.38, Math.PI * 0.42, FC); clip(g, pts, () => { for (const dx of [-52, -18, 18, 52]) line(g, qc([hcx + dx * 0.4, hcy - 80], [hcx + dx * 1.1, hcy - 10], [hcx + dx, hcy + 70]), 3, mulc(hc, 0.7)); }); if (o.hairStyle === "long") HAIR_BEHIND.long(g, hcx, hcy, o); if (o.hairStyle === "bun") ell(g, hcx, hcy - 60, 42, 38, hc); if (o.hairStyle === "pigtails") HAIR_BEHIND.pigtails(g, hcx, hcy, o); }
      if (o.hat && HATS[o.hat]) { g.save(); if (["cap", "flatcap", "pilot", "gendarme"].includes(o.hat)) { g.beginPath(); g.rect(hcx - 220, hcy - 420, 440, 420 - 78); g.clip(); } hatOn(o.hat); g.restore(); if (["cap", "flatcap", "pilot", "gendarme"].includes(o.hat)) line(g, qc([hcx - 84, hcy - 76], [hcx, hcy - 64], [hcx + 84, hcy - 76]), 8, FC); } if (o.laurel) HATS.laurel(g, hcx, hcy, o); return; }
    if (o.beard) { const bc = o.beard, t0 = hcy + 62, bx = hcx + T * 10, bp = [[bx - 72, t0 - 18], ...qc([bx - 72, t0 - 18], [bx - 92, t0 + 70], [bx - 40, t0 + 104]), ...qc([bx - 40, t0 + 104], [bx - 20, t0 + 92], [bx, t0 + 118]), ...qc([bx, t0 + 118], [bx + 20, t0 + 92], [bx + 40, t0 + 104]), ...qc([bx + 40, t0 + 104], [bx + 92, t0 + 70], [bx + 72, t0 - 18]), ...qc([bx + 72, t0 - 18], [bx, t0 + 26], [bx - 72, t0 - 18])]; softShade(g, bp, bx, t0 + 40, 90, bc, mulc(bc, 0.82)); brush(g, bp, 9 * wt, 0.3); for (const dx of [-36, -12, 12, 36]) line(g, qc([bx + dx, t0 + 38], [bx + dx * 1.15, t0 + 64], [bx + dx * 0.9, t0 + 88]), 3, mulc(bc, 0.78)); }
    g.save(); g.translate(hcx, hcy - 8); g.scale(FS, FS); g.translate(-hcx, -(hcy - 8)); const r = drawFace(g, hcx, hcy, faceOfExpr(q.expr), q, { ...o, browCol: o.beard && o.hairStyle === "bald" ? "#9a958c" : FC }); g.restore();
    const up = ([x, y]) => [hcx + (x - hcx) * FS, hcy - 8 + (y - hcy + 8) * FS]; [fc.mx, fc.my] = up([r.mx, r.my + 6]); fc.ey = up([0, r.ey])[1]; fc.fx = r.fx * FS;
    if (o.glasses) { const x0 = hcx + fc.fx, y0 = fc.ey, sp = 33; if (o.glasses === "goggles") line(g, [[hcx - 100, y0 - 3], [hcx + 100, y0 - 3]], 9, "#3b3f52"); for (const s of [-1, 1]) { const x = x0 + s * sp * (1 - 0.2 * Math.max(0, s * T)); if (o.glasses === "aviator") { P(g, [[x - 27, y0 - 15], [x + 27, y0 - 15], ...qc([x + 27, y0 - 15], [x + 26, y0 + 20], [x, y0 + 21]), ...qc([x, y0 + 21], [x - 26, y0 + 20], [x - 27, y0 - 15])]); fillLine(g, "#2a2f3a", 4.5, FC); line(g, [[x - 14, y0 - 6], [x - 4, y0 + 8]], 3.5, "#6c7484"); } else ell(g, x, y0, 27, 25, o.glasses === "goggles" ? "rgba(190,232,255,0.42)" : "rgba(255,255,255,0.16)", 5); } line(g, [[x0 - 7, y0 - 2], [x0 + 7, y0 - 2]], 5, FC); if (o.glasses !== "goggles") for (const s of [-1, 1]) line(g, [[x0 + s * 60, y0 - 4], [hcx + s * 98, y0 - 10]], 4.5, FC); }
    if (hk === "spiky" || (hk && HATS[hk])) hatOn(hk); if (o.laurel) HATS.laurel(g, hcx, hcy, o); if (q.propL === "pipe" || q.propR === "pipe") PROPS.pipe(g, fc.mx + 8, fc.my + 2); });
  go(false);
  g.restore();
  const aim = (s, a) => { const e = qc(a.sh, a.k, a.h, 14)[12]; return Math.atan2(a.h[1] - e[1], a.h[0] - e[0]); };
  return { L: S(A[0].h), R: S(A[1].h), aimL: aim(-1, A[0]), aimR: aim(1, A[1]), gapL: A[0].gap, gapR: A[1].gap, shL: S(A[0].sh), shR: S(A[1].sh), head: S(H([hcx, hcy])), crown: S(H([hcx, hcy - 96])), eyes: S(H([hcx + fc.fx, fc.ey])), mouth: S(H([fc.mx, fc.my])), chest: S(B([0, top + 70])), hip: S([px, py]), feet: foot.map(S) };
};
// where the hand holds each flat prop (the stock file puts the hand on the middle of the picture)
const PROP_GRIP = { clipboard: [-6, -30], flask: [0, 34], book: [0, -26], coffee: [0, -14], coin: [0, -20], envelope: [-22, -18], bill: [-6, 28], cash: [-22, -8], phone: [0, -18], scroll: [0, 0], magnifier: [0, 0], wrench: [0, 0], briefcase: [0, 0], pitchfork: [0, 0], cigar: [8, 0] };

// ---------- walking: the phase comes from the distance walked, so the standing foot stays where it is ----------
export const STEP = 118;                                                  // card units per step at full side view; one cycle is two steps
/** phase 0..1 (one cycle = 2 steps). Returns feet relative to the origin, hip drop, and arm swing -1..1. dir: -1..1 travel across the screen. */
export const gait = (phase, { dir = 1, front = false, run = 0, leg = 255, step = STEP, k = 1 } = {}) => {
  const st = alerp(0.6, 0.4, run), sgn = dir < 0 ? -1 : 1, across = front ? 0 : 1, S = step * k * across, feet = [], toe = [];
  for (const i of [0, 1]) { const u = (((phase + i * 0.5) % 1) + 1) % 1; let x, y = 0, tl = 0;
    if (u < st) { const v = u / st; x = S * st * (1 - 2 * v); tl = 0.5 * asm(1 - v, 0.86, 1) - 0.55 * asm(v, 0.78, 1); y = 0; }             // on the ground: moves back exactly as fast as the body moves on
    else { const v = (u - st) / (1 - st), e = v - Math.sin(TAU * v) / TAU * 0.55; x = S * st * (-1 + 2 * e); y = -(alerp(30, 62, run) * Math.sin(Math.PI * Math.pow(v, 0.85))) * k; tl = -0.55 * (1 - v) + 0.5 * asm(v, 0.7, 1); }
    feet[i] = [sgn * x + (i ? 1 : -1) * alerp(34, 9, across), y]; toe[i] = tl * across; }
  const c = Math.cos(TAU * 2 * phase); // lowest just after contact, highest at passing
  return { feet, toe, hip: k * (alerp(9, 16, run) + alerp(7, 13, run) * Math.cos(TAU * 2 * (phase - 0.06))), swing: Math.cos(TAU * phase), air: run ? Math.max(0, -c) : 0, sway: Math.sin(TAU * phase) };
};
