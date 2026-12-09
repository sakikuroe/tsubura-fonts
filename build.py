# 源暎エムゴ v2 を元に、漢字と約物・記号を BIZ UDゴシックに、英字を Source Code Pro に替えた、角の丸い等幅のフォント（Tsubura Mono）を作る。
# --sans なら、英字を源暎エムゴのままにした、等幅ではない版（Tsubura Sans）を作る。約物は、源暎エムゴの狭い幅のまま BIZ UDゴシックの形を置く。
#
# 太さの組み合わせ（--weight）
#   Regular：かなは源暎エムゴ Regular、漢字と約物・記号は BIZ UDゴシック Regular。
#   Bold   ：かなは源暎エムゴ Medium、漢字と約物・記号は BIZ UDゴシック Bold（BIZ UDゴシック Bold の線の太さは、源暎エムゴ Medium と同じくらい）。
#   英字の太さは、どちらも、使う源暎エムゴの英字の太さに合わせる。
#
# かなと漢字の大きさ（SCALE）
#   BIZ UDゴシックの漢字は源暎エムゴのかなより大きめなので、漢字を少し縮め、かなを少し大きくして釣り合わせる。
#   字の枠の真ん中を中心に、縦横を同じ倍率で拡大・縮小する。カタカナの Bold の倍率は、かなと漢字の高さの比が Regular と同じになるように決めた。
#   ひらがなは、Regular と Bold で同じ倍率にし、字ごとの大きさ（KANA_SCALE）と縦位置（KANA_DY）を、文章に並べて見比べて決めた。
#   大きくして全角の枠の左右からはみ出すかな（右端に濁点がある が・ぜ など）は、大きさを変えずに、枠に収まるまで横にずらす。
#   BIZ UDゴシックにない漢字（JIS 第1〜第4水準の外の約 3,300 字）は、源暎エムゴの漢字をそのまま使う（大きさは、縮めた BIZ UDゴシックの漢字とほぼ同じ）。
#
# 字の幅の決まり（docs/design/2026-12-04-tsubura-fonts.md）
#   ・Unicode の「東アジアの幅」が W・F の字は全角（1 em）、ほかは半角（0.5 em）。罫線やギリシャ文字なども半角。
#   ・結合文字（アクセントなど、前の字に重ねる字）と、見えない制御の字は、幅 0。
#   ・例外：ソフトハイフン（U+00AD）は半角、EM QUAD・EM SPACE（U+2001・U+2003）は全角、
#     ハングルの声調記号（U+302E・U+302F）は幅 0。
#
# 字の形をどこから取るか
#   ・半角の字で、Source Code Pro にある字（英数字、アクセント付きのラテン文字、ギリシャ文字、キリル文字、矢印、罫線など）
#     → Source Code Pro の形。ただし半角カタカナは源暎エムゴのまま。
#   ・全角の約物・記号（、。「」 ！ ＡＢＣ ㈱ など）と、半角に縮める記号（① ★ ※ など）→ BIZ UDゴシックの形（大きさはそのまま）。
#     かなと、かなに付けて使う字（ー ゝ ゛ など）は、かなと形をそろえて源暎エムゴのまま（docs/design/2026-12-04-biz-punctuation.md）。
#   ・それ以外 → 源暎エムゴの形を、目標の幅の枠に置き直す（入りきらないときは縮める）。
#
# Source Code Pro の英字の大きさと太さ
#   ・横は 0.5/0.6 倍に縮める（Source Code Pro は 0.6 em の幅で描かれているため）。
#   ・大文字の高さを源暎エムゴの英字にそろえる。線の太さは、縦の線と横の線を別々に、源暎エムゴの英字に合わせる。
#     Source Code Pro の「太さを変えられる版」から、横の座標（縦の線の太さを決める）と、
#     縦の座標（横の線の太さを決める）を、別の太さで取る。
#
# そのほか
#   ・行の高さ：漢字の枠（上 0.88 em・下 0.12 em）を、上下に同じだけ広げて、英字の下（p や g）が欠けないようにする。
#     罫線は、その行の高さいっぱいに描いて、上下の行とつながるようにする。
#     Powerline の区切りの三角（U+E0B0〜E0B3）は、Source Code Pro の行に対する大きさと位置のまま、この行に合わせる。
#     Windows が使う行の高さ（usWin）も同じ値にする（Regular と Bold でも同じ）。
#   ・等幅を崩す仕組みを外す：字の間を詰める指示（kern）、fi などの合字と ！！ などの組文字、結合文字の位置の指示（mark・mkmk）。
#     か゚ などの半濁点の合字は、幅が崩れないので残す。
#   ・小さい大きさでくっきり出すための指示（ヒンティング）を外す（輪郭を変えると合わなくなるため）。
#   ・角を丸める（rounding.py）。丸みの半径は、太さごとの英字の縦の線の太さ×--round。へこんだ角は、その×--inner。
#     源暎エムゴの字を縮めて入れた字は、縮めた倍率だけ、半径も小さくする（線も細く、形も小さくなっているため）。
#     となりの字や上下の行とつながる字（罫線・_ など、枠の左右いっぱい・行の上下いっぱいに広がる字）の、端にある角は丸めない。
#     --round 0 なら丸めない。
#   ・名前を付け直す（元のフォントの予約された名前「源暎」「GenEi」「Source」と、商標「BIZ UDGothic」は使わない）。
#     著作権の表示は、このフォントの表示（AUTHOR）の後ろに、元のフォントの表示を引き継ぐ。
#     太さの印（Regular は 400、Bold は 700）を付け直す（Bold は源暎エムゴ Medium から作るため、元の印は 500）。
#     元のフォントの作者を指す情報（作った会社の印、作者のウェブサイト）は消す（このフォントを、元の作者が作ったと思われないように）。
#
# 使い方：uv run python build.py --weight Regular --round 0.4      → out/TsuburaMono-R40-Regular.ttf
# 　　　　uv run python build.py --sans --weight Regular --round 0.3 → out/TsuburaSans-R30-Regular.ttf（等幅ではない版）
import argparse
import os
import sys
import unicodedata

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools'))
import stems  # noqa: E402

