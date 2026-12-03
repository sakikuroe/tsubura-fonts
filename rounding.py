# 字の輪郭の角を丸める。
#
# やり方
#   1. 重ねて描いてある線を、1 つの輪郭にまとめる（skia-python の PathOps）。
#      こうしないと、線が交わる所の内側の角が、どの輪郭の角でもないので、尖ったまま残る。
#   2. 輪郭の角（向きが急に変わる点）を見つけ、角の両側を同じ長さだけ切り落とし、その間を円の弧でつなぐ。
#      ・切る長さ＝丸みの半径×tan(曲がる角度の半分)。直角なら、切る長さ＝半径。
#        直角より鋭い角は、切る長さを半径までにする（星の先などを、大きく失わないように）。
#      ・外向きの角（字の外へ出っ張る角）は radius、内向きの角（へこんだ角）は inner_radius で丸める。
#      ・辺が短くて入りきらないときは、その辺の両端の角で、辺の長さを分け合う（両端とも丸めるなら、半分ずつなど）。
#        1 つの角の両側は、いつも同じ長さだけ切る（丸みが左右で偏らないように）。
#      ・曲線の辺も、曲線に沿って切る。弧は、切った所で、両側の辺と向きがそろう（なめらかにつながる）。
#      ・元の形で、角を小さな曲線で描いた所（短くて大きく曲がる曲線）は、先に尖った角に描き直してから丸める。
#        こうすると、元の形の描き方に関係なく、どの角も同じ丸みになる。
#   3. 字の枠の左右の端（とその外）、行の上下の端（とその外）にある角は丸めない。
#      罫線や _ のように、となりの字や上下の行とつながる所に、すき間ができないように。
import math

import skia
from fontTools.misc.bezierTools import splitCubicAtT, splitQuadraticAtT
from fontTools.pens.basePen import BasePen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

CORNER_MIN = math.radians(8)    # これより小さい曲がりは、角とみなさない（なめらかにつながる所）
EDGE = 1.0                      # 枠の端からこれ以内の角は、端にあるとみなす
MIN_PIECE = 1.0                 # 角を丸めたあとに残る辺が、これより短ければ取り除く


class _SkiaPen(BasePen):
    """fontTools の字の形を、skia の Path に描き写す。"""

    def __init__(self, glyphset=None):
        super().__init__(glyphset)
        self.path = skia.Path()
        self.path.setFillType(skia.PathFillType.kWinding)

    def _moveTo(self, p):
        self.path.moveTo(*p)

    def _lineTo(self, p):
        self.path.lineTo(*p)

    def _qCurveToOne(self, a, b):
        self.path.quadTo(*a, *b)

    def _curveToOne(self, a, b, c):
        self.path.cubicTo(*a, *b, *c)

    def _closePath(self):
        self.path.close()


def to_skia(draw):
    """draw(pen) で描ける形を、skia の Path にする。"""
    pen = _SkiaPen()
    draw(pen)
    return pen.path


def contours_of(path):
    """skia の Path を、輪郭ごとの「辺」の並びにする。辺は点の並び（直線 2 点、2 次の曲線 3 点、3 次の曲線 4 点）。"""
    out, cur = [], None
    it = skia.Path.Iter(path, True)
    while True:
        verb, pts = it.next()
        if verb == skia.Path.Verb.kDone_Verb:
            break
        pts = [(p.x(), p.y()) for p in pts]
        if verb == skia.Path.Verb.kMove_Verb:
            cur = []
            out.append(cur)
        elif verb == skia.Path.Verb.kLine_Verb:
            cur.append(pts)
        elif verb == skia.Path.Verb.kQuad_Verb:
            cur.append(pts)
        elif verb == skia.Path.Verb.kCubic_Verb:
            cur.append(pts)
        elif verb == skia.Path.Verb.kConic_Verb:
            q = skia.Path.ConvertConicToQuads(skia.Point(*pts[0]), skia.Point(*pts[1]), skia.Point(*pts[2]), it.conicWeight(), 2)
            q = [(p.x(), p.y()) for p in q]
            for i in range(0, len(q) - 1, 2):
                cur.append(q[i:i + 3])
    return [clean(c) for c in out if c]


def _near(a, b, eps=1e-6):
    return abs(a[0] - b[0]) < eps and abs(a[1] - b[1]) < eps


