/* ZMBLAND — aperçu jouable. Three.js r160 (global THREE), rien d'autre.
   Ville en ruine, voitures en feu, zombies par manches, points, boîte mystère, armes, manette Xbox. */
(() => {
'use strict';
const T = THREE;
const Q = new URLSearchParams(location.search);
const DEBUG = Q.has('debug');
const $ = (id) => document.getElementById(id);

// ---------------------------------------------------------------- outils
const rand = (a, b) => a + Math.random() * (b - a);
const pick = (a) => a[(Math.random() * a.length) | 0];
const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
const lerp = (a, b, t) => a + (b - a) * t;
const damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
const ease = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t));
const angDiff = (a, b) => { let d = b - a; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; };
function mulberry(s) { return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const R = mulberry(20081111);           // la carte est toujours la même
const sr = (a, b) => a + R() * (b - a);

// ---------------------------------------------------------------- réglages
const settings = Object.assign({ sensPad: 1, sensMouse: 1, vol: 0.8, invert: false },
  (() => { try { return JSON.parse(localStorage.getItem('zmbland_settings') || '{}'); } catch (e) { return {}; } })());
const saveSettings = () => { try { localStorage.setItem('zmbland_settings', JSON.stringify(settings)); } catch (e) {} };

// ---------------------------------------------------------------- rendu
const canvas = $('c');
const renderer = new T.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = T.PCFSoftShadowMap;
renderer.toneMapping = T.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.3;
renderer.outputColorSpace = T.SRGBColorSpace;
renderer.autoClear = false;

const FOG = 0x1d1411;
const scene = new T.Scene();
scene.background = new T.Color(FOG);
scene.fog = new T.FogExp2(FOG, 0.024);
const camera = new T.PerspectiveCamera(75, 1, 0.05, 400);
camera.rotation.order = 'YXZ';

// arme en main : sa propre scène, dessinée par-dessus (ne rentre jamais dans les murs)
const vmScene = new T.Scene();
const vmCam = new T.PerspectiveCamera(56, 1, 0.01, 10);
vmScene.add(new T.HemisphereLight(0x9aa6c8, 0x3a2a1c, 1.6));
const vmKey = new T.DirectionalLight(0xd8e0ff, 2.2); vmKey.position.set(0.6, 1, 0.8); vmScene.add(vmKey);
const vmFire = new T.PointLight(0xff7a2a, 0, 3, 1.5); vmFire.position.set(-0.4, 0.1, -0.2); vmScene.add(vmFire);
const vmMuzzle = new T.PointLight(0xffb060, 0, 2, 1.5); vmMuzzle.position.set(0.1, -0.05, -0.8); vmScene.add(vmMuzzle);

function makeEnv() {
  const es = new T.Scene();
  const g = new T.SphereGeometry(50, 32, 16);
  const pos = g.attributes.position, col = [];
  for (let i = 0; i < pos.count; i++) {
    const y = pos.getY(i) / 50;
    if (y > 0) col.push(lerp(0.16, 0.02, y), lerp(0.09, 0.03, y), lerp(0.06, 0.07, y));
    else col.push(0.05, 0.04, 0.035);
  }
  g.setAttribute('color', new T.Float32BufferAttribute(col, 3));
  es.add(new T.Mesh(g, new T.MeshBasicMaterial({ vertexColors: true, side: T.BackSide })));
  const fm = new T.MeshBasicMaterial({ color: new T.Color(4, 1.4, 0.35) });
  for (let k = 0; k < 6; k++) {
    const m = new T.Mesh(new T.BoxGeometry(7, 3, 1), fm); const a = k * 1.1;
    m.position.set(Math.cos(a) * 30, 2, Math.sin(a) * 30); m.lookAt(0, 0, 0); es.add(m);
  }
  const lm = new T.MeshBasicMaterial({ color: new T.Color(0.6, 0.7, 1.0) });
  const l = new T.Mesh(new T.BoxGeometry(20, 1, 20), lm); l.position.set(0, 45, 0); es.add(l);
  const pm = new T.PMREMGenerator(renderer);
  const tex = pm.fromScene(es, 0.04).texture; pm.dispose(); return tex;
}
const ENV = makeEnv();
scene.environment = ENV;
vmScene.environment = ENV;

// lumières de la ville
scene.add(new T.HemisphereLight(0x6a78a6, 0x3a2414, 0.85));
const moon = new T.DirectionalLight(0x9db0e0, 0.75);
moon.castShadow = true;
moon.shadow.mapSize.set(2048, 2048);
Object.assign(moon.shadow.camera, { left: -38, right: 38, top: 38, bottom: -38, near: 1, far: 160 });
moon.shadow.bias = -0.0004; moon.shadow.normalBias = 0.04;
scene.add(moon, moon.target);
const MOON = new T.Vector3(-28, 62, 24);
const muzzleLight = new T.PointLight(0xffb060, 0, 14, 2); scene.add(muzzleLight);

// ciel : dégradé, lueur des incendies à l'horizon
{
  const g = new T.SphereGeometry(300, 32, 16), pos = g.attributes.position, col = [];
  for (let i = 0; i < pos.count; i++) {
    const y = clamp(pos.getY(i) / 300, -1, 1);
    const k = Math.pow(clamp(1 - y * 2.2, 0, 1), 2.2);
    col.push(lerp(0.012, 0.22, k), lerp(0.014, 0.075, k), lerp(0.03, 0.04, k));
  }
  g.setAttribute('color', new T.Float32BufferAttribute(col, 3));
  scene.add(new T.Mesh(g, new T.MeshBasicMaterial({ vertexColors: true, side: T.BackSide, fog: false, depthWrite: false })));
}

// ---------------------------------------------------------------- textures dessinées
function ctex(w, h, draw, o = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const g = c.getContext('2d'); draw(g, w, h);
  const t = new T.CanvasTexture(c);
  if (o.srgb !== false) t.colorSpace = T.SRGBColorSpace;
  t.wrapS = t.wrapT = T.RepeatWrapping;
  if (o.rep) t.repeat.set(o.rep[0], o.rep[1]);
  t.anisotropy = 8;
  return t;
}
function texRep(t, rx, ry) { const c = t.clone(); c.wrapS = c.wrapT = T.RepeatWrapping; c.repeat.set(rx, ry); c.needsUpdate = true; return c; }
function grain(g, w, h, n, cols, s0 = 1, s1 = 2.5) { for (let i = 0; i < n; i++) { g.fillStyle = cols[(Math.random() * cols.length) | 0]; const s = rand(s0, s1); g.fillRect(Math.random() * w, Math.random() * h, s, s); } }
function crack(g, x, y, n, len) { g.beginPath(); g.moveTo(x, y); let a = Math.random() * 6.28; for (let i = 0; i < n; i++) { a += rand(-0.6, 0.6); x += Math.cos(a) * len; y += Math.sin(a) * len; g.lineTo(x, y); } g.stroke(); }
function blot(g, x, y, r, c0, c1) { const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, c0); gr.addColorStop(1, c1); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); }

const TX = {};
TX.asphalt = ctex(512, 512, (g, w, h) => {
  g.fillStyle = '#2c2c2f'; g.fillRect(0, 0, w, h);
  grain(g, w, h, 26000, ['#343438', '#26262a', '#3b3b3f', '#202023', '#2f2f33']);
  g.strokeStyle = 'rgba(8,8,10,.75)'; g.lineWidth = 1.5; for (let i = 0; i < 16; i++) crack(g, Math.random() * w, Math.random() * h, 12, 9);
  for (let i = 0; i < 9; i++) blot(g, Math.random() * w, Math.random() * h, rand(15, 55), 'rgba(4,4,5,.5)', 'rgba(4,4,5,0)');
}, { rep: [28, 28] });
TX.walk = ctex(256, 256, (g, w, h) => {
  g.fillStyle = '#5d5b57'; g.fillRect(0, 0, w, h);
  grain(g, w, h, 9000, ['#66645f', '#55534f', '#4c4a46', '#6d6b66']);
  g.strokeStyle = '#3c3a37'; g.lineWidth = 3;
  for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * 64, 0); g.lineTo(i * 64, h); g.stroke(); g.beginPath(); g.moveTo(0, i * 64); g.lineTo(w, i * 64); g.stroke(); }
  g.strokeStyle = 'rgba(20,20,20,.6)'; g.lineWidth = 1; for (let i = 0; i < 5; i++) crack(g, Math.random() * w, Math.random() * h, 8, 8);
  for (let i = 0; i < 4; i++) blot(g, Math.random() * w, Math.random() * h, rand(10, 40), 'rgba(10,8,6,.35)', 'rgba(10,8,6,0)');
});
TX.pave = ctex(256, 256, (g, w, h) => {
  g.fillStyle = '#4a4744'; g.fillRect(0, 0, w, h);
  for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { const v = 60 + Math.random() * 25 | 0; g.fillStyle = `rgb(${v},${v - 3},${v - 6})`; g.fillRect(x * 32 + 1, y * 32 + 1, 30, 30); }
  grain(g, w, h, 4000, ['rgba(0,0,0,.2)', 'rgba(255,255,255,.05)']);
});
TX.soft = ctex(64, 64, (g) => { blot(g, 32, 32, 32, 'rgba(255,255,255,1)', 'rgba(255,255,255,0)'); }, { srgb: false });
TX.smoke = ctex(128, 128, (g) => {
  for (let i = 0; i < 18; i++) { const a = Math.random() * 6.28, r = Math.random() * 28; blot(g, 64 + Math.cos(a) * r, 64 + Math.sin(a) * r, rand(18, 34), 'rgba(255,255,255,.35)', 'rgba(255,255,255,0)'); }
}, { srgb: false });
TX.flash = ctex(128, 128, (g) => {
  g.translate(64, 64);
  for (let i = 0; i < 7; i++) { g.rotate(Math.PI * 2 / 7); g.beginPath(); g.moveTo(-5, 0); g.lineTo(0, -rand(40, 62)); g.lineTo(5, 0); g.closePath(); g.fillStyle = 'rgba(255,220,150,.9)'; g.fill(); }
  blot(g, 0, 0, 30, 'rgba(255,255,230,1)', 'rgba(255,170,60,0)');
}, { srgb: false });
TX.blood = ctex(128, 128, (g) => {
  for (let i = 0; i < 14; i++) { const a = Math.random() * 6.28, r = Math.random() * 30; const x = 64 + Math.cos(a) * r, y = 64 + Math.sin(a) * r; g.fillStyle = `rgba(${70 + Math.random() * 40 | 0},0,0,.9)`; g.beginPath(); g.arc(x, y, rand(4, 20), 0, 7); g.fill(); }
  for (let i = 0; i < 20; i++) { g.fillStyle = 'rgba(80,0,0,.85)'; g.beginPath(); g.arc(rand(10, 118), rand(10, 118), rand(1, 4), 0, 7); g.fill(); }
});
TX.cloth = ctex(128, 128, (g, w, h) => {
  g.fillStyle = '#d8d4cc'; g.fillRect(0, 0, w, h);
  grain(g, w, h, 3000, ['#c8c2b8', '#bdb6aa', '#e2ded6']);
  for (let i = 0; i < 6; i++) blot(g, Math.random() * w, Math.random() * h, rand(6, 22), 'rgba(110,0,0,.85)', 'rgba(110,0,0,0)');
  for (let i = 0; i < 5; i++) blot(g, Math.random() * w, Math.random() * h, rand(8, 26), 'rgba(40,35,25,.6)', 'rgba(40,35,25,0)');
  g.fillStyle = 'rgba(15,10,8,.9)'; for (let i = 0; i < 4; i++) { g.save(); g.translate(Math.random() * w, Math.random() * h); g.rotate(Math.random() * 3); g.fillRect(-6, -2, 12, 4); g.restore(); }
});
TX.skin = ctex(64, 64, (g, w, h) => {
  g.fillStyle = '#c8c8b4'; g.fillRect(0, 0, w, h);
  grain(g, w, h, 1500, ['#b5b8a0', '#d4d0bc', '#a9ad98', '#9a8d80']);
  g.strokeStyle = 'rgba(60,40,70,.35)'; g.lineWidth = 1; for (let i = 0; i < 6; i++) crack(g, Math.random() * w, Math.random() * h, 5, 4);
  for (let i = 0; i < 3; i++) blot(g, Math.random() * w, Math.random() * h, rand(3, 9), 'rgba(100,0,0,.8)', 'rgba(100,0,0,0)');
});
const faceCanvas = (emis) => ctex(64, 64, (g, w, h) => {
  if (emis) { g.fillStyle = '#000'; g.fillRect(0, 0, w, h); blot(g, 20, 26, 6, '#ffd070', 'rgba(255,120,0,0)'); blot(g, 44, 26, 6, '#ffd070', 'rgba(255,120,0,0)'); return; }
  g.fillStyle = '#c8c8b4'; g.fillRect(0, 0, w, h);
  grain(g, w, h, 1200, ['#b5b8a0', '#d4d0bc', '#a9ad98']);
  g.fillStyle = '#1a1210'; g.fillRect(12, 20, 16, 12); g.fillRect(36, 20, 16, 12);
  g.fillStyle = '#ffb04a'; g.fillRect(17, 24, 6, 4); g.fillRect(41, 24, 6, 4);
  g.fillStyle = '#3a0a08'; g.fillRect(18, 44, 28, 10);
  g.fillStyle = '#d8cfa8'; for (let i = 0; i < 6; i++) g.fillRect(19 + i * 4.5, 44, 3, 3);
  blot(g, 32, 56, 10, 'rgba(110,0,0,.9)', 'rgba(110,0,0,0)');
  g.fillStyle = '#7a7a68'; g.fillRect(29, 32, 6, 9);
});
TX.face = faceCanvas(false); TX.faceE = faceCanvas(true);
TX.planks = ctex(256, 128, (g, w, h) => {
  g.fillStyle = '#3a2414'; g.fillRect(0, 0, w, h);
  for (let y = 0; y < 4; y++) { g.fillStyle = `hsl(25,${35 + Math.random() * 10}%,${14 + Math.random() * 6}%)`; g.fillRect(0, y * 32 + 2, w, 29); }
  g.strokeStyle = 'rgba(0,0,0,.35)'; for (let i = 0; i < 60; i++) { g.beginPath(); const y = Math.random() * h; g.moveTo(0, y); g.bezierCurveTo(w / 3, y + rand(-4, 4), 2 * w / 3, y + rand(-4, 4), w, y); g.stroke(); }
  g.fillStyle = '#16100c'; g.fillRect(0, 0, 14, h); g.fillRect(w - 14, 0, 14, h);
  g.fillStyle = '#8a8a84'; for (const x of [7, w - 7]) for (let y = 16; y < h; y += 32) { g.beginPath(); g.arc(x, y, 3, 0, 7); g.fill(); }
});

// façades : 3 fenêtres × 3 étages par motif, fenêtres éclairées dans la carte d'émission
function facade(style, seed) {
  const r = mulberry(seed);
  const lit = document.createElement('canvas'); lit.width = lit.height = 256;
  const lg = lit.getContext('2d'); lg.fillStyle = '#000'; lg.fillRect(0, 0, 256, 256);
  const map = ctex(256, 256, (g, w, h) => {
    g.fillStyle = style.wall; g.fillRect(0, 0, w, h);
    grain(g, w, h, 5000, style.grain);
    if (style.brick) {
      g.strokeStyle = 'rgba(0,0,0,.2)'; g.lineWidth = 1;
      for (let y = 0; y < h; y += 8) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); for (let x = ((y / 8) % 2) * 8; x < w; x += 16) { g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 8); g.stroke(); } }
    }
    g.fillStyle = 'rgba(0,0,0,.28)'; for (let fy = 0; fy < 3; fy++) g.fillRect(0, fy * 85 + 80, w, 5);
    for (let fy = 0; fy < 3; fy++) for (let fx = 0; fx < 3; fx++) {
      const x = fx * 85 + 20, y = fy * 85 + 14, ww = 45, hh = 56;
      g.fillStyle = style.frame; g.fillRect(x - 4, y - 4, ww + 8, hh + 8);
      const k = r();
      if (k < 0.17) {
        const c = r() < 0.2 ? '#8fb4ff' : r() < 0.5 ? '#ffb35c' : '#ffd49a';
        g.fillStyle = c; g.fillRect(x, y, ww, hh); lg.fillStyle = c; lg.fillRect(x, y, ww, hh);
        lg.fillStyle = 'rgba(0,0,0,.65)'; lg.fillRect(x + ww / 2 - 1, y, 2, hh); lg.fillRect(x, y + hh * 0.45, ww, 2);
      } else {
        const gr = g.createLinearGradient(x, y, x + ww, y + hh); gr.addColorStop(0, '#1b222b'); gr.addColorStop(1, '#06080b'); g.fillStyle = gr; g.fillRect(x, y, ww, hh);
        if (k > 0.78) { g.fillStyle = '#020203'; g.beginPath(); g.moveTo(x + r() * ww, y); g.lineTo(x + ww, y + r() * hh); g.lineTo(x + r() * ww, y + hh); g.lineTo(x, y + r() * hh); g.fill(); }
      }
      g.fillStyle = 'rgba(0,0,0,.4)'; g.fillRect(x + ww / 2 - 1, y, 2, hh); g.fillRect(x, y + hh * 0.45, ww, 2);
      if (r() < 0.22) { const gr = g.createLinearGradient(0, y - 2, 0, y - 60); gr.addColorStop(0, 'rgba(0,0,0,.75)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(x - 8, y - 60, ww + 16, 58); }
    }
  });
  const emi = new T.CanvasTexture(lit); emi.colorSpace = T.SRGBColorSpace; emi.wrapS = emi.wrapT = T.RepeatWrapping;
  return { map, emi };
}
const STY = [
  { wall: '#6e3b2c', grain: ['#7a4232', '#5e3226', '#83503d'], frame: '#bdb4a2', brick: 1 },
  { wall: '#5f6164', grain: ['#686a6d', '#55575a', '#4b4d50'], frame: '#35373a' },
  { wall: '#857559', grain: ['#927f66', '#7d6d57', '#9b8a70'], frame: '#463b30' },
  { wall: '#3f4a52', grain: ['#46525a', '#38424a'], frame: '#1c2226' },
  { wall: '#5a2e24', grain: ['#663528', '#4d271f'], frame: '#d3cbbb', brick: 1 },
];
const FAC = []; for (let i = 0; i < 10; i++) FAC.push(facade(STY[i % STY.length], 101 + i * 7));

