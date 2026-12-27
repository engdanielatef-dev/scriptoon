"""Where things are, on Linux and Windows, from source or from the installed program."""
import html, os, subprocess, sys
NAME = 'Scriptoon'; VERSION = '0.1'
WIN = sys.platform == 'win32'; FROZEN = getattr(sys, 'frozen', False)
HERE = sys._MEIPASS if FROZEN else os.path.dirname(os.path.abspath(__file__))
HOME = os.path.expanduser('~')
DATA = os.path.join(os.environ.get('LOCALAPPDATA') or HOME, 'Scriptoon') if WIN else os.path.join(os.environ.get('XDG_DATA_HOME') or HOME + '/.local/share', 'scriptoon')
JOBS = DATA + '/jobs'; CONF = DATA + '/settings.json' if WIN else os.path.join(os.environ.get('XDG_CONFIG_HOME') or HOME + '/.config', 'scriptoon.json')
OUT = os.path.join(HOME, 'Videos', 'Scriptoon')
MODELS = os.environ.setdefault('SCRIPTOON_MODELS', HERE + '/models')      # the voice program is in its own folder: it gets the place from here

def fonts():
    """use the fonts that come with the program (before anything draws text)"""
    os.makedirs(DATA, exist_ok=True); f = DATA + '/fonts.conf'; q = lambda p: html.escape(p.replace('\\', '/'))
    t = f'<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig>{"<dir>WINDOWSFONTDIR</dir>" if WIN else "<include ignore_missing=" + chr(34) + "yes" + chr(34) + ">/etc/fonts/fonts.conf</include>"}<dir>{q(HERE)}/fonts</dir><cachedir>{q(DATA)}/font-cache</cachedir></fontconfig>'
    try: old = open(f, encoding='utf-8').read()
    except OSError: old = ''
    if old != t:
        n = f'{f}.{os.getpid()}'                    # several parts may start at the same moment
        with open(n, 'w', encoding='utf-8') as h: h.write(t)
        try: os.replace(n, f)
        except OSError: os.remove(n)                # Windows: another part is reading the same new file
    os.environ['FONTCONFIG_FILE'] = f
    if WIN: os.environ['PANGOCAIRO_BACKEND'] = 'fc'

def tool(name):
    """command that runs one of make / render / voice"""
    x = '.exe' if WIN else ''
    if name == 'voice':
        for p in (HERE + '/voice/vm-voice' + x, os.path.dirname(sys.executable) + '/voice/vm-voice' + x):
            if os.path.exists(p): return [p]
        return [next((p for p in (HERE + '/env/bin/python', HERE + '/env/Scripts/python.exe') if os.path.exists(p)), sys.executable), HERE + '/voice.py']
    return [os.path.join(os.path.dirname(sys.executable), 'vm-tool' + x), name] if FROZEN else [sys.executable, f'{HERE}/{name}.py']

def ffmpeg():
    p = HERE + '/bin/ffmpeg.exe'; return p if os.path.exists(p) else 'ffmpeg'

# no black console windows on Windows, and lower priority so the computer stays usable
LOW = dict(creationflags=0x08000000 | 0x00004000) if WIN else {}
QUIET = dict(creationflags=0x08000000) if WIN else {}
def kill(p):
    """stop a program and everything it started"""
    import signal
    if WIN: subprocess.run(['taskkill', '/T', '/F', '/PID', str(p.pid)], capture_output=True, **QUIET)
    else:
        try: os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError: pass
