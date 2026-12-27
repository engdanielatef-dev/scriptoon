"""Wait a moment (3 seconds at most) when the processor is too hot."""
import glob, time
S = []
for d in glob.glob('/sys/class/hwmon/hwmon*'):
    try:
        if open(d + '/name').read().strip() in ('k10temp', 'coretemp', 'zenpower'): S += glob.glob(d + '/temp1_input')
    except OSError: pass
def temp():
    try: return max(int(open(f).read()) / 1000 for f in S)
    except (OSError, ValueError): return 0
def cool(limit=91, target=86):
    if temp() < limit: return
    for _ in range(8):
        time.sleep(.4)
        if temp() < target: return