import rounding  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))
GENEI = os.path.join(ROOT, 'source_fonts/genei-m-gothic/GenEiMGothic2-{}.ttf')
SCP_VF = os.path.join(ROOT, 'source_fonts/source-code-pro/SourceCodeVF-Upright.otf')
BIZ = os.path.join(ROOT, 'source_fonts/biz-ud-gothic/BIZUDGothic-{}.ttf')
OUT = os.path.join(ROOT, 'out')
HALF, FULL = 512, 1024
EM_TOP, EM_BOTTOM = 901, -123      # 漢字の枠の上と下（源暎エムゴの行の高さ）
FAMILY = 'Tsubura Mono'            # 「つぶら」：丸くてかわいい
VERSION = '1.400'                  # フォントの版。変えたら、配る前にここを上げる
AUTHOR = 'Copyright (c) 2026 KUROE Saki'   # このフォントの著作権の表示（元のフォントの表示の前に置く）
SANS = 'Tsubura Sans'              # 等幅ではない版（文章用）。英字は源暎エムゴのまま、字ごとの幅も元のまま
EM_CENTER = (EM_TOP + EM_BOTTOM) / 2   # 字の枠の、縦の真ん中

# 太さ → (源暎エムゴの太さ, BIZ UDゴシックの太さ, 倍率)
PAIRS = {
    'Regular': ('Regular', 'Regular', {'kanji': 0.95, 'hira': 1.005, 'kata': 1.01}),
    'Bold': ('Medium', 'Bold', {'kanji': 0.95, 'hira': 1.005, 'kata': 0.998}),
}
RESERVED = ('GenEi', '源暎', 'Source', 'BIZ', 'Morisawa')   # 新しい名前に使わない名前（予約された名前と商標）

# 全角に広げる字の置き方。始めの括弧は右に寄せ、終わりの括弧・句読点・単独の濁点は左に寄せる。ほかは真ん中。
OPENING = set('〈《「『【〔〖〘〚〝（｟〈')
LEFT = set('、。〉》」』】〕〗〙〛〞〟）｠〉゛゜')
KANA_MARKS = (0x309B, 0x309C, 0x30A0)   # ゛゜゠：かなに付けて使う字。かなと同じ源暎エムゴの形にする
MARGIN = 32                        # 半角の枠に入れ直すときの、左右の空き
STRETCH = 1.5                      # 半角に縮める記号で、縦を、横の倍率の何倍まで残すか

# かなごとの縦位置の微調整（1024-UPM 単位。正で上、負で下）。横書きで字の高さの重心や並びを整える
KANA_DY = {
    'ぁ': -9, 'あ': 6, 'ぃ': 27, 'い': -6, 'ぅ': 22, 'う': -8, 'ぇ': 13, 'え': 5, 'ぉ': 32, 'お': 24,
    'か': 10, 'が': 10, 'き': 14, 'ぎ': 14, 'く': -23, 'ぐ': -13, 'こ': -4, 'ご': -4,
    'さ': 8, 'ざ': 8, 'し': 5, 'じ': 15, 'す': 9, 'ず': 14, 'せ': 19, 'ぜ': 19, 'そ': -29, 'ぞ': -34,
    'た': 19, 'だ': 19, 'ち': 10, 'ぢ': 10, 'っ': 11, 'つ': -14, 'づ': -4, 'て': -1, 'で': -1, 'と': 17, 'ど': 25,
    'な': 10, 'に': -3, 'ぬ': 10, 'ね': 5, 'の': -14,
    'は': 6, 'ば': 16, 'ぱ': 11, 'ひ': -10, 'び': -10, 'ぴ': -10, 'ふ': -18, 'ぶ': -23, 'ぷ': -23,
    'へ': -21, 'べ': -21, 'ぺ': -21, 'ほ': -3, 'ぼ': -3, 'ぽ': -3,
    'ま': 5, 'み': -28, 'め': -4, 'も': 10,
    'ゃ': 13, 'や': -8, 'ゅ': -6, 'ょ': 40, 'よ': 10,
    'ら': 2, 'り': -9, 'る': -5, 'れ': 6, 'ろ': -5,
    'ゎ': 37, 'わ': 21, 'ゐ': 10, 'ゑ': 6, 'を': 10, 'ん': 10,
    'ゔ': 2, 'ゕ': 23, 'ゖ': 7, 'ゝ': -22, 'ゞ': -22, 'ゟ': 17,
    'ァ': -29, 'ア': -9, 'ィ': -52, 'イ': -10, 'ゥ': -7, 'ウ': 16, 'ェ': 8, 'エ': -10, 'ォ': -37, 'オ': 7,
    'カ': 19, 'ガ': 19, 'キ': -1, 'ギ': -1, 'ク': -10, 'グ': -10, 'コ': -7, 'ゴ': -7,
    'サ': -1, 'ザ': -1, 'シ': 14, 'ジ': 14, 'ス': -14, 'ズ': -14, 'セ': 6, 'ゼ': 6, 'ソ': 2, 'ゾ': 2,
    'タ': 3, 'ダ': 3, 'チ': -5, 'ヂ': -5, 'ッ': -37, 'ツ': 1, 'ヅ': 1, 'テ': -7, 'デ': -7, 'ト': -4, 'ド': -4,
    'ナ': -2, 'ニ': -4, 'ヌ': -1, 'ネ': 3, 'ノ': -5,
    'ハ': 3, 'バ': 3, 'パ': 3, 'ヒ': 14, 'ビ': 14, 'ピ': 14, 'フ': -6, 'ブ': -6, 'プ': -6,
    'ホ': 4, 'ボ': 4, 'ポ': 4,
    'マ': -1, 'ミ': -16, 'ム': 1, 'メ': -10, 'モ': -7,
    'ャ': -33, 'ヤ': 14, 'ュ': -22, 'ユ': 1, 'ョ': -11, 'ヨ': -10,
    'ラ': 7, 'リ': -9, 'ル': -12, 'レ': -8, 'ロ': -11,
    'ヮ': -32, 'ワ': 14, 'ヰ': -8, 'ヱ': 12, 'ヲ': -13, 'ン': 14,
    'ヴ': 11, 'ヵ': -9, 'ヶ': -30, 'ヷ': -11, 'ヸ': -8, 'ヹ': 12, 'ヺ': -13, 'ヽ': -24, 'ヾ': -24, 'ヿ': 3,
    'ㇰ': -42, 'ㇱ': -15, 'ㇲ': -31, 'ㇳ': -77, 'ㇴ': -29, 'ㇵ': -38, 'ㇶ': -20, 'ㇷ': -38,
    'ㇸ': 52, 'ㇹ': -28, 'ㇺ': 12, 'ㇻ': -24, 'ㇼ': -42, 'ㇽ': -8, 'ㇾ': -27, 'ㇿ': 2,
}

