# 角を丸める処理（rounding.py）のテスト。
# 形は、フォントの単位（1 em＝1024）で、TrueType と同じく外側の輪郭を時計回りに描く。
import math

import pytest

import rounding as R


def path_of(*polys, quad=None):
    """多角形（点の並び）を描いた skia の Path。"""
    def draw(pen):
        for poly in polys:
            pen.moveTo(poly[0])
            for p in poly[1:]:
                pen.lineTo(p)
            pen.closePath()
    return R.to_skia(draw)


def area(contours):
    total = 0.0
    for c in contours:
        pts = []
        for s in c:
            pts += [R._point(s, t / 64) for t in range(64)]
        total += sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1])) / 2
    return abs(total)


def joints(contours):
    """となり合う辺のつなぎ目ごとに、(つなぎ目の点, 曲がる角度) を返す。"""
    out = []
    for c in contours:
        for a, b in zip(c, c[1:] + c[:1]):
            da, db = R.end_dir(a), R.start_dir(b)
            out.append((b[0], math.degrees(abs(math.atan2(da[0] * db[1] - da[1] * db[0], da[0] * db[0] + da[1] * db[1])))))
    return out


CW_SQUARE = [(0, 0), (0, 100), (100, 100), (100, 0)]      # 時計回り（TrueType の外側の輪郭）
CCW_SQUARE = list(reversed(CW_SQUARE))                     # 反時計回り（PostScript の外側の輪郭）


@pytest.mark.parametrize('square', [CW_SQUARE, CCW_SQUARE], ids=['時計回り', '反時計回り'])
def test_square_corners_become_quarter_circles(square):
    # Scenario: 正方形の 4 つの角が、半径 20 の円の弧になる
    # Given: 一辺 100 の正方形（輪郭の向きはどちらでも）
    # When: 半径 20 で丸める
    contours, _ = R.round_path(path_of(square), 20, 5)
    # Then: 面積が、角を 1/4 円にしたときと同じ（10000 − (4 − π)×20²）
    assert area(contours) == pytest.approx(10000 - (4 - math.pi) * 400, rel=0.002)
    # Then: どのつなぎ目も、向きがそろっている（尖った所がない）
    assert all(angle < 0.5 for _, angle in joints(contours))


def test_thin_bar_ends_become_half_circles():
    # Scenario: 半径より細い線の端は、半円になる（両端の角で、短い辺を半分ずつ分け合う）
    # Given: 幅 40・高さ 200 の縦の線
    bar = [(0, 0), (0, 200), (40, 200), (40, 0)]
    # When: 半径 30 で丸める（幅の半分の 20 より大きい）
    contours, _ = R.round_path(path_of(bar), 30, 5)
    # Then: 面積が、両端を半円にしたときと同じ
    assert area(contours) == pytest.approx(40 * 200 - 2 * (4 - math.pi) * 400 / 2, rel=0.003)
    # Then: 線の高さと幅は変わらない
    pts = [p for c in contours for s in c for p in s]
    assert max(p[1] for p in pts) == pytest.approx(200, abs=0.5) and min(p[1] for p in pts) == pytest.approx(0, abs=0.5)
    assert all(angle < 0.5 for _, angle in joints(contours))


def test_concave_corner_uses_inner_radius():
    # Scenario: へこんだ角は、inner_radius で丸める
    # Given: L の形（内側に 1 つ、へこんだ角が (40, 40) にある）
    ell = [(0, 0), (0, 200), (40, 200), (40, 40), (200, 40), (200, 0)]
    # When: 外向きの角を 10、内向きの角を 25 で丸める
    contours, _ = R.round_path(path_of(ell), 10, 25)
    # Then: へこんだ角の所は、両側を 25 ずつ切り、1/4 円でつないである（面積が (4 − π)/4×25² だけ増える）
    full = 40 * 200 + 160 * 40
    outer = 5 * (4 - math.pi) / 4 * 100       # 外向きの角 5 つ
    inner = (4 - math.pi) / 4 * 625
    assert area(contours) == pytest.approx(full - outer + inner, rel=0.002)


def test_corners_on_cell_edge_are_kept():
    # Scenario: 字の枠の端にある角は、丸めない（となりの字とつながるように）
    # Given: 枠の左右いっぱいの横棒（罫線の ─ のような形）
    bar = [(0, 300), (0, 340), (512, 340), (512, 300)]
    # When: 枠の端（x が 0 以下、512 以上）の角は残すように、丸める
    contours, _ = R.round_path(path_of(bar), 20, 5, keep=lambda p: p[0] <= 1 or p[0] >= 511)
    # Then: 形は元のまま（4 つの直線の辺、面積も同じ）
    assert len(contours) == 1 and all(len(s) == 2 for s in contours[0]) and len(contours[0]) == 4
    assert area(contours) == pytest.approx(512 * 40)


