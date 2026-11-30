// obj3d.js — book / key / briefcase / gear 3D props (added to plugin props3d). Each returns a THREE.Group; animate from t only.
const ORG = '#D97757', CRM = '#F1ECE1', DRK = '#2A2623';
const mat = (T, color, o = {}) => new T.MeshPhysicalMaterial({ color, roughness: o.r ?? .42, metalness: o.m ?? 0, clearcoat: o.c ?? .3, envMapIntensity: o.e ?? .55 });
const pageTex = T => {
  const c = document.createElement('canvas'); c.width = 512; c.height = 680; const g = c.getContext('2d');
  g.fillStyle = CRM; g.fillRect(0, 0, 512, 680); g.fillStyle = '#B9B0A2';
  for (let i = 0; i < 9; i++) { g.fillRect(60, 80 + i * 62, i % 3 === 2 ? 240 : 392, 16); }
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t;
};
// open book. G.set(k): 0 closed, 1 open
export function book3D(ctx, s = 1) {
  const T = ctx.THREE, G = new T.Group(), RB = ctx.RoundedBoxGeometry, cov = mat(T, ORG), tex = pageTex(T);
  const pm = new T.MeshStandardMaterial({ map: tex, roughness: .9, envMapIntensity: .5 });
  const side = new T.MeshStandardMaterial({ color: '#D8CFBF', roughness: .9, envMapIntensity: .4 });
  const half = sign => {
    const p = new T.Group();
    const c = new T.Mesh(new RB(1.5 * s, 2 * s, .09 * s, 3, .03 * s), cov); c.position.x = sign * .75 * s; p.add(c);
    const pg = new T.Mesh(new T.BoxGeometry(1.38 * s, 1.86 * s, .16 * s), [side, side, side, side, pm, side]); pg.position.set(sign * .72 * s, 0, .12 * s); p.add(pg);
    return p;
  };
  const L = half(-1), R = half(1); G.add(L, R);
  const plate = new T.Mesh(new T.BoxGeometry(.8 * s, .28 * s, .01), new T.MeshStandardMaterial({ color: CRM, roughness: .6 })); plate.position.set(-.75 * s, .35 * s, -.052 * s); L.add(plate);
  G.set = k => { k = Math.max(0, Math.min(1, k)); L.rotation.y = .14 * k + (1 - k) * Math.PI; L.position.z = (1 - k) * .3 * s; R.rotation.y = -.14 * k; G.position.x = (G.bx ?? G.position.x); R.position.x = 0; };
  G.set(1); return G;
}
export function key3D(ctx, s = 1) {
  const T = ctx.THREE, G = new T.Group(), m = mat(T, ORG, { r: .28, m: .35, c: .6, e: .9 }), c = mat(T, CRM, { r: .3 });
  const bow = new T.Mesh(new T.TorusGeometry(.5 * s, .17 * s, 24, 72), m); bow.position.x = -1.15 * s; G.add(bow);
  const shaft = new T.Mesh(new T.CylinderGeometry(.13 * s, .13 * s, 2 * s, 32), m); shaft.rotation.z = Math.PI / 2; shaft.position.x = .25 * s; G.add(shaft);
  [[.75, .34], [1.08, .46]].forEach(([x, h]) => { const b = new ctx.RoundedBoxGeometry(.2 * s, h * s, .18 * s, 3, .03 * s), t = new T.Mesh(b, c); t.position.set(x * s, -(h / 2 + .05) * s, 0); G.add(t); });
  return G;
}
// briefcase. G.set(k): 0 closed, 1 open
export function bag3D(ctx, s = 1) {
  const T = ctx.THREE, G = new T.Group(), RB = ctx.RoundedBoxGeometry, m = mat(T, ORG, { c: .5 }), c = mat(T, CRM, { r: .3 }), d = new T.MeshStandardMaterial({ color: '#191716', roughness: .9 });
  const body = new T.Mesh(new RB(3.2 * s, 1.7 * s, 1.3 * s, 4, .12 * s), m); G.add(body);
  const inner = new T.Mesh(new T.BoxGeometry(2.9 * s, .02, 1.05 * s), d); inner.position.y = .86 * s; G.add(inner);
  const piv = new T.Group(); piv.position.set(0, .85 * s, -.65 * s); G.add(piv);
  const lid = new T.Mesh(new RB(3.2 * s, .55 * s, 1.3 * s, 4, .12 * s), m); lid.position.set(0, .27 * s, .65 * s); piv.add(lid);
  const h = new T.Mesh(new T.TorusGeometry(.42 * s, .075 * s, 16, 48, Math.PI), c); h.position.set(0, .54 * s, .65 * s); piv.add(h);
  [-1, 1].forEach(x => { const l = new T.Mesh(new RB(.36 * s, .42 * s, .1 * s, 3, .03 * s), c); l.position.set(x * .85 * s, .7 * s, .66 * s); G.add(l); });
  G.set = k => { piv.rotation.x = -Math.max(0, Math.min(1, k)) * 1.75; };
  G.set(0); return G;
}
export function gear3D(ctx, s = 1, color = CRM) {
  const T = ctx.THREE, sh = new T.Shape(), n = 9, R = .78 * s, r = .58 * s;
  for (let i = 0; i < n; i++) {
    const a = i / n * Math.PI * 2, st = Math.PI * 2 / n;
    const pts = [[r, 0], [R, .16], [R, .4], [r, .56]];
    pts.forEach(([q, f], j) => { const x = Math.cos(a + f * st) * q, y = Math.sin(a + f * st) * q; if (i === 0 && j === 0) sh.moveTo(x, y); else sh.lineTo(x, y); });
  }
  sh.closePath(); const hole = new T.Path(); hole.absarc(0, 0, .24 * s, 0, Math.PI * 2, true); sh.holes.push(hole);
  const g = new T.ExtrudeGeometry(sh, { depth: .26 * s, bevelEnabled: true, bevelSize: .025 * s, bevelThickness: .025 * s, bevelSegments: 3, curveSegments: 24 }); g.translate(0, 0, -.13 * s);
  const G = new T.Group(); G.add(new T.Mesh(g, mat(T, color, { r: .35, m: .1 }))); return G;
}
export const PX = 162.9, wx = px => (px - 540) / PX, wy = py => (960 - py) / PX;
export function stage(ctx) {
  const { THREE } = ctx, st = ctx.stage3D({ fov: 30, camera: [0, 0, 22], lookAt: [0, 0, 0], env: 'room', tone: 'neutral', exposure: .68, bloom: { strength: .28, radius: .5, threshold: 2.5 }, samples: 4 });
  const k = new THREE.DirectionalLight('#FFF3E6', 1.4); k.position.set(-4, 7, 9); st.add(k);
  const rim = new THREE.DirectionalLight('#D97757', .9); rim.position.set(5, 1, -5); st.add(rim);
  return st;
}
export function place(o, px, py, sc = 1) { o.position.set(wx(px), wy(py), 0); o.scale.setScalar(Math.max(.0001, sc)); }
export function okMark(X, cx, cy, s, k, col = '#FFF') {
  if (k <= 0) return; const a = [cx - s * .6, cy], b = [cx - s * .15, cy + s * .45], c = [cx + s * .65, cy - s * .45];
  X.save(); X.strokeStyle = col; X.lineWidth = s * .26; X.lineCap = 'round'; X.lineJoin = 'round'; X.beginPath(); X.moveTo(...a);
  if (k < .4) { const q = k / .4; X.lineTo(a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q); } else { const q = (k - .4) / .6; X.lineTo(...b); X.lineTo(b[0] + (c[0] - b[0]) * q, b[1] + (c[1] - b[1]) * q); }
  X.stroke(); X.restore();
}
export const back = k => { k = Math.max(0, Math.min(1, k)); const s = 1.7; return 1 + (s + 1) * Math.pow(k - 1, 3) + s * Math.pow(k - 1, 2); };