// ---------------------------------------------------------------- matériaux
const MAT = {
  metal: new T.MeshStandardMaterial({ color: 0x3a3c42, metalness: 0.7, roughness: 0.38 }),
  metal2: new T.MeshStandardMaterial({ color: 0x1e1f23, metalness: 0.55, roughness: 0.5 }),
  wood: new T.MeshStandardMaterial({ color: 0x5e3420, roughness: 0.55, metalness: 0.05 }),
  woodD: new T.MeshStandardMaterial({ color: 0x4d2b16, roughness: 0.6 }),
  olive: new T.MeshStandardMaterial({ color: 0x4b5233, roughness: 0.8 }),
  sleeve: new T.MeshStandardMaterial({ color: 0x3f4632, roughness: 0.9 }),
  glove: new T.MeshStandardMaterial({ color: 0x2c2722, roughness: 0.8 }),
  glow: new T.MeshStandardMaterial({ color: 0x063a40, emissive: 0x2ef2ff, emissiveIntensity: 2.6, roughness: 0.3 }),
  vio: new T.MeshStandardMaterial({ color: 0x45326a, metalness: 0.6, roughness: 0.32 }),
  glass: new T.MeshStandardMaterial({ color: 0x7a3cff, emissive: 0x9a5cff, emissiveIntensity: 1.8, transparent: true, opacity: 0.8, roughness: 0.1 }),
  blade: new T.MeshStandardMaterial({ color: 0xc0c4cc, metalness: 0.9, roughness: 0.18 }),
  roof: new T.MeshStandardMaterial({ color: 0x1c1c1f, roughness: 0.95 }),
  cornice: new T.MeshStandardMaterial({ color: 0x2a2826, roughness: 0.9 }),
  concrete: new T.MeshStandardMaterial({ color: 0x8a877f, roughness: 0.9 }),
  burnt: new T.MeshStandardMaterial({ color: 0x1a1816, roughness: 0.95, metalness: 0.2 }),
  rust: new T.MeshStandardMaterial({ color: 0x4a2a18, roughness: 0.95 }),
  tire: new T.MeshStandardMaterial({ color: 0x111111, roughness: 0.95 }),
  darkGlass: new T.MeshStandardMaterial({ color: 0x07090c, roughness: 0.1, metalness: 0.4 }),
  sandbag: new T.MeshStandardMaterial({ color: 0x8a7a55, roughness: 1 }),
  trash: new T.MeshStandardMaterial({ color: 0x151515, roughness: 0.4 }),
  pole: new T.MeshStandardMaterial({ color: 0x2b2d30, metalness: 0.5, roughness: 0.6 }),
  lampOn: new T.MeshStandardMaterial({ color: 0xffe0a0, emissive: 0xffd08a, emissiveIntensity: 3 }),
  lampOff: new T.MeshStandardMaterial({ color: 0x333333, roughness: 0.4 }),
  stripe: new T.MeshStandardMaterial({ color: 0xb58f1c, roughness: 0.8, polygonOffset: true, polygonOffsetFactor: -2 }),
  white: new T.MeshStandardMaterial({ color: 0xaaa9a2, roughness: 0.8, polygonOffset: true, polygonOffsetFactor: -2 }),
  ember: new T.MeshStandardMaterial({ color: 0x220800, emissive: 0xff4a10, emissiveIntensity: 1.6, roughness: 1 }),
};
const FLASHM = new T.MeshBasicMaterial({ map: TX.flash, transparent: true, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide, color: 0xffd0a0 });

// ---------------------------------------------------------------- particules (points texturés)
const PV = `attribute vec4 pcol; attribute float psize; uniform float scale; uniform float fogD; varying vec4 vC; varying float vF;
void main(){ vC=pcol; vec4 mv=modelViewMatrix*vec4(position,1.0); float z=max(-mv.z,0.05); gl_PointSize=max(1.0,psize*scale/z); vF=exp(-fogD*fogD*z*z); gl_Position=projectionMatrix*mv; }`;
const PF = `uniform sampler2D map; varying vec4 vC; varying float vF;
void main(){ vec4 t=texture2D(map,gl_PointCoord); gl_FragColor=vec4(vC.rgb*t.rgb, t.a*vC.a*vF); }`;
class PSys {
  constructor(n, blend, tex) {
    this.n = n; this.c = 0;
    const F = (k) => new Float32Array(n * k);
    Object.assign(this, { p: F(3), v: F(3), col: F(4), sz: F(1), life: F(1), max: F(1), s0: F(1), s1: F(1), c0: F(3), c1: F(3), a0: F(1), g: F(1), dr: F(1) });
    const geo = new T.BufferGeometry();
    this.ap = new T.BufferAttribute(this.p, 3).setUsage(T.DynamicDrawUsage);
    this.ac = new T.BufferAttribute(this.col, 4).setUsage(T.DynamicDrawUsage);
    this.as = new T.BufferAttribute(this.sz, 1).setUsage(T.DynamicDrawUsage);
    geo.setAttribute('position', this.ap); geo.setAttribute('pcol', this.ac); geo.setAttribute('psize', this.as);
    geo.setDrawRange(0, 0);
    this.mat = new T.ShaderMaterial({ uniforms: { map: { value: tex }, scale: { value: 500 }, fogD: { value: 0.024 } }, vertexShader: PV, fragmentShader: PF, transparent: true, depthWrite: false, blending: blend });
    this.pts = new T.Points(geo, this.mat); this.pts.frustumCulled = false; this.geo = geo;
    scene.add(this.pts);
  }
  emit(x, y, z, vx, vy, vz, life, s0, s1, c0, c1, a, g = 0, dr = 0) {
    if (this.c >= this.n) return;
    const i = this.c++, i3 = i * 3;
    this.p[i3] = x; this.p[i3 + 1] = y; this.p[i3 + 2] = z;
    this.v[i3] = vx; this.v[i3 + 1] = vy; this.v[i3 + 2] = vz;
    this.life[i] = 0; this.max[i] = life; this.s0[i] = s0; this.s1[i] = s1;
    this.c0[i3] = c0[0]; this.c0[i3 + 1] = c0[1]; this.c0[i3 + 2] = c0[2];
    this.c1[i3] = c1[0]; this.c1[i3 + 1] = c1[1]; this.c1[i3 + 2] = c1[2];
    this.a0[i] = a; this.g[i] = g; this.dr[i] = dr;
  }
  kill(i) {
    const j = --this.c; if (i === j) return;
    const i3 = i * 3, j3 = j * 3;
    for (const k of ['p', 'v', 'c0', 'c1']) { const a = this[k]; a[i3] = a[j3]; a[i3 + 1] = a[j3 + 1]; a[i3 + 2] = a[j3 + 2]; }
    for (const k of ['life', 'max', 's0', 's1', 'a0', 'g', 'dr']) this[k][i] = this[k][j];
  }
  update(dt) {
    let i = 0;
    while (i < this.c) {
      this.life[i] += dt;
      if (this.life[i] >= this.max[i]) { this.kill(i); continue; }
      const i3 = i * 3, k = this.life[i] / this.max[i], d = Math.max(0, 1 - this.dr[i] * dt);
      this.v[i3 + 1] -= this.g[i] * dt;
      this.v[i3] *= d; this.v[i3 + 1] *= d; this.v[i3 + 2] *= d;
      this.p[i3] += this.v[i3] * dt; this.p[i3 + 1] += this.v[i3 + 1] * dt; this.p[i3 + 2] += this.v[i3 + 2] * dt;
      if (this.p[i3 + 1] < 0.02 && this.g[i] > 0) { this.p[i3 + 1] = 0.02; this.v[i3] *= 0.3; this.v[i3 + 1] = 0; this.v[i3 + 2] *= 0.3; }
      this.sz[i] = lerp(this.s0[i], this.s1[i], k);
      const f = k < 0.12 ? k / 0.12 : 1 - (k - 0.12) / 0.88, i4 = i * 4;
      this.col[i4] = lerp(this.c0[i3], this.c1[i3], k); this.col[i4 + 1] = lerp(this.c0[i3 + 1], this.c1[i3 + 1], k); this.col[i4 + 2] = lerp(this.c0[i3 + 2], this.c1[i3 + 2], k);
      this.col[i4 + 3] = this.a0[i] * f;
      i++;
    }
    this.geo.setDrawRange(0, this.c);
    this.ap.needsUpdate = this.ac.needsUpdate = this.as.needsUpdate = true;
  }
}
const FIRE = new PSys(2600, T.AdditiveBlending, TX.soft);
const SMOKE = new PSys(1400, T.NormalBlending, TX.smoke);
const GORE = new PSys(1600, T.NormalBlending, TX.soft);
SMOKE.pts.renderOrder = 1; FIRE.pts.renderOrder = 2;

// traçantes et éclairs
class Lines {
  constructor(n) {
    this.n = n; this.c = 0;
    this.pos = new Float32Array(n * 6); this.col = new Float32Array(n * 6);
    this.life = new Float32Array(n); this.max = new Float32Array(n); this.rgb = new Float32Array(n * 3);
    const geo = new T.BufferGeometry();
    this.ap = new T.BufferAttribute(this.pos, 3).setUsage(T.DynamicDrawUsage);
    this.ac = new T.BufferAttribute(this.col, 3).setUsage(T.DynamicDrawUsage);
    geo.setAttribute('position', this.ap); geo.setAttribute('color', this.ac); geo.setDrawRange(0, 0);
    this.geo = geo;
    this.obj = new T.LineSegments(geo, new T.LineBasicMaterial({ vertexColors: true, transparent: true, blending: T.AdditiveBlending, depthWrite: false, fog: false }));
    this.obj.frustumCulled = false; scene.add(this.obj);
  }
  add(a, b, rgb, life) {
    if (this.c >= this.n) return;
    const i = this.c++;
    this.pos.set([a.x, a.y, a.z, b.x, b.y, b.z], i * 6);
    this.rgb.set(rgb, i * 3); this.life[i] = 0; this.max[i] = life;
  }
  update(dt) {
    let i = 0;
    while (i < this.c) {
      this.life[i] += dt;
      if (this.life[i] >= this.max[i]) {
        const j = --this.c;
        if (i !== j) { this.pos.copyWithin(i * 6, j * 6, j * 6 + 6); this.rgb.copyWithin(i * 3, j * 3, j * 3 + 3); this.life[i] = this.life[j]; this.max[i] = this.max[j]; }
        continue;
      }
      const f = 1 - this.life[i] / this.max[i];
      for (let e = 0; e < 2; e++) for (let k = 0; k < 3; k++) this.col[i * 6 + e * 3 + k] = this.rgb[i * 3 + k] * f * (e ? 1 : 0.35);
      i++;
    }
    this.geo.setDrawRange(0, this.c * 2);
    this.ap.needsUpdate = this.ac.needsUpdate = true;
  }
}
const LINES = new Lines(400);

// taches de sang au sol
const DECALS = [];
const decalGeo = new T.PlaneGeometry(1, 1); decalGeo.rotateX(-Math.PI / 2);
const decalMat = new T.MeshStandardMaterial({ map: TX.blood, transparent: true, depthWrite: false, roughness: 0.25, polygonOffset: true, polygonOffsetFactor: -4 });
function decal(x, z, s, life = 40) {
  const m = new T.Mesh(decalGeo, life === Infinity ? decalMat : decalMat.clone());
  m.position.set(x, 0.135, z); m.rotation.y = Math.random() * 6.28; m.scale.set(s, 1, s); m.receiveShadow = true;
  scene.add(m);
  if (life !== Infinity) { DECALS.push({ m, t: 0, life }); if (DECALS.length > 40) { const d = DECALS.shift(); scene.remove(d.m); d.m.material.dispose(); } }
}

// ---------------------------------------------------------------- la ville
const cols = [];   // boîtes de collision { x0, x1, z0, z1, h }
function addCol(x0, x1, z0, z1, h) { const c = { x0, x1, z0, z1, h }; cols.push(c); return c; }
function mesh(geo, mat, x, y, z, shadow = true) { const m = new T.Mesh(geo, mat); m.position.set(x, y, z); if (shadow) { m.castShadow = true; m.receiveShadow = true; } scene.add(m); return m; }

// sol
{
  const g = new T.Mesh(new T.PlaneGeometry(240, 240), new T.MeshStandardMaterial({ map: texRep(TX.asphalt, 60, 60), roughness: 0.92 }));
  g.rotation.x = -Math.PI / 2; g.receiveShadow = true; scene.add(g);
}
function slab(x0, x1, z0, z1, h, tex, ts = 4) {
  const m = new T.Mesh(new T.BoxGeometry(x1 - x0, h, z1 - z0), new T.MeshStandardMaterial({ map: texRep(tex, (x1 - x0) / ts, (z1 - z0) / ts), roughness: 0.9 }));
  m.position.set((x0 + x1) / 2, h / 2, (z0 + z1) / 2); m.receiveShadow = true; scene.add(m);
}
// trottoirs
for (const s of [-1, 1]) {
  for (const t of [-1, 1]) {
    const a0 = 10, a1 = 47;
    slab(s * 7 < 0 ? -10 : 7, s * 7 < 0 ? -7 : 10, t < 0 ? -a1 : a0, t < 0 ? -a0 : a1, 0.13, TX.walk);   // le long de la rue nord-sud
    if (!(s > 0 && t < 0)) slab(t < 0 ? -a1 : a0, t < 0 ? -a0 : a1, s * 7 < 0 ? -10 : 7, s * 7 < 0 ? -7 : 10, 0.13, TX.walk); // rue est-ouest
    slab(s < 0 ? -10 : 7, s < 0 ? -7 : 10, t < 0 ? -10 : 7, t < 0 ? -7 : 10, 0.13, TX.walk);           // coins
  }
}
slab(10, 30, -10, -7, 0.13, TX.walk); slab(30, 47, -10, -7, 0.13, TX.walk);
slab(10, 30, -30, -10, 0.12, TX.pave, 6);                                // la place
// marquages
{
  const dash = new T.PlaneGeometry(0.22, 3); dash.rotateX(-Math.PI / 2);
  const dashX = new T.PlaneGeometry(3, 0.22); dashX.rotateX(-Math.PI / 2);
  for (let z = 12; z < 45; z += 6) for (const s of [-1, 1]) mesh(dash, MAT.stripe, 0, 0.012, s * z, false).receiveShadow = true;
  for (let x = 12; x < 45; x += 6) for (const s of [-1, 1]) mesh(dashX, MAT.stripe, s * x, 0.012, 0, false).receiveShadow = true;
  const zb = new T.PlaneGeometry(0.55, 2.6); zb.rotateX(-Math.PI / 2);
  const zbX = new T.PlaneGeometry(2.6, 0.55); zbX.rotateX(-Math.PI / 2);
  for (const s of [-1, 1]) for (let i = -6; i <= 6; i += 1.1) { mesh(zb, MAT.white, i, 0.012, s * 11.6, false).receiveShadow = true; mesh(zbX, MAT.white, s * 11.6, 0.012, i, false).receiveShadow = true; }
  // places de parking
  const pl = new T.PlaneGeometry(0.15, 5); pl.rotateX(-Math.PI / 2);
  for (let x = 12; x <= 28; x += 2.8) mesh(pl, MAT.white, x, 0.13, -27, false);
}

// immeubles
function building(x0, x1, z0, z1, h) {
  const w = x1 - x0, d = z1 - z0, f = FAC[(R() * FAC.length) | 0], S = 8.5;
  const mk = (rx) => new T.MeshStandardMaterial({ map: texRep(f.map, rx, h / S), emissiveMap: texRep(f.emi, rx, h / S), emissive: 0xffffff, emissiveIntensity: 1.3, roughness: 0.9, envMapIntensity: 0.35 });
  const mx = mk(d / S), mz = mk(w / S);
  const m = new T.Mesh(new T.BoxGeometry(w, h, d), [mx, mx, MAT.roof, MAT.roof, mz, mz]);
  m.position.set((x0 + x1) / 2, h / 2, (z0 + z1) / 2); m.castShadow = m.receiveShadow = true; scene.add(m);
  const c = new T.Mesh(new T.BoxGeometry(w + 0.5, 0.45, d + 0.5), MAT.cornice); c.position.set(m.position.x, h - 0.2, m.position.z); scene.add(c);
  const b = new T.Mesh(new T.BoxGeometry(w + 0.12, 0.9, d + 0.12), MAT.cornice); b.position.set(m.position.x, 0.45, m.position.z); b.receiveShadow = true; scene.add(b);
  addCol(x0, x1, z0, z1, h);
}
function fill(ax0, ax1, az0, az1, sx, sz) {
  const w = ax1 - ax0, d = az1 - az0;
  if (w > 19 || d > 19) {
    if (w >= d) { const m = ax0 + w * sr(0.38, 0.62); fill(ax0, m, az0, az1, sx, sz); fill(m, ax1, az0, az1, sx, sz); }
    else { const m = az0 + d * sr(0.38, 0.62); fill(ax0, ax1, az0, m, sx, sz); fill(ax0, ax1, m, az1, sx, sz); }
    return;
  }
  const xa = sx * ax0, xb = sx * ax1, za = sz * az0, zb = sz * az1;
  building(Math.min(xa, xb), Math.max(xa, xb), Math.min(za, zb), Math.max(za, zb), sr(8, 22) + (R() < 0.25 ? sr(8, 18) : 0));
}
fill(10, 52, 10, 52, -1, -1);
fill(10, 52, 10, 52, -1, 1);
fill(10, 52, 10, 52, 1, 1);
fill(30, 52, 10, 30, 1, -1);
fill(10, 52, 30, 52, 1, -1);
// silhouettes lointaines
for (let i = 0; i < 26; i++) {
  const a = i / 26 * Math.PI * 2 + sr(-0.08, 0.08), r = sr(62, 95), w = sr(12, 24), h = sr(18, 60);
  const f = FAC[(R() * FAC.length) | 0];
  const m = new T.Mesh(new T.BoxGeometry(w, h, w), new T.MeshStandardMaterial({ map: texRep(f.map, w / 8.5, h / 8.5), emissiveMap: texRep(f.emi, w / 8.5, h / 8.5), emissive: 0xffffff, emissiveIntensity: 1.6, roughness: 1 }));
  m.position.set(Math.cos(a) * r, h / 2, Math.sin(a) * r); m.rotation.y = -a; scene.add(m);
}
addCol(-60, 60, -60, -50, 40); addCol(-60, 60, 50, 60, 40); addCol(-60, -50, -50, 50, 40); addCol(50, 60, -50, 50, 40);

