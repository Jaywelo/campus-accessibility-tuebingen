#!/usr/bin/env python3
"""Campus video renderer: 16:9 (1920x1080) and 9:16 (1080x1920), 30 fps.
Usage: python3 render.py <fmt: wide|tall> [scene names...] [--still t1,t2,...]
"""
import os, sys, subprocess, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS = 30
SRC = "/home/claude/video/src"
OUT = "/home/claude/video/out_en"
os.makedirs(OUT, exist_ok=True)
FD = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(FD + {"b": "Inter-Bold.otf", "sb": "Inter-SemiBold.otf",
                                                  "r": "Inter-Regular.otf", "m": "Inter-Medium.otf",
                                                  "xb": "InterDisplay-ExtraBold.otf"}[w], s)

NAVY = (14, 27, 43)
GREEN = (26, 152, 80)

# ---------------------------------------------------------------- images
_cache = {}
def img(name):
    if name not in _cache:
        a = cv2.imread(f"{SRC}/{name}.png", cv2.IMREAD_COLOR)
        _cache[name] = a
    return _cache[name]

def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)

def view(src, cx, cy, h, W, H):
    """Crop window centred on (cx,cy) with height h (source px), aspect W/H -> W x H."""
    s = H / h
    M = np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]])
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

# ---------------------------------------------------------------- text
def text_img(txt, f, color=(255, 255, 255), shadow=True, tracking=0):
    """RGBA numpy image of a text line with soft shadow."""
    asc, desc = f.getmetrics()
    if tracking:
        w = sum(f.getlength(c) + tracking for c in txt)
    else:
        w = f.getlength(txt)
    pad = 24
    W, H = int(w) + 2 * pad, asc + desc + 2 * pad
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    def draw(d, fill, off=(0, 0)):
        if tracking:
            x = pad + off[0]
            for c in txt:
                d.text((x, pad + off[1]), c, font=f, fill=fill)
                x += f.getlength(c) + tracking
        else:
            d.text((pad + off[0], pad + off[1]), txt, font=f, fill=fill)
    if shadow:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw(ImageDraw.Draw(sh), (0, 0, 0, 150), (0, 3))
        sh = sh.filter(ImageFilter.GaussianBlur(6))
        layer = Image.alpha_composite(layer, sh)
    draw(ImageDraw.Draw(layer), color + (255,))
    return np.array(layer), pad

def paste(frame, rgba, x, y, alpha=1.0):
    """Alpha-composite an RGBA (RGB order) numpy image onto a BGR frame at (x,y)."""
    h, w = rgba.shape[:2]
    H, W = frame.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x0 >= x1 or y0 >= y1 or alpha <= 0:
        return
    sub = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    a = (sub[..., 3:4].astype(np.float32) / 255.0) * alpha
    fg = sub[..., 2::-1].astype(np.float32)
    roi = frame[y0:y1, x0:x1].astype(np.float32)
    frame[y0:y1, x0:x1] = (roi * (1 - a) + fg * a).astype(np.uint8)

STY = {  # role -> (weight, size16x9, size9x16, color, tracking)
    "kicker": ("sb", 25, 30, (140, 220, 170), 3),
    "title": ("xb", 74, 72, (255, 255, 255), 0),
    "title2": ("xb", 74, 72, (255, 255, 255), 0),
    "body": ("m", 36, 40, (235, 240, 245), 0),
    "small": ("r", 25, 28, (200, 210, 220), 0),
}

