// set.js — the 3D film set for «أخطاء الفيديو بالذكاء الاصطناعي»
// cup on a pedestal in a dark cove, a cinema camera on a tripod, a clapperboard that rides the camera,
// 10 clutter objects, and three light rigs (flat / studio / golden) that blend by weight.
export const PAL = { bg: '#141414', ink: '#F1ECE1', beige: '#E6DED0', acc: '#D97757', clay: '#B85F42', hi: '#EBA98F', mut: '#9A938A', dark: '#2A2725' };

const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };

function goboTexture(THREE) {           // window blinds projected by the golden spot
  const c = cv(512, 512), g = c.getContext('2d');
  g.fillStyle = '#000'; g.fillRect(0, 0, 512, 512);
  g.filter = 'blur(9px)'; g.fillStyle = '#fff';
  for (let i = 0; i < 7; i++) g.fillRect(40 + i * 64, 30, 36, 452);
  g.filter = 'none';
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function softTexture(THREE) {
  const c = cv(128, 128), g = c.getContext('2d'), r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.45, 'rgba(255,255,255,.35)'); r.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = r; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c);
}
function stripesTexture(THREE) {         // clapper sticks
  const c = cv(1024, 128), g = c.getContext('2d');
  g.fillStyle = PAL.ink; g.fillRect(0, 0, 1024, 128);
  for (let i = -2; i < 14; i++) { g.fillStyle = i % 3 === 0 ? PAL.acc : '#161514'; g.beginPath(); g.moveTo(i * 96, 0); g.lineTo(i * 96 + 48, 0); g.lineTo(i * 96 + 48 - 60, 128); g.lineTo(i * 96 - 60, 128); g.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
// slate face: big «الغلط الأول» + number seal + chalk grid
function slateTexture(ctx, THREE, word, n) {
  const c = cv(1300, 950), g = c.getContext('2d');
  g.fillStyle = '#1A1918'; g.fillRect(0, 0, 1300, 950);
  g.strokeStyle = 'rgba(241,236,225,.55)'; g.lineWidth = 5;
  g.strokeRect(40, 40, 1220, 870);
  g.beginPath(); g.moveTo(40, 690); g.lineTo(1260, 690); g.moveTo(650, 690); g.lineTo(650, 910); g.stroke();
  ctx.text(g, 'الغلط', 860, 330, { family: 'display', size: 250, color: PAL.ink });
  ctx.text(g, word, 860, 590, { family: 'display', size: 230, color: PAL.acc });
  g.fillStyle = PAL.acc; g.beginPath(); g.arc(300, 380, 190, 0, 6.2832); g.fill();
  g.strokeStyle = '#FFFFFF'; g.lineWidth = 10; g.stroke();
  ctx.text(g, String(n), 300, 465, { family: 'num', weight: 900, size: 260, color: '#FFFFFF', dir: 'ltr' });
  ctx.text(g, 'SCENE 0' + n, 1150, 820, { family: 'num', weight: 700, size: 58, color: PAL.mut, dir: 'ltr', align: 'right' });
  ctx.text(g, 'TAKE 1', 150, 820, { family: 'num', weight: 700, size: 58, color: PAL.mut, dir: 'ltr', align: 'left' });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

export function buildSet(ctx) {
  const { THREE } = ctx, R = ctx.renderer();
  R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
  const st = ctx.stage3D({ fov: 30, camera: [0, 1.35, 7.2], lookAt: [0, .8, 0], env: 'room', tone: 'neutral', exposure: .9,
    bloom: { strength: .4, radius: .45, threshold: 4 }, samples: 4 });
  const S = { st, THREE };
  const std = (color, o = {}) => new THREE.MeshStandardMaterial(Object.assign({ color, roughness: .6, metalness: 0 }, o));
  const world = S.world = new THREE.Group(); st.add(world);

  // cove: floor + curved wall
  const cove = new THREE.Group(); world.add(cove);
  const coveMat = std('#161413', { roughness: .96, envMapIntensity: .08, side: THREE.DoubleSide }); S.coveMat = coveMat;
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 40), coveMat); floor.rotation.x = -Math.PI / 2; floor.position.z = 8; floor.receiveShadow = true; cove.add(floor);
  const bend = new THREE.Mesh(new THREE.CylinderGeometry(4, 4, 60, 48, 1, true, Math.PI, Math.PI / 2), coveMat);
  bend.rotation.z = Math.PI / 2; bend.position.set(0, 4, -12); bend.receiveShadow = true; cove.add(bend);
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(60, 40), coveMat); wall.position.set(0, 24, -16); wall.receiveShadow = true; cove.add(wall);

  // pedestal + glowing brand ring
  const ped = new THREE.Mesh(new THREE.CylinderGeometry(1.3, 1.36, .5, 96), std('#262321', { roughness: .78, metalness: 0, envMapIntensity: .25 }));
  ped.position.y = .25; ped.castShadow = true; ped.receiveShadow = true; world.add(ped);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(1.31, .018, 8, 160), new THREE.MeshBasicMaterial({ color: new THREE.Color(PAL.acc).multiplyScalar(4) }));
  ring.rotation.x = Math.PI / 2; ring.position.y = .5; world.add(ring); S.ring = ring;

  // cup + saucer
  const cream = new THREE.MeshPhysicalMaterial({ color: PAL.ink, roughness: .22, clearcoat: .7, clearcoatRoughness: .15, envMapIntensity: .8 }); S.cream = cream;
  const hero = S.hero = new THREE.Group(); hero.position.y = .5; world.add(hero);
  const V = (a) => a.map(p => new THREE.Vector2(p[0], p[1]));
  const saucer = new THREE.Mesh(new THREE.LatheGeometry(V([[0, 0], [.72, 0], [.97, .07], [1.02, .12], [.99, .135], [.92, .095], [.52, .065], [0, .065]]), 96), cream);
  saucer.castShadow = true; saucer.receiveShadow = true; hero.add(saucer);
  const cup = S.cup = new THREE.Group(); cup.position.y = .065; hero.add(cup);
  const body = new THREE.Mesh(new THREE.LatheGeometry(V([[0, 0], [.40, 0], [.45, .04], [.49, .3], [.55, .75], [.60, 1.1], [.615, 1.13], [.60, 1.15], [.57, 1.13], [.535, .8], [.47, .25], [0, .12]]), 96), cream);
  body.castShadow = true; body.receiveShadow = true; cup.add(body);
  const band = new THREE.Mesh(new THREE.CylinderGeometry(.562, .545, .13, 96, 1, true), std(PAL.acc, { roughness: .35, side: THREE.DoubleSide }));
  band.position.y = .72; cup.add(band);
  const coffee = new THREE.Mesh(new THREE.CircleGeometry(.545, 64), new THREE.MeshPhysicalMaterial({ color: '#3A2316', roughness: .12, clearcoat: 1 }));
  coffee.rotation.x = -Math.PI / 2; coffee.position.y = 1.0; cup.add(coffee);
  const handle = new THREE.Mesh(new THREE.TorusGeometry(.27, .065, 20, 64, Math.PI * 1.15), cream);
  handle.rotation.z = -Math.PI * 1.15 / 2; handle.position.set(.56, .6, 0); handle.castShadow = true; cup.add(handle); S.handle = handle;
  S.handleTip = new THREE.Object3D(); S.handleTip.position.set(.86, .6, 0); cup.add(S.handleTip);

  // steam (sprites — analytic loop)
  const soft = softTexture(THREE); S.steam = [];
  for (let i = 0; i < 26; i++) { const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: soft, color: '#FFF3E4', transparent: true, opacity: 0, depthWrite: false }));
    hero.add(m); S.steam.push({ m, ph: i / 26, sx: ctx.hash01(i, 1) - .5, sd: ctx.hash01(i, 2) }); }

  // cinema camera on a tripod (the «tool»)
  const tool = S.tool = new THREE.Group(); world.add(tool);
  const metal = std('#2E2B29', { roughness: .38, metalness: .55, envMapIntensity: 1 }), black = std('#121110', { roughness: .5, metalness: .3 });
  const head = new THREE.Group(); head.position.y = 1.55; tool.add(head);
  const cb = new THREE.Mesh(new ctx.RoundedBoxGeometry(.62, .55, .95, 4, .06), metal); cb.castShadow = true; head.add(cb);
  const lens = new THREE.Mesh(new THREE.CylinderGeometry(.2, .22, .62, 48), black); lens.rotation.x = Math.PI / 2; lens.position.z = -.78; head.add(lens);
  const fr = new THREE.Mesh(new THREE.CylinderGeometry(.225, .225, .1, 48), std(PAL.acc, { roughness: .4 })); fr.rotation.x = Math.PI / 2; fr.position.z = -.7; head.add(fr);
  const glass = new THREE.Mesh(new THREE.CircleGeometry(.17, 48), new THREE.MeshPhysicalMaterial({ color: '#0B1418', roughness: .02, metalness: .2, clearcoat: 1, envMapIntensity: 2.5 }));
  glass.position.z = -1.095; glass.rotation.y = Math.PI; head.add(glass);
  const mb = new THREE.Mesh(new THREE.CylinderGeometry(.42, .26, .3, 4, 1, true), black); mb.rotation.x = -Math.PI / 2; mb.rotation.y = Math.PI / 4; mb.position.z = -1.2; head.add(mb);
  const hd = new THREE.Mesh(new THREE.TorusGeometry(.2, .035, 10, 32, Math.PI), black); hd.position.set(0, .3, 0); head.add(hd);
  const mon = new THREE.Mesh(new ctx.RoundedBoxGeometry(.04, .3, .44, 2, .015), black); mon.position.set(-.4, .1, -.05); head.add(mon);
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(.38, .25), new THREE.MeshBasicMaterial({ color: new THREE.Color(PAL.acc).multiplyScalar(1.1) }));
  scr.rotation.y = -Math.PI / 2; scr.position.set(-.425, .1, -.05); head.add(scr);
  const rec = new THREE.Mesh(new THREE.SphereGeometry(.03, 12, 12), new THREE.MeshBasicMaterial({ color: new THREE.Color(PAL.acc).multiplyScalar(3) })); rec.position.set(.2, .29, -.4); head.add(rec); S.recLed = rec;
  for (let i = 0; i < 3; i++) { const a = i * 2.094 + .5, leg = new THREE.Mesh(new THREE.CylinderGeometry(.025, .02, 1.62, 10), metal);
    leg.position.set(Math.cos(a) * .32, .74, Math.sin(a) * .32); leg.rotation.set(Math.sin(a) * .42, 0, -Math.cos(a) * .42); leg.castShadow = true; tool.add(leg); }
  tool.position.set(2.45, 0, 1.75); tool.rotation.y = Math.atan2(2.45, 1.75);

  // clutter: 10 objects for «عشر أشياء»
  const sh = new THREE.Shape(); for (let i = 0; i < 10; i++) { const r = i % 2 ? .16 : .38, a = i * Math.PI / 5 + Math.PI / 2; i ? sh.lineTo(Math.cos(a) * r, Math.sin(a) * r) : sh.moveTo(Math.cos(a) * r, Math.sin(a) * r); }
  const G = [() => new THREE.SphereGeometry(.34, 40, 24), () => new ctx.RoundedBoxGeometry(.6, .6, .6, 3, .08), () => new THREE.TorusGeometry(.3, .11, 20, 48),
    () => new THREE.ConeGeometry(.34, .8, 40), () => new THREE.ExtrudeGeometry(sh, { depth: .16, bevelEnabled: true, bevelSize: .03, bevelThickness: .03 }), () => new THREE.TorusKnotGeometry(.24, .075, 96, 12),
    () => new THREE.IcosahedronGeometry(.38, 0), () => new THREE.CapsuleGeometry(.18, .5, 8, 24), () => new THREE.OctahedronGeometry(.4), () => new THREE.CylinderGeometry(.27, .27, .62, 40)];
  const COLS = [PAL.acc, PAL.beige, PAL.clay, PAL.ink, '#3A3633', PAL.hi, PAL.acc, PAL.beige, PAL.clay, '#3A3633'];
  const REST = [[-.95, 1.85, .9], [.8, 1.75, 1.1], [-1.55, .32, 1.6], [1.55, .4, .2], [.15, 2.3, 1.45], [-.25, 1.15, 1.25], [1.75, .4, 2.0], [-1.85, .4, .1], [.6, .82, 1.55], [-.7, .82, 1.75]];
  S.clutter = G.map((f, i) => { const m = new THREE.Mesh(f(), new THREE.MeshPhysicalMaterial({ color: COLS[i], roughness: .3, clearcoat: .4, envMapIntensity: .7 }));
    m.castShadow = true; m.visible = false; world.add(m); return { m, rest: REST[i], spin: [ctx.hash01(i, 5) * 6, ctx.hash01(i, 6) * 6, ctx.hash01(i, 7) * 6] }; });

  // lights
  const amb = S.amb = new THREE.AmbientLight('#FFFFFF', 0); st.add(amb);
  const key = S.key = new THREE.DirectionalLight('#FFF4E8', 2.2); key.position.set(-4, 6.5, 5); key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, near: 1, far: 25 }); key.shadow.radius = 6; key.shadow.bias = -.0004; st.add(key);
  const rim = S.rim = new THREE.SpotLight('#FFFFFF', 30, 0, .5, .7, 0); rim.position.set(3, 4.5, -5); rim.target = hero; st.add(rim);
  const gold = S.gold = new THREE.SpotLight('#FFC27A', 0, 0, .42, .55, 0); gold.position.set(5.2, 2.8, 4.2); gold.target = hero;
  gold.castShadow = true; gold.shadow.mapSize.set(2048, 2048); gold.shadow.radius = 10; gold.shadow.bias = -.0004; gold.map = goboTexture(THREE); st.add(gold);
  const goldRim = S.goldRim = new THREE.SpotLight('#FF9A4D', 0, 0, .5, .8, 0); goldRim.position.set(-3, 3.2, -4.5); goldRim.target = hero; st.add(goldRim);
  const warmWall = S.warmWall = new THREE.PointLight('#D97757', 0, 0, 0); warmWall.position.set(0, 3, -9); st.add(warmWall);

  // clapperboard — rides the camera
  st.scene.add(st.camera);
  const clap = S.clap = new THREE.Group(); clap.visible = false; st.camera.add(clap);
  const inner = S.clapInner = new THREE.Group(); clap.add(inner);
  const slateMats = ['الأول', 'الثاني', 'الثالث'].map((w, i) => new THREE.MeshBasicMaterial({ map: slateTexture(ctx, THREE, w, i + 1) }));
  S.slateMats = slateMats;
  const slate = new THREE.Mesh(new ctx.RoundedBoxGeometry(2.6, 1.9, .08, 3, .03), std('#141312', { roughness: .7 })); inner.add(slate);
  const face = S.slateFace = new THREE.Mesh(new THREE.PlaneGeometry(2.5, 1.8), slateMats[0]); face.position.z = .045; inner.add(face);
  const stM = new THREE.MeshStandardMaterial({ map: stripesTexture(THREE), roughness: .5 });
  const fixed = new THREE.Mesh(new THREE.BoxGeometry(2.6, .3, .09), stM); fixed.position.y = 1.12; inner.add(fixed);
  const hinge = S.hinge = new THREE.Group(); hinge.position.set(-1.3, 1.29, 0); inner.add(hinge);
  const stick = new THREE.Mesh(new THREE.BoxGeometry(2.6, .3, .09), stM); stick.position.set(1.3, .15, 0); hinge.add(stick);
  const keyC = new THREE.DirectionalLight('#FFFFFF', 1.6); keyC.position.set(-2, 3, 4); st.camera.add(keyC); keyC.target = clap; S.keyC = keyC;
  return S;
}

