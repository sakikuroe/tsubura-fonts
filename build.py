# 源暎エムゴ v2 を元に、英字を Source Code Pro に替えた、等幅のフォントを作る（試作。角はまだ丸めない）。
#
# やること
#   1. 源暎エムゴ v2 を読む（漢字とかなは、そのまま使う）。
#   2. 英数字と記号（ASCII の 95 字）を、Source Code Pro の形に差し替え、幅を半角（0.5 em）にする。
#      ・Source Code Pro の英字は 0.6 em の幅で描かれているので、横は 0.5/0.6 倍に縮める。
#      ・縦の大きさは、試すやり方（--latin）で変える。
#          tall   ：大文字の高さを源暎エムゴの英字にそろえる。線の太さは、縦の線と横の線を別々に合わせる。
#          tall1  ：大文字の高さは tall と同じ。線の太さは 1 つの太さで合わせる（縦の線だけが合う）。
#          small  ：縦も横と同じ倍率で縮める（形はそのまま、字が小さくなる）。
#      ・線の太さ：Source Code Pro の「太さを変えられる版」を使い、
#        横の座標（縦の線の太さを決める）と、縦の座標（横の線の太さを決める）を、別の太さから取る。
#        縮めたり伸ばしたりしたあとの線の太さが、源暎エムゴの英字の線の太さと同じになるように、太さを選ぶ。
#   3. 狭くしてある約物（、。「」（）など）を、全角（1 em）の枠の中に置き直す。
#   4. 等幅を崩す仕組みを外す：字の間を詰める指示（kern）、fi などの合字と ！！ などの組文字。
#      か゚ などの半濁点の合字は、幅が崩れないので残す。
#   5. 小さい大きさでくっきり出すための指示（ヒンティング）を外す（輪郭を変えると合わなくなるため）。
#   6. 名前を付け直す（元のフォントの予約された名前「源暎」「GenEi」「Source」は使わない）。著作権の表示は引き継ぐ。
#
# 使い方：uv run python -I build.py --weight Regular --latin tall
import argparse
import os
import sys

from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tools'))
import stems  # noqa: E402

GENEI = os.path.expanduser('~/.local/share/fonts/genei-m-gothic/GenEiMGothic2-{}.ttf')
SCP_VF = '/usr/share/fonts/adobe-source-code-pro/SourceCodeVF-Upright.otf'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
HALF, FULL = 512, 1024
FAMILY = 'Rounded Mono Trial'   # 仮の名前

# 全角の枠の右に寄せる約物（始めの括弧）。ほかの狭い約物は左に寄せる（終わりの括弧と、、。）。
OPENING = '〈《「『【〔〖〘〚〝（｟'
CENTER = '゠'
NARROW = '、。〈〉《》「」『』【】〔〕〖〗〘〙〚〛〝〞〟゠（）｟｠'


def top_of(glyphset, name):
    pen = BoundsPen(glyphset)
    glyphset[name].draw(pen)
    return pen.bounds[3]


def mix(rec_x, rec_y):
    # 2 つの太さの輪郭（点の並びは同じ）から、横の座標を rec_x、縦の座標を rec_y から取って、1 つの輪郭にする
    out = RecordingPen()
    assert len(rec_x.value) == len(rec_y.value)
    for (op_x, pts_x), (op_y, pts_y) in zip(rec_x.value, rec_y.value):
        assert op_x == op_y and len(pts_x) == len(pts_y)
        out.value.append((op_x, tuple((px[0], py[1]) for px, py in zip(pts_x, pts_y))))
    return out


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
        langs = [sr.Script.DefaultLangSys] + [l.LangSys for l in sr.Script.LangSysRecord]
        for ls in langs:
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


def set_names(font, weight, latin):
    name = font['name']
    family = f'{FAMILY} {latin}'
    ribbi = weight in ('Regular', 'Bold')
    legacy_family = family if ribbi else f'{family} {weight}'
    legacy_style = weight if ribbi else 'Regular'
    ps = f'{family}-{weight}'.replace(' ', '')
    scp_copyright = TTFont(SCP_VF)['name'].getDebugName(0)
    copyright_ = name.getDebugName(0) + ' | ' + scp_copyright
    for rec in list(name.names):
        if rec.nameID in (0, 1, 2, 3, 4, 6, 16, 17, 18, 21, 22):
            name.names.remove(rec)
    values = {0: copyright_, 1: legacy_family, 2: legacy_style, 3: f'0.001;{ps}', 4: f'{family} {weight}', 6: ps,
              16: family, 17: weight}
    for nid, v in values.items():
        name.setName(v, nid, 3, 1, 0x409)
        name.setName(v, nid, 1, 0, 0)
    # 予約された名前が、著作権とライセンスの表示のほかに残っていないかを確かめる
    for rec in name.names:
        if rec.nameID in (0, 13, 14):
            continue
        s = rec.toUnicode()
        assert not any(w in s for w in ('GenEi', '源暎', 'Source')), (rec.nameID, s)


