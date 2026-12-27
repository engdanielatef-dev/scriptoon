"""Teaching slides: drawings that are built step by step while the voice explains them.
director.py reads them from the script with parse(); render.py draws them (classes at the bottom, see init())."""
import ast, math, re

# ================================================================== reading the script
KIND = dict(flow='flow', process='flow', cycle='cycle', sequence='sequence', seq='sequence', compare='compare', vs='compare', steps='steps', solve='steps', graph='graph', plot='graph', gantt='gantt', schedule='gantt', tree='tree', timeline='timeline', mistake='mistake', venn='venn', terminal='terminal')
PAGE = dict(sequence=(8, 9), steps=(6, 6), compare=(6, 6), terminal=(11, 13), tree=(14, 14), timeline=(5, 7), mistake=(4, 4), walk=(15, 17))      # most items on one page (wide, tall)
ARROW = re.compile(r'\s*(?:-+>|→|=+>)\s*')
SUP = dict(zip('0123456789+-()nx', '⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁽⁾ⁿˣ'))


def pretty(s):
    """2*x^2 >= sqrt(4) -> 2×x² ≥ √(4)"""
    def up(m):
        t = m[1][1:-1] if m[1][0] == '(' else m[1]
        return ''.join(SUP[c] for c in t) if all(c in SUP for c in t) else m[0]
    s = re.sub(r'\^(\([^()]*\)|-?\d+|[a-z])', up, s); s = re.sub(r'\bsqrt\b', '√', s)
    for a, b in (('<=', '≤'), ('>=', '≥'), ('!=', '≠'), ('+-', '±')): s = s.replace(a, b)
    return re.sub(r'\s*\*\s*', '×', s)


def maths(s):
    """how the voice reads symbols"""
    s = re.sub(r'\^\(?2\)?(?!\d)', ' squared', s); s = re.sub(r'\^\(?3\)?(?!\d)', ' cubed', s); s = re.sub(r'\^\(([^()]*)\)|\^(-?\w+)', lambda m: ' to the power of ' + (m[1] or m[2]), s)
    s = re.sub(r'\bsqrt\s*\(([^()]*)\)|√\s*\(?(\w+)\)?', lambda m: ' the square root of ' + (m[1] or m[2]), s)
    for a, b in (('<=|≤', 'is less than or equal to'), ('>=|≥', 'is greater than or equal to'), ('!=|≠', 'is not equal to'), (r'(?<=\s)<(?=\s)', 'is less than'), (r'(?<=\s)>(?=\s)', 'is greater than'), ('=', 'equals'), ('±', 'plus or minus'), ('×|(?<=[\\w)])\\s*\\*\\s*(?=[\\w(])', 'times'), ('÷', 'divided by'), ('∪', 'union'), ('∩', 'intersection'),
                 (r'(?<=[\w)])\s*\+\s*(?=[\w(])', 'plus'), (r'(?:(?<=\b[a-z\d])|(?<=\d[a-z])|(?<=\d\d)|(?<=\))|(?<=ed))\s-\s(?=[\d(a-z]\b|\d|\()', 'minus'), (r'(?<=[\d)])\s*/\s*(?=[\d(])', 'over'), (r'(?<![\w)-])-(?=\d|[a-z]\b)', 'minus')): s = re.sub(a, f' {b} ', s)
    return s


FN = dict(sqrt=math.sqrt, sin=math.sin, cos=math.cos, tan=math.tan, log=math.log10, ln=math.log, exp=math.exp, abs=abs, log2=math.log2)
def formula(t):
    """'2x^2 - 3' -> function of x, or None. Only arithmetic is allowed, nothing else can run."""
    t = t.strip().replace('^', '**').replace('×', '*').replace('−', '-').replace('√', 'sqrt'); t = re.sub(r'\|([^|]+)\|', r'abs(\1)', t); names = '|'.join(sorted(FN, key=len, reverse=True))
    t = re.sub(r'(?<![\w.])(\d+(?:\.\d+)?)\s*(?=[a-z(])', r'\1*', t); t = re.sub(r'\)\s*(?=[\w(])', ')*', t); t = re.sub(r'(?<![a-z\d])(x|pi|e)\s*(?=\(|(?:%s)\b)' % names, r'\1*', t)
    try: T = ast.parse(t, mode='eval')
    except (SyntaxError, ValueError): return None
    ops = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b, ast.Div: lambda a, b: a / b, ast.Pow: lambda a, b: a ** b}
    def ok(n):
        if isinstance(n, ast.Constant): return type(n.value) in (int, float)
        if isinstance(n, ast.Name): return n.id in ('x', 'e', 'pi')
        if isinstance(n, ast.BinOp): return type(n.op) in ops and ok(n.left) and ok(n.right)
        if isinstance(n, ast.UnaryOp): return isinstance(n.op, (ast.USub, ast.UAdd)) and ok(n.operand)
        return isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in FN and len(n.args) == 1 and not n.keywords and ok(n.args[0])
    def ev(n, x):
        if isinstance(n, ast.Constant): return float(n.value)
        if isinstance(n, ast.Name): return dict(x=x, e=math.e, pi=math.pi)[n.id]
        if isinstance(n, ast.BinOp): return ops[type(n.op)](ev(n.left, x), ev(n.right, x))
        if isinstance(n, ast.UnaryOp): v = ev(n.operand, x); return -v if isinstance(n.op, ast.USub) else v
        return FN[n.func.id](ev(n.args[0], x))
    if not ok(T.body): return None
    def f(x):
        try: v = ev(T.body, float(x))
        except (ValueError, ZeroDivisionError, OverflowError): return None
        return v if isinstance(v, float) and math.isfinite(v) else None
    return f


def number(t):
    f = formula(t) if 'x' not in t else None; return f(0) if f else None


