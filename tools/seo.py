#!/usr/bin/env python3
"""旅マル（stalls.pavilitas.co.jp）のSEO・計測タグを全ページに入れ直す。何度実行しても同じ結果になる。
ページを作り直したり上書きしたら、push 前に `python3 tools/seo.py` を実行すること（README参照）。
入れるもの：og:image・og:site_name・twitter:card、構造化データ（Organization/WebSite、Blog、BreadcrumbList、Articleの補強）、
Clarity（ヒートマップ）、PV計測ビーコン、sitemap.xml の lastmod。"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://stalls.pavilitas.co.jp"
SITE = "旅マル"
MAG = "旅マル マガジン"
START, END = "<!--seo:start-->", "<!--seo:end-->"
CLARITY = '<script>(function(c,l,a,r,i,t,y){c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);})(window,document,"clarity","script","zttn0llmme");</script>'
BEACON = '<script>try{if(!document.prerendering&&navigator.sendBeacon)navigator.sendBeacon("https://dotdeli-eigyo-site.dotdeli-biz.workers.dev/api/pv-beacon",JSON.stringify({p:location.pathname,r:document.referrer}))}catch(e){}</script>'
ORG = {"@type": "Organization", "name": "Pavilitas株式会社", "url": "https://pavilitas.co.jp/"}

def ld(obj):
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", **obj}, ensure_ascii=False) + "</script>"

def meta(html, prop):
    m = re.search(r'<meta (?:property|name)="%s" content="([^"]*)"' % re.escape(prop), html)
    return m.group(1) if m else ""

def has(html, prop):
    # 自分が入れた部分を除いて、元のページに既にあるか
    body = re.sub(re.escape(START) + ".*?" + re.escape(END), "", html, flags=re.S)
    return re.search(r'<meta (?:property|name)="%s"' % re.escape(prop), body) is not None

def crumbs(items):
    return ld({"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]})

def build(rel, html):
    url = BASE + "/" + ("" if rel == "index.html" else rel.replace("index.html", ""))
    title = (re.search(r"<title>([^<]*)</title>", html) or [None, ""])[1]
    tags = []
    img = ""
    if rel.startswith("column/") and rel != "column/index.html":
        m = re.search(r'class="cv"[^>]*url\(\.\./img/([^)]+)\)', html)
        img = BASE + "/img/" + m.group(1) if m else ""
    if not img:
        img = BASE + "/img/truck.jpg"
    if not has(html, "og:image"): tags.append(f'<meta property="og:image" content="{img}">')
    if not has(html, "og:site_name"): tags.append(f'<meta property="og:site_name" content="{SITE}">')
    if not has(html, "og:locale"): tags.append('<meta property="og:locale" content="ja_JP">')
    if not has(html, "twitter:card"): tags.append('<meta name="twitter:card" content="summary_large_image">')
    if rel == "index.html":
        tags.append('<meta name="msvalidate.01" content="6F8417B049B018D7557E5DEDEE4107AC">')  # Bing Webmaster Tools の所有確認
        tags.append(ld({"@type": "WebSite", "name": SITE, "alternateName": "旅するマルシェ", "url": BASE + "/", "inLanguage": "ja", "publisher": ORG}))
        tags.append(ld({**ORG, "@type": "Organization", "brand": {"@type": "Brand", "name": SITE},
                        "sameAs": ["https://www.instagram.com/kitchencar_yatai_grandprix", "https://x.com/foodtruck_stal"]}))
    elif rel == "column/index.html":
        tags.append(ld({"@type": "Blog", "name": MAG, "url": BASE + "/column/", "inLanguage": "ja", "publisher": ORG}))
        tags.append(crumbs([(SITE, BASE + "/"), ("マガジン", BASE + "/column/")]))
    elif rel.startswith("column/"):
        h = re.sub(r"｜.*$", "", title)
        tags.append(crumbs([(SITE, BASE + "/"), ("マガジン", BASE + "/column/"), (h, url)]))
    elif rel == "kitchencar/index.html":
        tags.append(crumbs([(SITE, BASE + "/"), ("キッチンカー図鑑", url)]))
    elif rel.startswith("kitchencar/"):
        name = re.search(r"<h1>([^<]*)", html).group(1)
        tags.append(crumbs([(SITE, BASE + "/"), ("キッチンカー図鑑", BASE + "/kitchencar/"), (name, url)]))
    elif rel == "contact.html":
        tags.append(crumbs([(SITE, BASE + "/"), ("お問い合わせ", url)]))
    if rel.startswith("column/") and rel != "column/index.html" and '<article class="post">' in html:
        # 記事のファーストビュー整理：タイトル文字だけのアイキャッチは出さず、開いてすぐ本文へ（og:image・構造化データには残る）
        tags.append('<style>article.post>.cv{display:none}article.post>h1{margin-bottom:.6em}</style>')
    tags.append(CLARITY)
    tags.append(BEACON)
    return START + "".join(tags) + END

def fix_article(html):
    # 既存の Article に image・mainEntityOfPage・publisher.url を足す（無ければ何もしない）
    def rep(m):
        try:
            d = json.loads(m.group(1))
        except Exception:
            return m.group(0)
        if d.get("@type") != "Article":
            return m.group(0)
        c = re.search(r'<link rel="canonical" href="([^"]+)"', html)
        i = re.search(r'class="cv"[^>]*url\(\.\./img/([^)]+)\)', html)
        if c: d.setdefault("mainEntityOfPage", c.group(1))
        if i: d.setdefault("image", BASE + "/img/" + i.group(1))
        d.setdefault("dateModified", d.get("datePublished"))
        d.setdefault("inLanguage", "ja")
        if isinstance(d.get("publisher"), dict): d["publisher"].setdefault("url", "https://pavilitas.co.jp/")
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
    return re.sub(r'<script type="application/ld\+json">(\{[^<]*"Article"[^<]*\})</script>', rep, html)

def lastmod(path):
    try:
        out = subprocess.run(["git", "-C", str(ROOT), "log", "-1", "--format=%cs", "--", str(path)], capture_output=True, text=True).stdout.strip()
    except Exception:
        out = ""
    return out

def main():
    pages = []
    for p in sorted(ROOT.rglob("*.html")):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith(("tools/", ".")): continue
        html = p.read_text(encoding="utf-8")
        noindex = re.search(r'<meta name="robots" content="[^"]*noindex', html) is not None
        html = re.sub(re.escape(START) + ".*?" + re.escape(END), "", html, flags=re.S)
        if not noindex and rel != "magazine/index.html":
            html = fix_article(html)
            html = html.replace("</head>", build(rel, html) + "</head>", 1)
            pages.append((rel, p))
        p.write_text(html, encoding="utf-8")
    # sitemap（noindex と転送ページは除く）
    def loc(rel):
        return BASE + "/" + ("" if rel == "index.html" else rel.replace("index.html", ""))
    order = sorted(pages, key=lambda x: (x[0] != "index.html", x[0] != "column/index.html", x[0]))
    rows = []
    for rel, p in order:
        m = re.search(r'"date(?:Modified|Published)": "(\d{4}-\d{2}-\d{2})"', p.read_text(encoding="utf-8"))
        lm = m.group(1) if m else lastmod(p)
        rows.append(f"<url><loc>{loc(rel)}</loc>" + (f"<lastmod>{lm}</lastmod>" if lm else "") + "</url>")
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(rows) + "\n</urlset>\n", encoding="utf-8")
    print(f"{len(pages)} pages updated")

if __name__ == "__main__":
    main()