def clean(segs):
    """長さのない辺を除く。"""
    return [s for s in segs if not all(_near(p, s[0]) for p in s[1:])]


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def _norm(v):
    n = math.hypot(*v)
    return (v[0] / n, v[1] / n) if n else (0.0, 0.0)


def start_dir(seg):
    """辺の始まりでの向き（長さ 1）。"""
    for p in seg[1:]:
        if not _near(p, seg[0]):
            return _norm(_sub(p, seg[0]))
    return (0.0, 0.0)


def end_dir(seg):
    """辺の終わりでの向き（長さ 1）。"""
    for p in reversed(seg[:-1]):
        if not _near(p, seg[-1]):
            return _norm(_sub(seg[-1], p))
    return (0.0, 0.0)


def _point(seg, t):
    if len(seg) == 2:
        return (seg[0][0] + (seg[1][0] - seg[0][0]) * t, seg[0][1] + (seg[1][1] - seg[0][1]) * t)
    if len(seg) == 3:
        a, b, c = seg
        u = 1 - t
        return (u * u * a[0] + 2 * u * t * b[0] + t * t * c[0], u * u * a[1] + 2 * u * t * b[1] + t * t * c[1])
    a, b, c, d = seg
    u = 1 - t
    return tuple(u ** 3 * a[i] + 3 * u * u * t * b[i] + 3 * u * t * t * c[i] + t ** 3 * d[i] for i in range(2))


def tangent_at(seg, t):
    """辺の t の位置での向き（長さ 1）。向きが決まらない所（制御点が重なる端）では、端の向きを使う。"""
    if len(seg) == 2:
        d = _sub(seg[1], seg[0])
    elif len(seg) == 3:
        a, b, c = seg
        d = tuple(2 * (1 - t) * (b[i] - a[i]) + 2 * t * (c[i] - b[i]) for i in range(2))
    else:
        a, b, c, e = seg
        u = 1 - t
        d = tuple(3 * u * u * (b[i] - a[i]) + 6 * u * t * (c[i] - b[i]) + 3 * t * t * (e[i] - c[i]) for i in range(2))
    if math.hypot(*d) < 1e-9:
        return start_dir(seg) if t < 0.5 else end_dir(seg)
    return _norm(d)


def sharpen(segs, limit):
    """短くて大きく曲がる曲線の辺（元の形で、角を小さな曲線で描いた所）を、2 本の接線が交わる点で角に描き直す。
    limit：これより短い曲線を対象にする。こうすると、元の形の描き方に関係なく、どの角も同じ丸みになる。"""
    out = []
    for sg in segs:
        if len(sg) > 2:
            d0, d1 = start_dir(sg), end_dir(sg)
            turn = math.degrees(abs(math.atan2(d0[0] * d1[1] - d0[1] * d1[0], d0[0] * d1[0] + d0[1] * d1[1])))
            length = _Arc(sg).length
            if length < limit and 25 < turn < 150:
                # sg[0] + a·d0 = sg[-1] − b·d1 を解く
                den = d0[0] * d1[1] - d0[1] * d1[0]
                w = _sub(sg[-1], sg[0])
                a = (w[0] * d1[1] - w[1] * d1[0]) / den
                b = (d0[0] * w[1] - d0[1] * w[0]) / den
                if 0 < a < 2 * length and 0 < b < 2 * length:
                    x = (sg[0][0] + d0[0] * a, sg[0][1] + d0[1] * a)
                    out += [[sg[0], x], [x, sg[-1]]]
                    continue
        out.append(sg)
    return out


def merge_lines(segs):
    """一直線に続く直線の辺を、1 本にまとめる（重なりをまとめた所や、角を描き直した所で、直線が細かく分かれるため）。"""
    out = []
    for sg in segs:
        if out and len(sg) == 2 and len(out[-1]) == 2:
            a, b = _norm(_sub(out[-1][1], out[-1][0])), _norm(_sub(sg[1], sg[0]))
            if abs(math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1])) < 1e-3:
                out[-1] = [out[-1][0], sg[1]]
                continue
        out.append(sg)
    # 輪郭の終わりと始まりも、一直線ならまとめる
    if len(out) > 2 and len(out[0]) == 2 and len(out[-1]) == 2:
        a, b = _norm(_sub(out[-1][1], out[-1][0])), _norm(_sub(out[0][1], out[0][0]))
        if abs(math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1])) < 1e-3:
            out = [[out[-1][0], out[0][1]]] + out[1:-1]
    return out


