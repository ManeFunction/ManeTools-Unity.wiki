"""Renders a looping grid video of every Mane.Unity.Easing preset.

The curves are a straight port of Easing.cs: the same keyframes, the same Hermite fit,
evaluated the way Unity evaluates a non-weighted AnimationCurve. Keep it in sync with
Easing.cs when the presets change.

Requires Python 3, Pillow, ffmpeg (with libx264) on PATH, and the macOS system fonts
SFNS.ttf / SFNSMono.ttf.

Usage:
    python3 easing_video.py <out.mp4> [preview.png]

The optional preview is a still from the middle of the first move.
"""
import math
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- Easing.cs port

BACK = 1.70158
BACK_IO = 1.70158 * 1.525
BOUNCE_SCALE = 7.5625
BOUNCE_WIDTH = 2.75
ELASTIC_PERIOD = .3
FIT_TOL = .001


class Key:
    __slots__ = ("time", "value", "inT", "outT")

    def __init__(self, time, value, inT, outT):
        self.time, self.value, self.inT, self.outT = time, value, inT, outT


def hermite(time, l, r):
    dx = r.time - l.time
    u = (time - l.time) / dx
    u2, u3 = u * u, u * u * u
    return ((2 * u3 - 3 * u2 + 1) * l.value + (u3 - 2 * u2 + u) * l.outT * dx
            + (-2 * u3 + 3 * u2) * r.value + (u3 - u2) * r.inT * dx)


class Curve:
    def __init__(self, keys):
        self.keys = keys

    def __call__(self, t):
        k = self.keys
        if t <= k[0].time:
            return k[0].value
        if t >= k[-1].time:
            return k[-1].value
        for i in range(len(k) - 1):
            if t <= k[i + 1].time:
                return hermite(t, k[i], k[i + 1])
        return k[-1].value


def quart_in(t): return t ** 4
def quart_out(t): v = t - 1; return -(v ** 4 - 1)
def quart_io(t):
    v = t * 2
    if v < 1: return .5 * v ** 4
    v -= 2; return -.5 * (v ** 4 - 2)
def quint_in(t): return t ** 5
def quint_out(t): v = t - 1; return v ** 5 + 1
def quint_io(t):
    v = t * 2
    if v < 1: return .5 * v ** 5
    v -= 2; return .5 * (v ** 5 + 2)
def sin_in(t): return 1 - math.cos(t * math.pi * .5)
def sin_out(t): return math.sin(t * math.pi * .5)
def sin_io(t): return .5 * (1 - math.cos(math.pi * t))
def expo_in(t):
    if t <= 0: return 0.
    if t >= 1: return 1.
    return 2 ** (10 * (t - 1))
def expo_out(t):
    if t <= 0: return 0.
    if t >= 1: return 1.
    return 1 - 2 ** (-10 * t)
def expo_io(t):
    if t <= 0: return 0.
    if t >= 1: return 1.
    v = t * 2
    if v < 1: return .5 * 2 ** (10 * (v - 1))
    v -= 1; return .5 * (2 - 2 ** (-10 * v))
def circ_in(t): t = min(1, max(0, t)); return 1 - math.sqrt(1 - t * t)
def circ_out(t): v = t - 1; return math.sqrt(max(0, 1 - v * v))
def circ_io(t):
    v = t * 2
    if v < 1: return -.5 * (math.sqrt(max(0, 1 - v * v)) - 1)
    v -= 2; return .5 * (math.sqrt(max(0, 1 - v * v)) + 1)
def elastic_out(t):
    if t <= 0: return 0.
    if t >= 1: return 1.
    ph = ELASTIC_PERIOD * .25
    return 2 ** (-10 * t) * math.sin((t - ph) * (math.pi * 2) / ELASTIC_PERIOD) + 1
def elastic_in(t): return 1 - elastic_out(1 - t)
def elastic_io(t):
    if t <= 0: return 0.
    if t >= 1: return 1.
    ph = ELASTIC_PERIOD * .25
    v = t * 2
    if v < 1:
        v -= 1
        return -.5 * 2 ** (10 * v) * math.sin((v - ph) * (math.pi * 2) / ELASTIC_PERIOD)
    v -= 1
    return 2 ** (-10 * v) * math.sin((v - ph) * (math.pi * 2) / ELASTIC_PERIOD) * .5 + 1
