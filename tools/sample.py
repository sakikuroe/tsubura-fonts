# README に載せる見本の画像（docs/images/sample.png）を作る。
#   ・out/ の 6 つのフォント（Tsubura Mono と Tsubura Sans の R30・R40・R50）で、見本の文を Regular と Bold で並べる。
#   ・HTML を作り、chromium で画面を撮る。ImageMagick で余白を切り、灰色だけの画像にして小さくする。
#   ・pre（書いたままの形で見せる欄）は、ブラウザーが既定の等幅フォントを当てるので、外の欄のフォントを使うように指定する。
# 使い方：uv run python tools/release.py でフォントを作ってから、uv run python tools/sample.py
import html
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'out')
PNG = os.path.join(ROOT, 'docs', 'images', 'sample.png')

MONO = '''// 角の丸い等幅フォント
fn greet(name: &str) -> String {
    format!("こんにちは、{name}さん！")  // 0O 1lI
}'''
SANS = '''吾輩は猫である。名前はまだ無い。
The quick brown fox jumps over the lazy dog. 0123456789'''
BOLD = '漢字・ひらがな・カタカナ ABC 0123（Bold）'
FONTS = [('Tsubura Mono R30', 'TsuburaMono-R30', MONO), ('Tsubura Mono R40', 'TsuburaMono-R40', MONO),
         ('Tsubura Mono R50', 'TsuburaMono-R50', MONO), ('Tsubura Sans R30', 'TsuburaSans-R30', SANS),
         ('Tsubura Sans R40', 'TsuburaSans-R40', SANS), ('Tsubura Sans R50', 'TsuburaSans-R50', SANS)]


def main():
    faces, blocks = [], []
    for i, (label, stem, text) in enumerate(FONTS):
        for weight, num in (('Regular', 400), ('Bold', 700)):
            path = os.path.join(OUT, f'{stem}-{weight}.ttf')
            if not os.path.exists(path):
                raise SystemExit(f'{path} がない。先に tools/release.py でフォントを作る')
            faces.append(f"@font-face{{font-family:F{i};font-weight:{num};src:url('file://{path}')}}")
        blocks.append(f'<section style="font-family:F{i}"><h2>{html.escape(label)}</h2>'
                      f'<pre>{html.escape(text)}</pre><pre class="b">{html.escape(BOLD)}</pre></section>')
    page = f'''<!doctype html><meta charset=utf-8><style>{''.join(faces)}
body{{margin:24px;background:#fff;color:#222;font-synthesis:none}}
section{{margin:0 0 22px}}h2{{font-size:15px;font-weight:400;color:#888;margin:0 0 4px}}
pre{{font-family:inherit;font-size:20px;line-height:1.5;margin:0}}.b{{font-weight:700}}</style>{''.join(blocks)}'''
    src = os.path.join(OUT, 'sample.html')
    with open(src, 'w', encoding='utf-8') as f:
        f.write(page)
    os.makedirs(os.path.dirname(PNG), exist_ok=True)
    subprocess.run(['chromium', '--headless', '--disable-gpu', f'--user-data-dir={OUT}/.chromium', '--hide-scrollbars',
                    '--allow-file-access-from-files', '--force-device-scale-factor=2', '--virtual-time-budget=6000',
                    '--window-size=760,1600', f'--screenshot={PNG}', 'file://' + src], check=True, capture_output=True)
    subprocess.run(['magick', PNG, '-trim', '+repage', '-bordercolor', 'white', '-border', '32',
                    '-colorspace', 'Gray', '-colors', '32', '-strip', PNG], check=True)
    print('作った:', PNG)


if __name__ == '__main__':
    main()