class _Arc:
    """辺の長さと、長さ→曲線の位置（t）の換算（曲線は 32 に区切って近似する）。"""

    def __init__(self, seg):
        self.seg = seg
        if len(seg) == 2:
            self.ts, self.ls = [0.0, 1.0], [0.0, math.dist(*seg)]
        else:
            self.ts = [i / 32 for i in range(33)]
            pts = [_point(seg, t) for t in self.ts]
            self.ls = [0.0]
            for a, b in zip(pts, pts[1:]):
                self.ls.append(self.ls[-1] + math.dist(a, b))
        self.length = self.ls[-1]

    def t_at(self, s):
        if s <= 0:
            return 0.0
        if s >= self.length:
            return 1.0
        for i in range(1, len(self.ls)):
            if self.ls[i] >= s:
                k = (s - self.ls[i - 1]) / (self.ls[i] - self.ls[i - 1])
                return self.ts[i - 1] + (self.ts[i] - self.ts[i - 1]) * k
        return 1.0


def trim(seg, t0, t1):
    """辺の t0〜t1 の部分を取り出す（t0 と t1 が同じなら、長さ 0 の辺）。"""
    t0, t1 = max(0.0, t0), min(1.0, t1)
    if t1 - t0 < 1e-9:
        p = _point(seg, t0)
        return [p, p]
    if t0 <= 0 and t1 >= 1:
        return list(seg)
    if len(seg) == 2:
        return [_point(seg, t0), _point(seg, t1)]
    split = splitQuadraticAtT if len(seg) == 3 else splitCubicAtT
    part = list(seg)
    if t0 > 0:
        part = list(split(*part, t0)[1])
    if t1 < 1:
        part = list(split(*part, (t1 - t0) / (1 - t0))[0])
    return part


def fillet(a, da, b, db):
    """a から b へ、a で向き da、b で向き db になる、円の弧に近い 3 次の曲線（4 点）。"""
    phi = math.atan2(da[0] * db[1] - da[1] * db[0], da[0] * db[0] + da[1] * db[1])
    chord = math.dist(a, b)
    if abs(phi) < 1e-6 or chord < 1e-9:
        return [a, b]
    r = chord / (2 * math.sin(abs(phi) / 2))
    h = 4 / 3 * math.tan(abs(phi) / 4) * r
    return [a, (a[0] + da[0] * h, a[1] + da[1] * h), (b[0] - db[0] * h, b[1] - db[1] * h), b]


def signed_area(segs):
    """輪郭の向き付きの面積（反時計回りなら正）。曲線は点を結んだ多角形で近似する。"""
    pts = []
    for s in segs:
        pts += [_point(s, t / 8) for t in range(8)]
    return sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1])) / 2


def round_contour(segs, radius, inner_radius, filled_left, keep=lambda p: False):
    """1 つの輪郭の角を丸めた、新しい辺の並びを返す。
    filled_left：進む向きの左側が字の中（反時計回りの外側の輪郭）なら True。
    keep(点)：True を返す角は丸めない（枠の端の角）。"""
    segs = merge_lines(sharpen(segs, max(radius, inner_radius)))
    n = len(segs)
    if n < 2:
        return segs
    arcs = [_Arc(s) for s in segs]
    # 角 i は、辺 i-1 の終わりと、辺 i の始まりの間
    want = [0.0] * n
    for i in range(n):
        din, dout = end_dir(segs[i - 1]), start_dir(segs[i])
        cross = din[0] * dout[1] - din[1] * dout[0]
        theta = math.atan2(cross, din[0] * dout[0] + din[1] * dout[1])
        if abs(theta) < CORNER_MIN or keep(segs[i][0]):
            continue
        convex = (theta > 0) == filled_left
        r = radius if convex else inner_radius
        # 切る長さ＝半径×tan(曲がる角度の半分)。ただし半径までにする（鋭い角は、先を大きく失わないように小さく丸める）
        want[i] = r * min(1.0, math.tan(abs(theta) / 2))
    # 辺の長さを、両端の角で分け合う
    cut = list(want)
    for i in range(n):
        if not want[i]:
            continue
        limits = []
        for j, other in ((i - 1, want[i - 1]), (i, want[(i + 1) % n])):   # 角の手前の辺、先の辺
            length = arcs[j].length
            share = want[i] / (want[i] + other) if other else 1.0
            limits.append(length * share)
        cut[i] = min(want[i], *limits)
    if not any(cut):
        return segs
    out, t_start, t_end = [], [], []
    for j in range(n):
        s0, s1 = cut[j], cut[(j + 1) % n]          # 辺 j の始まりと終わりで切る長さ
        a = arcs[j]
        t_start.append(a.t_at(s0))
        t_end.append(max(t_start[-1], a.t_at(max(s0, a.length - s1))))
        out.append(trim(segs[j], t_start[-1], t_end[-1]))
    # 角ごとに、前の辺の終わりと、次の辺の始まりを、弧でつなぐ。
    # 両端の角で使い切って、1 単位より短い切れ端しか残らない辺は、取り除き、次の弧を、前の弧の終わりから始める。
    # 切れ端を残すと、座標を整数にそろえたときに向きが乱れ、小さな尖りになるため。
    tiny = [bool(cut[j] and cut[(j + 1) % n] and arcs[j].length - cut[j] - cut[(j + 1) % n] < MIN_PIECE) for j in range(n)]
    result = []
    for j in range(n):
        if cut[j]:
            a_pt = out[j - 1][0] if tiny[j - 1] else out[j - 1][-1]
            da = tangent_at(segs[j - 1], t_end[j - 1])    # 切った所での、辺の向き
            db = tangent_at(segs[j], t_start[j])
            result.append(fillet(a_pt, da, out[j][0], db))
        if not tiny[j]:
            result.append(out[j])
    return clean(result)


