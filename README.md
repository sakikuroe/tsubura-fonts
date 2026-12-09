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
| Tsubura Mono R00 | 等幅 | 丸めない |
| Tsubura Mono R20 | 等幅 | ごく弱い |
| Tsubura Mono R30 | 等幅 | 弱い |
| Tsubura Mono R40 | 等幅 | 中くらい |
| Tsubura Mono R50 | 等幅 | 強い |
| Tsubura Mono R100 | 等幅 | とても強い |
| Tsubura Sans R00 | 等幅ではない | 丸めない |
| Tsubura Sans R20 | 等幅ではない | ごく弱い |
| Tsubura Sans R30 | 等幅ではない | 弱い |
| Tsubura Sans R40 | 等幅ではない | 中くらい |
| Tsubura Sans R50 | 等幅ではない | 強い |
| Tsubura Sans R100 | 等幅ではない | とても強い |

## インストール

[Releases](https://github.com/sakikuroe/tsubura-fonts/releases) から、使いたいファミリーの zip（例：`TsuburaMono-R40-<版>.zip`）をダウンロードし、中の `.ttf` をインストールしてください。

詳しい仕様、選び方、端末設定などの注意点は [ユーザーガイド](docs/guide.md) にまとめています。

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
