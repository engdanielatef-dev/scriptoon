"""Offline voice (Kokoro). Makes one clip per sentence; clips already made are kept."""
import sys, json, os, hashlib, numpy as np, onnxruntime as rt
from kokoro_onnx import Kokoro
import heat
from paths import MODELS
J = sys.argv[1]; cfg = json.load(open(J + '/job.json', encoding='utf-8')); C = cfg.get('clips', J + '/clips') + '/'; os.makedirs(C, exist_ok=True)
so = rt.SessionOptions(); so.intra_op_num_threads = 2; so.add_session_config_entry('session.intra_op.allow_spinning', '0')
k = Kokoro.from_session(rt.InferenceSession(MODELS + '/kokoro.onnx', so, providers=['CPUExecutionProvider']), MODELS + '/voices.bin')
for s in json.load(open(J + '/sent.json'))['sent']:
    f = C + hashlib.md5(s.encode()).hexdigest() + '.pcm'
    if not os.path.exists(f):
        try: a, sr = k.create(s, voice=cfg['voice'], speed=cfg['speed'], lang='en-gb' if cfg['voice'][0] == 'b' else 'en-us'); a = np.asarray(a).ravel()
        except Exception as e: print('SKIP', s[:80], e, file=sys.stderr); a = np.zeros(12000)
        z = np.where(abs(a) > .01)[0]
        if len(z): a = a[max(0, z[0] - 600):z[-1] + 2400]
        (np.clip(a, -1, 1) * 32000).astype('<i2').tofile(f + '.tmp'); os.replace(f + '.tmp', f); heat.cool()
    print('V', flush=True)