def spring(t):
    t = min(1, max(0, t))
    wave = math.sin(t * math.pi * (.2 + 2.5 * t ** 3))
    return (wave * (1 - t) ** 2.2 + t) * (1 + 1.2 * (1 - t))


def bounce_out_at(t):
    if t < 1 / BOUNCE_WIDTH:
        return BOUNCE_SCALE * t * t
    if t < 2 / BOUNCE_WIDTH:
        t -= 1.5 / BOUNCE_WIDTH; return BOUNCE_SCALE * t * t + .75
    if t < 2.5 / BOUNCE_WIDTH:
        t -= 2.25 / BOUNCE_WIDTH; return BOUNCE_SCALE * t * t + .9375
    t -= 2.625 / BOUNCE_WIDTH; return BOUNCE_SCALE * t * t + .984375


def bounce_slope(t, right):
    a, b, c = 1 / BOUNCE_WIDTH, 2 / BOUNCE_WIDTH, 2.5 / BOUNCE_WIDTH
    lt = (lambda x, y: x < y) if right else (lambda x, y: x <= y)
    if lt(t, a): return 2 * BOUNCE_SCALE * t
    if lt(t, b): return 2 * BOUNCE_SCALE * (t - 1.5 / BOUNCE_WIDTH)
    if lt(t, c): return 2 * BOUNCE_SCALE * (t - 2.25 / BOUNCE_WIDTH)
    return 2 * BOUNCE_SCALE * (t - 2.625 / BOUNCE_WIDTH)


def bounce_out_curve():
    knots = [0, 1 / BOUNCE_WIDTH, 2 / BOUNCE_WIDTH, 2.5 / BOUNCE_WIDTH, 1]
    return Curve([Key(t, bounce_out_at(t), bounce_slope(t, False), bounce_slope(t, True)) for t in knots])


def mirror(c):
    s = c.keys
    return Curve([Key(1 - k.time, 1 - k.value, k.outT, k.inT) for k in reversed(s)])


def bounce_io_curve():
    out = bounce_out_curve()
    inc = mirror(out)
    keys = [Key(k.time * .5, k.value * .5, k.inT, k.outT) for k in inc.keys]
    keys += [Key((k.time + 1) * .5, k.value * .5 + .5, k.inT, k.outT) for k in out.keys[1:]]
    return Curve(keys)


def seed_extrema(ease, times):
    steps, min_d = 96, .00001
    prev, cur = ease(0), ease(1 / steps)
    for i in range(1, steps):
        nxt = ease((i + 1) / steps)
        before, after = cur - prev, nxt - cur
        if before * after < 0 and abs(before) > min_d and abs(after) > min_d:
            low, high = (i - 1) / steps, (i + 1) / steps
            sign = 1 if cur >= prev else -1
            for _ in range(12):
                left, right = (2 * low + high) / 3, (low + 2 * high) / 3
                if sign * ease(left) > sign * ease(right):
                    high = right
                else:
                    low = left
            times.append((low + high) * .5)
        prev, cur = cur, nxt


def dedupe(times):
    times = sorted(times)
    u = [0.]
    for t in times:
        t = min(1, max(0, t))
        if t - u[-1] > .00001:
            u.append(t)
    if u[-1] < 1:
        u.append(1.)
    else:
        u[-1] = 1.
    return u


def slopes(ease, t):
    h = .0001
    if t <= h:
        s = (ease(min(1, t + h)) - ease(t)) / h
        return s, s
    if t >= 1 - h:
        s = (ease(t) - ease(max(0, t - h))) / h
        return s, s
    r = min(1, t + h)
    return (ease(t) - ease(t - h)) / h, (ease(r) - ease(t)) / (r - t)


def clamp_tangent(tans, i, delta, clamp):
    t = tans[i]
    if abs(delta) < 1e-8 or t * delta <= 0:
        tans[i] = 0.
        return
    lim = clamp * abs(delta)
    if abs(t) > lim:
        tans[i] = math.copysign(lim, t)


