# 丸めた字が壊れていないかを、数で確かめる（丸める前のフォントと比べる）。
#   ・面積の比（丸めた後÷前）：角を削るので、ふつうは少し減る。大きく増えたり減ったりした字は、壊れているかもしれない。
#   ・尖った角が残る字：となりの輪郭とくっついて、新しい角ができていないか（重なりをまとめ直して数える）。
# 使い方：uv run python -I tools/audit_rounding.py 丸める前.ttf 丸めた後.ttf [調べる字の数]
import math
import os
import random
import sys

import skia
from fontTools.ttLib import TTFont

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rounding as R  # noqa: E402


def ink(gs, name):
    p = R.to_skia(gs[name].draw)
    sur = skia.Surface(200, 200)
    c = sur.getCanvas()
    c.clear(skia.ColorWHITE)
    c.scale(0.15, 0.15)
    c.translate(100, 1100)
    c.scale(1, -1)
    c.drawPath(p, skia.Paint(Color=skia.ColorBLACK, AntiAlias=True))
    return float((255 - sur.makeImageSnapshot().toarray()[..., 0]).sum()) / 255


def sharp_corners(gs, name, limit=20, short=2.0):
    # 座標を整数にそろえたときにできる、2 単位より短い辺の角は数えない（200 px の大きさでも 0.4 px で、目に見えない）
    n = 0
    for c in R.contours_of(skia.Simplify(R.to_skia(gs[name].draw)) or R.to_skia(gs[name].draw)):
        for s, t in zip(c, c[1:] + c[:1]):
            if R._Arc(s).length < short or R._Arc(t).length < short:
                continue
            a, b = R.end_dir(s), R.start_dir(t)
            if abs(math.degrees(math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1]))) > limit:
                n += 1
    return n


def main(before, after, count=2000):
    A, B = TTFont(before), TTFont(after)
    ga, gb = A.getGlyphSet(), B.getGlyphSet()
    rev = {v: k for k, v in A.getBestCmap().items()}
    show = lambda n: chr(rev[n]) if n in rev else n  # noqa: E731
    names = [n for n in A.getGlyphOrder() if A['glyf'][n].numberOfContours]
    sample = random.Random(2).sample(names, min(count, len(names)))
    ratios, sharp = [], []
    for n in sample:
        a = ink(ga, n)
        if a > 50:
            ratios.append((ink(gb, n) / a, n))
        k = sharp_corners(gb, n)
        if k:
            sharp.append((k, n))
    ratios.sort()
    print('面積の比（丸めた後÷前） 中央', round(ratios[len(ratios) // 2][0], 4))
    print('  小さい', [(round(r, 3), show(n)) for r, n in ratios[:8]])
    print('  大きい', [(round(r, 3), show(n)) for r, n in ratios[-8:]])
    print(f'20° より尖った角が残る字 {len(sharp)}/{len(sample)}', [(k, show(n)) for k, n in sorted(sharp, reverse=True)[:15]])


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], *(int(a) for a in sys.argv[3:]))