def item(kind, s):
    """one line of the slide -> dict(..., say=what the voice reads when the script gives no words for it)"""
    t = s.strip()
    if kind == 'sequence':
        m = re.match(r'(.+?)\s*(?:-+>|→)\s*([^:]+?)\s*(?::\s*(.*))?$', t)
        if m: return dict(a=m[1], b=m[2], t=m[3] or '', say=f'{m[1]} to {m[2]}' + (f': {m[3]}' if m[3] else ''))
        t = t.strip('= '); return dict(a=None, t=t, say=t)
    if kind == 'compare':
        m = re.match(r'([^:|]{1,40}):\s+(.*\|.*)$', t); c = [x.strip() for x in (m[2] if m else t).strip('|').split('|')]; return dict(l=m[1] if m else '', c=c, say=(m[1] + ': ' if m else '') + ', '.join(x for x in c if x))
    if kind == 'steps':
        m = re.match(r'(.*?\S)\s+#\s*(.+)$', t); return dict(t=pretty(m[1] if m else t), why=pretty(m[2]) if m else '', say=(m[1] + '. ' + m[2]) if m else t)
    if kind == 'graph':
        m = re.match(r'([xy])\s*(?::|from)\s*(-?[\d.]+)\s*(?:to|\.\.)\s*(-?[\d.]+)$', t)
        if m and float(m[2]) < float(m[3]): return dict(k='range', ax=m[1], a=float(m[2]), b=float(m[3]), say='')
        m = re.match(r'\(\s*([^,()]+)\s*,\s*([^,()]+)\s*\)\s*(.*)$', t)
        if m and number(m[1]) is not None and number(m[2]) is not None: return dict(k='pt', x=number(m[1]), y=number(m[2]), t=m[3].strip(' :'), s=f'({m[1].strip()}, {m[2].strip()})', say=(m[3].strip(' :') + ': ' if m[3] else '') + f'x = {m[1].strip()}, y = {m[2].strip()}')
        m = re.match(r'x\s*=\s*(.+)$', t)
        if m and number(m[1]) is not None: return dict(k='vert', x=number(m[1]), t=pretty(t), say=t)
        m = re.match(r'(?:y|[a-z]\s*\(\s*x\s*\))\s*=\s*(.+)$', t); f = formula(m[1]) if m else None
        if f: return dict(k='fn', f=f, t=pretty(t), say=t)
        return dict(k='text', t=pretty(t), say=t)
    if kind == 'gantt':
        m = re.match(r'(.+?)\s*:?\s+(\d+(?:\.\d+)?)\s*(?:-|–|to|\.\.)\s*(\d+(?:\.\d+)?)$', t)
        if m and float(m[2]) < float(m[3]): return dict(n=m[1], a=float(m[2]), b=float(m[3]), say=f'{m[1]}, from {m[2]} to {m[3]}')
        return dict(n=None, t=pretty(t), say=t)
    if kind == 'timeline':
        m = re.match(r'([^:]{1,24}):\s+(.+)$', t); return dict(d=m[1] if m else '', t=m[2] if m else t, say=t)
    if kind == 'mistake':
        m = re.match(r'(wrong|right|correct|mistake)\s*:\s*(.+)$', t, re.I); return dict(ok=bool(m) and m[1].lower() in ('right', 'correct'), t=pretty(m[2] if m else t), say=t)
    if kind == 'venn':
        m = re.match(r'([^:]+?)\s*(?::\s*(.*))?$', t); r = re.sub(r'\s+', ' ', m[1].lower().replace('∩', 'and').replace('∪', 'or')); v = m[2] or ''
        R = {'a only': 'a', 'only a': 'a', 'b only': 'b', 'only b': 'b', 'both': 'm', 'a and b': 'm', 'a or b': 'amb', 'outside': 'o', 'neither': 'o'}
        if r in ('a', 'b') and v: return dict(k='name', r=r, t=v, say=f'{m[1]} is {v}')
        if r in R or r in ('a', 'b'): return dict(k='area', r=R.get(r, r + 'm'), t=v, say=t)
        return dict(k='text', t=pretty(t), say=t)
    if kind == 'tree': return dict(t=t, ind=len(s) - len(s.lstrip()), say=t)
    if kind == 'terminal': m = re.match(r'[$#]\s+(.*)$', t); return dict(cmd=bool(m), t=m[1] if m else s.rstrip(), say=m[1] if m else '')
    return dict(t=t, say=t)


def parse(info, lines, is_arabic):
    """a ``` block -> dict(kind, title, it, groups=[(item numbers, words)], notes) or None when it is ordinary code"""
    w = info.split(None, 1); kind = KIND.get(w[0].lower()) if w else None; title = w[1].strip() if kind and len(w) > 1 else ''; spoken = [l for l in lines if re.match(r'\s*>\s+\S', l)]
    if not kind:
        if not spoken or w and w[0].lower() in ('text', 'email', 'diff'): return None
        kind = 'walk'
    it = []; G = []; notes = []; pend = []; last = False; head = None
    for l in lines:
        m = re.match(r'\s*>\s+(\S.*)$', l)
        if m:
            if is_arabic(m[1]): notes.append(m[1].strip()); continue
            if last: G[-1][1] += ' ' + m[1].strip()
            else: G.append([pend, m[1].strip()]); pend = []
            last = True; continue
        if kind == 'walk': pend.append(len(it)); it.append(dict(t=l, say='')); last = False; continue
        if not l.strip(): continue
        if is_arabic(l): notes.append(l.strip()); continue
        last = False
        if kind == 'compare' and head is None and re.search(r'\s+vs\.?\s+', l, re.I) and '|' not in l: head = [x.strip() for x in re.split(r'\s+vs\.?\s+', l.strip(), flags=re.I)]; continue
        if kind in ('flow', 'cycle'):
            for x in ARROW.split(l.strip()):
                if x and not (it and it[-1]['t'] == x): pend.append(len(it)); it.append(dict(t=x, say=x))
        else:
            q = item(kind, l)
            if q.get('k') == 'range' or q.get('k') == 'name': q['quiet'] = True      # part of the empty drawing, not a step
            else: pend.append(len(it))
            it.append(q)
    if kind == 'walk':
        while it and not it[-1]['t'].strip(): it.pop(); pend = [x for x in pend if x < len(it)]
    if not it: return None
    if kind == 'flow' and len(it) > 3 and it[0]['t'] == it[-1]['t']: kind = 'cycle'
    elif kind == 'cycle' and it[0]['t'] != it[-1]['t'] and len(it) > 1:
        it.append(dict(t=it[0]['t'], say='')); (pend if pend or not G else G[-1][0]).append(len(it) - 1)
    if kind == 'cycle' and len(it) < 4: kind = 'flow'
    if pend and G: G[-1][0] += pend
    v = dict(kind=kind, title=title, it=it, groups=[(a, b) for a, b in G], notes=notes, info=w[0] if w else '')
    if kind == 'compare': n = max(len(x['c']) for x in it); v['head'] = (head or [])[:4]; v['n'] = max(n, len(v['head'])); [x['c'].extend([''] * (v['n'] - len(x['c']))) for x in it]
    if kind == 'sequence': v['who'] = list(dict.fromkeys(y for x in it if x['a'] for y in (x['a'], x['b']))); kind = v['kind'] = 'sequence' if v['who'] else 'steps'; [x.update(why='') for x in it if not v['who']]
    if kind == 'tree':
        st = []
        for n, x in enumerate(it):
            while st and it[st[-1]]['ind'] >= x['ind']: st.pop()
            x['p'] = st[-1] if st else -1; x['lv'] = len(st); st.append(n)
    return v


def pages(v, tall):
    """long slides become several pages, cut between spoken groups"""
    lim = PAGE.get(v['kind'], (99, 99))[tall]; n = len(v['it'])
    if n <= lim or v['kind'] == 'tree' or v['kind'] == 'walk' and n <= 22: return [v]
    size = math.ceil(n / math.ceil(n / lim)); cut = [0]; ends = [max(a) + 1 for a, _ in v['groups'] if a]
    while n - cut[-1] > lim: e = [x for x in ends if cut[-1] + 1 < x <= cut[-1] + lim]; cut.append(min(e, key=lambda x: abs(x - cut[-1] - size)) if e else cut[-1] + size)
    o = []
    for a, b in zip(cut, cut[1:] + [n]):
        g = [([x - a for x in i if a <= x < b], s) for i, s in v['groups'] if (a <= max(i) < b if i else a == 0)]; o.append(dict(v, it=v['it'][a:b], groups=g, first=v.get('first', 0) + a, more=b < n))
    return o