def test_crossing_strokes_are_merged_and_inner_corners_rounded():
    # Scenario: 重ねて描いた十字は、1 つの輪郭にまとめてから丸める（交わる所の角も丸まる）
    # Given: 縦の線と横の線を重ねた十字
    vertical = [(80, 0), (80, 200), (120, 200), (120, 0)]
    horizontal = [(0, 80), (0, 120), (200, 120), (200, 80)]
    # When: 外向きの角を 10、内向きの角を 10 で丸める
    contours, _ = R.round_path(path_of(vertical, horizontal), 10, 10)
    # Then: 輪郭は 1 つで、尖った所がない（交わる所の 4 つのへこんだ角も丸まっている）
    assert len(contours) == 1
    assert all(angle < 0.5 for _, angle in joints(contours))


def test_corner_between_curve_and_line_is_smooth():
    # Scenario: 曲線の辺と直線の辺の角も、なめらかにつながる
    # Given: 下が直線、上が 2 次の曲線の形
    def draw(pen):
        pen.moveTo((0, 0))
        pen.qCurveTo((100, 200), (200, 0))
        pen.closePath()
    # When: 半径 20 で丸める
    contours, _ = R.round_path(R.to_skia(draw), 20, 5)
    # Then: 尖った所がなく、面積は少しだけ減る（元は 2/3×200×100）
    assert all(angle < 0.5 for _, angle in joints(contours))
    assert 0.9 * 200 * 200 / 3 < area(contours) < 200 * 200 / 3


def test_tt_glyph_is_clockwise_and_keeps_shape():
    # Scenario: 丸めた形を TrueType の字にすると、外側の輪郭が時計回りになり、形は変わらない
    # Given: 反時計回りの正方形を丸めたもの
    contours, filled_left = R.round_path(path_of(CCW_SQUARE), 20, 5)
    # When: TrueType の字にする
    g = R.to_tt_glyph(contours, filled_left)
    # Then: 輪郭は 1 つで、時計回り（向き付きの面積が負）、外の大きさは元の正方形のまま
    coords, ends, flags = g.coordinates, g.endPtsOfContours, g.flags
    pts = list(coords)
    signed = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1])) / 2
    assert len(ends) == 1 and signed < 0
    assert (min(p[0] for p in pts), max(p[0] for p in pts)) == (0, 100)


@pytest.mark.parametrize('hole', [
    [(30, 30), (70, 30), (70, 70), (30, 70)],       # 外側と逆の向き
    [(30, 30), (30, 70), (70, 70), (70, 30)],       # 外側と同じ向き（重なりの回数が 2 の所は、偶奇則では空き）
], ids=['逆の向き', '同じ向き'])
def test_hole_stays_hole_and_its_corners_use_inner_radius(hole):
    # Scenario: 穴（口 の中の空き）は、穴のまま残り、穴の角は内向きの丸みで丸まる
    # Given: 一辺 100 の正方形に、一辺 40 の四角い穴（重なりをまとめたあとの形は、偶奇則で塗る）
    path = path_of(CW_SQUARE, hole)
    path.setFillType(R.skia.PathFillType.kEvenOdd)
    # When: 外向きの角を 20、内向きの角を 10 で丸める
    contours, filled = R.round_path(path, 20, 10)
    # Then: 輪郭は 2 つ。面積は、外の角を 1/4 円で削り、穴の角を 1/4 円で埋めた分
    outer = 10000 - (4 - math.pi) * 400
    hole_area = 1600 - (4 - math.pi) * 100
    assert len(contours) == 2
    assert sum(R.signed_area(c) * (1 if f else -1) for c, f in zip(contours, filled)) == pytest.approx(outer - hole_area, rel=0.003)
    # Then: TrueType の字にすると、外側は時計回り、穴は反時計回りになる
    g = R.to_tt_glyph(contours, filled)
    pts, ends = list(g.coordinates), g.endPtsOfContours
    starts = [0] + [e + 1 for e in ends[:-1]]
    areas = sorted((sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(c, c[1:] + c[:1])) / 2
                    for c in (pts[s:e + 1] for s, e in zip(starts, ends))), key=abs)
    assert areas[0] > 0 > areas[1]          # 小さい穴は正（反時計回り）、大きい外側は負（時計回り）


