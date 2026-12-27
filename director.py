"""Plain script text -> list of scenes. No drawing here, no internet, and no words that are not in the script."""
import re, unicodedata, collections
import slides

STOP = set("""a an the this that these those and or but so because if when while where which who whom whose what how why then than as at by for from in into of off on onto out over to up down with without about after before between through during under again is are was were be been being am do does did done has have had having can could will would shall should may might must not no nor only own same too very just also even still yet ever never always often i you he she it we they me him her us them my your his its our their mine yours one two three first second third next finally let lets now here there all any both each few more most other some such every many much lot make makes made get gets got go goes going want need know think see look say says tell use used using like really thing things way ways something anything everything nothing simply actually basically don't doesn't isn't aren't can't won't it's that's you're we're they're i'm you'll we'll there's what's let's didn't wasn't""".split())
LEAD = re.compile(r"^(?:So|But|And|Now|Then|Also|However|Well|Okay|OK|Therefore|Actually|Basically|In fact|Of course|First|Firstly|Second|Secondly|Third|Thirdly|Fourth|Fifth|Next|Finally|Lastly)\b(?:,\s*|\s+(?=[a-z]))")
ORD = re.compile(r"^(?:First|Firstly|Second|Secondly|Third|Thirdly|Fourth|Fifth|Next|Finally|Lastly|Step \w+)\b", re.I)
ICONS = [(n, re.compile(r'\b(?:%s)\b' % p, re.I)) for n, p in dict(
    db='databases?|storage|sql|mysql|tables?|records?', server='servers?|hosting|backend', laptop='computers?|laptops?|clients?|software|programs?|apps?|applications?|code|coding|programming|screens?',
    globe='internet|web|websites?|world|global|online|browsers?|countr(?:y|ies)|languages?', cloud='clouds?|weather|rain', phone='phones?|mobiles?|smartphones?|calls?', chip='cpu|processors?|chips?|hardware|circuits?|ai|robots?',
    people='people|teams?|users|customers|students|friends|famil(?:y|ies)|society|audience', person='person|user|customer|student|teacher|engineer|human|man|woman|child|yourself',
    book='books?|read|reading|stud(?:y|ying)|learn(?:ing)?|lessons?|chapters?|school|university|college|education', doc='documents?|files?|papers?|reports?|exams?|pages?|contracts?|forms?',
    clock='times?|hours?|minutes?|seconds?|deadlines?|late|wait(?:ing)?|schedules?', calendar='days?|weeks?|months?|years?|dates?|calendar|today|tomorrow', warn='errors?|problems?|dangers?|dangerous|risks?|fails?|failure|mistakes?|warnings?|wrong|bugs?',
    lock='security|secure|passwords?|privacy|private|protect(?:ion)?|safe(?:ty)?|locks?', key='keys?|access|unlock', gear='process(?:es)?|systems?|engines?|machines?|mechanism|functions?|automation|tools?',
    money='money|prices?|costs?|pay(?:ment)?|dollars?|bank|budget|salary|rich|profits?|sales?', chart='data|growth|grow(?:s|ing)?|increas(?:e|es|ing)|statistics|results?|numbers?|percent|market|progress',
    bulb='ideas?|solutions?|creative|creativity|tips?|tricks?|inventions?|understand(?:ing)?', brain='brain|mind|memory|thinking|focus|psychology|intelligence', heart='heart|love|health|healthy|feelings?|emotions?|life|body',
    star='best|quality|success|successful|excellent|great|winners?|favou?rite', chat='talk(?:ing)?|messages?|conversations?|communicat\\w+|speak(?:ing)?|requests?|respon(?:se|ses|ds?)|answers?|social', search='search(?:es|ing)?|find|finding|research|discover(?:y)?|explore',
    target='goals?|targets?|aims?|purpose|objectives?', rocket='fast|faster|speed|launch|start(?:ing|up)?|quick(?:ly)?|space|performance', home='homes?|houses?|rooms?|buildings?', cup='coffee|tea|drink(?:ing)?|water|morning',
    moon='sleep(?:ing)?|night|dreams?|rest|bed', sun='sun(?:light)?|energy|light|summer|heat|power', leaf='nature|plants?|trees?|environment|green|food', mail='emails?|mail|letters?|send(?:s|ing)?', cart='shops?|shopping|stores?|buy(?:ing)?|orders?|products?', flag='finish|end|milestones?|countries|start line').items()]
