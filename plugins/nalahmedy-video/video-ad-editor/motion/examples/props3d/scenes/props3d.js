// props3d.js — مكتبة عناصر 3D جاهزة لأفلام الموشن (نايف): شعارات + كاركتر كلود + عناصر شرح.
// كل دالة تاخذ ctx وترجع THREE.Group جاهزة (يتحرك من المشهد بدوال t فقط).
const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const tex = (THREE, c) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
export function roundedShape(THREE, w, h, r) {
  const s = new THREE.Shape(), x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r); s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y); return s;
}
const extr = (THREE, shape, depth, bevel = .04) => { const g = new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: true, bevelSize: bevel, bevelThickness: bevel, bevelSegments: 6, curveSegments: 32 }); g.translate(0, 0, -depth / 2); return g; };

// شعار انستغرام: مربع مدوّر بتدرّجه الرسمي + إطار وحلقة ونقطة بارزة
export function instagramLogo(ctx, size = 2) {
  const { THREE } = ctx, G = new THREE.Group(), c = cv(1024, 1024), g = c.getContext('2d');
  const r = g.createRadialGradient(270, 1060, 40, 270, 1060, 1180);
  [[0, '#FEDA75'], [.14, '#FEC053'], [.34, '#F56040'], [.55, '#DD2A7B'], [.78, '#8134AF'], [1, '#515BD4']].forEach(([a, b]) => r.addColorStop(a, b));
  g.fillStyle = r; g.fillRect(0, 0, 1024, 1024);
  const t = tex(THREE, c), w = size;
  const body = extr(THREE, roundedShape(THREE, w, w, w * .27), w * .16, w * .03);
  const pos = body.attributes.position, uv = body.attributes.uv;           // UV من XY عشان التدرّج يلف الجوانب
  for (let i = 0; i < pos.count; i++) uv.setXY(i, pos.getX(i) / w + .5, pos.getY(i) / w + .5);
  const m = new THREE.MeshPhysicalMaterial({ map: t, roughness: .28, clearcoat: .8, clearcoatRoughness: .2, envMapIntensity: .75 });
  G.add(new THREE.Mesh(body, m));
  const white = new THREE.MeshPhysicalMaterial({ color: '#FFFFFF', roughness: .25, clearcoat: .6, envMapIntensity: .8 }), z = w * .1;
  const frame = roundedShape(THREE, w * .72, w * .72, w * .2); frame.holes.push(new THREE.Path(roundedShape(THREE, w * .6, w * .6, w * .145).getPoints(24)));
  const f = new THREE.Mesh(extr(THREE, frame, w * .03, w * .008), white); f.position.z = z; G.add(f);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(w * .165, w * .037, 24, 96), white); ring.position.z = z; G.add(ring);
  const dot = new THREE.Mesh(new THREE.SphereGeometry(w * .045, 32, 24), white); dot.position.set(w * .2, w * .2, z); dot.scale.z = .6; G.add(dot);
  return G;
}

// كاركتر كلود الأصلي (بكسل) 3D: جسم، ذراعين، 4 رجول، عينين مربعة
export function claudeVoxel(ctx, color = '#D97757', u = .2) {
  const { THREE } = ctx, G = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color, roughness: .8, envMapIntensity: .22 }), B = (w, h, d) => new ctx.RoundedBoxGeometry(w * u, h * u, d * u, 3, u * .06);
  const root = new THREE.Group(); G.add(root);
  const body = new THREE.Mesh(B(9, 6.5, 4), m); body.position.y = 5.45 * u; body.castShadow = true; root.add(body);
  const mkArm = sx => { const p = new THREE.Group(); p.position.set(sx * 4.5 * u, 6.0 * u, 0); const a = new THREE.Mesh(B(2.2, 2.2, 2.6), m); a.position.x = sx * .9 * u; a.castShadow = true; p.add(a); root.add(p); return p; };
  const armL = mkArm(-1), armR = mkArm(1);
  const legs = [-3.5, -1.5, 1.5, 3.5].map(x => { const p = new THREE.Group(); p.position.set(x * u, 2.3 * u, 0); const l = new THREE.Mesh(B(1.05, 2.3, 2.6), m); l.position.y = -1.15 * u; l.castShadow = true; p.add(l); root.add(p); return p; });
  const em = new THREE.MeshBasicMaterial({ color: '#050505' });
  const eyes = [-3, 3].map(x => { const e = new THREE.Mesh(new THREE.BoxGeometry(1.05 * u, 1.15 * u, .12 * u), em); e.position.set(x * u, 6.5 * u, 2.02 * u); root.add(e); return e; });
  Object.assign(G, { root, body, armL, armR, legs, eyes, u });
  return G;
}
// وضعية الكاركتر. o = {talk:0..1, jump, armUp:0..1, shock:0..1, sad:0..1, look:[x,y]}
export function poseClaude(C, t, o = {}) {
  const { talk = 0, jump = 0, armUp = 0, shock = 0, sad = 0, look = [0, 0] } = o, u = C.u;
  const bob = Math.sin(t * 13) * .5 + .5, br = Math.sin(t * 1.7);
  const sq = talk * (bob - .5) * .07 - sad * .1;
  C.root.scale.set(1 - sq * .6, 1 + sq, 1 - sq * .6);
  C.root.position.y = jump * u * 5 + talk * bob * u * .3;
  C.root.rotation.z = Math.sin(t * 2.3) * .025 + talk * Math.sin(t * 6.5) * .02;
  C.root.rotation.y = look[0] * .4 + Math.sin(t * .9) * .08; C.root.rotation.x = -look[1] * .22 + sad * .12;
  const blink = (t % 3.3) < .1 ? .12 : 1;
  C.eyes.forEach(e => { e.scale.set(1 + shock * .45, blink * (1 + shock * .6) * (1 - sad * .45), 1); e.position.y = (6.5 - sad * .35 + shock * .2) * u; });
  const up = armUp, w = Math.sin(t * 8) * .1 * up;
  C.armL.rotation.z = -up * 1.15 + .12 * br * (1 - up) + w + sad * .55; C.armR.rotation.z = up * 1.15 - .12 * br * (1 - up) - w - sad * .55;
  C.legs.forEach((p, i) => { p.rotation.x = talk * Math.sin(t * 10 + i * 1.6) * .12; });
}