# ================================================================== drawing
def init(g):
    """take the drawing helpers of render.py"""
    globals().update({k: g[k] for k in 'TH STYLE PT W H text wrap ms one fitz rr col lay cl out io back icons_draw icons director Code cairo PangoCairo html'.split()})
    return dict(flow=Flow, cycle=Cycle, sequence=Sequence, compare=Compare, steps=Steps, graph=Graph, gantt=Gantt, tree=Tree, timeline=Timeline, mistake=Mistake, venn=Venn, terminal=Terminal, walk=Walk)


RED, GREEN = '#D8403F', '#1E9E62'
def ac(i, j=0): return TH.ac(i, j)
def sub(i): return TH.SUB or TH.ink(i)
def put(c, x, y, w, h, s, z, f, k, e=9, al=.5, a=1):
    """text fitted in a box, centred up and down"""
    if not s or e <= 0: return
    while z > 12 and (wrap(s, z, f, w)[2] > h or max(ms(t, z, f)[0] for t in s.split()) > w): z *= .94
    text(c, x, y + (h - wrap(s, z, f, w)[2]) / 2, s, z, f, k, w, al, e, a=a)
def cell(c, x, y, w, h, e, i, j=0, fill=None):
    """a small coloured box in the look of the style -> colour for its text"""
    if e <= 0: return TH.ink(i)
    c.save()
    if fill is None and TH.boxed: k = TH.box(c, x, y, w, h, e, i, j); c.restore(); return k
    p = max(.001, back(e / .4)); c.translate(x + w / 2, y + h / 2); c.scale(p, p); rr(c, -w / 2, -h / 2, w, h, 18)
    if fill: b, k = fill, '#FFFFFF'
    elif STYLE == 'motion': b, k = (TH.ac(i), TH.on(i)) if j % 2 else (TH.ink(i), TH.pal(i)[0] if i % 4 != 1 else '#1B1210')
    else: b, k = TH.ac(i, j), '#FFFFFF'
    col(c, b); c.fill(); c.restore(); return k
def panel(c, x, y, w, h, e, i):
    """the animation style has scenery behind, so drawings need a sheet of paper"""
    if STYLE == 'animation': TH.box(c, x, y, w, h, e, i)
def inset(k): return 34 * k if STYLE == 'animation' else 0
def arrow(c, x1, y1, x2, y2, p, k, lw=5, a=1, dash=False):
    d = math.dist((x1, y1), (x2, y2))
    if p <= 0 or d < 2: return
    p = io(p); X, Y = x1 + (x2 - x1) * p, y1 + (y2 - y1) * p; g = math.atan2(y2 - y1, x2 - x1); s = min(lw * 4.2, d * .5); col(c, k, a); c.set_line_width(lw); c.set_line_cap(1); c.set_line_join(1); c.new_path(); c.move_to(x1, y1)
    if dash: c.set_dash([lw * 2.4, lw * 2.4])
    c.line_to(X, Y); c.stroke(); c.set_dash([])
    for q in (2.6, -2.6): c.move_to(X, Y); c.line_to(X + s * math.cos(g + q), Y + s * math.sin(g + q))
    c.stroke()
    if p < 1: c.arc(X, Y, lw * 2.6, 0, 7); c.fill()
def line(c, P, p, k, lw=4, a=1):
    """first part p of a path"""
    L = sum(math.dist(a_, b) for a_, b in zip(P, P[1:])) * p; c.new_path(); c.move_to(*P[0])
    for a_, b in zip(P, P[1:]):
        d = math.dist(a_, b)
        if d > L: d and c.line_to(a_[0] + (b[0] - a_[0]) * L / d, a_[1] + (b[1] - a_[1]) * L / d); break
        c.line_to(*b); L -= d
    col(c, k, a); c.set_line_width(lw); c.set_line_cap(1); c.set_line_join(1); c.stroke()
def edge(a, b, hw, hh, gap):
    """where the line from box centre a to b leaves the box"""
    dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1; t = min(hw / abs(dx) if dx else 9e9, hh / abs(dy) if dy else 9e9) + gap / d; return a[0] + dx * t, a[1] + dy * t


class Slide:
    dur = 1.7
    def __init__(s, q, v): s.v, s.it, s.base = v, v['it'], q; s.q = v['q']; s.cues = [q] + [x for x in s.q if x]; s.first = v.get('first', 0); s.setup()
    def setup(s): pass
    def E(s, E, n): return E(s.q[n]) if s.q[n] else E(s.base)
    def now(s, E): return max([n for n in range(len(s.it)) if s.q[n] and E(s.q[n]) > 0] or [-1])
    def group(s, E):
        """items that belong to what the voice is saying now"""
        n = s.now(E); return next((set(a) for a, _ in reversed(s.v['groups']) if n in a), {n})
    def dim(s, E, n, low=.5):
        """1 for the step being explained, lower for the older ones"""
        g = s.group(E)
        if n in g: return 1
        later = [E(s.q[m]) for m in g if m >= 0 and s.q[m]]; return 1 - (1 - low) * cl(max(later or [0]) / .4)


class Flow(Slide):
    def setup(s): s.ic = [director.icon(x['t'])[0] for x in s.it]; s.ic = s.ic if all(s.ic) else None
    def g(s, w, k):
        n = len(s.it)
        if PT: return 1, (150 if s.ic else 120) * k, 64 * k, min(w, 700 * max(k, .8))
        most = 5 if w > 1300 else 4; cols = n if n <= most else math.ceil(n / 2) if n <= 2 * most else most; gap = 96 * k if n > 1 else 0; return cols, (250 if s.ic else 150) * k, gap, min(420 * k, (w - gap * (cols - 1)) / cols)
    def h(s, w, k): cols, ch, gap, _ = s.g(w, k); r = math.ceil(len(s.it) / cols); return r * ch + (r - 1) * gap
    def d(s, c, x, y, w, k, E, i, j):
        cols, ch, gap, cw = s.g(w, k); x += (w - cols * cw - (cols - 1) * gap) / 2; P = []
        for n in range(len(s.it)): r, q = divmod(n, cols); q = cols - 1 - q if r % 2 else q; P.append((x + q * (cw + gap) + cw / 2, y + r * (ch + gap) + ch / 2))
        for n, (X, Y) in enumerate(P):
            e = s.E(E, n)
            if e <= 0: continue
            if n: a = edge(P[n - 1], P[n], cw / 2, ch / 2, 10); b = edge(P[n], P[n - 1], cw / 2, ch / 2, 12); arrow(c, *a, *b, e / .5, ac(i) if STYLE != 'animation' else TH.INK, 6 * max(k, .7))
            e -= .35 if n else 0; ink = cell(c, X - cw / 2, Y - ch / 2, cw, ch, e, i, n)
            if s.ic and e > 0:
                ik = ac(i, n) if TH.boxed else ink
                if PT: icons_draw(c, s.ic[n], X - cw / 2 + 85 * k, Y, 90 * k, e - .1, ik, 5 * k); put(c, X - cw / 2 + 150 * k, Y - ch / 2, cw - 170 * k, ch, s.it[n]['t'], 54 * k * TH.zb, TH.BD, ink, e - .2)
                else: icons_draw(c, s.ic[n], X, Y - 42 * k, 112 * k, e - .1, ik, 6 * k); put(c, X - cw / 2 + 14 * k, Y + 28 * k, cw - 28 * k, ch / 2 - 34 * k, s.it[n]['t'], 50 * k * TH.zb, TH.BD, ink, e - .2)
            else: put(c, X - cw / 2 + 14 * k, Y - ch / 2 + 8 * k, cw - 28 * k, ch - 16 * k, s.it[n]['t'], 52 * k * TH.zb, TH.BD, ink, e - .2)


