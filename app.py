#!/usr/bin/env python3
"""The window. Every choice shows or plays what you will get. Arabic and English."""
import glob, json, locale, os, re, shutil, subprocess, sys, tempfile, threading, time
import paths
from paths import CONF, HERE, OUT, QUIET, VERSION, WIN
paths.fonts()
import gi
gi.require_version('Gtk', '4.0'); gi.require_version('Adw', '1')
from gi.repository import Adw, Gdk, Gio, GLib, Gtk
STYLES = ['dark', 'white', 'motion', 'animation', 'neon', 'math', 'space', 'glass', 'magazine', 'dev']; SIZES = ['wide', 'tall', 'both']; SPEEDS = [.5, .75, 1, 1.25, 1.5, 2]
VOICES = ['af_heart', 'am_michael', 'bf_emma', 'bm_george', 'af_bella', 'am_fenrir']
T = dict(
 ar=dict(app='Scriptoon', script='السكريبت', open='افتح ملف', example='جرّب مثال', hint='Just get your script and drop it here', words='{} كلمة', style='الستايل', dark='دارك بورد', white='وايت بورد', motion='موشن جرافيك', animation='أنيميشن', neon='نيون', math='معادلات', space='فضاء', glass='زجاج', magazine='مجلة', dev='كود', size='المقاس', wide='بالعرض', tall='بالطول', both='الاتنين', wide_s='يوتيوب', tall_s='ريلز وشورتس', both_s='فيديوهين',
  voice='الصوت', tap='دوس عشان تسمع', us='أمريكي', uk='بريطاني', speed='السرعة', name='اسم الفيديو', length='طول الفيديو', preview='معاينة', make='اعمل الفيديو', cancel='إلغاء', folder='فولدر الفيديوهات', help='إزاي أكتب السكريبت', play='شغّل الفيديو', show='افتح الفولدر', new='فيديو جديد', ready='الفيديو جاهز', prep='بجهّز السكريبت', draw='برسم المعاينة', v='بسجّل الصوت', d='برسم الفيديو', j='بجمّع الفيديو', left='فاضل حوالي {} دقيقة', left1='فاضل أقل من دقيقة', long='الريلز والشورتس آخرهم 3 دقايق، والسكريبت ده أطول.',
  empty='الصق السكريبت الأول', arabic='السكريبت لازم يكون بالإنجليزي. الصوت اللي على الجهاز مابيتكلمش عربي.', nospace='المساحة مش كفاية، محتاج حوالي {} جيجا فاضية.', bad='حصلت مشكلة: {}', died='الأداة وقفت فجأة. جرب تاني وهتكمل من مكان ما وقفت.', stopped='اتلغى. لو شغلته تاني بنفس الاختيارات هيكمل من مكان ما وقف.', noread='مقدرتش أفتح الملف ده', closing='الفيديو لسه بيتعمل', closing_b='لو قفلت دلوقتي هيقف، وتقدر تكمله بعدين من مكان ما وقف.', stay='كمّل', quit='اقفل', pv='معاينة المشاهد', look='معاينة الستايل', use='استخدم الستايل ده', prev='اللي قبله', next='اللي بعده', slide='أضف سلايد', slide_h='دوس على السلايد يتحط مكان المؤشر، وبعدها غيّر الكلام اللي جواه. السطر اللي بيبدأ بـ > هو اللي الصوت بيقوله.'),
 en=dict(app='Scriptoon', script='Script', open='Open file', example='Try an example', hint='Just get your script and drop it here', words='{} words', style='Style', dark='Dark board', white='White board', motion='Motion graphics', animation='Animation', neon='Neon', math='Maths', space='Space', glass='Glass', magazine='Magazine', dev='Code', size='Size', wide='Landscape', tall='Portrait', both='Both', wide_s='YouTube', tall_s='Reels and Shorts', both_s='Two videos',
  voice='Voice', tap='Click to listen', us='American', uk='British', speed='Speed', name='Video name', length='Video length', preview='Preview', make='Make video', cancel='Cancel', folder='Videos folder', help='How to write the script', play='Play video', show='Open folder', new='New video', ready='Your video is ready', prep='Reading the script', draw='Drawing the preview', v='Recording the voice', d='Drawing the video', j='Joining the video', left='About {} min left', left1='Less than a minute left', long='Reels and Shorts stop at 3 minutes, and this script is longer.',
  empty='Paste a script first', arabic='The script must be in English. The voice on this computer cannot speak Arabic.', nospace='Not enough space. About {} GB must be free.', bad='Something went wrong: {}', died='The tool stopped suddenly. Try again and it will continue from where it stopped.', stopped='Cancelled. Start it again with the same choices and it will continue from where it stopped.', noread='This file could not be opened', closing='The video is not finished', closing_b='If you close now it stops. You can continue later from the same point.', stay='Keep going', quit='Close', pv='Scene preview', look='Style preview', use='Use this style', prev='Previous', next='Next', slide='Add a slide', slide_h='Click a slide to put it at the cursor, then change its words. A line that starts with > is what the voice says.'))