class Line:
    def __init__(self, role, txt, t0, t1=None, fmt="wide"):
        w, s1, s2, col, tr = STY[role]
        self.role, self.t0, self.t1 = role, t0, t1
        s = s1 if fmt == "wide" else s2
        f = font(w, s)
        maxw = 1700 if fmt == "wide" else 940
        words, rows, cur = txt.split(" "), [], ""
        for wd in words:
            cand = (cur + " " + wd).strip()
            if cur and f.getlength(cand) + tr * len(cand) > maxw:
                rows.append(cur); cur = wd
            else:
                cur = cand
        rows.append(cur)
        lh = f.getmetrics()[0] + f.getmetrics()[1]
        imgs = [text_img(r, f, col, tracking=tr) for r in rows]
        self.pad = imgs[0][1]
        Wm = max(i[0].shape[1] for i in imgs)
        step = int(lh * (1.08 if role.startswith("title") else 1.15))
        canvas = np.zeros((step * (len(rows) - 1) + imgs[0][0].shape[0], Wm, 4), np.uint8)
        for k, (im, _) in enumerate(imgs):
            y = k * step
            reg = canvas[y:y + im.shape[0], :im.shape[1]]
            np.maximum(reg, im, out=reg)
        self.img = canvas
        self.h = step * (len(rows) - 1) + lh
        self.gap = {"kicker": 14, "title": 2, "title2": 10, "body": 10, "small": 8}[role]

    def alpha(self, t):
        a = ease((t - self.t0) / 0.5)
        if self.t1 is not None:
            a *= 1 - ease((t - self.t1) / 0.4)
        return a

def stack(frame, lines, t, x, y_top):
    y = y_top
    for ln in lines:
        a = ln.alpha(t)
        dy = int((1 - ease((t - ln.t0) / 0.6)) * 26)
        paste(frame, ln.img, x - ln.pad, y - ln.pad + dy, a)
        y += ln.h + ln.gap

def stack_height(lines):
    return sum(l.h + l.gap for l in lines)

def bottom_gradient(W, H, h0, strength=0.78):
    g = np.zeros((H, W, 1), np.float32)
    ramp = np.linspace(0, 1, H - h0) ** 1.6 * strength
    g[h0:, 0, 0] = ramp
    g[:, :, 0] = g[:, :1, 0]
    return g

def left_gradient(W, H, strength=0.55):
    x = np.linspace(1, 0, W, dtype=np.float32)
    g = np.clip(x * 1.6 - 0.25, 0, 1) ** 1.5 * strength
    return np.tile(g[None, :, None], (H, 1, 1))

# ---------------------------------------------------------------- scenes
# Each scene: dict(dur, bg=callable(t, W, H)->BGR, lines=[(role, text, t0, t1)], extra=callable)
def kb(name, a, b):
    """Ken-Burns background from view a=(cx,cy,h) to b."""
    def f(t, d, W, H):
        k = ease(t / d)
        cx, cy, h = [a[i] + (b[i] - a[i]) * k for i in range(3)]
        return view(img(name), cx, cy, h, W, H)
    return f

def darken(f, amount, blur=0):
    def g(t, d, W, H):
        x = f(t, d, W, H)
        if blur:
            sm = cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
            sm = cv2.GaussianBlur(sm, (0, 0), blur)
            x = cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)
        return cv2.convertScaleAbs(x, alpha=1 - amount)
    return g

LEGEND = [("Stairs", (106, 61, 154), True), ("0–3 %", (26, 152, 80), False),
          ("3–6 %", (242, 194, 0), False), ("6–10 %", (252, 141, 89), False), ("> 10 %", (215, 48, 39), False)]

