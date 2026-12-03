# Rounded Mono Trial（仮の名前）

源暎エムゴ v2 の漢字とかなに、Source Code Pro の英字を組み合わせた、等幅の日本語フォントを作る（作りかけ）。
すべての字の角を丸める。

## 作り方

```sh
uv run python -I build.py --weight Regular --latin tall --round 0.5 --inner 0.3   # out/RoundedMonoTrial-tall-r50-Regular.ttf（1 つの太さで 1 分ほど）
uv run pytest                                             # 丸めの形のテスト
uv run python -I tools/verify.py out/*.ttf                # 決まりのとおりかを確かめる
uv run python -I tools/compare.py                         # out/compare.png（見比べる画像）
```

元のフォントは、この PC に入っているものを読む（リポジトリには入れない）。

- 源暎エムゴ v2：`~/.local/share/fonts/genei-m-gothic/GenEiMGothic2-{Regular,Medium,Bold}.ttf`
- Source Code Pro（太さを変えられる版）：`/usr/share/fonts/adobe-source-code-pro/SourceCodeVF-Upright.otf`

## ライセンス

どちらの元のフォントも SIL Open Font License 1.1。予約された名前（「源暎」「GenEi」「Source」）は、作ったフォントの名前に使わない。
著作権の表示は、作ったフォントの name 表の 0 番に引き継ぐ。

決めたことは [docs/decisions.md](docs/decisions.md)。