// voitures
const FIRES = [];
function car(x, z, ry, opt = {}) {
  const g = new T.Group();
  const paint = opt.burnt ? MAT.burnt : new T.MeshStandardMaterial({ color: opt.color || pick([0x6b1d1a, 0x1f3550, 0x6d6a62, 0x2b3a2a, 0x8a7a3a, 0x222222]), metalness: 0.5, roughness: 0.45 });
  const body = new T.Mesh(new T.BoxGeometry(1.8, 0.62, 4.3), paint); body.position.y = 0.6; g.add(body);
  const cab = new T.Mesh(new T.BoxGeometry(1.6, 0.58, 2.2), opt.burnt ? MAT.burnt : paint); cab.position.set(0, 1.18, 0.15); g.add(cab);
  for (const s of [-1, 1]) { const gl = new T.Mesh(new T.BoxGeometry(1.62, 0.42, 1.9), MAT.darkGlass); gl.position.set(0, 1.18, 0.15); gl.scale.set(1, 1, 1); g.add(gl); break; }
  const wg = new T.CylinderGeometry(0.36, 0.36, 0.26, 14); wg.rotateZ(Math.PI / 2);
  for (const sx of [-0.85, 0.85]) for (const sz of [-1.35, 1.4]) { const wh = new T.Mesh(wg, opt.burnt ? MAT.rust : MAT.tire); wh.position.set(sx, 0.36, sz); g.add(wh); }
  if (!opt.burnt) { const hl = new T.Mesh(new T.BoxGeometry(1.5, 0.12, 0.05), MAT.lampOff); hl.position.set(0, 0.72, -2.16); g.add(hl); }
  if (opt.police) { const bar = new T.Mesh(new T.BoxGeometry(1, 0.12, 0.25), new T.MeshStandardMaterial({ color: 0x2244ff, emissive: 0x2244ff, emissiveIntensity: 0.6 })); bar.position.set(0, 1.53, 0.15); g.add(bar); }
  g.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  g.position.set(x, 0, z); g.rotation.y = ry;
  if (opt.flip) { g.rotation.z = Math.PI; g.position.y = 1.5; }
  scene.add(g);
  const c = Math.abs(Math.cos(ry)), s = Math.abs(Math.sin(ry));
  const hx = s * 2.15 + c * 0.9, hz = c * 2.15 + s * 0.9;
  addCol(x - hx, x + hx, z - hz, z + hz, 1.55);
  if (opt.fire) {
    const fx = Math.sin(ry), fz = Math.cos(ry);
    addFire(x - fx * 1.4, 0.95, z - fz * 1.4, 0.55, 1.0, 70, true);
    addFire(x + fx * 0.3, 1.35, z + fz * 0.3, 0.6, 1.15, 80, false);
    const em = new T.Mesh(new T.BoxGeometry(1.4, 0.05, 3.6), MAT.ember); em.position.set(x, 0.92, z); em.rotation.y = ry; scene.add(em);
    decal(x, z, 5.5, Infinity);
  }
  return g;
}
function addFire(x, y, z, r, s, rate, light) {
  const f = { x, y, z, r, s, rate, acc: 0, light: null, base: 0, ph: Math.random() * 10 };
  if (light) { f.light = new T.PointLight(0xff7a2a, 0, 24, 2); f.base = 55; f.light.position.set(x, y + 1.4, z); scene.add(f.light); }
  FIRES.push(f); return f;
}
function bus(x, z, ry, fire) {
  const g = new T.Group();
  const body = new T.Mesh(new T.BoxGeometry(2.6, 2.9, 11.5), fire ? MAT.burnt : new T.MeshStandardMaterial({ color: 0x9a9890, roughness: 0.6, metalness: 0.3 }));
  body.position.y = 1.85; g.add(body);
  const win = new T.Mesh(new T.BoxGeometry(2.64, 0.9, 10.4), MAT.darkGlass); win.position.set(0, 2.35, 0.2); g.add(win);
  if (!fire) { const band = new T.Mesh(new T.BoxGeometry(2.64, 0.3, 11.52), new T.MeshStandardMaterial({ color: 0x8a1a14, roughness: 0.6 })); band.position.y = 1.4; g.add(band); }
  const wg = new T.CylinderGeometry(0.5, 0.5, 0.3, 14); wg.rotateZ(Math.PI / 2);
  for (const sx of [-1.2, 1.2]) for (const sz of [-3.8, 3.8]) { const wh = new T.Mesh(wg, MAT.tire); wh.position.set(sx, 0.5, sz); g.add(wh); }
  g.traverse((o) => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; } });
  g.position.set(x, 0, z); g.rotation.y = ry; scene.add(g);
  if (fire) {
    const fx = Math.sin(ry), fz = Math.cos(ry);
    for (let k = -1; k <= 1; k++) addFire(x + fx * k * 3.5, 3.1, z + fz * k * 3.5, 0.9, 1.4, 70, k === 0);
  }
}
function jersey(x, z, ry) { const m = mesh(new T.BoxGeometry(0.6, 0.85, 2.2), MAT.concrete, x, 0.42, z); m.rotation.y = ry; }
// barrages au bout des 4 rues
function barricade(axis, s) {
  const at = s * 45.5;
  for (let i = -9; i <= 9; i += 2.1) {
    if (axis === 'z') jersey(i + sr(-0.2, 0.2), at + sr(-0.4, 0.4), Math.PI / 2 + sr(-0.25, 0.25));
    else jersey(at + sr(-0.4, 0.4), i + sr(-0.2, 0.2), sr(-0.25, 0.25));
  }
  if (axis === 'z') addCol(-10, 10, at - 1.2, at + 1.2, 3); else addCol(at - 1.2, at + 1.2, -10, 10, 3);
}
barricade('z', -1); barricade('z', 1); barricade('x', -1); barricade('x', 1);
bus(2, 48.6, Math.PI / 2 + 0.12, true);
bus(-48.6, 1, 0.08, false);
car(-2, -48.3, Math.PI / 2 + 0.3, { burnt: true });
car(48.3, -3, 0.25, {});
car(48.6, 4, -0.2, { burnt: true });

// voitures en feu et épaves dans les rues
car(-3.6, 20, 0.35, { burnt: true, fire: true });
car(4.4, -24, 2.9, { burnt: true, fire: true });
car(-24, 3.6, 1.3, { burnt: true, fire: true });
car(23, -3.4, 1.85, { burnt: true, fire: true });
car(3.9, 32, 0.12, {});
car(-4.2, -35, 3.02, { color: 0x6b1d1a });
car(-34, -3.4, 1.6, {});
car(34, 3.8, 1.5, { burnt: true });
car(15.5, -16, 0.06, { color: 0x1f3550 });
car(25.2, -26.6, 0.02, { burnt: true });
car(5.8, 6.4, 0.9, { flip: true, police: true, burnt: false, color: 0xe8e8e8 });
car(-5.6, -7.2, 2.4, { police: true, color: 0x202020 });

// lampadaires
const STREET_LIGHTS = [];
function lamp(x, z, dir, on) {
  const p = mesh(new T.CylinderGeometry(0.08, 0.12, 6.2, 8), MAT.pole, x, 3.1, z);
  const arm = mesh(new T.BoxGeometry(0.1, 0.1, 1.6), MAT.pole, x + dir[0] * 0.8, 6.1, z + dir[1] * 0.8);
  arm.rotation.y = Math.atan2(dir[0], dir[1]);
  const hx = x + dir[0] * 1.5, hz = z + dir[1] * 1.5;
  mesh(new T.BoxGeometry(0.5, 0.15, 0.3), on ? MAT.lampOn : MAT.lampOff, hx, 6.0, hz, false);
  addCol(x - 0.15, x + 0.15, z - 0.15, z + 0.15, 6);
  if (on) { const l = new T.PointLight(0xffd8a0, 30, 20, 2); l.position.set(hx, 5.8, hz); scene.add(l); STREET_LIGHTS.push({ l, base: 30, ph: Math.random() * 9, flick: STREET_LIGHTS.length === 1 }); }
}
lamp(8.6, 14, [-1, 0], true); lamp(-8.6, -14, [1, 0], true);
lamp(8.6, -38, [-1, 0], false); lamp(-8.6, 30, [1, 0], false); lamp(-30, 8.6, [0, -1], false); lamp(38, 8.6, [0, -1], false);

// petits décors
function trashBag(x, z) { const m = mesh(new T.SphereGeometry(0.4, 8, 6), MAT.trash, x, 0.25, z); m.scale.set(1, 0.7, 0.9); }
function dumpster(x, z, ry) {
  const g = mesh(new T.BoxGeometry(2, 1.3, 1.1), new T.MeshStandardMaterial({ color: 0x24402a, roughness: 0.7, metalness: 0.3 }), x, 0.65, z);
  g.rotation.y = ry;
  const c = Math.abs(Math.cos(ry)), s = Math.abs(Math.sin(ry));
  addCol(x - (c * 1 + s * 0.55), x + (c * 1 + s * 0.55), z - (s * 1 + c * 0.55), z + (s * 1 + c * 0.55), 1.3);
  for (let i = 0; i < 3; i++) trashBag(x + rand(-1.5, 1.5), z + rand(-1.5, 1.5));
}
function barrel(x, z) {
  mesh(new T.CylinderGeometry(0.32, 0.32, 0.95, 12), MAT.rust, x, 0.48, z);
  addCol(x - 0.33, x + 0.33, z - 0.33, z + 0.33, 0.95);
  addFire(x, 0.95, z, 0.18, 0.55, 28, false);
}
function sandbags(x, z, ry, n = 4) {
  for (let i = 0; i < n; i++) for (let k = 0; k < 2; k++) {
    const m = mesh(new T.CapsuleGeometry(0.17, 0.45, 3, 8), MAT.sandbag, 0, 0.17 + k * 0.3, 0);
    m.rotation.set(0, ry, Math.PI / 2);
    const o = (i - (n - 1) / 2) * 0.62 + (k ? 0.3 : 0);
    m.position.x = x + Math.cos(ry) * o; m.position.z = z - Math.sin(ry) * o;
  }
}
function rubble(x, z, n) { for (let i = 0; i < n; i++) { const s = rand(0.15, 0.5); const m = mesh(new T.BoxGeometry(s, s * 0.6, s * rand(0.6, 1.4)), pick([MAT.concrete, MAT.cornice, MAT.burnt]), x + rand(-1.6, 1.6), s * 0.3, z + rand(-1.6, 1.6)); m.rotation.set(rand(-0.4, 0.4), rand(0, 6), rand(-0.4, 0.4)); } }
dumpster(-8.6, 38, 1.57); dumpster(12, -34.4, 0); dumpster(-38, -8.6, 0.05);
barrel(8.4, -12.5); barrel(-12.5, 8.3); barrel(28.2, -11.8);
for (const [x, z] of [[-8, 24], [8, -30], [-20, -8.3], [18, 8.4], [-41, 8.2], [8.3, 42]]) { trashBag(x, z); trashBag(x + 0.6, z + 0.4); }
rubble(-2, 40, 10); rubble(38, -1, 10); rubble(-40, 3, 8); rubble(0, -40, 10); rubble(14, -24, 6);
for (let i = 0; i < 26; i++) decal(sr(-40, 40) * (R() < 0.5 ? 1 : 0.15), sr(-40, 40) * (R() < 0.5 ? 0.15 : 1), sr(0.8, 2.6), Infinity);

// ---------------------------------------------------------------- navigation des zombies (grille 1 m, distances au joueur)
const NG = 100, NO = -50;
const walk = new Uint8Array(NG * NG), ndist = new Int32Array(NG * NG).fill(-1), queue = new Int32Array(NG * NG);
function blocked(x, z, r) { for (const c of cols) if (x > c.x0 - r && x < c.x1 + r && z > c.z0 - r && z < c.z1 + r) return true; return false; }
function cellOf(x, z) { const i = Math.floor(x - NO), j = Math.floor(z - NO); return i < 0 || j < 0 || i >= NG || j >= NG ? -1 : j * NG + i; }
function buildNav() { for (let j = 0; j < NG; j++) for (let i = 0; i < NG; i++) walk[j * NG + i] = blocked(NO + i + 0.5, NO + j + 0.5, 0.42) ? 0 : 1; }
let navCell = -2;
function flow(px, pz) {
  let s = cellOf(px, pz); if (s < 0) return;
  ndist.fill(-1);
  if (!walk[s]) { let best = -1, bd = 1e9; const si = s % NG, sj = (s / NG) | 0; for (let dj = -3; dj <= 3; dj++) for (let di = -3; di <= 3; di++) { const n = (sj + dj) * NG + si + di; if (n >= 0 && n < NG * NG && walk[n] && di * di + dj * dj < bd) { bd = di * di + dj * dj; best = n; } } if (best < 0) return; s = best; }
  let h = 0, t = 0; ndist[s] = 0; queue[t++] = s;
  while (h < t) {
    const c = queue[h++], i = c % NG, d = ndist[c] + 1;
    if (i > 0 && walk[c - 1] && ndist[c - 1] < 0) { ndist[c - 1] = d; queue[t++] = c - 1; }
    if (i < NG - 1 && walk[c + 1] && ndist[c + 1] < 0) { ndist[c + 1] = d; queue[t++] = c + 1; }
    if (c >= NG && walk[c - NG] && ndist[c - NG] < 0) { ndist[c - NG] = d; queue[t++] = c - NG; }
    if (c < NG * NG - NG && walk[c + NG] && ndist[c + NG] < 0) { ndist[c + NG] = d; queue[t++] = c + NG; }
  }
}
const NB = [[-1, 0], [1, 0], [0, -1], [0, 1], [-1, -1], [1, -1], [-1, 1], [1, 1]];
function nextStep(x, z, out) {
  const c = cellOf(x, z); if (c < 0 || ndist[c] < 0) return false;
  const i = c % NG, j = (c / NG) | 0; let best = c, bd = ndist[c];
  for (const [di, dj] of NB) {
    const ni = i + di, nj = j + dj; if (ni < 0 || nj < 0 || ni >= NG || nj >= NG) continue;
    const n = nj * NG + ni; if (!walk[n] || ndist[n] < 0) continue;
    if (di && dj && (!walk[j * NG + ni] || !walk[nj * NG + i])) continue;
    if (ndist[n] < bd) { bd = ndist[n]; best = n; }
  }
  if (best === c) return false;
  out.x = NO + (best % NG) + 0.5; out.z = NO + ((best / NG) | 0) + 0.5; return true;
}
function collide(o, r) {
  for (const c of cols) {
    if (o.x > c.x0 - r && o.x < c.x1 + r && o.z > c.z0 - r && o.z < c.z1 + r) {
      const nx = clamp(o.x, c.x0, c.x1), nz = clamp(o.z, c.z0, c.z1);
      const dx = o.x - nx, dz = o.z - nz, d2 = dx * dx + dz * dz;
      if (d2 > 1e-8) { const d = Math.sqrt(d2); if (d < r) { o.x = nx + dx / d * r; o.z = nz + dz / d * r; } }
      else { const l = o.x - c.x0, rr = c.x1 - o.x, t = o.z - c.z0, b = c.z1 - o.z, m = Math.min(l, rr, t, b); if (m === l) o.x = c.x0 - r; else if (m === rr) o.x = c.x1 + r; else if (m === t) o.z = c.z0 - r; else o.z = c.z1 + r; }
    }
  }
}
function rayAABB(ox, oy, oz, dx, dy, dz, c, max) {
  let t0 = 0, t1 = max;
  const ax = [[ox, dx, c.x0, c.x1], [oy, dy, 0, c.h], [oz, dz, c.z0, c.z1]];
  for (const [o, d, lo, hi] of ax) {
    if (Math.abs(d) < 1e-9) { if (o < lo || o > hi) return Infinity; continue; }
    let a = (lo - o) / d, b = (hi - o) / d; if (a > b) { const s = a; a = b; b = s; }
    if (a > t0) t0 = a; if (b < t1) t1 = b; if (t0 > t1) return Infinity;
  }
  return t0;
}
function wallT(o, d, max) {
  let best = max; if (d.y < -1e-4) { const t = -o.y / d.y; if (t < best) best = t; }
  for (const c of cols) { const t = rayAABB(o.x, o.y, o.z, d.x, d.y, d.z, c, best); if (t < best) best = t; }
  return best;
}

