"""Line icons in a 100x100 box, drawn as strokes so they can be 'written' on screen."""
import math, cairo
I = dict(
 db='E50 22 32 12|M18 22 V78|M82 22 V78|A50 50 32 12 0 180|A50 78 32 12 0 180', server='R20 12 60 32 6|R20 56 60 32 6|C34 28 4|C34 72 4|M50 28 H68|M50 72 H68',
 laptop='R20 18 60 44 5|M8 80 H92 L82 66 H18 Z', globe='C50 50 38|E50 50 16 38|M12 50 H88|M19 30 H81|M19 70 H81', cloud='M28 76 Q8 76 10 58 Q12 42 30 44 Q34 22 56 26 Q74 30 74 48 Q92 48 90 63 Q88 76 74 76 Z',
 phone='R30 8 40 84 8|M44 80 H56', chip='R26 26 48 48 5|R40 40 20 20 2|M38 26 V12|M50 26 V12|M62 26 V12|M38 74 V88|M50 74 V88|M62 74 V88|M26 38 H12|M26 50 H12|M26 62 H12|M74 38 H88|M74 50 H88|M74 62 H88',
 person='C50 30 17|M16 88 Q16 56 50 56 Q84 56 84 88 Z', people='C36 34 13|M10 82 Q10 54 36 54 Q62 54 62 82 Z|C68 30 11|M70 50 Q92 50 92 76 H72', book='M50 26 Q32 14 10 20 V78 Q32 72 50 84 Q68 72 90 78 V20 Q68 14 50 26 Z|M50 26 V84',
 doc='M24 10 H62 L78 26 V90 H24 Z|M62 10 V26 H78|M36 44 H66|M36 58 H66|M36 72 H54', clock='C50 50 38|M50 26 V50 L66 60', calendar='R14 20 72 66 6|M14 40 H86|M34 10 V28|M66 10 V28|M32 56 H42|M58 56 H68|M32 70 H42', warn='M50 12 L92 84 H8 Z|M50 38 V60|C50 71 2',
 lock='R20 44 60 44 7|M32 44 V32 Q32 12 50 12 Q68 12 68 32 V44|C50 62 5|M50 67 V76', key='C30 50 18|M48 50 H90 V64|M74 50 V62', gear='G50 50 38 28 8|C50 50 12', money='C50 50 38|M63 36 Q58 28 48 29 Q36 31 37 40 Q38 48 50 50 Q64 53 63 62 Q61 71 50 71 Q40 71 36 63|M50 20 V80',
 chart='M12 12 V88 H90|M26 72 L44 50 L58 60 L84 26|M68 26 H84 V42', bulb='M38 70 Q38 60 30 52 Q18 34 32 20 Q50 6 68 20 Q82 34 70 52 Q62 60 62 70 Z|M40 80 H60|M44 90 H56', brain='M50 18 Q38 6 28 18 Q14 20 18 36 Q6 48 18 60 Q16 78 32 78 Q40 90 50 80 Z|M50 18 Q62 6 72 18 Q86 20 82 36 Q94 48 82 60 Q84 78 68 78 Q60 90 50 80 Z|M30 40 Q38 38 40 46|M70 40 Q62 38 60 46',
 heart='M50 86 Q8 56 12 34 Q18 14 36 18 Q46 20 50 32 Q54 20 64 18 Q82 14 88 34 Q92 56 50 86 Z', star='M50 10 L61 38 L91 40 L68 59 L76 88 L50 72 L24 88 L32 59 L9 40 L39 38 Z', chat='M14 18 H86 V66 H46 L28 84 V66 H14 Z|M30 36 H70|M30 50 H58', search='C42 42 28|M62 62 L88 88',
 target='C50 50 38|C50 50 23|C50 50 7', rocket='M50 8 Q74 28 68 64 H32 Q26 28 50 8 Z|C50 38 8|M32 48 L16 68 V78 L33 66|M68 48 L84 68 V78 L67 66|M42 74 L50 92 L58 74', home='M10 50 L50 14 L90 50|M20 44 V88 H80 V44|M42 88 V62 H58 V88', cup='M18 34 H70 V64 Q70 84 50 84 H38 Q18 84 18 64 Z|M70 42 Q90 42 88 54 Q86 66 70 64|M34 24 Q30 18 34 10|M52 24 Q48 18 52 10',
 moon='M62 12 Q34 20 34 50 Q34 80 66 86 Q22 96 14 54 Q12 14 62 12 Z', sun='C50 50 18|M50 8 V20|M50 80 V92|M8 50 H20|M80 50 H92|M20 20 L29 29|M71 71 L80 80|M80 20 L71 29|M29 71 L20 80', leaf='M16 84 Q10 20 86 14 Q88 84 28 76|M16 88 Q30 54 62 38', mail='R10 22 80 56 5|M10 28 L50 56 L90 28',
 cart='M8 16 H22 L34 62 H76 L88 28 H26|C40 78 7|C70 78 7', flag='M22 92 V10|M22 14 Q40 6 54 16 Q68 24 84 14 V52 Q68 62 54 54 Q40 46 22 54', check='C50 50 38|M32 52 L45 65 L69 37', quest='C50 50 38|M38 40 Q38 28 50 28 Q63 28 62 40 Q60 50 50 53 V60|C50 71 2')