// ── per-frame helpers ─────────────────────────────────────────
const lerp = (a, b, k) => a + (b - a) * k;
export const lerp3 = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
export function orbitPose(az, el, dist, tg) { return { pos: [tg[0] + dist * Math.cos(el) * Math.sin(az), tg[1] + dist * Math.sin(el), tg[2] + dist * Math.cos(el) * Math.cos(az)], tgt: tg }; }

// light rig weights: flat (cheap/unlit), gold (golden soft), studio otherwise
export function setLights(S, { flat = 0, gold = 0, warm = 0 }) {
  const studio = 1 - flat;
  S.amb.intensity = lerp(.02, 1.1, flat);
  S.key.intensity = 1.5 * studio * (1 - .55 * gold);
  S.key.color.set(gold > .5 ? '#FFE6CC' : '#FFF4E8');
  S.rim.intensity = 6 * studio * (1 - gold);
  S.gold.intensity = 5 * gold * studio; S.goldRim.intensity = 6 * gold * studio;
  S.warmWall.intensity = .8 * Math.max(gold, warm * .6) * studio;
  S.st.scene.environmentIntensity = lerp(.45, .2, flat) * (1 - .6 * gold);
  S.cream.envMapIntensity = lerp(.6, .15, flat);
}
export function setCam(S, pose, roll = 0, fov = 30) {
  const c = S.st.camera; c.position.set(...pose.pos); c.up.set(Math.sin(roll), Math.cos(roll), 0); c.lookAt(...pose.tgt);
  if (c.fov !== fov) { c.fov = fov; c.updateProjectionMatrix(); }
}
export function project(S, obj, W = 1080, H = 1920) {
  const v = new S.THREE.Vector3(); obj.getWorldPosition(v); v.project(S.st.camera); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H];
}
export function steam(S, t, k) {
  S.steam.forEach(s => { const life = 2.4, p = ((t / life + s.ph) % 1 + 1) % 1, y = 1.25 + p * 1.6;
    s.m.position.set(s.sx * .5 + .14 * Math.sin(t * 1.3 + s.ph * 9) * p, y, (s.sd - .5) * .3);
    const sc = .2 + p * .55; s.m.scale.set(sc, sc * 1.4, 1);
    s.m.material.opacity = k * .075 * Math.sin(p * Math.PI) * (.6 + .4 * s.sd); s.m.visible = k > 0; });
}
