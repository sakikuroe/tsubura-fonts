# 作ったフォントが、決まりのとおりになっているかを確かめる。
#   1. すべての字を、1 字ずつ HarfBuzz（ブラウザーなどと同じ、字を並べる仕組み）で並べ、幅が決まり（build.target_width）のとおりか。
#   2. 合字や結合文字が入った並びでも、幅の合計が、字ごとの幅の合計と同じか（等幅が崩れないか）。
#   3. 罫線が、枠の左右と、行の上下の端まで届いているか（となりの字や、上下の行とつながるか）。
#   4. 名前に、元のフォントの予約された名前が残っていないか。等幅の印が付いているか。
#   5. 半角の字が、半角の枠からはみ出していないか（はみ出しは知らせるだけ。失敗にはしない）。
# 使い方：uv run python -I tools/verify.py out/RoundedMonoTrial-tall-Regular.ttf …
import os
import sys

import uharfbuzz as hb
from fontTools.ttLib import TTFont

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from build import FULL, HALF, target_width  # noqa: E402

SEQUENCES = [
    'office ffi fl ff',                     # fi などの合字が外れているか
    '！！ ！？ ？！ ！！！ ！・',               # ！！ などの組文字が外れているか
    'か゚き゚く゚け゚こ゚ カ゚ セ゚ ト゚',           # 半濁点の合字（残す）
    'é ạ ȫ й',  # 結合文字
    'fn order_can_be_canceled() -> Result<(), Error> { // 出荷待ちなら取り消せる',
    '「わかりやすさ」（読みやすさ）、。〈〉《》【】',
    '┌──┬──┐│あ│ab│└──┴──┘ ▀▄█░▒▓ ○※→αДé①',
]


def advances(face_font, text):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    buf.language = 'ja'
    hb.shape(face_font, buf, {})
    return sum(p.x_advance for p in buf.glyph_positions)


def check(path):
    errors, notes = [], []
    font = TTFont(path)
    cmap, hmtx, glyf = font.getBestCmap(), font['hmtx'], font['glyf']
    face = hb.Face(open(path, 'rb').read())
    hbf = hb.Font(face)

    # 1. 1 字ずつ。ただし次の字は、HarfBuzz の並べ方の都合で幅が変わるので、フォントに書いた幅で確かめる
    #    ・ソフトハイフン（U+00AD）：行の途中では見えない字として、幅 0 で並べられる
    #    ・ハングルの声調記号（U+302E・U+302F）：前に字がないと、点線の丸（◌）が足される
    by_hmtx = {0x00AD, 0x302E, 0x302F}
    bad = [(cp, hmtx[cmap[cp]][0] if cp in by_hmtx else advances(hbf, chr(cp)), target_width(cp)) for cp in cmap]
    bad = [b for b in bad if b[1] != b[2]]
    if bad:
        errors.append(f'幅が決まりと違う字 {len(bad)}: ' + ' '.join(f'U+{c:04X}({a}≠{t})' for c, a, t in bad[:20]))

    # 2. 並び
    for s in SEQUENCES:
        want = sum(target_width(ord(c)) for c in s)
        got = advances(hbf, s)
        if got != want:
            errors.append(f'並べた幅が違う：{s!r} {got}≠{want}')

    # 3. 罫線
    asc, desc = font['hhea'].ascent, font['hhea'].descent
    h, v = glyf[cmap[0x2500]], glyf[cmap[0x2502]]
    if not (h.xMin <= 0 and h.xMax >= HALF):
        errors.append(f'─ が枠の左右に届いていない：{h.xMin}〜{h.xMax}')
    if not (v.yMin <= desc and v.yMax >= asc):
        errors.append(f'│ が行の上下に届いていない：{v.yMin}〜{v.yMax}（行 {desc}〜{asc}）')

    # 4. 名前と、等幅の印
    for rec in font['name'].names:
        if rec.nameID not in (0, 13, 14) and any(w in rec.toUnicode() for w in ('GenEi', '源暎', 'Source', 'BIZ', 'Morisawa')):
            errors.append(f'予約された名前が残っている：name {rec.nameID} {rec.toUnicode()}')
    if not font['post'].isFixedPitch:
        errors.append('等幅の印（post.isFixedPitch）がない')

    # 5. はみ出し（罫線・結合文字・全角は除く）
    over = []
    for cp, gname in cmap.items():
        g = glyf[gname]
        if hmtx[gname][0] == HALF and g.numberOfContours and not (0x2500 <= cp <= 0x259F):
            if g.xMin < -8 or g.xMax > HALF + 8:
                over.append(chr(cp))
    if over:
        notes.append(f'半角の枠から少しはみ出す字 {len(over)}: {"".join(over[:60])}')

    widths = {}
    for cp, gname in cmap.items():
        widths[hmtx[gname][0]] = widths.get(hmtx[gname][0], 0) + 1
    print(f'── {os.path.basename(path)}  字 {len(cmap)}  幅ごとの字の数 {dict(sorted(widths.items()))}  行 {desc}〜{asc}')
    for n in notes:
        print('  お知らせ:', n)
    for e in errors:
        print('  まちがい:', e)
    return not errors


if __name__ == '__main__':
    ok = all([check(p) for p in sys.argv[1:]])
    print('すべて決まりのとおり' if ok else 'まちがいがある')
    sys.exit(0 if ok else 1)