// ---------------------------------------------------------------- son (tout est fabriqué, aucun fichier)
const SND = (() => {
  let ctx = null, out = null, noise = null, fireG = null;
  const ok = () => ctx && ctx.state === 'running';
  function init() {
    if (ctx) { if (ctx.state !== 'running') ctx.resume(); return; }
    const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
    ctx = new AC();
    const comp = ctx.createDynamicsCompressor(); comp.threshold.value = -12; comp.ratio.value = 4;
    out = ctx.createGain(); out.gain.value = settings.vol; out.connect(comp); comp.connect(ctx.destination);
    const len = ctx.sampleRate * 2; noise = ctx.createBuffer(1, len, ctx.sampleRate);
    const d = noise.getChannelData(0); for (let i = 0; i < len; i++) d[i] = Math.random() * 2 - 1;
    ambience();
  }
  function dest(pan, g) {
    const gn = ctx.createGain(); gn.gain.value = g;
    if (pan && ctx.createStereoPanner) { const p = ctx.createStereoPanner(); p.pan.value = clamp(pan, -1, 1); gn.connect(p); p.connect(out); } else gn.connect(out);
    return gn;
  }
  function nz(t, dur, o = {}) {
    const { f = 1000, type = 'lowpass', q = 0.7, g = 0.5, a = 0.002, f2 = null, to = out } = o;
    const s = ctx.createBufferSource(); s.buffer = noise; s.loop = true;
    const bf = ctx.createBiquadFilter(); bf.type = type; bf.frequency.setValueAtTime(f, t); if (f2) bf.frequency.exponentialRampToValueAtTime(f2, t + dur); bf.Q.value = q;
    const e = ctx.createGain(); e.gain.setValueAtTime(0.0001, t); e.gain.exponentialRampToValueAtTime(g, t + a); e.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    s.connect(bf); bf.connect(e); e.connect(to); s.start(t, Math.random() * 1.5); s.stop(t + dur + 0.05);
  }
  function osc(t, dur, o = {}) {
    const { f = 440, f2 = null, type = 'sine', g = 0.3, a = 0.005, to = out } = o;
    const os = ctx.createOscillator(); os.type = type; os.frequency.setValueAtTime(f, t); if (f2) os.frequency.exponentialRampToValueAtTime(f2, t + dur);
    const e = ctx.createGain(); e.gain.setValueAtTime(0.0001, t); e.gain.exponentialRampToValueAtTime(g, t + a); e.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    os.connect(e); e.connect(to); os.start(t); os.stop(t + dur + 0.05);
  }
  const GUN = { pistol: [2600, 0.18, 150, 0.6], smg: [2300, 0.13, 120, 0.45], shotgun: [1400, 0.5, 75, 0.85], rifle: [1700, 0.55, 85, 0.85], mg: [2000, 0.14, 105, 0.45], ar: [2100, 0.2, 110, 0.55] };
  function shot(kind) {
    if (!ok()) return; const t = ctx.currentTime;
    if (kind === 'zap') { osc(t, 0.4, { f: 1900, f2: 110, type: 'sawtooth', g: 0.22 }); osc(t, 0.25, { f: 700, f2: 2600, type: 'square', g: 0.07 }); nz(t, 0.3, { f: 3800, type: 'bandpass', q: 2, g: 0.3 }); osc(t, 0.5, { f: 70, f2: 35, g: 0.4 }); return; }
    const [f, d, b, g] = GUN[kind] || GUN.pistol;
    nz(t, d, { f, f2: 280, g, a: 0.001 });
    nz(t, 0.035, { f: 7000, type: 'highpass', g: g * 0.5, a: 0.0005 });
    osc(t, d * 0.8, { f: b, f2: 38, g: g * 0.9, a: 0.002 });
    nz(t + 0.07, d * 3, { f: 520, f2: 120, g: g * 0.12, a: 0.03 });
  }
  const click = () => { if (ok()) nz(ctx.currentTime, 0.03, { f: 3000, type: 'bandpass', q: 3, g: 0.3 }); };
  function reload(dur) { if (!ok()) return; const t = ctx.currentTime; nz(t + 0.15, 0.05, { f: 1800, type: 'bandpass', q: 4, g: 0.35 }); nz(t + dur * 0.55, 0.06, { f: 1100, type: 'bandpass', q: 4, g: 0.4 }); nz(t + dur * 0.9, 0.05, { f: 2600, type: 'bandpass', q: 5, g: 0.45 }); }
  function groan(dist, pan, run) {
    if (!ok()) return; const g = Math.pow(clamp(1 - dist / 30, 0, 1), 1.4) * 0.55; if (g < 0.01) return;
    const t = ctx.currentTime, to = dest(pan, g), f = run ? rand(150, 240) : rand(68, 112), d = rand(0.6, 1.4);
    const o = ctx.createOscillator(); o.type = 'sawtooth'; o.frequency.setValueAtTime(f, t); o.frequency.linearRampToValueAtTime(f * rand(0.6, 0.85), t + d);
    const lfo = ctx.createOscillator(); lfo.frequency.value = rand(5, 9); const lg = ctx.createGain(); lg.gain.value = f * 0.07; lfo.connect(lg); lg.connect(o.frequency);
    const bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = run ? 950 : rand(420, 650); bp.Q.value = 3;
    const e = ctx.createGain(); e.gain.setValueAtTime(0.0001, t); e.gain.exponentialRampToValueAtTime(0.7, t + 0.12); e.gain.exponentialRampToValueAtTime(0.0001, t + d);
    o.connect(bp); bp.connect(e); e.connect(to); o.start(t); lfo.start(t); o.stop(t + d + 0.05); lfo.stop(t + d + 0.05);
    nz(t, d * 0.8, { f: run ? 2400 : 1100, type: 'bandpass', q: 1.5, g: 0.16, a: 0.08, to });
  }
  function flesh(head) { if (!ok()) return; const t = ctx.currentTime; nz(t, 0.09, { f: 420, g: 0.45 }); if (head) nz(t, 0.06, { f: 3200, type: 'bandpass', q: 2, g: 0.35 }); }
  function tick(kill) { if (ok()) osc(ctx.currentTime, 0.05, { f: kill ? 900 : 1900, type: 'square', g: 0.04 }); }
  function hurt() { if (!ok()) return; const t = ctx.currentTime; nz(t, 0.22, { f: 320, g: 0.7 }); osc(t, 0.3, { f: 120, f2: 55, type: 'sawtooth', g: 0.18 }); }
  function heart() { if (!ok()) return; const t = ctx.currentTime; osc(t, 0.15, { f: 58, f2: 40, g: 0.5 }); osc(t + 0.22, 0.15, { f: 52, f2: 38, g: 0.4 }); }
  function buy() { if (!ok()) return; const t = ctx.currentTime; for (let i = 0; i < 5; i++) osc(t + i * 0.05, 0.3, { f: rand(1800, 3400), type: 'triangle', g: 0.1 }); nz(t, 0.08, { f: 4000, type: 'highpass', g: 0.2 }); }
  function deny() { if (!ok()) return; const t = ctx.currentTime; osc(t, 0.14, { f: 150, type: 'square', g: 0.1 }); osc(t + 0.17, 0.2, { f: 120, type: 'square', g: 0.1 }); }
  function bell(t, g) { [220, 607, 1188, 1958].forEach((f, i) => osc(t, 3.2 - i * 0.6, { f, g: g * 0.26 / (i + 1), a: 0.002 })); }
  function boom(t, g = 0.8) { osc(t, 1.3, { f: 90, f2: 28, g, a: 0.01 }); nz(t, 1.1, { f: 220, f2: 40, g: g * 0.6, a: 0.01 }); }
  function roundStart() {
    if (!ok()) return; const t = ctx.currentTime;
    [73.4, 110, 146.8, 174.6].forEach((f) => {
      const to = dest(0, 0.22), o = ctx.createOscillator(); o.type = 'sawtooth'; o.frequency.value = f; o.detune.value = rand(-9, 9);
      const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.setValueAtTime(180, t); lp.frequency.linearRampToValueAtTime(1500, t + 1.6); lp.frequency.linearRampToValueAtTime(260, t + 4.2);
      const e = ctx.createGain(); e.gain.setValueAtTime(0.0001, t); e.gain.exponentialRampToValueAtTime(0.5, t + 0.9); e.gain.exponentialRampToValueAtTime(0.0001, t + 4.6);
      o.connect(lp); lp.connect(e); e.connect(to); o.start(t); o.stop(t + 4.7);
    });
    bell(t + 0.05, 1); boom(t);
  }
  function roundEnd() { if (!ok()) return; const t = ctx.currentTime; [146.8, 138.6, 110, 73.4].forEach((f, i) => osc(t + i * 0.38, 1.5, { f, type: 'triangle', g: 0.17, a: 0.05 })); bell(t + 1.5, 0.8); }
  function boxTune(dur) {
    if (!ok()) return; const t0 = ctx.currentTime; const sc = [0, 3, 7, 10, 12, 10, 7, 3, 5, 8, 12, 15, 12, 8, 7, 3];
    let tt = 0, st = 0.1, i = 0;
    while (tt < dur) { const f = 523.25 * Math.pow(2, sc[i % sc.length] / 12); osc(t0 + tt, 0.6, { f, type: 'triangle', g: 0.09 }); osc(t0 + tt, 0.4, { f: f * 2, g: 0.03 }); tt += st; st *= 1.055; i++; }
    osc(t0 + dur, 1.4, { f: 261.6, type: 'triangle', g: 0.14 }); osc(t0 + dur, 1.4, { f: 392, type: 'triangle', g: 0.1 });
  }
  function laugh() { if (!ok()) return; const t = ctx.currentTime; for (let i = 0; i < 4; i++) { osc(t + i * 0.22, 0.18, { f: 140 - i * 12, f2: 100 - i * 10, type: 'sawtooth', g: 0.18 }); nz(t + i * 0.22, 0.16, { f: 900, type: 'bandpass', q: 2, g: 0.2 }); } boom(t + 1, 0.4); }
  function powerup() { if (!ok()) return; const t = ctx.currentTime; [523, 659, 784, 1046, 1318].forEach((f, i) => osc(t + i * 0.07, 0.5, { f, type: 'triangle', g: 0.12 })); }
  function knife() { if (!ok()) return; const t = ctx.currentTime; nz(t, 0.16, { f: 800, f2: 4000, type: 'bandpass', q: 1.5, g: 0.35 }); }
  function explode() { if (!ok()) return; const t = ctx.currentTime; boom(t, 1); nz(t, 2, { f: 1200, f2: 60, g: 0.7, a: 0.005 }); }
  function ambience() {
    const s = ctx.createBufferSource(); s.buffer = noise; s.loop = true;
    const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 320;
    const wg = ctx.createGain(); wg.gain.value = 0.05; s.connect(lp); lp.connect(wg); wg.connect(out); s.start();
    const s2 = ctx.createBufferSource(); s2.buffer = noise; s2.loop = true;
    const bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = 1600; bp.Q.value = 0.5;
    fireG = ctx.createGain(); fireG.gain.value = 0; s2.connect(bp); bp.connect(fireG); fireG.connect(out); s2.start(0.7);
    [55, 82.4, 110.3].forEach((f, i) => { const o = ctx.createOscillator(); o.frequency.value = f; const g2 = ctx.createGain(); g2.gain.value = 0.03 / (i + 1); o.connect(g2); g2.connect(out); o.start(); });
  }
  function fire(level) {
    if (!ok() || !fireG) return;
    fireG.gain.value = level * 0.1;
    if (Math.random() < level * 0.35) nz(ctx.currentTime, 0.02, { f: rand(2000, 6000), type: 'highpass', g: level * rand(0.05, 0.25), a: 0.001 });
  }
  const vol = (v) => { if (out) out.gain.value = v; };
  return { init, shot, click, reload, groan, flesh, tick, hurt, heart, buy, deny, roundStart, roundEnd, boxTune, laugh, powerup, knife, explode, fire, vol, ok };
})();

// ---------------------------------------------------------------- armes
const W = {
  m1911:    { name: 'M1911',              snd: 'pistol',  auto: 0, rpm: 400,  dmg: 40,   head: 3,   mag: 8,   res: 80,  rel: 1.6, spr: 0.012, ads: 0.003, rec: 0.022, pen: 1 },
  thompson: { name: 'Thompson',           snd: 'smg',     auto: 1, rpm: 720,  dmg: 40,   head: 2.5, mag: 20,  res: 160, rel: 2.3, spr: 0.03,  ads: 0.012, rec: 0.011, pen: 1 },
  trench:   { name: 'Fusil à pompe M97',  snd: 'shotgun', auto: 0, rpm: 85,   dmg: 45,   head: 1.6, mag: 6,   res: 60,  rel: 2.8, spr: 0.075, ads: 0.055, rec: 0.07,  pen: 1, pel: 8 },
  kar98:    { name: 'Kar98k',             snd: 'rifle',   auto: 0, rpm: 55,   dmg: 330,  head: 3,   mag: 5,   res: 50,  rel: 2.5, spr: 0.04,  ads: 0,     rec: 0.06,  pen: 3, zoom: 1 },
  stg44:    { name: 'STG-44',             snd: 'ar',      auto: 1, rpm: 560,  dmg: 60,   head: 2.5, mag: 30,  res: 180, rel: 2.4, spr: 0.028, ads: 0.006, rec: 0.013, pen: 1 },
  bar:      { name: 'BAR',                snd: 'ar',      auto: 1, rpm: 480,  dmg: 80,   head: 2.4, mag: 20,  res: 180, rel: 2.6, spr: 0.03,  ads: 0.007, rec: 0.017, pen: 2 },
  mg42:     { name: 'MG42',               snd: 'mg',      auto: 1, rpm: 1150, dmg: 60,   head: 2,   mag: 125, res: 375, rel: 5,   spr: 0.045, ads: 0.02,  rec: 0.009, pen: 2 },
  dbl:      { name: 'Fusil double canon', snd: 'shotgun', auto: 0, rpm: 320,  dmg: 60,   head: 1.5, mag: 2,   res: 60,  rel: 2.2, spr: 0.09,  ads: 0.07,  rec: 0.09,  pen: 1, pel: 10 },
  ppsh:     { name: 'PPSh-41',            snd: 'smg',     auto: 1, rpm: 1000, dmg: 38,   head: 2.5, mag: 71,  res: 284, rel: 2.9, spr: 0.036, ads: 0.014, rec: 0.008, pen: 1 },
  fulg:     { name: 'Le Fulgurant',       snd: 'zap',     auto: 0, rpm: 190,  dmg: 1600, head: 1,   mag: 20,  res: 160, rel: 2.4, spr: 0.004, ads: 0.002, rec: 0.035, pen: 1, splash: 2.8, sdmg: 700, rare: 1 },
};
const BOX_POOL = ['thompson', 'trench', 'kar98', 'stg44', 'bar', 'mg42', 'dbl', 'ppsh', 'fulg'];

function B(p, w, h, d, m, x, y, z, rx = 0, ry = 0, rz = 0) { const o = new T.Mesh(new T.BoxGeometry(w, h, d), m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); p.add(o); return o; }
function C(p, r, len, m, x, y, z, ax = 'z', seg = 14, r2 = r) { const g = new T.CylinderGeometry(r2, r, len, seg); if (ax === 'z') g.rotateX(Math.PI / 2); else if (ax === 'x') g.rotateZ(Math.PI / 2); const o = new T.Mesh(g, m); o.position.set(x, y, z); p.add(o); return o; }
function arm(p, hx, hy, hz, side) {
  B(p, 0.052, 0.064, 0.085, MAT.glove, hx, hy, hz);
  const e = new T.Vector3(hx + side * 0.11, hy - 0.3, hz + 0.24);
  const len = Math.hypot(e.x - hx, e.y - hy, e.z - hz);
  const f = new T.Mesh(new T.BoxGeometry(0.068, 0.068, len), MAT.sleeve);
  f.position.set((hx + e.x) / 2, (hy + e.y) / 2, (hz + e.z) / 2);
  p.add(f); p.updateMatrixWorld(true); f.lookAt(p.localToWorld(e.clone()));
}
function buildGun(id, hands) {
  const g = new T.Group(), M = MAT;
  let mz = -0.5, my = 0.03, sy = 0.06, rh = [0, -0.05, 0.05], lh = [0, -0.02, -0.25];
  switch (id) {
    case 'm1911':
      B(g, 0.032, 0.036, 0.2, M.metal, 0, 0.035, -0.06); B(g, 0.03, 0.022, 0.15, M.metal2, 0, 0.008, -0.045);
      B(g, 0.031, 0.11, 0.052, M.wood, 0, -0.045, 0.028, 0.22); B(g, 0.006, 0.03, 0.04, M.metal2, 0, -0.005, -0.015);
      mz = -0.17; my = 0.035; sy = 0.058; rh = [0, -0.06, 0.04]; lh = [-0.04, -0.07, 0.02]; break;
    case 'thompson':
      B(g, 0.05, 0.06, 0.3, M.metal, 0, 0.02, -0.08); C(g, 0.012, 0.26, M.metal2, 0, 0.03, -0.36);
      for (let i = 0; i < 6; i++) C(g, 0.02, 0.01, M.metal2, 0, 0.03, -0.25 - i * 0.022);
      C(g, 0.075, 0.05, M.metal2, 0, -0.06, -0.12, 'x', 20); B(g, 0.035, 0.1, 0.05, M.wood, 0, -0.05, 0.04, 0.3);
      B(g, 0.035, 0.09, 0.04, M.wood, 0, -0.04, -0.27, -0.1); B(g, 0.04, 0.075, 0.3, M.wood, 0, -0.01, 0.2, 0.08);
      mz = -0.5; sy = 0.058; lh = [0, -0.08, -0.27]; break;
    case 'trench':
      B(g, 0.045, 0.06, 0.17, M.metal, 0, 0.02, 0); C(g, 0.016, 0.62, M.metal2, 0, 0.035, -0.38); C(g, 0.012, 0.5, M.metal2, 0, 0.008, -0.33);
      B(g, 0.044, 0.046, 0.17, M.wood, 0, 0.008, -0.33); B(g, 0.035, 0.1, 0.05, M.wood, 0, -0.045, 0.08, 0.35); B(g, 0.042, 0.08, 0.28, M.wood, 0, -0.02, 0.24, 0.12);
      mz = -0.69; my = 0.035; sy = 0.062; lh = [0, -0.03, -0.33]; break;
    case 'kar98':
      B(g, 0.045, 0.055, 0.78, M.wood, 0, 0, -0.2); B(g, 0.03, 0.03, 0.22, M.metal, 0, 0.04, -0.02); C(g, 0.01, 0.3, M.metal2, 0, 0.03, -0.72);
      B(g, 0.07, 0.012, 0.012, M.metal, 0.04, 0.045, 0.05); C(g, 0.012, 0.02, M.metal, 0.075, 0.045, 0.05, 'x');
      B(g, 0.045, 0.1, 0.24, M.wood, 0, -0.03, 0.3, 0.12); B(g, 0.035, 0.09, 0.05, M.wood, 0, -0.05, 0.08, 0.4);
      mz = -0.87; sy = 0.062; lh = [0, -0.04, -0.36]; break;
    case 'stg44':
      B(g, 0.05, 0.07, 0.32, M.metal, 0, 0.02, -0.05); B(g, 0.048, 0.05, 0.18, M.wood, 0, 0.015, -0.3); C(g, 0.01, 0.16, M.metal2, 0, 0.03, -0.46);
      B(g, 0.03, 0.2, 0.06, M.metal2, 0, -0.1, -0.12, -0.3); B(g, 0.035, 0.1, 0.05, M.metal2, 0, -0.05, 0.06, 0.3); B(g, 0.045, 0.08, 0.24, M.wood, 0, -0.01, 0.24, 0.1);
      mz = -0.55; sy = 0.068; lh = [0, -0.02, -0.3]; break;
    case 'bar':
      B(g, 0.05, 0.07, 0.46, M.metal, 0, 0.01, -0.12); B(g, 0.046, 0.05, 0.2, M.wood, 0, 0, -0.36); C(g, 0.013, 0.3, M.metal2, 0, 0.03, -0.55);
      B(g, 0.04, 0.11, 0.08, M.metal2, 0, -0.075, -0.08); B(g, 0.035, 0.1, 0.05, M.wood, 0, -0.05, 0.12, 0.3); B(g, 0.045, 0.09, 0.27, M.wood, 0, -0.01, 0.3, 0.08);
      mz = -0.71; sy = 0.065; lh = [0, -0.03, -0.36]; break;
    case 'mg42':
      B(g, 0.06, 0.08, 0.3, M.metal2, 0, 0.02, -0.02); C(g, 0.03, 0.42, M.metal, 0, 0.03, -0.38, 'z', 10);
      for (let i = 0; i < 5; i++) B(g, 0.064, 0.014, 0.03, M.metal2, 0, 0.03, -0.22 - i * 0.07);
      C(g, 0.013, 0.08, M.metal2, 0, 0.03, -0.63); B(g, 0.06, 0.07, 0.1, M.olive, -0.065, -0.06, -0.04);
      B(g, 0.035, 0.1, 0.05, M.metal2, 0, -0.05, 0.06, 0.3); B(g, 0.045, 0.075, 0.26, M.metal2, 0, 0, 0.26, 0.05);
      mz = -0.67; sy = 0.072; lh = [-0.05, -0.03, -0.2]; break;
    case 'dbl':
      C(g, 0.014, 0.55, M.metal, -0.014, 0.03, -0.34); C(g, 0.014, 0.55, M.metal, 0.014, 0.03, -0.34);
      B(g, 0.05, 0.04, 0.22, M.wood, 0, 0, -0.24); B(g, 0.05, 0.06, 0.14, M.metal, 0, 0.02, -0.02);
      B(g, 0.035, 0.1, 0.05, M.wood, 0, -0.05, 0.07, 0.35); B(g, 0.045, 0.085, 0.3, M.woodD, 0, -0.02, 0.24, 0.12);
      mz = -0.62; sy = 0.052; lh = [0, -0.025, -0.24]; break;
    case 'ppsh':
      C(g, 0.03, 0.3, M.metal2, 0, 0.03, -0.2); C(g, 0.012, 0.08, M.metal2, 0, 0.03, -0.4);
      C(g, 0.085, 0.055, M.metal, 0, -0.07, -0.1, 'x', 22); B(g, 0.045, 0.07, 0.5, M.wood, 0, -0.01, 0.16, 0.05);
      mz = -0.45; sy = 0.066; lh = [0, 0, -0.28]; break;
    case 'fulg': {
      B(g, 0.07, 0.09, 0.24, M.vio, 0, 0.01, -0.04); B(g, 0.04, 0.11, 0.05, M.metal2, 0, -0.07, 0.05, 0.3);
      C(g, 0.018, 0.3, M.glow, 0, 0.03, -0.3);
      for (const z of [-0.2, -0.28, -0.36]) { const t = new T.Mesh(new T.TorusGeometry(0.045, 0.01, 8, 24), M.glow); t.position.set(0, 0.03, z); g.add(t); }
      C(g, 0.055, 0.06, M.vio, 0, 0.03, -0.47, 'z', 16, 0.03); C(g, 0.022, 0.11, M.glass, 0, 0.08, -0.05);
      B(g, 0.012, 0.07, 0.12, M.vio, 0.045, 0.01, -0.08); B(g, 0.012, 0.07, 0.12, M.vio, -0.045, 0.01, -0.08);
      mz = -0.5; sy = 0.1; lh = [0, -0.04, -0.2]; break;
    }
  }
  if (id !== 'm1911') {
    B(g, 0.006, 0.028, 0.008, MAT.metal2, 0, sy - 0.014, mz + 0.05);
    for (const s of [-1, 1]) B(g, 0.006, 0.026, 0.012, MAT.metal2, s * 0.011, sy - 0.011, mz < -0.6 ? -0.1 : -0.04);
  } else { B(g, 0.005, 0.012, 0.006, MAT.metal2, 0, sy - 0.006, mz + 0.02); for (const s of [-1, 1]) B(g, 0.006, 0.012, 0.008, MAT.metal2, s * 0.008, sy - 0.006, 0.03); }
  if (hands) { arm(g, rh[0], rh[1], rh[2], 1); arm(g, lh[0], lh[1], lh[2], -1); }
  const muzzle = new T.Vector3(0, my, mz);
  const fl = new T.Mesh(new T.PlaneGeometry(0.24, 0.24), FLASHM); fl.position.copy(muzzle); fl.visible = false; g.add(fl);
  const fl2 = new T.Mesh(new T.PlaneGeometry(0.1, 0.3), FLASHM); fl2.position.copy(muzzle); fl2.position.z -= 0.08; fl2.rotation.x = Math.PI / 2; fl2.visible = false; g.add(fl2);
  return { g, muzzle, sy, fl, fl2 };
}

