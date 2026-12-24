#!/usr/bin/env python3
"""キッチンカー図鑑を作る。車の情報は tools/zukan.json、写真は img/zk-<id>.webp（詳細）と img/zk-<id>-s.webp（一覧用 560x420）。
使い方：python3 tools/zukan.py && python3 tools/seo.py
作るもの：kitchencar/index.html、kitchencar/<id>/index.html、kitchencar/zukan.css・zukan.js、contact.html の車名の対応表。
載せるのは、写真と、写真か公開ページで裏の取れる情報だけ。売上・連絡先・管理番号は書かない（このリポジトリは公開）。"""
import html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://stalls.pavilitas.co.jp"
CARS = json.loads((ROOT / "tools/zukan.json").read_text(encoding="utf-8"))
BY = {c["id"]: c for c in CARS}
N = len(CARS)
TODAY = "2026-12-25"
LINE = "https://line.me/R/ti/p/@711drrhq"
E = html.escape

src = (ROOT / "column/kitchencar-5000.html").read_text(encoding="utf-8")
ICON = re.search(r'<link rel="icon"[^>]*>', src).group(0)
LOGO = re.search(r'<a class="logo"[^>]*>(<svg.*?</svg>)', src, re.S).group(1)
FONTS = "https://fonts.googleapis.com/css2?family=Archivo:wght@700;800&family=Zen+Kaku+Gothic+New:wght@400;700;900&display=swap"
GA = '<script async src="https://www.googletagmanager.com/gtag/js?id=G-K5C8WQFP3G"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag("js",new Date());gtag("config","G-K5C8WQFP3G");</script>'
ORG = {"@type": "Organization", "name": "Pavilitas株式会社", "url": "https://pavilitas.co.jp/"}


def ld(o):
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", **o}, ensure_ascii=False) + "</script>"


def size_of(rel):
    from PIL import Image
    with Image.open(ROOT / rel) as im:
        return im.size


def full(c):
    return c["name"] + (f'（{c["sub"]}）' if c["sub"] else "")


def dark(hexc):
    r, g, b = (int(hexc[i:i + 2], 16) for i in (1, 3, 5))
    return (r * 299 + g * 587 + b * 114) / 1000 < 140


