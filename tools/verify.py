# 作ったフォントが、決まりのとおりになっているかを確かめる。
# どのフォントでも確かめること
#   1. 名前：元のフォントの予約された名前と商標が残っていないか。著作権の表示が、このフォントの表示から始まるか。
#      元のフォントの作者を指す情報（作った会社の印、ウェブサイト）が残っていないか。
#   2. かな（か゚ などの合字も）が、全角の枠の左右からはみ出していないか（端末では、枠の外が切れたり、となりの字に重なったりする）。
#      ほかの全角の字のはみ出しは知らせるだけ（〰 ◤ など、元のフォントでも枠の端まで描いている字がある）。
#   3. 版の番号が、build.VERSION と同じか。
#   4. 太さの印（太さの数・Bold と Regular の印）が、名前の太さ（Regular・Bold）と合っているか。
# 等幅版（Tsubura Mono）で確かめること
#   5. すべての字を、1 字ずつ HarfBuzz（ブラウザーなどと同じ、字を並べる仕組み）で並べ、幅が決まり（build.target_width）のとおりか。
#   6. 合字や結合文字が入った並びでも、幅の合計が、字ごとの幅の合計と同じか（等幅が崩れないか）。
#   7. 罫線が、枠の左右と、行の上下の端まで届いているか（となりの字や、上下の行とつながるか）。
#      Powerline の区切りの三角が、行の上下に届き、はみ出しすぎていないか。
#   8. 等幅の印があるか。Windows が使う行の高さ（usWin）が、ほかの OS の行の高さ（hhea）と同じか。
#      等幅版どうしで、行の高さが同じか（Regular と Bold を混ぜても罫線がつながるように）。
#   9. 半角の字が、半角の枠からはみ出していないか（はみ出しは知らせるだけ。失敗にはしない）。
# 等幅ではない版（Tsubura Sans）で確かめること
#   10. 行の高さ（hhea・typo・win）が、元の源暎エムゴと同じか。等幅の印がないか。
# 使い方：uv run python tools/verify.py out/*.ttf
import os
import sys

import uharfbuzz as hb
from fontTools.ttLib import TTFont

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from build import AUTHOR, FULL, GENEI, HALF, PAIRS, RESERVED, VERSION, kana_kind, target_width  # noqa: E402

SEQUENCES = [
    'office ffi fl ff',                     # fi などの合字が外れているか
    '！！ ！？ ？！ ！！！ ！・',               # ！！ などの組文字が外れているか
    'か゚き゚く゚け゚こ゚ カ゚ セ゚ ト゚',           # 半濁点の合字（残す）
    'é ạ ȫ й',  # 結合文字
    'fn order_can_be_canceled() -> Result<(), Error> { // 出荷待ちなら取り消せる',
    '「わかりやすさ」（読みやすさ）、。〈〉《》【】',
    '┌──┬──┐│あ│ab│└──┴──┘ ▀▄█░▒▓ ○※→αДé①',
]
# 太さ → (太さの数, fsSelection の印, macStyle の印)。fsSelection は 5 番目が Bold、6 番目が Regular の印
STYLE = {'Regular': (400, 1 << 6, 0), 'Bold': (700, 1 << 5, 1)}


def advances(face_font, text):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    buf.language = 'ja'
    hb.shape(face_font, buf, {})
    return sum(p.x_advance for p in buf.glyph_positions)


