# Tsubura Mono

かなは源暎エムゴ v2、漢字は BIZ UDゴシック、英字は Source Code Pro を組み合わせた、角の丸い等幅の日本語フォントを作る（試作）。
丸めの強さ違いで 3 つの名前（Tsubura Mono R30・R40・R50）、それぞれ Regular と Bold を作る。
文章用の、等幅ではない版（Tsubura Sans R30。英字は源暎エムゴのまま）も作る。

## 作り方

```sh
uv run python -I build.py --weight Regular --round 0.4   # out/TsuburaMono-R40-Regular.ttf（1 つで 1 分半ほど）
uv run python -I build.py --weight Bold --round 0.4      # out/TsuburaMono-R40-Bold.ttf
uv run python -I build.py --sans --weight Regular --round 0.3   # out/TsuburaSans-R30-Regular.ttf（等幅ではない版）
uv run pytest                                            # 丸めの形のテスト
uv run python -I tools/verify.py out/TsuburaMono-*.ttf   # 決まりのとおりかを確かめる
uv run python -I tools/compare.py 'out/TsuburaMono-R40-*.ttf'   # out/compare.png（見比べる画像）
```

`--kanji genei` を付けると、前の作り方（漢字も源暎エムゴのまま。名前は Rounded Mono Trial）で作る。

## 元のフォント

リポジトリには入れない。

- 源暎エムゴ v2：この PC に入っているもの。`~/.local/share/fonts/genei-m-gothic/GenEiMGothic2-{Regular,Medium}.ttf`
- Source Code Pro（太さを変えられる版）：この PC に入っているもの。`/usr/share/fonts/adobe-source-code-pro/SourceCodeVF-Upright.otf`
- BIZ UDゴシック：`sources/biz-ud-gothic/` に置く（Git には入れない）。次の場所から取る。
  - https://raw.githubusercontent.com/googlefonts/morisawa-biz-ud-gothic/main/fonts/ttf/BIZUDGothic-Regular.ttf
  - https://raw.githubusercontent.com/googlefonts/morisawa-biz-ud-gothic/main/fonts/ttf/BIZUDGothic-Bold.ttf

## ライセンス

3 つの元のフォントは、どれも SIL Open Font License 1.1。
予約された名前（「源暎」「GenEi」「Source」）と、商標（「BIZ UDGothic」はモリサワの商標）は、作ったフォントの名前に使わない。
著作権の表示は、作ったフォントの name 表の 0 番に引き継ぐ。

決めたことは [docs/decisions.md](docs/decisions.md)。
