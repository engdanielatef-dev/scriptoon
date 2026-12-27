"""Draws the video. Modes:  sent | wav | part k n | still   (see make.py, which calls this)"""
import os, sys, json, math, random, re, hashlib, subprocess, time, array, html
import paths
from paths import HERE
paths.fonts()
import cairo, gi
gi.require_version('Pango', '1.0'); gi.require_version('PangoCairo', '1.0')
from gi.repository import Pango, PangoCairo
import icons, director, slides, looks
JOB = sys.argv[1]; CFG = json.load(open(JOB + '/job.json', encoding='utf-8')); PT = CFG['format'] == 'portrait'; W, H = (1080, 1920) if PT else (1920, 1080); FPS = 30
CLIPS = CFG.get('clips', JOB + '/clips') + '/'; os.makedirs(CLIPS, exist_ok=True); STYLE = CFG['style']; LONG = CFG.get('long', False)

def hx(s): return tuple(int(s[i:i + 2], 16) / 255 for i in (1, 3, 5))
def cl(v, a=0., b=1.): return max(a, min(b, v))
def out(p): p = cl(p); return 1 - (1 - p) ** 3
def io(p): p = cl(p); return 4 * p ** 3 if p < .5 else 1 - (-2 * p + 2) ** 3 / 2
def back(p): p = cl(p); return 1 + 2.4 * (p - 1) ** 3 + 1.4 * (p - 1) ** 2 if p > 0 else 0
def mix(a, b, k): a, b = hx(a), hx(b); return '#%02X%02X%02X' % tuple(round(255 * (x + (y - x) * k)) for x, y in zip(a, b))
def col(c, k, a=1): c.set_source_rgba(*hx(k), a)
def surf(w=W, h=H, f=cairo.FORMAT_ARGB32): s = cairo.ImageSurface(f, w, h); return s, cairo.Context(s)
def rr(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2); c.new_path()
    for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)): c.arc(cx, cy, r, math.radians(a), math.radians(a + 90))
    c.close_path()

# ------------------------------------------------------------------ text
FO = cairo.FontOptions(); FO.set_hint_metrics(cairo.HINT_METRICS_OFF); FO.set_hint_style(cairo.HINT_STYLE_NONE); FO.set_antialias(cairo.ANTIALIAS_GRAY)
_m = surf(8, 8)[1]; _ms = {}; _wr = {}
def lay(c, s, z, f, w=None, al=0):
    l = PangoCairo.create_layout(c); PangoCairo.context_set_font_options(l.get_context(), FO); l.context_changed(); d = Pango.FontDescription(f); d.set_absolute_size(z * Pango.SCALE); l.set_font_description(d)
    if w: l.set_width(int(w * Pango.SCALE)); l.set_alignment([Pango.Alignment.LEFT, Pango.Alignment.CENTER, Pango.Alignment.RIGHT][int(al * 2)]); l.set_wrap(Pango.WrapMode.WORD_CHAR)
    l.set_text(s, -1); return l
def ms(s, z, f):
    k = (s, round(z, 1), f)
    if k not in _ms:
        if len(_ms) > 20000: _ms.clear()
        l = lay(_m, s, z, f); _ms[k] = (l.get_size()[0] / Pango.SCALE, l.get_size()[1] / Pango.SCALE)
    return _ms[k]
def wrap(s, z, f, w, lh=1.22):
    """-> (words [(text,x,line)], line widths, height)"""
    k = (s, round(z, 1), f, round(w))
    if k in _wr: return _wr[k]
    sp = ms('a b', z, f)[0] - ms('ab', z, f)[0]; o = []; lw = [0]; x = 0
    for t in s.split():
        q = ms(t, z, f)[0]
        while q > w and len(t) > 4:       # a single word wider than the box
            n = max(2, int(len(t) * w / q) - 1)
            if x: lw.append(0); x = 0
            o.append((t[:n], 0, len(lw) - 1)); lw[-1] = ms(t[:n], z, f)[0]; t = t[n:]; q = ms(t, z, f)[0]; lw.append(0)
        if x and x + q > w: lw.append(0); x = 0
        o.append((t, x, len(lw) - 1)); lw[-1] = x + q; x += q + sp
    if len(_wr) > 6000: _wr.clear()
    _wr[k] = (o, lw, len(lw) * z * lh); return _wr[k]
def text(c, x, y, s, z, f, k, w=1e5, al=0, e=9, mode=None, a=1, lh=1.22, hl=(), hk=None):
    """x is the left of the box, y the top. e = seconds since the text started."""
    o, lw, h = wrap(s, z, f, w, lh); mode = mode or TH.mode; n = len(o); d = min(1.1, .05 * n + .15)
    if w > 9e4: w = lw[0] if al == 0 else 0
    pen = None
    for i, (t, dx, ln) in enumerate(o):
        X = x + dx + (w - lw[ln]) * al; Y = y + (ln + .5) * z * lh; q = ms(t, z, f); kk = hk if hk and t.strip('.,?!:;“”"\'').lower() in hl else k
        p = cl((e - i / max(1, n) * d) / (.16 if mode == 'write' else .38))
        if p <= 0: break
        c.save()
        if mode == 'write':
            if p < 1: c.rectangle(X - 4, Y - z, (q[0] + 8) * p, 2 * z); c.clip(); pen = (X + q[0] * p, Y + z * .2 + math.sin(p * 9) * z * .2)
            col(c, kk, a)
        else: c.translate(0, (1 - out(p)) * z * .55); col(c, kk, a * cl(p * 1.6))
        l = lay(c, t, z, f); c.move_to(X, Y - q[1] / 2); PangoCairo.show_layout(c, l); c.restore(); c.new_path()
    if pen: TH.pen(c, *pen)
    return h
def one(c, x, y, s, z, f, k, al=.5, a=1):
    l = lay(c, s, z, f); q = ms(s, z, f); c.move_to(x - q[0] * al, y - q[1] / 2); col(c, k, a); PangoCairo.show_layout(c, l); c.new_path()
def fitz(s, z, f, w): q = ms(s, z, f)[0]; return z if q <= w else z * w / q

# ------------------------------------------------------------------ styles
class Style:
    boxed = False; slow = False; sheet = '#0B0E13'; capbg = None; mode = 'rise'; HD, BD = 'Archivo ExtraBold', 'Archivo SemiBold'; amb = 0; upper = False; zt = 1.; zb = 1.
    def pen(s, c, x, y): pass
    def on(s, i): return '#12161B' if STYLE == 'dark' else '#FFFFFF' if STYLE != 'motion' else s.pal(i)[0] if i % 4 != 1 else '#FFF9F0'
    def ink(s, i): return s.INK
    def ac(s, i, j=0): return s.AC[(i + j) % len(s.AC)]
    def icon(s, c, n, x, y, z, e, i, j=0): icons_draw(c, n, x, y, z, e, s.ac(i, j), z * .055)
    def cap(s, i): return ('#000000', '#FFFFFF', s.ac(i))
def icons_draw(c, n, x, y, z, e, k, lw): col(c, k); return icons.draw(c, n, x, y, z, io(e / .9), max(3, lw))