def build(weight, latin):
    font = TTFont(GENEI.format(weight))
    glyf, hmtx, cmap = font['glyf'], font['hmtx'], font.getBestCmap()
    gs = font.getGlyphSet()
    genei_path = GENEI.format(weight)

    # ── 英字の大きさと太さを決める ──
    vf = TTFont(SCP_VF)
    vcmap = vf.getBestCmap()
    kx = HALF / 600                                   # Source Code Pro の 1 字の幅（600）を、半角（512）にする
    scp_cap = top_of(vf.getGlyphSet(location={'wght': 400}), vcmap[ord('H')])
    genei_cap = top_of(gs, cmap[ord('H')])
    ky = kx if latin == 'small' else genei_cap / scp_cap
    v_target, h_target = stems.measure(genei_path)     # 源暎エムゴの英字の、縦の線と横の線の太さ
    # 線の太さは em に対する割合。Source Code Pro の 1 em は 1000、源暎エムゴは 1024 なので、その違いも入れる
    em = 1024 / 1000
    wght_x = stems.solve(SCP_VF, v_target * em / kx, 0)
    wght_y = wght_x if latin == 'tall1' else stems.solve(SCP_VF, h_target * em / ky, 1)
    gs_x = vf.getGlyphSet(location={'wght': wght_x})
    gs_y = vf.getGlyphSet(location={'wght': wght_y})

    # ── 英字を差し替える ──
    for cp in range(0x20, 0x7F):
        rec_x, rec_y = RecordingPen(), RecordingPen()
        gs_x[vcmap[cp]].draw(rec_x)
        gs_y[vcmap[cp]].draw(rec_y)
        tt = TTGlyphPen(None)
        # PostScript の輪郭（3 次の曲線、反時計回り）を、TrueType の輪郭（2 次の曲線、時計回り）にする
        mix(rec_x, rec_y).replay(TransformPen(Cu2QuPen(tt, max_err=0.5, reverse_direction=True), (kx, 0, 0, ky, 0, 0)))
        g = tt.glyph()
        gname = cmap[cp]
        glyf[gname] = g
        g.recalcBounds(glyf)
        hmtx[gname] = (HALF, getattr(g, 'xMin', 0) if g.numberOfContours else 0)

    # ── 狭い約物を、全角の枠に置き直す ──
    for ch in NARROW:
        gname = cmap[ord(ch)]
        adv, lsb = hmtx[gname]
        if adv == FULL:
            continue
        dx = FULL - adv if ch in OPENING else (FULL - adv) // 2 if ch in CENTER else 0
        g = glyf[gname]
        if g.isComposite():
            for c in g.components:
                c.x += dx
        elif g.numberOfContours:
            g.coordinates.translate((dx, 0))
        g.recalcBounds(glyf)
        hmtx[gname] = (FULL, lsb + dx)

    # ── 等幅を崩す仕組みを外す ──
    drop_features(font['GPOS'].table, {'kern'})
    dropped = keep_kana_ligatures(font['GSUB'].table)
    if 'kern' in font:
        del font['kern']

    # ── ヒンティングを外す ──
    for gname in glyf.keys():
        glyf[gname].removeHinting()
    for tag in ('fpgm', 'prep', 'cvt ', 'hdmx', 'LTSH', 'VDMX'):
        if tag in font:
            del font[tag]
    font['gasp'].gaspRange = {0xFFFF: 0x000A}         # どの大きさでも、なめらかに描く

    # ── 名前と、等幅の印 ──
    set_names(font, weight, latin)
    font['post'].isFixedPitch = 1
    font['OS/2'].panose.bProportion = 9                # 9＝等幅
    font['OS/2'].xAvgCharWidth = HALF
    font['head'].fontRevision = 0.001

    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f'{FAMILY.replace(" ", "")}-{latin}-{weight}.ttf')
    font.save(path)

    # ── 確かめる ──
    font = TTFont(path)
    hm, cm = font['hmtx'], font.getBestCmap()
    widths = {}
    for cp, gname in cm.items():
        widths.setdefault(hm[gname][0], []).append(cp)
    odd = {w: len(v) for w, v in widths.items() if w not in (HALF, FULL)}
    print(f'{os.path.basename(path)}  英字の太さ wght 横の座標 {wght_x}・縦の座標 {wght_y}  縦の倍率 {ky:.3f}  '
          f'外した合字 {dropped}  半角でも全角でもない字 {sum(odd.values())}')
    return path


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--weight', default='Regular', choices=['Regular', 'Medium', 'Bold'])
    ap.add_argument('--latin', default='tall', choices=['tall', 'tall1', 'small'])
    a = ap.parse_args()
    build(a.weight, a.latin)
