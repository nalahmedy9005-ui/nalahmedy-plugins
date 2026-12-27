#!/usr/bin/env python3
"""اختبارات سريعة بلا رندر ولا تفريغ: python test_voice.py"""
import json, os, pathlib, sys, tempfile, unittest
os.environ['NV_LEDGER'] = os.path.join(tempfile.mkdtemp(), 'ledger.json')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import directions as D, voiceover as V
TXT = 'كم ساعة تضيع عليك في المونتاج؟\nخلني أشرح لك طريقة أسهل بثلاث خطوات.\nأولاً، سجّل صوتك فقط، بدون كاميرا.\nثانياً، البلجن يحلل كلامك كلمة كلمة.\nثالثاً، السبورة تكتب وترسم مع صوتك.\nوقبل التصدير، يفحص الصوت والتزامن تلقائياً.\nوالنتيجة، فيديو جاهز بدون ما تظهر على الشاشة.'
class Ledger(unittest.TestCase):
    def setUp(self): pathlib.Path(os.environ['NV_LEDGER']).unlink(missing_ok=True)
    def test_ten_videos_no_repeat(self):
        got = []
        for i in range(9): k, v, _ = D.pick('عميل أ', TXT, {}, None, f'v{i}'); got.append(k); D.record('عميل أ', f'v{i}', k, v)
        self.assertEqual(len(set(got)), 9)                                     # 9 اتجاهات ما تحتاج مواد = 9 فيديوهات بلا تكرار
        k, v, _ = D.pick('عميل أ', TXT, {}, None, 'v9'); self.assertEqual(k, got[0])    # بعدها الأقدم
        if len(D.DIRECTIONS[k]['variants']) > 1: self.assertNotEqual(v, D.history('عميل أ')[0]['variant'])
        for i in range(9, 14): D.record('عميل أ', f'v{i}', got[i % 9])
        self.assertEqual(len(D.history('عميل أ')), 10)
    def test_projects_independent(self):
        D.record('مشروع ب', 'x', 'سبورة'); self.assertEqual(D.history('مشروع ج'), [])
    def test_rerender_keeps_direction(self):
        D.record('مشروع د', 'x', '3d', 'orbit'); self.assertEqual(D.pick('مشروع د', TXT, {}, None, 'x')[0], '3d-motion')
    def test_needs(self):
        self.assertNotIn('product-animation', D.eligible({})); self.assertIn('product-animation', D.eligible({'product': {'features': ['x']}}))
    def test_brand_isolation(self):
        tmp = tempfile.mkdtemp(); home = os.path.join(tmp, 'home', 'brand.json'); os.makedirs(os.path.dirname(home)); work = os.path.join(tmp, 'mine')
        pathlib.Path(home).write_text(json.dumps({'name': 'صاحب', 'palette': {'bg': '#111111'}, 'projects': ['me-']}), encoding='utf-8')
        old = {k: os.environ.pop(k, None) for k in ('NV_HOME_BRAND', 'NV_BRAND_FILE')}; os.environ['NV_HOME_BRAND'] = home
        try:
            self.assertEqual(D.brand_for('مقهى', None, work), 'neutral')
            self.assertEqual(D.brand_for('me-youtube', None, work)['name'], 'صاحب')
            b = {'name': 'مقهى', 'palette': {}}; D.brand_for('مقهى', b); self.assertEqual(D.brand_for('مقهى', None, work), b)
            self.assertEqual(D.brand_for('مقهى 2', None, work), 'neutral')
            self.assertRaises(SystemExit, D.brand_for, 'مقهى 2', 'naif', work)
        finally:
            os.environ.pop('NV_HOME_BRAND')
            for k, v in old.items():
                if v is not None: os.environ[k] = v
    def test_corrupt_ledger_kept(self):
        p = os.environ['NV_LEDGER']; pathlib.Path(p).write_text('{bad', encoding='utf-8'); self.assertEqual(D.history('q'), [])
        self.assertTrue([f for f in os.listdir(os.path.dirname(p)) if '.bad-' in f])