def build_keys(ease, times):
    n = len(times)
    vals = [ease(t) for t in times]
    ins, outs = [], []
    for t in times:
        a, b = slopes(ease, t)
        ins.append(a); outs.append(b)
    for i in range(n - 1):
        delta = (vals[i + 1] - vals[i]) / (times[i + 1] - times[i])
        clamp_tangent(outs, i, delta, 3)
        clamp_tangent(ins, i + 1, delta, 3)
    ins[0] = outs[0]
    outs[-1] = ins[-1]
    return [Key(times[i], vals[i], ins[i], outs[i]) for i in range(n)]


def worst_error(ease, keys, samples, inserts):
    worst = 0
    for i in range(len(keys) - 1):
        l, r = keys[i], keys[i + 1]
        sw, st = 0, l.time
        span = r.time - l.time
        for s in range(1, samples):
            t = l.time + span * (s / samples)
            e = abs(hermite(t, l, r) - ease(t))
            if e > sw:
                sw, st = e, t
        worst = max(worst, sw)
        if sw > FIT_TOL:
            inserts.append(st)
    return worst


def fit(ease, *seeds):
    times = [0., 1.] + list(seeds)
    seed_extrema(ease, times)
    times = dedupe(times)
    for _ in range(16):
        if len(times) >= 48:
            break
        keys = build_keys(ease, times)
        ins = []
        if worst_error(ease, keys, 12, ins) <= FIT_TOL:
            break
        before = len(times)
        times += ins[:48 - before]
        times = dedupe(times)
        if len(times) == before:
            break
    return Curve(build_keys(ease, times))


def two(a, b): return Curve([Key(*a), Key(*b)])
def three(a, b, c): return Curve([Key(*a), Key(*b), Key(*c)])


bo = bounce_out_curve()
E = {
    "Linear": two((0, 0, 1, 1), (1, 1, 1, 1)),
    "QuadIn": two((0, 0, 0, 0), (1, 1, 2, 2)),
    "QuadOut": two((0, 0, 2, 2), (1, 1, 0, 0)),
    "QuadInOut": three((0, 0, 0, 0), (.5, .5, 2, 2), (1, 1, 0, 0)),
    "CubicIn": two((0, 0, 0, 0), (1, 1, 3, 3)),
    "CubicOut": two((0, 0, 3, 3), (1, 1, 0, 0)),
    "CubicInOut": three((0, 0, 0, 0), (.5, .5, 3, 3), (1, 1, 0, 0)),
    "QuartIn": fit(quart_in), "QuartOut": fit(quart_out), "QuartInOut": fit(quart_io, .5),
    "QuintIn": fit(quint_in), "QuintOut": fit(quint_out), "QuintInOut": fit(quint_io, .5),
    "SinIn": fit(sin_in), "SinOut": fit(sin_out), "SinInOut": fit(sin_io, .5),
    "ExpoIn": fit(expo_in), "ExpoOut": fit(expo_out), "ExpoInOut": fit(expo_io, .5),
    "CircIn": fit(circ_in), "CircOut": fit(circ_out), "CircInOut": fit(circ_io, .5),
    "BackIn": two((0, 0, 0, 0), (1, 1, BACK + 3, BACK + 3)),
    "BackOut": two((0, 0, BACK + 3, BACK + 3), (1, 1, 0, 0)),
    "BackInOut": three((0, 0, 0, 0), (.5, .5, BACK_IO + 3, BACK_IO + 3), (1, 1, 0, 0)),
    "BounceIn": mirror(bounce_out_curve()), "BounceOut": bo, "BounceInOut": bounce_io_curve(),
    "ElasticIn": fit(elastic_in), "ElasticOut": fit(elastic_out), "ElasticInOut": fit(elastic_io, .5),
    "Spring": fit(spring),
}

# ---------------------------------------------------------------- layout & style

S = 2                      # supersampling factor
W, H = 1920, 1200
FPS = 60
HOLD, MOVE = .45, 1.55     # seconds per leg: rest, then travel
LEG = HOLD + MOVE
CYCLE = 2 * LEG            # out and back, so the loop is seamless
TRAIL = 9                  # ghost frames behind the puck