def check_common(font, errors, notes):
    name = font['name']
    # 1. 名前
    for rec in name.names:
        if rec.nameID not in (0, 13, 14) and any(w in rec.toUnicode() for w in RESERVED):
            errors.append(f'予約された名前が残っている：name {rec.nameID} {rec.toUnicode()}')
    c_recs = [rec for rec in name.names if rec.nameID == 0]
    if not c_recs or any(not rec.toUnicode().startswith(AUTHOR) for rec in c_recs):
        errors.append(f'著作権の表示が、このフォントの表示から始まっていない：{(name.getDebugName(0) or "")[:60]}')
    c_ja = name.getName(0, 3, 1, 0x411)
    if not c_ja or '源暎' not in c_ja.toUnicode():
        errors.append('日本語の著作権の表示（name 0, lang 0x411）に元の予約された名前（源暎）がない')
    if any(rec.toUnicode() != 'https://scripts.sil.org/OFL' for rec in name.names if rec.nameID == 14):
        errors.append(f'ライセンスの URL（name 14）が https://scripts.sil.org/OFL になっていない：{name.getDebugName(14)}')
    left = sorted({rec.nameID for rec in name.names if 8 <= rec.nameID <= 12})
    if left or font['OS/2'].achVendID != 'NONE':
        errors.append(f'元の作者を指す情報が残っている：name {left} achVendID {font["OS/2"].achVendID}')
    # 2. 全角の枠からのはみ出し
    glyf, hmtx = font['glyf'], font['hmtx']
    kana = {n for cp, n in font.getBestCmap().items() if kana_kind(cp)} | {n for n in font.getGlyphOrder() if n.endswith('_uni309A')}
    over_kana, over_other = [], []
    for n in font.getGlyphOrder():
        g = glyf[n]
        if hmtx[n][0] == FULL and g.numberOfContours and (g.xMin < 0 or g.xMax > FULL):
            (over_kana if n in kana else over_other).append(f'{n}({g.xMin}〜{g.xMax})')
    if over_kana:
        errors.append(f'全角の枠の左右からはみ出すかな {len(over_kana)}: ' + ' '.join(over_kana[:20]))
    if over_other:
        notes.append(f'全角の枠の左右から少しはみ出す字 {len(over_other)}: ' + ' '.join(over_other[:12]))
    # 3. 版の番号
    if name.getDebugName(5) != f'Version {VERSION}' or abs(font['head'].fontRevision - float(VERSION)) > 0.0005:
        errors.append(f'版の番号が違う：name 5 {name.getDebugName(5)}、head {font["head"].fontRevision:.4f}（正しくは {VERSION}）')
    # 4. 太さの印
    weight = name.getDebugName(2)
    if weight not in STYLE:
        errors.append(f'太さの名前が Regular でも Bold でもない：{weight}')
        return weight
    want_class, want_bit, want_mac = STYLE[weight]
    os2 = font['OS/2']
    if (os2.usWeightClass, os2.fsSelection & 0b1100001, font['head'].macStyle & 0b11) != (want_class, want_bit, want_mac):
        errors.append(f'太さの印が {weight} と合わない：太さ {os2.usWeightClass}、fsSelection {os2.fsSelection:#x}、macStyle {font["head"].macStyle}')
    return weight