class Voice(unittest.TestCase):
    def setUp(self): self.w = V.synth_words(TXT); self.total = self.w[-1]['e'] + 1.8
    def test_beats_keep_every_word(self):
        self.assertEqual([x['w'] for b in V.beats(self.w) for x in b], [x['w'] for x in self.w])
    def test_board(self):
        for por in (True, False):
            sc, cues, vo, caps, m = V.plan(self.w, self.total, {'_por': por}, 'live-whiteboard', 'white')
            self.assertGreaterEqual(m['hold_min'], V.HOLD - .05); self.assertLessEqual(m['pen_late_max'], .6)
            nums = [i['num']['text'] for s in sc for i in s['params']['items'] if 'num' in i]; self.assertEqual(nums, ['1', '2', '3'])
            for a, b in zip(sc, sc[1:]): self.assertAlmostEqual(a['end'], b['start'], 2)
            shown = {i for i in caps}; self.assertTrue(shown)                     # الجمل اللي ما انكتبت لها كابشن
            for s in sc:                                                         # القلم ما يكتب شيئين بنفس اللحظة
                ops = sorted((q['at'], q['at'] + q['dur']) for i in s['params']['items'] for q in i['words'] + [i[k] for k in ('num', 'icon', 'deco', 'arrow') if k in i])
                for x, y in zip(ops, ops[1:]): self.assertLessEqual(x[1], y[0] + .03)
    def test_all_directions_plan(self):
        for k, d in D.DIRECTIONS.items():
            for v in d['variants']:
                sc, cues, *_ = V.plan(self.w, self.total, {'_por': True}, k, v); self.assertEqual(sc[0]['start'], 0); self.assertAlmostEqual(sc[-1]['end'], self.total, 2); json.dumps(sc)
                self.assertTrue(all(c['at'] >= 0 for c in cues))
    def test_every_beat_once_any_length(self):
        L = TXT.split('\n')
        for n in range(1, len(L) + 1):
            w = V.synth_words('\n'.join(L[-n:])); T = w[-1]['e'] + .3; nb = {k: len(V.plan(w, T, {'_por': True}, k, 'x')[2]) for k in D.DIRECTIONS}
            for k in D.DIRECTIONS:
                sc = V.plan(w, T, {'_por': True}, k, D.DIRECTIONS[k]['variants'][0])[0]
                self.assertEqual([i for s in sc for i in s['beats']], list(range(nb[k])), k); self.assertTrue(all(s['end'] > s['start'] for s in sc)); self.assertTrue(all(abs(a['end'] - b['start']) < .01 for a, b in zip(sc, sc[1:])))
    def test_first_word_opens_board(self):
        w = V.synth_words('السبورة الحية، القلم يكتب ويرسم مع كل كلمة تقولها.'); p = V.plan(w, w[-1]['e'] + 1.8, {'_por': True}, 'live-whiteboard', 'white')[0][0]['params']; self.assertEqual(p['items'][0]['words'][0]['w'], 'السبورة')
    def test_align_script(self):
        heard = [dict(x) for x in self.w]; heard[4]['w'] = 'مونتج'; out = V.align_script(TXT, heard); self.assertEqual(len(out), len(self.w)); self.assertTrue(all(b['s'] > a['s'] for a, b in zip(out, out[1:])))
        self.assertRaises(SystemExit, V.align_script, 'نص مختلف تماما عن الصوت المسجل هنا', heard)
    def test_punctuation_token(self): self.assertEqual(V.load_words([{'w': 'المونتاج', 's': 0, 'e': 1}, {'w': '؟', 's': 1, 'e': 1.1}])[0]['w'], 'المونتاج؟')
    def test_negation_not_cut(self):
        ws = V.synth_words('والنتيجة فيديو احترافي كامل بدون ما تظهر وجهك على الشاشة أبدا'); p = [w['w'] for w in V.phrase(ws)]; self.assertFalse(p[0] in ('ما', 'تظهر', 'وجهك'))
    def test_short_and_edge(self):
        for t in ('مرحبا', 'هل تعرف؟', 'كلمة ' * 60): w = V.synth_words(t); V.plan(w, w[-1]['e'] + 1.8, {'_por': True}, 'live-whiteboard', 'chalk'); V.plan(w, w[-1]['e'] + 1.8, {'_por': False}, 'kinetic-typography', 'stack')
    def test_last_board_holds_without_tail_silence(self):
        for tail in (0, .3, .9):                                              # صوت ينتهي مع آخر كلمة تقريبًا: المشهد يتمدد لين تنقرا الجملة
            for por in (True, False):
                b = {'_por': por}; t = V.fit_total(self.w, self.w[-1]['e'] + tail, b, 'live-whiteboard', 'white'); m = V.plan(self.w, t, b, 'live-whiteboard', 'white')[4]
                self.assertGreaterEqual(m['holds'][-1], V.HOLD)
        t = self.w[-1]['e'] + 6; self.assertEqual(V.fit_total(self.w, t, {'_por': True}, 'live-whiteboard', 'white'), t)      # ما يغيّر المدة لو كافية
if __name__ == '__main__': unittest.main()
