# 配るためのフォントを、すべて作り直して確かめ、1 つの zip にまとめる（GitHub のリリースに載せるもの）。
#   ・作るもの：Tsubura Mono R30・R40・R50 と Tsubura Sans R30。それぞれ Regular と Bold（全部で 8 つ）。
#   ・等幅版は tools/verify.py で、字の幅の決まりのとおりかを確かめる。まちがいがあれば、zip は作らない。
#   ・zip には、フォントと、フォントのライセンス（OFL.txt）を入れる。
# 使い方：uv run python -I tools/release.py → out/tsubura-fonts-<版>.zip（4 つずつ並べて作るので、3〜4 分ほど）
import os
import subprocess
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from build import OUT, VERSION  # noqa: E402

# (等幅ではない版か, 丸めの強さ, ファイル名の頭)
FAMILIES = [(False, 0.3, 'TsuburaMono-R30'), (False, 0.4, 'TsuburaMono-R40'), (False, 0.5, 'TsuburaMono-R50'),
            (True, 0.3, 'TsuburaSans-R30')]
WEIGHTS = ['Regular', 'Bold']


def build(job):
    sans, round_, _, weight = job
    args = [sys.executable, '-I', os.path.join(ROOT, 'build.py'), '--weight', weight, '--round', str(round_)]
    if sans:
        args.append('--sans')
    subprocess.run(args, check=True, cwd=ROOT, capture_output=True)


def main():
    jobs = [(sans, r, stem, w) for sans, r, stem in FAMILIES for w in WEIGHTS]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(build, jobs))
    files = [os.path.join(OUT, f'{stem}-{w}.ttf') for _, _, stem, w in jobs]
    mono = [f for f in files if 'Mono' in os.path.basename(f)]
    subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'verify.py'), *mono], check=True, cwd=ROOT)
    path = os.path.join(OUT, f'tsubura-fonts-{VERSION}.zip')
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, os.path.basename(f))
        z.write(os.path.join(ROOT, 'OFL.txt'), 'OFL.txt')
    print('作った:', path)


if __name__ == '__main__':
    main()
