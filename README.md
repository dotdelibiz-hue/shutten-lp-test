# 旅マル（stalls.pavilitas.co.jp）

GitHub Pages で配信（CNAME: stalls.pavilitas.co.jp）。main に push すると公開されます。

## SEO・計測タグ（消さないでください）
各ページの `<!--seo:start-->` 〜 `<!--seo:end-->` と `sitemap.xml` は `tools/seo.py` が自動で入れています。
ページを作り直したり追加したら、push の前に必ず次を実行してください。

```
python3 tools/seo.py
```

入るもの：og:image・twitter:card、構造化データ（WebSite/Organization・Blog・パンくず・Article補強）、Clarity（ヒートマップ）、PV計測、sitemap.xml の lastmod。
`/magazine/` は `/column/`（旅マル マガジン）への転送ページです。

上書きで消えた場合は、毎週の検索順位計測（Pavilitas 計測ダッシュボード）で検知して入れ直します。

## コラム（/column/）の記事を書くとき
タイトル・説明文・H1・リードは、全メディア共通のルール「上位を取れて、クリックされる記事のルール」に従ってください。
https://github.com/dotdelibiz-hue/dotdeli-eigyo-site/blob/main/public/ai-hub/skills/media-title/SKILL.md

- 狙う検索語を1つ決め、タイトルの先頭近くにそのまま入れる（全角32字以内、末尾に「｜旅マル マガジン」）
- 説明文は全角80〜110字。1文目で答え、2文目で記事にしかない中身を予告
- H1はタイトルとほぼ同じ。リードは2文・全角100字以内で、1文目で答えを言い切る
- 過去記事を直すときもURL（ファイル名）は変えない
