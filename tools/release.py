# 配るためのフォントを、すべて作り直して確かめ、1 つの zip にまとめる（GitHub のリリースに載せるもの）。
#   ・作るもの：Tsubura Mono と Tsubura Sans の R30・R40・R50。それぞれ Regular と Bold（全部で 12）。
#   ・12 すべてを tools/verify.py で確かめる（名前・版・太さの印・かなのはみ出し。等幅版は字の幅も）。まちがいがあれば、zip は作らない。
#   ・zip には、フォントと、フォントのライセンス（OFL.txt）を入れる。
# 使い方：uv run python tools/release.py → out/tsubura-fonts-<版>.zip（4 つずつ並べて作る。11 分ほど）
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
            (True, 0.3, 'TsuburaSans-R30'), (True, 0.4, 'TsuburaSans-R40'), (True, 0.5, 'TsuburaSans-R50')]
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
    subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'verify.py'), *files], check=True, cwd=ROOT)
    path = os.path.join(OUT, f'tsubura-fonts-{VERSION}.zip')
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, os.path.basename(f))
        z.write(os.path.join(ROOT, 'OFL.txt'), 'OFL.txt')
    print('作った:', path)


if __name__ == '__main__':
    main()