// arme en main
const VM = { root: new T.Group(), models: {}, cur: null, kick: 0, kickR: 0, flashT: 0 };
vmScene.add(VM.root);
function vmModel(id) {
  if (!VM.models[id]) { const m = buildGun(id, true); m.g.visible = false; VM.root.add(m.g); VM.models[id] = m; }
  return VM.models[id];
}
const knifeG = new T.Group();
{
  B(knifeG, 0.012, 0.035, 0.22, MAT.blade, 0, 0, -0.13); B(knifeG, 0.026, 0.035, 0.11, MAT.woodD, 0, 0, 0.03); B(knifeG, 0.05, 0.01, 0.02, MAT.metal, 0, 0, -0.02);
  arm(knifeG, 0, -0.01, 0.05, 1); knifeG.visible = false; vmScene.add(knifeG);
}

// ---------------------------------------------------------------- état
const TGT = { x: 0, z: 0 };
const P = {};
const G = { zombies: [], drops: [] };
let mode = 'title', lastDev = 'kb', timeScale = 1;

function resetPlayer() {
  Object.assign(P, { x: 0, z: 3, y: 0, vy: 0, vx: 0, vz: 0, yaw: 0, pitch: 0, hp: 100, hurtT: -99, points: 500, guns: [{ id: 'm1911', mag: 8, res: 80 }], cur: 0,
    ads: 0, sprint: false, fireCd: 0, reload: 0, relDur: 0, swap: 0, swapTo: -1, knife: 0, knifeHit: false, bob: 0, shake: 0, recoilP: 0, heartT: 0, onGround: true, deadT: 0 });
}
resetPlayer();

// ---------------------------------------------------------------- zombies
const ZG = { torso: new T.BoxGeometry(0.46, 0.6, 0.27), head: new T.BoxGeometry(0.27, 0.3, 0.27), arm: new T.BoxGeometry(0.12, 0.68, 0.12), leg: new T.BoxGeometry(0.17, 0.86, 0.19) };
ZG.torso.translate(0, 0.3, 0); ZG.head.translate(0, 0.15, 0); ZG.arm.translate(0, -0.32, 0); ZG.leg.translate(0, -0.43, 0);
const SKIN = [0xb9c7a4, 0xc8c2a8, 0xa9b896, 0xd0c4b4, 0x9faa90];
const SHIRT = [0x3a4250, 0x6a2a22, 0x34452e, 0x77705f, 0x26292f, 0x4c3c60, 0x8a8a80, 0x1f3550];
const PANTS = [0x2a2d35, 0x433b2f, 0x23304a, 0x3a3a36, 0x4a4030];
const ZM = {};
const zmat = (k, make) => ZM[k] || (ZM[k] = make());
const zHP = (r) => (r < 10 ? 150 + 100 * (r - 1) : Math.round(950 * Math.pow(1.1, r - 9)));
const zCount = (r) => (r <= 4 ? [0, 6, 8, 13, 18][r] : Math.min(150, Math.round(24 * (1 + (r - 5) * 0.25))));
function zKind(r) { const pRun = clamp((r - 3) * 0.15, 0, 0.8), pJog = clamp((r - 1) * 0.22, 0, 0.7) * (1 - pRun), u = Math.random(); return u < pRun ? 'run' : u < pRun + pJog ? 'jog' : 'walk'; }
const _h = new T.Vector3(), _n = { x: 0, z: 0 };

class Zombie {
  constructor(x, z, kind, round) {
    Object.assign(this, { x, z, vx: 0, vz: 0, yaw: Math.atan2(TGT.x - x, TGT.z - z), kind, state: 'rise', t: 0, phase: Math.random() * 6, atk: 0, atkHit: false, flinch: 0, groanT: rand(0.5, 4), dead: false, gone: false });
    this.speed = kind === 'run' ? rand(3.4, 4.1) : kind === 'jog' ? rand(2.2, 2.7) : rand(1.05, 1.5);
    this.hp = zHP(round);
    const sk = pick(SKIN), sh = pick(SHIRT), pa = pick(PANTS);
    const mSkin = zmat('s' + sk, () => new T.MeshStandardMaterial({ color: sk, map: TX.skin, roughness: 0.85 }));
    const mShirt = zmat('c' + sh, () => new T.MeshStandardMaterial({ color: sh, map: TX.cloth, roughness: 0.95 }));
    const mPants = zmat('p' + pa, () => new T.MeshStandardMaterial({ color: pa, map: TX.cloth, roughness: 0.95 }));
    const mFace = zmat('f' + sk, () => new T.MeshStandardMaterial({ color: sk, map: TX.face, emissiveMap: TX.faceE, emissive: 0xffffff, emissiveIntensity: 2.4, roughness: 0.8 }));
    const mHair = zmat('h', () => new T.MeshStandardMaterial({ color: 0x1d1a17, roughness: 1 }));
    const Mk = (g, m) => { const o = new T.Mesh(g, m); o.castShadow = true; return o; };
    const root = this.root = new T.Group(); root.rotation.order = 'YXZ';
    this.hips = new T.Group(); this.hips.position.y = 0.88; root.add(this.hips);
    this.legL = Mk(ZG.leg, mPants); this.legL.position.x = -0.11; this.legR = Mk(ZG.leg, mPants); this.legR.position.x = 0.11; this.hips.add(this.legL, this.legR);
    this.torso = new T.Group(); this.hips.add(this.torso); this.torso.add(Mk(ZG.torso, mShirt));
    const armM = Math.random() < 0.5 ? mSkin : mShirt;
    this.armL = Mk(ZG.arm, armM); this.armL.position.set(-0.3, 0.55, 0); this.armR = Mk(ZG.arm, armM); this.armR.position.set(0.3, 0.55, 0); this.torso.add(this.armL, this.armR);
    this.neck = new T.Group(); this.neck.position.y = 0.6; this.torso.add(this.neck);
    this.head = Mk(ZG.head, [mSkin, mSkin, mHair, mSkin, mFace, mSkin]); this.neck.add(this.head);
    if (Math.random() < 0.15) (Math.random() < 0.5 ? this.armL : this.armR).visible = false;
    this.tilt = rand(-0.35, 0.35); this.lean = kind === 'run' ? 0.38 : rand(0.05, 0.22);
    root.position.set(x, -1.8, z); root.rotation.y = this.yaw; scene.add(root);
    for (let i = 0; i < 18; i++) GORE.emit(x + rand(-0.4, 0.4), 0.1, z + rand(-0.4, 0.4), rand(-1, 1), rand(1.5, 4), rand(-1, 1), rand(0.6, 1.1), 0.12, 0.08, [0.25, 0.2, 0.15], [0.2, 0.17, 0.13], 1, 9, 0.5);
    for (let i = 0; i < 4; i++) SMOKE.emit(x + rand(-0.3, 0.3), 0.3, z + rand(-0.3, 0.3), rand(-0.3, 0.3), rand(0.3, 0.8), rand(-0.3, 0.3), rand(1.2, 2), 0.6, 1.6, [0.22, 0.19, 0.15], [0.12, 0.1, 0.09], 0.5, 0, 0.5);
  }
  headPos(out) { out.set(0, 0.15, 0); return this.head.localToWorld(out); }
  update(dt) {
    this.t += dt;
    if (this.state === 'dead') {
      const k = ease(this.t / 0.55);
      this.root.rotation.x = -1.5 * k;
      this.hips.position.y = lerp(0.88, 0.72, k);
      if (this.t > 3.5) this.root.position.y -= dt * 0.45;
      if (this.t > 5) { scene.remove(this.root); this.gone = true; }
      return;
    }
    const dx = TGT.x - this.x, dz = TGT.z - this.z, d = Math.hypot(dx, dz);
    if (this.state === 'rise') {
      this.root.position.y = -1.8 * (1 - ease(this.t / 1.3));
      this.yaw = Math.atan2(dx, dz); this.root.rotation.y = this.yaw;
      this.armL.rotation.x = -2.6 + this.t; this.armR.rotation.x = -2.4 + this.t;
      if (Math.random() < 0.3) GORE.emit(this.x + rand(-0.4, 0.4), 0.1, this.z + rand(-0.4, 0.4), rand(-0.6, 0.6), rand(1, 2.5), rand(-0.6, 0.6), 0.6, 0.1, 0.06, [0.25, 0.2, 0.15], [0.2, 0.17, 0.13], 1, 9, 0.5);
      if (this.t >= 1.3) { this.state = 'chase'; this.root.position.y = 0; }
      this.root.position.x = this.x; this.root.position.z = this.z;
      this.root.updateMatrixWorld(true);
      return;
    }
    // déplacement
    let tx = TGT.x, tz = TGT.z;
    if (d > 3 && nextStep(this.x, this.z, _n)) { tx = _n.x; tz = _n.z; }
    let ux = tx - this.x, uz = tz - this.z; const ul = Math.hypot(ux, uz) || 1; ux /= ul; uz /= ul;
    let sp = this.speed * (this.flinch > 0 ? 0.35 : 1);
    if (this.state === 'attack') sp *= 0.25;
    if (mode !== 'play' && mode !== 'dead' && d < 2.5) sp = 0;
    this.vx = damp(this.vx, ux * sp, 6, dt); this.vz = damp(this.vz, uz * sp, 6, dt);
    this.x += this.vx * dt; this.z += this.vz * dt;
    collide(this, 0.32);
    if (mode === 'play' && d < 0.72) { this.x = TGT.x - dx / d * 0.72; this.z = TGT.z - dz / d * 0.72; }
    const wantYaw = d < 3 ? Math.atan2(dx, dz) : Math.atan2(this.vx, this.vz);
    this.yaw += angDiff(this.yaw, wantYaw) * Math.min(1, dt * 8);
    this.flinch -= dt;
    // attaque
    if (mode === 'play') {
      if (this.state === 'chase' && d < 1.25) { this.state = 'attack'; this.atk = 0; this.atkHit = false; }
      if (this.state === 'attack') {
        this.atk += dt;
        if (!this.atkHit && this.atk > 0.42) { this.atkHit = true; if (d < 1.55) hurtPlayer(this); }
        if (this.atk > 0.95) this.state = 'chase';
      }
    } else if (this.state === 'attack') this.state = 'chase';
    // grognements
    this.groanT -= dt;
    if (this.groanT <= 0) { this.groanT = rand(2.5, 6.5); const a = Math.atan2(this.x - P.x, this.z - P.z) - Math.atan2(-Math.sin(P.yaw), -Math.cos(P.yaw)); SND.groan(d, Math.sin(-a) * 0.8, this.kind === 'run'); }
    // animation
    const v = Math.hypot(this.vx, this.vz), amp = clamp(v / Math.max(this.speed, 0.1), 0, 1);
    this.phase += dt * v * (this.kind === 'run' ? 2.4 : 3.4);
    const s = Math.sin(this.phase), c = Math.cos(this.phase);
    this.legL.rotation.x = s * (this.kind === 'run' ? 0.85 : 0.55) * amp; this.legR.rotation.x = -this.legL.rotation.x;
    this.hips.position.y = 0.88 + Math.abs(c) * 0.06 * amp;
    this.torso.rotation.x = this.lean + (this.flinch > 0 ? -0.35 : 0);
    this.torso.rotation.z = s * 0.07;
    if (this.state === 'attack') {
      const k = this.atk / 0.95, sw = k < 0.4 ? -1.5 - k * 2.2 : -2.4 + (k - 0.4) * 3.2;
      this.armL.rotation.x = sw; this.armR.rotation.x = sw - 0.15;
    } else if (this.kind === 'run') {
      this.armL.rotation.x = -0.4 - s * 0.9 * amp; this.armR.rotation.x = -0.4 + s * 0.9 * amp;
    } else {
      this.armL.rotation.x = -1.42 + s * 0.12; this.armR.rotation.x = -1.52 - s * 0.12;
    }
    this.armL.rotation.z = -0.08; this.armR.rotation.z = 0.08;
    this.neck.rotation.z = this.tilt + s * 0.05; this.neck.rotation.x = -this.lean * 0.7;
    this.root.position.set(this.x, 0, this.z); this.root.rotation.y = this.yaw;
    this.root.updateMatrixWorld(true);
  }
  die(head) {
    this.state = 'dead'; this.dead = true; this.t = 0;
    if (head) {
      const p = this.headPos(_h); this.head.visible = false;
      for (let i = 0; i < 40; i++) GORE.emit(p.x, p.y, p.z, rand(-2.5, 2.5), rand(0, 4), rand(-2.5, 2.5), rand(0.5, 1), rand(0.05, 0.13), 0.04, [0.45, 0.02, 0.02], [0.25, 0.01, 0.01], 1, 9.8, 0.4);
    }
    decal(this.x + rand(-0.4, 0.4), this.z + rand(-0.4, 0.4), rand(1.2, 2.2));
  }
}
function zHit(z, o, d) {
  let tb = Infinity;
  const px = o.x - z.x, pz = o.z - z.z, a = d.x * d.x + d.z * d.z, r = 0.3;
  if (a > 1e-9) {
    const b = 2 * (px * d.x + pz * d.z), c = px * px + pz * pz - r * r, disc = b * b - 4 * a * c;
    if (disc >= 0) { const s = Math.sqrt(disc); for (const t of [(-b - s) / (2 * a), (-b + s) / (2 * a)]) { if (t > 0) { const y = o.y + d.y * t - z.root.position.y; if (y > 0 && y < 1.42) { tb = t; break; } } } }
  }
  let th = Infinity;
  if (z.head.visible) {
    const h = z.headPos(_h), hx = o.x - h.x, hy = o.y - h.y, hz = o.z - h.z;
    const b = hx * d.x + hy * d.y + hz * d.z, c = hx * hx + hy * hy + hz * hz - 0.2 * 0.2, disc = b * b - c;
    if (disc >= 0) { const t = -b - Math.sqrt(disc); if (t > 0) th = t; }
  }
  if (th === Infinity && tb === Infinity) return null;
  return th <= tb ? { t: th, head: true } : { t: tb, head: false };
}
const SPAWNS = [[-4, -42], [4, -42], [-4, 42], [4, 42], [-42, -4], [-42, 4], [42, -4], [42, 4], [27, -28], [13, -28], [-8.5, -30], [8.5, 37], [-30, 8.5], [30, 8.6], [-8.5, 33], [36, -8.5]];
function spawnZombie(round) {
  const ok = SPAWNS.filter(([x, z]) => { const d = Math.hypot(x - TGT.x, z - TGT.z); return d > 12 && d < 48; });
  let [x, z] = pick(ok.length ? ok : SPAWNS);
  const xx = x + rand(-1.2, 1.2), zz = z + rand(-1.2, 1.2);
  if (!blocked(xx, zz, 0.4)) { x = xx; z = zz; }
  G.zombies.push(new Zombie(x, z, zKind(round), round));
}

