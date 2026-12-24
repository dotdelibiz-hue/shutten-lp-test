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

## 運営イベントの実績（トップページ）
会社HP（https://pavilitas.co.jp/ ）の「自社ブランド」「支援実績」に載っているイベントのうち、開催済みのものを同じ名前・同じ開催地で載せています。会社HP側で増減があったら、ここも合わせてください。開催前のイベントは載せません。