# かなごとの大きさの微調整（PAIRS のかなの倍率に掛ける。書かない字は 1）
KANA_SCALE = {
    'く': 0.995, 'さ': 0.995, 'ざ': 0.995, 'し': 0.995, 'じ': 0.995, 'せ': 1.01, 'ぜ': 1.01,
    'た': 0.995, 'だ': 0.995, 'つ': 0.985, 'づ': 0.985, 'て': 0.995, 'で': 0.985, 'と': 0.99, 'に': 1.025,
    'は': 1.01, 'ば': 1.01, 'ぱ': 1.01, 'め': 1.015, 'も': 1.015,
    'ら': 0.98, 'り': 0.99, 'る': 0.97, 'ろ': 0.97,
}


def target_width(cp):
    """この字の幅（0・半角・全角）。"""
    if cp == 0x00AD:
        return HALF
    if cp in (0x2001, 0x2003):
        return FULL
    if cp in (0x302E, 0x302F):
        return 0
    if unicodedata.category(chr(cp)) in ('Mn', 'Me', 'Cf'):
        return 0
    return FULL if unicodedata.east_asian_width(chr(cp)) in 'WF' else HALF


def is_box(cp):
    return 0x2500 <= cp <= 0x259F       # 罫線とブロック


def is_powerline(cp):
    return 0xE0B0 <= cp <= 0xE0B3       # Powerline の区切りの三角（端末のプロンプトで、色の帯を区切る字）


def scp_mode(cp, t):
    """Source Code Pro の字の入れ方：box（罫線）・line（Powerline の区切り）・mark（結合文字）・text（ほか）。"""
    if is_box(cp):
        return 'box'
    if is_powerline(cp):
        return 'line'
    return 'mark' if t == 0 else 'text'


def is_kanji(cp):
    return 0x4E00 <= cp <= 0x9FFF or 0x3400 <= cp <= 0x4DBF or 0xF900 <= cp <= 0xFAFF or 0x20000 <= cp <= 0x3FFFF


def kana_kind(cp):
    """'hira'（ひらがな）・'kata'（カタカナ）・None。濁点・半濁点（゛゜）と中黒（・）は約物として除く。"""
    if 0x3041 <= cp <= 0x3096 or 0x309D <= cp <= 0x309F:
        return 'hira'
    if 0x30A1 <= cp <= 0x30FA or 0x30FC <= cp <= 0x30FF or 0x31F0 <= cp <= 0x31FF:
        return 'kata'
    return None


def is_letter(cp):
    return unicodedata.category(chr(cp))[0] == 'L'


def place(cp):
    """全角の枠より狭い幅に置くときの寄せ方：始めの括弧は右、終わりの括弧・句読点は左、ほかは真ん中。"""
    c = chr(cp)
    return 'right' if c in OPENING else 'left' if c in LEFT else 'center'


def vert_map(font):
    """縦書きのときに替える字の対応（縦書き用の形がある字だけ）。"""
    out = {}
    gsub = font['GSUB'].table
    for fr in gsub.FeatureList.FeatureRecord:
        if fr.FeatureTag in ('vert', 'vrt2'):
            for li in fr.Feature.LookupListIndex:
                for st in gsub.LookupList.Lookup[li].SubTable:
                    st = getattr(st, 'ExtSubTable', st)
                    out.update(getattr(st, 'mapping', {}))
    return out


def around_center(k, base=1.0):
    """字の枠の真ん中を中心に、k 倍にする行列（base は、元のフォントの 1 em を 1024 にそろえる倍率）。"""
    return (base * k, 0, 0, base * k, HALF * (1 - k), EM_CENTER * (1 - k))


def fit_center(k, b, dy=0):
    """around_center(k) と同じく大きくし、全角の枠（0〜1024）の左右からはみ出すなら、はみ出す分だけ横にずらす行列。
    かなを大きくすると、右端に近い濁点（が・ぜ など）が枠の外に出る。端末では枠の外が切れたり、となりの字に重なったりするので、
    大きさは変えずに、枠の中へ戻す（b は大きくする前の字の範囲。枠より広い字は、ずらしても収まらないので、そのまま）。
    dy が指定された場合は縦方向にずらす（正で上、負で下）。"""
    m = around_center(k)
    if b is None:
        return (m[0], 0, 0, m[3], m[4], m[5] + dy)
    x0, x1 = b[0] * k + m[4], b[2] * k + m[4]
    dx = 0
    if x1 - x0 <= FULL:
        dx = FULL - x1 if x1 > FULL else (-x0 if x0 < 0 else 0)
    return (m[0], 0, 0, m[3], m[4] + dx, m[5] + dy)


def bounds(rec):
    p = BoundsPen(None)
    rec.replay(p)
    return p.bounds


def mix(rec_x, rec_y):
    # 2 つの太さの輪郭（点の並びは同じ）から、横の座標を rec_x、縦の座標を rec_y から取って、1 つの輪郭にする
    out = RecordingPen()
    assert len(rec_x.value) == len(rec_y.value)
    for (op_x, pts_x), (op_y, pts_y) in zip(rec_x.value, rec_y.value):
        assert op_x == op_y and len(pts_x) == len(pts_y)
        out.value.append((op_x, tuple((px[0], py[1]) for px, py in zip(pts_x, pts_y))))
    return out


def tt_glyph(rec, matrix, cubic):
    # 輪郭を、行列で動かして、TrueType の字にする。
    # cubic のとき（Source Code Pro）は、3 次の曲線・反時計回りを、2 次の曲線・時計回りにする
    pen = TTGlyphPen(None)
    inner = Cu2QuPen(pen, max_err=0.5, reverse_direction=True) if cubic else pen
    rec.replay(TransformPen(inner, matrix))
    return pen.glyph()


