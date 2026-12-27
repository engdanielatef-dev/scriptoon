# Windows: Scriptoon.exe (the window) and vm-tool.exe (makes the video) share one folder
import os
R = os.path.dirname(SPECPATH); q = lambda p: os.path.join(R, p)
data = [(q(d), d) for d in ('assets', 'examples', 'fonts', 'models', 'licenses', 'bin')] + [(q('LICENSE'), '.'), (q('NOTICE.md'), '.')]
hid = ['make', 'render', 'director', 'slides', 'looks', 'icons', 'heat', 'paths', 'cairo', 'gi._gi_cairo', 'gi.repository.Pango', 'gi.repository.PangoCairo', 'wave', 'array']
cfg = {'gi': {'module-versions': {'Gtk': '4.0', 'Gdk': '4.0', 'Adw': '1'}, 'icons': ['Adwaita', 'hicolor'], 'themes': ['Adwaita'], 'languages': ['en', 'ar']}}
a = Analysis([q('app.py')], pathex=[R], datas=data, hiddenimports=hid, hooksconfig=cfg)
b = Analysis([q('vm_tool.py')], pathex=[R], hiddenimports=hid, hooksconfig=cfg)
ico = q('packaging/icon.ico')
e1 = EXE(PYZ(a.pure), a.scripts, exclude_binaries=True, name='Scriptoon', console=False, icon=ico, upx=False)
e2 = EXE(PYZ(b.pure), b.scripts, exclude_binaries=True, name='vm-tool', console=True, icon=ico, upx=False)
COLLECT(e1, a.binaries, a.datas, e2, b.binaries, b.datas, name='Scriptoon', upx=False)