class Cycle(Slide):
    def h(s, w, k): return 640 * k if not PT else 860 * k
    def d(s, c, x, y, w, k, E, i, j):
        n = len(s.it) - 1; H_ = s.h(w, k); cw, ch = (330 * k, 120 * k) if not PT else (min(330 * k, w * .42), 130 * k); rx, ry = min(w / 2 - cw / 2, 560 * k), H_ / 2 - ch / 2; P = [(x + w / 2 + rx * math.cos(-math.pi / 2 + math.tau * a / n), y + H_ / 2 + ry * math.sin(-math.pi / 2 + math.tau * a / n)) for a in range(n)]
        for m in range(n + 1):
            e = s.E(E, m)
            if e <= 0: continue
            if m: a, b = P[m - 1], P[m % n]; arrow(c, *edge(a, b, cw / 2, ch / 2, 12), *edge(b, a, cw / 2, ch / 2, 14), e / .55, ac(i) if STYLE != 'animation' else TH.INK, 6 * max(k, .7))
            if m < n: X, Y = P[m]; e -= .35 if m else 0; ink = cell(c, X - cw / 2, Y - ch / 2, cw, ch, e, i, m); put(c, X - cw / 2 + 12 * k, Y - ch / 2 + 8 * k, cw - 24 * k, ch - 16 * k, s.it[m]['t'], 48 * k * TH.zb, TH.BD, ink, e - .2)


class Sequence(Slide):
    def rh(s, w, k): return (112 if PT or any(t['a'] and ms(t['t'], 40 * k * TH.zb, TH.BD)[0] > w / len(s.v['who']) - 50 * k for t in s.it) else 78) * k
    def h(s, w, k): return 112 * k + len(s.it) * s.rh(w - 2 * inset(k), k) + 26 * k + 2 * inset(k)
    def d(s, c, x, y, w, k, E, i, j):
        e0 = E(s.base); H_ = s.h(w, k); c.save(); panel(c, x, y, w, H_, e0, i); p = inset(k); x += p; w -= 2 * p; y += p; H_ -= 2 * p; who = s.v['who']; n = len(who); D = w / n if n > 1 else w; X = {a: x + D * (m + .5) for m, a in enumerate(who)}; cw = min(330 * k, D * .88); ink = TH.ink(i)
        for m, a in enumerate(who):
            K_ = cell(c, X[a] - cw / 2, y, cw, 88 * k, e0 - m * .12, i, m); put(c, X[a] - cw / 2 + 10, y, cw - 20, 88 * k, a, 48 * k * TH.zb, TH.HD, K_, e0 - m * .12 - .2); q = io((e0 - .4) / .6)
            if q > 0: line(c, [(X[a], y + 92 * k), (X[a], y + H_)], q, ink, 3, .35)
        Y = y + 112 * k; r = s.rh(w, k)
        for m, t in enumerate(s.it):
            e = s.E(E, m)
            if e > 0:
                a = s.dim(E, m, .6)
                if t['a'] is None:
                    z = fitz(t['t'], 36 * k * TH.zb, TH.HD, w * .6); L = ms(t['t'], z, TH.HD)[0] + 40 * k; c.save(); rr(c, x + w / 2 - L / 2, Y + r * .2, L, r * .62, 12); col(c, ac(i, 1), cl(e / .3)); c.fill(); c.restore(); one(c, x + w / 2, Y + r * .51, t['t'], z, TH.HD, TH.on(i) if STYLE != 'motion' else TH.on(i), .5, cl(e / .3))
                else:
                    A, B = X[t['a']], X[t['b']]; K_ = ac(i, who.index(t['a'])); yy = Y + r * .84
                    if A == B:
                        v = -1 if n > 1 and t['a'] == who[-1] else 1; bw = max(D - 90 * k, 160 * k) if n > 1 else w / 2 - 90 * k      # the last one turns to the inside
                        line(c, [(A, Y + r * .3), (A + v * 60 * k, Y + r * .3), (A + v * 60 * k, yy), (A + v * 26 * k, yy)], io(e / .5), K_, 5, a); arrow(c, A + v * 40 * k, yy, A + v * 8, yy, (e - .3) / .3, K_, 5, a); put(c, A + 74 * k if v > 0 else A - 74 * k - bw, Y + r * .2, bw, r * .7, t['t'], 40 * k * TH.zb, TH.BD, ink, e - .25, 0 if v > 0 else 1, a)
                    else: g = 9 if B > A else -9; arrow(c, A + g, yy, B - g, yy, e / .7, K_, 5, a); bw = max(abs(B - A) - 40 * k, 220 * k); put(c, (A + B) / 2 - bw / 2, Y, bw, r * .74, t['t'], 42 * k * TH.zb, TH.BD, ink, e - .2, .5, a)
            Y += r
        c.restore()


class Compare(Slide):
    def g(s, w, k):
        w -= 2 * inset(k); n = s.v['n']; z = 44 * k * TH.zb; L = [ms(q, z * .9, TH.HD)[0] for x in s.it for q in x['l'].split()]; lw = min(w * .34, max(w * (.22 if n < 3 else .18), max(L) + 24 * k)) if L else 0; cw = (w - lw) / n; return lw, cw, z, (104 * k if s.v['head'] else 0), [max([wrap(t, z, TH.BD, cw - 40 * k)[2] for t in x['c'] if t] + [wrap(x['l'], z * .9, TH.HD, lw - 16 * k)[2] if x['l'] else 0]) + 34 * k for x in s.it]
    def h(s, w, k): lw, cw, z, hh, R = s.g(w, k); return hh + sum(R) + 2 * inset(k)
    def d(s, c, x, y, w, k, E, i, j):
        e0 = E(s.base); lw, cw, z, hh, R = s.g(w, k); H_ = s.h(w, k); c.save(); panel(c, x, y, w, H_, e0, i); p = inset(k); x += p; y += p; w -= 2 * p; ink = TH.ink(i); Y = y + hh; full = sum(R)
        for m in range(s.v['n']):
            X = x + lw + m * cw
            if m < len(s.v['head']): K_ = cell(c, X + 8 * k, y, cw - 16 * k, hh - 16 * k, e0 - m * .25, i, m); put(c, X + 20 * k, y, cw - 40 * k, hh - 16 * k, s.v['head'][m], 58 * k, TH.HD, K_, e0 - m * .25 - .2)
            if m: line(c, [(X, y + hh), (X, y + hh + full)], io((e0 - .5) / .6), ink, 3, .35 * cl(e0))
        for m, (t, h) in enumerate(zip(s.it, R)):
            e = s.E(E, m)
            if e > 0:
                if m: line(c, [(x, Y), (x + w, Y)], io(e / .5), ink, 2, .22)
                if m in s.group(E): c.new_path(); rr(c, x, Y + 4, w, h - 8, 12); col(c, ac(i), .13 * cl(e / .4)); c.fill()
                if t['l']: put(c, x + 6 * k, Y, lw - 16 * k, h, t['l'], z * .9, TH.HD, ac(i), e, 0)
                for q, v in enumerate(t['c']): put(c, x + lw + q * cw + 20 * k, Y, cw - 40 * k, h, v, z, TH.BD, ink, e - .2 - .35 * q)
            Y += h
        c.restore()