ABBR = re.compile(r"(?:\b(?:Mr|Mrs|Ms|Dr|Prof|vs|etc|Fig|No|St|Inc|Ltd|e\.g|i\.e|a\.m|p\.m|U\.S)|\b[A-Z])\.$")


def clean(t):
    t = t.replace('\r\n', '\n').replace('\r', '\n').replace('\ufeff', '').replace('\u00a0', ' ').replace('\t', '    ')
    t = re.sub(r'[\u200b-\u200f\u202a-\u202e\ufe0f]', '', t)
    return ''.join(ch for ch in t if ch == '\n' or (unicodedata.category(ch) not in ('Cc', 'Cs', 'Co') and not 0x1F000 <= ord(ch) <= 0x1FAFF))


def inline(s):
    s = re.sub(r'\[([^\]]+)\]\(https?://[^)]+\)', r'\1', s)
    s = re.sub(r'(\*\*|__|`)(.+?)\1', r'\2', s)
    s = re.sub(r'^\s*[\[(]?\d{1,2}:\d{2}(?::\d{2})?[\])]?\s*(?:-\s*)?', '', s)
    return re.sub(r'\s+', ' ', s).strip()


def arabic(s):
    a = len(re.findall(r'[\u0600-\u06ff]', s)); l = len(re.findall(r'[A-Za-z]', s))
    f = re.search(r'[A-Za-z\u0600-\u06ff]', s)
    return a > l or bool(f and a > 3 and f[0] > '\u0600')   # a line that starts in Arabic is a note


def sentences(p):
    out, cur = [], ''
    for tk in re.split(r'(?<=[.?!])(?:["\'”’)]*)\s+', p):
        cur = (cur + ' ' + tk).strip()
        if ABBR.search(cur) and not re.search(r'\b(?:etc|a\.m|p\.m)\.$', cur): continue
        out.append(cur); cur = ''
    if cur: out.append(cur)
    res = []
    for s in out:                       # the voice cannot take very long sentences
        while len(s) > 260:
            c = [m.end() for m in re.finditer(r'[,;:]\s', s[:250]) if m.end() > 70] or [m.end() for m in re.finditer(r'\s', s[:220])] or [220]
            res.append(s[:c[-1]].strip()); s = s[c[-1]:].strip()
        if re.search(r'\w', s): res.append(s)
    return res


