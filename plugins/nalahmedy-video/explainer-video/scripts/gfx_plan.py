from nv_env import WORK, SRC, native
import os
# graphics plan -> plugin kit jobs (rendered on a 2560x1440 canvas, then placed on the 4K frame)
import json, sys, subprocess, numpy as np, glob
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from tl import E, mode_at
CW, CH = 2560, 1440                 # kit canvas -> u = 1.333
ICON = WORK + '/icons/'
G = []
def add(name, t, dur, place, **o):
    G.append(dict(name=name, t=t, dur=dur, place=place, o=dict(name=name, dur=dur, **o)))
# --- app icons (right column centre, or left side in full-cam intro)
add('i_claude1', 13.6, 3.0, (760, 900), type='icon', image=ICON + 'claude.png', label='Claude', size=260)
add('i_lens', 27.3, 2.3, (3422, 700), type='icon', image=ICON + 'lensstudio.png', label='Lens Studio', size=260)
add('i_snap', 29.7, 3.0, (3422, 700), type='icon', image=ICON + 'snapchat.png', label='سناب شات', size=260)
add('i_google', 63.4, 3.0, (3422, 700), type='icon', image=ICON + 'google.png', label='Google', size=260)
add('i_claude2', 122.9, 3.2, (3422, 700), type='icon', image=ICON + 'claude.png', label='Claude Code', size=260)
add('i_chrome', 1072.4, 3.0, (3422, 700), type='icon', image=ICON + 'chrome.png', label='Google Chrome', size=260)
# --- chapter pills (right column top)
for n, t, s in [('ch1', 26.0, 'تحميل Lens Studio'), ('ch2', 116.4, 'كلود يصمم العدسة'), ('ch3', 294.0, 'أرباح العدسات'),
                ('ch4', 603.5, 'كلود يشتغل'), ('ch5', 806.5, 'تجربة العدسة'), ('ch6', 1047.6, 'نشر العدسة')]:
    add(n, t, 5.0, 'chapter', type='lower', text=s, size=52, side='r', y=.1)
# --- small pill for the model choice
add('p_opus', 131.6, 4.0, 'chapter2', type='lower', text='Opus 5.5 · High', size=46, side='r', y=.1)
# --- info cards (placed over the quietest part of the screen card)
add('k_compare', 320.5, 7.0, 'free', type='compare', left=dict(name='Top Performer', items=['الانتشار', '15 ألف خلال 90 يوم']),
    right=dict(name='Lens+ Payouts', items=['اشتراكات Lens Plus', 'مشترك عن طريق عدستك']), rows=['الربح من', 'الشرط'], win=[None, None])
add('k_15k', 452.0, 6.0, 'free', type='stat', value=15000, label='شخص يستخدم عدستك', sub='خلال 90 يوم بس')
add('k_4m', 591.5, 6.0, 'free', type='stat', value=4000000, label='استخدام لعدسة قديمة', sub='بس انتشرت بعد الـ90 يوم')
add('k_11', 662.4, 5.5, 'free', type='donut', value=11, label='الاستخدام الأسبوعي')
add('k_100', 691.3, 6.0, 'free', type='stat', value=100, prefix='$', label='رصيد مجاني', sub='Claude Code من المتصفح')
add('k_qr', 839.0, 9.0, 'free', type='features', items=['اضغط Preview', 'صوّر الباركود بالسناب', 'أضف حسابك في Lens Studio'], side='r', y=.36)
add('k_pub', 1088.0, 9.0, 'free', type='features', items=['Project Settings', 'اسم العدسة', 'Publish', 'Submit Lens'], side='r', y=.3)
add('k_tags', 1129.7, 5.5, 'free', type='stat', value=8, label='تاقات بالإنجليزي', sub='لازم تكتبها كلها')
# --- Claude replies (critter + bubble)
R = [('r1', 23.0, 'أبشر! بس المربع أحلى', '😎', 'happy', 'full'), ('r2', 118.0, 'موجود! 👋 تفضل', '🫡', 'happy', 'box'),
     ('r3', 308.3, 'الله يعافيك', '💪', 'happy', 'box'), ('r4', 472.6, 'تم! حددتها لك', '✅', 'happy', 'box'),
     ('r5', 605.6, 'خجلتني والله', '😳', 'shy', 'box'), ('r6', 887.4, 'الله يعافيك يا نايف', '🤝', 'happy', 'box'),
     ('r7', 917.4, 'القعود رايق مثلك', '😂', 'happy', 'box'), ('r8', 1055.6, 'تسلم يا نايف', '🧡', 'happy', 'box'),
     ('r9', 1367.4, 'العفو يا صديقي، نشوفكم!', '🧡', 'happy', 'full')]