class Steps(Slide):
    def g(s, w, k):
        w -= 2 * inset(k); z = 66 * k * (1 if TH.zb == 1 else 1.05); g = 92 * k; why = any(t['why'] for t in s.it); a = (w - g) * (.56 if why and not PT else 1)
        big = max(ms(t['t'], z, TH.BD)[0] for t in s.it); z *= max(.6, min(1, a / big))
        if why and not PT: a = min(a, max(max(wrap(t['t'], z, TH.BD, a)[1]) for t in s.it) + 70 * k)
        b = w - g - a - 30 * k; R = []
        for t in s.it: h = wrap(t['t'], z, TH.BD, a)[2]; u = wrap(t['why'], z * .6, TH.BD, a if PT else b)[2] if t['why'] else 0; R.append((h, u, (h + u + 4 * k if PT and u else max(h, u)) + 30 * k))
        return z, g, a, b, R
    def h(s, w, k): return sum(r[2] for r in s.g(w, k)[4]) + 2 * inset(k)
    def d(s, c, x, y, w, k, E, i, j):
        e0 = E(s.base); c.save(); panel(c, x, y, w, s.h(w, k), e0, i); p = inset(k); x += p; y += p; w -= 2 * p; z, g, a, b, R = s.g(w + 2 * p, k); ink = TH.ink(i); N = len(s.it)
        for n, (t, (h, u, r)) in enumerate(zip(s.it, R)):
            e = s.E(E, n)
            if e > 0:
                al = s.dim(E, n, .55); end = n == N - 1 and not s.v.get('more') and N > 1
                if end: q = io((e - .25) / .4); o, lw, _ = wrap(t['t'], z, TH.BD, a); q > 0 and (rr(c, x + g - 18 * k, y + 5 * k, (max(lw) + 36 * k) * q, h + 16 * k, 14), col(c, GREEN), c.fill())
                if n: line(c, [(x + 34 * k, y - r * .0 - R[n - 1][2] + 15 * k + z * 1.12), (x + 34 * k, y + 15 * k + z * .1)], io(e / .35), ac(i), 4, .55)
                TH.bullet(c, x + 34 * k, y + 15 * k + z * .61, 46 * k, e, i, n, n + 1 + s.first); text(c, x + g, y + 13 * k, t['t'], z, TH.BD, '#FFFFFF' if end and e > .4 else ink, a, 0, e - .1, a=al)
                if t['why']: text(c, x + g if PT else x + g + a + 30 * k, y + 15 * k + (h + 4 * k if PT else (h - u) / 2), t['why'], z * .6, TH.BD, ac(i, 1) if STYLE != 'motion' else ac(i), a if PT else b, 0, e - .6, a=al)
            y += r
        c.restore()


class Graph(Slide):
    dur = 2.2
    def setup(s):
        F = [t for t in s.it if t['k'] == 'fn']; P = [t for t in s.it if t['k'] == 'pt']; V = [t['x'] for t in P] + [t['x'] for t in s.it if t['k'] == 'vert']; r = {t['ax']: (t['a'], t['b']) for t in s.it if t['k'] == 'range'}
        m = max([5] + [abs(v) * 1.25 for v in V]); s.xr = r.get('x', (-m, m)); a, b = s.xr; N = 400; s.X = [a + (b - a) * n / N for n in range(N + 1)]; s.F = {id(t): [t['f'](v) for v in s.X] for t in F}
        Y = sorted(v for f in s.F.values() for v in f if v is not None); lim = (b - a) * .8; py = [t['y'] for t in P] + [0]
        if 'y' in r: s.yr = r['y']
        else:
            lo, hi = (Y[0], Y[-1]) if Y else (-m, m); lo, hi = min(max(lo, -lim), *py), max(min(hi, lim), *py)
            if hi - lo < 1: lo, hi = lo - 2, hi + 2
            s.yr = lo - (hi - lo) * .1, hi + (hi - lo) * .1
        s.leg = [n for n, t in enumerate(s.it) if t['k'] in ('fn', 'vert', 'text') or t['k'] == 'pt' and t['t']]
    def g(s, w, k):
        w -= 2 * inset(k); L = 0 if not s.leg else (w if PT else w * .32); lh = [wrap(s.lab(n), 46 * k * TH.zb, TH.BD, L - 70 * k)[2] + 20 * k for n in s.leg]; return w if PT or not L else w - L - 40 * k, L, lh
    def lab(s, n): t = s.it[n]; return f"{t['t']} {t['s']}" if t['k'] == 'pt' else t['t']
    def h(s, w, k): return (600 * k + (sum(s.g(w, k)[2]) + 20 * k if PT else 0)) + 2 * inset(k)
    def d(s, c, x, y, w, k, E, i, j):
        e0 = E(s.base)
        if e0 <= 0: return
        c.save(); panel(c, x, y, w, s.h(w, k), e0, i); p = inset(k); pw, L, lh = s.g(w, k); x += p; y += p; ph = 600 * k; ink = TH.ink(i); (a, b), (lo, hi) = s.xr, s.yr; fx = lambda v: x + (v - a) / (b - a) * pw; fy = lambda v: y + ph - (v - lo) / (hi - lo) * ph; q = io(e0 / .8); z = 28 * k
        def step(r, most): u = r / most; m = 10 ** math.floor(math.log10(u)); return next(m * f for f in (1, 2, 5, 10) if m * f >= u - 1e-9)
        ox, oy = cl(0, a, b), cl(0, lo, hi)
        for ax, r0, r1, st in (('x', a, b, step(b - a, 12 if not PT else 10)), ('y', lo, hi, step(hi - lo, 8))):
            for n in range(math.ceil(r0 / st), math.floor(r1 / st) + 1):
                v = n * st; P = [(fx(v), y), (fx(v), y + ph)] if ax == 'x' else [(x, fy(v)), (x + pw, fy(v))]; line(c, P, q, ink, 1.5, .13)
                if n and q > .5 and not any(t['k'] == 'pt' and abs((t['x'] if ax == 'x' else t['y']) - v) < st * .3 and abs(t['y'] if ax == 'x' else t['x']) < st * .5 for t in s.it): one(c, *((fx(v), min(fy(oy) + z * .75, y + ph - z * .4)) if ax == 'x' else (max(fx(ox) - 10, x + z), fy(v))), f'{v:g}', z, 'Archivo SemiBold', ink, .5 if ax == 'x' else 1, .75)
        arrow(c, x, fy(oy), x + pw, fy(oy), e0 / .8, ink, 3.5); arrow(c, fx(ox), y + ph, fx(ox), y, e0 / .8, ink, 3.5); q > .9 and (one(c, x + pw - 10, fy(oy) - z, 'x', z * 1.2, TH.HD, ink, 1), one(c, fx(ox) + 16, y + z * .6, 'y', z * 1.2, TH.HD, ink, 0)); cc = 0; colour = {}
        for n, t in enumerate(s.it):
            e = s.E(E, n) - (.7 if s.q[n] is None else 0)
            if t['k'] in ('fn', 'pt', 'vert'): colour[n] = ac(i, cc); cc += 1
            if e <= 0 or n not in colour: continue
            c.save(); c.rectangle(x - 4, y - 4, pw + 8, ph + 8); c.clip(); K_ = colour[n]
            if t['k'] == 'fn':
                pts = s.F[id(t)]; m = int(len(pts) * io(e / 1.6)); pen = False; prev = None; c.new_path()
                for u in range(m):
                    v = pts[u]
                    if v is None or prev is not None and abs(v - prev) > (hi - lo) and v * prev < 0: pen = False; prev = v; continue
                    Y = fy(cl(v, lo - (hi - lo), hi + (hi - lo))); (c.line_to if pen else c.move_to)(fx(s.X[u]), Y); pen = True; prev = v
                col(c, K_); c.set_line_width(7 * max(k, .7)); c.set_line_join(1); c.set_line_cap(1); c.stroke()
                if 0 < m < len(pts) and pts[m] is not None: c.arc(fx(s.X[m]), fy(cl(pts[m], lo, hi)), 13, 0, 7); c.fill()
            elif t['k'] == 'vert': c.set_dash([16, 12]); line(c, [(fx(t['x']), y + ph), (fx(t['x']), y)], io(e / .6), K_, 5); c.set_dash([])
            else:
                X, Y = fx(t['x']), fy(t['y']); u = io(e / .5); c.set_dash([8, 8]); line(c, [(X, fy(oy)), (X, Y)], u, K_, 3, .8); line(c, [(fx(ox), Y), (X, Y)], u, K_, 3, .8); c.set_dash([]); r = max(.001, back((e - .3) / .4)); c.new_path(); c.arc(X, Y, 14 * k * r, 0, 7); col(c, K_); c.fill(); c.arc(X, Y, 14 * k * r, 0, 7); col(c, ink); c.set_line_width(3); c.stroke()
                if e > .5: L_ = ms(t['s'], z * 1.25, 'Archivo SemiBold')[0]; rt = X + 26 * k + L_ < x + pw; one(c, X + (24 * k if rt else -24 * k), min(Y + 30 * k, y + ph - z * .6) if t['y'] < 0 else max(Y - 26 * k, y + z), t['s'], z * 1.25, 'Archivo SemiBold', ink, 0 if rt else 1, cl((e - .5) / .3))
            c.restore()
        X, Y = (x, y + ph + 24 * k) if PT else (x + pw + 40 * k, y + max(0, (ph - sum(lh)) / 2))
        for n, h in zip(s.leg, lh):
            e = s.E(E, n)
            if e > 0: n in colour and (rr(c, X, Y + 22 * k, 40 * k * io(e / .3), 14 * k, 7), col(c, colour[n]), c.fill()); text(c, X + (60 * k if n in colour else 0), Y, s.lab(n), 46 * k * TH.zb, TH.BD, ink, L - 70 * k, 0, e - .15)
            Y += h
        c.restore()


