// endc.js — follow end card: photo, name, «تابعني للمزيد من الشروحات», + button pressed by a cursor. No voice needed.
import { C, W, H, init, bg, Hd, Lt, T, ap, prog, fillRR, clamp, lerp, shadow, noShadow, cursor } from './lib.js';
import { back, okMark } from './obj3d.js';
MOTION.scene({ id: 'endc', async setup(ctx) { await init(); this.me = ctx.img('logo'); },
  draw(t, lt, ctx) {
    const X = ctx.X, CX = W / 2, press = 1.02;
    bg(ctx, X, t, { glow: .28, gy: 720 });
    const kP = back(prog(lt, .05, .4)); X.save(); X.translate(CX, 610); X.scale(kP, kP);
    X.shadowColor = C.acc; X.shadowBlur = 70; X.fillStyle = C.acc; X.beginPath(); X.arc(0, 0, 196, 0, 7); X.fill(); X.shadowBlur = 0;
    X.save(); X.beginPath(); X.arc(0, 0, 182, 0, 7); X.clip(); const m = this.me, s = 364 / Math.min(m.width, m.height); X.drawImage(m, -m.width * s / 2, -m.height * s / 2, m.width * s, m.height * s); X.restore(); X.restore();
    Hd(ctx, X, 'نايف الأحمدي', CX, 920, 104, { alpha: ap(lt, .2, .3) });
    Lt(ctx, X, '@nalahmedy', CX, 1000, 46, { weight: 700, color: C.acc, alpha: ap(lt, .3, .3) });
    Hd(ctx, X, 'تابعني للمزيد من الشروحات', CX, 1150, 72, { alpha: ap(lt, 1.02, .3), maxWidth: 880 });
    const kB = back(prog(lt, .3, .3)), done = lt > press, sq = 1 - .08 * Math.sin(clamp((lt - press) / .22) * Math.PI);
    if (kB > 0) { X.save(); X.translate(CX, 1320); X.scale(kB * sq, kB * sq); shadow(X, 44, 16, .5); fillRR(X, -230, -66, 460, 132, 66, done ? C.panel2 : C.acc, done ? C.acc : C.white, 5); noShadow(X);
      if (done) { okMark(X, 172, 0, 36, prog(lt, press, .25), C.acc); T(ctx, X, 'تمت المتابعة', -36, 16, 46, { color: C.ink }); }
      else { X.strokeStyle = C.white; X.lineWidth = 11; X.lineCap = 'round'; X.beginPath(); X.moveTo(120, -26); X.lineTo(120, 26); X.moveTo(94, 0); X.lineTo(146, 0); X.stroke(); T(ctx, X, 'متابعة', -30, 20, 58, { color: C.white, weight: 800 }); }
      X.restore(); }
    const kC = ap(lt, .5, .35), cx = lerp(800, 600, kC), cy = lerp(1520, 1345, kC);
    if (lt > .5) cursor(X, cx, cy, { scale: 1.5 });
  } });