HELP = dict(ar=[('# عنوان', 'جزء جديد بعنوان'), ('- نقطة', 'قايمة نقط'), ('1. خطوة', 'قايمة مرقمة'), ('سطر بالعربي', 'ملحوظة على الجنب، مابتتقالش'), ('``` كود ```', 'كود بيتكتب على الشاشة، مابيتقالش'), ('| a | b |', 'جدول، مابيتقالش'), ('A -> B -> C', 'مراحل بأسهم. وباقي الرسومات من زرار «أضف سلايد»'), ('> The voice says this line', 'جوه أي سلايد أو كود: الكلام اللي بيتقال على السطور اللي فوقه'), ('Q (Final Spring 2024): What is a server?\nA) A program that waits\nB) A cable\nAnswer: A', 'سؤال امتحان: وقفة، وبعدها الإجابة')],
 en=[('# Title', 'A new part with a title'), ('- Point', 'Bullet list'), ('1. Step', 'Numbered list'), ('A line in Arabic', 'A side note, not spoken'), ('``` code ```', 'Code written on screen, not spoken'), ('| a | b |', 'A table, not spoken'), ('A -> B -> C', 'Steps with arrows. The other drawings are under Add a slide'), ('> The voice says this line', 'Inside a slide or code: what is said about the lines above it'), ('Q (Final Spring 2024): What is a server?\nA) A program that waits\nB) A cable\nAnswer: A', 'Exam question: a pause, then the answer')])