class Gantt(Slide):
    def setup(s):
        s.B = [n for n, t in enumerate(s.it) if t['n']]; s.T = [n for n, t in enumerate(s.it) if not t['n']]; s.nm = list(dict.fromkeys(s.it[n]['n'] for n in s.B)); I = sorted((s.it[n]['a'], s.it[n]['b']) for n in s.B); s.rows = any(b[0] < a[1] for a, b in zip(I, I[1:])); s.end = max([b for _, b in I] or [1]); s.st = min([a for a, _ in I] or [0]); s.st = 0 if s.st < s.end * .5 else s.st
    def bar(s, k): return ((len(s.nm) * 86 if s.rows else 170) * k + 70 * k) if s.B else 0
    def th(s, w, k): return [wrap(s.it[n]['t'], 50 * k * TH.zb, TH.BD, w - 2 * inset(k))[2] + 14 * k for n in s.T]
    def h(s, w, k): return s.bar(k) + sum(s.th(w, k)) + (30 * k if s.T else 0) + 2 * inset(k)
    def d(s, c, x, y, w, k, E, i, j):
        e0 = E(s.base)
        if e0 <= 0: return
        c.save(); panel(c, x, y, w, s.h(w, k), e0, i); p = inset(k); x += p; y += p; w -= 2 * p; ink = TH.ink(i); lw = 0
        if s.rows: lw = min(w * .25, max(ms(a, 42 * k * TH.zb, TH.HD)[0] for a in s.nm) + 30 * k)
        else: lw = 16 * k
        aw = w - lw - 24 * k; fx = lambda v: x + lw + (v - s.st) / (s.end - s.st) * aw; hb = s.bar(k) - 70 * k; seen = {}; z = 34 * k
        if s.B: line(c, [(x + lw, y + hb), (x + lw + aw, y + hb)], io(e0 / .7), ink, 4, .6); one(c, fx(s.st), y + hb + 36 * k, f'{s.st:g}', z, 'Archivo SemiBold', ink, .5, cl(e0 / .3)); seen[s.st] = 1; not s.rows and (rr(c, x + lw, y, aw, hb, 14), col(c, ink, .07 * cl(e0)), c.fill())
        now = s.group(E)
        for m, a in enumerate(s.nm):
            if s.rows: put(c, x, y + m * 86 * k, lw - 14 * k, 80 * k, a, 42 * k * TH.zb, TH.HD, ink, e0 - m * .08, 0)
        for n in s.B:
            t, e = s.it[n], s.E(E, n)
            if e <= 0: continue
            m = s.nm.index(t['n']); X, Y, h = fx(t['a']), y + (m * 86 * k + 5 * k if s.rows else 0), 74 * k if s.rows else hb; bw = (fx(t['b']) - X) * io(e / .8); c.save(); c.rectangle(X - 4, Y - 6, bw + 8, h + 12); c.clip(); K_ = cell(c, X + 2, Y, fx(t['b']) - X - 4, h, 9, i, m); c.restore()
            put(c, X + 6, Y, fx(t['b']) - X - 12, h, f"{t['b'] - t['a']:g}" if s.rows else t['n'], (42 if s.rows else 62) * k, TH.HD, K_, e - .3)
            for v in (t['a'], t['b']):
                if v not in seen: seen[v] = 1; line(c, [(fx(v), y + hb), (fx(v), y + hb + 12 * k)], 1, ink, 3); one(c, fx(v), y + hb + 36 * k, f'{v:g}', z, 'Archivo SemiBold', ink, .5, cl((e - .5) / .3))
        Y = y + s.bar(k) + (30 * k if s.B else 0)
        for n, h in zip(s.T, s.th(w + 2 * p, k)): e = s.E(E, n); e > 0 and text(c, x, Y, s.it[n]['t'], 50 * k * TH.zb, TH.BD, ink if n not in now else ac(i), w, .5, e); Y += h
        c.restore()


