# 字の線の太さを測る。
#   ・字を大きく（1 em＝1000 画素）描いて、画素を数える。
#   ・縦の線は n の左の線（x の高さの半分の所で横に数える）、横の線は H の横棒（真ん中で縦に数える）。
#   ・答えは em に対する割合（0.084 なら、字の大きさの 8.4%）。
from PIL import Image, ImageDraw, ImageFont
import numpy as np

PX = 1000


def _runs(line):
    # 黒い画素の続き（線の切れ目ごとのかたまり）に分ける
    xs = np.nonzero(line)[0]
    return np.split(xs, np.where(np.diff(xs) > 1)[0] + 1)


def _draw(font, ch):
    im = Image.new('L', (1600, 1600), 0)
    ImageDraw.Draw(im).text((200, 100), ch, font=font, fill=255)
    return np.array(im) > 127


def measure(path, wght=None, index=0):
    """(縦の線の太さ, 横の線の太さ) を返す。wght は太さを変えられるフォントのときだけ。"""
    font = ImageFont.truetype(path, PX, index=index)
    if wght is not None:
        font.set_variation_by_axes([wght])
    top = font.getbbox('x')[1]
    base = font.getmetrics()[0]
    n = _draw(font, 'n')
    vertical = len(_runs(n[100 + (top + base) // 2])[0])
    b = font.getbbox('H')
    h = _draw(font, 'H')
    horizontal = len(np.nonzero(h[:, 200 + (b[0] + b[2]) // 2])[0])
    return vertical / PX, horizontal / PX


def solve(path, target, which, lo=200, hi=900):
    """太さを変えられるフォントで、線の太さが target になる wght を探す（which は 0＝縦の線、1＝横の線）。"""
    for _ in range(20):
        mid = (lo + hi) / 2
        if measure(path, mid)[which] < target:
            lo = mid
        else:
            hi = mid
    return round((lo + hi) / 2)