_c = {}
def lines(n):
    if n in _c: return _c[n]
    c = cairo.Context(cairo.ImageSurface(cairo.FORMAT_A8, 4, 4)); c.set_tolerance(.15)
    for part in I[n].split('|'):
        k, tk = part[0], part[1:].split()
        if k in 'CERAG':
            v = list(map(float, tk)); c.new_sub_path()
            if k == 'C': c.arc(v[0], v[1], v[2], -math.pi / 2, math.pi * 1.5); c.close_path()
            elif k in 'EA':
                a, b = (0, 360) if k == 'E' else v[4:6]; c.save(); c.translate(v[0], v[1]); c.scale(v[2], v[3]); c.arc(0, 0, 1, math.radians(a), math.radians(b)); c.restore()
            elif k == 'R':
                x, y, w, h, r = v
                for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)): c.arc(cx, cy, r, math.radians(a), math.radians(a + 90))
                c.close_path()
            else:
                x, y, R, r, m = v
                for i in range(int(m)):
                    a = i / m * math.tau; s = math.tau / m
                    for q, d in ((r, -.30), (R, -.17), (R, .17), (r, .30)): c.line_to(x + q * math.cos(a + d * s), y + q * math.sin(a + d * s))
                c.close_path()
            continue
        i = 0; tk = part.split(); x = y = 0; tk = [q for t in tk for q in ([t[0], t[1:]] if t[0].isalpha() and len(t) > 1 else [t])]
        while i < len(tk):
            o = tk[i]; i += 1
            if o in 'ML': x, y = float(tk[i]), float(tk[i + 1]); i += 2; (c.move_to if o == 'M' else c.line_to)(x, y)
            elif o == 'H': x = float(tk[i]); i += 1; c.line_to(x, y)
            elif o == 'V': y = float(tk[i]); i += 1; c.line_to(x, y)
            elif o == 'Q':
                a, b, X, Y = map(float, tk[i:i + 4]); i += 4; c.curve_to(x + (a - x) * 2 / 3, y + (b - y) * 2 / 3, X + (a - X) * 2 / 3, Y + (b - Y) * 2 / 3, X, Y); x, y = X, Y
            elif o == 'Z': c.close_path()
    out = []; st = None
    for t, p in c.copy_path_flat():
        if t == 0: out.append([p]); st = p
        elif t == 1: out[-1].append(p)
        else: out[-1].append(st)
    out = [l for l in out if len(l) > 1]; _c[n] = (out, sum(math.dist(a, b) for l in out for a, b in zip(l, l[1:]))); return _c[n]
def draw(c, n, x, y, s, p, lw):
    """stroke path of icon n centred on x,y, size s, p=0..1 drawn part. The caller sets the colour first."""
    L, tot = lines(n); left = tot * p; k = s / 100; c.new_path(); tip = None
    for l in L:
        if left <= 0: break
        c.move_to(x + (l[0][0] - 50) * k, y + (l[0][1] - 50) * k)
        for a, b in zip(l, l[1:]):
            d = math.dist(a, b)
            if d > left: b = (a[0] + (b[0] - a[0]) * left / d, a[1] + (b[1] - a[1]) * left / d)
            c.line_to(x + (b[0] - 50) * k, y + (b[1] - 50) * k); tip = (x + (b[0] - 50) * k, y + (b[1] - 50) * k); left -= d
            if left <= 0: break
    c.set_line_width(lw); c.set_line_cap(1); c.set_line_join(1); c.stroke(); return tip
