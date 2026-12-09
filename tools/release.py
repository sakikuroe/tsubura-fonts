# 配るためのフォントを、すべて作り直して確かめ、1 つの zip にまとめる（GitHub のリリースに載せるもの）。
#   ・作るもの：Tsubura Mono と Tsubura Sans の R00・R20・R30・R40・R50・R100。それぞれ Regular と Bold（全部で 24）。
#   ・24 すべてを tools/verify.py で確かめる（名前・版・太さの印・かなのはみ出し。等幅版は字の幅も）。まちがいがあれば、zip は作らない。
#   ・zip は、Mono/Sans と丸めの強さごとに分ける（全部で 12）。使う人が、要るものだけを落とせるように。
#     1 つの zip には、Regular と Bold と、フォントのライセンス（OFL.txt）を入れる。
# 使い方：uv run python tools/release.py → out/TsuburaMono-R40-<版>.zip など（4 つずつ並べて作る。25 分ほど）
import os
import subprocess
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from build import OUT, VERSION  # noqa: E402

# (等幅ではない版か, 丸めの強さ, ファイル名の頭)
ROUNDS = [(0.0, 'R00'), (0.2, 'R20'), (0.3, 'R30'), (0.4, 'R40'), (0.5, 'R50'), (1.0, 'R100')]
FAMILIES = [(sans, r, f'{"TsuburaSans" if sans else "TsuburaMono"}-{tag}') for sans in (False, True) for r, tag in ROUNDS]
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
    for _, _, stem in FAMILIES:
        path = os.path.join(OUT, f'{stem}-{VERSION}.zip')
        with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
            for w in WEIGHTS:
                z.write(os.path.join(OUT, f'{stem}-{w}.ttf'), f'{stem}-{w}.ttf')
            z.write(os.path.join(ROOT, 'OFL.txt'), 'OFL.txt')
        print('作った:', path)


if __name__ == '__main__':
    main()