def _probe(contour):
    """輪郭の上の 1 点（いちばん長い辺の真ん中）。ほかの輪郭の中にあるかを調べるのに使う。"""
    seg = max(contour, key=lambda sg: _Arc(sg).length)
    return _point(seg, 0.5)


def _contour_path(contour):
    p = skia.Path()
    draw_contours([contour], _SkiaDraw(p))
    return p


class _SkiaDraw:
    """辺の並びを skia の Path に描くための、最小のペン。"""

    def __init__(self, path):
        self.p = path

    def moveTo(self, a):
        self.p.moveTo(*a)

    def lineTo(self, a):
        self.p.lineTo(*a)

    def qCurveTo(self, a, b):
        self.p.quadTo(*a, *b)

    def curveTo(self, a, b, c):
        self.p.cubicTo(*a, *b, *c)

    def closePath(self):
        self.p.close()


def filled_sides(contours):
    """輪郭ごとに、進む向きの左側が字の中なら True を返す。
    重なりをまとめた形は偶奇則で塗る（ほかの輪郭の中に偶数回入っていれば外側の輪郭、奇数回なら穴）。"""
    paths = [_contour_path(c) for c in contours]
    out = []
    for i, c in enumerate(contours):
        x, y = _probe(c)
        depth = sum(1 for j, p in enumerate(paths) if j != i and p.contains(x, y))
        ccw = signed_area(c) > 0
        out.append(ccw if depth % 2 == 0 else not ccw)
    return out


def reverse(contour):
    """輪郭を逆の向きにたどる。"""
    return [list(reversed(sg)) for sg in reversed(contour)]


def round_path(path, radius, inner_radius, keep=lambda p: False):
    """skia の Path（重なりをまとめる前でよい）の角を丸め、(輪郭ごとの辺の並び, 輪郭ごとの「左側が字の中か」) を返す。"""
    simple = skia.Simplify(path)
    if simple is None:
        simple = path
    contours = contours_of(simple)
    if not contours:
        return [], []
    filled = filled_sides(contours)
    return [round_contour(c, radius, inner_radius, f, keep) for c, f in zip(contours, filled)], filled


def draw_contours(contours, pen):
    for c in contours:
        if not c:
            continue
        pen.moveTo(c[0][0])
        for sg in c:
            if len(sg) == 2:
                pen.lineTo(sg[1])
            elif len(sg) == 3:
                pen.qCurveTo(sg[1], sg[2])
            else:
                pen.curveTo(sg[1], sg[2], sg[3])
        pen.closePath()


def to_tt_glyph(contours, filled):
    """辺の並びを、TrueType の字（2 次の曲線。字の中が、進む向きの右側＝外側の輪郭は時計回り）にする。"""
    pen = TTGlyphPen(None)
    oriented = [reverse(c) if f else c for c, f in zip(contours, filled)]
    draw_contours(oriented, Cu2QuPen(pen, max_err=0.5))
    return pen.glyph()