def check_mono(path, font, errors, notes):
    cmap, hmtx, glyf = font.getBestCmap(), font['hmtx'], font['glyf']
    hbf = hb.Font(hb.Face(open(path, 'rb').read()))

    # 5. 1 字ずつ。ただし次の字は、HarfBuzz の並べ方の都合で幅が変わるので、フォントに書いた幅で確かめる
    #    ・ソフトハイフン（U+00AD）：行の途中では見えない字として、幅 0 で並べられる
    #    ・ハングルの声調記号（U+302E・U+302F）：前に字がないと、点線の丸（◌）が足される
    by_hmtx = {0x00AD, 0x302E, 0x302F}
    bad = [(cp, hmtx[cmap[cp]][0] if cp in by_hmtx else advances(hbf, chr(cp)), target_width(cp)) for cp in cmap]
    bad = [b for b in bad if b[1] != b[2]]
    if bad:
        errors.append(f'幅が決まりと違う字 {len(bad)}: ' + ' '.join(f'U+{c:04X}({a}≠{t})' for c, a, t in bad[:20]))

    # 6. 並び
    for s in SEQUENCES:
        want = sum(target_width(ord(c)) for c in s)
        got = advances(hbf, s)
        if got != want:
            errors.append(f'並べた幅が違う：{s!r} {got}≠{want}')

    # 7. 罫線と、Powerline の区切り
    asc, desc = font['hhea'].ascent, font['hhea'].descent
    h, v = glyf[cmap[0x2500]], glyf[cmap[0x2502]]
    if not (h.xMin <= 0 and h.xMax >= HALF):
        errors.append(f'─ が枠の左右に届いていない：{h.xMin}〜{h.xMax}')
    if not (v.yMin <= desc and v.yMax >= asc):
        errors.append(f'│ が行の上下に届いていない：{v.yMin}〜{v.yMax}（行 {desc}〜{asc}）')
    for cp in (0xE0B0, 0xE0B2):
        g = glyf[cmap[cp]]
        limit = (asc - desc) * 0.1
        if not (desc - limit < g.yMin <= desc and asc <= g.yMax < asc + limit):
            errors.append(f'U+{cp:04X} が行の上下に合っていない：{g.yMin}〜{g.yMax}（行 {desc}〜{asc}）')

    # 8. 等幅の印と、Windows の行の高さ
    if not font['post'].isFixedPitch:
        errors.append('等幅の印（post.isFixedPitch）がない')
    os2 = font['OS/2']
    if (os2.usWinAscent, -os2.usWinDescent) != (asc, desc):
        errors.append(f'Windows の行の高さ（usWin {os2.usWinAscent}/{-os2.usWinDescent}）が、行の高さ（{asc}/{desc}）と違う')

    # 9. はみ出し（罫線・結合文字・全角は除く）
    over = []
    for cp, gname in cmap.items():
        g = glyf[gname]
        if hmtx[gname][0] == HALF and g.numberOfContours and not (0x2500 <= cp <= 0x259F):
            if g.xMin < -8 or g.xMax > HALF + 8:
                over.append(chr(cp))
    if over:
        notes.append(f'半角の枠から少しはみ出す字 {len(over)}: {"".join(over[:60])}')


def check_sans(font, weight, errors):
    # 10. 行の高さは、元の源暎エムゴのまま。等幅の印はない
    if weight in PAIRS:
        genei = TTFont(GENEI.format(PAIRS[weight][0]))
        def metrics(f):
            h, o = f['hhea'], f['OS/2']
            return (h.ascent, h.descent, h.lineGap, o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap, o.usWinAscent, o.usWinDescent)
        if metrics(font) != metrics(genei):
            errors.append(f'行の高さが源暎エムゴと違う：{metrics(font)} ≠ {metrics(genei)}')
    if font['post'].isFixedPitch:
        errors.append('等幅ではない版に、等幅の印（post.isFixedPitch）がある')


def check(path, mono_lines):
    errors, notes = [], []
    font = TTFont(path)
    weight = check_common(font, errors, notes)
    mono = 'Mono' in font['name'].getDebugName(1)
    if mono:
        check_mono(path, font, errors, notes)
        mono_lines.add((font['hhea'].ascent, font['hhea'].descent))
    else:
        check_sans(font, weight, errors)

    cmap, hmtx = font.getBestCmap(), font['hmtx']
    widths = {}
    for gname in cmap.values():
        widths[hmtx[gname][0]] = widths.get(hmtx[gname][0], 0) + 1
    shown = f'幅ごとの字の数 {dict(sorted(widths.items()))}' if mono else '等幅ではない'
    print(f'── {os.path.basename(path)}  {font["name"].getDebugName(4)}  版 {font["name"].getDebugName(5)}  '
          f'太さ {font["OS/2"].usWeightClass}  字 {len(cmap)}  {shown}  行 {font["hhea"].descent}〜{font["hhea"].ascent}')
    for n in notes:
        print('  お知らせ:', n)
    for e in errors:
        print('  まちがい:', e)
    return not errors


if __name__ == '__main__':
    mono_lines = set()
    ok = all([check(p, mono_lines) for p in sys.argv[1:]])   # リストにして、まちがいがあっても、すべてのフォントを確かめる
    if len(mono_lines) > 1:
        print('  まちがい: 等幅版どうしで、行の高さが違う：', sorted(mono_lines))
        ok = False
    print('すべて決まりのとおり' if ok else 'まちがいがある')
    sys.exit(0 if ok else 1)