SLIDES = {'flow': ('مراحل ورا بعض', 'Flow'), 'cycle': ('دورة', 'Cycle'), 'sequence': ('رسايل بين طرفين', 'Messages'), 'compare': ('مقارنة', 'Comparison'), 'code': ('شرح كود', 'Code, line by line'), 'terminal': ('أوامر لينكس', 'Terminal'), 'steps': ('حل مسألة', 'Worked problem'), 'graph': ('رسم بياني', 'Graph'), 'venn': ('مجموعات', 'Sets'), 'gantt': ('جدولة CPU', 'CPU schedule'), 'tree': ('شجرة', 'Tree'), 'timeline': ('خط زمني', 'Timeline'), 'mistake': ('غلط وصح', 'Wrong and right')}      # examples/slides, assets/slides
HELP0 = dict(ar='الكلام العادي كفاية، والأداة بتقسمه مشاهد لوحدها. ولو عايز تتحكم أكتر:', en='Plain text is enough, and the tool splits it into scenes. For more control:')
CSS = '''
window.scriptoon, window.scriptoon dialog { font-family: "Baloo Bhaijaan 2", "Archivo", sans-serif; }
window.scriptoon { color: #F3F5EF; font-size: 15px; background-color: #12211C; background-image:
  radial-gradient(ellipse 70% 80% at 0% 0%, rgba(74,132,106,.55), rgba(74,132,106,0)),
  radial-gradient(ellipse 50% 60% at 100% 100%, rgba(214,160,74,.20), rgba(214,160,74,0)),
  radial-gradient(ellipse 60% 60% at 70% 0%, rgba(122,150,128,.20), rgba(122,150,128,0)); }
.scriptoon headerbar { background: transparent; box-shadow: none; }
.scriptoon .brand { font-weight: 800; font-size: 21px; font-family: "Archivo"; }
.scriptoon .ver { font-size: 11px; font-weight: 700; font-family: "Archivo"; padding: 1px 8px; border-radius: 99px; background: rgba(255,255,255,.14); color: #DDE6DC; }
.scriptoon scrolledwindow, .scriptoon viewport, .scriptoon toolbarview, .scriptoon stack { background: transparent; }
.scriptoon .panel, .scriptoon scrolledwindow.panel, .scriptoon stack.foot { background-color: rgba(12,24,20,.42); background-image: linear-gradient(160deg, rgba(255,255,255,.13), rgba(255,255,255,.035) 45%, rgba(255,255,255,.06)); border: 1px solid rgba(255,255,255,.17); border-radius: 24px; box-shadow: 0 10px 30px rgba(3,10,8,.30), inset 0 1px 0 rgba(255,255,255,.20); }
.scriptoon stack.foot { padding: 14px 18px; }
.scriptoon .h { font-weight: 700; font-size: 17px; }
.scriptoon .dim { color: #B7C5BB; font-size: 14px; }
.scriptoon textview, .scriptoon textview text { background: transparent; color: #F7F8F3; font-family: "Archivo", "Noto Sans Arabic", sans-serif; font-size: 17px; caret-color: #FFD166; }
.scriptoon .hint { color: #A9BAAF; font-size: 19px; font-family: "Archivo"; }
.scriptoon button.opt { background-image: none; background-color: transparent; border: 2px solid transparent; border-radius: 16px; padding: 6px; box-shadow: none; color: #D5DED6; font-weight: 500; transition: background-color 160ms ease-out, border-color 160ms ease-out; }
.scriptoon button.opt:hover { background-color: rgba(255,255,255,.08); color: #F3F5EF; }
.scriptoon button.opt:checked, .scriptoon button.opt:checked:hover { color: #FFFFFF; border-color: #FFD166; background-color: rgba(255,209,102,.10); }
.scriptoon button.opt:focus-visible, .scriptoon button.act:focus-visible { outline: 2px solid #FFE3A0; outline-offset: 2px; }
.scriptoon button.opt label { line-height: 1.0; }
.scriptoon button.opt.slim { padding: 2px 6px; min-height: 0; border-radius: 99px; }
.scriptoon .screen { border-radius: 14px; }
.scriptoon button.round { border-radius: 99px; min-width: 38px; min-height: 38px; padding: 0; background: rgba(255,255,255,.08); box-shadow: none; border: none; color: #F3F5EF; }
.scriptoon button.round:hover { background: rgba(255,255,255,.17); }
.scriptoon .thumb { border-radius: 10px; }
.scriptoon .tick { background: #FFD166; color: #14171C; border-radius: 99px; padding: 3px; margin: 7px; opacity: 0; }
.scriptoon button.opt:checked .tick { opacity: 1; }
.scriptoon .shape { border: 2.5px solid #C2CFC5; border-radius: 5px; }
.scriptoon button.opt:checked .shape { border-color: #FFD166; background: rgba(255,209,102,.22); }
.scriptoon .ava { background: rgba(255,255,255,.16); border-radius: 99px; min-width: 36px; min-height: 36px; }
.scriptoon button.opt:checked .ava { background: #FFD166; color: #14171C; }
.scriptoon .num { font-size: 17px; font-weight: 700; font-family: "Archivo"; }
.scriptoon button.act { border-radius: 99px; padding: 5px 18px; min-height: 32px; font-weight: 600; background-image: none; background-color: rgba(255,255,255,.08); border: none; color: #F3F5EF; box-shadow: none; transition: background-color 160ms ease-out, box-shadow 160ms ease-out, transform 120ms ease-out; }
.scriptoon button.act:hover { background-color: rgba(255,255,255,.16); }
.scriptoon button.act.gold { color: #FFDB8C; background-color: rgba(255,209,102,.13); }
.scriptoon button.act.main { background-image: none; background-color: #FFD166; color: #1B1A12; font-size: 16px; font-weight: 700; padding: 6px 28px; min-height: 36px; }
.scriptoon button.act.main:hover { background-image: none; background-color: #FFDD8C; box-shadow: 0 4px 16px rgba(255,209,102,.24); }
.scriptoon button.act.gold:hover { background-color: rgba(255,209,102,.23); }
.scriptoon button.act:active { transform: scale(.97); }
.scriptoon button:disabled { opacity: .5; }
.scriptoon .big { font-size: 27px; font-weight: 700; font-family: "Archivo"; }
.scriptoon entry { background: rgba(255,255,255,.07); border: none; border-radius: 99px; min-height: 42px; padding: 0 18px; color: #F3F5EF; box-shadow: none; }
.scriptoon progressbar trough { min-height: 10px; border-radius: 9px; background: rgba(255,255,255,.14); }
.scriptoon progressbar progress { min-height: 10px; border-radius: 9px; background-image: linear-gradient(90deg, #F2B63C, #FFDF94); }
.scriptoon .lang { background: rgba(255,255,255,.08); border: none; border-radius: 99px; padding: 3px; }
.scriptoon .lang button { font-weight: 600; padding: 0 13px; min-height: 26px; border-radius: 99px; background: transparent; box-shadow: none; color: #C9D4CB; transition: background-color 160ms ease-out; }
.scriptoon .lang button:checked { background: rgba(255,255,255,.18); color: #FFFFFF; }
.scriptoon .code { font-family: "DejaVu Sans Mono"; font-size: 13px; background: rgba(255,255,255,.08); border-radius: 10px; padding: 8px 12px; }
.scriptoon dialog sheet { background-color: #1B2E27; background-image: radial-gradient(ellipse 80% 70% at 0% 0%, rgba(84,140,114,.36), rgba(84,140,114,0)); border: 1px solid rgba(255,255,255,.18); border-radius: 24px; color: #F3F5EF; }
'''
NOSLEEP = ['systemd-inhibit', '--what=sleep:idle', '--who=Scriptoon', '--why=Making a video'] if shutil.which('systemd-inhibit') else []
def fmt(s): s = round(s); return f'{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}' if s >= 3600 else f'{s // 60}:{s % 60:02d}'
def lab(t, *cls, x=0, **k): return Gtk.Label(label=t, css_classes=list(cls), xalign=x, **k)
def box(v=False, gap=8, *kids, **k):
    b = Gtk.Box(orientation=int(v), spacing=gap, **k); [b.append(x) for x in kids]; return b
def button(t, cb, *cls, icon=None):
    b = Gtk.Button(css_classes=['act', *cls], valign=Gtk.Align.CENTER); b.set_child(box(False, 8, Gtk.Image(icon_name=icon), Gtk.Label(label=t), halign=Gtk.Align.CENTER) if icon else Gtk.Label(label=t)); b.connect('clicked', lambda *_: cb()); return b
_tex = {}
def texture(f):
    if f not in _tex: _tex[f] = Gdk.Texture.new_from_filename(f)
    return _tex[f]