class Board(Style):
    mode = 'write'; HD, BD = 'Kalam Bold', 'Patrick Hand'; zt = 1.04; zb = 1.12
    def __init__(s, dark):
        s.dark = dark
        if dark: s.BG, s.INK, s.SUB, s.AC, s.DOT = '#12161B', '#F4F1E8', '#AEB7BF', ['#FFD166', '#5CC8F5', '#FF7B72', '#7EE2A0'], '#2A323B'
        else: s.BG, s.INK, s.SUB, s.AC, s.DOT = '#FBFBF8', '#1D2129', '#5B6270', ['#1F62E0', '#E03A3E', '#0F8F6B', '#E77708'], '#DADDE0'
        s.b = None
    def bg(s, c, i, t, dx=0):
        if s.b is None:
            s.b, q = surf(W + 60, H, cairo.FORMAT_RGB24); col(q, s.BG); q.paint(); col(q, s.DOT)
            for y in range(30, H, 60):
                for x in range(0, W + 60, 60): q.arc(x, y, 2.4, 0, 7); q.fill()
        c.set_source_surface(s.b, -((-dx) % 60), 0); c.paint()
    def pen(s, c, x, y):
        c.save(); c.translate(x, y); c.rotate(.62); k = s.AC[0]; rr(c, -9, -118, 18, 92, 6); col(c, '#E9E9E9' if s.dark else '#2B2F38'); c.fill(); rr(c, -9, -52, 18, 30, 3); col(c, k); c.fill(); c.move_to(-6, -22); c.line_to(6, -22); c.line_to(0, 0); c.close_path(); col(c, k); c.fill(); c.restore()
    def box(s, c, x, y, w, h, e, i, j=0):
        """hand-drawn frame"""
        r = random.Random(int(w + h) + j); p = io(e / .55); P = [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y - 2)]; tot = 2 * (w + h); left = tot * p
        if e > .3: rr(c, x, y, w, h, 14); col(c, s.ac(i, j), (.10 if s.dark else .08) * cl((e - .3) / .3)); c.fill()
        c.new_path(); c.move_to(*P[0])
        for a, b in zip(P, P[1:]):
            d = math.dist(a, b); q = min(1, left / d); mx, my = (a[0] + b[0]) / 2 + r.uniform(-5, 5), (a[1] + b[1]) / 2 + r.uniform(-4, 4); X, Y = a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q; c.curve_to(a[0] + (mx - a[0]) * q * .66, a[1] + (my - a[1]) * q * .66, a[0] + (mx - a[0]) * q, a[1] + (my - a[1]) * q, X, Y); left -= d
            if left <= 0: break
        col(c, s.ac(i, j)); c.set_line_width(4.5); c.set_line_cap(1); c.set_line_join(1); c.stroke()
        return s.INK
    def title(s, c, x, y, t, z, w, al, e, i):
        h = text(c, x, y, t, z, s.HD, s.INK, w, al, e); o, lw, _ = wrap(t, z, s.HD, w); p = io((e - .5) / .45)
        if p > 0:
            L = min(max(lw), w); X = x + (w - L) * al; Y = y + h + 4; c.new_path()
            for q in range(int(40 * p) + 1): u = q / 40; c.line_to(X + L * u, Y + 5 * math.sin(u * 7) - 6 * u)
            col(c, s.ac(i)); c.set_line_width(7); c.set_line_cap(1); c.stroke()
    def bullet(s, c, x, y, z, e, i, j, num):
        if num: col(c, s.ac(i, j)); c.new_path(); c.arc(x, y, z * .62, -1.5, -1.5 + 6.5 * io(e / .35)); c.set_line_width(4.5); c.stroke(); e > .2 and one(c, x, y, str(num), z * .8, s.HD, s.ac(i, j))
        else: p = io(e / .3); c.move_to(x - z * .4, y); c.line_to(x - z * .4 + z * .8 * p, y); (p > .7 and (c.move_to(x + z * .1, y - z * .25), c.line_to(x + z * .4, y), c.line_to(x + z * .1, y + z * .25))); col(c, s.ac(i, j)); c.set_line_width(5); c.set_line_cap(1); c.set_line_join(1); c.stroke()

class Motion(Style):
    HD, BD = 'Archivo Black', 'Archivo SemiBold'; amb = 1; zt = .98
    P = [('#1238E8', '#FFFFFF', '#C8FF3D', '#2A50FF'), ('#FF4F2E', '#FFF9F0', '#1B1210', '#FF6A48'), ('#0D1B1E', '#F2FFFB', '#22E5A4', '#15292D'), ('#FFC42E', '#17120A', '#D8232A', '#FFD25C')]
    def pal(s, i): return s.P[i % 4]
    def ink(s, i): return s.pal(i)[1]
    INK = '#FFFFFF'; SUB = None
    def ac(s, i, j=0): return s.pal(i)[2]
    def bg(s, c, i, t, dx=0):
        b, _, a, d = s.pal(i); col(c, b); c.paint(); m = min(W, H)
        for q, (x, y, z) in enumerate(((.88, .16, .34), (.06, .92, .27))):
            X, Y = W * x + math.sin(t * .35 + q * 2) * 40, H * y + math.cos(t * .28 + q) * 34; c.new_path(); c.arc(X, Y, m * z, 0, 7); col(c, d); c.fill(); c.arc(X, Y, m * z * .62, 0, 7); col(c, b); c.fill()
        c.save(); c.translate(W * (.60 if not PT else .16), H * .06); c.rotate(t * .12); c.rectangle(-26, -26, 52, 52); col(c, d); c.fill(); c.restore()
    def box(s, c, x, y, w, h, e, i, j=0):
        p = back(e / .45); c.translate(x + w / 2, y + h / 2); c.scale(max(.001, p), max(.001, p)); c.translate(-x - w / 2, -y - h / 2); k = s.pal(i); rr(c, x, y, w, h, 22); col(c, k[1]); c.fill(); return k[0] if i % 4 != 1 else '#1B1210'
    def title(s, c, x, y, t, z, w, al, e, i):
        o, lw, h = wrap(t, z, s.HD, w); p = io(e / .45); L = max(lw); X = x + (w - L) * al; rr(c, X - 22, y - 8, (L + 44) * p, h + 16, 12); col(c, s.ac(i)); c.fill(); c.save(); c.rectangle(X - 22, y - 20, (L + 44) * p, h + 40); c.clip(); text(c, x, y, t, z, s.HD, s.pal(i)[0] if i % 4 != 1 else '#FFF9F0', w, al, e - .1); c.restore()
    def bullet(s, c, x, y, z, e, i, j, num):
        p = back(e / .35); c.save(); c.translate(x, y); c.scale(max(p, .001), max(p, .001)); rr(c, -z * .6, -z * .6, z * 1.2, z * 1.2, z * .3); col(c, s.ac(i)); c.fill(); k = s.pal(i)[0] if i % 4 != 1 else '#FFF9F0'
        if num: one(c, 0, 0, str(num), z * .8, s.HD, k)
        else: c.move_to(-z * .18, -z * .28); c.line_to(z * .28, 0); c.line_to(-z * .18, z * .28); c.close_path(); col(c, k); c.fill()
        c.restore()
    def icon(s, c, n, x, y, z, e, i, j=0):
        p = back(e / .5); c.save(); c.translate(x, y); c.scale(max(p, .001), max(p, .001)); c.arc(0, 0, z * .5, 0, 7); col(c, s.ac(i)); c.fill(); icons_draw(c, n, 0, 0, z * .58, e - .2, s.pal(i)[0] if i % 4 != 1 else '#FFF9F0', z * .042); c.restore()

