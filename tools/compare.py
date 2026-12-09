# 試作のフォントを、見本の文で並べて、1 枚の画像（既定は out/compare.png）にする。
#   ・out/ の TsuburaMono-*.ttf を、ファイル名の順（R10 と R100 などは数の順）に並べる。参考に、元の源暎エムゴ（source_fonts/）も並べる。
#   ・HTML を作り、chromium で画面を 2 倍の解像度で撮る（使っているフォントの字の形は、ブラウザーで見たときと同じになる）。
# 使い方：uv run python tools/compare.py ['out/TsuburaMono-R40-*.ttf' [out/compare2.png]]
#   （並べるフォント。省くと out/TsuburaMono-*.ttf のすべて。2 つめは作る画像の名前）
import glob
import html
import re
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'out')
SAMPLE = '''単体テストの名前は、確かめたい振る舞いを一文で書く。「わかりやすさ」（読みやすさ）が大事。
fn order_can_be_canceled() -> Result<(), Error> { // 出荷待ちなら取り消せる
    let total = items.iter().map(|i| i.price * 1.10).sum::<f64>(); // 0O 1lI
}
Hamburgefonstiv HAMBURG 0123456789 {}[]()<> #$%&@ +-*/=~^|'"`;:,.?!
+-------+--------+   あいうえお　アイウエオ　漢字かな交じり
| name  | 幅     |   The quick brown fox jumps over the lazy dog.
+-------+--------+'''


# 行の高さを指定しない（normal）で組む見本。罫線が上下の行とつながるか、記号や他の文字の形を見る
SPECIMEN = '''┌──────┬──────┐  ╭────╮  ▀▀▄▄██░░▒▒▓▓
│ 名前 │ 値   │  │ ok │  ←↑→↓↔ ⇒⇔ ×÷±
├──────┼──────┤  ╰────╯  ①②③ ⑴⑵ ⅠⅡⅢ ※○●◎□■△▽☆★
│ Ab   │ 0Oo  │  ┏━━┓   …‥ —― ‘’“” °℃ §¶ †‡ ♪
└──────┴──────┘  ┗━━┛   αβγΩ АБВЖя ÀÉÎÕÜçñß ŁŒƏǅ ɐɔəʃ
é＝e\u0301 か゚き゚ カ゚ ｱｲｳｴｵ ﾊﾟﾋﾞ “quote” 『二重』〝ちょんちょん〟
珍しい字：㐅㐧丄丅  かな：ぁぃっゃゅょ ァィッャュョ ヴヵヶ ゝゞヽヾ'''.replace('\\u0301', '\u0301')


def main():
    pattern = sys.argv[1] if len(sys.argv) > 1 else os.path.join(OUT, 'TsuburaMono-*.ttf')
    order = {'Regular': 0, 'Medium': 1, 'Bold': 2}
    def key(p):
        head = p.rsplit('-', 1)[0]
        num = re.search(r'-R(\d+)$', head)
        return (re.sub(r'-R\d+$', '', head), int(num.group(1)) if num else -1, order.get(p[:-4].rsplit('-', 1)[1], 9))
    files = sorted((os.path.abspath(p) for p in glob.glob(pattern)), key=key)
    rows = [(os.path.basename(p)[:-4], f"url('file://{p}')") for p in files]
    faces, blocks = [], []
    for i, (label, src) in enumerate(rows):
        faces.append(f"@font-face{{font-family:F{i};src:{src}}}")
        blocks.append((label, f'F{i}'))
    genei = os.path.join(ROOT, 'source_fonts', 'genei-m-gothic', 'GenEiMGothic2-Regular.ttf')
    faces.append(f"@font-face{{font-family:GenEi;src:url('file://{genei}')}}")
    blocks.append(('参考：源暎エムゴ v2 Regular（丸める前。等幅ではない）', 'GenEi'))
    body = ''.join(f'<h3>{html.escape(l)}</h3><pre style="font-family:{f}">{html.escape(SAMPLE)}</pre>' for l, f in blocks)
    body += ''.join(f'<h3>{html.escape(l)}（行の高さ normal）</h3><pre style="font-family:{f};line-height:normal">{html.escape(SPECIMEN)}</pre>'
                    for l, f in blocks[:-1])
    page = f'''<!doctype html><meta charset=utf-8><style>{''.join(faces)}
body{{margin:16px;background:#fff;color:#111}}h3{{font:13px sans-serif;color:#c00;margin:14px 0 4px}}
pre{{font-size:20px;line-height:1.4;margin:0;font-synthesis:none}}</style>{body}'''
    src = os.path.join(OUT, 'compare.html')
    png = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(OUT, 'compare.png')
    open(src, 'w', encoding='utf-8').write(page)
    subprocess.run(['chromium', '--headless', '--disable-gpu', f'--user-data-dir={OUT}/.chromium', '--hide-scrollbars',
                    '--allow-file-access-from-files', '--force-device-scale-factor=2', '--virtual-time-budget=6000', f'--window-size=1100,{max(2000, 500 * len(blocks) + 200)}',
                    f'--screenshot={png}', 'file://' + src], check=True, capture_output=True)
    subprocess.run(['magick', png, '-trim', '+repage', '-bordercolor', 'white', '-border', '10', png], check=True)
    print('作った:', png)


if __name__ == '__main__':
    main()