class Loop(Gtk.Picture):
    """a moving sample of one style"""
    def __init__(s, style):
        super().__init__(can_shrink=True, content_fit=Gtk.ContentFit.COVER, overflow=Gtk.Overflow.HIDDEN, css_classes=['thumb']); s.style, s.n = style, 0
    def slide(s, k): s.fr = sorted(glob.glob(f'{HERE}/assets/slides/{k}/*.jpg')); s.set_size_request(240, 135); s.fr and s.set_paintable(texture(s.fr[-1])); s.n = 0; return s
    def shape(s, tall): s.fr = sorted(glob.glob(f"{HERE}/assets/{s.style}-{'portrait' if tall else 'landscape'}/*.jpg")); s.set_size_request(*((66, 117) if tall else (126, 71))); s.still()
    def still(s): s.n = 0; s.fr and s.set_paintable(texture(s.fr[int(len(s.fr) * .8)]))
    def step(s):
        if s.fr: s.set_paintable(texture(s.fr[min(s.n, len(s.fr) - 1)])); s.n = (s.n + 1) % (len(s.fr) + 14)

class Player(Gtk.Picture):
    """plays a sample video again and again (ffmpeg sends the pictures, at the right speed)"""
    def __init__(s): super().__init__(can_shrink=True, content_fit=Gtk.ContentFit.COVER, overflow=Gtk.Overflow.HIDDEN, css_classes=['screen']); s.p = None; s.wait = False
    def play(s, f, w, h, still):
        s.stop(); s.set_paintable(still)
        if not os.path.exists(f): return
        try: s.p = subprocess.Popen([paths.ffmpeg(), '-v', 'error', '-re', '-stream_loop', '-1', '-threads', '2', '-i', f, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=w * h * 3, **QUIET)
        except OSError: return
        threading.Thread(target=s.read, args=(s.p, w, h), daemon=True).start()
    def read(s, p, w, h):
        n = w * h * 3
        while len(b := p.stdout.read(n)) == n:
            if p is not s.p: break
            if not s.wait: s.wait = True; GLib.idle_add(s.show_frame, p, b, w, h)       # when the window is busy, skip a picture
        p.stdout.close(); p.wait()
    def show_frame(s, p, b, w, h):
        s.wait = False
        if p is s.p: s.set_paintable(Gdk.MemoryTexture.new(w, h, Gdk.MemoryFormat.R8G8B8, GLib.Bytes.new(b), w * 3))
    def stop(s):
        p, s.p = s.p, None
        if p: p.kill()

class Win(Adw.ApplicationWindow):
    def __init__(s, app):
        super().__init__(application=app, default_width=1240, default_height=900); s.add_css_class('scriptoon'); s.set_size_request(980, 640)
        s.gal = []; s.till = 0; s.p = s.snd = s.last = s.result = None; s.buf = Gtk.TextBuffer(); s.v = dict(lang='ar' if (locale.getlocale()[0] or '').lower().startswith('ar') else 'en', style='dark', size='wide', voice='af_heart', speed=1); s.nm_t = ''; s.ready = False
        try: s.v.update({k: x for k, x in json.load(open(CONF)).items() if k in s.v and x in dict(lang=T, style=STYLES, size=SIZES, voice=VOICES, speed=SPEEDS)[k]})
        except (OSError, ValueError): pass
        s.buf.connect('changed', lambda *_: s.count()); s.build(); GLib.timeout_add(100, s.tick); s.connect('close-request', s.closing)
    def t(s, k, *a): return T[s.v['lang']][k].format(*a)
    def save(s):
        try: os.makedirs(os.path.dirname(CONF), exist_ok=True); json.dump(s.v, open(CONF, 'w'))
        except OSError: pass
    # ------------------------------------------------------------ layout
    def build(s):
        ar = s.v['lang'] == 'ar'; Gtk.Widget.set_default_direction(Gtk.TextDirection.RTL if ar else Gtk.TextDirection.LTR); s.set_title(s.t('app')); s.ready = False
        s.toast = Adw.ToastOverlay(); tv = Adw.ToolbarView(); s.toast.set_child(tv); hb = Adw.HeaderBar(title_widget=box(False, 9, Gtk.Image(file=HERE + '/assets/logo.png', pixel_size=28), lab(s.t('app'), 'brand'), lab('\u200ev' + VERSION, 'ver', valign=Gtk.Align.CENTER))); tv.add_top_bar(hb)
        s.lg = Gtk.Box(css_classes=['lang'], valign=Gtk.Align.CENTER); first = None
        for n, l in (('ar', 'عربي'), ('en', 'English')): b = Gtk.ToggleButton(label=l, active=s.v['lang'] == n); first and b.set_group(first); first = first or b; b.connect('toggled', s.language, n); s.lg.append(b)
        hb.pack_start(s.lg)
        for ic, k, f in (('help-about-symbolic', 'help', s.help), ('folder-videos-symbolic', 'folder', s.folder)): b = Gtk.Button(icon_name=ic, tooltip_text=s.t(k)); b.update_property([Gtk.AccessibleProperty.LABEL], [s.t(k)]); b.connect('clicked', lambda _, f=f: f()); hb.pack_end(b)
        root = box(True, 14, margin_start=18, margin_end=18, margin_bottom=18, margin_top=4); tv.set_content(root); s.main = box(False, 14, vexpand=True); root.append(s.main); s.main.append(s.editor()); s.main.append(s.options()); root.append(s.footer()); s.set_content(s.toast); s.ready = True; s.count()
    def editor(s):
        s.wc = lab('', 'dim', hexpand=True); ed = Gtk.TextView(buffer=s.buf, wrap_mode=Gtk.WrapMode.WORD_CHAR, top_margin=6, bottom_margin=16, left_margin=22, right_margin=22, pixels_below_lines=5, pixels_inside_wrap=3); ed.set_direction(Gtk.TextDirection.LTR); s.ed = ed; dt = Gtk.DropTarget.new(Gdk.FileList, Gdk.DragAction.COPY); dt.set_propagation_phase(Gtk.PropagationPhase.CAPTURE); dt.connect('drop', lambda _, v, *a: s.load(v.get_files()[0].get_path()) if v.get_files() else False); ed.add_controller(dt); s.hint = lab(s.t('hint'), 'hint', valign=Gtk.Align.START, margin_top=6, margin_start=24, margin_end=24, can_target=False); o = Gtk.Overlay(child=Gtk.ScrolledWindow(child=ed, vexpand=True, hexpand=True)); o.add_overlay(s.hint)
        return box(True, 10, box(False, 8, box(True, 0, lab(s.t('script'), 'h'), s.wc, hexpand=True), button(s.t('slide'), s.gallery, 'gold', icon='list-add-symbolic'), button(s.t('example'), s.example, icon='document-edit-symbolic'), button(s.t('open'), s.open_file, icon='document-open-symbolic'), margin_start=22, margin_end=16, margin_top=16), o, css_classes=['panel'], hexpand=True, overflow=Gtk.Overflow.HIDDEN)
    def group(s, key, vals, make, cols):
        g = Gtk.Grid(column_spacing=10, row_spacing=10, column_homogeneous=True); first = None; bs = {}
        for i, v in enumerate(vals):
            b = Gtk.ToggleButton(css_classes=['opt'] if key == 'style' else ['opt', 'slim'], child=make(v)); first and b.set_group(first); first = first or b; b.set_active(s.v[key] == v); b.connect('clicked', s.pick, key, v); g.attach(b, i % cols, i // cols, 1, 1); bs[v] = b
        return g, bs
    def options(s):
        def style(v): lp = s.loops[v] = Loop(v); o = Gtk.Overlay(child=lp, halign=Gtk.Align.CENTER); o.add_overlay(Gtk.Image(icon_name='object-select-symbolic', css_classes=['tick'], halign=Gtk.Align.END, valign=Gtk.Align.END)); return box(True, 5, o, lab(s.t(v), x=.5))
        def size(v):
            def r(w, h): return Gtk.Box(css_classes=['shape'], width_request=w, height_request=h, valign=Gtk.Align.CENTER)
            return box(False, 9, *([r(40, 23)] if v == 'wide' else [r(21, 36)] if v == 'tall' else [r(30, 18), r(17, 29)]), box(True, 0, lab(s.t(v)), lab(s.t(v + '_s'), 'dim', ellipsize=3)), halign=Gtk.Align.CENTER, height_request=42)
        def voice(v): s.vi[v] = Gtk.Image(icon_name='media-playback-start-symbolic', css_classes=['ava'], valign=Gtk.Align.CENTER); s.vi[v].set_direction(Gtk.TextDirection.LTR); return box(False, 9, s.vi[v], box(True, 0, lab(v[3:].title()), lab(s.t('us' if v[0] == 'a' else 'uk'), 'dim')))
        s.loops = {}; s.vi = {}; b = box(True, 7, margin_top=12, margin_bottom=14, margin_start=18, margin_end=18)
        s.sg, s.sb = s.group('style', STYLES, style, 5 if s.v['size'] == 'tall' else 3)
        for k, w, h in (('style', s.sg, None), ('size', s.group('size', SIZES, size, 3)[0], None), ('voice', s.group('voice', VOICES, voice, 3)[0], 'tap'), ('speed', s.group('speed', SPEEDS, lambda v: lab(f'\u200e{v:g}x', 'num', x=.5, margin_top=5, margin_bottom=5), 6)[0], 'tap')):
            r = box(False, 8, lab(s.t(k), 'h')); h and r.append(lab(s.t(h), 'dim')); k != 'style' and r.set_margin_top(5); b.append(r); b.append(w)
        s.shapes(); sw = Gtk.ScrolledWindow(child=b, hscrollbar_policy=Gtk.PolicyType.NEVER, width_request=490, css_classes=['panel'], overflow=Gtk.Overflow.HIDDEN); return sw
    def shapes(s):
        tall = s.v['size'] == 'tall'
        for i, v in enumerate(STYLES): s.sg.remove(s.sb[v]); n = 5 if tall else 3; s.sg.attach(s.sb[v], i % n, i // n, 1, 1); s.loops[v].shape(tall)
    def footer(s):
        s.st = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE, transition_duration=180, css_classes=['foot'], vhomogeneous=True)
        s.nm = Gtk.Entry(placeholder_text=s.t('name'), text=s.nm_t, width_request=230, valign=Gtk.Align.CENTER); s.nm.update_property([Gtk.AccessibleProperty.LABEL], [s.t('name')]); s.nm.connect('changed', lambda e: setattr(s, 'nm_t', e.get_text())); s.len = lab('0:00', 'big'); s.warn = lab('', 'dim', wrap=True, hexpand=True, max_width_chars=34, margin_start=10)
        s.bp = button(s.t('preview'), s.preview, icon='view-grid-symbolic'); s.bm = button(s.t('make'), s.start, 'main', icon='camera-video-symbolic')
        for b in (s.bp, s.bm): b.set_valign(Gtk.Align.CENTER)
        s.st.add_named(box(False, 14, s.nm, box(True, 0, s.len, lab(s.t('length'), 'dim'), valign=Gtk.Align.CENTER, margin_start=8), s.warn, s.bp, s.bm), 'idle')
        s.pct = lab('0%', 'big', width_chars=5); s.msg = lab('', hexpand=True); s.eta = lab('', 'dim'); s.bar = Gtk.ProgressBar(); c = button(s.t('cancel'), s.cancel); c.set_valign(Gtk.Align.CENTER); s.st.add_named(box(False, 18, s.pct, box(True, 8, box(False, 8, s.msg, s.eta), s.bar, hexpand=True, valign=Gtk.Align.CENTER), c), 'busy')
        s.dn = lab('', 'dim', ellipsize=3); d = box(False, 10, Gtk.Image(icon_name='object-select-symbolic', css_classes=['ava'], valign=Gtk.Align.CENTER), box(True, 0, lab(s.t('ready'), 'h'), s.dn, hexpand=True, valign=Gtk.Align.CENTER), button(s.t('new'), lambda: s.st.set_visible_child_name('idle')), button(s.t('show'), s.folder, icon='folder-symbolic'), button(s.t('play'), lambda: s.launch_file(s.last), 'main', icon='media-playback-start-symbolic')); s.st.add_named(d, 'done'); return s.st
    # ------------------------------------------------------------ choices
    def language(s, b, n):
        if s.ready and b.get_active() and n != s.v['lang']: s.v['lang'] = n; s.save(); GLib.idle_add(s.build)
    def pick(s, b, key, v):
        s.v[key] = v; s.save()
        if key == 'size': s.shapes()
        if key == 'style': s.loops[v].n = 0; s.look()
        if key in ('voice', 'speed'): s.listen()
        s.count()
    def look(s):
        """a small window that shows the chosen style from the inside"""
        tall = s.v['size'] == 'tall'; W, H = (270, 480) if tall else (640, 360); pl = Player(); pl.set_size_request(W, H); pl.set_halign(Gtk.Align.CENTER); nm = lab('', 'big', x=.5); nm.set_hexpand(True)
        def show(k=0):
            v = s.v['style'] = STYLES[(STYLES.index(s.v['style']) + k) % len(STYLES)]; s.sb[v].set_active(True); s.save(); nm.set_label(s.t(v)); fr = s.loops[v].fr
            pl.play(f"{HERE}/assets/samples/{v}-{'tall' if tall else 'wide'}.mp4", *((406, 720) if tall else (960, 540)), texture(fr[-1]) if fr else None)
        def arrow(ic, k, t): b = Gtk.Button(icon_name=ic, css_classes=['round'], tooltip_text=s.t(t), valign=Gtk.Align.CENTER); b.update_property([Gtk.AccessibleProperty.LABEL], [s.t(t)]); b.connect('clicked', lambda *_: show(k)); return b
        use = button(s.t('use'), lambda: d.close(), 'main'); use.set_halign(Gtk.Align.CENTER)
        d = s.dialog(s.t('look'), box(True, 14, pl, box(False, 10, arrow('go-previous-symbolic', -1, 'prev'), nm, arrow('go-next-symbolic', 1, 'next')), use, margin_start=24, margin_end=24, margin_bottom=22, margin_top=4), W + 48 if not tall else 380, -1)
        d.connect('closed', lambda *_: pl.stop()); s.connect('close-request', lambda *_: pl.stop()); d.set_focus(use); show()
    def listen(s):
        s.hush(); f = f"{HERE}/assets/voices/{s.v['voice']}-{s.v['speed']:g}.wav"; c = next(filter(None, map(shutil.which, ('pw-play', 'paplay', 'aplay'))), None)
        if not os.path.exists(f): return
        if WIN: import winsound; winsound.PlaySound(f, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT); s.till = time.time() + os.path.getsize(f) / 48000
        elif c: s.snd = subprocess.Popen([c, f], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    def hush(s):
        if s.snd and s.snd.poll() is None: s.snd.terminate()
        if WIN and time.time() < s.till: import winsound; winsound.PlaySound(None, 0)
        s.till = 0
    def tick(s):
        if s.get_visible() and s.is_active() and s.main.get_sensitive() and s.get_settings().get_property('gtk-enable-animations'): [l.step() for l in [*s.loops.values(), *s.gal]]
        on = s.snd is not None and s.snd.poll() is None or time.time() < s.till
        for v, i in s.vi.items():
            n = 'audio-volume-high-symbolic' if on and v == s.v['voice'] else 'media-playback-start-symbolic'
            if i.get_icon_name() != n: i.set_from_icon_name(n)
        return True
    def text(s): return s.buf.get_text(*s.buf.get_bounds(), False)
    def count(s):
        if not s.ready: return
        t = s.text(); w = len(t.split()); d = w * (.31 / s.v['speed'] + (.06 if s.v['size'] == 'tall' else .069)); s.hint.set_visible(not t); s.wc.set_label(s.t('words', f'{w:,}')); s.len.set_label('\u200e' + fmt(d)); s.warn.set_label(s.t('long') if s.v['size'] != 'wide' and d > 180 else ''); s.bm.set_sensitive(w > 0); s.bp.set_sensitive(w > 0)
    def err(s, m): s.toast.add_toast(Adw.Toast(title=GLib.markup_escape_text(m), timeout=8))
    def example(s): s.buf.set_text(open(HERE + ('/examples/reel.txt' if s.v['size'] == 'tall' else '/examples/example.txt'), encoding='utf-8').read())
    def gallery(s):
        g = Gtk.Grid(column_spacing=12, row_spacing=12, column_homogeneous=True); s.gal = []
        for i, (k, n) in enumerate(SLIDES.items()):
            l = Loop('').slide(k); s.gal.append(l); b = Gtk.Button(css_classes=['opt'], child=box(True, 6, l, lab(n[s.v['lang'] == 'en'], x=.5))); b.connect('clicked', lambda _, k=k: (s.insert(k), d.close())); g.attach(b, i % 3, i // 3, 1, 1)
        d = s.dialog(s.t('slide'), Gtk.ScrolledWindow(child=box(True, 14, lab(s.t('slide_h'), 'dim', wrap=True), g, margin_start=20, margin_end=20, margin_bottom=20, margin_top=4), hscrollbar_policy=Gtk.PolicyType.NEVER), 860, 720); d.connect('closed', lambda *_: s.gal.clear())
    def insert(s, k):
        """on its own lines after the cursor's line, never inside another slide"""
        L = s.text().split('\n'); n = min(s.buf.get_iter_at_mark(s.buf.get_insert()).get_line(), len(L) - 1)
        if sum(x.strip().startswith('```') for x in L[:n + 1]) % 2: n = next((i for i in range(n + 1, len(L)) if L[i].strip().startswith('```')), len(L) - 1)
        i = s.buf.get_end_iter() if n >= len(L) - 1 else s.buf.get_iter_at_line(n + 1)[1]; body = open(f'{HERE}/examples/slides/{k}.txt', encoding='utf-8').read().strip('\n')
        s.buf.begin_user_action(); s.buf.insert(i, ('\n\n' if n >= len(L) - 1 and L[n].strip() else '\n') + body + '\n\n'); s.buf.end_user_action(); s.buf.place_cursor(i); s.ed.scroll_to_mark(s.buf.get_insert(), .1, False, 0, 0); s.ed.grab_focus()
    def load(s, f):
        try:
            if os.path.getsize(f) > 5e6: raise OSError
            s.buf.set_text(open(f, encoding='utf-8', errors='replace').read().replace('\0', '')); s.nm.set_text(os.path.splitext(os.path.basename(f))[0]); return True
        except (OSError, TypeError): s.err(s.t('noread')); return False
    def open_file(s):
        def cb(d, r):
            try: f = d.open_finish(r)
            except GLib.Error: return
            s.load(f.get_path())
        fl = Gtk.FileFilter(); fl.set_name('Text'); [fl.add_pattern(x) for x in ('*.txt', '*.md')]; Gtk.FileDialog(default_filter=fl).open(s, None, cb)
    def launch_file(s, f): os.startfile(f) if WIN else Gtk.FileLauncher.new(Gio.File.new_for_path(f)).launch(s, None, None)
    def folder(s): os.makedirs(OUT, exist_ok=True); s.launch_file(OUT)
    def dialog(s, title, child, w, h): d = Adw.Dialog(title=title, content_width=w, content_height=h); tv = Adw.ToolbarView(); tv.add_top_bar(Adw.HeaderBar()); tv.set_content(child); d.set_child(tv); d.present(s); return d
    def help(s):
        b = box(True, 14, lab(HELP0[s.v['lang']], wrap=True), margin_start=24, margin_end=24, margin_bottom=24, margin_top=6)
        for c, m in HELP[s.v['lang']]: l = lab(c, 'code', selectable=True, wrap=True); re.search('[\u0600-\u06ff]', c) or l.set_direction(Gtk.TextDirection.LTR); b.append(box(True, 4, lab(m, wrap=True), l))
        s.dialog(s.t('help'), Gtk.ScrolledWindow(child=b), 600, 640)
    # ------------------------------------------------------------ work
    def args(s, tmp):
        n = s.nm_t.strip() or next((re.sub(r'^[#\s*\-]+', '', l).strip()[:50] for l in s.text().split('\n') if l.strip()), 'video'); f = tmp + '/script.txt'
        with open(f, 'w', encoding='utf-8') as h: h.write(s.text())
        return paths.tool('make') + [f, '--name=' + n, '--style', s.v['style'], '--size', s.v['size'], '--voice', s.v['voice'], '--speed', str(s.v['speed']), '--out', OUT]
    def run(s, m, preview=False):
        if s.p: return
        if not s.text().strip(): return s.err(s.t('empty'))
        s.hush(); tmp = tempfile.mkdtemp(prefix='scriptoon-'); a = s.args(tmp) + (['--preview', tmp + '/preview.png'] if preview else []); s.busy(True); s.msg.set_label(s.t(m)); s.eta.set_label(''); s.pct.set_label(''); s.bar.set_fraction(0); s.t0 = time.time(); s.p0 = s.result = None
        if NOSLEEP and subprocess.run([*NOSLEEP, 'true'], capture_output=True).returncode == 0: a = NOSLEEP + a         # not every system allows it
        s.p = subprocess.Popen(a, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding='utf-8', errors='replace', start_new_session=not WIN, **QUIET); threading.Thread(target=s.read, args=(s.p, tmp), daemon=True).start()
    def busy(s, on): s.main.set_sensitive(not on); s.lg.set_sensitive(not on); s.st.set_visible_child_name('busy' if on else 'idle')
    def start(s): s.run('prep')
    def preview(s): s.run('draw', True)
    def read(s, p, tmp):
        for l in p.stdout: GLib.idle_add(s.line, p, l.rstrip('\n'))
        p.wait(); GLib.idle_add(s.end, p, tmp)
    def line(s, p, l):
        if p is not s.p: return
        k, _, v = l.partition(' ')
        if k == 'PROGRESS':
            f, m = v.split(' ', 1); f = float(f); w = m.split()[0]; s.bar.set_fraction(f); s.pct.set_label(f'\u200e{int(f * 100)}%'); s.msg.set_label(s.t(dict(voice='v', drawing='d', joining='j').get(w, 'prep'))); e = time.time() - s.t0
            if s.p0 is None: s.p0 = (e, f)
            if f - s.p0[1] > .04: left = (e - s.p0[0]) / (f - s.p0[1]) * (1 - f); s.eta.set_label(s.t('left', round(left / 60)) if left >= 60 else s.t('left1'))
        elif k == 'DONE': s.last = v; s.result = 'ok'
        elif k == 'PREVIEW': s.result = 'pv'; s.dialog(s.t('pv'), Gtk.Picture.new_for_paintable(Gdk.Texture.new_from_filename(v)), 1060, 720)
        elif k == 'ERROR': s.result = s.t('empty') if v == 'EMPTY' else s.t('arabic') if v == 'ARABIC' else s.t('nospace', v.split()[-1]) if v.startswith('NOSPACE') else s.t('bad', v[-200:])
    def end(s, p, tmp):
        shutil.rmtree(tmp, ignore_errors=True)
        if p is not s.p: return
        s.p = None; s.busy(False)
        if s.result == 'ok':
            s.dn.set_label(os.path.basename(s.last)); s.st.set_visible_child_name('done'); n = Gio.Notification.new(s.t('ready')); n.set_body(os.path.basename(s.last)); WIN or s.get_application().send_notification('done', n)
        elif s.result != 'pv': s.err(s.result or s.t('died'))
    def kill(s):
        if s.p:
            p, s.p = s.p, None; paths.kill(p)
    def cancel(s): s.kill(); s.busy(False); s.err(s.t('stopped'))
    def closing(s, *_):
        s.hush()
        if not s.p: return False
        d = Adw.AlertDialog(heading=s.t('closing'), body=s.t('closing_b')); d.add_response('no', s.t('stay')); d.add_response('yes', s.t('quit')); d.set_response_appearance('yes', Adw.ResponseAppearance.DESTRUCTIVE)
        def r(_, x):
            if x == 'yes': s.kill(); s.destroy()
        d.connect('response', r); d.present(s); return True

class App(Adw.Application):
    def __init__(s, id='io.github.engdanielatef_dev.Scriptoon'): super().__init__(application_id=id, flags=Gio.ApplicationFlags.NON_UNIQUE if WIN else Gio.ApplicationFlags.DEFAULT_FLAGS)
    def do_activate(s):
        w = s.get_active_window()
        if not w:
            Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK); c = Gtk.CssProvider(); c.load_from_string(CSS); Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), c, 900); w = Win(s)
        w.present()
def screenshot(a, f, make=''):
    """scriptoon --screenshot out.png [gallery|style|video]: used to test the installed program"""
    P = []
    def shot():
        w = a.get_active_window() or a.get_windows()[0]; P or P.append(Gtk.WidgetPaintable.new(w)); n = Gtk.Snapshot(); P[0].snapshot(n, w.get_width(), w.get_height()); t = n.to_node()
        if not t: w.queue_draw(); GLib.timeout_add(300, shot); return         # still being drawn: try again
        w.get_renderer().render_texture(t, None).save_to_png(f); a.quit()
    def go():
        w = a.get_active_window(); w.example()
        if make == 'gallery': w.gallery()
        if make == 'style': w.look()
        if make == 'video':
            w.buf.set_text('How it works\n\nThe server sends the page.'); w.nm.set_text('selftest'); w.start(); GLib.timeout_add(500, lambda: not (w.p is None and (shot() or True))); return
        GLib.timeout_add(2500, shot)
    a.connect('activate', lambda *_: GLib.timeout_add(1500, go)); GLib.timeout_add_seconds(280, a.quit)
if __name__ == '__main__':
    a = App()
    if '--screenshot' in sys.argv: a.set_flags(Gio.ApplicationFlags.NON_UNIQUE); screenshot(a, *sys.argv[sys.argv.index('--screenshot') + 1:][:2])
    a.run(sys.argv[:1])
