#!/usr/bin/env python3
"""Layered 2.5D presenter motion from one reference image. Local and free.

Moves the whole person as a rigid layer, tilts the head and adds camera parallax.
It is not a 3D model: no lip sync, blinking or independent arm and finger motion.

  presenter_25d.py init     --project P --id ID --name NAME --image IMG
  presenter_25d.py prepare  --project P --id ID [--mask PNG] [--allow-download] [--force]
  presenter_25d.py render   --project P --id ID [--element PNG] [--seconds 5] ...
  presenter_25d.py status   --project P
  presenter_25d.py settings --project P [--auto-add on|off] [--default ID]
Needs: numpy, opencv-python, Pillow, ffmpeg. `prepare` needs rembg unless --mask is given.
"""
import argparse, hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path

BACKENDS = {"2.5d": "active", "local_ai": "planned", "cloud_ai": "planned", "rigged_3d": "planned"}
DEFAULT_SETTINGS = {"auto_add_to_videos": False, "default_character": None, "backend": "2.5d"}
MODEL = "birefnet-portrait"


def die(msg):
    sys.exit("ERROR: " + msg)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_json(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def chars_root(project):
    return Path(project).resolve() / "assets" / "characters"


def char_dir(project, cid):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", cid or ""):
        die("id must use lowercase English letters, digits, - or _")
    return chars_root(project) / cid


def load_settings(project):
    p = chars_root(project) / "settings.json"
    return {**DEFAULT_SETTINGS, **(read_json(p) if p.exists() else {})}


def load_character(project, cid):
    d = char_dir(project, cid)
    if not (d / "character.json").exists():
        die(f"no character '{cid}' in {d.parent}. Run init first.")
    c = read_json(d / "character.json")
    master = d / c["master_reference"]["file"]
    if not master.exists():
        die(f"reference image is missing: {master}")
    if sha256(master) != c["master_reference"]["sha256"]:
        die("reference image hash does not match character.json. Stopped.")
    return d, c, master


def cmd_init(a):
    d = char_dir(a.project, a.id)
    if d.exists():
        die(f"{d} already exists. Nothing was changed.")
    src = Path(a.image)
    if not src.is_file():
        die(f"image not found: {src}")
    from PIL import Image
    with Image.open(src) as im:
        size = list(im.size)
    d.mkdir(parents=True)
    name = "master" + src.suffix.lower()
    shutil.copyfile(src, d / name)
    tpl = Path(__file__).resolve().parent.parent / "references" / "character.template.json"
    c = read_json(tpl)
    c.update(id=a.id, name=a.name)
    c["master_reference"].update(file=name, sha256=sha256(d / name), size_px=size)
    write_json(d / "character.json", c)
    s = load_settings(a.project)
    s["default_character"] = s["default_character"] or a.id
    write_json(chars_root(a.project) / "settings.json", s)
    print(json.dumps({"created": str(d), "auto_add_to_videos": s["auto_add_to_videos"]}, ensure_ascii=False))


def make_mask(img, out, allow_download):
    try:
        from rembg import remove, new_session
    except ImportError:
        die("rembg is not installed. Install it yourself or pass --mask with a person mask PNG.")
    home = Path.home()
    roots = [Path(os.environ["U2NET_HOME"])] if os.environ.get("U2NET_HOME") else []
    roots += [home / ".u2net", home / ".rembg" / "models" / MODEL, home / ".rembg" / "models"]
    found = next((r for r in roots if r.is_dir() and any(MODEL in f.name.lower() for f in r.glob("*.onnx"))), None)
    if found:
        os.environ["U2NET_HOME"] = str(found)
    elif not allow_download:
        die(f"model {MODEL} is not on this machine. Pass --mask, or --allow-download to download it.")
    remove(img, session=new_session(MODEL), only_mask=True).save(out)


def find_head(gray, pm):
    """Largest face inside the person, else a silhouette estimate that needs review."""
    import cv2
    import numpy as np
    sh = gray.shape[0]
    found = []
    # OpenCV 5 removed the cascade detector from the main package
    if hasattr(cv2, "CascadeClassifier"):
        for name in ("haarcascade_frontalface_default.xml", "haarcascade_frontalface_alt2.xml", "haarcascade_profileface.xml"):
            casc = cv2.CascadeClassifier(cv2.data.haarcascades + name)
            for (x, y, w, h) in casc.detectMultiScale(gray, 1.08, 6, minSize=(sh // 12, sh // 12)):
                if pm[y:y + h, x:x + w].mean() > .6:
                    found.append((int(x), int(y), int(w), int(h)))
    if found:
        return max(found, key=lambda b: b[2] * b[3]), "face_detected"
    ys, xs = np.where(pm > .5)
    if not len(ys):
        die("the mask contains no person.")
    top, bottom = int(ys.min()), int(ys.max())
    span = bottom - top
    cx = int(np.median(xs[ys < top + max(1, span // 10)]))
    # walk down the connected run around the head until it widens into the shoulders
    widths = []
    for y in range(top, bottom + 1):
        row = pm[y] > .5
        if not row[cx]:
            widths.append(0)
            continue
        left = cx - int(np.argmin(row[cx::-1])) if not row[:cx + 1].all() else 0
        right = cx + int(np.argmin(row[cx:])) if not row[cx:].all() else row.size
        widths.append(right - left)
    head_w = max(widths[:max(1, span // 7)]) or span // 4
    shoulder = next((i for i, v in enumerate(widths) if i > span // 10 and v > head_w * 1.5), int(span * .35))
    h = max(1, int(shoulder * .85))
    return (cx - head_w // 2, top, head_w, h), "silhouette_estimate"


def cmd_prepare(a):
    import cv2
    import numpy as np
    from PIL import Image
    d, c, master = load_character(a.project, a.id)
    (d / "layers").mkdir(exist_ok=True)
    rig_path, mask_path = d / "rig.json", d / "layers" / "person_mask.png"
    if rig_path.exists() and not a.force:
        die("rig.json already exists. Use --force to rebuild it.")
    img = Image.open(master).convert("RGB")
    if a.mask:
        m = Image.open(a.mask).convert("L")
        if m.size != img.size:
            die(f"mask size {m.size} differs from image size {img.size}.")
        m.save(mask_path)
    else:
        make_mask(img, mask_path, a.allow_download)
    pm = np.array(Image.open(mask_path).convert("L")).astype(np.float32) / 255
    rgb = np.array(img)
    (x, y, w, h), source = find_head(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), pm)
    ys, _ = np.where(pm > .5)
    cx, bottom = x + w / 2, int(ys.max())
    neck = y + h * 1.08
    rig = {
        "head_source": source,
        "face_box": [x, y, w, h],
        "head_pivot": [round(cx), round(neck)],
        "head_zone": {"x0": round(x - w * .42), "x1": round(x + w * 1.42), "neck_y": round(neck + h * .1), "fade": round(h * .3)},
        "body_pivot": [round(cx), bottom],
        "breath_zone": {"bottom_y": bottom, "shoulder_y": round(neck + h * .25)},
        "protect_polys": [],
        "depth_polys": [],
        "floor_start_y": round(img.size[1] * .78),
        "person_depth": .55,
        "amount": {"head_deg": 1.25, "body_deg": .38, "breath": 1.0, "camera": 1.0},
    }
    write_json(rig_path, rig)
    prev = rgb[:, :, ::-1].copy()
    prev[pm < .5] = (prev[pm < .5] * .35).astype(np.uint8)
    z = rig["head_zone"]
    cv2.rectangle(prev, (z["x0"], max(0, y - h // 3)), (z["x1"], z["neck_y"]), (0, 200, 255), 2)
    cv2.circle(prev, tuple(rig["head_pivot"]), 7, (0, 0, 255), -1)
    cv2.circle(prev, tuple(rig["body_pivot"]), 7, (255, 0, 0), -1)
    Image.fromarray(prev[:, :, ::-1]).save(d / "layers" / "rig_preview.jpg", quality=88)
    print(json.dumps({"rig": str(rig_path), "preview": str(d / "layers" / "rig_preview.jpg"), "head_source": source}, ensure_ascii=False))
    if source != "face_detected":
        print("WARNING: no face was detected. Review rig_preview.jpg and correct rig.json before rendering.")


def ease(x):
    import numpy as np
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def back(x):
    import numpy as np
    x, c = np.clip(x, 0, 1), 1.4
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def hex_bgr(s):
    if not re.fullmatch(r"#?[0-9a-fA-F]{6}", s):
        die("--card-color must look like #1F1F1F")
    s = s.lstrip("#")
    return [int(s[i:i + 2], 16) / 255 for i in (4, 2, 0)]


class Card:
    """Element PNG on a rounded card with a simple 3D entrance."""

    def __init__(self, path, color, size, W, H, start):
        import cv2
        import numpy as np
        from PIL import Image
        self.W, self.H, self.size, self.start = W, H, size, start
        self.col = np.array(hex_bgr(color), np.float32)
        S = 420
        r = 92
        m = np.zeros((S, S), np.uint8)
        cv2.rectangle(m, (r, 0), (S - r, S), 255, -1)
        cv2.rectangle(m, (0, r), (S, S - r), 255, -1)
        for c in [(r, r), (S - r, r), (r, S - r), (S - r, S - r)]:
            cv2.circle(m, c, r, 255, -1, cv2.LINE_AA)
        self.A = m.astype(np.float32) / 255
        el = Image.open(path).convert("RGBA")
        el.thumbnail((int(S * .68),) * 2, Image.LANCZOS)
        e = np.array(el).astype(np.float32) / 255
        rgb, al = e[..., 2::-1], e[..., 3:]
        self.face = np.ones((S, S, 3), np.float32) * self.col * (1.08 - .22 * np.linspace(0, 1, S)[:, None, None]).astype(np.float32)
        oy, ox = (S - e.shape[0]) // 2, (S - e.shape[1]) // 2
        roi = self.face[oy:oy + e.shape[0], ox:ox + e.shape[1]]
        roi[:] = roi * (1 - al) + rgb * al
        self.square = np.float32([(0, 0), (S, 0), (S, S), (0, S)])

    def draw(self, img, t, cx, cy):
        import cv2
        import numpy as np
        p = (t - self.start) / 1.0
        if p <= 0:
            return img
        e, a = back(p), ease(p * 3)
        ry = np.radians(82 * (1 - ease(p)) + 7 * np.sin(t * 1.5))
        rx = np.radians(-14 * (1 - ease(p)) + 3 * np.sin(t * 1.1 + 1))
        size = (.62 + .38 * e) * self.size
        cy = cy + self.size * .02 * np.sin(t * 1.6)
        h, f, pts = size / 2, size * 3.2, []
        for x, y in [(-h, -h), (h, -h), (h, h), (-h, h)]:
            X, Z = x * np.cos(ry), x * np.sin(ry)
            Y, Z = y * np.cos(rx) - Z * np.sin(rx), Z * np.cos(rx) + y * np.sin(rx)
            k = f / (f + Z)
            pts.append((cx + X * k, cy + Y * k))
        M = cv2.getPerspectiveTransform(self.square, np.float32(pts))
        dim = (self.W, self.H)
        al = cv2.warpPerspective(self.A, M, dim) * a
        img = img + self.col * cv2.GaussianBlur(al, (0, 0), 30)[..., None] * .56
        for i in range(9, 0, -1):
            T = np.array([[1, 0, -i * 1.25 * np.sin(ry)], [0, 1, 0], [0, 0, 1]]) @ M
            s = (cv2.warpPerspective(self.A, T, dim) * a)[..., None]
            img = img * (1 - s) + self.col * .5 * s
        fw = cv2.warpPerspective(self.face, M, dim, flags=cv2.INTER_CUBIC)
        return img * (1 - al[..., None]) + fw * al[..., None]


def poly_map(shape, polys, base):
    import cv2
    import numpy as np
    for item in polys:
        m = np.zeros(shape, np.uint8)
        cv2.fillPoly(m, [np.array(item["points"], np.int32)], 255)
        base = np.where(m > 0, item.get("value", 0), base)
    return base


def cmd_render(a):
    import cv2
    import numpy as np
    from PIL import Image
    if BACKENDS.get(a.backend) != "active":
        die(f"backend '{a.backend}' is not implemented. Only 2.5d runs. See references/advanced-backends.md")
    ffmpeg = shutil.which("ffmpeg") or die("ffmpeg is not on PATH.")
    d, c, master = load_character(a.project, a.id)
    if not (d / "rig.json").exists():
        die("run prepare first.")
    rig = read_json(d / "rig.json")
    W, H, FPS = a.width, a.height, a.fps
    if W % 2 or H % 2:
        die("width and height must be even.")
    N = max(2, round(a.seconds * FPS))
    out = Path(a.out).resolve() if a.out else d / "renders" / f"{a.id}_2_5d_{W}x{H}_{FPS}.mp4"
    if out.exists() and not a.force:
        die(f"{out} exists. Use --force or another --out.")
    out.parent.mkdir(parents=True, exist_ok=True)

    src = np.array(Image.open(master).convert("RGB"))[:, :, ::-1].copy()
    sh, sw = src.shape[:2]
    pm = np.array(Image.open(d / "layers" / "person_mask.png").convert("L")).astype(np.float32) / 255
    gy, gx = np.mgrid[0:sh, 0:sw].astype(np.float32)
    px_s = sh / 941  # motion amounts were tuned on a 941 px tall image
    amt = rig["amount"]

    mk = (cv2.dilate(pm, np.ones((15, 15), np.uint8)) > .03).astype(np.uint8) * 255
    small = cv2.inpaint(cv2.resize(src, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA),
                        cv2.resize(mk, None, fx=.25, fy=.25, interpolation=cv2.INTER_NEAREST), 6, cv2.INPAINT_TELEA)
    small = cv2.GaussianBlur(cv2.resize(small, (sw, sh), interpolation=cv2.INTER_CUBIC), (0, 0), 3)
    plate = np.where(mk[..., None] > 0, small, src)

    floor = rig["floor_start_y"]
    depth = np.clip((gy - floor) / max(1, sh - floor), 0, 1) * .75
    depth = cv2.GaussianBlur(poly_map((sh, sw), rig["depth_polys"], depth).astype(np.float32), (0, 0), 10)

    z = rig["head_zone"]
    fade = max(1, z["fade"])
    head = ease((z["neck_y"] - gy) / fade) * np.clip((gx - z["x0"]) / fade, 0, 1) * np.clip((z["x1"] - gx) / fade, 0, 1)
    head = poly_map((sh, sw), [{"points": p, "value": 0} for p in rig["protect_polys"]], head).astype(np.float32)
    bz = rig["breath_zone"]
    breath = np.clip((bz["bottom_y"] - gy) / max(1, bz["bottom_y"] - bz["shoulder_y"]), 0, 1).astype(np.float32)
    PH, PB, pd = rig["head_pivot"], rig["body_pivot"], rig["person_depth"]

    k0 = min(sw / W, sh / H)
    _, xs = np.where(pm > .5)
    fb = rig["face_box"]
    fx = sw / 2 if k0 * W / sw > .9 else float(xs.mean())
    fy = sh / 2 if k0 * H / sh > .9 else float(fb[1] + fb[3])

    card = None
    if a.element:
        if a.element_pos:
            ex, ey = [float(v) for v in a.element_pos.split(",")]
        else:
            ex = sw * .17 if fb[0] + fb[2] / 2 > sw / 2 else sw * .83
            ey = sh * .37
        size_src = a.element_size if a.element_size else fb[2] * 1.05
        if abs(ex - (fb[0] + fb[2] / 2)) < (fb[2] + size_src) / 2 and abs(ey - (fb[1] + fb[3] / 2)) < (fb[3] + size_src) / 2:
            die("the element covers the face. Choose another --element-pos.")
        card = Card(a.element, a.card_color, size_src / k0 * 1.08, W, H, a.element_start)

    ff = subprocess.Popen([ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
                           "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    oy, ox = np.mgrid[0:H, 0:W].astype(np.float32)
    picks = {round(v * (N - 1)) for v in (0, .2, .4, .6, .8, 1)}
    stills = []
    cam = amt["camera"] * px_s
    for f in range(N):
        t, u = f / FPS, f / (N - 1)
        zoom = 1.045 + .04 * ease(u)
        hw, hh = W * k0 / 2 / zoom, H * k0 / 2 / zoom
        cu = np.clip(fx + 7 * cam * np.sin(u * np.pi * 1.2 - .6), hw, sw - hw)
        cv_ = np.clip(fy - 4 * cam * np.sin(u * np.pi), hh, sh - hh)
        U = (cu + (ox - W / 2) * k0 / zoom).astype(np.float32)
        V = (cv_ + (oy - H / 2) * k0 / zoom).astype(np.float32)
        px, py = -20 * cam * np.sin(u * np.pi * 1.2 - .6), 5 * cam * np.sin(u * np.pi)
        D = cv2.remap(depth, U, V, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        fr = cv2.remap(plate, (U - D * px).astype(np.float32), (V - D * py).astype(np.float32), cv2.INTER_CUBIC,
                       borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255
        mx, my = (U - pd * px).astype(np.float32), (V - pd * py).astype(np.float32)
        B = cv2.remap(breath, mx, my, cv2.INTER_LINEAR)
        Hd = cv2.remap(head, mx, my, cv2.INTER_LINEAR)
        my = my + B * 3.2 * px_s * amt["breath"] * (.5 + .5 * np.sin(2 * np.pi * t / 3.2 - 1.2))
        ab = np.radians(amt["body_deg"] * np.sin(2 * np.pi * t / 5 - .5))
        rx, ry = mx - PB[0], my - PB[1]
        mx, my = PB[0] + rx * np.cos(ab) - ry * np.sin(ab), PB[1] + rx * np.sin(ab) + ry * np.cos(ab)
        ah = np.radians(amt["head_deg"] * np.sin(2 * np.pi * t / 4.2 - .4)) * Hd
        rx, ry = mx - PH[0], my - PH[1]
        mx = (PH[0] + rx * np.cos(ah) - ry * np.sin(ah)).astype(np.float32)
        my = (PH[1] + rx * np.sin(ah) + ry * np.cos(ah)).astype(np.float32)
        pf = cv2.remap(src, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) / 255
        al = cv2.remap(pm, mx, my, cv2.INTER_LINEAR)[..., None]
        fr = fr * (1 - al) + pf * al
        if card:
            bx = (ex - cu) / k0 * zoom + W / 2 - px * .9 / k0 * zoom
            by = (ey - cv_) / k0 * zoom + H / 2 - py * .9 / k0 * zoom
            fr = card.draw(fr, t, bx, by)
        frame = (np.clip(fr, 0, 1) * 255 + .5).astype(np.uint8)
        ff.stdin.write(frame.tobytes())
        if f in picks:
            stills.append(frame[:, :, ::-1])
    ff.stdin.close()
    if ff.wait():
        die("ffmpeg failed.")
    tile_w = 480 if W >= H else 270
    tiles = [cv2.resize(s, (tile_w, round(H * tile_w / W)), interpolation=cv2.INTER_AREA) for s in stills]
    while len(tiles) % 3:
        tiles.append(np.zeros_like(tiles[0]))
    sheet = np.vstack([np.hstack(tiles[i:i + 3]) for i in range(0, len(tiles), 3)])
    sheet_path = out.with_name(out.stem + "_check.jpg")
    Image.fromarray(sheet).save(sheet_path, quality=88)
    print(json.dumps({"video": str(out), "check_sheet": str(sheet_path), "frames": N, "reference_sha_ok": sha256(master) == c["master_reference"]["sha256"]}, ensure_ascii=False))


def cmd_status(a):
    root = chars_root(a.project)
    chars = {}
    if root.is_dir():
        for j in sorted(root.glob("*/character.json")):
            c = read_json(j)
            m = j.parent / c["master_reference"]["file"]
            chars[j.parent.name] = {"name": c.get("name"), "status": c.get("status"),
                                    "master_ok": m.exists() and sha256(m) == c["master_reference"]["sha256"],
                                    "prepared": (j.parent / "rig.json").exists()}
    print(json.dumps({"settings": load_settings(a.project), "characters": chars, "backends": BACKENDS}, ensure_ascii=False, indent=2))


def cmd_settings(a):
    s = load_settings(a.project)
    if a.auto_add:
        s["auto_add_to_videos"] = a.auto_add == "on"
    if a.default:
        load_character(a.project, a.default)
        s["default_character"] = a.default
    chars_root(a.project).mkdir(parents=True, exist_ok=True)
    write_json(chars_root(a.project) / "settings.json", s)
    print(json.dumps(s, ensure_ascii=False))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    def add(name, fn):
        q = sub.add_parser(name)
        q.add_argument("--project", required=True)
        q.set_defaults(fn=fn)
        return q

    q = add("init", cmd_init)
    q.add_argument("--id", required=True)
    q.add_argument("--name", required=True)
    q.add_argument("--image", required=True)
    q = add("prepare", cmd_prepare)
    q.add_argument("--id", required=True)
    q.add_argument("--mask")
    q.add_argument("--allow-download", action="store_true")
    q.add_argument("--force", action="store_true")
    q = add("render", cmd_render)
    q.add_argument("--id", required=True)
    q.add_argument("--backend", default="2.5d")
    q.add_argument("--seconds", type=float, default=5)
    q.add_argument("--fps", type=int, default=30)
    q.add_argument("--width", type=int, default=1920)
    q.add_argument("--height", type=int, default=1080)
    q.add_argument("--element", help="transparent PNG supplied by the user")
    q.add_argument("--element-pos", help="x,y in reference image pixels")
    q.add_argument("--element-size", type=float, help="card size in reference image pixels")
    q.add_argument("--element-start", type=float, default=.7)
    q.add_argument("--card-color", default="#1F1F1F")
    q.add_argument("--out")
    q.add_argument("--force", action="store_true")
    add("status", cmd_status)
    q = add("settings", cmd_settings)
    q.add_argument("--auto-add", choices=["on", "off"])
    q.add_argument("--default")
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
