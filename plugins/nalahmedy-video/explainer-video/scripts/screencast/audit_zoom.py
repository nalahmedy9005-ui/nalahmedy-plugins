# Zoom audit for the screencast engine: reports every marked box/click/mouse outside the zoom window at the moment it shows.
# Usage: run from a folder whose ch.py exposes ALL = {name: chapter_fn}; each chapter has .cams .boxes .clicks .mice ._cam(t) .dur
import sys
sys.path.insert(0, '.')
import ch
Z = 0.5
bad = 0
for k, f in ch.ALL.items():
    c = f()
    c.cams.sort(key=lambda a: a[0])
    def view(t):
        cx, cy, z = c._cam(t)
        vw, vh = 1456 / z, 819 / z
        x0 = min(max(cx - vw / 2, 0), 1456 - vw); y0 = min(max(cy - vh / 2, 0), 819 - vh)
        return x0, y0, x0 + vw, y0 + vh, z
    for a, b, x, y, w, h in c.boxes:
        for t in (a, a + 0.3):
            v = view(t)
            if x < v[0] - 1 or y < v[1] - 1 or x + w > v[2] + 1 or y + h > v[3] + 1:
                print(f'{k} BOX outside t={t:.2f} box=({x},{y},{w},{h}) view=({v[0]:.0f},{v[1]:.0f},{v[2]:.0f},{v[3]:.0f}) z={v[4]:.2f}'); bad += 1; break
    for t, x, y in c.clicks:
        v = view(t)
        if not (v[0] <= x <= v[2] and v[1] <= y <= v[3]):
            print(f'{k} CLICK outside t={t:.2f} at ({x},{y}) view=({v[0]:.0f},{v[1]:.0f},{v[2]:.0f},{v[3]:.0f}) z={v[4]:.2f}'); bad += 1
    for t, x, y in c.mice:
        v = view(t + 0.45)
        if not (v[0] <= x <= v[2] and v[1] <= y <= v[3]):
            print(f'{k} MOUSE outside t={t:.2f} at ({x},{y}) z={v[4]:.2f}'); bad += 1
    print(k, 'dur', round(c.dur, 1), 'zooms', len(c.cams), 'shots', len(c.shots))
print('total', bad)
