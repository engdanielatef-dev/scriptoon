"""Download the voice model (and ffmpeg on Windows) and check that the files are the expected ones."""
import hashlib, io, os, sys, urllib.request, zipfile
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
K = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
F = 'https://github.com/GyanD/codexffmpeg/releases/download/9.1/ffmpeg-9.1-essentials_build.zip'
def get(url, sha):
    print('downloading', url, flush=True); b = urllib.request.urlopen(url, timeout=120).read()
    if hashlib.sha256(b).hexdigest() != sha: sys.exit('wrong checksum: ' + url)
    return b
def save(p, b):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'wb') as f: f.write(b)
if not os.path.exists('models/kokoro.onnx'): save('models/kokoro.onnx', get(K + 'kokoro-v1.0.onnx', '7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5'))
if not os.path.exists('models/voices.bin'): save('models/voices.bin', get(K + 'voices-v1.0.bin', 'bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d'))
if '--ffmpeg' in sys.argv:
    z = zipfile.ZipFile(io.BytesIO(get(F, 'b9bbbb3acece000cbeec994f856649354e52c773807841e78908374b24d658fd')))
    for n in z.namelist():
        if n.endswith('/bin/ffmpeg.exe'): save('bin/ffmpeg.exe', z.read(n))
        if n.endswith('/LICENSE'): save('bin/ffmpeg-LICENSE.txt', z.read(n))