// زر تشغيل 3D (Toggle): G.set(0..1)
export function toggle3D(ctx, W = 2.6) {
  const { THREE } = ctx, G = new THREE.Group(), H = W * .5;
  const base = new THREE.MeshPhysicalMaterial({ color: '#3B3633', roughness: .4, clearcoat: .5, envMapIntensity: .5 });
  const s = new THREE.Mesh(extr(THREE, roundedShape(THREE, W, H, H * .499), H * .32, H * .05), base); G.add(s);
  const k = new THREE.Mesh(new THREE.SphereGeometry(H * .4, 48, 32), new THREE.MeshPhysicalMaterial({ color: '#F7F3EA', roughness: .25, clearcoat: .8, envMapIntensity: .8 })); k.position.z = H * .3; G.add(k);
  const on = new THREE.Color('#D97757'), off = new THREE.Color('#3B3633');
  G.set = v => { k.position.x = (v - .5) * (W - H); base.color.copy(off).lerp(on, v); };
  return G;
}
// شخص صغير (متابع / غير متابع)
export function person3D(ctx, color = '#E6DED0', h = .9) {
  const { THREE } = ctx, G = new THREE.Group(), m = new THREE.MeshPhysicalMaterial({ color, roughness: .5, clearcoat: .3, envMapIntensity: .5 });
  const b = new THREE.Mesh(new THREE.CapsuleGeometry(h * .23, h * .34, 8, 24), m); b.position.y = h * .4; G.add(b);
  const a = new THREE.Mesh(new THREE.SphereGeometry(h * .19, 32, 24), m); a.position.y = h * .92; G.add(a); G.mat = m; return G;
}
// كرت ريل 3D (جوال صغير بشاشة ونص)
export function reelCard3D(ctx, label = 'Reel', w = 1.25, accent = '#D97757') {
  const { THREE } = ctx, h = w * 1.78, G = new THREE.Group(), c = cv(512, 912), g = c.getContext('2d');
  const r = g.createLinearGradient(0, 0, 0, 912); r.addColorStop(0, accent); r.addColorStop(1, '#3A2A24'); g.fillStyle = r; g.fillRect(0, 0, 512, 912);
  g.fillStyle = '#FFFFFF'; g.beginPath(); g.moveTo(205, 345); g.lineTo(205, 515); g.lineTo(335, 430); g.closePath(); g.fill();
  ctx.text(g, label, 256, 690, { family: 'display', size: 84, color: '#FFFFFF', maxWidth: 450 });
  const body = new THREE.Mesh(extr(THREE, roundedShape(THREE, w, h, w * .12), w * .06, w * .015), new THREE.MeshPhysicalMaterial({ color: '#1C1A19', roughness: .35, metalness: .3, envMapIntensity: .7 })); G.add(body);
  const scr = new THREE.Mesh(new THREE.ShapeGeometry(roundedShape(THREE, w * .9, h * .93, w * .08), 16), new THREE.MeshBasicMaterial({ map: tex(THREE, c), toneMapped: false }));
  const P = scr.geometry.attributes.position, U = scr.geometry.attributes.uv; for (let i = 0; i < P.count; i++) U.setXY(i, P.getX(i) / (w * .9) + .5, P.getY(i) / (h * .93) + .5);
  scr.position.z = w * .05; G.add(scr); return G;
}
// عمود بيانات 3D: الأصل على الأرض، G.set(h)، و G.top لمكان الرقم
export function bar3D(ctx, color = '#D97757', w = 1.5, d = 1) {
  const { THREE } = ctx, G = new THREE.Group(), m = new THREE.Mesh(new ctx.RoundedBoxGeometry(w, 1, d, 4, .07), new THREE.MeshPhysicalMaterial({ color, roughness: .32, clearcoat: .6, envMapIntensity: .6 }));
  G.add(m); G.top = new THREE.Object3D(); G.add(G.top); G.set = h => { m.scale.y = Math.max(.001, h); m.position.y = h / 2; G.top.position.y = h; }; G.set(.01); return G;
}
// عدّاد حلقة 3D: G.set(0..1)
export function ringTimer3D(ctx, R = 1.3) {
  const { THREE } = ctx, G = new THREE.Group();
  G.add(new THREE.Mesh(new THREE.TorusGeometry(R, R * .1, 20, 128), new THREE.MeshStandardMaterial({ color: '#2B2826', roughness: .7 })));
  const m = new THREE.MeshPhysicalMaterial({ color: '#D97757', emissive: '#D97757', emissiveIntensity: .25, roughness: .3 }); let cur = null;
  const arcs = Array.from({ length: 61 }, (_, i) => { if (!i) return null; const a = new THREE.Mesh(new THREE.TorusGeometry(R, R * .125, 20, 96, i / 60 * Math.PI * 2), m); a.rotation.z = Math.PI / 2; a.scale.x = -1; a.visible = false; G.add(a); return a; });
  G.set = k => { const i = Math.round(Math.max(0, Math.min(1, k)) * 60); if (cur) cur.visible = false; cur = arcs[i]; if (cur) cur.visible = true; }; return G;
}
// دورق تجارب 3D بسائل
export function flask3D(ctx, color = '#D97757', s = 1) {
  const { THREE } = ctx, G = new THREE.Group(), V = a => a.map(p => new THREE.Vector2(p[0] * s, p[1] * s));
  const glass = new THREE.Mesh(new THREE.LatheGeometry(V([[.01, 0], [.95, 0], [1.05, .1], [.35, 1.55], [.35, 2.3], [.45, 2.38], [.3, 2.38], [.27, 2.3], [.27, 1.55], [.95, .12], [.01, .08]]), 96),
    new THREE.MeshPhysicalMaterial({ color: '#FFFFFF', roughness: .06, transparent: true, opacity: .26, envMapIntensity: 1.6, side: THREE.DoubleSide, depthWrite: false }));
  const liq = new THREE.Mesh(new THREE.LatheGeometry(V([[.01, .08], [.93, .08], [.98, .14], [.56, .92], [.01, .92]]), 96), new THREE.MeshPhysicalMaterial({ color, emissive: color, emissiveIntensity: .25, roughness: .25, clearcoat: .7 }));
  G.add(liq, glass); return G;
}
// علامة حفظ 3D
export function bookmark3D(ctx, color = '#D97757', s = 1) {
  const { THREE } = ctx, h = new THREE.Shape(), w = .75 * s, H = 1.05 * s; h.moveTo(-w, H); h.lineTo(w, H); h.lineTo(w, -H); h.lineTo(0, -H * .42); h.lineTo(-w, -H); h.closePath();
  const G = new THREE.Group(); G.add(new THREE.Mesh(extr(THREE, h, .24 * s, .05 * s), new THREE.MeshPhysicalMaterial({ color, roughness: .3, clearcoat: .8, envMapIntensity: .6 }))); return G;
}
// سهم 3D يشير لتحت (دوّره للاتجاه اللي تبيه)
export function arrow3D(ctx, color = '#D97757', s = 1) {
  const { THREE } = ctx, a = new THREE.Shape(); a.moveTo(-.35 * s, 1 * s); a.lineTo(.35 * s, 1 * s); a.lineTo(.35 * s, -.1 * s); a.lineTo(.8 * s, -.1 * s); a.lineTo(0, -1 * s); a.lineTo(-.8 * s, -.1 * s); a.lineTo(-.35 * s, -.1 * s); a.closePath();
  const G = new THREE.Group(); G.add(new THREE.Mesh(extr(THREE, a, .3 * s, .05 * s), new THREE.MeshPhysicalMaterial({ color, roughness: .3, clearcoat: .7, envMapIntensity: .6 }))); return G;
}