BG = (18, 20, 25)
CELL = (28, 31, 38)
GUIDE = (46, 51, 61)
TRACK = (64, 71, 84)
CURVE = (150, 162, 182)
TEXT = (230, 233, 239)
MUTED = (125, 133, 148)
ACCENT = (255, 183, 77)

FAMILIES = ["Quad", "Cubic", "Quart", "Quint", "Sin", "Expo", "Circ", "Back", "Bounce", "Elastic"]
COLUMNS = ["In", "Out", "InOut"]

MARGIN_X, TOP = 48, 40
TITLE_H, HEADER_H = 56, 34
GAP = 10
DIVIDER = 22
ROWS = len(FAMILIES) + 1
ROW_H = (H - TOP - TITLE_H - HEADER_H - DIVIDER - 36 - GAP * (ROWS - 1)) // ROWS
COL_W = (W - 2 * MARGIN_X - GAP * 2) // 3

PLOT_W, PAD = 120, 10

lo = min(min(c(i / 2000) for i in range(2001)) for c in E.values())
hi = max(max(c(i / 2000) for i in range(2001)) for c in E.values())
print(f"value range {lo:.3f} .. {hi:.3f}, row height {ROW_H}", file=sys.stderr)


def font(path, size, weight=None):
    f = ImageFont.truetype(path, size * S)
    if weight is not None:
        try:
            axes = f.get_variation_axes()
            f.set_variation_by_axes([weight if a["name"] in (b"Weight", "Weight") else a["default"] for a in axes])
        except Exception:
            pass
    return f


SANS = "/System/Library/Fonts/SFNS.ttf"
MONO = "/System/Library/Fonts/SFNSMono.ttf"
F_TITLE = font(SANS, 30, 650)
F_SUB = font(SANS, 17, 400)
F_HEAD = font(SANS, 16, 600)
F_NAME = font(MONO, 15, 500)


def mix(a, b, k):
    return tuple(round(a[i] + (b[i] - a[i]) * k) for i in range(3))


class Cell:
    def __init__(self, name, x, y):
        self.name, self.curve = name, E[name]
        self.x, self.y = x, y
        # Curve plot: own vertical range so 0..1 fills it unless the curve overshoots.
        vals = [self.curve(i / 400) for i in range(401)]
        self.vmin, self.vmax = min(0, min(vals)), max(1, max(vals))
        self.px0, self.px1 = x + PAD, x + PAD + PLOT_W
        self.py0, self.py1 = y + PAD, y + ROW_H - PAD
        # Track: shared mapping so speeds compare across cells.
        tx0 = self.px1 + 28
        tx1 = x + COL_W - 26
        self.ty = y + ROW_H * .64
        span = (tx1 - tx0) / (hi - lo)
        self.t0 = tx0 - lo * span
        self.t1 = self.t0 + span
        self.tx0, self.tx1 = tx0, tx1

    def plot_xy(self, t, v):
        inset = 7
        py = self.py1 - inset - (v - self.vmin) / (self.vmax - self.vmin) * (self.py1 - self.py0 - 2 * inset)
        return self.px0 + t * (self.px1 - self.px0), py

    def track_x(self, v):
        return self.t0 + v * (self.t1 - self.t0)


def s(*v):
    return [c * S for c in v]


def build_cells():
    cells = []
    y = TOP + TITLE_H + HEADER_H
    for f in FAMILIES:
        for c, col in enumerate(COLUMNS):
            cells.append(Cell(f + col, MARGIN_X + c * (COL_W + GAP), y))
        y += ROW_H + GAP
    y += DIVIDER - GAP + GAP
    for c, name in enumerate(["Linear", "Spring"]):
        cells.append(Cell(name, MARGIN_X + c * (COL_W + GAP), y))
    return cells, y