class Tree(Slide):
    def setup(s):
        s.kids = {n: [m for m, t in enumerate(s.it) if t['p'] == n] for n in range(-1, len(s.it))}; s.lv = max(t['lv'] for t in s.it) + 1; s.leaf = [n for n in range(len(s.it)) if not s.kids[n]]; s.down = not PT and len(s.leaf) <= (6 if STYLE == 'animation' else 9) and s.lv <= 5 or PT and len(s.leaf) <= 4 and s.lv <= 5
        s.pos = {}
        def go(n): s.pos[n] = s.leaf.index(n) if not s.kids[n] else sum(go(m) for m in s.kids[n]) / len(s.kids[n]); return s.pos[n]
        [go(n) for n in s.kids[-1]]
    def h(s, w, k): return (s.lv * 96 + (s.lv - 1) * 74) * k + 2 * inset(k) if s.down else len(s.it) * 74 * k + 2 * inset(k)
    def d(s, c, x, y, w, k, E, i, j):
        e0 = E(s.base); c.save(); panel(c, x, y, w, s.h(w, k), e0, i); p = inset(k); x += p; y += p; w -= 2 * p; ink = TH.ink(i); D = w / len(s.leaf); cw = min(360 * k, D - 20 * k)
        if not s.down: x += max(0, w - max(t['lv'] * 70 * k + ms(t['t'], 42 * k * TH.zb, TH.BD)[0] + 44 * k for t in s.it)) / 2; w = 1e4
        for n, t in enumerate(s.it):
            e = s.E(E, n)
            if e <= 0: continue
            if s.down:
                P = lambda m: (x + (s.pos[m] + .5) * D, y + s.it[m]['lv'] * 170 * k); X, Y = P(n)
                if t['p'] >= 0: A, B = P(t['p']); my = (B + 96 * k + Y) / 2; line(c, [(A, B + 98 * k), (A, my), (X, my), (X, Y - 3)], io(e / .4), ink, 4, .6)
                q = e - (.3 if t['p'] >= 0 else 0); K_ = cell(c, X - cw / 2, Y, cw, 96 * k, q, i, t['lv']); put(c, X - cw / 2 + 10 * k, Y, cw - 20 * k, 96 * k, t['t'], 46 * k * TH.zb, TH.BD, K_, q - .15)
            else:
                X, Y = x + t['lv'] * 70 * k, y + n * 74 * k
                if t['p'] >= 0: A = X - 70 * k + 22 * k; line(c, [(A, y + t['p'] * 74 * k + 64 * k), (A, Y + 34 * k), (X - 6, Y + 34 * k)], io(e / .4), ink, 4, .6)
                bw = min(ms(t['t'], 42 * k * TH.zb, TH.BD)[0] + 44 * k, x + w - X); K_ = cell(c, X, Y + 3 * k, bw, 62 * k, e - .2, i, t['lv']); put(c, X + 10 * k, Y + 3 * k, bw - 20 * k, 62 * k, t['t'], 42 * k * TH.zb, TH.BD, K_, e - .3)
        c.restore()


class Timeline(Slide):
    def g(s, w, k):
        w -= 2 * inset(k); D = w / len(s.it); return D, [wrap(t['t'], 44 * k * TH.zb, TH.BD, (w - 330 * k) if PT else D - 34 * k)[2] for t in s.it]
    def h(s, w, k): D, R = s.g(w, k); return (sum(max(r, 80 * k) + 44 * k for r in R) if PT else 190 * k + max(R)) + 2 * inset(k)
    def d(s, c, x, y, w, k, E, i, j):
        e0 = E(s.base); D, R = s.g(w, k); c.save(); panel(c, x, y, w, s.h(w, k), e0, i); p = inset(k); x += p; y += p; w -= 2 * p; ink = TH.ink(i); Y = y; pv = None
        for n, t in enumerate(s.it):
            e = s.E(E, n); X, C = (x + 270 * k, Y + 40 * k) if PT else (x + D * (n + .5), y + 120 * k)
            if e > 0:
                if pv: line(c, [pv, (X, C)], io(e / .5), ink, 5, .45)
                q = max(.001, back((e - (.3 if n else 0)) / .4)); a = s.dim(E, n, .7); c.new_path(); c.arc(X, C, 19 * k * q, 0, 7); col(c, ac(i, n)); c.fill(); e -= .25 if n else 0
                if n in s.group(E): c.arc(X, C, 31 * k * q, 0, 7); c.set_line_width(4); c.stroke()
                if PT: put(c, x, C - 40 * k, 220 * k, 80 * k, t['d'], 58 * k, TH.HD, ac(i, n), e, 1, a); text(c, X + 60 * k, C - 27 * k * TH.zb, t['t'], 44 * k * TH.zb, TH.BD, ink, w - 330 * k, 0, e - .2, a=a)
                else: put(c, X - D / 2 + 8, y, D - 16, 84 * k, t['d'], 62 * k, TH.HD, ac(i, n), e, .5, a); text(c, X - D / 2 + 17 * k, C + 52 * k, t['t'], 44 * k * TH.zb, TH.BD, ink, D - 34 * k, .5, e - .2, a=a)
            pv = X, C; Y += max(R[n], 80 * k) + 44 * k
        c.restore()


class Mistake(Slide):
    def g(s, w, k): return [wrap(t['t'], 56 * k * TH.zb, TH.BD, w - 180 * k)[2] + 56 * k for t in s.it]
    def h(s, w, k): return sum(s.g(w, k)) + 24 * k * (len(s.it) - 1)
    def d(s, c, x, y, w, k, E, i, j):
        z = 56 * k * TH.zb
        for n, (t, h) in enumerate(zip(s.it, s.g(w, k))):
            e = s.E(E, n)
            if e > 0:
                nx = E(s.q[n + 1]) if not t['ok'] and n + 1 < len(s.it) and s.it[n + 1]['ok'] and s.q[n + 1] else 0; cell(c, x, y, w, h, e, i, n, GREEN if t['ok'] else RED if STYLE != 'motion' else '#8F1420'); X, Y = x + 78 * k, y + h / 2; q = io((e - .3) / .4); r = 26 * k
                if t['ok']: line(c, [(X - r, Y), (X - r * .25, Y + r * .75), (X + r, Y - r * .7)], q, '#FFFFFF', 9 * k)
                else: line(c, [(X - r, Y - r), (X + r, Y + r)], cl(q * 2), '#FFFFFF', 9 * k); q > .5 and line(c, [(X + r, Y - r), (X - r, Y + r)], cl(q * 2 - 1), '#FFFFFF', 9 * k)
                text(c, x + 140 * k, y + 28 * k, t['t'], z, TH.BD, '#FFFFFF', w - 180 * k, 0, e - .2, a=1 - .3 * cl(nx / .4))
                if nx > 0:
                    _, lw, _ = wrap(t['t'], z, TH.BD, w - 180 * k)
                    for m, L in enumerate(lw): Z = y + 28 * k + (m + .55) * z * 1.22; line(c, [(x + 140 * k, Z), (x + 140 * k + L, Z)], io((nx - m * .15) / .4) + .001, '#FFFFFF', 5 * k)
            y += h + 24 * k


