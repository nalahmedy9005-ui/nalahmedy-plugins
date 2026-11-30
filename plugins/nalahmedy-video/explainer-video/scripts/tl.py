from nv_env import WORK, SRC, native
# timeline layout shared by all builders (frames @30)
import json
E = json.load(open(WORK + '/edl.json'))
for e in E:
    if e['name'] == 'BTS': e['fin'] = [x for x in E if x['name'] == 'END'][0]['fout']
T = 0
for e in E:
    e['tl0'] = T; e['tl1'] = T + e['fout'] - e['fin']; T = e['tl1']
TOTAL = T
SHRINK_SRC = round(26.95 * 30)          # cam1 src frame where the cam shrinks into the box
SHRINK_TL = SHRINK_SRC - E[0]['fin']
SHRINK_LEN = 18
def to_tl(cam, src_s):
    f = src_s * 30
    for e in E:
        if e['cam'] == cam and e['fin'] <= f < e['fout']:
            return (e['tl0'] + f - e['fin']) / 30, e
    return None, None
def mode_at(tl_f):
    for e in E:
        if e['tl0'] <= tl_f < e['tl1']:
            if e['mode'] == 'intro': return 'full' if tl_f < SHRINK_TL + SHRINK_LEN else 'box'
            return e['mode']
    return 'full'
if __name__ == '__main__':
    for e in E: print(e)
    print('TOTAL', TOTAL, TOTAL / 30 / 60, 'shrink tl', SHRINK_TL)