def legend_chips(fmt):
    f = font("sb", 30 if fmt == "wide" else 32)
    chips = []
    for label, col, dashed in LEGEND:
        w = int(f.getlength(label)) + 92
        im = Image.new("RGBA", (w + 20, 66), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((10, 6, w + 10, 60), 27, fill=(15, 25, 38, 200))
        if dashed:
            for xx in range(28, 72, 16):
                d.line((xx, 33, xx + 9, 33), fill=col, width=7)
        else:
            d.line((28, 33, 68, 33), fill=col, width=8)
        d.text((80, 14), label, font=f, fill=(255, 255, 255))
        chips.append(np.array(im))
    return chips

def stat_card(num, label, fmt):
    fn = font("xb", 104 if fmt == "wide" else 96)
    fl = font("m", 29 if fmt == "wide" else 31)
    w = 520 if fmt == "wide" else 940
    h = 230 if fmt == "wide" else 190
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 18, fill=(12, 24, 38, 215))
    d.rectangle((0, 18, 7, h - 18), fill=GREEN)
    if fmt == "wide":
        d.text((36, 20), num, font=fn, fill=(255, 255, 255))
        yl = 150
        for ln in label.split("\n"):
            d.text((38, yl), ln, font=fl, fill=(210, 225, 235)); yl += 36
    else:
        d.text((40, 38), num, font=fn, fill=(255, 255, 255))
        yl = 62
        for ln in label.split("\n"):
            d.text((360, yl), ln, font=fl, fill=(210, 225, 235)); yl += 40
    return np.array(im)

STATS = [(96, "of OSM tags\nthematically correct"), (76, "had missing tags\n– now filled in"),
         (97, "of entrances ≤ 3 m\nfrom ALKIS building")]