def test_separate_shapes_with_different_directions():
    # Scenario: 離れた 2 つの形の、輪郭の向きが違っても、どちらも字の中として丸める
    # Given: 時計回りの正方形と、離れた所にある反時計回りの正方形
    right = [(p[0] + 200, p[1]) for p in CCW_SQUARE]
    # When: 半径 20 で丸める
    contours, filled = R.round_path(path_of(CW_SQUARE, right), 20, 5)
    # Then: どちらも、角を 1/4 円にした正方形の面積
    for c, f in zip(contours, filled):
        assert abs(R.signed_area(c)) == pytest.approx(10000 - (4 - math.pi) * 400, rel=0.003)


@pytest.mark.parametrize('seg', [
    [(0, 0), (100, 0)],
    [(0, 0), (50, 100), (100, 0)],
    [(0, 0), (0, 100), (100, 100), (100, 0)],
], ids=['直線', '2次の曲線', '3次の曲線'])
@pytest.mark.parametrize('t0,t1', [(0, 1), (0.25, 0.75), (0, 0.5), (0.5, 1), (0.5, 0.5), (0.7, 0.3)])
def test_trim_returns_part_between_t0_and_t1(seg, t0, t1):
    # Scenario: 辺の一部を取り出す。切る位置が同じか逆なら、長さ 0 の辺になる
    # When: t0〜t1 を取り出す
    part = R.trim(seg, t0, t1)
    # Then: 始まりと終わりは、元の辺の t0 と max(t0, t1) の位置
    assert part[0] == pytest.approx(R._point(seg, t0))
    assert part[-1] == pytest.approx(R._point(seg, max(t0, t1)))
    # Then: 真ん中の点も、元の辺の上にある
    if t1 > t0:
        mid = R._point(part, 0.5)
        assert min(math.dist(mid, R._point(seg, k / 2000)) for k in range(2001)) < 0.2


def test_small_curved_corners_are_rounded_like_sharp_corners():
    # Scenario: 元の形で、角が小さな曲線（半径 3 ほど）で描いてあっても、尖った角と同じ丸みになる
    # Given: 一辺 100 の正方形の、4 つの角を、半径 3 の 2 次の曲線にしたもの（時計回り）
    def draw(pen):
        pen.moveTo((0, 3))
        pen.lineTo((0, 97))
        pen.qCurveTo((0, 100), (3, 100))
        pen.lineTo((97, 100))
        pen.qCurveTo((100, 100), (100, 97))
        pen.lineTo((100, 3))
        pen.qCurveTo((100, 0), (97, 0))
        pen.lineTo((3, 0))
        pen.qCurveTo((0, 0), (0, 3))
        pen.closePath()
    # When: 半径 20 で丸める
    contours, _ = R.round_path(R.to_skia(draw), 20, 5)
    # Then: 尖った角の正方形を丸めたときと同じ面積で、尖った所がない
    assert area(contours) == pytest.approx(10000 - (4 - math.pi) * 400, rel=0.002)
    assert all(angle < 0.5 for _, angle in joints(contours))


def test_corner_consuming_whole_curve_keeps_tangent():
    # Scenario: 角の丸めが、となりの短い曲線の辺をまるごと使い切っても、つなぎ目は尖らない
    # Given: 長い直線 → なめらかにつながる短い曲線 → 角 → 直線、の形（趲 の一部と同じ並び）
    def draw(pen):
        pen.moveTo((0, 0))
        pen.lineTo((200, 0))
        pen.qCurveTo((210, 0), (214, 2))       # 長さ 14 ほどの、ゆるく曲がる曲線
        pen.lineTo((214, 200))                  # ここで大きく曲がる
        pen.lineTo((0, 200))
        pen.closePath()
    # When: 半径 40 で丸める
    contours, _ = R.round_path(R.to_skia(draw), 40, 5)
    # Then: 尖った所がない
    assert all(angle < 0.5 for _, angle in joints(contours)), [j for j in joints(contours) if j[1] >= 0.5]


def test_sharp_point_is_cut_at_most_radius():
    # Scenario: 星の先のような鋭い角は、切り落とす長さが半径までになり、先が残る
    # Given: 先が 36° の細長い三角形（先は (50, 300)）
    tri = [(0, 0), (50, 300), (100, 0)]
    # When: 半径 20 で丸める
    contours, _ = R.round_path(path_of(tri), 20, 5)
    # Then: 先の高さは、角の両側を 20 ずつ切ったところより上に残る（先を大きく失わない）
    top = max(p[1] for c in contours for s in c for p in s)
    side = math.dist((0, 0), (50, 300))
    cut_height = 300 - 20 * 300 / side                 # 両側を 20 切った点の高さ
    assert cut_height < top < 300
    assert all(angle < 0.5 for _, angle in joints(contours))