// ---------------------------------------------------------------- HUD
const H = {}; ['hud', 'round', 'pts', 'pops', 'wname', 'mag', 'res', 'prompt', 'msg', 'pups', 'cross', 'hit', 'dmg', 'flash', 'fps', 'hpbar', 'tip', 'title', 'pause', 'over', 'fade', 'load'].forEach((k) => (H[k] = $(k)));
const hc = {};
function setText(el, k, v) { if (hc[k] !== v) { hc[k] = v; el.textContent = v; } }
function setHTML(el, k, v) { if (hc[k] !== v) { hc[k] = v; el.innerHTML = v; } }
function popup(txt, col) { const s = document.createElement('div'); s.className = 'pop big'; s.textContent = txt; s.style.color = col; s.style.right = rand(0, 50) + 'px'; H.pops.appendChild(s); setTimeout(() => s.remove(), 950); }
function addPts(n, show = true) { const v = n > 0 ? n * (G.x2 > 0 ? 2 : 1) : n; P.points += v; if (show) popup((v > 0 ? '+' : '') + v, v > 0 ? '#ffd84a' : '#ff5040'); }
function message(t, col = '#e8e0c0') { H.msg.textContent = t; H.msg.style.color = col; H.msg.classList.remove('show'); void H.msg.offsetWidth; H.msg.classList.add('show'); }
let hitT = 0;
function hitmarker(kill) { hitT = 0.14; H.hit.classList.toggle('kill', kill); SND.tick(kill); }
const KEYS = { pad: { use: '<span class="k X">X</span>', fire: 'RT' }, kb: { use: '<span class="k kb">E</span>', fire: 'Clic' } };
function setRoundText(r) { H.round.innerHTML = r > 0 ? r + '<small>MANCHE</small>' : ''; }

// ---------------------------------------------------------------- entrées : clavier, souris, manette
const keys = {}; let mdx = 0, mdy = 0, mouseL = false, mouseR = false, wheel = 0, locked = false;
const kbEdge = {};
addEventListener('keydown', (e) => {
  if (!keys[e.code]) kbEdge[e.code] = true;
  keys[e.code] = true; lastDev = 'kb';
  if (['Space', 'ArrowUp', 'ArrowDown', 'Tab'].includes(e.code)) e.preventDefault();
});
addEventListener('keyup', (e) => { keys[e.code] = false; });
addEventListener('blur', () => { for (const k in keys) keys[k] = false; mouseL = mouseR = false; });
addEventListener('mousemove', (e) => { if (locked) { mdx += e.movementX; mdy += e.movementY; lastDev = 'kb'; } });
canvas.addEventListener('mousedown', (e) => {
  lastDev = 'kb';
  if (mode === 'play' && !locked) { lockPointer(); return; }
  if (e.button === 0) { mouseL = true; kbEdge.Mouse0 = true; } if (e.button === 2) mouseR = true;
});
addEventListener('mouseup', (e) => { if (e.button === 0) mouseL = false; if (e.button === 2) mouseR = false; });
addEventListener('contextmenu', (e) => e.preventDefault());
addEventListener('wheel', (e) => { if (mode === 'play') wheel += Math.sign(e.deltaY); }, { passive: true });
function lockPointer() { try { const p = canvas.requestPointerLock(); if (p && p.catch) p.catch(() => {}); } catch (e) {} }
document.addEventListener('pointerlockchange', () => {
  locked = document.pointerLockElement === canvas;
  if (!locked && mode === 'play' && lastDev === 'kb') pauseGame();
});
let pad = null; const padPrev = [];
addEventListener('gamepadconnected', (e) => { message('MANETTE CONNECTÉE', '#8cff5c'); lastDev = 'pad'; if (DEBUG) console.log('pad', e.gamepad.id); });
const dz = (v, d = 0.14) => (Math.abs(v) < d ? 0 : Math.sign(v) * (Math.abs(v) - d) / (1 - d));
const I = {};
function pollInput() {
  pad = null;
  const pads = navigator.getGamepads ? navigator.getGamepads() : [];
  for (const g of pads) if (g && g.connected !== false && g.buttons && g.buttons.length >= 12) { pad = g; break; }
  const b = (i) => !!(pad && pad.buttons[i] && (pad.buttons[i].pressed || pad.buttons[i].value > 0.5));
  const bv = (i) => (pad && pad.buttons[i] ? pad.buttons[i].value : 0);
  const be = (i) => { const now = b(i), was = padPrev[i]; return now && !was; };
  const k = (c) => !!keys[c], ke = (c) => { const v = !!kbEdge[c]; return v; };
  let mx = (k('KeyD') || k('ArrowRight') ? 1 : 0) - (k('KeyA') || k('ArrowLeft') ? 1 : 0);
  let mz = (k('KeyW') || k('ArrowUp') ? 1 : 0) - (k('KeyS') || k('ArrowDown') ? 1 : 0);
  let lx = 0, ly = 0;
  if (pad) {
    const ax = pad.axes;
    const sx = dz(ax[0] || 0), sy = dz(ax[1] || 0);
    if (sx || sy) { mx = sx; mz = -sy; }
    const rx = dz(ax[2] || 0, 0.12), ry = dz(ax[3] || 0, 0.12);
    lx = Math.sign(rx) * rx * rx; ly = Math.sign(ry) * ry * ry;
    if (sx || sy || rx || ry || pad.buttons.some((x) => x.pressed)) lastDev = 'pad';
  }
  const ml = Math.hypot(mx, mz); if (ml > 1) { mx /= ml; mz /= ml; }
  Object.assign(I, {
    mx, mz, padLx: lx, padLy: ly, mouseX: mdx, mouseY: mdy,
    fire: mouseL || bv(7) > 0.3, fireP: ke('Mouse0') || (bv(7) > 0.3 && !padPrev.rt),
    ads: mouseR || bv(6) > 0.3,
    jumpP: ke('Space') || be(0), aP: be(0) || ke('Enter') || ke('Space'),
    xP: be(2), useP: ke('KeyE') || ke('KeyF'), reloadP: ke('KeyR'),
    swapP: be(3) || ke('Digit1') || ke('Digit2') || wheel !== 0, swapTo: ke('Digit1') ? 0 : ke('Digit2') ? 1 : -1,
    knifeP: be(1) || be(5) || be(11) || ke('KeyV'),
    sprintP: be(10), sprintK: k('ShiftLeft') || k('ShiftRight'),
    pauseP: be(9) || be(8) || ke('KeyP') || ke('Escape'),
    yP: be(3), bP: be(1), left: be(14), right: be(15),
  });
  mdx = mdy = 0; wheel = 0;
  if (pad) { for (let i = 0; i < pad.buttons.length; i++) padPrev[i] = b(i); padPrev.rt = bv(7) > 0.3; }
  for (const c in kbEdge) delete kbEdge[c];
}
function rumble(strong, weak, ms) {
  const a = pad && pad.vibrationActuator;
  if (a && a.playEffect) { try { a.playEffect('dual-rumble', { duration: ms, strongMagnitude: strong, weakMagnitude: weak }).catch(() => {}); } catch (e) {} }
}

// ---------------------------------------------------------------- joueur
const gun = () => P.guns[P.cur];
const fwd = new T.Vector3(), right = new T.Vector3(), up = new T.Vector3();
function hurtPlayer(z) {
  if (!P.alive || mode !== 'play') return;
  P.hp -= 40; P.hurtT = G.time; P.shake = 0.35;
  SND.hurt(); rumble(1, 0.6, 260);
  const p = camera.position; for (let i = 0; i < 10; i++) GORE.emit(p.x + fwd.x * 0.6, p.y - 0.2, p.z + fwd.z * 0.6, rand(-1.5, 1.5), rand(-1, 1.5), rand(-1.5, 1.5), 0.6, 0.06, 0.03, [0.45, 0.02, 0.02], [0.3, 0.01, 0.01], 1, 9, 0.4);
  if (P.hp <= 0) { P.hp = 0; die(); }
}
function updatePlayer(dt) {
  // regard
  const adsK = 1 - P.ads * 0.5;
  let assist = 1;
  if (lastDev === 'pad' && aimTarget(0.075)) assist = 0.55;
  const inv = settings.invert ? -1 : 1;
  P.yaw -= I.padLx * 3.2 * settings.sensPad * adsK * assist * dt;
  P.pitch -= I.padLy * 2.4 * settings.sensPad * adsK * assist * dt * inv;
  P.yaw -= I.mouseX * 0.0022 * settings.sensMouse * adsK;
  P.pitch -= I.mouseY * 0.0022 * settings.sensMouse * adsK * inv;
  P.pitch = clamp(P.pitch, -1.45, 1.45);
  fwd.set(-Math.sin(P.yaw), 0, -Math.cos(P.yaw)); right.set(Math.cos(P.yaw), 0, -Math.sin(P.yaw));
  // sprint
  if (I.sprintP && I.mz > 0.3) P.sprint = !P.sprint;
  const sprintOn = (P.sprint || I.sprintK) && I.mz > 0.3 && P.ads < 0.2 && !I.fire;
  if (I.mz <= 0.3) P.sprint = false;
  P.sprinting = sprintOn;
  // déplacement
  const spd = sprintOn ? 6.5 : 4.3 * (1 - P.ads * 0.42);
  const tx = (right.x * I.mx + fwd.x * I.mz) * spd, tz = (right.z * I.mx + fwd.z * I.mz) * spd;
  const acc = P.onGround ? 14 : 3;
  P.vx = damp(P.vx, tx, acc, dt); P.vz = damp(P.vz, tz, acc, dt);
  P.x += P.vx * dt; P.z += P.vz * dt;
  for (const z of G.zombies) { if (z.dead || z.state === 'rise') continue; const dx = P.x - z.x, dz2 = P.z - z.z, d = Math.hypot(dx, dz2); if (d < 0.62 && d > 1e-4) { P.x = z.x + dx / d * 0.62; P.z = z.z + dz2 / d * 0.62; } }
  collide(P, 0.36);
  // saut
  if (I.jumpP && P.onGround) { P.vy = 5.6; P.onGround = false; }
  P.vy -= 17 * dt; P.y += P.vy * dt; if (P.y <= 0) { if (!P.onGround && P.vy < -4) P.shake = Math.max(P.shake, 0.08); P.y = 0; P.vy = 0; P.onGround = true; }
  const hv = Math.hypot(P.vx, P.vz);
  P.bob += dt * hv * (sprintOn ? 1.55 : 1.9);
  // santé
  if (G.time - P.hurtT > 2.6) P.hp = Math.min(100, P.hp + 32 * dt);
  if (P.hp < 50) { P.heartT -= dt; if (P.heartT <= 0) { P.heartT = 0.9; SND.heart(); } }
  // viser
  P.ads = damp(P.ads, I.ads && !sprintOn && P.reload <= 0 && P.swap <= 0 && P.knife <= 0 ? 1 : 0, 14, dt);
  if (I.ads && !P.adsWas && lastDev === 'pad') { const t = aimTarget(0.12); if (t) { P.yaw += angDiff(P.yaw, t.yaw) * 0.55; P.pitch += (t.pitch - P.pitch) * 0.55; } }
  P.adsWas = I.ads;
  // armes
  const g = gun(), w = W[g.id];
  P.fireCd -= dt;
  if (P.swap > 0) {
    P.swap -= dt;
    if (P.swapTo >= 0 && P.swap < 0.25) { P.cur = P.swapTo; P.swapTo = -1; }
  }
  if (P.reload > 0) {
    P.reload -= dt;
    if (P.reload <= 0) { const n = Math.min(w.mag - g.mag, g.res); g.mag += n; g.res -= n; }
  }
  if (P.knife > 0) {
    P.knife -= dt;
    if (!P.knifeHit && P.knife < 0.3) { P.knifeHit = true; knifeStrike(); }
  }
  // interaction / rechargement
  const it = nearInteract();
  if (I.useP || I.xP) {
    if (it && (I.useP || I.xP)) it.use();
    else if (I.xP) startReload();
  }
  if (I.reloadP) startReload();
  if (I.swapP && P.guns.length > 1 && P.swap <= 0 && P.knife <= 0) {
    const to = I.swapTo >= 0 ? I.swapTo : (P.cur + 1) % P.guns.length;
    if (to !== P.cur && to < P.guns.length) { P.swap = 0.5; P.swapTo = to; P.reload = 0; }
  }
  if (I.knifeP && P.knife <= 0 && P.swap <= 0) { P.knife = 0.5; P.knifeHit = false; P.reload = 0; SND.knife(); }
  const busy = P.swap > 0 || P.reload > 0 || P.knife > 0;
  if (!busy && P.fireCd <= 0 && (w.auto ? I.fire : I.fireP)) fire();
  else if (!busy && I.fireP && g.mag <= 0) fire();
  // prompt
  if (it) setHTML(H.prompt, 'prompt', it.text()); else setHTML(H.prompt, 'prompt', '');
}
function startReload() {
  const g = gun(), w = W[g.id];
  if (P.reload > 0 || P.swap > 0 || g.mag >= w.mag || g.res <= 0) return;
  P.reload = P.relDur = w.rel; P.sprint = false; SND.reload(w.rel);
}
function aimTarget(maxAng) {
  const o = camera.position; let best = null, ba = maxAng;
  const cp = Math.cos(P.pitch);
  const dx0 = -Math.sin(P.yaw) * cp, dy0 = Math.sin(P.pitch), dz0 = -Math.cos(P.yaw) * cp;
  for (const z of G.zombies) {
    if (z.dead || z.state === 'rise') continue;
    const tx = z.x, ty = 1.15, tz = z.z, vx = tx - o.x, vy = ty - o.y, vz = tz - o.z, d = Math.hypot(vx, vy, vz);
    if (d > 40) continue;
    const a = Math.acos(clamp((vx * dx0 + vy * dy0 + vz * dz0) / d, -1, 1));
    if (a < ba) {
      const dir = { x: vx / d, y: vy / d, z: vz / d };
      if (wallT(o, dir, d) < d - 0.4) continue;
      ba = a; best = { z, yaw: Math.atan2(-vx, -vz), pitch: Math.asin(vy / d) };
    }
  }
  return best;
}
const _o = new T.Vector3(), _d = new T.Vector3(), _e = new T.Vector3(), _m = new T.Vector3();
function fire() {
  const g = gun(), w = W[g.id];
  if (g.mag <= 0) { if (g.res > 0) startReload(); else { SND.click(); P.fireCd = 0.25; } return; }
  g.mag--; P.fireCd = 60 / w.rpm; P.sprint = false;
  const moving = Math.hypot(P.vx, P.vz) > 1;
  const spread = lerp(w.spr, w.ads, P.ads) * (moving ? 1.35 : 1) * (P.onGround ? 1 : 2) + P.recoilP * 0.4;
  _o.copy(camera.position);
  const cp = Math.cos(P.pitch);
  const base = new T.Vector3(-Math.sin(P.yaw) * cp, Math.sin(P.pitch), -Math.cos(P.yaw) * cp);
  const rgt = new T.Vector3(Math.cos(P.yaw), 0, -Math.sin(P.yaw));
  const upv = new T.Vector3().crossVectors(rgt, base);
  const acc = new Map();
  // bout du canon dans le monde (pour les traçantes)
  _m.copy(_o).addScaledVector(base, 0.7).addScaledVector(rgt, 0.16 * (1 - P.ads)).addScaledVector(upv, -0.12 + 0.07 * P.ads);
  const pel = w.pel || 1;
  for (let i = 0; i < pel; i++) {
    const a = Math.random() * 6.283, r = Math.sqrt(Math.random()) * spread;
    _d.copy(base).addScaledVector(rgt, Math.cos(a) * r).addScaledVector(upv, Math.sin(a) * r).normalize();
    const res = shootRay(_o, _d, w, acc);
    _e.copy(_o).addScaledVector(_d, res.end);
    if (w.splash) {
      fulgurantFX(_m, _e);
      splash(_e, w);
    } else {
      if (Math.random() < (pel > 1 ? 0.25 : 0.6)) LINES.add(_m, _e, [1, 0.8, 0.45], 0.06);
      if (!res.zombie && res.end < 150) impact(_e, _d);
    }
  }
  for (const [z, e] of acc) damageZombie(z, e.dmg, e.head, 'gun', e.pt);
  // recul, flash, son, vibration
  const rk = w.rec * (1 - P.ads * 0.45);
  P.pitch += rk; P.yaw += rand(-1, 1) * rk * 0.35; P.recoilP = Math.min(0.05, P.recoilP + rk * 0.5);
  VM.kick = Math.min(1, VM.kick + (w.pel ? 1 : w.auto ? 0.4 : 0.75)); VM.kickR = rand(-1, 1);
  VM.flashT = 0.05; muzzleLight.position.copy(_m); muzzleLight.intensity = w.splash ? 25 : 40; if (w.splash) muzzleLight.color.setHex(0x5cf2ff); else muzzleLight.color.setHex(0xffb060);
  vmMuzzle.intensity = 6;
  SND.shot(w.snd);
  rumble(w.pel || w.zoom ? 0.6 : 0.25, w.auto ? 0.4 : 0.5, w.auto ? 60 : 110);
  if (g.mag === 0 && g.res > 0) setTimeout(() => { if (mode === 'play') startReload(); }, 250);
}
function shootRay(o, d, w, acc) {
  const maxT = wallT(o, d, 150);
  const hits = [];
  for (const z of G.zombies) { if (z.dead) continue; const h = zHit(z, o, d); if (h && h.t < maxT) hits.push({ z, t: h.t, head: h.head }); }
  hits.sort((a, b) => a.t - b.t);
  let end = maxT, pen = w.pen, hitAny = false;
  for (const h of hits) {
    if (pen <= 0) break;
    let e = acc.get(h.z); if (!e) { e = { dmg: 0, head: false, pt: new T.Vector3() }; acc.set(h.z, e); }
    let dm = w.dmg * (h.head ? w.head : 1) * (pen < w.pen ? 0.7 : 1);
    if (w.pel) dm *= clamp(1 - (h.t - 7) / 22, 0.15, 1);
    e.dmg += dm; e.head = e.head || h.head; e.pt.copy(o).addScaledVector(d, h.t);
    pen--; hitAny = true; if (pen <= 0) end = h.t;
  }
  return { end, zombie: hitAny && end < maxT };
}
function damageZombie(z, dmg, head, how, pt) {
  if (z.dead) return;
  if (G.insta > 0) dmg = 1e9;
  z.hp -= dmg;
  const n = head ? 16 : 8;
  for (let i = 0; i < n; i++) GORE.emit(pt.x, pt.y, pt.z, rand(-1.6, 1.6), rand(-0.5, 2.5), rand(-1.6, 1.6), rand(0.35, 0.8), rand(0.05, 0.12), 0.03, [0.5, 0.02, 0.02], [0.28, 0.01, 0.01], 1, 9.8, 0.6);
  SND.flesh(head);
  if (z.hp <= 0) {
    z.die(head);
    G.kills++; if (head) G.heads++;
    addPts(how === 'knife' ? 130 : head ? 100 : 60);
    hitmarker(true); rumble(0.3, 0.3, 80);
    maybeDrop(z.x, z.z);
  } else {
    addPts(10); z.flinch = 0.16; hitmarker(false);
  }
}
function impact(p, d) {
  for (let i = 0; i < 6; i++) FIRE.emit(p.x, p.y, p.z, -d.x * rand(1, 4) + rand(-1.5, 1.5), rand(0.5, 3), -d.z * rand(1, 4) + rand(-1.5, 1.5), rand(0.12, 0.3), 0.05, 0.02, [1, 0.8, 0.4], [1, 0.4, 0.1], 1, 9, 0);
  SMOKE.emit(p.x, p.y, p.z, -d.x * 0.6, 0.4, -d.z * 0.6, 0.9, 0.15, 0.7, [0.35, 0.33, 0.3], [0.25, 0.24, 0.22], 0.55, 0, 1);
}
function fulgurantFX(a, b) {
  const n = 9; let prev = a.clone();
  for (let i = 1; i <= n; i++) {
    const p = a.clone().lerp(b, i / n); if (i < n) p.add(new T.Vector3(rand(-0.25, 0.25), rand(-0.25, 0.25), rand(-0.25, 0.25)));
    LINES.add(prev, p, [0.4, 0.95, 1], 0.14); LINES.add(prev, p, [0.8, 0.5, 1], 0.09); prev = p;
  }
  for (let i = 0; i < 30; i++) FIRE.emit(b.x, b.y, b.z, rand(-4, 4), rand(-1, 4), rand(-4, 4), rand(0.25, 0.6), rand(0.1, 0.3), 0.02, [0.5, 1, 1], [0.6, 0.2, 1], 1, 4, 1);
  FIRE.emit(b.x, b.y, b.z, 0, 0, 0, 0.25, 3.5, 1, [0.4, 0.9, 1], [0.6, 0.3, 1], 1, 0, 0);
}
function splash(p, w) {
  for (const z of G.zombies) {
    if (z.dead) continue;
    const d = Math.hypot(z.x - p.x, z.z - p.z, (0.9 - p.y) * 0.5);
    if (d < w.splash) damageZombie(z, w.sdmg * (1 - d / w.splash * 0.5), false, 'gun', new T.Vector3(z.x, 1.1, z.z));
  }
}
function knifeStrike() {
  let best = null, bd = 2.6;
  for (const z of G.zombies) {
    if (z.dead || z.state === 'rise') continue;
    const dx = z.x - P.x, dz2 = z.z - P.z, d = Math.hypot(dx, dz2);
    if (d < bd && (dx * fwd.x + dz2 * fwd.z) / d > 0.55) { bd = d; best = z; }
  }
  if (!best) return;
  if (bd > 1.4) { const k = (bd - 1.1) / bd; P.x += (best.x - P.x) * k; P.z += (best.z - P.z) * k; collide(P, 0.36); }
  rumble(0.7, 0.3, 120);
  damageZombie(best, 150, false, 'knife', new T.Vector3(best.x, 1.2, best.z));
}