for n, t, s, em, mood, m in R:
    add(n, t, 4.4, 'react_' + m, type='claude', text=s, emoji=em, mood=mood, corner='br' if m == 'box' else 'bl')
# --- CTA + behind the scenes
add('cta', 1276.0, 6.5, (930, 1150), type='cta', text='اشترك وفعّل الجرس', sub='لايك • شير • فجّر الفيديو', y=.5)
add('bts', 1363.8, 4.0, 'chapter', type='lower', text='كواليس', size=64, side='r', y=.1)
# ---------- placement of 'free' cards: quietest region of the screen card at that moment
CARD = (48, 48, 2995, 1685)
zoom = json.load(open(WORK + '/zoom.json'))
def screen_frame(t):
    for e in E:
        if e['tl0'] <= t * 30 < e['tl1']:
            src = (e['fin'] + t * 30 - e['tl0'] + 5) / 30
            p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{src:.3f}', '-i', f'{SRC}/screen{e["cam"]}.mkv', '-frames:v', '1', '-vf', 'scale=960:540,format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
            return np.frombuffer(p, np.uint8).reshape(540, 960).astype(float)
def place_free(g):
    im = screen_frame(g['t'] + g['dur'] / 2)
    gy, gx = np.gradient(im); ed = np.hypot(gx, gy)
    best = None
    for cx in np.linspace(0.22, 0.78, 8):
        for cy in np.linspace(0.3, 0.7, 5):
            # card footprint ~ 0.42 x 0.5 of the screen
            x0, x1 = int((cx - .21) * 960), int((cx + .21) * 960); y0, y1 = int((cy - .25) * 540), int((cy + .25) * 540)
            s = ed[max(0, y0):y1, max(0, x0):x1].mean()
            if best is None or s < best[0]: best = (s, cx, cy)
    _, cx, cy = best
    return (int(CARD[0] + cx * CARD[2]), int(CARD[1] + cy * CARD[3]))
import re
LRI, PDI = '⁦', '⁩'
def iso(v):
    if isinstance(v, str): return re.sub(r'([A-Za-z0-9$][A-Za-z0-9$+.·%\- ]*[A-Za-z0-9+%]|[A-Za-z0-9$+%])', lambda m: m.group(1).replace(' ', ' '), v) if re.search('[A-Za-z]', v) else v
    if isinstance(v, list): return [iso(x) for x in v]
    if isinstance(v, dict): return {k: iso(x) for k, x in v.items()}
    return v
SCALE = dict(stat=1.35, donut=1.35, compare=1.25, features=1.35, icon=1.3, claude=1.25, cta=1.6, lower=1.0)
jobs = []; plan = []
for g in G:
    o = dict(g['o'])
    for key in ('label', 'text', 'sub', 'items', 'left', 'right', 'rows'):
        if key in o and key != 'image': o[key] = iso(o[key])
    p = g['place']
    if p == 'free':
        X, Y = place_free(g); o['x'] = .5; o['y'] = .5 if o['type'] != 'features' else o.get('y', .3)
        if o['type'] == 'features': o['x'] = .5 + 0.45 * .5; X += 0
        anc, tgt = (CW // 2, CH // 2), (X, Y)
    elif p == 'chapter':   anc, tgt = (CW - 147, int(.1 * CH)), (3790, 120)
    elif p == 'chapter2':  anc, tgt = (CW - 147, int(.1 * CH)), (3790, 300)
    elif p == 'react_box': anc, tgt = (CW - 253, CH - 93), (3640, 1010)
    elif p == 'react_full': anc, tgt = (253, CH - 93), (560, 1560)
    else:
        o['x'] = .5; o['y'] = o.get('y', .5); anc, tgt = (CW // 2, int(o['y'] * CH)), p
    sc = SCALE.get(o['type'], 1.0)
    off = (int(tgt[0] - anc[0] * sc), int(tgt[1] - anc[1] * sc))
    jobs.append(o); plan.append(dict(name=g['name'], t=g['t'], dur=g['dur'], off=off, scale=sc, type=o['type']))
json.dump(dict(W=CW, H=CH, fps=30, overlays=jobs), open(WORK + '/gfx/jobs.json', 'w', encoding='utf-8'), ensure_ascii=False)
json.dump(plan, open(WORK + '/gfx/plan.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for q in plan: print(q['name'], q['t'], q['off'])
