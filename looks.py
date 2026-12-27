"""More video styles. Each one has its own background, fonts, boxes, movement and change of scene.
render.py calls init() and picks one; the drawing helpers come from there."""
import math, random


def init(g):
    globals().update({k: g[k] for k in 'W H PT cairo text wrap one rr col cl out io back surf mix hx icons_draw ms'.split()}); S = g['Style']

    def paint(c, s, x=0, y=0, a=1, z=1):
        c.save()
        if z != 1: c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2)
        c.set_source_surface(s, x, y); c.paint_with_alpha(cl(a)); c.restore()

    class Look(S):
        """shared by the new styles"""
        amb = 0; boxed = True; slow = True; SUB = None; DARK = True; num = 'disc'
        def __init__(s): s.b = {}
        def still(s, k, draw, f=cairo.FORMAT_RGB24, w=W, h=H):
            if k not in s.b: s.b[k], c = surf(w, h, f); draw(c); s.b[k].flush()
            return s.b[k]
        def on(s, i): return s.ON
        def span(s, x, t, z, w, al): o, lw, h = wrap(t, z, s.HD, w); L = max(lw); return x + (w - L) * al, L, h, lw
        def bullet(s, c, x, y, z, e, i, j, num):
            p = max(.001, back(e / .35)); k = s.ac(i, j); c.save(); c.translate(x, y); c.scale(p, p); c.new_path()
            if num: c.arc(0, 0, z * .62, 0, 7); col(c, k); c.fill(); one(c, 0, 0, str(num), z * .8, s.HD, s.ON)
            else: c.arc(0, 0, z * .2, 0, 7); col(c, k); c.fill()
            c.restore()

    class Neon(Look):
        """dark diagrams with glowing lines"""
        HD, BD = 'Ubuntu Bold', 'Ubuntu Medium'; INK, SUB, ON = '#EAF4F1', '#9FB4AE', '#0C1213'; AC = ['#2BE3A4', '#4DB8FF', '#FFD24A', '#FF6F91']; sheet = '#182123'; capbg = '#1F2A2C'; zt = .96
        def bg(s, c, i, t, dx=0):
            def draw(q):
                g_ = cairo.LinearGradient(0, 0, W, H); g_.add_color_stop_rgb(0, *hx('#141A1C')); g_.add_color_stop_rgb(1, *hx('#0C1112')); q.set_source(g_); q.paint(); r = random.Random(5)
                for n in range(26 if not PT else 30):          # circuit lines
                    x, y = r.randrange(0, W, 60), r.randrange(0, H, 60); d = r.choice((-1, 1)); q.new_path(); q.move_to(x, y); x += d * r.randrange(60, 300, 60); q.line_to(x, y); v = r.choice((-60, 60, 120)); q.line_to(x + d * abs(v), y + v); x += d * abs(v); y += v; x2 = x + d * r.randrange(60, 240, 60); q.line_to(x2, y); col(q, '#2BE3A4', .07); q.set_line_width(3); q.stroke(); q.arc(x2, y, 7, 0, 7); col(q, '#2BE3A4', .12); q.fill()
            c.set_source_surface(s.still(0, draw)); c.paint()
        def glow(s, c, k, lw, a=1):
            P = c.copy_path()
            for m, q in ((6, .06), (3.4, .12), (1, 1)): c.new_path(); c.append_path(P); col(c, k, q * a); c.set_line_width(lw * m); c.stroke()
        def box(s, c, x, y, w, h, e, i, j=0):
            k = s.ac(i, j); p = io(e / .5); r = 16; rr(c, x, y, w, h, r); col(c, k, .10 * cl((e - .2) / .3)); c.fill(); tot = 2 * (w + h); rr(c, x, y, w, h, r); c.set_dash([tot * p, tot]); c.set_line_join(1); s.glow(c, k, 3.6); c.set_dash([]); return s.INK
        def title(s, c, x, y, t, z, w, al, e, i): X, L, h, _ = s.span(x, t, z, w, al); p = io(e / .4); c.new_path(); c.move_to(X - 30, y + h * (.5 - .42 * p)); c.line_to(X - 30, y + h * (.5 + .42 * p)); c.set_line_cap(1); p > .02 and s.glow(c, s.ac(i), 8); text(c, x, y, t, z, s.HD, s.INK, w, al, e - .1)
        def icon(s, c, n, x, y, z, e, i, j=0): k = s.ac(i, j); [icons_draw(c, n, x, y, z * .9, e, mix(k, '#101617', 1 - q), z * .05 * m) for m, q in ((3.4, .16), (2, .3), (1, 1))]
        def trans(s, c, p, q, i, e, t): s.bg(c, i, t); paint(c, p, -e * W); paint(c, q, (1 - e) * W); X = (1 - e) * W; c.new_path(); c.move_to(X, 0); c.line_to(X, H); s.glow(c, s.ac(i), 7, 1 - e)

    class Math(Look):
        """black screen, book letters, everything is drawn as a thin line"""
        mode = 'write'; HD, BD = 'FreeSerif Bold', 'FreeSerif'; INK, SUB, ON = '#FFFFFF', '#B9C2C9', '#000000'; AC = ['#58C4DD', '#F7D35E', '#83C167', '#FC6255']; sheet = '#14181C'; capbg = '#1B1F24'; zt = 1.08; zb = 1.1
        def bg(s, c, i, t, dx=0):
            def draw(q):
                col(q, '#000000'); q.paint(); m = 120
                for n in range(-20, 21):
                    for v in (0, 1): X, Y = W / 2 + n * m, H / 2 + n * m; q.new_path(); (q.move_to(X, 0), q.line_to(X, H)) if v else (q.move_to(0, Y), q.line_to(W, Y)); col(q, '#2A6F85', .26 if n else .42); q.set_line_width(1.5); q.stroke()
            c.set_source_surface(s.still(0, draw)); c.paint()
        def box(s, c, x, y, w, h, e, i, j=0): rr(c, x, y, w, h, 4); col(c, '#0A1014', .92 * cl(e / .3)); c.fill(); rr(c, x, y, w, h, 4); tot = 2 * (w + h); c.set_dash([tot * io(e / .7), tot]); col(c, s.ac(i, j)); c.set_line_width(3.2); c.stroke(); c.set_dash([]); return s.INK
        def title(s, c, x, y, t, z, w, al, e, i):
            text(c, x, y, t, z, s.HD, s.INK, w, al, e); X, L, h, _ = s.span(x, t, z, w, al); p = io((e - .3) / .6)
            if p > 0: M = X + L / 2; c.new_path(); c.move_to(M - L / 2 * p, y + h + 6); c.line_to(M + L / 2 * p, y + h + 6); col(c, s.ac(i)); c.set_line_width(3.5); c.stroke()
        def bullet(s, c, x, y, z, e, i, j, num): one(c, x, y, f'{num}.' if num else '•', z * (1 if num else 1.3), s.HD, s.ac(i, j), .5, cl(e / .3))
        def trans(s, c, p, q, i, e, t): s.bg(c, i, t); paint(c, p, a=1 - e * 2); paint(c, q, a=e * 2 - 1)

    class Space(Look):
        """colourful cartoon sky with planets"""
        amb = 1; HD, BD = 'Baloo Bhaijaan 2 ExtraBold', 'Baloo Bhaijaan 2 SemiBold'; INK, SUB, ON = '#FFFFFF', '#D8CCFF', '#2A145C'; AC = ['#FFC93C', '#4FE0D0', '#FF7EB6', '#9BE564']; sheet = '#170D3A'; capbg = '#170D3A'; zt = 1.02; zb = 1.04
        SKY = [('#3A1C86', '#7A2E9E'), ('#143A8C', '#3B6FD1'), ('#5B1B74', '#C2417C'), ('#0F4A6E', '#1E8C8A')]
        def bg(s, c, i, t, dx=0, u=None):
            u = i if u is None else u; n = math.floor(u); f = u - n
            def sky(m):
                def draw(q): a, b = s.SKY[m % 4]; g_ = cairo.LinearGradient(0, 0, 0, H); g_.add_color_stop_rgb(0, *hx(a)); g_.add_color_stop_rgb(1, *hx(b)); q.set_source(g_); q.paint()
                return s.still(('sky', m % 4), draw)
            c.set_source_surface(sky(n)); c.paint(); f > 0 and paint(c, sky(n + 1), a=f)
            r = random.Random(9)
            for m in range(70):
                x, y, z, d = r.random() * W, r.random() * H, r.uniform(1.5, 4.5), r.uniform(.2, .5); y = (y - u * H * d) % H; col(c, '#FFFFFF', .35 + .3 * math.sin(t * 1.3 + m)); c.new_path(); c.arc(x, y, z, 0, 7); c.fill()
            for m in (n, n + 1):                                # a planet for every scene, it leaves with the scene
                Y = H * (.93 if PT else .99) + (m - u) * H * 1.35 + math.sin(t * .5) * 8; X = W * (.95 if m % 2 else .03) if not PT else W * (.9 if m % 2 else .1); R = (150, 125, 175)[m % 3]
                if Y - R * 1.5 > H: continue
                k = ('#FF9F68', '#6FD3FF', '#F2789F', '#B7E778')[m % 4]; c.save(); c.translate(X, Y); c.new_path(); c.arc(0, 0, R, 0, 7); col(c, k); c.fill_preserve(); c.clip()
                for v in (-.5, .05, .55): c.new_path(); c.rectangle(-R, v * R, 2 * R, R * .2); col(c, mix(k, '#FFFFFF', .28)); c.fill()
                c.new_path(); c.arc(R * .5, R * .3, R * 1.15, 0, 7); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.rectangle(-2 * R, -2 * R, 4 * R, 4 * R); c.restore(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
                if m % 3 == 0: c.save(); c.translate(X, Y); c.rotate(-.35); c.scale(1, .26); c.new_path(); c.arc(0, 0, R * 1.5, -.25, math.pi + .25); c.restore(); col(c, '#FFE9B8', .9); c.set_line_width(15); c.set_line_cap(1); c.stroke()
        def box(s, c, x, y, w, h, e, i, j=0): p = max(.001, back(e / .5)); c.translate(x + w / 2, y + h / 2); c.rotate((1 - cl(e / .5)) * .05); c.scale(p, p); c.translate(-x - w / 2, -y - h / 2); rr(c, x, y + 9, w, h, 30); col(c, s.ac(i, j)); c.fill(); rr(c, x, y, w, h, 30); col(c, '#2A1A63'); c.fill(); return s.INK
        def title(s, c, x, y, t, z, w, al, e, i): text(c, x + 4, y + 6, t, z, s.HD, '#1B0F45', w, al, e, a=.55); text(c, x, y, t, z, s.HD, s.ac(i), w, al, e)
        def icon(s, c, n, x, y, z, e, i, j=0): p = max(.001, back(e / .55)); k = s.ac(i, j); c.save(); c.translate(x, y); c.scale(p, p); c.new_path(); c.arc(0, 0, z * .5, 0, 7); col(c, k); c.fill(); c.arc(-z * .14, -z * .14, z * .3, 0, 7); col(c, '#FFFFFF', .16); c.fill(); icons_draw(c, n, 0, 0, z * .56, e - .2, s.ON, z * .05); c.restore()
        def trans(s, c, p, q, i, e, t): s.bg(c, i, t, u=i - 1 + e); paint(c, p, 0, -e * H); paint(c, q, 0, (1 - e) * H)

    class Glass(Look):
        """soft moving colours behind frosted cards"""
        amb = 1; HD, BD = 'Inter Variable ExtraBold', 'Inter Variable SemiBold'; INK, SUB, ON = '#141B34', '#4A5475', '#FFFFFF'; AC = ['#3457F0', '#D02C78', '#0B7F74', '#B4530A']; sheet = '#141A30'; capbg = '#141B34'; zt = .92; zb = .94; DARK = False
        def bg(s, c, i, t, dx=0):
            w, h = W // 12, H // 12; q_, q = surf(w, h, cairo.FORMAT_RGB24); col(q, '#EEF1FB'); q.paint(); m = max(w, h)
            for n, (k, x, y, r) in enumerate((('#8FB4FF', .12, .15, .62), ('#FFB3D4', .9, .12, .56), ('#A6F0DC', .82, .92, .60), ('#FFD9A0', .10, .95, .50), ('#C9B4FF', .5, .5, .42))):
                X, Y = (x + .07 * math.sin(t * .22 + n * 2 + i * .7)) * w, (y + .07 * math.cos(t * .19 + n + i * .7)) * h; g_ = cairo.RadialGradient(X, Y, 0, X, Y, r * m); g_.add_color_stop_rgba(0, *hx(k), .95); g_.add_color_stop_rgba(1, *hx(k), 0); q.set_source(g_); q.paint()
            q_.flush(); c.save(); c.scale(W / w, H / h); c.set_source_surface(q_); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.get_source().set_extend(cairo.EXTEND_PAD); c.paint(); c.restore()
        def box(s, c, x, y, w, h, e, i, j=0):
            a = cl(e / .4); c.translate(0, (1 - out(e / .5)) * 46)
            for n in range(5): rr(c, x - n * 4, y + 10 - n * 3, w + n * 8, h + n * 8, 28 + n * 4); col(c, '#23306B', .022 * a); c.fill()
            rr(c, x, y, w, h, 28); g_ = cairo.LinearGradient(x, y, x, y + h); g_.add_color_stop_rgba(0, 1, 1, 1, .84 * a); g_.add_color_stop_rgba(1, 1, 1, 1, .58 * a); c.set_source(g_); c.fill(); rr(c, x + 1.5, y + 1.5, w - 3, h - 3, 27); col(c, '#FFFFFF', .95 * a); c.set_line_width(3); c.stroke(); return s.INK
        def title(s, c, x, y, t, z, w, al, e, i): text(c, x, y, t, z, s.HD, s.INK, w, al, e); X, L, h, _ = s.span(x, t, z, w, al); p = io((e - .3) / .5); b = 120; rr(c, X + (L - b) * al, y + h + 6, max(.1, b * p), 10, 5); col(c, s.ac(i), cl(p * 5)); c.fill()
        def icon(s, c, n, x, y, z, e, i, j=0): c.save(); s.box(c, x - z * .46, y - z * .46, z * .92, z * .92, e, i); icons_draw(c, n, x, y, z * .52, e - .2, s.ac(i, j), z * .04); c.restore()
        def trans(s, c, p, q, i, e, t): s.bg(c, i, t); paint(c, p, 0, 0, 1 - e * 1.8, 1 - .06 * e); paint(c, q, 0, 0, e * 1.8 - .8, 1.07 - .07 * e)

    class Magazine(Look):
        """printed page with a highlighter pen"""
        HD, BD = 'Noto Serif Display Black', 'Noto Serif Medium'; INK, SUB, ON = '#1C1A17', '#5E574C', '#FFFFFF'; AC = ['#C8321F', '#1D4E89', '#2E6B3A', '#8A5A00']; HI = ['#FFE14D', '#A9E5BB', '#FFC2A8', '#B9DDF7']; sheet = '#24211D'; capbg = '#1C1A17'; zb = .9; DARK = False
        def bg(s, c, i, t, dx=0):
            def draw(q):
                col(q, '#F4EDDF'); q.paint(); r = random.Random(3)
                for n in range(5200): q.rectangle(r.random() * W, r.random() * H, r.uniform(1, 3), r.uniform(1, 2)); col(q, r.choice(('#B9A988', '#FFFFFF')), .28); q.fill()
                m = 60; col(q, '#1C1A17', .85); q.rectangle(m, 40, W - 2 * m, 5); q.fill(); q.rectangle(m, 51, W - 2 * m, 1.5); q.fill()
            c.set_source_surface(s.still(0, draw)); c.paint()
        def hi(s, i): return s.HI[i % 4]
        def box(s, c, x, y, w, h, e, i, j=0): p = io(e / .5); c.rectangle(x, y, w * p, h); col(c, s.hi(i + j), .55); c.fill(); c.rectangle(x, y, 9, h * p); col(c, s.ac(i, j)); c.fill(); return s.INK
        def title(s, c, x, y, t, z, w, al, e, i):
            _, L, h, lw = s.span(x, t, z, w, al)
            for n, l in enumerate(lw):                             # the marker goes over each line
                p = io((e - .35 - n * .25) / .5)
                if p > 0: X = x + (w - l) * al; Y = y + (n + .56) * z * 1.22; c.new_path(); c.move_to(X - 14, Y + 4); c.line_to(X - 14 + (l + 28) * p, Y - 3); c.line_to(X - 10 + (l + 28) * p, Y + z * .43); c.line_to(X - 10, Y + z * .47); c.close_path(); col(c, s.hi(i)); c.fill()
            text(c, x, y, t, z, s.HD, s.INK, w, al, e)
        def bullet(s, c, x, y, z, e, i, j, num):
            if num: one(c, x, y, str(num), z * 1.25, s.HD, s.ac(i, j), .5, cl(e / .3))
            else: q = z * .42 * out(e / .3); c.rectangle(x - q / 2, y - q / 2, q, q); col(c, s.ac(i, j)); c.fill()
        def trans(s, c, p, q, i, e, t):                                # the new page slides over the old one
            s.bg(c, i, t); paint(c, p, -e * W * .25); X = (1 - e) * W; g_ = cairo.LinearGradient(X - 90, 0, X, 0); g_.add_color_stop_rgba(0, 0, 0, 0, 0); g_.add_color_stop_rgba(1, 0, 0, 0, .28); c.set_source(g_); c.rectangle(X - 90, 0, 90, H); c.fill(); c.save(); c.rectangle(X, 0, W, H); c.clip(); c.translate(X, 0); s.bg(c, i, t); paint(c, q); c.restore()

    class Dev(Look):
        """code editor with punchy labels"""
        HD, BD = 'Archivo Black', 'Ubuntu Mono Bold'; INK, SUB, ON = '#F3F2FF', '#A6A3C8', '#15141F'; AC = ['#FF9D5C', '#C792EA', '#7FDBCA', '#FFCB6B']; sheet = '#12111B'; capbg = '#2D2A42'; zt = .92; zb = 1.08
        def bg(s, c, i, t, dx=0):
            def draw(q):
                col(q, '#1D1B2A'); q.paint(); col(q, '#171622'); q.rectangle(0, 0, 84 if not PT else 62, H); q.fill(); q.rectangle(0, 0, W, 54); q.fill()
                for n, k in enumerate(('#FF6B5E', '#FFC44D', '#4CD07D')): q.new_path(); q.arc(34 + n * 32, 27, 9, 0, 7); col(q, k); q.fill()
                for n in range(1, H // 46): one(q, 60 if not PT else 44, 54 + n * 46, str(n), 22, 'Ubuntu Mono', '#4A4766', 1)
            c.set_source_surface(s.still(0, draw)); c.paint()
        def box(s, c, x, y, w, h, e, i, j=0): p = 1 + .12 * (1 - out(e / .18)); c.translate(x + w / 2, y + h / 2); c.scale(p, p); c.translate(-x - w / 2, -y - h / 2); a = cl(e / .1); rr(c, x, y, w, h, 8); col(c, '#2A273D', a); c.fill(); c.rectangle(x, y + h - 7, w, 7); col(c, s.ac(i, j), a); c.fill(); return s.INK
        def title(s, c, x, y, t, z, w, al, e, i):
            X, L, h, _ = s.span(x, t, z, w, al); p = out(e / .22)
            if p > 0: c.save(); c.rectangle(X - 20, y - 8, (L + 40) * p, h + 16); c.clip(); c.rectangle(X - 20, y - 8, L + 40, h + 16); col(c, '#FFFFFF'); c.fill(); text(c, x, y, t, z, s.HD, '#15141F', w, al, 9); c.restore(); c.rectangle(X - 20, y + h + 8, (L + 40) * out((e - .15) / .3), 9); col(c, s.ac(i)); c.fill()
        def bullet(s, c, x, y, z, e, i, j, num): one(c, x, y, str(num) if num else '>', z * 1.05, 'Ubuntu Mono Bold', s.ac(i, j), .5, cl(e / .1))
        def icon(s, c, n, x, y, z, e, i, j=0): p = 1 + .25 * (1 - out(e / .2)); c.save(); c.translate(x, y); c.scale(p, p); icons_draw(c, n, 0, 0, z * .95, 9, mix('#1D1B2A', s.ac(i, j), cl(e / .12)), z * .07); c.restore()
        def trans(s, c, p, q, i, e, t): s.bg(c, i, t); paint(c, p, 0, 0, 1 - e * 2.4, 1 + .35 * e); paint(c, q, 0, 0, (e - .35) * 3, .80 + .20 * e)

    return dict(neon=Neon, math=Math, space=Space, glass=Glass, magazine=Magazine, dev=Dev)