def flight_frames(W, H):
    """Colour-corrected, time-compressed 3D flight (23 s -> 12 s) as BGR frames."""
    n = 8 * FPS
    vf = ("trim=start=5:end=21,setpts=(PTS-STARTPTS)/2,fps=30,"
          "eq=brightness=0.03:contrast=1.08:saturation=1.18:gamma=1.12,"
          "unsharp=5:5:0.4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"{SRC}/3D_Flight.mp4", "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    sz = 1920 * 1080 * 3
    last = None
    for i in range(n):
        b = p.stdout.read(sz)
        if len(b) == sz:
            last = np.frombuffer(b, np.uint8).reshape(1080, 1920, 3)
        yield last
    p.stdout.close(); p.wait()

def locator_bg(t, d, W, H, fmt, cache):
    if "loc" not in cache:
        de = cv2.imread(f"{SRC}/loc_de.png"); tu = cv2.imread(f"{SRC}/loc_tue.png")
        hh = 700 if fmt == "wide" else 740
        sc = hh / de.shape[0]
        cache["loc"] = (cv2.resize(de, None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC),
                        cv2.resize(tu, None, fx=sc, fy=sc, interpolation=cv2.INTER_CUBIC), sc)
    de, tu, sc = cache["loc"]
    frame = np.zeros((H, W, 3), np.uint8)
    frame[:] = cache.setdefault("tallbg", make_tall_bg(W, H)) if fmt == "tall" else np.array(NAVY[::-1], np.uint8)
    if fmt == "wide":
        gx, tx, y = 880, 1400, 190
    else:
        gx, tx, y = 30, 546, 640
    h, w = de.shape[:2]
    a1 = ease((t - 0.2) / 0.6)
    frame[y:y + h, gx:gx + w] = cv2.addWeighted(frame[y:y + h, gx:gx + w], 1 - a1, de, a1, 0)
    # pulsing dot over Tübingen in the Germany map
    dx, dy = int(gx + 180 * sc), int(y + 644 * sc)
    if t > 0.9:
        k = ((t - 0.9) % 1.2) / 1.2
        ov = frame.copy()
        cv2.circle(ov, (dx, dy), int(10 + 46 * k), (61, 38, 215), 4, cv2.LINE_AA)
        frame = cv2.addWeighted(ov, 1 - k, frame, k, 0)
    a2 = ease((t - 2.2) / 0.7)
    if a2 > 0:
        off = int((1 - a2) * 60)
        x0 = tx + off
        reg = frame[y:y + h, x0:x0 + w]
        frame[y:y + h, x0:x0 + w] = cv2.addWeighted(reg, 1 - a2, tu[:, :reg.shape[1]], a2, 0)
        # connector line from the dot to the Tübingen map
        if fmt == "wide":
            cv2.line(frame, (dx, dy), (x0, y + int(394 * sc)), (61, 38, 215), 3, cv2.LINE_AA)
        if t > 3.0:
            k = ((t - 3.0) % 1.2) / 1.2
            cx, cy = int(x0 + 178 * sc), int(y + 394 * sc)
            ov = frame.copy()
            cv2.circle(ov, (cx, cy), int(40 + 60 * k), (61, 38, 215), 4, cv2.LINE_AA)
            frame = cv2.addWeighted(ov, 1 - k, frame, k, 0)
    return frame

def scenes(fmt):
    S = []
    S.append(dict(name="s1", dur=5, bg=kb("overview", (1280, 540, 1041), (1300, 520, 880)), icon=0.4,
                  lines=[("kicker", "GIS PORTFOLIO · TÜBINGEN, GERMANY", 0.6, None),
                         *([("title", "Step-free across campus?", 0.9, None)] if fmt == "wide" else
                           [("title", "Step-free across", 0.9, None), ("title2", "campus?", 0.9, None)]),
                         ("body", "Morgenstelle–Schnarrenberg campus · University and University Hospital", 1.5, None)],
                  fade_in=0.8))
    S.append(dict(name="s2", dur=6, locator=True, side=True,
                  lines=[("kicker", "WHERE?", 0.3, None),
                         ("title", "Tübingen", 0.5, None),
                         ("body", "Baden-Württemberg, southern Germany", 1.0, None),
                         ("body", "The campus sits on a hillside above the town", 2.6, None)]))
    S.append(dict(name="s3", dur=8, bg=kb("morgen", (1250, 560, 1000), (1360, 540, 800)), icon=0.3,
                  lines=[("kicker", "THE CHALLENGE", 0.5, None),
                         ("title", "A campus on a hillside", 0.7, None),
                         ("body", "About 125 m height difference across the area", 1.4, None),
                         ("body", "With a wheelchair, walker or pushchair, every metre of slope counts", 2.6, None),
                         ("body", "Ramps may be at most 6 % steep (German standard DIN 18040)", 4.2, None)]))
    S.append(dict(name="s4", dur=5, bg=darken(kb("hospital", (1200, 560, 1000), (1320, 540, 860)), 0.35),
                  lines=[("kicker", "THE QUESTION", 0.3, None),
                         ("title", "Which paths are flat?", 0.5, None),
                         ("title", "Which entrances are step-free?", 1.5, None),
                         ("title", "Where is the emergency department?", 2.5, None)]))
    S.append(dict(name="s5", dur=6, bg=kb("paths", (1300, 560, 960), (1260, 600, 800)),
                  lines=[("kicker", "THE ANSWER · METHOD", 0.3, None),
                         ("title", "Gradient along every path", 0.5, None),
                         ("body", "10 m segments · heights from the DGM1 terrain model", 1.1, None)],
                  chips=1.7))
    S.append(dict(name="s6", dur=6, bg=kb("map2", (950, 900, 1150), (1000, 980, 820)), icon=0.3,
                  lines=[("kicker", "THE ANSWER · RESULT", 0.3, None),
                         ("title", "20 of 31 main entrances step-free", 0.5, None),
                         ("body", "Steep paths, stairs and emergency points at a glance", 1.2, None)]))
    S.append(dict(name="s7", dur=4, bg=kb("labels3d", (900, 400, 760), (880, 380, 620)),
                  kbv=((900, 400, 760), (880, 380, 620)),
                  callouts=[(662, 275, "Mensa Morgenstelle", 675, 237), (800, 262, "GUZ", 803, 222),
                            (745, 492, "CRONA Kliniken", 757, 453), (1045, 462, "Casino Universitätsklinikum", 1062, 423)],
                  lines=[("kicker", "3D CAMPUS MODEL", 0.3, None),
                         ("title", "Finding your way in 3D", 0.5, None),
                         ("body", "LoD2 buildings on the DGM1 terrain model", 1.0, None)]))
    S.append(dict(name="s8", dur=8, flight=True,
                  lines=[("kicker", "ON THE GROUND", 0.3, 7.4),
                         ("title", "Path gradient in 3D", 0.5, 7.4),
                         ("body", "Green = flat · Red = very steep · Purple = stairs", 1.0, 7.4)]))
    S.append(dict(name="s9", dur=2, bg=kb("web_en", (1230, 520, 958), (1180, 500, 860)),
                  lines=[("title", "Interactive web map", 0.15, None),
                         ("body", "Leaflet · German / English", 0.4, None)]))
    S.append(dict(name="s10", dur=2, bg=kb("map1", (1100, 880, 1300), (950, 900, 1100)),
                  lines=[("title", "A3 print maps (German)", 0.15, None),
                         ("body", "Building use · Accessibility & emergency", 0.4, None)]))
    S.append(dict(name="s11", dur=4, bg=darken(kb("map2", (950, 900, 1150), (1000, 920, 1000)), 0.6, blur=3),
                  lines=[("kicker", "DATA & QUALITY", 0.2, None),
                         ("title", "35 entrances checked", 0.35, None)],
                  stats=0.5, stat_speed=0.35,
                  foot=[("small", "Data: LGL Baden-Württemberg (DOP20, ALKIS, DGM1, LoD2) · OpenStreetMap · street-level imagery · own local knowledge", 1.4),
                        ("small", "Tools: QGIS · GeoPackage · SQL · Python · Leaflet · CityGML", 1.7)]))
    S.append(dict(name="s12", dur=4, bg=darken(kb("overview", (1300, 520, 860), (1300, 520, 760)), 0.6, blur=4),
                  icon=0.2,
                  lines=[("title", "James K. Awelia", 0.3, None),
                         ("body", "Geo-engineer · GIS Analyst", 0.6, None),
                         ("small", "© LGL, dl-de/by-2-0 · © OpenStreetMap contributors (ODbL)", 1.0, None)],
                  fade_out=1.0, center=True))
    return S

# ---------------------------------------------------------------- compose
def build(fmt):
    W, H = (1920, 1080) if fmt == "wide" else (1080, 1920)
    return W, H

def frame_for(sc, t, fmt, cache, flight_frame=None):
    W, H = build(fmt)
    d = sc["dur"]
    # --- image layer
    if fmt == "wide":
        vw, vh, vx, vy = W, H, 0, 0
    else:
        vw, vh, vx, vy = 1080, 1080, 0, 470
    if sc.get("flight"):
        f = flight_frame
        if fmt == "wide":
            pic = f.copy()
        else:
            pic = f[:, 420:1500].copy()
    elif sc.get("locator"):
        pic = None
    else:
        pic = sc["bg"](t, d, vw, vh)
    if sc.get("locator"):
        frame = locator_bg(t, d, W, H, fmt, cache)
    elif fmt == "wide":
        frame = pic
        if not sc.get("center"):
            g = cache.setdefault("grad", np.maximum(bottom_gradient(W, H, 420), left_gradient(W, H)))
            frame = (frame.astype(np.float32) * (1 - g)).astype(np.uint8)
    if fmt == "tall" and not sc.get("locator"):
        frame = np.zeros((H, W, 3), np.uint8)
        frame[:] = cache.setdefault("tallbg", make_tall_bg(W, H))
        frame[vy:vy + vh, vx:vx + vw] = pic
    # --- lines
    key = ("lines", sc["name"], fmt)
    if key not in cache:
        cache[key] = [Line(r, s, a, b, fmt) for r, s, a, b in sc["lines"]]
    lines = cache[key]
    # group lines by time windows so later groups replace earlier ones in the same place
    groups, cur = [], []
    for ln in lines:
        if cur and ln.role == "kicker":
            groups.append(cur); cur = []
        cur.append(ln)
    groups.append(cur)
    for grp in groups:
        if fmt == "wide":
            if sc.get("center") or sc.get("side"):
                y = (H - stack_height(grp)) // 2
                x = 140 if sc.get("center") else 110
            else:
                y = H - 110 - stack_height(grp)
                if sc.get("stats"):
                    y = 110
                if sc.get("chips") is not None:
                    y = H - 200 - stack_height(grp)
                x = 110
            stack(frame, grp, t, x, y)
        else:
            head, body, nt = [], [], 0
            for l in grp:
                if l.role == "kicker" or (l.role in ("title", "title2") and nt == 0 and not body):
                    head.append(l); nt += l.role != "kicker"
                elif l.role == "title2" and nt == 1 and not body:
                    head.append(l)
                else:
                    body.append(l)
            if sc.get("center"):
                stack(frame, grp, t, 70, 470 + (1080 - stack_height(grp)) // 2)
            else:
                stack(frame, head, t, 70, 150)
                stack(frame, body, t, 70, min(1590, 1890 - stack_height(body)))
    # --- callouts (building names)
    if sc.get("callouts"):
        (a0, b0) = sc["kbv"]
        k = ease(t / d)
        cx, cy, hh = [a0[i] + (b0[i] - a0[i]) * k for i in range(3)]
        s_ = vh / hh
        ox, oy = (0, 0) if fmt == "wide" else (vx, vy)
        fcal = font("sb", 30 if fmt == "wide" else 28)
        for i, (ax, ay, txt, lx, ly) in enumerate(sc["callouts"]):
            ti = 0.6 + i * 0.35
            al = ease((t - ti) / 0.4)
            if al <= 0:
                continue
            Ax, Ay = int((ax - cx) * s_ + vw / 2) + ox, int((ay - cy) * s_ + vh / 2) + oy
            Lx, Ly = int((lx - cx) * s_ + vw / 2) + ox, int((ly - cy) * s_ + vh / 2) + oy
            ck = ("cal", i, fmt)
            if ck not in cache:
                tw = int(fcal.getlength(txt))
                im = Image.new("RGBA", (tw + 40, 56), (0, 0, 0, 0))
                dd = ImageDraw.Draw(im)
                dd.rounded_rectangle((0, 0, tw + 39, 55), 12, fill=(255, 255, 255, 245), outline=(20, 30, 45, 255), width=2)
                dd.text((20, 10), txt, font=fcal, fill=(15, 25, 38))
                cache[ck] = np.array(im)
            box = cache[ck]
            ov = frame.copy()
            cv2.line(ov, (Lx, Ly + 28), (Ax, Ay), (255, 255, 255), 4, cv2.LINE_AA)
            cv2.circle(ov, (Ax, Ay), 8, (255, 255, 255), -1, cv2.LINE_AA)
            cv2.circle(ov, (Ax, Ay), 8, (45, 30, 20), 2, cv2.LINE_AA)
            frame = cv2.addWeighted(ov, al, frame, 1 - al, 0)
            paste(frame, box, Lx - box.shape[1] // 2, Ly - 28 + int((1 - al) * 12), al)
    # --- wheelchair icon
    if sc.get("icon") is not None:
        ic = cache.get("icon")
        if ic is None:
            im = Image.open(f"{SRC}/wheelchair.png").convert("RGBA")
            sz = 120 if fmt == "wide" else 110
            ic = cache["icon"] = np.array(im.resize((sz, sz), Image.LANCZOS))
        a = ease((t - sc["icon"]) / 0.5)
        if fmt == "wide":
            if sc.get("center"):
                ix, iy = 140, (H - stack_height(groups[0])) // 2 - 160
            else:
                ix, iy = 110, H - 110 - stack_height(groups[0]) - 150
        else:
            ix, iy = W - 70 - ic.shape[1], 120 if not sc.get("center") else 470 + 120
        paste(frame, ic, ix, iy + int((1 - a) * 20), a)
    # --- footer lines
    if sc.get("foot"):
        fk = ("foot", sc["name"], fmt)
        if fk not in cache:
            cache[fk] = [Line(r, s_, a_, None, fmt) for r, s_, a_ in sc["foot"]]
        stack(frame, cache[fk], t, 110 if fmt == "wide" else 70, 830 if fmt == "wide" else 1600)
    # --- chips
    if sc.get("chips") is not None:
        ck = ("chips", fmt)
        chips = cache.setdefault(ck, legend_chips(fmt))
        if fmt == "wide":
            x, y = 100, H - 175
        else:
            x, y = 60, 1730
        for i, c in enumerate(chips):
            ti = sc["chips"] + i * 0.18
            a = ease((t - ti) / 0.4)
            if fmt == "tall" and i == 3:
                x, y = 60, y + 78
            paste(frame, c, x, y + int((1 - a) * 18), a)
            x += c.shape[1] + 4
    # --- stats
    if sc.get("stats") is not None:
        for i, (val, label) in enumerate(STATS):
            sp = sc.get("stat_speed", 1.0)
            ti = sc["stats"] + i * 0.7 * sp
            a = ease((t - ti) / (0.5 * sp))
            if a <= 0:
                continue
            v = int(round(val * ease((t - ti) / (1.6 * sp))))
            card = stat_card(f"{v} %", label, fmt)
            if fmt == "wide":
                x, y = 110 + i * 570, 400
            else:
                x, y = 70, 520 + i * 230
            paste(frame, card, x, y + int((1 - a) * 30), a)
    # --- fades
    if sc.get("fade_in") and t < sc["fade_in"]:
        frame = (frame.astype(np.float32) * ease(t / sc["fade_in"])).astype(np.uint8)
    if sc.get("fade_out") and t > d - sc["fade_out"]:
        frame = (frame.astype(np.float32) * (1 - ease((t - (d - sc["fade_out"])) / sc["fade_out"]))).astype(np.uint8)
    return frame

def make_tall_bg(W, H):
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    top = np.array(NAVY[::-1], np.float32)
    bot = np.array((8, 16, 26)[::-1], np.float32)
    bg = (top * (1 - y) + bot * y).astype(np.uint8)
    bg = np.tile(bg, (1, W, 1))
    # thin accent line above and below the picture
    bg[466:470, 60:260] = GREEN[::-1]
    return bg

def render_scene(sc, fmt):
    W, H = build(fmt)
    n = int(round(sc["dur"] * FPS))
    tmp = f"{OUT}/{fmt}_{sc['name']}.tmp.mp4"
    out = f"{OUT}/{fmt}_{sc['name']}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                          "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp],
                         stdin=subprocess.PIPE)
    cache = {}
    fl = flight_frames(W, H) if sc.get("flight") else None
    for i in range(n):
        t = i / FPS
        ff = next(fl) if fl else None
        fr = frame_for(sc, t, fmt, cache, ff)
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, out)
    print("done", out, flush=True)

def stills(fmt, times):
    """times: list of (scene_name, t)"""
    S = {s["name"]: s for s in scenes(fmt)}
    for name, t in times:
        sc = S[name]
        cache = {}
        ff = None
        if sc.get("flight"):
            g = flight_frames(*build(fmt))
            for _ in range(int(t * FPS) + 1):
                ff = next(g)
        fr = frame_for(sc, t, fmt, cache, ff)
        cv2.imwrite(f"{OUT}/still_{fmt}_{name}_{t}.jpg", fr, [cv2.IMWRITE_JPEG_QUALITY, 88])
        print("still", name, t, flush=True)

if __name__ == "__main__":
    fmt = sys.argv[1]
    args = sys.argv[2:]
    if args and args[0] == "--still":
        times = [(a.split(":")[0], float(a.split(":")[1])) for a in args[1].split(",")]
        stills(fmt, times)
    else:
        for sc in scenes(fmt):
            if not args or sc["name"] in args:
                render_scene(sc, fmt)
