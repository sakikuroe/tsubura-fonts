# Tsubura Mono / Tsubura Sans

角の丸い日本語フォントです。かなは源暎エムゴ v2、漢字は BIZ UDゴシック、英字は Source Code Pro を組み合わせ、すべての字の角を丸めています。

## 特徴

- **Tsubura Mono**：プログラムや端末向けの等幅フォントです。英字は全角の半分の幅、かなと漢字は全角です。
- **Tsubura Sans**：文章向けの、等幅ではないフォントです。英字は源暎エムゴの字を、元の幅のまま使っています。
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

[Releases](../../releases) から zip をダウンロードし、中の `.ttf` をインストールしてください。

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
```

### 画像

chromium と ImageMagick が必要です。

```sh
uv run python tools/sample.py                                # README の見本の画像（docs/images/sample.png）を作り直す
uv run python tools/compare.py 'out/TsuburaMono-R40-*.ttf'   # 見比べる画像（out/compare.png）を作る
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
