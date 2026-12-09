# 開発・ビルド

このリポジトリからフォントをビルド・検証・画像生成するための手順です。

## ビルド

[uv](https://docs.astral.sh/uv/) が必要です。元のフォントは `source_fonts/` に入っています。

```sh
uv run python tools/release.py                              # 24 のフォントをすべて作って確かめ、ファミリーごとの zip（out/TsuburaMono-R40-<版>.zip など）にまとめる
uv run python build.py --weight Regular --round 0.4         # 1 つだけ作る（out/TsuburaMono-R40-Regular.ttf）
uv run python build.py --sans --weight Regular --round 0.3  # 等幅ではない版を 1 つだけ作る（out/TsuburaSans-R30-Regular.ttf）
```

1 つのフォントを作るのに 3 分ほどかかります。

## テスト

```sh
uv run pytest                            # 丸めの形のテスト
uv run python tools/verify.py out/*.ttf  # 名前・版・太さの印・かなのはみ出しと、等幅版の字の幅を確かめる
uv run python tools/audit_rounding.py 丸める前.ttf 丸めた後.ttf  # 丸める前と後の面積の比と、尖ったまま残る角を数える
```

## 画像

chromium と ImageMagick が必要です。

```sh
uv run python tools/sample.py                                # README の見本の画像（docs/images/sample.png）を作り直す
uv run python tools/compare.py 'out/TsuburaMono-R40-*.ttf'   # 見比べる画像（out/compare.png）を作る
```

## 設計の記録

どう作るか、なぜそう決めたかの変更ごとの記録は [docs/design/](design/) にあります。フォントの現在の仕様は [docs/guide.md](guide.md) とプログラムで確認してください。