def page(up, title, desc, url, image, extra_head, body, sticky=True):
    bar = f'''<div class="pickbar" hidden><div class="w"><p><b data-n>0</b>台を選んでいます</p><a href="{up}contact.html" data-go>まとめて相談する</a></div></div>''' if sticky else ""
    return f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}｜旅マル</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}"><meta property="og:url" content="{url}"><meta property="og:type" content="article"><meta property="og:title" content="{E(title)}｜旅マル"><meta property="og:description" content="{E(desc)}"><meta property="og:image" content="{image}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="{FONTS}" rel="stylesheet"><link rel="stylesheet" href="{up}column/style.css"><link rel="stylesheet" href="{up}kitchencar/zukan.css">
{extra_head}
{ICON}{GA}
</head><body>
<header class="top"><div class="w"><a class="logo" href="{up}">{LOGO}<span>旅マル<small>キッチンカーと屋台を、呼べる。</small></span></a><a class="go" href="{up}contact.html">お店を呼ぶ相談</a></div></header>
{body}
<footer><div class="w"><div class="g"><div><h4>サービス</h4><a href="{up}">旅マル トップ</a><a href="{up}kitchencar/">キッチンカー図鑑</a><a href="{up}#scene">呼べる場所</a><a href="{up}#price">料金</a></div><div><h4>読みもの</h4><a href="{up}column/">旅マル マガジン</a></div><div><h4>その他</h4><a href="{up}contact.html">お問い合わせ（募集主様）</a><a href="{LINE}">LINE（出店者様）</a></div></div><p style="margin:18px 0 0;color:#cfc8bb">運営：Pavilitas株式会社</p></div></footer>
{bar}
<script src="{up}kitchencar/zukan.js" defer></script>
</body></html>
'''


def pick(c, cls="", label="呼びたい"):
    return f'<button type="button" class="pick {cls}" data-pick="{c["id"]}" data-l="{label}" aria-pressed="false" aria-label="{E(c["name"])}を候補に入れる"><span>{label}</span></button>'


def card(c, up, lazy=True):
    no = CARS.index(c) + 1
    words = " ".join([c["name"], c["sub"], c["genre"], c["body"], c["size"]] + [m[0] for m in c["menu"]]).lower()
    ld_ = ' loading="lazy"' if lazy else ""
    return f'''<li class="card" style="--c:{c["c"]}" data-kind="{E(" ".join(c["kind"]))}" data-size="{c["size"]}" data-words="{E(words)}"><a href="{up}kitchencar/{c["id"]}/"><span class="aw"></span><img src="{up}img/zk-{c["id"]}-s.webp" alt="{E(c["genre"])}のキッチンカー、{E(c["name"])}" width="560" height="420"{ld_} style="view-transition-name:zk-{c["id"]}"><span class="no">No.{no:02d}</span><b>{E(c["name"])}</b><span class="gn">{E(c["genre"])}</span><span class="sz">{c["size"]}</span></a>{pick(c)}</li>'''


KEI = '''<figure class="lot"><svg viewBox="0 0 560 300" role="img" aria-label="駐車場1台分の枠に軽自動車が収まる様子を上から見た図"><rect x="30" y="25" width="500" height="250" fill="#fffdf8" stroke="#1e1b18" stroke-width="3" stroke-dasharray="10 8"/><rect x="110" y="76" width="340" height="148" rx="14" fill="var(--c)" stroke="#1e1b18" stroke-width="3"/><path d="M196 76v148" stroke="#1e1b18" stroke-width="3"/><path d="M128 96q-8 54 0 108h40V96z" fill="#fffdf8" stroke="#1e1b18" stroke-width="2.5"/><g font-family="Archivo,sans-serif" font-weight="800" font-size="20" fill="#1e1b18" text-anchor="middle"><text x="280" y="62">3.4m</text><text x="491" y="157">1.48m</text></g></svg><figcaption>点線は駐車場1台分（5.0m×2.5m）。軽自動車の規格いっぱいの車を同じ縮尺で置いた図です。販売口の前には、注文する人の立つ場所も要ります。</figcaption></figure>'''


def detail(c):
    i = CARS.index(c)
    prev, nxt = CARS[i - 1], CARS[(i + 1) % N]
    up = "../../"
    url = f'{BASE}/kitchencar/{c["id"]}/'
    g0 = c["genre"]
    title = f'{full(c)}のメニューと出店イベント｜{g0}のキッチンカー'
    items = "、".join(m[0] for m in c["menu"][:3])
    desc = f'{c["lead"]}写真、{items}などの品目{"と値段" if any(m[1] for m in c["menu"]) else ""}、車の大きさ、合う会場をまとめました。イベントや施設に呼びたい方の相談も受け付けています。'
    w, h = size_of(f'img/zk-{c["id"]}.webp')
    img = f'{BASE}/img/zk-{c["id"]}.webp'
    priced = any(m[1] for m in c["menu"])
    menu = "".join(f'<li><span>{E(a)}</span>{f"<i></i><b>{E(b)}</b>" if b else ""}</li>' for a, b in c["menu"])
    if c.get("msrc"):
        cap = f'<p class="cap">品目の出典：<a href="{c["msrc"][1]}">{E(c["msrc"][0])}</a>。催しによって変わることがあります。</p>'
    else:
        cap = f'<p class="cap">写真の日に出ていた品目{"と値段" if priced else ""}です。催しによって変わることがあります。</p>'
    look = "".join(f"<div><h3>{E(a)}</h3><p>{E(b)}</p></div>" for a, b in c["look"])
    ev = ""
    if c["events"]:
        ev = '<section class="blk"><h2>旅マルのイベントに出た記録</h2><ol class="log">' + "".join(f"<li><time>{E(a)}</time><span>{E(b)}</span></li>" for a, b in c["events"]) + "</ol></section>"
    if c["size"] == "軽自動車":
        lot = f'<section class="blk"><h2>停める広さ</h2>{KEI}</section>'
    else:
        lot = '<section class="blk"><h2>停める広さ</h2><p>軽自動車より大きいトラックです。駐車場1台分（5.0m×2.5m）では足りないことがあるので、入口の幅と高さ、曲がり角の広さを先に測っておくと話が早く進みます。測り方が分からなければ、会場の図面か写真を送ってください。</p></section>'
    pairs = "".join(card(BY[p], up) for p in c["pair"])
    head = ld({"@type": "WebPage", "name": title, "description": desc, "url": url, "inLanguage": "ja", "datePublished": TODAY, "dateModified": TODAY, "publisher": ORG, "primaryImageOfPage": {"@type": "ImageObject", "url": img, "width": w, "height": h},
               "mainEntity": {"@type": "FoodEstablishment", "name": c["name"], **({"alternateName": c["sub"]} if c["sub"] else {}), "description": c["lead"], "image": img, "servesCuisine": g0.split("・"),
                              "hasMenu": {"@type": "Menu", "hasMenuItem": [{"@type": "MenuItem", "name": m[0]} for m in c["menu"]]}}})
    body = f'''<main class="zk{" dk" if dark(c["c"]) else ""}" style="--c:{c["c"]}"><div class="w crumb"><a href="{up}">旅マル</a> ／ <a href="../">キッチンカー図鑑</a> ／ {E(c["name"])}</div>