// ---------------------------------------------------------------- boîte mystère
const BOX_LOCS = [{ x: 20, z: -21, ry: 0 }, { x: 8.55, z: 27, ry: Math.PI / 2 }, { x: -27, z: -8.55, ry: 0 }];
for (const l of BOX_LOCS) {
  const c = Math.abs(Math.cos(l.ry)), s = Math.abs(Math.sin(l.ry));
  addCol(l.x - (c * 0.78 + s * 0.4), l.x + (c * 0.78 + s * 0.4), l.z - (s * 0.78 + c * 0.4), l.z + (s * 0.78 + c * 0.4), 0.8);
  sandbags(l.x - Math.sin(l.ry) * 0, l.z, l.ry, 1);
}
const BOX = { loc: 0, state: 'idle', t: 0, uses: 0, result: null, shown: null, next: 0, group: new T.Group(), lid: new T.Group(), disp: new T.Group(), models: {} };
{
  const glyph = (w) => ctex(w, 128, (g) => {
    g.fillStyle = '#000'; g.fillRect(0, 0, w, 128);
    g.font = 'bold 92px Georgia,serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.shadowColor = '#5ef0ff'; g.shadowBlur = 16; g.fillStyle = '#9ff6ff';
    if (w > 128) { g.fillText('?', w / 2 - 70, 68); g.fillText('?', w / 2 + 70, 68); g.font = 'bold 60px Georgia,serif'; g.fillText('✠', w / 2, 66); } else g.fillText('?', 64, 68);
  });
  const longM = new T.MeshStandardMaterial({ map: texRep(TX.planks, 1, 1), emissiveMap: glyph(256), emissive: 0xffffff, emissiveIntensity: 1.2, roughness: 0.7 });
  const endM = new T.MeshStandardMaterial({ map: texRep(TX.planks, 0.5, 1), emissiveMap: glyph(128), emissive: 0xffffff, emissiveIntensity: 1.2, roughness: 0.7 });
  const plain = new T.MeshStandardMaterial({ map: texRep(TX.planks, 1, 1), roughness: 0.7 });
  const body = new T.Mesh(new T.BoxGeometry(1.5, 0.7, 0.75), [endM, endM, plain, plain, longM, longM]); body.position.y = 0.35; body.castShadow = body.receiveShadow = true;
  BOX.group.add(body);
  for (const x of [-0.74, 0.74]) for (const z of [-0.36, 0.36]) B(BOX.group, 0.06, 0.72, 0.06, MAT.metal, x, 0.36, z);
  const lidM = new T.Mesh(new T.BoxGeometry(1.54, 0.1, 0.79), plain); lidM.position.set(0, 0.05, 0.395); lidM.castShadow = true;
  BOX.lid.add(lidM); BOX.lid.position.set(0, 0.7, -0.395); BOX.group.add(BOX.lid);
  const inner = new T.Mesh(new T.PlaneGeometry(1.4, 0.65), new T.MeshBasicMaterial({ color: 0x2f7f8c })); inner.rotation.x = -Math.PI / 2; inner.position.y = 0.66; inner.visible = false; BOX.inner = inner; BOX.group.add(inner);
  const beamTex = ctex(32, 256, (g) => { const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(1, 'rgba(255,255,255,1)'); g.fillStyle = gr; g.fillRect(0, 0, 32, 256); }, { srgb: false });
  BOX.beam = new T.Mesh(new T.CylinderGeometry(0.5, 0.65, 60, 16, 1, true), new T.MeshBasicMaterial({ map: beamTex, color: 0x6fe8ff, transparent: true, opacity: 0.32, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide, fog: false }));
  BOX.beam.position.y = 32.5; BOX.group.add(BOX.beam);
  BOX.light = new T.PointLight(0x7ff0ff, 8, 7, 2); BOX.light.position.y = 1.1; BOX.group.add(BOX.light);
  BOX.group.add(BOX.disp); BOX.disp.position.y = 0.4;
  for (const id of BOX_POOL) { const m = buildGun(id, false); m.g.scale.setScalar(1.6); m.g.rotation.y = Math.PI / 2; m.g.visible = false; BOX.disp.add(m.g); BOX.models[id] = m.g; }
  // tête de mort (la boîte s'en va)
  const sk = new T.Group(), bone = new T.MeshStandardMaterial({ color: 0xe8e0c8, roughness: 0.6, emissive: 0x401010, emissiveIntensity: 0.5 });
  const cr = new T.Mesh(new T.SphereGeometry(0.17, 16, 12), bone); cr.scale.set(1, 0.95, 1.05); sk.add(cr);
  B(sk, 0.2, 0.09, 0.16, bone, 0, -0.14, 0.03);
  const eyeM = new T.MeshBasicMaterial({ color: 0xff2a10 });
  for (const s of [-1, 1]) { const e = new T.Mesh(new T.SphereGeometry(0.045, 8, 6), eyeM); e.position.set(s * 0.065, -0.02, 0.15); sk.add(e); }
  sk.visible = false; BOX.disp.add(sk); BOX.models.skull = sk;
  scene.add(BOX.group);
}
function placeBox(i) { const l = BOX_LOCS[i]; BOX.loc = i; BOX.group.position.set(l.x, 0, l.z); BOX.group.rotation.y = l.ry; BOX.group.visible = true; BOX.uses = 0; }
function showDisp(id) { for (const k in BOX.models) BOX.models[k].visible = k === id; BOX.shown = id; }
function boxUse() {
  if (BOX.state === 'idle') {
    if (P.points < 950) { SND.deny(); message('PAS ASSEZ DE POINTS', '#ff6450'); return; }
    addPts(-950); SND.buy(); BOX.uses++;
    const pool = BOX_POOL.filter((id) => !P.guns.some((g) => g.id === id));
    const bag = []; for (const id of pool) { const n = W[id].rare ? 1 : 3; for (let i = 0; i < n; i++) bag.push(id); }
    BOX.result = BOX.uses >= 4 && Math.random() < 0.28 ? 'skull' : pick(bag);
    BOX.state = 'open'; BOX.t = 0; BOX.next = 0; SND.boxTune(4.2);
  } else if (BOX.state === 'offer') {
    takeGun(BOX.result); BOX.state = 'close'; BOX.t = 0; showDisp(null);
  }
}
function takeGun(id) {
  const g = { id, mag: W[id].mag, res: W[id].res };
  if (P.guns.length < 2) { P.guns.push(g); P.cur = P.guns.length - 1; }
  else P.guns[P.cur] = g;
  P.reload = 0; P.swap = 0.45; P.swapTo = -1; SND.buy();
  if (W[id].rare) message(W[id].name.toUpperCase() + ' !', '#9ff6ff');
}
function updateBox(dt) {
  BOX.t += dt;
  const fl = 0.85 + Math.sin(G.time * 13) * 0.1 + Math.random() * 0.05;
  const near = clamp((Math.hypot(camera.position.x - BOX.group.position.x, camera.position.z - BOX.group.position.z) - 2) / 10, 0.06, 1);
  BOX.beam.material.opacity = (BOX.state === 'idle' ? 0.3 : 0.4) * fl * near;
  BOX.light.intensity = (BOX.state === 'idle' ? 6 : 16) * fl;
  let lid = 0;
  if (BOX.state === 'open') {
    lid = ease(BOX.t / 0.5); BOX.inner.visible = true;
    BOX.disp.position.y = lerp(0.4, 1.15, ease(BOX.t / 4.2));
    BOX.disp.rotation.y = Math.sin(G.time * 2) * 0.25;
    if (BOX.t >= BOX.next && BOX.t < 4.2) { let id; do { id = pick(BOX_POOL); } while (id === BOX.shown); showDisp(id); BOX.next = BOX.t + 0.07 + Math.pow(BOX.t / 4.2, 2) * 0.38; }
    if (BOX.t >= 4.2) {
      showDisp(BOX.result);
      if (BOX.result === 'skull') { BOX.state = 'skull'; BOX.t = 0; SND.laugh(); addPts(950); message('LA BOÎTE S\'EN VA…', '#ff6450'); }
      else { BOX.state = 'offer'; BOX.t = 0; }
    }
  } else if (BOX.state === 'offer') {
    lid = 1; BOX.disp.position.y = 1.15 + Math.sin(G.time * 3) * 0.03 - Math.max(0, BOX.t - 7) * 0.25;
    if (BOX.t > 10) { BOX.state = 'close'; BOX.t = 0; showDisp(null); }
  } else if (BOX.state === 'close') {
    lid = 1 - ease(BOX.t / 0.5); if (BOX.t > 0.5) { BOX.state = 'idle'; BOX.inner.visible = false; }
  } else if (BOX.state === 'skull') {
    lid = 1; BOX.disp.position.y = 1.15 + Math.sin(BOX.t * 20) * 0.02;
    if (BOX.t > 1.6) { const k = BOX.t - 1.6; BOX.group.position.y = k * k * 3; BOX.group.rotation.y += dt * k * 3; }
    if (BOX.t > 3.2) { BOX.state = 'away'; BOX.t = 0; BOX.group.visible = false; showDisp(null); BOX.inner.visible = false; }
  } else if (BOX.state === 'away') {
    if (BOX.t > 2) {
      let n; do { n = (Math.random() * BOX_LOCS.length) | 0; } while (n === BOX.loc);
      placeBox(n); BOX.state = 'idle'; BOX.t = 0;
      const l = BOX_LOCS[n]; for (let i = 0; i < 40; i++) FIRE.emit(l.x + rand(-0.8, 0.8), rand(0, 1.5), l.z + rand(-0.8, 0.8), rand(-1, 1), rand(0.5, 3), rand(-1, 1), rand(0.4, 1), 0.2, 0.05, [0.5, 1, 1], [0.2, 0.5, 1], 1, 0, 1);
    }
  }
  BOX.lid.rotation.x = -1.95 * lid;
}

// ---------------------------------------------------------------- armes au mur
const WALL = [];
function wallGun(id, cost, x, z, ry) {
  const g = new T.Group(); g.position.set(x, 1.55, z); g.rotation.y = ry; scene.add(g);
  const board = ctex(512, 256, (c) => {
    c.fillStyle = '#2a1a10'; c.fillRect(0, 0, 512, 256);
    c.strokeStyle = '#120a06'; c.lineWidth = 10; c.strokeRect(5, 5, 502, 246);
    c.font = 'bold 40px Impact,Arial Narrow,sans-serif'; c.textAlign = 'center'; c.fillStyle = '#e8d8a8'; c.fillText(W[id].name.toUpperCase(), 256, 214);
    c.fillStyle = '#ffd84a'; c.font = 'bold 34px Impact,sans-serif'; c.fillText(cost + ' POINTS', 256, 46);
  });
  const p = new T.Mesh(new T.PlaneGeometry(1.7, 0.85), new T.MeshStandardMaterial({ map: board, roughness: 0.8, emissive: 0xffffff, emissiveMap: board, emissiveIntensity: 0.25 })); p.position.z = 0.02; g.add(p);
  const m = buildGun(id, false); m.g.scale.setScalar(1.7); m.g.rotation.y = Math.PI / 2; m.g.position.set(0, 0.02, 0.07); g.add(m.g);
  const glow = new T.PointLight(0xffd8a0, 2.5, 4, 2); glow.position.set(0, 0.2, 0.8); g.add(glow);
  const ix = x + Math.sin(ry) * 0.9, iz = z + Math.cos(ry) * 0.9;
  WALL.push({ id, cost, x: ix, z: iz });
}
wallGun('thompson', 1200, -9.97, 16.5, Math.PI / 2);
wallGun('trench', 1500, 24.5, 9.97, Math.PI);
wallGun('kar98', 200, -20, -9.97, 0);

// ---------------------------------------------------------------- bonus qui tombent
const DROP_T = {
  max:   { label: 'MUNITIONS MAX',     txt: 'MUN', col: '#8cff5c' },
  nuke:  { label: 'BOMBE !',           txt: '💥', col: '#ffb04a' },
  x2:    { label: 'POINTS ×2',         txt: '×2', col: '#ffd84a' },
  insta: { label: 'MORT INSTANTANÉE',  txt: '☠', col: '#ff6450' },
};
const dropTex = {};
for (const k in DROP_T) dropTex[k] = ctex(128, 128, (g) => {
  blot(g, 64, 64, 64, 'rgba(120,255,90,.9)', 'rgba(60,200,40,0)');
  g.fillStyle = '#123008'; g.beginPath(); g.arc(64, 64, 40, 0, 7); g.fill();
  g.strokeStyle = '#d8b84a'; g.lineWidth = 5; g.stroke();
  g.fillStyle = '#f4f0d0'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = 'bold 34px Impact,Arial,sans-serif'; g.fillText(DROP_T[k].txt, 64, 66);
});
function maybeDrop(x, z) {
  if (G.dropsRound >= 4 || Math.random() > 0.03) return;
  G.dropsRound++;
  const type = pick(['max', 'max', 'nuke', 'x2', 'x2', 'insta']);
  const s = new T.Sprite(new T.SpriteMaterial({ map: dropTex[type], transparent: true, depthWrite: false, fog: false }));
  s.scale.setScalar(0.85); s.position.set(x, 1, z); scene.add(s);
  G.drops.push({ type, s, t: 0, x, z });
}
function updateDrops(dt) {
  for (let i = G.drops.length - 1; i >= 0; i--) {
    const d = G.drops[i]; d.t += dt;
    d.s.position.y = 1 + Math.sin(d.t * 3) * 0.12;
    d.s.material.opacity = d.t > 22 ? (Math.sin(d.t * 18) > 0 ? 1 : 0.15) : 1;
    if (Math.random() < 0.3) FIRE.emit(d.x + rand(-0.3, 0.3), 0.6, d.z + rand(-0.3, 0.3), 0, rand(0.3, 1), 0, 0.7, 0.18, 0.05, [0.5, 1, 0.4], [0.2, 0.6, 0.1], 0.8, 0, 0);
    const take = mode === 'play' && Math.hypot(P.x - d.x, P.z - d.z) < 1.4;
    if (take || d.t > 27) {
      scene.remove(d.s); d.s.material.dispose(); G.drops.splice(i, 1);
      if (take) applyDrop(d.type);
    }
  }
  if (G.x2 > 0) G.x2 -= dt; if (G.insta > 0) G.insta -= dt;
}
function applyDrop(type) {
  SND.powerup(); rumble(0.4, 0.4, 200);
  message(DROP_T[type].label, DROP_T[type].col);
  if (type === 'max') for (const g of P.guns) g.res = W[g.id].res;
  if (type === 'x2') G.x2 = 30;
  if (type === 'insta') G.insta = 30;
  if (type === 'nuke') {
    SND.explode(); H.flash.style.transition = 'none'; H.flash.style.opacity = 1; requestAnimationFrame(() => { H.flash.style.transition = 'opacity 1.4s'; H.flash.style.opacity = 0; });
    for (const z of G.zombies) if (!z.dead) { z.die(false); G.kills++; }
    addPts(400);
  }
}

// ---------------------------------------------------------------- interactions
function nearInteract() {
  const k = KEYS[lastDev === 'pad' ? 'pad' : 'kb'].use;
  if (BOX.group.visible && (BOX.state === 'idle' || BOX.state === 'offer')) {
    const bx = BOX.group.position.x, bz = BOX.group.position.z;
    if (Math.hypot(P.x - bx, P.z - bz) < 2.1) {
      if (BOX.state === 'idle') return { text: () => `${k} Boîte mystère <em>[950]</em>` + (P.points < 950 ? ' <span class="no">· pas assez</span>' : ''), use: boxUse };
      return { text: () => `${k} Prendre : <em>${W[BOX.result].name}</em>`, use: boxUse };
    }
  }
  for (const w of WALL) {
    if (Math.hypot(P.x - w.x, P.z - w.z) < 1.7) {
      const own = P.guns.find((g) => g.id === w.id), cost = own ? Math.round(w.cost / 2) : w.cost;
      return {
        text: () => own ? `${k} Munitions ${W[w.id].name} <em>[${cost}]</em>` : `${k} Acheter ${W[w.id].name} <em>[${cost}]</em>`,
        use: () => {
          if (P.points < cost) { SND.deny(); message('PAS ASSEZ DE POINTS', '#ff6450'); return; }
          if (own) { if (own.res >= W[w.id].res && own.mag >= W[w.id].mag) return; addPts(-cost); own.res = W[w.id].res; SND.buy(); }
          else { addPts(-cost); takeGun(w.id); }
        },
      };
    }
  }
  return null;
}

