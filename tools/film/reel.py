"""The film, ready for the game (.sfd: MPEG-1 without sound, and a bank with the sound) and to watch anywhere (.mp4).

    python reel.py <finished frames> <score.wav> <name> <folder of the mod> <film.mp4>
"""
import glob, os, struct, subprocess, sys, tempfile, wave
FR, WAV, NAME, MOD, MP4 = sys.argv[1:6]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'the_chthon')); sys.path.insert(0, os.environ.get('TOOLS', '.'))
import numpy as np
import chthon_sounds as K
F = sorted(glob.glob(f'{FR}/*.png'))
with tempfile.NamedTemporaryFile('w', suffix='.txt', delete=False) as t: t.write(''.join(f"file '{os.path.abspath(p)}'\nduration {1 / 24:.8f}\n" for p in F))
run = lambda *a: subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)
src = ['-r', '24', '-f', 'concat', '-safe', '0', '-i', t.name]
os.makedirs(f'{MOD}/movies', exist_ok=True)
run(*src, '-r', '24', '-an', '-c:v', 'mpeg1video', '-pix_fmt', 'yuv420p', '-b:v', '6000k', '-maxrate', '9000k', '-bufsize', '4000k', '-g', '12', '-bf', '2', '-f', 'mpeg', f'{MOD}/movies/{NAME}.sfd')
run(*src, '-i', WAV, '-r', '24', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-b:v', '9M', '-maxrate', '14M', '-bufsize', '18M', '-preset', 'slow', '-c:a', 'aac', '-b:a', '224k', '-movflags', '+faststart', '-shortest', MP4)
w = wave.open(WAV); x = np.frombuffer(w.readframes(w.getnframes()), '<i2')
assert w.getframerate() == K.SR and w.getnchannels() == 2
# the bank, with one cue
K.CUES = {NAME: (None, 1, K.SELECT, 0, 1, 0, 0, 0)}
K.write_xsb(f'{MOD}/sounds/ChthonFilm.xsb', 'ChthonFilm', [(NAME, [0])])
raw = x.tobytes(); fmt = 0 | 2 << 2 | K.SR << 5 | 4 << 23 | 1 << 31
bank = struct.pack('<II64s4I', 0x80000, 1, b'ChthonFilm', 24, 64, 4, 0) + struct.pack('<Q', 0)
meta = struct.pack('<6I', len(x) // 2 << 4, fmt, 0, len(raw), 0, 0)
m = 52 + len(bank); d = m + len(meta)
open(f'{MOD}/sounds/ChthonFilm.xwb', 'wb').write(struct.pack('<4sII', b'WBND', 43, 42) + struct.pack('<10I', 52, len(bank), m, len(meta), d, 0, 0, 0, d, len(raw)) + bank + meta + raw)
for p in (f'{MOD}/movies/{NAME}.sfd', f'{MOD}/sounds/ChthonFilm.xwb', MP4): print(p, os.path.getsize(p) >> 10, 'KB')
print(len(F), 'frames', round(len(F) / 24, 2), 's')