<article class="w one">
<div class="hero"><div class="ph"><span class="aw"></span><img src="{up}img/zk-{c["id"]}.webp" alt="{E(c["body"])}で{E(g0)}を売る{E(c["name"])}" width="{w}" height="{h}" fetchpriority="high" style="view-transition-name:zk-{c["id"]}"></div>
<div class="plate"><span class="no">No.{i + 1:02d}</span><h1>{E(c["name"])}{f'<small>{E(c["sub"])}</small>' if c["sub"] else ""}</h1><p class="ld">{E(c["lead"])}</p>
<dl><div><dt>品目</dt><dd>{E(g0)}</dd></div><div><dt>大きさ</dt><dd>{c["size"]}</dd></div><div><dt>見た目</dt><dd>{E(c["body"])}</dd></div></dl>
<div class="act"><a class="call" href="{up}contact.html?cars={c["id"]}" data-call="{c["id"]}">この車を呼ぶ相談をする</a>{pick(c, "wide", "候補に入れる")}</div></div></div>
<div class="cols"><div>
<section class="blk"><h2>見どころ</h2><div class="look">{look}</div></section>
{ev}
<section class="blk"><h2>こんな会場に</h2><p>{E(c["fit"])}</p></section>
{lot}
</div><section class="blk mn"><h2>お品書き</h2><ul class="menu">{menu}</ul>{cap}</section></div>
<section class="blk"><h2>いっしょに呼ぶなら</h2><p>品目が重ならない車を選びました。2〜3台まとめて相談できます。</p><ul class="grid sm">{pairs}</ul></section>
<section class="blk"><h2>席やテントも、まとめて頼めます</h2><p>旅マルを運営しているのはイベント会社です。車を呼ぶだけでなく、座る場所や雨よけ、企画と当日の運営まで引き受けています。</p>
<ul class="gear"><li><img src="{up}img/q7.jpg" alt="木の机と椅子" width="640" height="480" loading="lazy"><b>机と椅子</b></li><li><img src="{up}img/q6.jpg" alt="青と白の大型テント" width="640" height="480" loading="lazy"><b>大型テント</b></li><li><img src="{up}img/q1.jpg" alt="木製のヒュッテ" width="640" height="480" loading="lazy"><b>木製ヒュッテ</b></li></ul></section>
<nav class="pn" aria-label="前後の車"><a href="../{prev["id"]}/">← {E(prev["name"])}</a><a href="../">一覧</a><a href="../{nxt["id"]}/">{E(nxt["name"])} →</a></nav>
<p class="own">お店の方へ：内容の直しや写真の差し替え、掲載の取りやめは<a href="{LINE}">公式LINE</a>で受け付けています。</p>
</article></main>'''
    return page(up, title, desc, url, img, head, body)


def index():
    rows = [("クレープ", 96, 16), ("ケバブ", 62, 13), ("ホットドッグ", 60, 18), ("ハンバーガー", 49, 14), ("タコス", 33, 6), ("焼きそば", 29, 15), ("からあげ", 24, 23)]
    tb = "".join(f'<tr><th scope="row">{a}</th><td><i style="width:calc((100% - 52px)*{v / 96:.3f})"></i><b>{v}票</b></td><td>{n}店</td></tr>' for a, v, n in rows)
    faq = [("キッチンカーを呼ぶのにいくらかかりますか？", "旅マルでは、募集主様の相談と掲載、出店者の紹介手数料は0円です。企画や運営の代行も頼む場合は、内容に合わせて見積もります。"),
           ("図鑑の車は、必ず呼べますか？", "日程と場所をうかがってから、お店に都合を確かめます。先約があるときは、品目の近い車をご案内します。"),
           ("図鑑にない品目も頼めますか？", "頼めます。提携している事業者は1,500を超えるので、品目と台数を教えてください。"),
           ("車が入れない会場でも呼べますか？", "テント屋台で出店できます。搬入経路と電源の有無を教えてください。"),
           ("どの地域で呼べますか？", "関東全域、名古屋、静岡、山梨、福島に対応しています。")]
    title = f"キッチンカー図鑑。写真とメニューで選べる{N}台"
    desc = f"キッチンカーを写真とメニューから選べる図鑑です。クレープ、ケバブ、カレー、ザンギなど{N}台の品目、値段、車の大きさ、出たイベントを1台ずつ紹介。気になる車を選んで、まとめて呼ぶ相談ができます。"
    url = BASE + "/kitchencar/"
    head = ld({"@type": "CollectionPage", "name": title, "description": desc, "url": url, "inLanguage": "ja", "datePublished": TODAY, "dateModified": TODAY, "publisher": ORG,
               "mainEntity": {"@type": "ItemList", "numberOfItems": N, "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": full(c), "url": f'{url}{c["id"]}/'} for i, c in enumerate(CARS)]}})
    head += ld({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    kinds = "".join(f'<button type="button" class="pill" data-f="kind" data-v="{k}" aria-pressed="false">{k}</button>' for k in ["食事", "軽食", "スイーツ", "飲み物"])
    sizes = "".join(f'<button type="button" class="pill" data-f="size" data-v="{k}" aria-pressed="false">{k}</button>' for k in ["軽自動車", "トラック"])
    cards = "".join(card(c, "../", lazy=i > 3) for i, c in enumerate(CARS))
    body = f'''<main class="zk"><div class="w crumb"><a href="../">旅マル</a> ／ キッチンカー図鑑</div>