def drop_features(table, tags):
    # 指定した機能（kern など）を、機能の一覧と、言語ごとの一覧から外す
    if table is None or table.FeatureList is None:
        return
    recs = table.FeatureList.FeatureRecord
    keep = [i for i, r in enumerate(recs) if r.FeatureTag not in tags]
    new_index = {old: new for new, old in enumerate(keep)}
    table.FeatureList.FeatureRecord = [recs[i] for i in keep]
    table.FeatureList.FeatureCount = len(keep)
    for sr in table.ScriptList.ScriptRecord:
        for ls in [sr.Script.DefaultLangSys] + [l.LangSys for l in sr.Script.LangSysRecord]:
            if ls is None:
                continue
            ls.FeatureIndex = [new_index[i] for i in ls.FeatureIndex if i in new_index]
            ls.FeatureCount = len(ls.FeatureIndex)
            if ls.ReqFeatureIndex != 0xFFFF:
                ls.ReqFeatureIndex = new_index.get(ls.ReqFeatureIndex, 0xFFFF)


def keep_kana_ligatures(gsub):
    # liga のうち、か゚ などの半濁点の合字だけを残す（fi などと ！！ などは外す）
    dropped = 0
    for fr in gsub.FeatureList.FeatureRecord:
        if fr.FeatureTag != 'liga':
            continue
        for li in fr.Feature.LookupListIndex:
            for st in gsub.LookupList.Lookup[li].SubTable:
                st = getattr(st, 'ExtSubTable', st)
                for first in list(st.ligatures):
                    kept = [l for l in st.ligatures[first] if l.LigGlyph.endswith('_uni309A')]
                    dropped += len(st.ligatures[first]) - len(kept)
                    if kept:
                        st.ligatures[first] = kept
                    else:
                        del st.ligatures[first]
    return dropped


def set_names(font, weight, family, copyright_, copyright_ja=None):
    name = font['name']
    ribbi = weight in ('Regular', 'Bold')
    legacy_family = family if ribbi else f'{family} {weight}'
    legacy_style = weight if ribbi else 'Regular'
    ps = f'{family}-{weight}'.replace(' ', '')
    # 8〜12 は、元のフォントを作った会社・作者と、そのウェブサイト。このフォントには当てはまらないので消す
    for rec in list(name.names):
        if rec.nameID in (0, 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 16, 17, 18, 21, 22):
            name.names.remove(rec)
    values = {0: copyright_, 1: legacy_family, 2: legacy_style, 3: f'{VERSION};{ps}', 4: f'{family} {weight}',
              5: f'Version {VERSION}', 6: ps, 14: 'https://scripts.sil.org/OFL', 16: family, 17: weight}
    for nid, v in values.items():
        name.setName(v, nid, 3, 1, 0x409)
        name.setName(v, nid, 1, 0, 0)
    if copyright_ja:
        name.setName(copyright_ja, 0, 3, 1, 0x411)
        name.setName('https://scripts.sil.org/OFL', 14, 3, 1, 0x411)
    for rec in name.names:     # 予約された名前が、著作権とライセンスの表示のほかに残っていないかを確かめる
        if rec.nameID in (0, 13, 14):
            continue
        s = rec.toUnicode()
        assert not any(w in s for w in RESERVED), (rec.nameID, s)


