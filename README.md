# Tsubura Mono / Tsubura Sans

角の丸い日本語フォントです。かなは源暎エムゴ v2、漢字と約物・記号は BIZ UDゴシック、英字は Source Code Pro（Tsubura Mono）と源暎エムゴ v2（Tsubura Sans）を組み合わせ、すべての字の角を丸めています。

## 特徴

- **Tsubura Mono**：プログラムや端末向けの等幅フォントです。英字は全角の半分の幅、かなと漢字は全角です。
  字の幅は、端末が数える幅に合わせています。Unicode の「東アジアの幅」が W・F の字は全角、ほかの字（○ ※ → ① 罫線・ギリシャ文字なども）は半角です。
- **Tsubura Sans**：文章向けの、等幅ではないフォントです。英字は源暎エムゴの字を、元の幅のまま使っています。
  、。「」 などの約物は、源暎エムゴと同じ狭い幅です。
- かなと漢字の大きさを、並べたときに釣り合うように調整しています。
- どれも Regular と Bold があります。

![見本](docs/images/sample.png)

### バリエーション

| フォント名 | 種類 | 丸め |
|---|---|---|
| Tsubura Mono R30 | 等幅 | 弱い |
| Tsubura Mono R40 | 等幅 | 中くらい |
| Tsubura Mono R50 | 等幅 | 強い |
| Tsubura Sans R30 | 等幅ではない | 弱い |
| Tsubura Sans R40 | 等幅ではない | 中くらい |
| Tsubura Sans R50 | 等幅ではない | 強い |

## インストール

[Releases](https://github.com/sakikuroe/tsubura-fonts/releases) から zip をダウンロードし、中の `.ttf` をインストールしてください。

## ビルド

[uv](https://docs.astral.sh/uv/) が必要です。元のフォントは `source_fonts/` に入っています。

```sh
uv run python tools/release.py                              # 12 のフォントをすべて作って確かめ、out/tsubura-fonts-<版>.zip にまとめる
uv run python build.py --weight Regular --round 0.4         # 1 つだけ作る（out/TsuburaMono-R40-Regular.ttf）
uv run python build.py --sans --weight Regular --round 0.3  # 等幅ではない版を 1 つだけ作る（out/TsuburaSans-R30-Regular.ttf）
```

1 つのフォントを作るのに 3 分ほどかかります。

### テスト

```sh
uv run pytest                            # 丸めの形のテスト
uv run python tools/verify.py out/*.ttf  # 名前・版・太さの印・かなのはみ出しと、等幅版の字の幅を確かめる
uv run python tools/audit_rounding.py 丸める前.ttf 丸めた後.ttf  # 丸める前と後の面積の比と、尖ったまま残る角を数える
```

### 画像

chromium と ImageMagick が必要です。

```sh
uv run python tools/sample.py                                # README の見本の画像（docs/images/sample.png）を作り直す
uv run python tools/compare.py 'out/TsuburaMono-R40-*.ttf'   # 見比べる画像（out/compare.png）を作る
```

### 設計の記録

どう作るか、なぜそう決めたかの記録は [docs/design/](docs/design/) にあります。変更ごとの記録なので、今の仕様はこの README とプログラムで確かめてください。

## ライセンス

- フォント：SIL Open Font License 1.1（[OFL.txt](OFL.txt)）
- プログラム：MIT License（[LICENSE-MIT](LICENSE-MIT)）
- 元のフォント：それぞれ SIL Open Font License 1.1（`source_fonts/` の中のライセンスのファイル）

> **License summary**: Fonts (`Tsubura Mono` / `Tsubura Sans` and `source_fonts/`) are licensed under the **SIL Open Font License 1.1** ([OFL.txt](OFL.txt)). Build scripts and tools in this repository are licensed under the **MIT License** ([LICENSE-MIT](LICENSE-MIT)).

## 謝辞

次のフォントを組み合わせて作っています。素晴らしいフォントを公開している作者の方々に感謝します。

- 源暎エムゴ：[o_tamon](https://okoneya.jp/font/)
- BIZ UDゴシック：[Morisawa](https://github.com/googlefonts/morisawa-biz-ud-gothic)
- Source Code Pro：[Adobe](https://github.com/adobe-fonts/source-code-pro)