<div class="w hub"><h1>キッチンカー図鑑</h1><p class="ld">写真とお品書きで選べる{N}台。気になる車に「呼びたい」を押すと、まとめて相談できます。</p>
<div class="flt" role="search"><input type="search" id="q" placeholder="ケバブ、かき氷、店の名前" aria-label="図鑑の中を探す"><div class="pills">{kinds}<span class="sep"></span>{sizes}</div></div>
<p class="cnt" aria-live="polite"><b id="cnt">{N}</b>台</p>
<ul class="grid" id="grid">{cards}</ul>
<p class="none" id="none" hidden>図鑑にはまだいません。1,500を超える提携先から探せるので、<a href="../contact.html">品目を書いて相談してください</a>。</p></div>
<article class="post">
<h2>食べたい人が多いのはクレープ、出店が多いのはカレー</h2>
<p>500人に「キッチンカーで買って食べたい料理」を聞いた調査の票数と、旅マルのイベントに出た488店の品目を並べました。</p>
<table class="rk"><thead><tr><th>品目</th><th>食べたい人</th><th>出た店</th></tr></thead><tbody>{tb}</tbody></table>
<p class="cap">票数：NEXER・グリーンオート調べ（2026年7月、全国の男女500人）。出た店：旅マル調べ（2022年12月〜2026年5月、テント屋台を含む。複数の品目を売る店はそれぞれに数え、タコスにはタコライスとブリトーを含む）。</p>
<p>クレープは票が最多なのに、出た店は16店でした。タコスも33票に対して6店です。一方、カレーは調査の上位10品目に入っていませんが、出た店は45店で最多でした。カレーフェスを何度も開いてきた旅マルならではの偏りです。</p>
<h2>選ぶときの3つの見方</h2>
<p><b>品目を重ねない。</b>2台なら食事とスイーツ、3台ならそこに飲み物か軽食を足すと、お客さんが店を回りやすくなります。</p>
<p><b>季節に合わせる。</b>夏はかき氷、冬は焼き芋。<a href="shoshogun/">湘南 焼笑群</a>のように両方を扱う車なら、気温が読みにくい時期にも呼びやすくなります。</p>
<p><b>車の大きさを先に測る。</b>軽自動車の規格は長さ3.4m、幅1.48m、高さ2.0m以下です。荷台に箱を載せた車は背が高くなることがあるので、入口の高さと、看板やお客さんの列を置く場所も見ておきます。</p>
<h2>よくある質問</h2>
{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faq)}
<h2>あわせて読みたい</h2>
<ul class="ty"><li><a href="../column/kitchencar-5000.html">キッチンカーは全国5,000店超。それでも出店場所が足りない理由</a></li><li><a href="../#scene">キッチンカーを呼べる場所</a></li><li><a href="../#price">旅マルの料金</a></li></ul>
<div class="srcs"><h2>出典</h2><ul><li><a href="https://maidonanews.jp/article/16892799">まいどなニュース：キッチンカーで食べたい料理の調査</a></li><li><a href="https://wwwtb.mlit.go.jp/tohoku/mg/navi/navi_sb01.html">国土交通省 東北運輸局：自動車の種類</a></li></ul></div>
</article></main>
<section class="cta"><div class="w"><div class="g"><div class="cc"><span class="lb" style="background:#c4321a;color:#fffdf8">募集主様向け｜主催者・デベロッパー</span><b>キッチンカーを呼びたい方</b><a href="../contact.html" style="background:#c4321a;color:#fffdf8">フォームで相談する</a></div><div class="cc"><span class="lb" style="background:#ffc533;color:#1e1b18">出店者様向け｜キッチンカー・屋台・物販</span><b>自分の車も図鑑に載せたい方</b><a href="{LINE}" style="background:#ffc533;color:#1e1b18">LINEで出店者登録</a></div></div></div></section>'''
    return page("../", title, desc, url, f"{BASE}/img/zk-fry.webp", head, body)


CSS = '''@view-transition{navigation:auto}
.zk{--c:#ffc533;display:block}.zk .aw{display:block;height:12px;background:repeating-linear-gradient(90deg,var(--c) 0 20px,#fffdf8 20px 40px);border-bottom:1.5px solid #1e1b18}
.zk .no{font-family:'Archivo',sans-serif;font-weight:800;letter-spacing:.02em;line-height:1.2}
.zk .cap{font-size:12.5px;color:#5a534c;line-height:1.7}
.hub h1{margin:6px 0 2px;font-size:clamp(28px,5vw,48px);font-weight:900;line-height:1.3;letter-spacing:.03em}.zk .ld{margin:0;font-size:clamp(15px,1.8vw,17px);line-height:1.8}
.flt{display:grid;gap:10px;margin:14px 0 6px}.flt input{width:100%;min-height:46px;padding:0 16px;font:inherit;font-size:16px;border:1.5px solid #1e1b18;border-radius:10px;background:#fffdf8;color:#1e1b18}
.pills{display:flex;gap:8px;overflow-x:auto;padding:2px 0;scrollbar-width:none;align-items:center}.pills .pill{min-height:40px}.sep{flex:none;width:1.5px;height:22px;background:#cfc6b5}
.cnt{margin:0 0 8px;font-size:13px;font-weight:700}.cnt b{font-family:'Archivo',sans-serif;font-size:20px;margin-right:2px}.none{padding:26px 0}
.grid{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,1fr);gap:14px 12px}
.card{position:relative;display:flex;flex-direction:column}.card[hidden]{display:none}.card>a{display:flex;flex-direction:column;flex:1;text-decoration:none;background:#fffdf8;border:1.5px solid #1e1b18;border-radius:12px;overflow:hidden;padding-bottom:46px}
.card img{display:block;width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;border-bottom:1.5px solid #1e1b18}
.card .no{padding:8px 10px 0;font-size:12px;color:#5a534c}.card b{padding:0 10px;font-size:clamp(15px,1.7vw,18px);font-weight:900;line-height:1.4}.card .gn{padding:2px 10px 0;font-size:12.5px;line-height:1.55}
.card .sz{position:absolute;left:10px;bottom:13px;font-size:12px;font-weight:700;color:#5a534c;line-height:1.5}
.pick{position:absolute;right:8px;bottom:8px;min-height:32px;padding:0 12px;font:inherit;font-size:12.5px;font-weight:900;line-height:1;border:1.5px solid #c4321a;border-radius:6px;background:#fffdf8;color:#c4321a;cursor:pointer}
.pick::after{content:"";position:absolute;inset:-6px}
.pick[aria-pressed=true]{background:#c4321a;color:#fffdf8;transform:rotate(-5deg)}
.pick.wide{position:relative;right:auto;bottom:auto;min-height:48px;padding:0 20px;font-size:14.5px;border-radius:10px;background:#fffdf8}.pick.wide[aria-pressed=true]{background:#c4321a}
.one{padding-top:8px}.hero{border:2px solid #1e1b18;border-radius:16px;overflow:hidden;background:var(--c)}.ph{background:#1e1b18}.ph img{display:block;width:100%;height:auto;max-height:640px;object-fit:cover}
.plate{padding:16px 16px 18px;border-top:2px solid #1e1b18;color:#1e1b18}.dk .plate{color:#fffdf8}.plate .no{font-size:15px}.plate h1{margin:2px 0 6px;font-size:clamp(25px,3.6vw,38px);font-weight:900;line-height:1.3;letter-spacing:.01em}.plate h1 small{display:block;font-size:13px;font-weight:700;letter-spacing:.08em}
.plate dl{margin:12px 0 16px;border-top:1.5px solid currentColor}.plate dl div{display:flex;gap:12px;border-bottom:1.5px solid currentColor;padding:6px 0;line-height:1.6}.plate dt{flex:none;width:4em;font-size:13px;font-weight:700}.plate dd{margin:0;font-weight:700;font-size:15px}
.act{display:flex;flex-wrap:wrap;gap:10px}.call{flex:1 1 220px;display:inline-flex;align-items:center;justify-content:center;min-height:50px;padding:0 18px;border-radius:10px;background:#1e1b18;color:#fffdf8;font-weight:900;text-decoration:none}.dk .call{background:#ffc533;color:#1e1b18}
.blk{margin:clamp(26px,4vw,44px) 0 0}.blk h2{margin:0 0 10px;font-size:clamp(19px,2.3vw,24px);font-weight:900;line-height:1.45}.blk p{margin:0 0 10px;line-height:1.9}
.look{display:grid;gap:16px}.look h3{margin:0 0 2px;font-size:16.5px;font-weight:900;line-height:1.5}.look p{margin:0}
.menu{list-style:none;margin:0 0 8px;padding:4px 16px;background:#fffdf8;border:1.5px solid #1e1b18;border-radius:12px}.menu li{display:flex;align-items:baseline;gap:8px;padding:10px 0;border-bottom:1px solid #e6dfd2;font-weight:700;line-height:1.5}.menu li:last-child{border:0}.menu i{flex:1;min-width:14px;border-bottom:2px dotted #b9b0a1}.menu b{font-family:'Archivo','Zen Kaku Gothic New',sans-serif;font-weight:800;white-space:nowrap}
.log{list-style:none;margin:0;padding:0}.log li{display:flex;gap:14px;padding:9px 0;border-bottom:1px solid #d9d0c0;line-height:1.6}.log time{flex:none;width:8em;font-weight:700;font-size:14px}
.lot{margin:0}.lot svg{display:block;width:100%;max-width:520px;height:auto}.lot figcaption{font-size:13.5px;line-height:1.8;margin-top:6px;max-width:520px}
.gear{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.gear img{display:block;width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;border-radius:10px}.gear b{display:block;font-size:13.5px;line-height:1.6;margin-top:4px}
.pn{display:grid;grid-template-columns:1fr auto 1fr;gap:10px;margin:34px 0 0;border-top:1.5px solid #1e1b18;padding-top:6px;font-size:14px;font-weight:700}.pn a{padding:10px 0;text-decoration:none;line-height:1.5}.pn a:last-child{text-align:right}.own{margin:14px 0 40px;font-size:13px;color:#5a534c;line-height:1.8}
.pickbar{position:fixed;left:0;right:0;bottom:0;z-index:20;background:#1e1b18;color:#fffdf8;padding:10px 0 calc(10px + env(safe-area-inset-bottom))}.pickbar[hidden]{display:none}.pickbar .w{display:flex;align-items:center;justify-content:space-between;gap:12px}.pickbar p{margin:0;font-size:14px;font-weight:700;line-height:1.4}.pickbar b{font-family:'Archivo',sans-serif;font-size:22px;color:#ffc533;margin-right:3px}.pickbar a{display:inline-flex;align-items:center;min-height:46px;padding:0 20px;border-radius:10px;background:#c4321a;color:#fffdf8;font-weight:900;text-decoration:none;white-space:nowrap}body.has-pick footer{padding-bottom:110px}
.rk{width:100%;border-collapse:collapse;font-size:14.5px;line-height:1.6;margin:0 0 6px}.rk th,.rk td{padding:7px 6px;border-bottom:1px solid #e6dfd2;text-align:left;vertical-align:middle}.rk thead th{font-size:12px;color:#5a534c}.rk tbody th{white-space:nowrap;font-weight:700}.rk td:nth-child(2){width:50%}.rk i{display:inline-block;height:12px;background:#c4321a;border-radius:0 4px 4px 0;vertical-align:middle;margin-right:8px}.rk td:last-child{white-space:nowrap}
.ty{margin:0 0 14px;padding:0;list-style:none}.ty li{padding:8px 0;border-bottom:1px solid #e6dfd2;line-height:1.7}details{border-bottom:1px solid #e6dfd2}summary{padding:12px 0;font-weight:700;cursor:pointer;line-height:1.6}details p{padding:0 0 4px}
@media(max-width:480px){.grid.sm{grid-auto-flow:column;grid-template-columns:none;grid-auto-columns:62%;overflow-x:auto;scroll-snap-type:x proximity;padding-bottom:6px}.grid.sm .card{scroll-snap-align:start}}
@media(max-width:959px){.cols{display:flex;flex-direction:column}.cols .mn{order:-1}}
@media(min-width:760px){.grid{grid-template-columns:repeat(3,1fr);gap:20px 18px}.flt{grid-template-columns:minmax(240px,340px) 1fr;align-items:center}.look{grid-template-columns:1fr 1fr;gap:26px}.menu li{font-size:15.5px}}
@media(min-width:960px){.hero{display:grid;grid-template-columns:minmax(0,1.55fr) minmax(320px,1fr)}.ph{display:flex;flex-direction:column}.ph img{flex:1;min-height:0;height:100%}.plate{border-top:0;border-left:2px solid #1e1b18;padding:26px 26px 28px;display:flex;flex-direction:column;justify-content:center}.cols{display:grid;grid-template-columns:minmax(0,1.55fr) minmax(320px,1fr);gap:0 44px;align-items:start}}
@media(min-width:1080px){#grid{grid-template-columns:repeat(4,1fr)}}
@media(prefers-reduced-motion:no-preference){.pick{transition:transform .18s cubic-bezier(.3,1.6,.5,1),background .12s}.card img{transition:transform .35s}.card>a:hover img{transform:scale(1.03)}html{scroll-behavior:smooth}}
@media(prefers-reduced-motion:reduce){@view-transition{navigation:none}}
'''

JS = '''(function(){
var K="tm_pick",d=document;
function get(){try{var a=JSON.parse(localStorage.getItem(K)||"[]");return Array.isArray(a)?a.filter(function(x){return /^[a-z]+$/.test(x)}):[]}catch(e){return[]}}
function set(a){try{localStorage.setItem(K,JSON.stringify(a))}catch(e){}}
function ev(n,p){if(window.gtag)gtag("event",n,p||{})}
var mem=get();
function draw(){
  d.querySelectorAll("[data-pick]").forEach(function(b){var on=mem.indexOf(b.dataset.pick)>=0;b.setAttribute("aria-pressed",on);b.firstElementChild.textContent=on?"選択中":b.dataset.l});
  var bar=d.querySelector(".pickbar");if(!bar)return;
  bar.hidden=!mem.length;d.body.classList.toggle("has-pick",!!mem.length);
  bar.querySelector("[data-n]").textContent=mem.length;
  var a=bar.querySelector("[data-go]");a.href=a.getAttribute("href").split("?")[0]+"?cars="+mem.join(",");
}
d.addEventListener("click",function(e){
  var b=e.target.closest("[data-pick]");
  if(b){var i=mem.indexOf(b.dataset.pick);if(i>=0)mem.splice(i,1);else{mem.push(b.dataset.pick);ev("zukan_pick",{car:b.dataset.pick})}set(mem);draw();return}
  var c=e.target.closest("[data-call]");if(c)ev("zukan_consult",{car:c.dataset.call});
  if(e.target.closest("[data-go]"))ev("zukan_consult",{car:mem.join(",")});
});
window.addEventListener("pageshow",function(){mem=get();draw()});
draw();
var g=d.getElementById("grid");if(!g)return;
var f={kind:"",size:""},q=d.getElementById("q"),cards=[].slice.call(g.children);
function norm(s){return s.toLowerCase().normalize("NFKC").replace(/[\\u3041-\\u3096]/g,function(c){return String.fromCharCode(c.charCodeAt(0)+96)})}
cards.forEach(function(c){c._w=norm(c.dataset.words)});
function run(){var t=norm(q.value.trim()).split(/\\s+/),n=0;
  cards.forEach(function(c){var ok=(!f.kind||c.dataset.kind.split(" ").indexOf(f.kind)>=0)&&(!f.size||c.dataset.size===f.size)&&t.every(function(x){return c._w.indexOf(x)>=0});c.hidden=!ok;if(ok)n++});
  d.getElementById("cnt").textContent=n;d.getElementById("none").hidden=n>0}
q.addEventListener("input",run);
d.querySelectorAll("[data-f]").forEach(function(b){b.addEventListener("click",function(){var k=b.dataset.f,on=f[k]===b.dataset.v;f[k]=on?"":b.dataset.v;
  d.querySelectorAll('[data-f="'+k+'"]').forEach(function(x){x.setAttribute("aria-pressed",f[k]===x.dataset.v)});run()})});
if(q.value)run();
})();
'''

CS, CE = "<!--zukan:start-->", "<!--zukan:end-->"


def contact():
    """図鑑から来たとき、選んだ車の名前を相談内容に入れておく。"""
    p = ROOT / "contact.html"
    s = re.sub(re.escape(CS) + ".*?" + re.escape(CE) + "\n?", "", p.read_text(encoding="utf-8"), flags=re.S)
    names = json.dumps({c["id"]: c["name"] for c in CARS}, ensure_ascii=False)
    js = f'''{CS}<script>(function(){{var m={names},v=(new URLSearchParams(location.search).get("cars")||"").split(",").filter(function(x){{return Object.prototype.hasOwnProperty.call(m,x)}}).map(function(x){{return m[x]}});var t=document.getElementById("yk-body");if(v.length&&t&&!t.value)t.value="呼びたい車："+v.join(" ／ ")+"\\n\\n開催日：\\n場所：\\n来場者の見込み：\\n"}})();</script>{CE}
'''
    assert s.count("</body>") == 1
    p.write_text(s.replace("</body>", js + "</body>"), encoding="utf-8")


def main():
    out = ROOT / "kitchencar"
    out.mkdir(exist_ok=True)
    (out / "zukan.css").write_text(CSS, encoding="utf-8")
    (out / "zukan.js").write_text(JS, encoding="utf-8")
    (out / "index.html").write_text(index(), encoding="utf-8")
    for c in CARS:
        (out / c["id"]).mkdir(exist_ok=True)
        (out / c["id"] / "index.html").write_text(detail(c), encoding="utf-8")
    contact()
    print(f"図鑑 {N}台を書き出しました")


if __name__ == "__main__":
    main()