// ---------------------------------------------------------------- manches
function startRound() {
  G.round++; G.toSpawn = zCount(G.round); G.dropsRound = 0; G.between = false; G.spawnT = 1;
  setRoundText(G.round); H.round.classList.add('flash'); setTimeout(() => H.round.classList.remove('flash'), 1400);
  SND.roundStart();
}
function updateRounds(dt) {
  if (mode !== 'play') return;
  if (G.between) { G.interT -= dt; if (G.interT <= 0) startRound(); return; }
  const alive = G.zombies.reduce((n, z) => n + (z.dead ? 0 : 1), 0);
  if (G.toSpawn > 0) {
    G.spawnT -= dt;
    if (G.spawnT <= 0 && alive < 24) { spawnZombie(G.round); G.toSpawn--; G.spawnT = Math.max(0.45, 2.1 - G.round * 0.13) * rand(0.6, 1.3); }
  } else if (alive === 0) {
    G.between = true; G.interT = 9; SND.roundEnd();
    H.round.classList.add('flash'); setTimeout(() => H.round.classList.remove('flash'), 900);
  }
}

// ---------------------------------------------------------------- feux et ambiance
let fireLevel = 0;
function updateFires(dt) {
  fireLevel = 0;
  for (const f of FIRES) {
    f.acc += dt * f.rate;
    while (f.acc >= 1) {
      f.acc -= 1;
      const a = Math.random() * 6.28, r = Math.random() * f.r;
      FIRE.emit(f.x + Math.cos(a) * r, f.y + rand(0, 0.2), f.z + Math.sin(a) * r, rand(-0.25, 0.25), rand(1.2, 2.6) * f.s, rand(-0.25, 0.25), rand(0.45, 0.95), rand(0.55, 0.95) * f.s, rand(0.15, 0.3) * f.s, [1, rand(0.6, 0.8), 0.25], [0.85, 0.16, 0.03], rand(0.55, 0.85), -1.2, 1);
      if (Math.random() < 0.09) SMOKE.emit(f.x, f.y + 1.6 * f.s, f.z, rand(-0.2, 0.2) + 0.35, rand(1, 1.8), rand(-0.2, 0.2) + 0.15, rand(3.5, 6), 1 * f.s, 4.5 * f.s, [0.07, 0.06, 0.06], [0.13, 0.12, 0.12], 0.55, -0.1, 0.2);
      if (Math.random() < 0.04) FIRE.emit(f.x, f.y + 0.5, f.z, rand(-1, 1), rand(2, 5), rand(-1, 1), rand(1, 2.2), 0.05, 0.03, [1, 0.6, 0.2], [1, 0.2, 0.05], 1, -0.5, 0.3);
    }
    if (f.light) { f.ph += dt; f.light.intensity = f.base * (0.72 + 0.16 * Math.sin(f.ph * 9.1) + 0.12 * Math.sin(f.ph * 23.7) + Math.random() * 0.12); }
    const d = Math.hypot(camera.position.x - f.x, camera.position.z - f.z);
    fireLevel = Math.max(fireLevel, clamp(1 - d / 13, 0, 1));
  }
  for (const s of STREET_LIGHTS) { s.ph += dt; if (s.flick) s.l.intensity = Math.sin(s.ph * 1.7) > 0.85 || Math.random() < 0.04 ? 2 : s.base; }
  SND.fire(fireLevel);
}

// ---------------------------------------------------------------- caméra et arme en main
function updateCamera(dt) {
  const bobY = Math.abs(Math.sin(P.bob)) * 0.045 * (P.onGround ? 1 : 0), bobX = Math.cos(P.bob) * 0.025;
  P.shake = Math.max(0, P.shake - dt);
  const sh = P.shake * 0.12;
  P.recoilP = Math.max(0, P.recoilP - dt * 0.1);
  camera.position.set(P.x + right.x * bobX * 0.3 + rand(-sh, sh), 1.62 + P.y + bobY * 0.4 + rand(-sh, sh), P.z + right.z * bobX * 0.3);
  if (mode === 'dead') { const k = ease(P.deadT / 1.5); camera.position.y = lerp(1.62, 0.35, k); camera.rotation.set(P.pitch + k * 0.6, P.yaw, k * 0.9); }
  else camera.rotation.set(P.pitch, P.yaw, 0);
  const w = W[gun().id];
  const fov = 75 - P.ads * (w.zoom ? 40 : 20);
  if (Math.abs(camera.fov - fov) > 0.01) { camera.fov = fov; camera.updateProjectionMatrix(); }
  // ombre de la lune qui suit le joueur
  moon.position.set(P.x + MOON.x, MOON.y, P.z + MOON.z); moon.target.position.set(P.x, 0, P.z); moon.target.updateMatrixWorld();
  // arme
  const id = gun().id, m = vmModel(id);
  if (VM.cur !== m) { if (VM.cur) VM.cur.g.visible = false; VM.cur = m; m.g.visible = true; }
  VM.kick = Math.max(0, VM.kick - dt * 9);
  const hip = id === 'm1911' ? [0.15, -0.15, -0.5] : [0.15, -0.165, -0.56], adsP = [0, -m.sy, id === 'm1911' ? -0.4 : -0.6];
  let x = lerp(hip[0], adsP[0], P.ads), y = lerp(hip[1], adsP[1], P.ads), z = lerp(hip[2], adsP[2], P.ads);
  const am = 1 - P.ads * 0.85;
  x += bobX * 0.6 * am; y += -bobY * 0.35 * am;
  z += VM.kick * 0.06 * (1 - P.ads * 0.4); y += VM.kick * 0.012;
  let rx = VM.kick * 0.18 * (1 - P.ads * 0.6), ry = 0.07 * (1 - P.ads), rz = VM.kickR * VM.kick * 0.04 - 0.04 * (1 - P.ads);
  if (P.sprinting) { x += 0.05; y -= 0.06; ry += 0.65; rx -= 0.25; rz += 0.2; }
  if (P.reload > 0) { const k = 1 - P.reload / P.relDur, s = Math.sin(Math.min(1, k * 1.15) * Math.PI); y -= s * 0.12; rx -= s * 0.5; rz += s * 0.6; }
  if (P.swap > 0) { const s = Math.sin((P.swap / 0.5) * Math.PI); y -= s * 0.3; rx -= s * 0.6; }
  if (P.knife > 0) { y -= 0.25; }
  VM.root.position.set(damp(VM.root.position.x, x, 25, dt), damp(VM.root.position.y, y, 25, dt), damp(VM.root.position.z, z, 25, dt));
  VM.root.rotation.set(rx, ry, rz);
  // couteau
  knifeG.visible = P.knife > 0;
  if (P.knife > 0) { const k = 1 - P.knife / 0.5, s = Math.sin(k * Math.PI); knifeG.position.set(0.12 - s * 0.1, -0.16 + s * 0.06, -0.3 - s * 0.25); knifeG.rotation.set(-0.2, 0.3 - s * 0.5, -0.4 + s * 0.6); }
  // flash
  VM.flashT -= dt;
  const on = VM.flashT > 0;
  m.fl.visible = on; m.fl2.visible = on && !w.splash;
  if (on) { m.fl.rotation.z = Math.random() * 6.28; m.fl.scale.setScalar(rand(0.8, 1.3)); m.fl.material.color.setHex(w.splash ? 0x7ff6ff : 0xffd0a0); }
  muzzleLight.intensity = Math.max(0, muzzleLight.intensity - dt * 900);
  vmMuzzle.intensity = Math.max(0, vmMuzzle.intensity - dt * 120);
  vmFire.intensity = fireLevel * 1.2;
}

// ---------------------------------------------------------------- HUD
function updateHUD(dt) {
  const g = gun(), w = W[g.id];
  setText(H.pts, 'pts', String(P.points));
  setText(H.wname, 'wn', w.name);
  setText(H.mag, 'mag', String(g.mag)); H.mag.classList.toggle('low', g.mag <= Math.ceil(w.mag * 0.25));
  setText(H.res, 'res', '/ ' + g.res);
  const moving = Math.hypot(P.vx, P.vz) > 1;
  const spread = lerp(w.spr, w.ads, P.ads) * (moving ? 1.35 : 1) + P.recoilP * 0.4;
  H.cross.style.setProperty('--s', (4 + spread * 650) + 'px');
  H.cross.style.opacity = P.ads > 0.5 || P.sprinting || P.reload > 0 ? 0 : 1;
  hitT -= dt; H.hit.style.opacity = hitT > 0 ? 1 : 0;
  H.dmg.style.opacity = clamp((100 - P.hp) / 75, 0, 1) * (mode === 'dead' ? 1.4 : 1);
  H.hpbar.style.opacity = P.hp < 99 ? 1 : 0; H.hpbar.firstChild.style.width = P.hp + '%';
  const pu = []; if (G.x2 > 0) pu.push(`<div>POINTS ×2 · ${Math.ceil(G.x2)}</div>`); if (G.insta > 0) pu.push(`<div>MORT INSTANTANÉE · ${Math.ceil(G.insta)}</div>`);
  setHTML(H.pups, 'pu', pu.join(''));
  let tip = '';
  if (G.round <= 1 && G.time < 25) tip = 'Tue les zombies pour gagner des points · la boîte mystère brille en bleu';
  if (G.between && G.round > 0) tip = 'Manche suivante dans ' + Math.ceil(G.interT) + ' s';
  setText(H.tip, 'tip', tip);
}

// ---------------------------------------------------------------- modes de jeu
function clearWorld() {
  for (const z of G.zombies) scene.remove(z.root);
  for (const d of G.drops) scene.remove(d.s);
  G.zombies.length = 0; G.drops.length = 0;
}
function newGame() {
  clearWorld(); resetPlayer();
  Object.assign(G, { round: 0, toSpawn: 0, between: true, interT: 2.2, spawnT: 1, kills: 0, heads: 0, dropsRound: 0, x2: 0, insta: 0, time: 0 });
  P.alive = true; placeBox(0); BOX.state = 'idle'; BOX.t = 0; showDisp(null); BOX.lid.rotation.x = 0; BOX.inner.visible = false; BOX.group.position.y = 0;
  TGT.x = P.x; TGT.z = P.z; navCell = -2; setRoundText(0);
}
function startGame() {
  SND.init();
  newGame(); mode = 'play'; timeScale = 1;
  H.title.classList.add('hide'); H.over.classList.add('hide'); H.pause.classList.add('hide'); H.hud.classList.remove('hide');
  if (lastDev === 'kb') lockPointer();
}
function pauseGame() { if (mode !== 'play') return; mode = 'pause'; H.pause.classList.remove('hide'); paintSettings(); if (document.pointerLockElement) document.exitPointerLock(); }
function resumeGame() { mode = 'play'; H.pause.classList.add('hide'); if (lastDev === 'kb') lockPointer(); }
function die() {
  P.alive = false; mode = 'dead'; P.deadT = 0; timeScale = 0.4; SND.hurt(); rumble(1, 1, 700);
  setHTML(H.prompt, 'prompt', '');
}
function showOver() {
  mode = 'over'; timeScale = 1;
  $('oRound').textContent = `Tu as tenu ${Math.max(0, G.round - (G.between ? 0 : 1))} manche${G.round > 2 ? 's' : ''} complète${G.round > 2 ? 's' : ''} · arrivé à la manche ${G.round}`;
  $('oStats').textContent = `${G.kills} zombies tués · ${G.heads} tirs à la tête · ${P.points} points`;
  H.over.classList.remove('hide');
  if (document.pointerLockElement) document.exitPointerLock();
}
H.title.addEventListener('click', () => { lastDev = 'kb'; startGame(); });
$('bAgain').addEventListener('click', () => { lastDev = 'kb'; startGame(); });
$('bResume').addEventListener('click', () => { lastDev = 'kb'; resumeGame(); });
$('bRestart').addEventListener('click', () => { lastDev = 'kb'; startGame(); });
function paintSettings() {
  $('sPad').value = settings.sensPad; $('vPad').textContent = (+settings.sensPad).toFixed(2);
  $('sMouse').value = settings.sensMouse; $('vMouse').textContent = (+settings.sensMouse).toFixed(2);
  $('sVol').value = settings.vol; $('vVol').textContent = Math.round(settings.vol * 100) + '%';
  $('sInv').checked = !!settings.invert;
}
for (const [id, key] of [['sPad', 'sensPad'], ['sMouse', 'sensMouse'], ['sVol', 'vol']]) $(id).addEventListener('input', (e) => { settings[key] = +e.target.value; if (key === 'vol') SND.vol(settings.vol); saveSettings(); paintSettings(); });
$('sInv').addEventListener('change', (e) => { settings.invert = e.target.checked; saveSettings(); });

// écran titre : la caméra tourne au-dessus du carrefour, des zombies errent
let attractA = 0;
function attract(dt) {
  attractA += dt * 0.06;
  TGT.x = Math.cos(attractA * 3) * 6; TGT.z = Math.sin(attractA * 3) * 6;
  camera.position.set(Math.cos(attractA * 2) * 3, 7.5 + Math.sin(attractA * 1.4) * 1.5, Math.sin(attractA * 2) * 3);
  camera.lookAt(Math.cos(attractA * 2) * 30, 1.5, Math.sin(attractA * 2) * 30);
  if (Math.abs(camera.fov - 62) > 0.01) { camera.fov = 62; camera.updateProjectionMatrix(); }
  moon.position.set(MOON.x, MOON.y, MOON.z); moon.target.position.set(0, 0, 0); moon.target.updateMatrixWorld();
  if (G.zombies.filter((z) => !z.dead).length < 10 && Math.random() < dt * 2) spawnZombie(3);
}

// ---------------------------------------------------------------- boucle
buildNav();
const clock = { last: performance.now(), fps: 0, n: 0, acc: 0 };
function resize() {
  const w = innerWidth, h = innerHeight;
  renderer.setSize(w, h, false);
  camera.aspect = vmCam.aspect = w / h; camera.updateProjectionMatrix(); vmCam.updateProjectionMatrix();
}
addEventListener('resize', resize); resize();
function frame(now) {
  requestAnimationFrame(frame);
  const raw = Math.min(0.05, (now - clock.last) / 1000); clock.last = now;
  clock.acc += raw; clock.n++; if (clock.acc > 0.5) { clock.fps = Math.round(clock.n / clock.acc); clock.n = 0; clock.acc = 0; }
  pollInput();
  // menus à la manette
  if (mode === 'title' && I.aP) startGame();
  else if (mode === 'over' && I.aP) startGame();
  else if (mode === 'pause') {
    if (I.aP || I.bP || I.pauseP) resumeGame();
    else if (I.yP) startGame();
    else if (I.left || I.right) { settings.sensPad = clamp(+settings.sensPad + (I.right ? 0.1 : -0.1), 0.3, 2.5); saveSettings(); paintSettings(); }
  } else if (mode === 'play' && I.pauseP) pauseGame();
  const dt = raw * timeScale;
  if (mode === 'play' || mode === 'dead') {
    G.time += dt;
    if (mode === 'play') updatePlayer(dt);
    else { P.deadT += raw; if (P.deadT > 2.6) showOver(); }
    TGT.x = P.x; TGT.z = P.z;
  } else if (mode === 'title') {
    G.time += raw;
    attract(raw);
  }
  if (mode !== 'pause' && mode !== 'over') {
    const c = cellOf(TGT.x, TGT.z);
    if (c !== navCell) { navCell = c; flow(TGT.x, TGT.z); }
    updateRounds(dt);
    for (let i = 0; i < G.zombies.length; i++) {
      const a = G.zombies[i]; if (a.dead || a.state === 'rise') continue;
      for (let j = i + 1; j < G.zombies.length; j++) {
        const b = G.zombies[j]; if (b.dead || b.state === 'rise') continue;
        const dx = a.x - b.x, dz2 = a.z - b.z, d2 = dx * dx + dz2 * dz2;
        if (d2 < 0.5 && d2 > 1e-6) { const d = Math.sqrt(d2), k = (0.71 - d) * 0.5 / d; a.x += dx * k; a.z += dz2 * k; b.x -= dx * k; b.z -= dz2 * k; }
      }
    }
    for (const z of G.zombies) z.update(dt);
    for (let i = G.zombies.length - 1; i >= 0; i--) if (G.zombies[i].gone) G.zombies.splice(i, 1);
    updateBox(dt); updateDrops(dt); updateFires(dt);
    FIRE.update(dt); SMOKE.update(dt); GORE.update(dt); LINES.update(dt);
    for (let i = DECALS.length - 1; i >= 0; i--) { const d = DECALS[i]; d.t += dt; if (d.t > d.life - 3) d.m.material.opacity = clamp((d.life - d.t) / 3, 0, 1); if (d.t > d.life) { scene.remove(d.m); d.m.material.dispose(); DECALS.splice(i, 1); } }
  }
  if (mode === 'play' || mode === 'dead' || mode === 'pause' || mode === 'over') { updateCamera(mode === 'pause' || mode === 'over' ? 0 : dt); updateHUD(raw); }
  const sc = renderer.getDrawingBufferSize(new T.Vector2()).y / (2 * Math.tan(camera.fov * Math.PI / 360));
  FIRE.mat.uniforms.scale.value = SMOKE.mat.uniforms.scale.value = GORE.mat.uniforms.scale.value = sc;
  renderer.clear();
  renderer.render(scene, camera);
  if (mode === 'play' || mode === 'dead' || mode === 'pause') { renderer.clearDepth(); renderer.render(vmScene, vmCam); }
  if (DEBUG) setText(H.fps, 'fps', clock.fps + ' i/s · ' + G.zombies.length + ' z · ' + renderer.info.render.calls + ' dessins');
}
H.load.classList.add('hide');
requestAnimationFrame(frame);

if (DEBUG) window.__z = { P, G, W, BOX, I, get mode() { return mode; }, startGame, pauseGame, takeGun, addPts, spawnZombie, setRound: (r) => { G.round = r - 1; G.between = true; G.interT = 0.1; }, boxUse };
})();