class Anim(Style):
    HD, BD = 'Archivo ExtraBold', 'Archivo SemiBold'; amb = 1; INK = '#1F2A44'; SUB = '#56617A'; AC = ['#EF5B4C', '#2F7DE1', '#14997A', '#E08A00']; zt = .95
    SKY = [('#D6ECFA', '#A9D8B8', '#8CC7A1'), ('#FDE7CF', '#F3C08F', '#E9A874'), ('#E3E4FA', '#B9BCE8', '#A2A6DC')]
    def bg(s, c, i, t, dx=0):
        a, b, d = s.SKY[i // 3 % 3]; col(c, a); c.paint(); col(c, '#FFFFFF', .55); c.arc(W * .8, H * .17, 80, 0, 7); c.fill()
        for q in range(3):
            x = (q * W * .42 + t * (9 + 3 * q)) % (W + 420) - 210; y = H * (.10 + .07 * q); col(c, '#FFFFFF', .6)
            for ox, oy, r in ((-60, 8, 34), (0, -8, 50), (58, 8, 36)): c.arc(x + ox, y + oy, r, 0, 7); c.fill()
            rr(c, x - 94, y + 6, 188, 38, 19); c.fill()
        for k, y, A, f in ((b, .74, 46, 1.3), (d, .84, 30, 2.1)):
            c.new_path(); c.move_to(0, H); [c.line_to(x, H * y + A * math.sin(x / W * f * 3.1 + f + i // 3)) for x in range(0, W + 40, 40)]; c.line_to(W, H); c.close_path(); col(c, k); c.fill()
    def box(s, c, x, y, w, h, e, i, j=0):
        p = back(e / .45); c.translate(x + w / 2, y + h / 2 + (1 - out(e / .45)) * 60); c.scale(max(.001, p), max(.001, p)); c.translate(-x - w / 2, -y - h / 2)
        rr(c, x + 3, y + 9, w, h, 24); col(c, '#1F2A44', .13); c.fill(); rr(c, x, y, w, h, 24); col(c, '#FFFFFF'); c.fill(); return s.INK
    def title(s, c, x, y, t, z, w, al, e, i): text(c, x, y, t, z, s.HD, s.INK, w, al, e)
    bullet = lambda s, c, x, y, z, e, i, j, num: Anim.bl(s, c, x, y, z, e, i, j, num)
    def bl(s, c, x, y, z, e, i, j, num):
        p = back(e / .35); c.save(); c.translate(x, y); c.scale(max(p, .001), max(p, .001)); c.arc(0, 0, z * .62, 0, 7); col(c, s.ac(i, j)); c.fill()
        if num: one(c, 0, 0, str(num), z * .8, s.HD, '#FFFFFF')
        else: c.move_to(-z * .25, 0); c.line_to(-z * .05, z * .2); c.line_to(z * .28, -z * .2); col(c, '#FFFFFF'); c.set_line_width(z * .13); c.set_line_cap(1); c.set_line_join(1); c.stroke()
        c.restore()
    def icon(s, c, n, x, y, z, e, i, j=0):
        p = back(e / .5); c.save(); c.translate(x, y); c.scale(max(p, .001), max(p, .001)); c.arc(0, 0, z * .5, 0, 7); col(c, s.ac(i, j)); c.fill(); icons_draw(c, n, 0, 0, z * .56, e - .2, '#FFFFFF', z * .045); c.restore()
TH = dict(dict(dark=lambda: Board(True), white=lambda: Board(False), motion=Motion, animation=Anim), **looks.init(globals()))[STYLE]()
if STYLE in ('dark', 'white'): TH.boxed = True
if STYLE == 'dark': TH.sheet = '#1D242D'

def presenter(c, x, y, s, t, talk, wave):
    """flat teacher; (x,y) is the bottom centre; talk 0..1 opens the mouth; wave 0..1 raises the hand"""
    c.save(); c.translate(x, y); c.scale(s, s); br = math.sin(t * 1.7) * 3; SK, SK2, HA, SH, SH2 = '#E9B48C', '#D79A70', '#2A2230', '#2F7DE1', '#2567BF'
    def limb(P, k, lw): c.new_path(); c.move_to(*P[0]); c.curve_to(*P[1], *P[1], *P[2]); col(c, k); c.set_line_width(lw); c.set_line_cap(1); c.stroke()
    limb(((118, -235 + br), (190, -120), (150, -20)), SH2, 62)                                  # resting arm
    c.new_path(); c.move_to(-150, 0); c.curve_to(-165, -200, -150, -275 + br, -70, -290 + br); c.line_to(70, -290 + br); c.curve_to(150, -275 + br, 165, -200, 150, 0); c.close_path(); col(c, SH); c.fill()
    c.rectangle(-34, -335 + br, 68, 62); col(c, SK2); c.fill(); c.new_path(); c.arc(0, -284 + br, 42, 0, math.pi); col(c, SK2); c.fill()
    hy = -430 + br + math.sin(t * 2.3) * 2; c.save(); c.translate(0, hy); c.rotate(math.sin(t * .9) * .035)
    c.arc(-92, 8, 20, 0, 7); c.arc(92, 8, 20, 0, 7); col(c, SK2); c.fill()
    rr(c, -92, -108, 184, 218, 86); col(c, SK); c.fill()
    c.new_path(); c.move_to(-98, -12); c.curve_to(-118, -150, -30, -152, 10, -146); c.curve_to(96, -150, 112, -80, 98, -12); c.curve_to(88, -62, 60, -72, 10, -70); c.curve_to(-50, -66, -84, -62, -98, -12); c.close_path(); col(c, HA); c.fill()
    bl = (t % 3.4) < .12; lx = math.sin(t * .7) * 5
    for d in (-1, 1):
        if bl: c.move_to(d * 38 - 13, 0); c.line_to(d * 38 + 13, 0); col(c, HA); c.set_line_width(5); c.stroke()
        else: c.new_path(); c.arc(d * 38 + lx, 0, 11, 0, 7); col(c, HA); c.fill(); c.arc(d * 38 + lx + 4, -4, 3.5, 0, 7); col(c, '#FFFFFF'); c.fill()
        c.move_to(d * 56, -30 - wave * 5); c.line_to(d * 24, -34 - wave * 7); col(c, HA); c.set_line_width(7); c.set_line_cap(1); c.stroke()
        c.new_path(); c.arc(d * 38, 1, 29, 0, 7); col(c, HA); c.set_line_width(5); c.stroke()
    c.move_to(-9, -2); c.line_to(9, -2); c.stroke()
    c.new_path(); c.move_to(2, 14); c.curve_to(12, 30, 6, 36, -5, 34); col(c, SK2); c.set_line_width(6); c.stroke()
    m = talk * 26
    if m < 4: c.new_path(); c.arc(0, 42, 26, .5, 2.64); col(c, '#8E3B34'); c.set_line_width(6); c.stroke()
    else: c.save(); c.translate(0, 62); c.scale(25 - talk * 4, 4 + m * .75); c.new_path(); c.arc(0, 0, 1, 0, 7); c.restore(); col(c, '#7A2B2B'); c.fill()
    c.restore(); w = io(wave); hx_, hy_ = -150 - 105 * w, -30 - 290 * w + math.sin(t * 3) * 6 * w                      # pointing arm, towards the cards
    limb(((-112, -240 + br), (-205 - 10 * w, -130 - 40 * w), (hx_, hy_)), SH2, 62); c.new_path(); c.arc(hx_, hy_, 33, 0, 7); col(c, SK); c.fill()
    if w > .3: limb(((hx_ - 14, hy_ - 12), (hx_ - 28, hy_ - 30), (hx_ - 44, hy_ - 48)), SK, 17)
    c.restore()

# ------------------------------------------------------------------ blocks: h(w,k) and d(c,x,y,w,k,E,i)   E(cue)=seconds since cue
NOTE = 'Lalezar'
class Row:
    dur = 1.7
    def __init__(s, q, hd, sub, ic, num): s.cues = [q]; s.q, s.hd, s.sub, s.num = q, hd, sub, num
    def z(s, k): return 54 * k * TH.zb, 42 * k * TH.zb
    def h(s, w, k): a, b = s.z(k); g = a * 1.7; p = pad(k); return wrap(s.hd, a, TH.BD, w - g - p)[2] + (wrap(s.sub, b, TH.BD, w - g - p)[2] + 4 if s.sub else 0) + p
    def d(s, c, x, y, w, k, E, i, j):
        e = E(s.q)
        if e <= 0: return
        a, b = s.z(k); g = a * 1.7; p = pad(k); c.save(); ink, sub = TH.ink(i), TH.SUB or TH.ink(i)
        if STYLE == 'animation': ink = TH.box(c, x, y, w, s.h(w, k), e, i, j); x += p / 2
        TH.bullet(c, x + a * .75, y + p / 2 + a * .61, a, e, i, j, s.num); h = text(c, x + g, y + p / 2, s.hd, a, TH.BD, ink, w - g - p, 0, e - .12)
        if s.sub: text(c, x + g, y + p / 2 + h + 4, s.sub, b, TH.BD, sub, w - g - p, 0, e - .5, a=.85 if not TH.SUB else 1)
        c.restore()
def pad(k): return (44 if STYLE == 'animation' else 14) * k
class Big:
    dur = 1.7
    def __init__(s, q, t, kind): s.cues = [q]; s.q, s.t, s.kind = q, t, kind; w = [x.strip('.,?!:;“”"\'').lower() for x in t.split()]; g = [x for x in w if x not in director.STOP and len(x) > 3]; s.hl = {max(g, key=len)} if g else ()
    def z(s, k): return (92 if len(s.t) < 34 else 74) * k * TH.zt
    def h(s, w, k): return wrap(s.t, s.z(k), TH.HD, w, 1.16)[2] + 24 * k
    def d(s, c, x, y, w, k, E, i, j):
        e = E(s.q)
        if e > 0: text(c, x, y + 12 * k, s.t, s.z(k), TH.HD, TH.ink(i), w, .5 if s.c else 0, e, lh=1.16, hl=s.hl, hk=TH.ac(i))
    c = False
class Def:
    dur = 1.9
    def __init__(s, q, a, b): s.cues = [q]; s.q, s.a, s.b = q, a, b
    def h(s, w, k): p = 38 * k; return wrap(s.a, 66 * k, TH.HD, w - 2 * p)[2] + wrap(s.b, 48 * k * TH.zb, TH.BD, w - 2 * p)[2] + 2 * p
    def d(s, c, x, y, w, k, E, i, j):
        e = E(s.q)
        if e <= 0: return
        p = 38 * k; c.save(); H_ = s.h(w, k); ink = TH.box(c, x, y, w, H_, e, i, j); h = text(c, x + p, y + p * .9, s.a, 66 * k, TH.HD, TH.ac(i, j) if STYLE != 'motion' else ink, w - 2 * p, 0, e - .25); text(c, x + p, y + p + h, s.b, 48 * k * TH.zb, TH.BD, ink, w - 2 * p, 0, e - .55); c.restore()
class Cards:
    dur = 1.5
    def __init__(s, q, it): s.it = it; s.cues = [a[0] for a in it]; s.ic = all(a[2] for a in it)
    def g(s, w, k):
        n = len(s.it); cols = (2 if n in (2, 4) else 1 if n == 3 and not s.ic else min(3, n)) if PT or w < 900 else (n if n <= 4 else 3); g = 26 * k; cw = (w - g * (cols - 1)) / cols; z = min(fitz(a[1], 54 * k * TH.zb, TH.BD, cw - 30 * k) for a in s.it); return cols, g, cw, z, (250 if s.ic else 118) * k
    def h(s, w, k): cols, g, _, _, h = s.g(w, k); n = math.ceil(len(s.it) / cols); return n * h + (n - 1) * g
    def d(s, c, x, y, w, k, E, i, j):
        cols, g, cw, z, h = s.g(w, k); N = len(s.it)
        for n, (q, t, ic) in enumerate(s.it):
            e = E(q)
            if e <= 0: continue
            last = N - N % cols if N % cols else N; ox = (cols - N % cols) * (cw + g) / 2 if n >= last else 0; X, Y = x + ox + n % cols * (cw + g), y + n // cols * (h + g); c.save(); ink = TH.box(c, X, Y, cw, h, e, i, n)
            if ic: icons_draw(c, ic, X + cw / 2, Y + 95 * k, 120 * k, e - .2, TH.ac(i, n) if STYLE != 'motion' else ink, 6 * k)
            text(c, X, Y + (178 * k if ic else h / 2 - z * .61), t, z, TH.BD, ink, cw, .5, e - .3); c.restore()
class Stat:
    dur = 1.6
    def __init__(s, q, n, t): s.cues = [q]; s.q, s.n, s.t = q, n, t; s.v = float(n['n'].replace(',', '')); s.dec = len(n['n'].split('.')[1]) if '.' in n['n'] else 0
    def lab(s, v): return s.n['pre'] + (f'{v:,.{s.dec}f}' if ',' in s.n['n'] or s.v < 1000 else f'{v:.0f}') + ('%' if s.n['u'] == '%' else (' ' + s.n['u'] if s.n['u'] else ''))
    def z(s, w, k): return fitz(s.lab(s.v), 170 * k, TH.HD, w)
    def h(s, w, k): return s.z(w, k) * 1.15 + wrap(s.t, 46 * k * TH.zb, TH.BD, w)[2]
    def d(s, c, x, y, w, k, E, i, j):
        e = E(s.q)
        if e <= 0: return
        z = s.z(w, k); p = out(e / 1.1); one(c, x + (w / 2 if s.c else 0), y + z * .56, s.lab(s.v * p), z, TH.HD, TH.ac(i, j), .5 if s.c else 0, cl(e / .2)); text(c, x, y + z * 1.15, s.t, 46 * k * TH.zb, TH.BD, TH.ink(i), w, .5 if s.c else 0, e - .3)
    c = False
class Code:
    dur = .1
    def __init__(s, q, t): s.ln = t.split('\n')[:22]; s.cues = [q]; s.q = q; s.dur = min(4, .22 * len(s.ln) + .5)
    F = 'DejaVu Sans Mono Bold'
    def z(s, w, k): return min(40 * k, (w - 80 * k) / max(1, max(ms(l or ' ', 100, s.F)[0] for l in s.ln)) * 100)
    def h(s, w, k): return len(s.ln) * s.z(w, k) * 1.45 + 70 * k
    KW = re.compile(r'(&lt;/?[\w!]+|/?&gt;)|(&quot;.*?&quot;|&#x27;.*?&#x27;)|(//.*$|#\s.*$)|\b(function|def|class|return|if|else|elif|for|while|import|from|var|let|const|new|true|false|null|None|True|False|public|private|static|void|int|float|string|echo|print|SELECT|FROM|WHERE|INSERT|UPDATE|DELETE|JOIN)\b')
    def d(s, c, x, y, w, k, E, i, j):
        e = E(s.q)
        if e <= 0: return
        c.save(); z = s.z(w, k); rr(c, x, y, w, s.h(w, k), 18); col(c, TH.sheet, cl(e / .3)); c.fill()
        for n, l in enumerate(s.ln):
            p = cl((e - .25 - n * .2) / .22)
            if p <= 0: break
            q = s.KW.sub(lambda m: '<span foreground="%s">%s</span>' % (('#7FB8FF', '#8FE0A6', '#8892A0', '#FFC85A')[[bool(g) for g in m.groups()].index(True)], m[0]), html.escape(l)); L = lay(c, '', z, s.F); L.set_markup(q); Y = y + 35 * k + n * z * 1.45; c.save(); c.rectangle(x, Y, 40 * k + (w - 40 * k) * p, z * 1.45); c.clip(); c.move_to(x + 40 * k, Y); col(c, '#E8EDF2'); PangoCairo.show_layout(c, L); c.restore()
        c.restore()
class Table:
    def __init__(s, q, r): s.r = r[:9]; s.cues = [q]; s.q = q; s.dur = .4 * len(s.r) + 1
    def g(s, w, k):
        n = len(s.r[0]); m = [min(20, max(5, max(len(r[a]) for r in s.r))) for a in range(n)]; W_ = [w * a / sum(m) for a in m]; z = 42 * k * TH.zb; return W_, z, [max(wrap(t, z, TH.BD, a - 30 * k)[2] if t else z for t, a in zip(r, W_)) + 26 * k for r in s.r]
    def h(s, w, k): return sum(s.g(w, k)[2])
    def d(s, c, x, y, w, k, E, i, j):
        e = E(s.q)
        if e <= 0: return
        W_, z, H_ = s.g(w, k); ink = TH.ink(i); Y = y
        if STYLE in ('animation', 'motion'): c.save(); ink = TH.box(c, x, y, w, sum(H_), e, i, j)
        for n, (r, h) in enumerate(zip(s.r, H_)):
            X = x; q = e - .2 - n * .35
            if q <= 0: break
            for t, a in zip(r, W_): t and text(c, X + 15 * k, Y + 13 * k, t, z, TH.BD if n else TH.HD, ink if n else (TH.ac(i) if STYLE != 'motion' else ink), a - 30 * k, .5, q); X += a
            Y += h
            if n < len(s.r) - 1: c.move_to(x + 10, Y); c.line_to(x + 10 + (w - 20) * io(q / .4), Y); col(c, ink, .9 if n == 0 else .25); c.set_line_width(4 if n == 0 else 2); c.stroke()
        if STYLE in ('animation', 'motion'): c.restore()
class Quiz:
    dur = 1.5
    def __init__(s, q, v): s.v = v; s.n = len(v['opts']); s.cues = ['q'] + ['o%d' % i for i in range(s.n)] + ['a0']; s.at = v['ans'] if not s.n else ''
    def g(s, w, k): a = 58 * k * TH.zb; b = 50 * k * TH.zb; hq = wrap(s.v['text'], a, TH.BD, w)[2]; O = [wrap(o, b, TH.BD, w - 190 * k)[2] + 30 * k for o in s.v['opts']]; return a, b, hq, O
    def h(s, w, k): a, b, hq, O = s.g(w, k); return (78 * k if s.v['src'] else 0) + hq + 28 * k + sum(O) + 16 * k * len(O) + (wrap(s.at, b, TH.BD, w - 60 * k)[2] + 60 * k if s.at else 0)
    def d(s, c, x, y, w, k, E, i, j):
        e = E('q')
        if e <= 0: return
        a, b, hq, O = s.g(w, k); ink = TH.ink(i); done = E('a0')
        if s.v['src']: z = fitz(s.v['src'], 38 * k, TH.HD, w - 50); L = ms(s.v['src'], z, TH.HD)[0]; rr(c, x, y, (L + 44 * k) * io(e / .4), 58 * k, 12); col(c, TH.ac(i)); c.fill(); e > .3 and one(c, x + 22 * k, y + 29 * k, s.v['src'], z, TH.HD, TH.on(i), 0); y += 78 * k
        text(c, x, y, s.v['text'], a, TH.BD, ink, w, 0, e - .1); y += hq + 28 * k
        for n, (o, h) in enumerate(zip(s.v['opts'], O)):
            q = E('o%d' % n)
            if q > 0:
                c.save(); K_ = TH.box(c, x, y, w, h, q, i, n); ok = n == s.v['right'] and done > 0; al = 1 if ok or done <= 0 or s.v['right'] is None else 1 - .6 * cl(done / .3)
                if ok: rr(c, x, y, w * io(done / .4), h, 14); col(c, '#1E9E62'); c.fill(); K_ = '#FFFFFF' if done > .2 else K_
                one(c, x + 55 * k, y + h / 2, 'ABCDEF'[n], b * 1.1, TH.HD, K_ if ok or STYLE == 'motion' else TH.ac(i, n), .5, al); text(c, x + 105 * k, y + 15 * k, o, b, TH.BD, K_, w - 190 * k, 0, q - .15, a=al)
                if ok and done > .3: col(c, '#FFFFFF'); icons.draw(c, 'check', x + w - 48 * k, y + h / 2, 58 * k, io((done - .3) / .5), 5)
                c.restore()
            y += h + 16 * k
        if s.at and done > 0: c.save(); h = wrap(s.at, b, TH.BD, w - 60 * k)[2] + 40 * k; K_ = TH.box(c, x, y + 10 * k, w, h, done, i, 2); text(c, x + 30 * k, y + 30 * k, s.at, b, TH.BD, K_, w - 60 * k, 0, done - .2); c.restore()
MK = dict(row=Row, big=Big, cards=Cards, stat=Stat, code=Code, table=Table, quiz=Quiz); MK['def'] = Def; MK.update(slides.init(globals()))

# ------------------------------------------------------------------ speech and timing
SAY = [(r'\bTT284\b', 'T T two eighty-four'), (r'\bTM298\b', 'T M two ninety-eight'), (r'\bTM240\b', 'T M two forty'), (r'\bMT101\b', 'M T one oh one'), (r'\bMySQL\b', 'My S Q L'), (r'\bSQL\b', 'S Q L'), (r'\bAJAX\b', 'Ajax'), (r'\bASP\.NET\b', 'A S P dot net'), (r'(?<!\w)\.NET\b', 'dot net'), (r'\be\.g\.', 'for example'), (r'\bi\.e\.', 'that is'), (r'https?://(?:www\.)?', ''), (r'(?<=\w)\.(com|net|org|io|dev|js|py|html|php|css)\b', r' dot \1'), (r'[“”"]', ''), (r'[’‘]', "'"), (r'\s&\s', ' and '), (r'\s[—–]\s', ', '), (r'…', '.')] + [(r'\b%s\b' % a, ' '.join(a)) for a in 'HTTP HTTPS FTP HTML XML RPC PHP IBM CSS URL API IIS UDDI WSDL SMTP CPU GPU SJF SRTF FCFS SMP JSP SOA DNS IP TCP UDP USB SSD TV UI UX AI PDF OS VPN LLM CEO USA UK ISP'.split()]
def spoken(s):
    s = slides.maths(s)
    for a, b in SAY: s = re.sub(a, b, s)
    return re.sub(r'\s+', ' ', s).strip()
key = lambda s: hashlib.md5(spoken(s).encode()).hexdigest()
def clip(s):
    with open(CLIPS + key(s) + '.pcm', 'rb') as h: return array.array('h', h.read())
def clen(s):
    try: return os.path.getsize(CLIPS + key(s) + '.pcm') / 48000
    except OSError: return None
SC = director.build(open(JOB + '/script.txt', encoding='utf-8').read(), PT)
def timeline(est=False):
    t = .35 if PT else .7; o = []; sp = CFG['speed']; g1, g2, gp, ga, gb = (.16, .3, .12, .15, .3) if PT else (.34, .55, .3, .35, .6)
    for i, sc in enumerate(SC):
        T0 = 0 if not i else t - .2; C = {}; ln = []; t += ga
        for s, mk, kind in sc['say']:
            d = None if est else clen(s)
            if d is None:
                if not est: raise SystemExit('missing voice clip: ' + s)
                d = (len(spoken(s)) * .0575 + .35) / sp
            if kind == 'p': t += gp
            for m, pos in mk: C[m] = t + max(0, d - .25) * pos / max(1, len(s)) - (.1 if pos else .05)
            ln.append((t, t + d, s, kind)); t += d + (2.6 if kind == 'Q' else g2 if s[-1] in '.?!' and not PT else g1)
        t += gb; o.append(dict(a=T0, b=t - .2, C=C, ln=ln))
    o[-1]['b'] = t + .5; return o
def balance(s, z, f, w):
    if ms(s, z, f)[0] <= w: return [s]
    q = s.split(); P = [(' '.join(q[:i]), ' '.join(q[i:])) for i in range(1, len(q))]; P = [p for p in P if max(ms(v, z, f)[0] for v in p) <= w]
    return list(min(P, key=lambda p: abs(len(p[0]) - len(p[1])) - (14 if p[0][-1] in '.?,:' else 0))) if P else None
def captions(ln):
    o = []
    if PT:                                  # 2-4 words at a time
        for a, b, s, k in ln:
            if k == 'Q': continue
            w = s.split(); g = [[]]
            for x in w:
                if g[-1] and (len(' '.join(g[-1] + [x])) > 21 or len(g[-1]) >= 4 or g[-1][-1][-1] in ',.;:?!'): g.append([])
                g[-1].append(x)
            if len(g) > 1 and len(g[-1]) == 1 and len(g[-2]) > 2 and g[-2][-1][-1] not in ',.;:?!': g[-1].insert(0, g[-2].pop())
            n = 0; T_ = len(s); q = lambda v: a + (b - .12 - a) * v / T_
            for u in g:
                st = []; n0 = n
                for x in u: st.append(q(n)); n += len(x) + 1
                o.append((q(n0) - .04, q(n) - .04, u, st))
            o[-1] = (o[-1][0], b + .2, *o[-1][2:])
        return [(a, min(b, o[i + 1][0]) if i + 1 < len(o) else b, c, d) for i, (a, b, c, d) in enumerate(o)]
    def go(s, a, b):
        r = balance(s, 44, CF, 1500)
        if r: o.append((a, b, r, None)); return
        e = [i + 1 for i in range(8, len(s) - 9) if s[i] in '.?,:;' and s[i + 1] == ' '] or [i for i, ch in enumerate(s) if ch == ' ' and i] or [len(s) // 2]; k = min(e, key=lambda i: abs(i - len(s) / 2)); m = a + (b - a) * k / len(s); go(s[:k].strip(), a, m); go(s[k:].strip(), m, b)
    for a, b, s, k in ln:
        if k != 'Q': go(s, a - .05, b + .25)
    return o
CF = 'Archivo SemiBold'
AMP = None
def amp(t):
    global AMP
    if AMP is None:
        try: AMP = open(JOB + '/amp.bin', 'rb').read()
        except OSError: AMP = b''
    i = int(t * FPS); return AMP[i] / 255 if 0 <= i < len(AMP) else (abs(math.sin(t * 11)) if not AMP else 0)

# ------------------------------------------------------------------ scenes
class Scene:
    def __init__(s, i, tl):
        s.i, s.sc, s.t = i, SC[i], tl[i]; s.a, s.b = s.t['a'], s.t['b']; s.cap = captions(s.t['ln']); s.bl = [MK[e[0]](*e[1:]) for e in s.sc['els']]; s.pause = [(a, b) for a, b, _, k in s.t['ln'] if k == 'Q']
        s.ti = s.sc['title']; s.hero = s.sc['hero'] if STYLE != 'animation' else None; s.notes = s.sc['notes']; s.ck = s.cs = s.ec = None; s.fit()
        s.cues = sorted({s.K(q) + d for b in s.bl for q in b.cues for d in (0,)}); s.busy = [(s.K(q), s.K(q) + b.dur) for b in s.bl for q in b.cues] + [(s.a, s.a + 1.6)] + ([(s.K(s.hero[0]), s.K(s.hero[0]) + 1.3)] if s.hero else []) + ([(s.nq, s.nq + .6)] if s.notes else []) + [(a - .3, b + 2.6) for a, b in s.pause]
    def K(s, q): return min(s.t['C'][q], s.b - .8)
    def fit(s):
        s.nq = min(s.K('s1') if 's1' in s.t['C'] else s.a + 1.2, s.b - 1); one_ = len(s.bl) == 1
        if PT: X, Wd, top, bot = 80, 920, 230, 1330; s.tz = 78 * TH.zt
        else: X, Wd, top, bot = 120, 1680, 84, 832; s.tz = 82 * TH.zt
        if STYLE == 'animation':
            if PT: bot = 1210
            else: Wd = 1200
        elif s.notes and not PT: Wd = 1240
        s.tx, s.tw = X, Wd; s.ty = top; th = wrap(s.ti, s.tz, TH.HD, Wd)[2] + (46 if PT else 40) if s.ti else 0
        while s.ti and th > (300 if PT else 170): s.tz *= .92; th = wrap(s.ti, s.tz, TH.HD, Wd)[2] + 40
        y0 = top + th; av = bot - y0; s.hz = 0; s.nh = 0
        if s.notes and PT: s.nh = 40 + 66 * len(s.nl(860)); av -= s.nh + 30
        hv = any(isinstance(b, (Code, Table, Quiz, slides.Slide)) for b in s.bl)
        if hv: s.hero = None
        if s.hero:
            if PT: s.hz = 270; y0 += s.hz + 40; av -= s.hz + 40
            else: s.hz = 380 if not s.notes else 300; Wd -= s.hz + 90
        s.x, s.w = X, Wd; k = 1.28 if PT else 1.22
        if len(s.bl) == 1 and isinstance(s.bl[0], (Big, Stat)): k = 1.5
        while k > .3:
            g = 26 * k; hs = [b.h(Wd, k) for b in s.bl]; tot = sum(hs) + g * (len(hs) - 1)
            if tot <= av: break
            k *= .96
        s.k, s.hs, s.g = k, hs, g; s.y = y0 + (av - tot) * (.42 if not PT else .4)
        if s.hero:
            if PT: s.y = y0 + (av - tot) * .28; s.hx, s.hy = W / 2, s.y - s.hz / 2 - 40
            elif s.i % 2: s.hx = X + s.hz / 2; s.x = X + s.hz + 90; s.hy = s.y + tot / 2
            else: s.hx = X + Wd + 90 + s.hz / 2; s.hy = s.y + tot / 2
            if not PT: s.hy = max(s.hy, y0 + s.hz / 2)
        for b in s.bl:
            if hasattr(b, 'c'): b.c = PT or (len(s.bl) == 1 and not s.hero and STYLE != 'animation')
    def nl(s, w):
        o = []
        for n in s.notes:
            cur = ''
            for x in n.split():
                if cur and ms(cur + ' ' + x, 46, NOTE)[0] > w: o.append(cur); cur = x
                else: cur = (cur + ' ' + x).strip()
            o.append(cur)
        return o[:9]
    def content(s, c, t):
        E = lambda q: t - s.K(q); i = s.i
        if s.ti: TH.title(c, s.tx, s.ty, s.ti, s.tz, s.tw, .5 if PT else 0, 9 if s.i and SC[s.i - 1]['title'] == s.ti else t - s.a - .15, i)
        if s.hero and E(s.hero[0]) > 0: TH.icon(c, s.hero[1], s.hx, s.hy, s.hz, E(s.hero[0]), i, 1)
        y = s.y
        for j, (b, h) in enumerate(zip(s.bl, s.hs)): b.d(c, s.x, y, s.w, s.k, E, i, j); y += h + s.g
        e = t - s.nq
        if s.notes and e > 0:
            w = 860 if PT else 340; L = s.nl(w); h = 40 + 66 * len(L); x = 110 if PT else (1430 if STYLE != 'animation' else 890); x = x if PT or STYLE != 'animation' else 900; yy = (1330 if STYLE != 'animation' else 1210) - h if PT else 300
            if STYLE == 'animation' and not PT: x, yy = 1440, 90
            p = back(e / .4); c.save(); c.translate(x + w / 2, yy + h / 2); c.scale(max(p, .001), max(p, .001)); c.translate(-x - w / 2, -yy - h / 2); rr(c, x - 24, yy, w + 48, h, 18); col(c, '#FFE9A8'); c.fill()
            for n, l in enumerate(L): one(c, x + w / 2 if PT else x + w, yy + 20 + 33 + n * 66, '\u200f' + l, 46, NOTE, '#2A2410', .5 if PT else 1)
            c.restore()
    def layer(s, t):
        """content, cached while nothing moves"""
        if any(a <= t < b for a, b in s.busy): k = None
        else: k = sum(q <= t for q in s.cues), t > s.nq
        if k is None or k != s.ck: s.cs, c = surf(); s.content(c, t); s.cs.flush(); s.ck = k
        return s.cs
    def caption(s, c, t):
        for a, b in s.pause:
            if a - .2 <= t < b + 2.4:
                m = 'Pause, answer, then continue' if PT else 'Pause the video, answer it, and come back'; z = fitz(m, 58, TH.HD, W - 220); w = ms(m, z, TH.HD)[0] + 150; Y = 1440 if PT else 920; p = out((t - a + .2) / .35); c.save(); c.translate(W / 2, Y + (1 - p) * 60); rr(c, -w / 2, -52, w, 104, 52); col(c, '#FFD166', p); c.fill()
                for q in (0, 18): c.rectangle(-w / 2 + 44 + q, -20, 10, 40); col(c, '#1D1A10', p); c.fill()
                one(c, 34, 0, m, z, TH.HD, '#1D1A10', .5, p); c.restore(); return
        for a, b, R, st in s.cap:
            if not a <= t < b: continue
            if PT:
                z = 80; line = ' '.join(R); z = fitz(line, z, 'Archivo ExtraBold', 920); sp = ms('a b', z, 'Archivo ExtraBold')[0] - ms('ab', z, 'Archivo ExtraBold')[0]; ws = [ms(x, z, 'Archivo ExtraBold')[0] for x in R]; x = W / 2 - (sum(ws) + sp * (len(R) - 1)) / 2; act = max(i for i in range(len(R)) if st[i] - .06 <= t or i == 0); Y = 1450 if STYLE != 'animation' else 1300; y = Y
                bgk, ink, hot = ('#12161B', '#FFFFFF', '#FFD166') if STYLE in ('dark', 'white', 'animation') else (TH.capbg, '#FFFFFF', TH.AC[0] if TH.DARK else TH.HI[0] if STYLE == 'magazine' else '#9DB4FF') if TH.capbg else ('#0B0B0B', '#FFFFFF', '#C8FF3D')
                Wt = sum(ws) + sp * (len(R) - 1); rr(c, W / 2 - Wt / 2 - 34, y - z * .72, Wt + 68, z * 1.44, 24); col(c, bgk, .92 if STYLE != 'dark' else 1); c.fill()
                for i, (q, wq) in enumerate(zip(R, ws)): one(c, x, y, q, z, 'Archivo ExtraBold', hot if i == act else ink, 0); x += wq + sp
            else:
                h = 58 * len(R) + 22; w = max(ms(r, 44, CF)[0] for r in R) + 56; y = 990 - h if STYLE != 'motion' else 990 - h; rr(c, W / 2 - w / 2, y, w, h, 14); col(c, TH.capbg or ('#000000' if STYLE != 'dark' else '#262E37'), .82 if STYLE != 'dark' and not TH.capbg else 1); c.fill()
                for n, r in enumerate(R): one(c, W / 2, y + 40 + n * 58, r, 44, CF, '#FFFFFF')
            return
    def actor(s, c, t):
        w = max([cl(1 - abs(t - q - .55) / .9) for q in s.cues] + [0]); talk = amp(int(t * 15) / 15)
        if PT: presenter(c, 640, 1960, 1.03, t, talk, w)
        else: presenter(c, 1610, 1085, 1.28, t, talk, w)
    def whole(s, c, t, dx=0):
        TH.bg(c, s.i, t, dx); c.set_source_surface(s.layer(t), dx, 0); c.paint()
TR = .55
class Film:
    def __init__(s, tl): s.tl = tl; s.q = {}; s.last = (None, None)
    def sc(s, i):
        if i not in s.q: s.q = {k: v for k, v in s.q.items() if k >= i - 1}; s.q[i] = Scene(i, s.tl)
        return s.q[i]
    def frame(s, t, i):
        q = s.sc(i); dt = t - q.a; tr = i and dt < TR; am = TH.amb; f = 10 if LONG else 30
        busy = tr or any(a <= t < b for a, b in q.busy)
        if not busy:
            ci = next((n for n, z in enumerate(q.cap) if z[0] <= t < z[1]), -1); w = sum(x - .06 <= t for x in q.cap[ci][3]) if ci >= 0 and PT else 0
            k = (i, ci, w, sum(z <= t for z in q.cues), int(t * (15 if (STYLE == 'animation' or TH.slow) and not LONG else f)) if am else 0)
            if s.last[0] == k: return s.last[1]
        else: k = None
        S, c = surf(f=cairo.FORMAT_RGB24)
        if tr:
            p = s.sc(i - 1); e = io(dt / TR)
            if hasattr(TH, 'trans'): TH.trans(c, p.layer(q.a - .01), q.layer(t), i, e, t)
            elif STYLE == 'motion':
                p.whole(c, q.a - .01); R = math.hypot(W, H) * e; x, y = W * (.1 if i % 2 else .9), H * .95; c.new_path(); c.arc(x, y, R * 1.06 + 1, 0, 7); col(c, TH.ac(i)); c.fill(); c.save(); c.arc(x, y, R + 1, 0, 7); c.clip(); q.whole(c, t); c.restore()
            elif STYLE == 'animation': TH.bg(c, i if e > .5 else i - 1, t); c.set_source_surface(p.layer(q.a - .01), 0, -e * H); c.paint(); c.set_source_surface(q.layer(t), 0, (1 - e) * H); c.paint()
            else: TH.bg(c, i, t, -e * W); c.set_source_surface(p.layer(q.a - .01), -e * W, 0); c.paint(); c.set_source_surface(q.layer(t), (1 - e) * W, 0); c.paint()
        else: q.whole(c, t)
        if STYLE == 'animation': q.actor(c, t)
        q.caption(c, t); S.flush(); b = bytes(S.get_data()); s.last = (k, b); s.S = S; return b

if __name__ == '__main__':
    m = sys.argv[2]
    if not SC: sys.exit(3)
    if m == 'sent':
        o = []; [o.append(spoken(s)) for sc in SC for s, _, _ in sc['say'] if spoken(s) not in o]; tl = timeline(True); json.dump(dict(sent=o, scenes=len(SC), est=tl[-1]['b']), open(JOB + '/sent.json', 'w'))
    elif m == 'still':                # still out.png frac...  (contact sheet, no voice needed)
        tl = timeline(True); F = Film(tl); n = len(SC); pick = list(range(n)) if n <= 12 else [round(i * (n - 1) / 11) for i in range(12)]; cols = 4 if PT else 3; k = (.3 if PT else .4); w, h = int(W * k), int(H * k); R = math.ceil(len(pick) / cols); S, c = surf(cols * w + (cols + 1) * 14, R * h + (R + 1) * 14, cairo.FORMAT_RGB24); col(c, '#3A3F47'); c.paint(); AMP = b''
        for j, i in enumerate(pick):
            q = F.sc(i); F.frame(max(q.a + TR + .1, q.t['ln'][-1][1] - .15), i); c.save(); c.translate(14 + j % cols * (w + 14), 14 + j // cols * (h + 14)); c.scale(k, k); c.set_source_surface(F.S); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint(); c.restore()
        S.write_to_png(sys.argv[3])
    elif m == 'slide':                # the whole first scene in 56 small pictures, for the app's slide gallery
        tl = timeline(True); F = Film(tl); AMP = b''; D = sys.argv[3]; os.makedirs(D, exist_ok=True); n = 56; b = tl[0]['b'] - .1
        p = subprocess.Popen([paths.ffmpeg(), '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{W}x{H}', '-r', '10', '-i', '-', '-vf', 'scale=480:270:flags=area', '-q:v', '3', D + '/%02d.jpg'], stdin=subprocess.PIPE)
        for f in range(n): p.stdin.write(F.frame(.3 + (b - .3) * f / (n - 1), 0))
        p.stdin.close(); sys.exit(p.wait())
    elif m == 'loop':                 # small moving sample of the style, for the app's cards
        tl = timeline(True); F = Film(tl); AMP = None; w, h = (180, 320) if PT else (400, 226); n = int(min(6.5, tl[0]['b']) * 10); D = sys.argv[3]; os.makedirs(D, exist_ok=True)
        p = subprocess.Popen([paths.ffmpeg(), '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{W}x{H}', '-r', '10', '-i', '-', '-vf', f'scale={w}:{h}:flags=area', '-q:v', '3', D + '/%02d.jpg'], stdin=subprocess.PIPE)
        for f in range(n): p.stdin.write(F.frame(f / 10 + .3, 0))
        p.stdin.close(); sys.exit(p.wait())
    elif m == 'wav':
        import wave
        tl = timeline(); w = wave.open(JOB + '/v.wav', 'wb'); w.setparams((1, 2, 24000, 0, 'NONE', '')); pos = 0; am = bytearray(int(tl[-1]['b'] * FPS) + 60); r = random.Random(4); y = 0; sw = []
        for n in range(9600): u = n / 9600; y += (.05 + .25 * u) * (r.uniform(-1, 1) - y); sw.append(int(2600 * y * math.sin(math.pi * u) ** 2))
        for j, s in enumerate(tl):
            end = int(s['b'] * 24000) if j < len(tl) - 1 else int((s['b'] + .3) * 24000); v = array.array('h', bytes(2 * (end - pos)))
            if j: v[0:len(sw)] = array.array('h', sw[:len(v)])
            for a, b, x, _ in s['ln']:
                q = clip(x); i = int(a * 24000) - pos
                for z in range(min(len(q), len(v) - i)): q[z] = max(-32768, min(32767, q[z] + v[i + z])) if v[i + z] else q[z]
                q = q[:len(v) - i]; v[i:i + len(q)] = q
                for f in range(len(q) // 800): am[min(len(am) - 1, int(a * FPS) + f)] = min(255, int(sum(map(abs, q[f * 800:f * 800 + 800:8])) / 100 / 22))
            w.writeframes(v.tobytes()); pos = end
        w.close(); open(JOB + '/amp.bin', 'wb').write(am); f = open(JOB + '/ch.txt', 'w', encoding='utf-8'); f.write(';FFMETADATA1\n'); ch = [(s['a'], sc['title']) for s, sc in zip(tl, SC) if sc['title']]
        for n, (a, tt) in enumerate(ch): f.write(f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={int(a * 1000)}\nEND={int((ch[n + 1][0] if n + 1 < len(ch) else tl[-1]['b']) * 1000)}\ntitle={re.sub(r'([=;#\\])', r'\\\1', tt)}\n")
        f.close(); json.dump(dict(dur=tl[-1]['b']), open(JOB + '/dur.json', 'w'))
    elif m == 'part':
        import heat
        k, n = int(sys.argv[3]), int(sys.argv[4]); tl = timeline(); N = int(tl[-1]['b'] * FPS); a, b = N * k // n, N * (k + 1) // n; F = Film(tl); O = f'{JOB}/q{k:03d}.mp4'; i = 0
        p = subprocess.Popen([paths.ffmpeg(), '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', *(['-c:v', 'h264_nvenc', '-preset', 'p5', '-rc', 'vbr', '-cq', '24', '-b:v', '0', '-bf', '2'] if CFG.get('gpu') else ['-c:v', 'libx264', '-threads', '2', '-crf', '21', '-preset', 'veryfast']), '-g', '150', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', O + '.tmp.mp4'], stdin=subprocess.PIPE)
        for fr in range(a, b):
            t = fr / FPS + .0005
            while i + 1 < len(tl) and tl[i + 1]['a'] <= t: i += 1
            p.stdin.write(F.frame(t, i))
            if (fr - a) % 60 == 59: print('F 60', flush=True); heat.cool()
        p.stdin.close(); r = p.wait()
        if r: sys.exit(r)
        os.replace(O + '.tmp.mp4', O); print('F', (b - a) % 60, flush=True)