def elements(text):
    """script -> [('head',t) ('para',t) ('list',[..]) ('code',t) ('table',[[..]]) ('q',{}) ('note',t)]"""
    L = clean(text).split('\n'); o = []; i = 0; buf = []
    def flush():
        if buf: o.append(('para', ' '.join(buf))); buf.clear()
    while i < len(L):
        raw = L[i]; s = raw.strip(); i += 1
        if s.startswith('```'):
            flush(); code = []
            while i < len(L) and not L[i].strip().startswith('```'): code.append(L[i].rstrip()); i += 1
            i += 1; v = slides.parse(s[3:].strip(), code, arabic)
            if v: o.append(('viz', v)); continue
            if any(x.strip() for x in code): o.append(('code', '\n'.join(code).strip('\n')))
            continue
        if not s: flush(); continue
        if re.fullmatch(r'[-*_=]{3,}', s) or re.fullmatch(r'\[[^\]]*\]', s): flush(); continue
        if len(slides.ARROW.split(s)) > 2 and len(s) < 160 and not arabic(s) and not re.search(r'[.?!]$|^\W', s):      # A -> B -> C on its own line
            flush(); o.append(('viz', slides.parse('flow', [inline(s)], arabic))); continue
        if s.startswith('|') and s.count('|') > 2:
            flush(); rows = []; i -= 1
            while i < len(L) and L[i].strip().startswith('|'):
                r = [inline(x) for x in L[i].strip().strip('|').split('|')]; i += 1
                if not all(re.fullmatch(r':?-*:?', x) for x in r): rows.append(r)
            n = max(map(len, rows)) if rows else 0
            if n: o.append(('table', [r + [''] * (n - len(r)) for r in rows]))
            continue
        if arabic(s): flush(); o.append(('note', inline(re.sub(r'^[#>*\-\s]+', '', s)))); continue
        m = re.match(r'#{1,6}\s+(.*)', s)
        if m: flush(); o.append(('head', inline(m[1]).rstrip(':'))); continue
        m = re.match(r'(?:Q|Question)\s*(?:\(([^)]*)\))?\s*[:.]\s*(.+)', s)
        if m:
            flush(); q = dict(src=(m[1] or '').strip(), text=inline(m[2]), opts=[], right=None, ans='')
            while i < len(L):
                x = L[i].strip()
                a = re.match(r'([A-Fa-f])\s*[).]\s*(.+)', x); b = re.match(r'(?:Answer|Ans)\s*:\s*(.+)', x, re.I)
                if not x: i += 1; continue
                if a and not q['ans']: q['opts'].append(inline(a[2])); i += 1
                elif b:
                    r = inline(b[1]); i += 1; c = re.match(r'([A-Fa-f])\b\s*[).:,-]*\s*(.*)', r)
                    if c and q['opts'] and ord(c[1].upper()) - 65 < len(q['opts']): q['right'] = ord(c[1].upper()) - 65; q['ans'] = c[2]
                    else: q['ans'] = r
                    break
                else: break
            o.append(('q', q)); continue
        m = re.match(r'(?:[-*•–]|\d{1,2}[.)])\s+(.*)', s)
        if m:
            flush(); num = s[0].isdigit(); it = [inline(m[1])]
            while i < len(L):
                m = re.match(r'(?:[-*•–]|\d{1,2}[.)])\s+(.*)', L[i].strip())
                if not m: break
                it.append(inline(m[1])); i += 1
            o.append(('list', dict(num=num, it=[x for x in it if x]))); continue
        t = inline(s)
        if not t: continue
        nxt = next((x for x in L[i:] if x.strip()), '')
        if not buf and nxt and len(t.split()) <= 8 and len(t) <= 60 and not re.search(r'[.?!,;:…"”]$', t) and (i >= len(L) or not L[i].strip() or i == 1): o.append(('head', t)); continue
        buf.append(t)
    flush(); return o


def cap(s): return s[:1].upper() + s[1:]
def disp(s): return cap(re.sub(r'[.,;:]+$', '', s.strip()))


def short(s):
    """sentence -> (headline, smaller second line), cut only at natural places"""
    t = LEAD.sub('', s.strip()); t = disp(t)
    if len(t) <= 58: return t, ''
    c = [(m.start(), m.end()) for m in re.finditer(r'(?:: | [—–-] |; |, )', t)] + [(m.start(), m.start() + 1) for m in re.finditer(r' (?=(?:because|which|so that|but|when|if|unless|until|while|without|instead of|even though)\b)', t)]
    c = [(a, b) for a, b in c if 14 <= a <= 62 and len(t) - b >= 8 and t[:a].count(' ') >= 1]
    if c:
        a, b = min(c, key=lambda q: abs(q[0] - 38)); h, r = t[:a], t[b:]
        if len(r) > 150: r = r[:145].rsplit(' ', 1)[0].rstrip(',;:') + ' …'
        return h.rstrip(',;:'), r
    if len(t) <= 170: return t, ''
    return t[:160].rsplit(' ', 1)[0].rstrip(',;:') + ' …', ''


def icon(s, avoid=()):
    c = collections.Counter(); first = {}
    for n, r in ICONS:
        for m in r.finditer(s): c[n] += 1; first.setdefault(n, m.start())
    c = [n for n in sorted(c, key=lambda n: (-c[n], first[n])) if n not in avoid]
    return (c[0], first[c[0]]) if c else (None, 0)


