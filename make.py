#!/usr/bin/env python3
"""Script in, video out.
   ./make.py script.txt [--style dark|white|motion|animation|neon|math|space|glass|magazine|dev] [--size wide|tall|both] [--voice af_heart] [--speed 0.9] [--name x] [--out folder] [--preview file.png]"""
import argparse, hashlib, json, os, re, shutil, signal, subprocess, sys, threading, time
import paths
from paths import HERE, JOBS, LOW, QUIET, WIN
FF = paths.ffmpeg()
STYLES = ['dark', 'white', 'motion', 'animation', 'neon', 'math', 'space', 'glass', 'magazine', 'dev']; VOICES = ['af_heart', 'am_michael', 'bf_emma', 'bm_george', 'af_bella', 'am_fenrir']
def say(p, m): print(f'PROGRESS {p:.4f} {m}', flush=True)
def fail(m): print('ERROR ' + m, flush=True); sys.exit(1)
def cores():
    """half of the physical cores, so the laptop stays cool"""
    g = {}
    for c in sorted(os.sched_getaffinity(0)):
        try: k = open(f'/sys/devices/system/cpu/cpu{c}/topology/thread_siblings_list').read()
        except OSError: k = str(c)
        g.setdefault(k, []).append(c)
    v = list(g.values()); return {c for s in v[:max(2, len(v) // 2)] for c in s}
def gpu():
    """can the graphics card encode? (less heat)"""
    try: return subprocess.run([FF, *'-v error -f lavfi -i color=s=1920x1080:r=30:d=0.2 -c:v h264_nvenc -f null -'.split()], capture_output=True, timeout=20, **QUIET).returncode == 0
    except Exception: return False
def run(a, line=None, log=None):
    p = subprocess.Popen(a, stdout=subprocess.PIPE, stderr=open(log, 'a', encoding='utf-8') if log else None, text=True, encoding='utf-8', errors='replace', **LOW)
    for l in p.stdout: line and line(l)
    return p.wait()
GPU = False
def job(text, size, style, voice, speed):
    speed = speed or (1.05 if size == 'tall' else .9); h = hashlib.md5(json.dumps([text, size, style, voice, speed, paths.VERSION, *(os.path.getmtime(f'{HERE}/{n}.py') for n in ('render', 'director', 'slides', 'looks') if os.path.exists(f'{HERE}/{n}.py'))]).encode()).hexdigest()[:12]
    J = f'{JOBS}/{h}'; os.makedirs(J, exist_ok=True); open(J + '/script.txt', 'w', encoding='utf-8').write(text)
    # the voice does not depend on the style: share its clips between jobs
    V = f"{JOBS}/voice-{hashlib.md5(f'{voice}{speed}{text}'.encode()).hexdigest()[:12]}"; os.makedirs(V, exist_ok=True); os.utime(V)
    json.dump(dict(format='portrait' if size == 'tall' else 'landscape', style=style, voice=voice, speed=speed, long=len(text.split()) > 1500, gpu=GPU, clips=V), open(J + '/job.json', 'w', encoding='utf-8'))
    return J, V
def make(text, size, style, voice, speed, out, p0, p1):
    J, V = job(text, size, style, voice, speed); log = J + '/log.txt'; open(log, 'w').close(); P = lambda x, m: say(p0 + (p1 - p0) * x, m); R = paths.tool('render') + [J]
    def bad(m): fail(m + ' - ' + ' '.join(open(log, encoding='utf-8', errors='replace').read().split()[-40:]))
    r = run(R + ['sent'], log=log)
    if r == 3: fail('EMPTY')
    if r: bad('could not read the script')
    q = json.load(open(J + '/sent.json')); N = len(q['sent']); need = q['est'] / 60 * 14e6 + 3e8
    if shutil.disk_usage(JOBS).free < need or shutil.disk_usage(os.path.dirname(out)).free < q['est'] / 60 * 8e6 + 5e7: fail('NOSPACE %.1f' % (need / 1e9))
    n = [0]; t0 = time.time()
    def v(l):
        if l[0] == 'V': n[0] += 1; P(.02 + .38 * n[0] / N, f'voice {n[0]}/{N}')
    if run(paths.tool('voice') + [J], v, log): bad('voice failed')
    if run(R + ['wav'], log=log): bad('sound failed')
    d = json.load(open(J + '/dur.json'))['dur']; F = int(d * 30); K = max(3, round(d / 40)); f = [0]; lk = threading.Lock(); todo = list(range(K)); err = []
    for k in list(todo):
        if os.path.exists(f'{J}/q{k:03d}.mp4'): todo.remove(k); f[0] += F // K
    def l(x):
        if x[:1] == 'F':
            with lk: f[0] += int(x.split()[1]); P(.40 + .56 * min(1, f[0] / F), f'drawing {min(100, 100 * f[0] // F)}%')
    def work():
        while todo and not err:
            with lk:
                if not todo: return
                k = todo.pop(0)
            if run(([] if WIN else ['nice', '-n', '10']) + R + ['part', str(k), str(K)], l, log): err.append(k)
    T = [threading.Thread(target=work) for _ in range(2)]; [t.start() for t in T]; [t.join() for t in T]
    if err: bad('drawing failed')
    open(J + '/list.txt', 'w').write(''.join(f"file 'q{k:03d}.mp4'\n" for k in range(K))); P(.97, 'joining'); tmp = out + '.part.mp4'
    # measured loudness, then one gain and a limiter: about -14 LUFS, as YouTube and Instagram expect
    m = subprocess.run([FF, '-hide_banner', '-nostats', '-i', J + '/v.wav', '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace', **QUIET).stderr; m = re.findall(r'I:\s+(-?[\d.]+) LUFS', m); g = min(20, max(-10, -14 - float(m[-1]))) if m else 6
    if run([FF, '-v', 'error', '-y', '-f', 'concat', '-i', J + '/list.txt', '-i', J + '/v.wav', '-i', J + '/ch.txt', '-map', '0:v', '-map', '1:a', '-map_metadata', '2', '-c:v', 'copy', '-af', f'volume={g:.1f}dB,alimiter=limit=0.8:level=0:attack=3:release=60,aresample=48000', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-shortest', tmp], log=log): bad('joining failed')
    r = re.search(r'Duration: (\d+):(\d+):([\d.]+)', subprocess.run([FF, '-hide_banner', '-i', tmp], capture_output=True, text=True, encoding='utf-8', errors='replace', **QUIET).stderr); r = int(r[1]) * 3600 + int(r[2]) * 60 + float(r[3]) if r else 0
    if abs(r - d) > 2: bad(f'length is {r:.0f}s, expected {d:.0f}s')
    os.replace(tmp, out); shutil.rmtree(J); print(f'took {time.time() - t0:.0f}s for {d:.0f}s of video', file=sys.stderr); return V
def main():
    a = argparse.ArgumentParser(); a.add_argument('script'); a.add_argument('--style', choices=STYLES, default='dark'); a.add_argument('--size', choices=['wide', 'tall', 'both'], default='wide'); a.add_argument('--voice', choices=VOICES, default='af_heart'); a.add_argument('--speed', type=float); a.add_argument('--name'); a.add_argument('--out', default=paths.OUT); a.add_argument('--preview'); a = a.parse_args()
    global GPU
    os.makedirs(JOBS, exist_ok=True)
    text = open(a.script, encoding='utf-8', errors='replace').read(); lat = len(re.findall('[A-Za-z]', text)); ar = len(re.findall('[\u0600-\u06ff]', text))
    if lat < 10 and ar < 10: fail('EMPTY')
    if ar > lat: fail('ARABIC')
    sizes = ['wide', 'tall'] if a.size == 'both' else [a.size]
    if a.preview:
        J, V = job(text, sizes[0], a.style, a.voice, a.speed); r = run(paths.tool('render') + [J, 'still', a.preview], log=J + '/log.txt'); e = open(J + '/log.txt', encoding='utf-8', errors='replace').read(); shutil.rmtree(J)
        if r == 3: fail('EMPTY')
        if r: fail('preview failed ' + ' '.join(e.split()[-30:]))
        return print('PREVIEW ' + a.preview, flush=True)
    GPU = gpu(); WIN or os.sched_setaffinity(0, cores()); os.makedirs(a.out, exist_ok=True); name = re.sub(r'[\\/:*?"<>|\x00-\x1f]+', ' ', a.name or os.path.splitext(os.path.basename(a.script))[0]).strip(' .')[:80] or 'video'; done = []; vs = set()
    for i, s in enumerate(sizes):
        b = f'{a.out}/{name} - {a.style}{" - reel" if s == "tall" else ""}'; o = b + '.mp4'; n = 2
        while os.path.exists(o): o = f'{b} ({n}).mp4'; n += 1
        vs.add(make(text, s, a.style, a.voice, a.speed, o, i / len(sizes), (i + 1) / len(sizes))); print('DONE ' + o, flush=True)
    # clips of the last few scripts stay, so another style of the same script is quick
    old = sorted((d for d in os.scandir(JOBS) if d.is_dir(follow_symlinks=False)), key=lambda d: -d.stat().st_mtime)
    for d in old[6:]: d.path not in vs and shutil.rmtree(d.path, ignore_errors=True)
if __name__ == '__main__':
    for o in (sys.stdout, sys.stderr): o.reconfigure(encoding='utf-8', errors='replace')
    WIN or signal.signal(signal.SIGTERM, lambda *_: os.killpg(0, signal.SIGKILL) if os.getpgrp() == os.getpid() else sys.exit(1)); main()
