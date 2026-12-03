# Tsubura Mono / Tsubura Sans

角の丸い日本語フォントです。かなは源暎エムゴ v2、漢字は BIZ UDゴシック、英字は Source Code Pro を組み合わせ、すべての字の角を丸めています。

## 特徴

- **Tsubura Mono**：プログラムや端末向けの等幅フォントです。英字は全角の半分の幅、かなと漢字は全角です。
- **Tsubura Sans**：文章向けの、等幅ではないフォントです。英字は源暎エムゴの字を、元の幅のまま使っています。
- かなと漢字の大きさを、並べたときに釣り合うように調整しています。
- どれも Regular と Bold があります。

### バリエーション

| フォント名 | 種類 | 丸め |
|---|---|---|
| Tsubura Mono R30 | 等幅 | 弱い |
| Tsubura Mono R40 | 等幅 | 中くらい |
| Tsubura Mono R50 | 等幅 | 強い |
| Tsubura Sans R30 | 等幅ではない | 弱い |

## インストール

[Releases](../../releases) から zip をダウンロードし、中の `.ttf` をインストールしてください。

## ビルド

[uv](https://docs.astral.sh/uv/) が必要です。元のフォントは `source_fonts/` に入っています。

```sh
uv run python -I tools/release.py                               # 8 つのフォントをすべて作って確かめ、out/tsubura-fonts-<版>.zip にまとめる
uv run python -I build.py --weight Regular --round 0.4          # 1 つだけ作る（out/TsuburaMono-R40-Regular.ttf）
uv run python -I build.py --sans --weight Regular --round 0.3   # out/TsuburaSans-R30-Regular.ttf
```

1 つのフォントを作るのに 1 分半ほどかかります。

### テスト

```sh
uv run pytest                                                   # 丸めの形のテスト
uv run python -I tools/verify.py out/TsuburaMono-*.ttf          # 等幅版の字の幅を確かめる
uv run python -I tools/compare.py 'out/TsuburaMono-R40-*.ttf'   # 見本の画像（out/compare.png）を作る。chromium と ImageMagick が必要
```

作り方の詳細と、そう決めた理由は [docs/design.md](docs/design.md) にあります。

## ライセンス

- フォント：SIL Open Font License 1.1（[OFL.txt](OFL.txt)）
- プログラム：MIT License（[LICENSE](LICENSE)）
- 元のフォント：それぞれ SIL Open Font License 1.1（`source_fonts/` の中のライセンスのファイル）

## 謝辞

次のフォントを組み合わせて作っています。素晴らしいフォントを公開している作者の方々に感謝します。

- 源暎エムゴ：[o_tamon](https://okoneya.jp/font/)
- BIZ UDゴシック：[Morisawa](https://github.com/googlefonts/morisawa-biz-ud-gothic)
- Source Code Pro：[Adobe](https://github.com/adobe-fonts/source-code-pro)