def background(cells, last_y):
    img = Image.new("RGB", (W * S, H * S), BG)
    d = ImageDraw.Draw(img)
    d.text(s(MARGIN_X, TOP), "Easing", font=F_TITLE, fill=TEXT, anchor="lt")
    tw = d.textlength("Easing", font=F_TITLE) / S
    d.text(s(MARGIN_X + tw + 14, TOP + 11), "Mane.Unity  ·  AnimationCurve presets, 0 → 1", font=F_SUB, fill=MUTED, anchor="lt")
    for c, col in enumerate(COLUMNS):
        d.text(s(MARGIN_X + c * (COL_W + GAP) + PAD, TOP + TITLE_H + 6), col.upper(), font=F_HEAD, fill=MUTED, anchor="lt")
    dy = last_y - DIVIDER / 2 - GAP / 2
    d.line(s(MARGIN_X, dy, W - MARGIN_X, dy), fill=GUIDE, width=S)

    for c in cells:
        d.rounded_rectangle(s(c.x, c.y, c.x + COL_W, c.y + ROW_H), radius=8 * S, fill=CELL)
        # plot frame + 0/1 guides
        d.rectangle(s(c.px0, c.py0, c.px1, c.py1), fill=mix(CELL, BG, .55))
        for v in (0, 1):
            _, gy = c.plot_xy(0, v)
            d.line(s(c.px0, gy, c.px1, gy), fill=GUIDE, width=S)
        pts = [tuple(s(*c.plot_xy(i / 300, c.curve(i / 300)))) for i in range(301)]
        d.line(pts, fill=CURVE, width=2 * S, joint="curve")
        # name
        d.text(s(c.tx0, c.y + 12), c.name, font=F_NAME, fill=TEXT, anchor="lt")
        # track: full overshoot span dim, 0..1 brighter, end ticks
        d.line(s(c.tx0, c.ty, c.tx1, c.ty), fill=GUIDE, width=2 * S)
        d.line(s(c.t0, c.ty, c.t1, c.ty), fill=TRACK, width=2 * S)
        for tx in (c.t0, c.t1):
            d.line(s(tx, c.ty - 9, tx, c.ty + 9), fill=TRACK, width=2 * S)
    return img


def phase(time):
    """Returns (leg, eased-time 0..1) for a time in the loop."""
    time %= CYCLE
    leg = int(time // LEG)
    local = time - leg * LEG - HOLD
    return leg, min(1., max(0., local / MOVE))


def position(curve, time):
    leg, t = phase(time)
    v = curve(t)
    return v if leg == 0 else 1 - v


def dot(d, x, y, r, color):
    d.ellipse(s(x - r, y - r, x + r, y + r), fill=color)


def frame(bg, cells, n):
    img = bg.copy()
    d = ImageDraw.Draw(img)
    time = n / FPS
    _, t = phase(time)
    for c in cells:
        # time cursor + dot on the curve
        cx, cy = c.plot_xy(t, c.curve(t))
        d.line(s(cx, c.py0, cx, c.py1), fill=mix(CELL, ACCENT, .28), width=S)
        dot(d, cx, cy, 4, ACCENT)
        # ghost trail: one ghost per frame, so spacing shows speed
        for k in range(TRAIL, 0, -1):
            v = position(c.curve, time - k / FPS)
            a = (1 - k / (TRAIL + 1)) * .45
            dot(d, c.track_x(v), c.ty, 7 - k * .35, mix(CELL, ACCENT, a))
        v = position(c.curve, time)
        dot(d, c.track_x(v), c.ty, 8, ACCENT)
    return img.resize((W, H), Image.LANCZOS)


def main(out):
    cells, last_y = build_cells()
    bg = background(cells, last_y)
    total = round(CYCLE * FPS)
    ff = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for n in range(total):
        ff.stdin.write(frame(bg, cells, n).tobytes())
        if n == 0 and len(sys.argv) > 2:
            frame(bg, cells, round((HOLD + MOVE * .5) * FPS)).save(sys.argv[2])
    ff.stdin.close()
    ff.wait()
    print(f"{total} frames, {CYCLE:.2f}s loop -> {out}", file=sys.stderr)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 easing_video.py <out.mp4> [preview.png]", file=sys.stderr)
        sys.exit(1)
    main(sys.argv[1])