class Venn(Slide):
    def setup(s): s.nm = {t['r']: t['t'] for t in s.it if t['k'] == 'name'}; s.T = [n for n, t in enumerate(s.it) if t['k'] == 'text']
    def geo(s, w, k): r = min(235 * k, w * .27); return r, r * .62
    def h(s, w, k): r, _ = s.geo(w, k); return 2 * r + 190 * k + len(s.T) * 70 * k + 2 * inset(k)
    def d(s, c, x, y, w, k, E, i, j):
        e0 = E(s.base)
        if e0 <= 0: return
        c.save(); panel(c, x, y, w, s.h(w, k), e0, i); p = inset(k); y += p; x += p; w -= 2 * p; r, o = s.geo(w, k); CX, CY = x + w / 2, y + 110 * k + r; ink = TH.ink(i); A, B = CX - o, CX + o; u = min(w / 2, r + o + 130 * k); box = CX - u, y + 2, 2 * u, 2 * r + 170 * k; ka, kb = ac(i, 0), ac(i, 1) if STYLE != 'motion' else ink; now = s.group(E)
        def area(R, k_, a):
            for z in R:
                c.save(); c.new_path()
                if z in 'am' : c.arc(A, CY, r, 0, 7); c.clip()
                if z in 'bm' : c.new_path(); c.arc(B, CY, r, 0, 7); c.clip()
                if z in 'abo':
                    for X in dict(a=(B,), b=(A,), o=(A, B))[z]: c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.new_path(); c.rectangle(*box); c.new_sub_path(); c.arc(X, CY, r, 0, math.tau); c.close_path(); c.clip()
                c.set_fill_rule(cairo.FILL_RULE_WINDING); rr(c, *box, 20); col(c, k_, a); c.fill(); c.restore()
        for n, t in enumerate(s.it):
            if t['k'] == 'area' and n in now and s.E(E, n) > 0: area(t['r'], ac(i, 2) if STYLE != 'motion' else ac(i), .5 * cl(s.E(E, n) / .5))
        q = io(e0 / .8); rr(c, *box, 20); col(c, ink, .5 * q); c.set_line_width(3); c.stroke()
        for X, K_, n in ((A, ka, 'a'), (B, kb, 'b')): c.new_path(); c.arc(X, CY, r, -math.pi / 2, -math.pi / 2 + math.tau * q); col(c, K_); c.set_line_width(7 * max(k, .7)); c.stroke(); put(c, (box[0] + 10 if n == 'a' else CX + 8), y + 10 * k, u - 18, 80 * k, s.nm.get(n, n.upper()), 50 * k * TH.zb, TH.HD, K_, e0 - .3)
        for n, t in enumerate(s.it):
            e = s.E(E, n)
            if t['k'] == 'area' and e > 0 and t['t']: X, wd, Y = dict(a=(A - r * .42, r * .95, CY), b=(B + r * .42, r * .95, CY), m=(CX, 2 * (r - o) * .86, CY), o=(CX, 2 * u - 40, y + 2 * r + 140 * k)).get(t['r'], (CX, r, CY)); hh = r if t['r'] != 'o' else 56 * k; put(c, X - wd / 2, Y - hh / 2, wd, hh, t['t'], 58 * k * TH.zb, TH.BD, ink, e - .2)
        Y = box[1] + box[3] + 14 * k
        for n in s.T: e = s.E(E, n); put(c, x, Y, w, 64 * k, s.it[n]['t'], 50 * k * TH.zb, TH.BD, ink, e); Y += 70 * k
        c.restore()


class Mono(Slide):
    F = 'DejaVu Sans Mono Bold'
    def z(s, w, k): return min(42 * k, (w - 130 * k) / max(1, max(ms(s.full(t) or ' ', 100, s.F)[0] for t in s.it)) * 100)
    def full(s, t): return t['t']
    def h(s, w, k): return len(s.it) * s.z(w, k) * 1.5 + (110 if s.top else 60) * k
    top = False
    def sheet(s, c, x, y, w, k, e, i):
        h = s.h(w, k); rr(c, x, y, w, h, 18); col(c, TH.sheet, cl(e / .3)); c.fill()
        if s.top:
            for n, K_ in enumerate(('#FF6B5E', '#FFC44D', '#4CD07D')): c.arc(x + (40 + n * 34) * k, y + 32 * k, 10 * k, 0, 7); col(c, K_, cl(e / .3)); c.fill()
class Terminal(Mono):
    top = True
    def full(s, t): return ('$ ' if t['cmd'] else '') + t['t']
    def d(s, c, x, y, w, k, E, i, j):
        e0 = E(s.base)
        if e0 <= 0: return
        c.save(); s.sheet(c, x, y, w, k, e0, i); z = s.z(w, k); Y = y + 74 * k; now = s.group(E); t0 = None; k0 = 0
        for n, t in enumerate(s.it):
            e = s.E(E, n)                       # the answer comes when the command is typed
            if t['cmd']: t0, k0 = e, .7
            elif t0 is not None: e = min(e, t0 - k0); k0 += .08
            if e > 0:
                cy = Y + z * .75; X = x + 40 * k; a = 1 if n in now else s.dim(E, n, .6); f = t['t']; m = int(len(f) * cl(e / .7)) if t['cmd'] else len(f)
                if t['cmd']: one(c, X, cy, '$', z, s.F, '#7EE2A0', 0, a); X += ms('$ ', z, s.F)[0]
                m and one(c, X, cy, f[:m], z, s.F, '#FFFFFF' if t['cmd'] else '#AEB9C6', 0, a * (1 if t['cmd'] else cl(e / .3)))
                if t['cmd'] and m < len(f): c.rectangle(X + ms(f[:m] or ' ', z, s.F)[0] + 4, cy - z * .5, z * .5, z); col(c, '#FFFFFF'); c.fill()
            Y += z * 1.5
        c.restore()
class Walk(Mono):
    """code: the lines being explained stay bright and the bar slides to them"""
    def d(s, c, x, y, w, k, E, i, j):
        e0 = E(s.base)
        if e0 <= 0: return
        c.save(); s.sheet(c, x, y, w, k, e0, i); z = s.z(w, k); r = z * 1.5; T0 = y + 30 * k; G = [(a, E(s.q[min(a)])) for a, _ in s.v['groups'] if a and s.q[min(a)]]; on = [(a, e) for a, e in G if e > 0]; cur = set(on[-1][0]) if on else set(); prev = set(on[-2][0]) if len(on) > 1 else cur; q = io((on[-1][1] if on else 0) / .45)
        cur = {n for n in cur if s.it[n]['t'].strip()} or cur; prev = {n for n in prev if s.it[n]['t'].strip()} or prev
        if cur: a = min(prev) + (min(cur) - min(prev)) * q; b = max(prev) + (max(cur) - max(prev)) * q; al = q if len(on) == 1 else 1; rr(c, x + 14 * k, T0 + a * r, w - 28 * k, (b - a + 1) * r, 10); col(c, '#FFD166', .16 * al); c.fill(); rr(c, x + 14 * k, T0 + a * r, 8 * k, (b - a + 1) * r, 4); col(c, '#FFD166', al); c.fill()
        for n, t in enumerate(s.it):
            p = cl((e0 - .2 - n * .05) / .3)
            if p <= 0: break
            a = p * (1 if not cur else .38 + .62 * (q if n in cur else 0 if n not in prev else 1 - q) if cur != prev else (1 if n in cur else 1 - .62 * q)); cy = T0 + (n + .5) * r; one(c, x + 74 * k, cy, str(n + 1 + s.first), z * .72, s.F, '#76808E', 1, a)
            m = Code.KW.sub(lambda m: '<span foreground="%s">%s</span>' % (('#7FB8FF', '#8FE0A6', '#8892A0', '#FFC85A')[[bool(g) for g in m.groups()].index(True)], m[0]), html.escape(t['t'])); L = lay(c, '', z, s.F); L.set_markup(m); c.save(); c.rectangle(x, cy - r, w - 10, 2 * r); c.clip(); c.push_group(); c.move_to(x + 96 * k, cy - z * .6); col(c, '#E8EDF2'); PangoCairo.show_layout(c, L); c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
        c.restore()