W = r"[\w'’/+#.-]*[\w+#]"
def series(s):
    """'a browser, a server, and a database' -> [(item, position)]"""
    best = None
    for m in re.finditer(rf"((?:{W}(?: {W}){{0,3}}, ){{1,5}}{W}(?: {W}){{0,3}}),? (?:and|or) ({W}(?: {W}){{0,3}})(?=[.?!;:,]|$)", s):
        parts = m[1].split(', ') + [m[2]]; pos = []; p = m.start(1)
        for x in parts: p = s.index(x, p); pos.append(p); p += len(x)
        if not 3 <= len(parts) <= 6: continue
        rest = parts[1:]; n = sorted(len(x.split()) for x in rest)[len(rest) // 2]
        f = parts[0]; pre = s[:pos[0]].rstrip()
        if not pre.endswith(':') and pre + f != f or not pre.endswith(':'):
            d = [k for k in re.finditer(r'\b(?:a|an|the|its|your|our|their|my)\b ', f)]
            w = f.split()
            if d and re.match(r'(?:a|an|the|its|your|our|their|my)\b', rest[0]): cut = d[-1].start()
            else: cut = len(f) - len(' '.join(w[-min(n, len(w)):]))
            pos[0] += cut; parts[0] = f[cut:]
        it = [re.sub(r'^(?:a|an|the|its|your|our|their|my|some|and|or)\s+', '', x, flags=re.I) for x in parts]
        if any(not x or len(x) > 26 or re.search(r'\b(?:is|are|was|were|has|have|will|can)\b', x) or re.match(r'(?:i|you|he|she|we|they|it|this|that|there|to|then|if|when|which|who|so|but|is|are|can|will|not|in|on|at|for|with|by|from)\b', x, re.I) for x in it): continue
        if best is None or len(it) > len(best): best = list(zip(map(cap, it), pos))
    return best


DEF = re.compile(r"^(?:An?\s+|The\s+)?((?:[\w'’+#./-]+ ?){1,4}?) (is|are|means|refers to|stands for) ((?:an?|the|any)\b.*)$", re.I)
def definition(s):
    m = DEF.match(disp(LEAD.sub('', s)))
    if not m or len(m[3]) > 110 or ',' in m[1]: return None
    w = m[1].lower().split()
    if w[0] in STOP or w[-1] in STOP or any(x in ('which', 'that', 'there', 'who') for x in w): return None
    return cap(m[1]), (cap(m[3]) if m[2] in ('is', 'are') else cap(m[2] + ' ' + m[3]))


def stat(s):
    for m in re.finditer(r'(?<![\w.])([$€£]?)(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)\s?(%|percent\b|times\b|million\b|billion\b|thousand\b|hours?\b|minutes?\b|seconds?\b|days?\b|weeks?\b|months?\b|years?\b|dollars?\b|users?\b|people\b|km\b|kg\b)?', s):
        if not (m[1] or m[3] or ',' in m[2]): continue
        u = m[3] or ''; nx = re.match(r'\s([a-z]{3,12})\b', s[m.end():])
        if not u and nx and nx[1] not in STOP: u = nx[1]
        u = '%' if u == 'percent' else u
        if len(s) <= 120 and not (u != '%' and '%' in s): return dict(pre=m[1], n=m[2], u=u, pos=m.start())
    return None


def words(s): return re.findall(r"[A-Za-z][A-Za-z0-9+#'’-]*", s)


class Titles:
    def __init__(s, text):
        s.used = set(); s.g = collections.Counter()
        for p in s.grams(text): s.g[p[0]] += 1
    def grams(s, text):
        for seg in re.split(r'[^\w\s+#\'’-]+|\n', text):
            w = seg.split(); low = [x.lower() for x in w]
            for i in range(len(w)):
                for n in (1, 2, 3):
                    g = low[i:i + n]
                    if len(g) < n or any(x in STOP or len(x) < 3 or x.isdigit() for x in g): continue
                    if re.search(r'(?:ly|ed)$', g[-1]) or re.search(r'ly$', g[0]): continue
                    yield ' '.join(g), ' '.join(w[i:i + n]), (low[i - 1] if i else ''), n
    def pick(s, text):
        best = {}
        for k, shown, prev, n in s.grams(text):
            if k in s.used or (n == 1 and len(k) < 4): continue
            f = s.g[k]
            if not (n >= 2 and f >= 2 or n == 1 and f >= 3 and prev in ('a', 'an', 'the', 'your') and not re.search(r'(?:ing|ed)$', k)): continue
            v = max(0, .8 - text.lower().find(k) / 60) + (f if n == 1 else (f - 1) * 2.2 + .6) + (.5 if prev in ('a', 'an', 'the', 'your', 'of', 'called') else 0) + (.8 if n == 2 and f > 1 else 0)
            best[k] = (best.get(k, (0,))[0] + v, cap(shown))
        if not best: return None
        k = max(best, key=lambda q: best[q][0]); s.used.add(k); return best[k][1]


def build(text, portrait=False, title=''):
    MAXW, MAXS = (42, 3) if portrait else (64, 4)
    el = elements(text); T = Titles('\n'.join(x[1] for x in el if x[0] == 'para')); SC = []; st = dict(head=None, fresh=False, last=None, notes=[])

    def add(say, els, title=None, raw=''):
        n = len(SC)
        if title is None:
            if st['fresh']: title = st['head']; st['fresh'] = False
            elif portrait: title = ''
            elif st['head']: title = st['head']
            else: title = T.pick(raw or ' '.join(s for s, _, _ in say)) or ''
        if title: T.used.add(title.lower())
        nt = st['notes']; st['notes'] = []
        SC.append(dict(title=title, say=say, els=els, notes=nt, words=raw))

    def scene(ss, extra=(), bullets=None):
        """ss: sentences (None marks a paragraph break)"""
        S_ = [x for x in ss if x]; brk = {len([y for y in ss[:i] if y]) for i, x in enumerate(ss) if x is None}
        items, num = (bullets['it'], bullets['num']) if bullets else ([], False)
        if not S_ and not items: return False
        say = []; els = []; raw = ' '.join(S_ + items)
        for i, s in enumerate(S_): say.append([s, [('s%d' % i, 0)], 'p' if i in brk else ''])
        ord_ = sum(bool(ORD.match(s)) for s in S_) >= 2; k = 0; room = (3 if portrait else 5) - (1 if bullets else 0) - len(extra)
        info = []
        for i, s in enumerate(S_):
            q = 's%d' % i; sr = series(s); df = definition(s); nb = stat(s); wn = len(words(s))
            if sr:
                it = []
                for j, (x, p) in enumerate(sr): say[i][1].append((q + '_%d' % j, p)); it.append([q + '_%d' % j, x, icon(x)[0]])
                if not all(x[2] for x in it) or len({x[2] for x in it}) < len(it): it = [[a, b, None] for a, b, _ in it]
                info.append((4, i, ('cards', q, it)))
            elif nb:
                rest = disp(LEAD.sub('', s)); info.append((3.5, i, ('stat', q, nb, rest)))
            elif df: info.append((3, i, ('def', q, df[0], df[1])))
            elif s.rstrip('"”\'').endswith('?') and len(s) < 90: info.append((2.2 if SC or i else 3.6, i, ('big', q, cap(LEAD.sub('', s)), 'q')))
            elif ord_ and ORD.match(s): k += 1; info.append((3, i, ('row', q, *short(s), None, k)))
            elif wn <= 9 and (i == len(S_) - 1 or len(S_) <= 2) and wn > 2: info.append((2.4, i, ('big', q, disp(LEAD.sub('', s)), '')))
            else:
                v = 1 + min(1, sum(T.g[w.lower()] > 1 for w in words(s)) / 4) + (.3 if i == 0 else 0) - (1.2 if wn < 5 else 0)
                info.append((v, i, ('row', q, *short(s), None, 0)))
        # not more than one heavy block of the same kind
        seen = collections.Counter(); fin = []
        for v, i, e in sorted(info, key=lambda a: -a[0]):
            if e[0] in ('cards', 'stat', 'big') and seen[e[0]] >= 1:
                e = ('row', e[1], *short(S_[i]), None, 0); v = 1.2
            seen[e[0]] += 1; fin.append((v, i, e))
        fin.sort(key=lambda a: -a[0]); left = 0 if room <= 0 else (4.2 if portrait else 4.6) - (len(items) if items else 0) * .8 - 2.2 * len(extra); keep = []
        for v, i, e in fin:                      # keep the page light: big blocks cost more room
            w = dict(cards=1.9, stat=2.1, big=1.2).get(e[0], 1.7 if e[0] == 'def' else 1)
            if w > left and e[0] in ('cards', 'stat', 'def') and keep: e = ('row', e[1], *short(S_[i]), None, 0); w = 1
            if keep and e[0] == 'row' and not e[5] and len(e[2].split()) < 3 and len(S_) > 2: continue
            if keep and (w > left or len(keep) >= room): continue
            if room > 0 and (left > 0 or not items): keep.append((v, i, e)); left -= w
        fin = sorted(keep, key=lambda a: a[1])
        els = [e for _, _, e in fin]
        # one lonely row reads better as a statement
        if len(els) == 1 and els[0][0] == 'row' and not bullets and not extra: els = [('big', els[0][1], els[0][2], '')] + ([('row', els[0][1], els[0][3], '', None, 0)] if els[0][3] else [])
        rows = []
        for j, x in enumerate(items):
            say.append([x if re.search(r'[.?!:]$', x) else x + '.', [('b%d' % j, 0)], 'p' if j == 0 else ''])
            m = re.match(r'(.{3,40}?)(?::| [—–-]) (.+)', x); h, sb = (m[1], m[2]) if m else short(x); rows.append(('row', 'b%d' % j, cap(h), sb, None, j + 1 if num else 0))
        if rows and not portrait and 2 <= len(rows) <= 4 and all(len(r[2]) <= 22 and not r[3] for r in rows): rows = [('cards', 'b0', [[r[1], r[2], icon(r[2])[0]] for r in rows])]; rows[0] = ('cards', 'b0', rows[0][2] if all(x[2] for x in rows[0][2]) else [[a, b, None] for a, b, _ in rows[0][2]])
        els += rows
        els += [(e[0], say[-1][1][0][0] if j else say[max(0, len(S_) - 1)][1][0][0], e[1]) for j, e in enumerate(extra)]
        ic, p = icon(raw, (st['last'],)); hero = None
        if ic and not extra and not any(e[0] == 'cards' and any(x[2] for x in e[2]) for e in els): hero = ('s0' if S_ else 'b0', ic); st['last'] = ic
        add([tuple(x) for x in say], els, raw=raw); SC[-1]['hero'] = hero; return True

    cur = []; pend = []
    def cw(): return sum(len(x.split()) for x in cur if x)
    def flush(**k):
        nonlocal cur, pend
        if any(cur) or k.get('bullets'):
            if scene(cur, extra=pend, **k): pend = []
        cur = []
    def viz(v):
        nonlocal cur
        A = [x for x in cur if x]; lead = []                      # the last sentences before the drawing are spoken over it
        while A and len(lead) < 3 and sum(len(x.split()) for x in lead) + len(A[-1].split()) <= 45: lead.insert(0, A.pop())
        if A: cur = A; flush()
        cur = []; st['notes'] += [inline(x) for x in v['notes']]; P = slides.pages(v, portrait)
        for n, g in enumerate(P):
            N = len(g['it']); q = [None if x.get('quiet') else 'v%d' % m for m, x in enumerate(g['it'])]; say = [[x, [], ''] for x in (lead if not n else [])]; live = [m for m in range(N) if q[m]]
            if g['groups']:
                for idx, words_ in g['groups']:
                    ss = sentences(words_) or [words_]; idx = [m for m in idx if q[m]]; mk = [(q[m], int(len(ss[0]) * (0 if g['kind'] == 'walk' else j / max(1, len(idx))))) for j, m in enumerate(idx)]; say += [[x, mk if j == 0 else [], ''] for j, x in enumerate(ss)]
            elif say and len(P) == 1:                             # no words of its own: draw it across the sentences before it
                tot = sum(len(x[0]) for x in say)
                for j, m in enumerate(live):
                    at = tot * j / len(live)
                    for x in say:
                        if at < len(x[0]): x[1].append((q[m], int(at))); break
                        at -= len(x[0])
            else:
                for m in live:
                    t = g['it'][m]['say'].strip()
                    if t: say.append([t if re.search(r'[.?!:]$', t) else t + '.', [(q[m], 0)], ''])
                    elif say: say[-1][1].append((q[m], len(say[-1][0]) * 2 // 3))
                    else: say.append([(v['title'] or st['head'] or 'Look at this') + '.', [(q[m], 0)], ''])
            if not say: say = [[(v['title'] or st['head'] or 'Look at this') + '.', [], '']]
            have = {a for x in say for a, _ in x[1]}; say[-1][1] += [(q[m], len(say[-1][0]) - 1) for m in live if q[m] not in have]; say[0][1].insert(0, ('v', 0))
            add([tuple(x) for x in say], [(g['kind'], 'v', dict(g, q=q))], title=v['title'] or None, raw=' '.join(x[0] for x in say))
            if v['title']: st['fresh'] = False
    for at_, (kind, v) in enumerate(el):
        near = any(k == 'viz' for k, _ in el[at_ + 1:at_ + 2])
        if kind == 'viz': viz(v)
        elif kind == 'head':
            flush()
            if st['fresh'] and st['head']: add([(st['head'] + '.', [('s0', 0)], '')], [('big', 's0', st['head'], '')], title='')
            st['head'], st['fresh'] = v, True
        elif kind == 'para':
            ss = sentences(v)
            if cur and cur[-1] is not None: cur.append(None)
            for j, x in enumerate(ss):
                left = sum(len(y.split()) for y in ss[j:]); n = len([1 for y in cur if y])
                if n and (n >= MAXS or cw() + len(x.split()) > MAXW) and not (left < 12 and cw() + left < MAXW * 1.35 and n <= MAXS): flush()
                cur.append(x)
            if cw() >= MAXW * .6 and not near: flush()
        elif kind == 'list':
            n = 4 if portrait else 6; it = v['it']; g = [it[i:i + n] for i in range(0, len(it), n)]
            if len(g) > 1 and len(g[-1]) == 1: g[-1].insert(0, g[-2].pop())
            if cw() > MAXW * .55: last = [x for x in cur if x][-1]; keep = last if last.endswith(':') else None; cur = cur[:len(cur) - 1 - cur[::-1].index(last)] if keep else cur; flush(); cur = [keep] if keep else []
            for x in g: flush(bullets=dict(num=v['num'], it=x))
        elif kind in ('code', 'table'):
            pend.append((kind, v))
            if cur: flush()
        elif kind == 'note': (SC[-1]['notes'] if SC and not any(cur) and not pend and not st['fresh'] else st['notes']).append(v)
        elif kind == 'q':
            flush(); say = [(v['text'], [('q', 0)], '')]
            for j, x in enumerate(v['opts']): say.append((f"{'ABCDEF'[j]}: {x}" + ('' if re.search(r'[.?!]$', x) else '.'), [('o%d' % j, 0)], ''))
            say.append(('Pause the video, answer it, and come back.', [('pause', 0)], 'Q'))
            a = v['ans']
            if v['right'] is not None: a = f"The answer is {'ABCDEF'[v['right']]}, {v['opts'][v['right']].rstrip('.')}. " + a
            for j, x in enumerate(sentences(a)): say.append((x, [('a%d' % j, 0)] , ''))
            if not a: say.append(('Check your answer.', [('a0', 0)], ''))
            add(say, [('quiz', 'q', dict(v))], title=st['head'] if st['fresh'] else 'Question', raw=v['text']); st['fresh'] = False
    flush()
    if pend and SC: SC[-1]['els'] += [(k, SC[-1]['say'][-1][1][0][0], v) for k, v in pend]
    if st['fresh'] and st['head']: add([(st['head'] + '.', [('s0', 0)], '')], [('big', 's0', st['head'], '')], title='')
    if st['notes'] and SC: SC[-1]['notes'] += st['notes']
    for s in SC: s.setdefault('hero', None)
    return SC


if __name__ == '__main__':
    import sys
    for s in build(open(sys.argv[1], encoding='utf-8').read(), 'portrait' in sys.argv):
        print('##', s['title'], '| hero', s['hero'], '| notes', s['notes'])
        for e in s['els']: print('    ', e)