class Builder:
    def __init__(self, weight, round_=0.0, inner=0.3, sans=False):
        self.weight, self.round, self.inner, self.sans = weight, round_, inner, sans
        self.shrink = {}       # 字の名前 → 字を縮めて入れた倍率（丸みの半径も、この倍率で小さくする）
        genei_weight, biz_weight, self.scale = PAIRS[weight]
        self.biz = TTFont(BIZ.format(biz_weight))
        self.biz_gs = self.biz.getGlyphSet()
        self.biz_cmap = self.biz.getBestCmap()
        self.biz_base = FULL / self.biz['head'].unitsPerEm     # BIZ UDゴシックの 1 em（2048）を 1024 にそろえる
        path = GENEI.format(genei_weight)
        self.font = TTFont(path)
        self.orig = TTFont(path).getGlyphSet()       # 元の形（書き換えない）
        self.cmap = self.font.getBestCmap()
        if sans:
            # 等幅ではない版：Source Code Pro は使わない。行の高さは源暎エムゴのまま。丸みの半径は、源暎エムゴの英字の縦の線から決める
            self.vcmap = {}
            self.stem = stems.measure(path)[0] * FULL
            self.ascent, self.descent = self.font['hhea'].ascent, self.font['hhea'].descent
            return

        # ── Source Code Pro の大きさと太さを決める ──
        vf = TTFont(SCP_VF)
        self.vcmap = vf.getBestCmap()
        self.scp_ascent, self.scp_descent = vf['hhea'].ascent, vf['hhea'].descent     # Source Code Pro の行の上と下
        self.kx = HALF / 600
        cap = bounds(self.scp_rec_at(vf.getGlyphSet(location={'wght': 400}), ord('H')))[3]
        genei_cap = bounds(self.genei_rec(self.cmap[ord('H')]))[3]
        self.ky = genei_cap / cap
        v_target, h_target = stems.measure(path)        # 源暎エムゴの英字の、縦の線と横の線の太さ
        self.stem = v_target * FULL                      # 縦の線の太さ（フォントの単位）
        em = 1024 / 1000                                # 線の太さは em に対する割合。1 em の大きさの違い（1000 と 1024）を入れる
        self.wght_x = stems.solve(SCP_VF, v_target * em / self.kx, 0)
        self.wght_y = stems.solve(SCP_VF, h_target * em / self.ky, 1)
        self.gs_x = vf.getGlyphSet(location={'wght': self.wght_x})
        self.gs_y = vf.getGlyphSet(location={'wght': self.wght_y})

        # ── 行の高さ：英字が欠けないように、漢字の枠を上下に同じだけ広げる（少なくとも 1.2 em にする） ──
        #    | は、行の外へ長くのびる形なので、高さを決める字から外す（少しはみ出しても読むのに困らない）
        ys = [b for cp in range(0x21, 0x7F) if cp != ord('|') for b in (bounds(self.scp_rec(cp))[1::2])]
        # 下限の 133 は Regular で求めた値。太さで行の高さが変わると、Regular と Bold を混ぜたとき罫線がつながらないので、そろえる
        ext = max(133, max(ys) * self.ky - EM_TOP, EM_BOTTOM - min(ys) * self.ky)
        self.ascent, self.descent = round(EM_TOP + ext), round(EM_BOTTOM - ext)

    def kana_k(self, kind, cp):
        """かなの倍率：PAIRS のかなの倍率に、字ごとの微調整（KANA_SCALE）を掛けたもの。"""
        return self.scale[kind] * KANA_SCALE.get(chr(cp), 1.0)

    # ── 形を読む ──
    def scp_rec_at(self, gs, cp):
        r = RecordingPen()
        gs[self.vcmap[cp]].draw(r)
        return r

    def scp_rec(self, cp):
        return mix(self.scp_rec_at(self.gs_x, cp), self.scp_rec_at(self.gs_y, cp))

    def genei_rec(self, gname):
        r = DecomposingRecordingPen(self.orig)      # 部品を組み合わせた字は、ばらして読む
        self.orig[gname].draw(r)
        return r

    def biz_rec(self, cp):
        r = DecomposingRecordingPen(self.biz_gs)
        self.biz_gs[self.biz_cmap[cp]].draw(r)
        return r

    def biz_rec_1024(self, bname):
        # BIZ UDゴシックの字を、1 em を 1024 にそろえて読む
        r = RecordingPen()
        d = DecomposingRecordingPen(self.biz_gs)
        self.biz_gs[bname].draw(d)
        d.replay(TransformPen(r, (self.biz_base, 0, 0, self.biz_base, 0, 0)))
        return r

    def biz_symbol(self, cp):
        """約物・記号を BIZ UDゴシックの形にする字か。かなとかなに付けて使う字（ー ゝ ゛ など）は、かなと同じ源暎エムゴのまま。"""
        return cp in self.biz_cmap and not is_kanji(cp) and not kana_kind(cp) and cp not in KANA_MARKS

    def biz_full(self, cp):
        """BIZ UDゴシックで、全角の幅に描かれている字か。"""
        return self.biz['hmtx'][self.biz_cmap[cp]][0] == self.biz['head'].unitsPerEm

    # ── 字ごとの作り方 ──
    def plan(self, cp):
        """(作り方, …) を返す。同じ作り方になる字は、1 つの字の形を分け合える。"""
        gname = self.cmap[cp]
        adv = self.font['hmtx'][gname][0]
        if self.sans:
            # 等幅ではない版：漢字と、全角の約物・記号を BIZ UDゴシックに替え、かなの大きさを釣り合わせる。
            # 約物は、源暎エムゴの幅（、。は 2/3、括弧は半分など）のまま置く。字と字の間を変えないため。
            # 英字・ギリシャ文字・キリル文字と、英文で使う記号（‘’“” など。源暎エムゴでは全角より狭い）は元のまま。
            # BIZ UDゴシックで半角の形しかない字（— ‼ ↔ ▶ ♠ など）も元のまま（全角の枠に置くと、短く片寄って見えるため）
            if is_kanji(cp) and cp in self.biz_cmap:
                return ('biz', cp)
            kind = kana_kind(cp)
            dy = KANA_DY.get(chr(cp), 0)
            if kind and adv == FULL and (self.kana_k(kind, cp) != 1 or dy):
                return ('kana', self.kana_k(kind, cp), dy)
            if self.biz_symbol(cp) and cp >= 0x80 and adv > 0 and self.biz_full(cp) and (
                    unicodedata.east_asian_width(chr(cp)) in 'WF' or (adv == FULL and not is_letter(cp))):
                return ('bizp', cp, place(cp))
            return ('keep',)
        t = target_width(cp)
        in_scp = cp in self.vcmap and not (0xFF61 <= cp <= 0xFF9F)
        if 0x20 <= cp < 0x7F or (t == HALF and in_scp):
            return ('scp', cp, scp_mode(cp, t))
        if t == 0 and in_scp:
            return ('scp', cp, 'mark')
        if is_kanji(cp) and cp in self.biz_cmap:
            return ('biz', cp)
        kind = kana_kind(cp)
        dy = KANA_DY.get(chr(cp), 0)
        if kind and t == adv == FULL and (self.kana_k(kind, cp) != 1 or dy):
            return ('kana', self.kana_k(kind, cp), dy)
        if t == FULL and self.biz_symbol(cp) and self.biz_full(cp):      # 全角の約物・記号（、。「」 ！ ＡＢＣ ㈱ など）は、BIZ UDゴシックの形
            return ('bizp', cp, place(cp))
        if t == adv:
            return ('keep',)
        if t == 0:
            return ('mark', 'kana' if cp in (0x3099, 0x309A) else 'other')
        if t == FULL:
            return ('widen', place(cp))
        if is_box(cp):
            return ('gbox',)
        if is_letter(cp):
            return ('fit', 'letter')
        if self.biz_symbol(cp):                    # 半角に縮める記号（① ★ ※ ∈ など）も、BIZ UDゴシックの形から縮める
            return ('fit', 'symbol', cp)
        return ('fit', 'symbol')

    def make(self, plan, gname):
        """(字の形, 幅) を作る。"""
        kind = plan[0]
        if kind == 'scp':
            cp, mode = plan[1], plan[2]
            rec = self.scp_rec(cp)
            if mode == 'box':      # 罫線：Source Code Pro の行の上下（-400〜1000）を、この行の上下にのばす
                sy = (self.ascent - self.descent) / 1400
                return tt_glyph(rec, (self.kx, 0, 0, sy, 0, self.descent + 400 * sy), True), HALF
            if mode == 'line':     # Powerline の区切り：Source Code Pro の行に対する大きさと位置のまま、この行に合わせる
                sy = (self.ascent - self.descent) / (self.scp_ascent - self.scp_descent)
                return tt_glyph(rec, (self.kx, 0, 0, sy, 0, self.descent - self.scp_descent * sy), True), HALF
            dx = 0
            if mode == 'mark':     # 結合文字：前の字（半角）の上に重ねる
                b = bounds(rec)
                dx = -HALF if b and (b[0] + b[2]) / 2 * self.kx > 0 else 0
            return tt_glyph(rec, (self.kx, 0, 0, self.ky, dx, 0), True), (0 if mode == 'mark' else HALF)
        if kind == 'biz':          # BIZ UDゴシックの漢字：1 em をそろえ、枠の真ん中を中心に縮める
            k = self.scale['kanji']
            self.shrink[gname] = k
            return tt_glyph(self.biz_rec(plan[1]), around_center(k, self.biz_base), False), FULL
        adv = self.font['hmtx'][gname][0]
        if kind == 'bizp':         # BIZ UDゴシックの約物・記号：大きさは変えない。
            # 等幅版は全角の枠のまま。等幅ではない版は源暎エムゴの幅にし、始めの括弧は右、終わりの括弧・句読点は左に寄せて置く
            w = adv if self.sans else FULL
            dx = {'right': w - FULL, 'left': 0, 'center': (w - FULL) / 2}[plan[2]]
            return tt_glyph(self.biz_rec_1024(self.biz_cmap[plan[1]]), (1, 0, 0, 1, dx, 0), False), w
        rec = self.biz_rec_1024(self.biz_cmap[plan[2]]) if kind == 'fit' and len(plan) == 3 else self.genei_rec(gname)
        b = bounds(rec)
        if kind == 'kana':         # 源暎エムゴのかな：枠の真ん中を中心に、拡大・縮小し、縦位置を微調整する（はみ出す字は、枠の中へずらす）
            k, dy = plan[1], plan[2]
            self.shrink[gname] = min(1.0, k)
            return tt_glyph(rec, fit_center(k, b, dy), False), FULL
        if kind == 'widen':
            if b is None:
                return tt_glyph(rec, (1, 0, 0, 1, 0, 0), False), FULL
            dx = {'right': FULL - adv, 'left': 0, 'center': (FULL - b[0] - b[2]) / 2}[plan[1]]
            return tt_glyph(rec, (1, 0, 0, 1, dx, 0), False), FULL
        if kind == 'gbox':         # 源暎エムゴにしかない罫線：横を半分にし、上下を行の高さにのばす
            self.shrink[gname] = 0.5
            sy = (self.ascent - self.descent) / (EM_TOP - EM_BOTTOM)
            return tt_glyph(rec, (0.5, 0, 0, sy, 0, self.descent - EM_BOTTOM * sy), False), HALF
        if kind == 'mark':
            if b is None:
                return tt_glyph(rec, (1, 0, 0, 1, 0, 0), False), 0
            if plan[1] == 'kana':  # 半濁点・濁点：か゚ の合字と同じく、前のかなの右上に置く（合字も、かなと同じ倍率で大きくする）
                lb = bounds(self.genei_rec('uni304B_uni309A'))
                m = fit_center(self.kana_k('hira', 0x304B), lb)
                lig = lb[2] * m[0] + m[4] - FULL
                return tt_glyph(rec, (1, 0, 0, 1, lig - b[2], 0), False), 0
            s = min(1, (HALF - 2 * MARGIN) / (b[2] - b[0]))     # ほかの結合文字：前の字（半角）の真ん中の上に置く
            self.shrink[gname] = s
            cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
            return tt_glyph(rec, (s, 0, 0, s, -HALF / 2 - cx * s, cy - cy * s), False), 0
        if kind == 'fit':          # 源暎エムゴの字を、半角の枠に入れ直す
            if b is None:
                return tt_glyph(rec, (1, 0, 0, 1, 0, 0), False), HALF
            w = b[2] - b[0]
            room = HALF - 2 * MARGIN
            cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
            if w <= room:          # 入るなら、形はそのまま、真ん中に置く
                return tt_glyph(rec, (1, 0, 0, 1, HALF / 2 - cx, 0), False), HALF
            s = room / w
            self.shrink[gname] = s
            if plan[1] == 'letter':   # 文字は、横だけ縮める（高さを、ほかの文字とそろえるため）
                return tt_glyph(rec, (s, 0, 0, 1, HALF / 2 - cx * s, 0), False), HALF
            # 記号は、縦を、横の STRETCH 倍まで縮めずに残す（縦横を同じだけ縮めると、① ★ ※ が小さすぎて読めないため）。
            # ○ は少し縦長になるが、読みやすさを先にする。縮めた倍率（丸みの半径に使う）は、縦と横の小さいほう。
            sy = min(1, s * STRETCH)
            return tt_glyph(rec, (s, 0, 0, sy, HALF / 2 - cx * s, cy - cy * sy), False), HALF
        raise ValueError(plan)

    def vertical_metrics(self, vmtx, src, g):
        # 縦書きの送り（そのまま）と、字の上の空き（字の上の端が動いた分だけ変える）
        va, tsb = vmtx[src]
        ob = bounds(self.genei_rec(src))
        if ob is None or not g.numberOfContours:
            return va, tsb
        return va, round(tsb + ob[3] - g.yMax)

    def round_all(self):
        font = self.font
        glyf, hmtx = font['glyf'], font['hmtx']
        gs = font.getGlyphSet()
        radius = self.stem * self.round
        inner = radius * self.inner
        new = {}
        for gname in font.getGlyphOrder():
            g = glyf[gname]
            if not g.numberOfContours:
                continue
            adv = hmtx[gname][0]
            g.recalcBounds(glyf)
            span_x = adv > 0 and g.xMin <= rounding.EDGE and g.xMax >= adv - rounding.EDGE
            span_y = g.yMin <= self.descent + rounding.EDGE and g.yMax >= self.ascent - rounding.EDGE

            def keep(p, adv=adv, span_x=span_x, span_y=span_y):
                # となりの字・上下の行とつながる字の、枠の端（とその外）にある角は丸めない
                return ((span_x and (p[0] <= rounding.EDGE or p[0] >= adv - rounding.EDGE))
                        or (span_y and (p[1] <= self.descent + rounding.EDGE or p[1] >= self.ascent - rounding.EDGE)))
            k = self.shrink.get(gname, 1.0)
            contours, filled_left = rounding.round_path(rounding.to_skia(gs[gname].draw), radius * k, inner * k, keep)
            new[gname] = rounding.to_tt_glyph(contours, filled_left)
        for gname, g in new.items():      # すべて丸め終えてから入れ替える（部品を使う字が、丸めた部品を読まないように）
            glyf[gname] = g
            g.recalcBounds(glyf)
            hmtx[gname] = (hmtx[gname][0], g.xMin if g.numberOfContours else 0)
        self.rounded = len(new)

    def build(self):
        self.rounded = 0
        font = self.font
        glyf, hmtx = font['glyf'], font['hmtx']
        vmtx = font['vmtx'] if 'vmtx' in font else None

        # 字ごとに作り方を決める。1 つの形を、作り方の違う字で分け合っていたら、形を分ける
        # 作り方は、字を書き換える前に 1 度だけ決める（書き換えた後の幅で決め直すと、違う答えになる字があるため）
        plans = {cp: self.plan(cp) for cp in self.cmap}
        by_glyph = {}
        for cp, gname in sorted(self.cmap.items()):
            by_glyph.setdefault(gname, []).append(cp)
        work = {}            # 新しい字の名前 → (作り方, 元の字の名前)
        remap = {}           # 字のコード → 新しい字の名前（分けたときだけ）
        for gname, cps in by_glyph.items():
            seen = {}
            for cp in cps:
                p = plans[cp]
                if p in seen:
                    continue
                new = gname if not seen else f'{gname}.u{cp:04X}'
                seen[p] = new
                if new != gname:
                    remap[cp] = new
                if p != ('keep',):
                    work[new] = (p, gname)
            for cp in cps:
                p = plans[cp]
                if seen[p] != gname:
                    remap[cp] = seen[p]

        changed = set()
        order = font.getGlyphOrder()
        added = [n for n in work if n not in glyf]
        if added:
            font.setGlyphOrder(order + added)
        for new, (p, src) in work.items():
            g, adv = self.make(p, src)
            if src in self.shrink and new != src:
                self.shrink[new] = self.shrink.pop(src)
            glyf[new] = g
            g.recalcBounds(glyf)
            hmtx[new] = (adv, g.xMin if g.numberOfContours else 0)
            if vmtx is not None:
                vmtx[new] = self.vertical_metrics(vmtx, src, g)
            changed.add(new)

        # か゚ などの半濁点の合字も、かなと同じ倍率・縦位置で拡大・縮小する
        for gname in font.getGlyphOrder():
            if gname.endswith('_uni309A') and gname.startswith('uni'):
                base_cp = int(gname[3:7], 16)
                kind = kana_kind(base_cp)
                dy = KANA_DY.get(chr(base_cp), 0)
                k = kind and self.kana_k(kind, base_cp)
                if kind and (k != 1 or dy):
                    rec = self.genei_rec(gname)
                    g = tt_glyph(rec, fit_center(k, bounds(rec), dy), False)
                    self.shrink[gname] = min(1.0, k)
                    glyf[gname] = g
                    g.recalcBounds(glyf)
                    hmtx[gname] = (hmtx[gname][0], g.xMin)
                    if vmtx is not None:
                        vmtx[gname] = self.vertical_metrics(vmtx, gname, g)
                    changed.add(gname)

        # 縦書き用の形（、。「」 などを縦に組むときに替わる字）も、BIZ UDゴシックに替えた字は BIZ UDゴシックにそろえる。
        # BIZ UDゴシックに縦書き用の形がない字（ａ〜ｚ・—・↔ など）は、源暎エムゴの縦書き用の形のまま（回した形などを、そのまま使う）
        genei_vert, biz_vert = vert_map(font), vert_map(self.biz)
        self.vert = 0
        for cp, gname in sorted(self.cmap.items()):
            p = plans[cp]
            if not (p[0] == 'bizp' or (p[0] == 'fit' and len(p) == 3)):
                continue
            v, bv = genei_vert.get(gname), biz_vert.get(self.biz_cmap[cp])
            if v is None or bv is None or v in changed:
                continue
            assert cp not in remap and v not in self.cmap.values(), (cp, v)    # 分けた字や、ほかの字のコードが指す字は、ここでは替えない
            g = tt_glyph(self.biz_rec_1024(bv), (1, 0, 0, 1, 0, 0), False)
            glyf[v] = g
            g.recalcBounds(glyf)
            hmtx[v] = (hmtx[v][0], g.xMin if g.numberOfContours else 0)
            if vmtx is not None:
                vmtx[v] = self.vertical_metrics(vmtx, v, g)
            changed.add(v)
            self.vert += 1
        for t in font['cmap'].tables:
            if t.isUnicode():
                for cp, n in remap.items():
                    if cp in t.cmap:
                        t.cmap[cp] = n

        # Source Code Pro にだけある、半角か幅 0 の字（₹ ₽ ᵃ ⌜ ▸ など）を足す。
        # 足さないと、その字だけ別のフォントで描かれ、幅がそろわなくなる。全角になる字（絵文字など）は足さない
        self.added = []
        for cp in sorted(set(self.vcmap) - set(self.cmap)):
            t = target_width(cp)
            if t == FULL:
                continue
            new = f'scp.u{cp:04X}'
            g, adv = self.make(('scp', cp, scp_mode(cp, t)), None)
            font.setGlyphOrder(font.getGlyphOrder() + [new])
            glyf[new] = g
            g.recalcBounds(glyf)
            hmtx[new] = (adv, g.xMin if g.numberOfContours else 0)
            if vmtx is not None:
                vmtx[new] = (FULL, EM_TOP - g.yMax if g.numberOfContours else 0)
            for t_ in font['cmap'].tables:
                if t_.isUnicode() and (cp <= 0xFFFF or t_.format in (12, 13)):
                    t_.cmap[cp] = new
            self.added.append(cp)
        # BIZ UDゴシックにだけある漢字も足す
        for cp in sorted(set(self.biz_cmap) - set(self.cmap)):
            if not is_kanji(cp):
                continue
            new = f'biz.u{cp:04X}'
            k = self.scale['kanji']
            g = tt_glyph(self.biz_rec(cp), around_center(k, self.biz_base), False)
            self.shrink[new] = k
            font.setGlyphOrder(font.getGlyphOrder() + [new])
            glyf[new] = g
            g.recalcBounds(glyf)
            hmtx[new] = (FULL, g.xMin if g.numberOfContours else 0)
            if vmtx is not None:
                vmtx[new] = (FULL, EM_TOP - g.yMax if g.numberOfContours else 0)
            for t_ in font['cmap'].tables:
                if t_.isUnicode() and (cp <= 0xFFFF or t_.format in (12, 13)):
                    t_.cmap[cp] = new
            self.added.append(cp)

        # 変えた字を部品として使っている、ほかの字は、元の形でばらしておく（形が変わらないように）
        for gname in list(glyf.keys()):
            g = glyf[gname]
            if gname not in changed and g.isComposite() and any(c.glyphName in changed for c in g.components):
                glyf[gname] = tt_glyph(self.genei_rec(gname), (1, 0, 0, 1, 0, 0), False)
                glyf[gname].recalcBounds(glyf)

        # ── 等幅を崩す仕組みを外す（等幅ではない版では、字詰めも合字も元のまま残す） ──
        self.dropped = 0
        if not self.sans:
            drop_features(font['GPOS'].table, {'kern', 'mark', 'mkmk'})
            self.dropped = keep_kana_ligatures(font['GSUB'].table)
            if 'kern' in font:
                del font['kern']

        # ── ヒンティングを外す ──
        for gname in glyf.keys():
            glyf[gname].removeHinting()
        for tag in ('fpgm', 'prep', 'cvt ', 'hdmx', 'LTSH', 'VDMX'):
            if tag in font:
                del font[tag]
        font['gasp'].gaspRange = {0xFFFF: 0x000A}         # どの大きさでも、なめらかに描く

        # ── 角を丸める ──
        if self.round:
            self.round_all()

        # ── 行の高さ（等幅ではない版は、源暎エムゴのまま） ──
        hhea, os2 = font['hhea'], font['OS/2']
        if not self.sans:
            hhea.ascent, hhea.descent, hhea.lineGap = self.ascent, self.descent, 0
            os2.sTypoAscender, os2.sTypoDescender = EM_TOP, EM_BOTTOM          # 漢字の枠（日本語のフォントの習わし）
            os2.sTypoLineGap = (self.ascent - self.descent) - (EM_TOP - EM_BOTTOM)
            # Windows は、この値を行の高さに使う。ほかの OS と同じ高さにし、Regular と Bold でもそろえる（罫線がつながるように）。
            # 行からはみ出す字（アクセントを重ねた大文字など）は、古い描き方（GDI）では端が切れる。Source Code Pro も同じ作り。
            os2.usWinAscent, os2.usWinDescent = self.ascent, -self.descent

        # ── 名前と、等幅の印 ──
        r_tag = f'R{round(self.round * 100):02d}'
        genei_en = font['name'].getName(0, 3, 1, 0x409).toUnicode()
        genei_ja = font['name'].getName(0, 3, 1, 0x411).toUnicode()
        extra = [self.biz['name'].getDebugName(0)]
        if self.sans:
            family = f'{SANS} {r_tag}'
        else:
            # 丸めの強さごとに別の名前にして、並べて入れられるようにする（例：Tsubura Mono R40）
            family = f'{FAMILY} {r_tag}'
            extra.append(TTFont(SCP_VF)['name'].getDebugName(0))
        copyright_ = ' | '.join([AUTHOR, genei_en, *extra])
        copyright_ja = ' | '.join([AUTHOR, genei_ja, *extra])
        set_names(font, self.weight, family, copyright_, copyright_ja)
        # 太さの印。Bold は源暎エムゴ Medium から作るので、元の印（太さ 500）のままだと、アプリに Medium と伝わってしまう
        bold = self.weight == 'Bold'
        os2.usWeightClass = 700 if bold else 400
        os2.fsSelection = (os2.fsSelection & ~0b1100001) | (1 << 5 if bold else 1 << 6)   # 5 番目が Bold、6 番目が Regular の印
        font['head'].macStyle = (font['head'].macStyle & ~0b11) | (1 if bold else 0)    # Mac 用の Bold の印
        os2.panose.bWeight = 8 if bold else 5                                           # PANOSE の太さ（8＝Bold、5＝Book）
        if not self.sans:
            font['post'].isFixedPitch = 1
            os2.panose.bProportion = 9                         # 9＝等幅
            os2.xAvgCharWidth = HALF
        font['head'].fontRevision = float(VERSION)
        os2.achVendID = 'NONE'                             # 作った会社の印（元の作者の印を残さない。決まった印がないときの書き方）

        os.makedirs(OUT, exist_ok=True)
        stem = f'{(SANS if self.sans else FAMILY).replace(" ", "")}-{r_tag}'
        path = os.path.join(OUT, f'{stem}-{self.weight}.ttf')      # 例：TsuburaMono-R40-Regular.ttf
        font.save(path)
        kinds = {}
        for p, _ in work.values():
            k = p[0] + ('-' + str(p[-1]) if p[0] in ('scp', 'widen', 'mark') else '-' + p[1] + ('-biz' if len(p) == 3 else '') if p[0] == 'fit' else '')
            kinds[k] = kinds.get(k, 0) + 1
        latin = '英字 源暎エムゴのまま' if self.sans else f'英字 wght 横 {self.wght_x}・縦 {self.wght_y}  縦の倍率 {self.ky:.3f}'
        print(f'{os.path.basename(path)}  {latin}  '
              f'行 {self.ascent}/{self.descent}  丸めた字 {self.rounded}（半径 {self.stem * self.round:.0f}）  外した合字 {self.dropped}  縦書きの形を替えた字 {self.vert}  足した字 {len(self.added)}  分けた字 {len(remap)}  作り直した字 {kinds}')
        return path


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--weight', default='Regular', choices=list(PAIRS))
    ap.add_argument('--sans', action='store_true', help='等幅ではない版（Tsubura Sans）を作る。英字は源暎エムゴのまま')
    ap.add_argument('--round', type=float, default=0.0, help='丸みの半径（縦の線の太さに対する割合）。0 なら丸めない')
    ap.add_argument('--inner', type=float, default=0.3, help='へこんだ角の丸みの半径（外向きの角の半径に対する割合）')
    a = ap.parse_args()
    Builder(a.weight, a.round, a.inner, a.sans).build()
