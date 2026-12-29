#!/usr/bin/env python3
"""キッチンカー図鑑を作る。車の情報は tools/zukan.json、写真は img/zk-<id>.webp（車）、img/zk-<id>-<番号>.webp（料理など）、それぞれの -s.webp が小さい版。
使い方：python3 tools/zukan.py && python3 tools/seo.py
作るもの：kitchencar/index.html、kitchencar/<id>/index.html、kitchencar/zukan.css・zukan.js、contact.html の車名の対応表。
載せるのは、写真と、写真か公開ページで裏の取れる情報だけ。売上・連絡先・管理番号は書かない（このリポジトリは公開）。"""
import html, json, os, re
from itertools import zip_longest
from pathlib import Path

import zukan_bg

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://stalls.pavilitas.co.jp"
CARS = json.loads((ROOT / "tools/zukan.json").read_text(encoding="utf-8"))
if os.environ.get("ZUKAN_WAIT"):  # 準備中のお店も足して確認用を作るとき
    CARS = [c for t in zip_longest(json.loads(Path(os.environ["ZUKAN_WAIT"]).read_text(encoding="utf-8")), CARS) for c in t if c]
BY = {c["id"]: c for c in CARS}
N = len(CARS)
TODAY = "2026-12-25"
LINE = "https://line.me/R/ti/p/@711drrhq"
E = html.escape

src = (ROOT / "column/kitchencar-5000.html").read_text(encoding="utf-8")
ICON = re.search(r'<link rel="icon"[^>]*>', src).group(0)
FONTS = "https://fonts.googleapis.com/css2?family=Archivo:wght@700;800&family=Zen+Kaku+Gothic+New:wght@400;500;700;900&display=swap"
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
    """白い文字のほうが読みやすい色か（明度の対比で決める）。"""
    f = lambda v: v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
    r, g, b = (f(int(hexc[i:i + 2], 16) / 255) for i in (1, 3, 5))
    return .2126 * r + .7152 * g + .0722 * b < .179


def page(up, title, desc, url, image, extra_head, body, sticky=True):
    bar = f'''<div class="pickbar" hidden><div class="w"><p><b data-n>0</b>店を選んでいます</p><a href="{up}contact.html" data-go>まとめて相談する</a></div></div>''' if sticky else ""
    return f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}｜旅マル</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}"><meta property="og:url" content="{url}"><meta property="og:type" content="article"><meta property="og:title" content="{E(title)}｜旅マル"><meta property="og:description" content="{E(desc)}"><meta property="og:image" content="{image}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="{FONTS}" rel="stylesheet"><link rel="stylesheet" href="{up}column/style.css"><link rel="stylesheet" href="{up}kitchencar/zukan.css">
{extra_head}
{ICON}{GA}
</head><body>
<header class="top"><div class="w"><a class="logo" href="{up}"><img src="{up}img/logo-tabimaru.webp" alt="旅マル" width="620" height="187"><span class="tg">キッチンカーと屋台を呼べる</span></a><a class="go" href="{up}contact.html">お店を呼ぶ相談</a></div></header>
{body}
<footer><div class="w"><div class="g"><div><h4>サービス</h4><a href="{up}">旅マル トップ</a><a href="{up}kitchencar/">キッチンカーと屋台の図鑑</a><a href="{up}#scene">呼べる場所</a><a href="{up}#price">料金</a></div><div><h4>読みもの</h4><a href="{up}column/">旅マル マガジン</a></div><div><h4>その他</h4><a href="{up}contact.html">お問い合わせ（募集主様）</a><a href="{LINE}">LINE（出店者様）</a></div></div><p style="margin:18px 0 0;color:#cfc8bb">運営：Pavilitas株式会社</p></div></footer>
{bar}
<script src="{up}kitchencar/zukan.js" defer></script>
</body></html>
'''


def pick(c, cls="", label="呼びたい"):
    return f'<button type="button" class="pick {cls}" data-pick="{c["id"]}" data-l="{label}" aria-pressed="false" aria-label="{E(c["name"])}を候補に入れる"><span>{label}</span></button>'


def iscar(c):
    """キッチンカーか（テントで出るお店は size が「屋台」）。"""
    return c["size"] != "屋台"


def form(c):
    """出店の形。物販のお店は屋台と分ける。"""
    return "物販・体験" if c["kind"][0] == "物販" else "キッチンカー" if iscar(c) else "屋台"


def nums(c):
    """料理と車の写真番号（車の全体写真 0 を除く）。"""
    return [d[0] for d in c["dishes"] if d[0]] + [x[0] for x in c["shots"]]


def card(c, up, lazy=True):
    no = CARS.index(c) + 1
    words = " ".join([c["name"], c["sub"], c["genre"], c["body"], c["size"], c["base"], c["model"]] + [m[1] for m in c["dishes"]] + c["also"]).lower()
    ld_ = ' loading="lazy"' if lazy else ""
    return f"""<li class="card" style="--c:{c["c"]}" data-kind="{E(" ".join(c["kind"]))}" data-size="{form(c)}" data-base="{c["base"]}" data-words="{E(words)}"><a href="{up}kitchencar/{c["id"]}/"><span class="cp"><span class="aw"></span><img src="{up}img/zk-{c["id"]}-s.webp" alt="{E(c["genre"])}の{"キッチンカー" if iscar(c) else "屋台"} {E(c["name"])}" width="560" height="420"{ld_} style="view-transition-name:zk-{c["id"]}"></span><span class="no">No.{no:02d}</span><b>{E(c["name"])}</b><span class="gn">{E(c["genre"])}</span><span class="sz">{c["base"]}・{c["size"]}</span></a>{pick(c)}</li>"""


def dim_of(c):
    """会場の図に使う車の大きさ（m）と、その根拠の書き方。"""
    if c["dim"]:
        return c["dim"][0], c["dim"][1], "この車の実寸"
    if c["size"] == "軽自動車":
        return 3.4, 1.48, "軽自動車の規格いっぱい"
    return 4.7, 1.7, "小型トラックの目安"


def lot(c):
    """会場に置いた様子を上から見た図。1m=58px。広さは3段階で切り替えられる。"""
    if not iscar(c):
        return lot_tent(c)
    L, W, src_ = dim_of(c)
    m = 58
    l, w = L * m, W * m
    x, y = 60 + (290 - l) / 2, 30 + (145 - w) / 2 - 8
    ink = "#1e1b18"
    light = "#fffdf8"
    stall = lambda a, b_: f'<rect x="{a}" y="{b_}" width="290" height="145" fill="{light}" stroke="{ink}" stroke-width="2.5" stroke-dasharray="9 8"/>'
    n = max(3, round(l * .62 / 20))
    ax = x + l * .32
    aw = "".join(f'<path d="M{ax + i * 20:.0f} {y + w:.0f}h20v26a10 10 0 0 1-20 0z" fill="{"var(--c)" if i % 2 == 0 else light}" stroke="{ink}" stroke-width="2"/>' for i in range(n))
    car = f"""<rect x="{x:.0f}" y="{y:.0f}" width="{l:.0f}" height="{w:.0f}" rx="12" fill="var(--c)" stroke="{ink}" stroke-width="3"/><path d="M{x + l * .1:.0f} {y + 9:.0f}h{l * .12:.0f}v{w - 18:.0f}h-{l * .12:.0f}q-8-{(w - 18) / 2:.0f} 0-{w - 18:.0f}z" fill="{light}" stroke="{ink}" stroke-width="2"/><path d="M{x + l * .28:.0f} {y:.0f}v{w:.0f}" stroke="{ink}" stroke-width="2.5"/><rect x="{x + l * .6:.0f}" y="{y + w * .3:.0f}" width="34" height="26" rx="4" fill="{light}" stroke="{ink}" stroke-width="2"/>{aw}"""
    man = lambda a, b_, c_: f'<g transform="translate({a} {b_})"><ellipse rx="14" ry="8.5" fill="{c_}" stroke="{ink}" stroke-width="2"/><circle r="6" fill="{ink}"/></g>'
    cols = ["#c4321a", "#ffc533", "#fffdf8", "#7fae9a", "#c4321a", "#ffc533", "#fffdf8"]
    line = "".join(man(ax + 34 - (0 if i < 3 else (i - 2) * 34 if ax + 34 - (i - 2) * 34 > 78 else 0), y + w + 52 + min(i, 2) * 27, cols[i]) for i in range(5))
    table = lambda a, b_: f'<g transform="translate({a} {b_})"><rect x="-27" y="-15" width="54" height="30" rx="3" fill="#d9b98a" stroke="{ink}" stroke-width="2"/>' + "".join(f'<circle cx="{p}" cy="{q}" r="6.5" fill="{light}" stroke="{ink}" stroke-width="2"/>' for p in (-14, 14) for q in (-25, 25)) + "</g>"
    tent = f'<g transform="translate(420 42)"><rect width="174" height="174" fill="#fffdf8" stroke="{ink}" stroke-width="3"/>' + "".join(f'<path d="M{i * 29} 0h14.5v174h-14.5z" fill="#c4321a" opacity=".9"/>' for i in range(6)) + f'<path d="M0 0l174 174M174 0L0 174" stroke="{ink}" stroke-width="2"/></g>'
    svg = f"""<svg viewBox="0 0 700 350" role="img" aria-label="{E(c["name"])}を会場に置いた様子を上から見た図"><g>{stall(60, 30)}</g><g data-lv="2">{stall(60, 175)}</g><g data-lv="3">{stall(350, 30)}{stall(350, 175)}{tent}{table(402, 275)}{table(494, 275)}{table(586, 275)}</g>{car}<g data-lv="2">{line}</g></svg>"""
    fit = "駐車場1台分（5.0m×2.5m）に収まります。" if c["size"] == "軽自動車" else "長さは駐車場1台分（5.0m）とほぼ同じです。入口の幅と高さも先に測っておくと安心です。"
    t = [("車だけ", f"{src_}（長さ{L}m×幅{W}m）で描いています。{fit}"),
         ("並ぶ場所も", "販売口の前にもう1台分あけると列ができても通路をふさぎません。人通りの多い会場におすすめの広さです。"),
         ("席とテントも", "3m四方のテントと机を3つ置いて駐車場4台分です。雨の日も食べる場所に困りません。")]
    btn = "".join(f'<button type="button" class="pill" data-lot="{i + 1}" aria-pressed="{"true" if i == 2 else "false"}">{a}</button>' for i, (a, _) in enumerate(t))
    txt = "".join(f'<p data-lt="{i + 1}"{"" if i == 2 else " hidden"}>{b_}</p>' for i, (_, b_) in enumerate(t))
    return f'<div class="lot" data-now="3"><div class="lb">{btn}</div>{svg}<div class="lt">{txt}</div></div>'


def lot_tent(c):
    """テントで出るお店を上から見た図。1m=58px。"""
    M = 2 if c["model"].startswith("2m") else 3
    ink, light, t = "#1e1b18", "#fffdf8", M * 58
    x, y = 60 + (290 - t) / 2, 26
    roof = f'<g transform="translate({x:.0f} {y})"><rect width="{t}" height="{t}" fill="{light}" stroke="{ink}" stroke-width="3"/>' + "".join(f'<path d="M{k * t / 6:.1f} 0h{t / 12:.1f}v{t}h-{t / 12:.1f}z" fill="var(--c)"/>' for k in range(6)) + f'<path d="M0 0l{t} {t}M{t} 0L0 {t}" stroke="{ink}" stroke-width="2"/></g>'
    desk = f'<rect x="{x + 8:.0f}" y="{y + t + 5}" width="{t - 16}" height="20" rx="3" fill="#d9b98a" stroke="{ink}" stroke-width="2"/>'
    cols = ["#c4321a", "#ffc533", "#fffdf8", "#7fae9a", "#c4321a"]
    line = "".join(f'<g transform="translate({x + t / 2 + (0 if k < 3 else (k - 2) * 34):.0f} {y + t + 48 + min(k, 2) * 27})"><ellipse rx="14" ry="8.5" fill="{cols[k]}" stroke="{ink}" stroke-width="2"/><circle r="6" fill="{ink}"/></g>' for k in range(5))
    table = lambda a, b_: f'<g transform="translate({a} {b_})"><rect x="-27" y="-15" width="54" height="30" rx="3" fill="#d9b98a" stroke="{ink}" stroke-width="2"/>' + "".join(f'<circle cx="{p}" cy="{q}" r="6.5" fill="{light}" stroke="{ink}" stroke-width="2"/>' for p in (-14, 14) for q in (-25, 25)) + "</g>"
    seat = f'<g transform="translate(420 26)"><rect width="174" height="174" fill="{light}" stroke="{ink}" stroke-width="3"/>' + "".join(f'<path d="M{k * 29} 0h14.5v174h-14.5z" fill="#c4321a" opacity=".9"/>' for k in range(6)) + f'<path d="M0 0l174 174M174 0L0 174" stroke="{ink}" stroke-width="2"/></g>'
    svg = f'''<svg viewBox="0 0 700 350" role="img" aria-label="{E(c["name"])}を会場に置いた様子を上から見た図">{roof}{desk}<g data-lv="2">{line}</g><g data-lv="3">{seat}{table(402, 262)}{table(507, 262)}{table(612, 262)}</g></svg>'''
    say = "このお店のテント" if c["model"][0] in "23" else "出店で多いテント"
    t_ = [("テントだけ", f"{say}（{M}m四方）で描いています。車が入れない場所にも置けます。"),
          ("並ぶ場所も", "売り場の前を3mほどあけると列ができても通路をふさぎません。"),
          ("席とテントも", "となりに3m四方のテントと机を3つ足しました。雨の日も過ごせる場所になります。")]
    btn = "".join(f'<button type="button" class="pill" data-lot="{k + 1}" aria-pressed="{"true" if k == 2 else "false"}">{a}</button>' for k, (a, _) in enumerate(t_))
    txt = "".join(f'<p data-lt="{k + 1}"{"" if k == 2 else " hidden"}>{b_}</p>' for k, (_, b_) in enumerate(t_))
    return f'<div class="lot" data-now="3"><div class="lb">{btn}</div>{svg}<div class="lt">{txt}</div></div>'


def pic(up, cid, n, alt, cls="", eager=False):
    rel = f"img/zk-{cid}-{n}.webp" if n else f"img/zk-{cid}.webp"
    w, h = size_of(rel)
    return f'<img{f" class={cls}" if cls else ""} src="{up}{rel}" alt="{E(alt)}" width="{w}" height="{h}"{"" if eager else " loading=lazy"}>'


def zoom(up, cid, n, alt, k, cls=""):
    """押すと大きく見られる写真。"""
    return f'<button type="button" class="zm {cls}" data-z="{k}" aria-label="{E(alt)}の写真を大きく見る">{pic(up, cid, n, alt)}</button>'


def near(c):
    """料理の種類が近い車を先に、6台。"""
    i = CARS.index(c)
    rest = [CARS[(i + k) % N] for k in range(1, N)]
    return sorted(rest, key=lambda x: -len(set(x["kind"]) & set(c["kind"])))[:6]


def detail(c):
    i = CARS.index(c)
    up, cid, g0, nm = "../../", c["id"], c["genre"], c["name"]
    url = f"{BASE}/kitchencar/{cid}/"
    kc, play, free = iscar(c), "遊び" in c["kind"], c.get("free")
    title = f"{full(c)}｜{g0}の{'物販' if c['kind'][0] == '物販' else 'キッチンカー' if kc else '屋台'}"
    items = "・".join(m[1] for m in c["dishes"][:3])
    desc = f'{c["lead"]}{items}などを写真で紹介。拠点は{c["base"]}です。イベントや施設に呼びたい方の相談を受け付けています。'
    w, h = size_of(f"img/zk-{cid}.webp")
    img = f"{BASE}/img/zk-{cid}.webp"
    ph = [d for d in c["dishes"] if d[0]]
    more = [d for d in c["dishes"] if not d[0]]
    gal = [(0, f'{c["body"]}で{g0}を売る{nm}' if kc and c["body"] else f'{nm}の{g0}')] + [(d[0], d[1]) for d in ph] + [(a, b) for a, b in c["shots"]]
    at = {n: k for k, (n, _) in enumerate(gal)}
    film = "".join(f"<li>{zoom(up, cid, n, alt, k)}<span>{E(alt)}</span></li>" for k, (n, alt) in enumerate(gal) if k)
    first, rest = (ph[0], ph[1:]) if ph else (None, [])
    one = len(gal) < 3 and len(ph) < 2  # 写真が1枚だけのお店は、同じ写真をくり返さない
    pop = "" if one or c.get("nopop") else f'<span class="pop"><img src="{up}img/zk-{cid}-{first[0]}-s.webp" alt="" width="240" height="240"></span>'
    fw = size_of(f"img/zk-{cid}-{first[0]}.webp") if first else 0
    sig = "" if not first else f'<div class="sig{" lo" if fw[0] < 760 else ""}">{zoom(up, cid, first[0], first[1], at[first[0]])}<div><h3>{E(first[1])}</h3><p>{E(first[2])}</p></div></div>'
    dish = "".join(f"<li>{zoom(up, cid, n, a, at[n])}<h3>{E(a)}</h3><p>{E(b)}</p></li>" for n, a, b in rest)
    dish = f'<ul class="dish n{min(len(rest), 5)}{" full" if c.get("full") else ""}">{dish}</ul>' if rest else ""
    more = '<ul class="more">' + "".join(f"<li><b>{E(a)}</b><span>{E(b)}</span></li>" for _, a, b in more) + "</ul>" if more else ""
    also = f'<div class="also"><b>{"会場や季節に合わせて" if kc else "ほかにもあります"}</b><ul>' + "".join(f"<li>{E(a)}</li>" for a in c["also"]) + "</ul></div>" if c["also"] else ""
    shot = c["shots"][0] if c["shots"] else [ph[-1][0], ph[-1][1]] if ph else gal[0]
    intro = "".join(f"<p>{E(t)}</p>" for t in c["intro"])
    look = "".join(f"<div><h3>{E(a)}</h3><p>{E(b)}</p></div>" for a, b in c["look"])
    ev = ""
    if c["events"]:
        ev = '<section class="blk"><h2>これまでに出たイベント</h2><ol class="log">' + "".join(f"<li><time>{E(a)}</time><span>{E(b)}</span></li>" for a, b in c["events"]) + "</ol></section>"
    size = f'長さ{c["dim"][0]}m×幅{c["dim"][1]}m×高さ{c["dim"][2]}m' if c["dim"] else ("長さ3.4m以下×幅1.48m以下×高さ2.0m以下（軽自動車の規格）" if c["size"] == "軽自動車" else "")
    rows = [("内容" if play else "料理", E(g0)), ("拠点", c["base"]), ("車", E(c["model"]) + (f'（{E(c["body"])}）' if c["body"] else "")) if kc else ("出店の形", E(c["model"]))] + ([("大きさ", size)] if size else []) + ([("季節", "・".join(c["season"]))] if c["season"] else []) + [(r[0], f'<a href="{r[2]}" rel="noopener">{E(r[1])}</a>' if len(r) > 2 else E(r[1])) for r in c["info"]]
    info = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in rows)
    same = [r[2] for r in c["info"] if len(r) > 2]
    head = ld({"@type": "WebPage", "name": title, "description": desc, "url": url, "inLanguage": "ja", "datePublished": c.get("date", TODAY), "dateModified": c.get("date", TODAY), "publisher": ORG, "primaryImageOfPage": {"@type": "ImageObject", "url": img, "width": w, "height": h},
               "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "旅マル", "item": BASE + "/"}, {"@type": "ListItem", "position": 2, "name": "キッチンカーと屋台の図鑑", "item": BASE + "/kitchencar/"}, {"@type": "ListItem", "position": 3, "name": nm}]},
               "mainEntity": {"@type": "LocalBusiness" if play else "FoodEstablishment", "name": nm, **({"alternateName": c["sub"]} if c["sub"] else {}), **({"sameAs": same} if same else {}), "description": c["lead"],
                              "image": [img] + [f"{BASE}/img/zk-{cid}-{d[0]}.webp" for d in ph], **({} if play else {"servesCuisine": g0.split("・"),
                              "hasMenu": {"@type": "Menu", "hasMenuItem": [{"@type": "MenuItem", "name": d[1], "description": d[2], **({"image": f"{BASE}/img/zk-{cid}-{d[0]}.webp"} if d[0] else {})} for d in c["dishes"]]}})}})
    rail = "".join(f'<li><a href="../{x["id"]}/"><img src="{up}img/zk-{x["id"]}-s.webp" alt="" width="560" height="420" loading="lazy"><b>{E(x["name"])}</b><span>{E(x["genre"])}</span></a></li>' for x in near(c))
    call = f'<a class="call" href="{up}contact.html?cars={cid}" data-call="{cid}">{"こんなお店" if free else "この車" if kc else "このお店"}を呼ぶ相談をする</a>'
    body = f"""<main class="zk{" dk" if dark(c["c"]) else ""}" style="--c:{c["c"]}"><article class="one">
<div class="hero"><div class="ph"><span class="aw"></span>{zoom(up, cid, 0, gal[0][1], 0, "main").replace(" loading=lazy", ' fetchpriority="high"')}{pop}</div>
<div class="plate"><nav class="crumb" aria-label="現在地"><a href="{up}">旅マル</a> ／ <a href="../">キッチンカーと屋台の図鑑</a></nav><span class="no">No.{i + 1:02d}</span><h1>{E(nm)}{f'<small>{E(c["sub"])}</small>' if c["sub"] else ""}</h1><p class="ld">{E(c["lead"])}</p>
<dl class="fact"><div><dt>拠点</dt><dd>{c["base"]}</dd></div><div><dt>{"車" if kc else "出店の形"}</dt><dd>{c["size"] if kc else c["model"]}</dd></div>{f'<div><dt>季節</dt><dd>{"・".join(c["season"])}</dd></div>' if c["season"] else ""}</dl>
<div class="act">{call}{pick(c, "wide", "候補に入れる")}</div></div></div>
{"" if one else f'<ul class="film" tabindex="0" aria-label="{E(nm)}の写真">{film}</ul>'}
<div class="w">
<section class="blk intro{" solo" if one else ""}"><div class="tx">{intro}</div>{"" if one else f'<figure>{zoom(up, cid, shot[0], shot[1], at[shot[0]])}<figcaption>{E(shot[1])}</figcaption></figure>'}</section>
<section class="blk"><h2>{E(nm)}{"で買えるもの" if c["kind"][0] == "物販" else "で遊べるもの" if play else "の飲みものと料理" if c["kind"][0] == "飲み物" else "で食べられるもの"}</h2>{sig}{dish}{more}{also}</section></div>
<section class="band"><div class="w"><h2>呼びたくなる理由</h2><div class="look">{look}</div><p class="fit"><b>こんな会場に</b>{E(c["fit"])}</p></div></section>
<div class="w">
<section class="blk"><h2>会場に置いたときの広さ</h2>{lot(c)}</section>
<div class="cols{"" if ev else " solo"}"><section class="blk"><h2>基本情報</h2><dl class="info">{info}</dl></section>{ev}</div>
<section class="blk"><h2>席やテントもまとめて頼めます</h2><p>旅マルを運営しているのはイベント会社です。座る場所や雨よけの用意から企画と当日の運営まで引き受けています。</p>
<ul class="gear"><li><img src="{up}img/q7.jpg" alt="木の机と椅子" width="640" height="480" loading="lazy"><b>机と椅子</b></li><li><img src="{up}img/q6.jpg" alt="青と白の大型テント" width="640" height="480" loading="lazy"><b>大型テント</b></li><li><img src="{up}img/q1.jpg" alt="木製のヒュッテ" width="640" height="480" loading="lazy"><b>木製ヒュッテ</b></li></ul></section></div>
<section class="last"><div class="w"><div><h2>{"こんなお店を呼びたい方へ" if free else E(nm) + "を呼ぶ"}</h2><p>{"お店の都合を確かめ、合わないときは内容の近いお店をご案内します。" if free else "開催日と場所が決まっていなくても相談できます。"}募集主様の相談と掲載と紹介手数料は0円です。</p></div><div class="act">{call}</div></div></section>
<div class="w"><section class="blk"><h2>ほかのお店</h2><ul class="rail">{rail}</ul></section>
<p class="own"><a href="../">図鑑の一覧へ</a>　お店の方へ：内容の直しや写真の差し替えは<a href="{LINE}">公式LINE</a>で受け付けています。</p></div>
<dialog class="lbx" aria-label="写真"><figure><img alt=""><figcaption></figcaption></figure><button type="button" data-x="-1" aria-label="前の写真">←</button><button type="button" data-x="1" aria-label="次の写真">→</button><button type="button" data-x="0" aria-label="閉じる">×</button></dialog>
</article></main>"""
    return page(up, title, desc, url, img, head, body)


KAZU = json.loads((ROOT / "tools/zukan-kazu.json").read_text(encoding="utf-8"))
# 料理の写真から選ぶ：見出し、写真、図鑑の中を探す言葉
TILES = [("バーガー", ["fry-1"], "バーガー"), ("カレー", ["heyriccio-1", "goldspice-1"], "カレー"), ("ケバブ", ["ozs-1"], "ケバブ"), ("ホットドッグ", ["ken-1"], "ホットドッグ"), ("ザンギ・唐揚げ", ["naruto-1", "brown-1"], "ザンギ|唐揚げ|からあげ"),
         ("タコス・ブリトー", ["nemo-1"], "タコス|ブリトー"), ("クレープ", ["larkspur-1", "olive-1"], "クレープ"), ("アイス・かき氷", ["coconutglens-1"], "アイス|かき氷|ソフトクリーム"), ("おいも・焼き菓子", ["shoshogun-1", "melissa-1"], "芋|いも|カステラ|チュロス|たい焼き"),
         ("ビール・お酒", ["tsukuba-2", "chigasaki-1"], "ビール|サワー"), ("串焼き・肉", ["osatsu-1", "haru-1"], "串|肉料理|焼き鳥|スペアリブ"), ("魚", ["hidokoro-1", "udoco-1"], "鮎|フライ|アジ|サバ"), ("台湾の味", ["tenshan-1", "hidokoro-2"], "台湾|大鶏排|割包|ルーロー"),
         ("ラーメン・麺", ["himari-1"], "ラーメン|焼きそば|やきそば|うどん|オムそば"), ("アサイー・果物", ["kodomo-1"], "アサイー|りんご飴"), ("縁日・雑貨", ["ennichi-1", "furua-2"], "射的|縁日|雑貨")]
TILES = [(t, next(a for a in w if a.split("-")[0] in BY), q) for t, w, q in TILES if any(a.split("-")[0] in BY for a in w)]


def index():
    faq = [("呼ぶのにいくらかかりますか？", "旅マルでは募集主様の相談と掲載と紹介手数料が0円です。企画や運営の代行も頼む場合は内容に合わせて見積もります。"),
           ("何店呼べばよいか分かりません", "開催日と場所と来場者の見込みを教えてください。2店なら食事と甘いもの、3店なら飲み物か遊びも足した組み合わせをご提案します。"),
           ("図鑑のお店は必ず呼べますか？", "日程と場所をうかがってからお店に都合を確かめます。先約があるときは内容の近いお店をご案内します。"),
           ("図鑑にないお店も頼めますか？", "頼めます。提携している事業者は1,500を超えるので、ほしい料理や品物と店数を教えてください。"),
           ("車が入れない会場でも呼べますか？", "テントで出る屋台や物販のお店を呼べます。搬入経路と電源の有無を教えてください。"),
           ("食べもの以外のお店も呼べますか？", "射的などの縁日や雑貨のお店、ワークショップも呼べます。"),
           ("どの地域で呼べますか？", "関東全域と名古屋・静岡・山梨・福島に対応しています。")]
    title = f"キッチンカーと屋台の図鑑｜写真で選んで呼べる{N}店"
    desc = f"呼べるキッチンカーと屋台を写真で選べる図鑑です。{"・".join(t[0] for t in TILES[:6])}など{N}店を1店ずつ紹介。{KAZU['list']:,}店以上の出店者リストから地域と品目でも探せます。"
    url = BASE + "/kitchencar/"
    head = ld({"@type": "CollectionPage", "name": title, "description": desc, "url": url, "inLanguage": "ja", "datePublished": TODAY, "dateModified": TODAY, "publisher": ORG,
               "mainEntity": {"@type": "ItemList", "numberOfItems": N, "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": full(c), "url": f'{url}{c["id"]}/'} for i, c in enumerate(CARS)]}})
    head += ld({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    sizes = "".join(f'<button type="button" class="pill" data-f="size" data-v="{k}" aria-pressed="false">{k}</button>' for k in ["キッチンカー", "屋台", "物販・体験"])
    bases = "".join(f"<option>{b}</option>" for b in KAZU["areas"] + ["新潟", "熊本"] if any(c["base"] == b for c in CARS))
    cards = "".join(card(c, "../") for c in CARS)
    tiles = "".join(f'<button type="button" data-q="{q}" aria-pressed="false"><img src="../img/zk-{a}-s.webp" alt="" width="240" height="240"><b>{t}</b></button>' for t, a, q in TILES)
    slides = "".join(f'<li{" data-late" if "ケバブ" in c["genre"] + c["name"] else ""}><a href="{c["id"]}/" style="--c:{c["c"]}"><img src="../img/zk-{c["id"]}-s.webp" alt="{E(c["genre"])}の{E(c["name"])}" width="560" height="420" loading="lazy"><span>{E(c["name"])}</span></a></li>' for c in CARS)
    kz = KAZU
    order = sorted(range(len(kz["dishes"])), key=lambda k: -kz["m"][0][k][-1])
    top = kz["m"][0][order[0]][-1]
    bars = "".join(f'<li><button type="button" data-d="{k}" aria-pressed="false"><b>{kz["dishes"][k]}</b><i style="--v:{kz["m"][0][k][-1] / top:.3f}"></i><span>{kz["m"][0][k][-1]}</span></button></li>' for k in order)
    forms = "".join(f'<button type="button" class="pill" data-t="{k}" aria-pressed="{"false" if k else "true"}">{a}</button>' for k, a in enumerate(kz["forms"]))
    areas = '<button type="button" class="pill" data-a="-1" aria-pressed="true">全国</button>' + "".join(f'<button type="button" class="pill" data-a="{k}" aria-pressed="false">{a}</button>' for k, a in enumerate(kz["areas"]))
    body = f"""<main class="zk"><div class="top0"><div class="w"><div class="tt"><h1><img src="../img/zukan-title.svg" alt="キッチンカーと屋台の図鑑" width="600" height="402" fetchpriority="high"></h1><p class="ld">写真で見てそのまま呼べます。気になるお店の「呼びたい」を押すとまとめて相談できます。</p><p class="big"><span><b>{N}</b>店を写真で紹介</span><br><span><b>{kz["list"]:,}</b>店以上の出店者リスト</span></p></div><div class="sl" role="group" aria-label="お店の写真"><ul id="sl">{slides}</ul><button type="button" data-s="-1" aria-label="前のお店">←</button><button type="button" data-s="1" aria-label="次のお店">→</button></div><script>{MIX}zkMix("sl",6)</script></div><i class="awn" aria-hidden="true"></i></div>
<div class="w hub">
<section><h2>ほしいものから選ぶ</h2><div class="tiles">{tiles}</div></section>
<div class="flt" role="search"><input type="search" id="q" placeholder="料理や店の名前" aria-label="図鑑の中を探す"><select id="base" aria-label="拠点の都県"><option value="">拠点：全国</option>{bases}</select><div class="pills">{sizes}</div></div>
<p class="cnt" aria-live="polite"><b id="cnt">{N}</b>店</p>
<ul class="grid" id="grid">{cards}</ul><script>zkMix("grid",0)</script>
<button type="button" class="pill ga" id="ga" hidden>{len(CARS)}店をすべて見る</button>
<p class="none" id="none" hidden>写真で紹介しているお店にはまだいません。<a href="#kazu">{kz["list"]:,}店以上のリスト</a>から探せます。</p></div>
<section class="kz" id="kazu"><div class="w"><h2>{kz["list"]:,}店以上から地域と品目で探す</h2><p>図鑑に載っていないお店も呼べます。飲食も物販も縁日もまとめて数えています。</p>
<div class="pills" role="group" aria-label="出店の形">{forms}</div>
<div class="pills" role="group" aria-label="地域">{areas}</div>
<div class="kg"><div><ul class="bars">{bars}</ul><button type="button" class="pill mb" id="mb">品目をすべて見る</button></div><div class="kr" aria-live="polite"><p id="kt">全国のお店</p><p class="kn"><b id="kn">{kz["list"]:,}</b><span id="ku">店以上</span></p><a class="call" id="kl" href="../contact.html">この条件で相談する</a><p class="cap" id="kc">{kz["asof"]}の出店者リスト</p></div></div></div></section>
<div class="w"><section class="faq"><h2>よくある質問</h2>
{"".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faq)}</section></div></main>
<script type="application/json" id="kd">{json.dumps({k: kz[k] for k in ("areas", "all", "dishes", "forms", "m")}, ensure_ascii=False, separators=(",", ":"))}</script>
<section class="cta"><div class="w"><div class="g"><div class="cc"><span class="lb" style="background:#c4321a;color:#fffdf8">募集主様向け｜主催者・デベロッパー</span><b>お店を呼びたい方</b><a href="../contact.html" style="background:#c4321a;color:#fffdf8">フォームで相談する</a></div><div class="cc"><span class="lb" style="background:#ffc533;color:#1e1b18">出店者様向け｜キッチンカー・屋台・物販</span><b>自分のお店も図鑑に載せたい方</b><a href="{LINE}" style="background:#ffc533;color:#1e1b18">LINEで出店者登録</a></div></div></div></section>"""
    return page("../", title, desc, url, f"{BASE}/img/zk-fry.webp", head, body)


CSS = '''@view-transition{navigation:auto}
.zk{--c:#ffc533;--k:#1e1b18;--p:#fffdf8;display:block;overflow-x:clip}.zk .aw{display:block;height:14px;background:repeating-linear-gradient(90deg,var(--c) 0 24px,var(--p) 24px 48px);border-bottom:1.5px solid var(--k)}
.zk .no{font-family:'Archivo',sans-serif;font-weight:800;letter-spacing:.02em;line-height:1.2}.zk .cap{font-size:12.5px;color:#5a534c;line-height:1.7}.zk h1,.zk h2,.zk h3{word-break:auto-phrase;text-wrap:balance}
.zk .ld{margin:0;font-size:clamp(15.5px,1.7vw,18px);line-height:1.85}.zk .crumb{padding:0;margin:0 0 10px;font-size:12.5px;color:inherit;opacity:.85}.zk .crumb a{color:inherit}
.zm{display:block;width:100%;padding:0;border:0;background:none;cursor:zoom-in;line-height:0;position:relative}.zm img{display:block;width:100%;height:auto}.zm:focus-visible{outline:3px solid #c4321a;outline-offset:3px}
.top .tg{font-size:11px;font-weight:700;color:#5a534c;letter-spacing:.04em}
.pills{display:flex;gap:8px;overflow-x:auto;padding:2px 0;scrollbar-width:none;align-items:center}.pills .pill,.lot .pill{min-height:44px}
.pick{position:absolute;right:10px;bottom:10px;min-height:34px;padding:0 13px;font:inherit;font-size:12.5px;font-weight:900;line-height:1;border:1.5px solid #c4321a;border-radius:6px;background:#fffdf8;color:#c4321a;cursor:pointer}.pick::after{content:"";position:absolute;inset:-6px}
.pick[aria-pressed=true]{background:#c4321a;color:#fffdf8;transform:rotate(-5deg)}
.pick.wide{position:relative;right:auto;bottom:auto;min-height:54px;padding:0 20px;font-size:15px;border-radius:10px}.pick.wide[aria-pressed=true]{background:#c4321a;color:#fffdf8}
.call{display:inline-flex;align-items:center;justify-content:center;min-height:54px;padding:0 26px;border-radius:10px;background:#1e1b18;color:#fffdf8;font-weight:900;font-size:16px;text-decoration:none}.act{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}.act .call{flex:1 1 230px}
.hero{background:var(--c);color:#1e1b18;border-bottom:2px solid #1e1b18}.dk .hero,.dk .band,.dk .last{color:#fffdf8}.dk .hero .call,.dk .last .call{background:#ffc533;color:#1e1b18}
.ph{position:relative}.ph .main img{aspect-ratio:4/3;object-fit:cover}.pop{position:absolute;right:16px;bottom:-38px;width:clamp(112px,31vw,150px);pointer-events:none}.pop img{display:block;width:100%;height:auto;aspect-ratio:1;object-fit:cover;border-radius:50%;border:5px solid var(--p);box-shadow:0 0 0 2px #1e1b18}
.plate{padding:18px 20px 26px}.plate .no{font-size:17px}.plate h1{margin:2px 0 10px;font-size:clamp(33px,9vw,46px);font-weight:900;line-height:1.18;letter-spacing:0;padding-right:0}.plate h1 small{display:block;font-size:14px;font-weight:700;letter-spacing:.08em;margin-top:6px}
.fact{display:grid;grid-template-columns:repeat(3,auto);justify-content:start;gap:0 26px;margin:18px 0 0}.fact dt{font-size:12px;font-weight:700;opacity:.85}.fact dd{margin:0;font-size:18px;font-weight:900;line-height:1.5}
.film{list-style:none;margin:0;padding:18px 20px 6px;display:flex;gap:10px;overflow-x:auto;scrollbar-width:none;overscroll-behavior-x:contain}.film::-webkit-scrollbar{display:none}.film li{flex:none;max-width:86vw}.film .zm{width:auto}.film img{width:auto;height:210px;max-width:86vw;object-fit:cover;border-radius:12px}.film span{display:block;margin-top:5px;font-size:12.5px;line-height:1.5;max-width:100%;color:#5a534c;width:0;min-width:100%}
.blk{margin:clamp(40px,6vw,76px) 0 0}.blk h2,.band h2,.last h2,.hub h2,.kz h2{margin:0 0 16px;font-size:clamp(23px,3.4vw,36px);font-weight:900;line-height:1.35;letter-spacing:.01em}.blk p{margin:0 0 10px;line-height:1.9}
.intro{display:grid;gap:24px}.intro .tx p{margin:0 0 1.1em;font-size:clamp(15.5px,1.5vw,17px);line-height:2.05}.intro .tx p:first-child{font-size:clamp(19px,2.3vw,25px);font-weight:900;line-height:1.75}.intro figure{margin:0}.intro figure img{border-radius:16px;max-height:560px;object-fit:cover}.intro figcaption{font-size:12.5px;color:#5a534c;margin-top:6px;line-height:1.6}
.sig{margin:0 -20px;background:var(--c);display:grid;align-items:center}.dk .sig{color:#fffdf8}.sig img{aspect-ratio:5/4;object-fit:cover}.sig>div{padding:18px 20px 24px}.sig h3{margin:0 0 6px;font-size:clamp(25px,4.4vw,46px);font-weight:900;line-height:1.3}.sig p{margin:0;font-size:clamp(15.5px,1.6vw,18px);line-height:1.9}
.dish{list-style:none;margin:26px 0 0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px 12px}.dish img{aspect-ratio:1;object-fit:cover;border-radius:14px}.dish h3{margin:10px 0 0;font-size:clamp(16px,1.9vw,21px);font-weight:900;line-height:1.45}.dish p{margin:2px 0 0;font-size:14px;line-height:1.75}.dish li:last-child:nth-child(odd){grid-column:1/-1}.dish li:last-child:nth-child(odd) img{aspect-ratio:4/3}
.more{list-style:none;margin:26px 0 0;padding:0;border-top:1.5px solid #1e1b18}.more li{display:flex;flex-wrap:wrap;gap:0 18px;padding:13px 0;border-bottom:1px solid #d9d0c0;line-height:1.7}.more b{flex:0 0 13em;font-weight:900;font-size:16.5px}.more span{font-size:14.5px}
.also{margin-top:22px}.also b{font-size:14px}.also ul{list-style:none;margin:8px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:8px}.also li{background:#fffdf8;border:1.5px solid #1e1b18;border-radius:6px;padding:3px 12px;font-weight:700;font-size:14.5px;line-height:1.7}
.band{background:var(--c);color:#1e1b18;margin-top:clamp(44px,7vw,84px);padding:clamp(34px,6vw,72px) 0}.look{display:grid;gap:22px}.look h3{margin:0 0 4px;font-size:clamp(18px,2.2vw,23px);font-weight:900;line-height:1.5}.look p,.fit{margin:0;font-size:16px;line-height:1.95}.fit{margin-top:26px;padding-top:18px;border-top:1.5px solid currentColor}.fit b{display:block;font-size:14px}
.lot .lb{display:flex;gap:8px;flex-wrap:wrap}.lot svg{display:block;width:100%;height:auto;margin:14px 0 8px;background:#e9e2d4;border-radius:16px}.lot [data-lv]{transition:opacity .3s}.lot[data-now="1"] [data-lv],.lot[data-now="2"] [data-lv="3"]{opacity:0}.lt p{max-width:46em;margin:0}
.info{margin:0;border-top:1.5px solid #1e1b18}.info div{display:flex;gap:14px;padding:12px 0;border-bottom:1px solid #d9d0c0;line-height:1.7}.info dt{flex:none;width:6.5em;font-size:14px;font-weight:700}.info dd{margin:0}
.log{list-style:none;margin:0;padding:0;border-top:1.5px solid #1e1b18}.log li{padding:12px 0;border-bottom:1px solid #d9d0c0;line-height:1.6}.log time{display:block;font-size:13px;font-weight:700;color:#5a534c}.log span{font-weight:700}
.gear{list-style:none;margin:16px 0 0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.gear img{display:block;width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;border-radius:10px}.gear b{display:block;font-size:14px;line-height:1.6;margin-top:6px}
.last{background:var(--c);color:#1e1b18;margin-top:clamp(44px,7vw,84px);padding:clamp(30px,5vw,56px) 0}.last h2{margin:0 0 6px}.last p{margin:0;line-height:1.9}
.rail{list-style:none;margin:0 -20px;padding:0 20px 4px;display:flex;gap:12px;overflow-x:auto;scrollbar-width:none}.rail li{flex:0 0 62%}.rail a{display:block;text-decoration:none}.rail img{display:block;width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;border-radius:12px;margin-bottom:8px}.rail b{display:block;font-size:16px;font-weight:900;line-height:1.45}.rail span{font-size:13px;line-height:1.6}
.own{margin:28px 0 44px;font-size:13px;color:#5a534c;line-height:1.8}
.lbx{width:100vw;height:100dvh;max-width:none;max-height:none;border:0;padding:0;background:#15120f;color:#fffdf8}.lbx[open]{display:grid;place-items:center}.lbx figure{margin:0;padding:56px 12px 84px;display:grid;gap:10px;justify-items:center;align-content:center;height:100%;box-sizing:border-box}.lbx img{max-width:100%;max-height:calc(100dvh - 190px);width:auto;height:auto;object-fit:contain;border-radius:6px;min-height:0}.lbx figcaption{font-weight:700;font-size:15px;text-align:center}.lbx button{position:absolute;width:52px;height:52px;border-radius:50%;border:1.5px solid #fffdf8;background:#15120f;color:#fffdf8;font:900 20px/1 sans-serif;cursor:pointer;bottom:20px}.lbx [data-x="-1"]{left:calc(50% - 64px)}.lbx [data-x="1"]{left:calc(50% + 12px)}.lbx [data-x="0"]{top:14px;right:14px;bottom:auto}
.pickbar{position:fixed;left:0;right:0;bottom:0;z-index:20;background:#1e1b18;color:#fffdf8;padding:10px 0 calc(10px + env(safe-area-inset-bottom))}.pickbar[hidden]{display:none}.pickbar .w{display:flex;align-items:center;justify-content:space-between;gap:12px}.pickbar p{margin:0;font-size:14px;font-weight:700;line-height:1.4}.pickbar b{font-family:'Archivo',sans-serif;font-size:22px;color:#ffc533;margin-right:3px}.pickbar a{display:inline-flex;align-items:center;min-height:46px;padding:0 20px;border-radius:10px;background:#c4321a;color:#fffdf8;font-weight:900;text-decoration:none;white-space:nowrap}body.has-pick footer{padding-bottom:110px}
.top0{background:#ffc533;border-bottom:2px solid #1e1b18}.top0 .w{display:grid;gap:18px;padding-top:18px;padding-bottom:22px}.tt h1{margin:0 0 10px;font-size:clamp(44px,13vw,60px);font-weight:900;line-height:1.08;letter-spacing:0}.tt .big{margin:14px 0 0;font-weight:700;line-height:1.5}.tt .big b{font-family:'Archivo',sans-serif;font-size:30px;line-height:1.1;margin-right:3px}
.sl{position:relative;margin:0 -20px;min-width:0}.sl ul{list-style:none;margin:0;padding:0 20px;display:grid;grid-auto-flow:column;grid-template-rows:auto auto;grid-auto-columns:36%;gap:8px;overflow-x:auto;scroll-snap-type:x proximity;scroll-padding:0 20px;scrollbar-width:none;overscroll-behavior-x:contain}.sl ul::-webkit-scrollbar{display:none}.sl li{scroll-snap-align:start;min-width:0}.sl a{position:relative;display:block;border-radius:12px;overflow:hidden;background:var(--c)}.sl img{display:block;width:100%;height:auto;aspect-ratio:4/3;object-fit:cover}.sl span{position:absolute;left:6px;bottom:6px;background:#1e1b18;color:#fffdf8;font-size:12px;font-weight:700;line-height:1.5;padding:2px 8px;border-radius:5px;max-width:calc(100% - 12px);box-sizing:border-box;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.sl button{display:none}@media(max-width:639px){.sl img{aspect-ratio:3/2}.sl span{left:5px;bottom:5px;font-size:11px;padding:2px 6px;max-width:calc(100% - 10px)}.tt h1 img{width:62%!important;margin:0 auto}}
.hub>section{margin:34px 0 0}.tiles{display:flex;gap:10px;overflow-x:auto;scrollbar-width:none;margin:0 -20px;padding:2px 20px 6px}.tiles button{flex:0 0 112px;padding:0;border:0;background:none;font:inherit;color:inherit;cursor:pointer;text-align:center}.tiles img{display:block;width:100%;height:auto;aspect-ratio:1;object-fit:cover;border-radius:50%;box-sizing:border-box;border:3px solid transparent}.tiles b{display:block;margin-top:6px;font-size:13.5px;line-height:1.4}.tiles [aria-pressed=true] img{border-color:#c4321a}.tiles [aria-pressed=true] b{color:#c4321a}
.flt{display:grid;grid-template-columns:1fr;gap:10px;margin:26px 0 8px}.flt input,.flt select{box-sizing:border-box;width:100%;min-height:50px;padding:0 16px;font:inherit;font-size:16px;border:1.5px solid #1e1b18;border-radius:10px;background:#fffdf8;color:#1e1b18}
.cnt{margin:0 0 10px;font-size:14px;font-weight:700}.cnt b{font-family:'Archivo',sans-serif;font-size:26px;margin-right:2px}.none{padding:26px 0}
.grid{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px 10px}.card{position:relative;display:flex}.card[hidden],.grid.cut .card:nth-child(n+17){display:none}.ga{display:block;min-height:48px;margin:20px auto 0;padding:0 28px}.ga[hidden]{display:none}.card>a{display:flex;flex-direction:column;flex:1;min-width:0;text-decoration:none;background:#fffdf8;border:1.5px solid #1e1b18;border-radius:16px;overflow:hidden;padding-bottom:56px}.cp{display:block;overflow:hidden}.cp img{display:block;width:100%;height:auto;aspect-ratio:4/3;object-fit:cover}.fd{display:grid;grid-template-columns:repeat(3,1fr);gap:3px;padding:3px 0 0}.fd img{display:block;width:100%;height:auto;aspect-ratio:1;object-fit:cover}
.card .no{padding:12px 14px 0;font-size:13px;color:#5a534c}.card b{padding:0 14px;font-size:clamp(16px,2vw,21px);font-weight:900;line-height:1.4;word-break:auto-phrase}.card .gn{padding:2px 14px 0;font-size:14px;line-height:1.6}.card .sz{position:absolute;left:14px;bottom:17px;font-size:13px;font-weight:700;color:#5a534c;line-height:1.5}
.kz{background:#1e1b18;color:#fffdf8;margin-top:clamp(44px,7vw,84px);padding:clamp(34px,6vw,72px) 0}.kz p{margin:0 0 16px;line-height:1.9}.kz .pill{border-color:#fffdf8;background:none;color:#fffdf8}.kz .pill[aria-pressed=true]{background:#ffc533;border-color:#ffc533;color:#1e1b18}.kg{display:grid;gap:24px;margin-top:18px}.bars{list-style:none;margin:0;padding:0}.bars button{display:grid;grid-template-columns:9em 1fr 2.6em;gap:10px;align-items:center;width:100%;min-height:36px;padding:0 6px;border:0;border-radius:6px;background:none;color:inherit;font:inherit;font-size:14.5px;text-align:left;cursor:pointer}.bars b{font-weight:700}.bars i{display:block;height:14px;border-radius:0 4px 4px 0;background:#ffc533;transform-origin:0 50%;transform:scaleX(var(--v));transition:transform .4s cubic-bezier(.2,.8,.3,1)}.bars span{text-align:right;font-family:'Archivo',sans-serif;font-weight:700;font-variant-numeric:tabular-nums}.bars [aria-pressed=true]{background:#c4321a}
.kr{order:-1}.kr p{margin:0;font-weight:700}.kr .kn{line-height:1;margin:6px 0 16px;font-size:20px}.kr .kn b{font-family:'Archivo',sans-serif;font-size:clamp(72px,20vw,128px);font-weight:800;letter-spacing:-.02em;color:#ffc533;font-variant-numeric:tabular-nums}.kr .call{background:#ffc533;color:#1e1b18}.kr .cap{color:#cfc8bb;font-weight:400;margin-top:14px}
.faq{margin:56px 0 44px;max-width:760px}.faq h2{margin:0 0 6px;font-size:clamp(23px,3.4vw,36px);font-weight:900}details{border-bottom:1px solid #e6dfd2}summary{padding:14px 0;font-weight:700;cursor:pointer;line-height:1.6}details p{padding:0 0 6px}
@media(max-width:639px){.card .no{padding:9px 10px 0;font-size:12px}.card b,.card .gn{padding-left:10px;padding-right:8px}.card .gn{font-size:12.5px}.card>a{padding-bottom:78px}.card .sz{left:10px;bottom:52px;font-size:12px}.card .pick{left:8px;right:8px;bottom:9px;min-height:36px}.card .pick[aria-pressed=true]{transform:rotate(-2deg)}}
@media(min-width:640px){.sl ul{grid-auto-columns:28%}.grid{gap:22px 18px}.rail li{flex-basis:38%}}
@media(min-width:760px){.sl ul{grid-auto-columns:44%}.film img{height:300px}.film{gap:14px;padding-top:26px}.dish{grid-template-columns:repeat(3,1fr);gap:32px 20px}.dish li:last-child:nth-child(odd){grid-column:auto}.dish li:last-child:nth-child(odd) img{aspect-ratio:1}.dish.n1{grid-template-columns:1fr}.dish.n1 li{display:grid;grid-template-columns:1fr 1.25fr;gap:0 40px;align-items:center}.dish.n1 .zm{grid-column:2;grid-row:1/3}.dish.n1 img{aspect-ratio:4/3!important}.dish.n1 h3{align-self:end;font-size:28px}.dish.n1 p{align-self:start;font-size:16px}.dish.n2,.dish.n4{grid-template-columns:1fr 1fr}.dish.n2 img,.dish.n4 img{aspect-ratio:4/3!important}
.sig{margin:0;border-radius:20px;overflow:hidden;grid-template-columns:1.35fr 1fr}.sig>div{padding:30px 38px}.sig.lo{grid-template-columns:1fr 1.1fr}.sig img{aspect-ratio:4/3}.intro{grid-template-columns:1.15fr 1fr;gap:56px;align-items:center}.look{grid-template-columns:1fr 1fr;gap:44px}.last .w{display:grid;grid-template-columns:1.4fr 1fr;gap:40px;align-items:center}.last .act{margin:0}.flt{grid-template-columns:1fr 220px auto;align-items:center}.tiles{margin:0;padding:0;display:grid;grid-template-columns:repeat(5,1fr);gap:20px 18px;overflow:visible}.tiles b{font-size:15px}.kg{grid-template-columns:1.25fr 1fr;gap:64px;align-items:start}.kr{order:0;position:sticky;top:90px}.gear{gap:18px}}
@media(min-width:960px){.hero{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.28fr);min-height:min(660px,calc(100vh - 90px))}.hero .ph{order:2;border-left:2px solid #1e1b18;display:flex;flex-direction:column}.ph .main{flex:1;min-height:0}.ph .main img{position:absolute;inset:0;height:100%;aspect-ratio:auto}.pop{right:auto;left:-104px;bottom:34px;width:208px}.plate{padding:34px 120px 40px max(20px,calc((100vw - 1080px)/2 + 20px));display:flex;flex-direction:column;justify-content:center}.plate h1{font-size:clamp(40px,3.9vw,62px);margin-right:-96px}.fact{gap:0 36px}.act .call{flex:0 1 auto}.film{padding-left:max(20px,calc((100vw - 1080px)/2 + 20px))}.cols{display:grid;grid-template-columns:1fr 1fr;gap:0 56px;align-items:start}.lot{display:grid;grid-template-columns:1.7fr 1fr;gap:0 40px}.lot svg{grid-row:1/3;margin:0}.lot .lb{align-self:end;flex-direction:column;align-items:flex-start;margin-bottom:14px}
.rail{margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:26px 18px}.top0 .w{grid-template-columns:1fr 1.45fr;gap:44px;align-items:center;padding-top:34px;padding-bottom:38px;max-width:1240px}.tt h1{font-size:clamp(56px,6vw,84px)}.tt .big b{font-size:40px}.sl{margin:0 min(-20px,calc((1240px - 100vw)/2 - 20px)) 0 0}.sl ul{padding:0 20px 0 0;scroll-padding:0;grid-auto-columns:276px;gap:12px}.sl span{font-size:13px}.sl button{display:grid;place-items:center;position:absolute;bottom:0;left:-158px;width:52px;height:52px;border:2px solid #1e1b18;border-radius:50%;background:#fffdf8;color:#1e1b18;font:inherit;font-size:20px;font-weight:900;cursor:pointer}.sl button:last-of-type{left:-96px}.sl button:hover{background:#c4321a;color:#fffdf8}.grid{grid-template-columns:repeat(3,1fr);gap:26px 20px}}
@media(prefers-reduced-motion:no-preference){.pick{transition:transform .18s cubic-bezier(.3,1.6,.5,1),background .12s}.cp img,.sl img,.rail img,.dish img{transition:transform .5s cubic-bezier(.2,.8,.3,1)}.card>a:hover .cp img,.sl a:hover img{transform:scale(1.045)}.pop{animation:pop .6s .15s cubic-bezier(.3,1.5,.5,1) backwards}@keyframes pop{from{transform:scale(.6) rotate(-14deg);opacity:0}}html{scroll-behavior:smooth}}
@media(prefers-reduced-motion:reduce){@view-transition{navigation:none}.bars i,.lot [data-lv]{transition:none}}
'''

# お店の並びは開くたびに変える（番号の若いお店が得をしないように）。描画前に並べ替えるのでちらつかない。
# 戻るボタンで帰ってきたときだけ、さっきと同じ並びにする。
MIX = """(function(){var s=0,K="zk_seed",n=performance.getEntriesByType("navigation")[0];try{if(n&&n.type==="back_forward")s=+sessionStorage.getItem(K)||0}catch(e){}
if(!s)s=1+Math.floor(Math.random()*2147483645);try{sessionStorage.setItem(K,s)}catch(e){}
window.zkMix=function(id,first){var u=document.getElementById(id),a=[].slice.call(u.children),x=(s+id.length*7919)%2147483647||1,i,j,t;function r(){x=x*16807%2147483647;return x/2147483647}
for(i=0;i<9;i++)r();for(i=a.length-1;i>0;i--){j=Math.floor(r()*(i+1));t=a[i];a[i]=a[j];a[j]=t}
if(first){t=a.filter(function(e){return !e.hasAttribute("data-late")}).slice(0,first);a=t.concat(a.filter(function(e){return t.indexOf(e)<0}));a.slice(0,first).forEach(function(e){e.querySelector("img").loading="eager"})}
a.forEach(function(e){u.appendChild(e)})}})();"""

JS = r'''(function(){
var K="tm_pick",d=document;
var mb=d.getElementById("mb");if(mb)mb.onclick=function(){mb.previousElementSibling.classList.add("all")};
function get(){try{var a=JSON.parse(localStorage.getItem(K)||"[]");return Array.isArray(a)?a.filter(function(x){return /^[a-z0-9]+$/.test(x)}):[]}catch(e){return[]}}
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
d.querySelectorAll(".one").forEach(function(o){
  var x=o.querySelector(".lbx"),im=x.querySelector("img"),cp=x.querySelector("figcaption"),P=[].slice.call(o.querySelectorAll(".ph [data-z] img,.film [data-z] img")),n=0;
  function show(k){n=(k+P.length)%P.length;im.src=P[n].currentSrc||P[n].src;im.alt=P[n].alt;cp.textContent=P[n].alt}
  o.addEventListener("click",function(e){var z=e.target.closest("[data-z]"),b=e.target.closest("[data-x]"),l=e.target.closest("[data-lot]");
    if(z){show(+z.dataset.z);x.showModal();ev("zukan_photo");return}
    if(b){if(b.dataset.x==="0")x.close();else show(n+(+b.dataset.x));return}
    if(l){var L=l.closest(".lot");L.dataset.now=l.dataset.lot;L.querySelectorAll("[data-lot]").forEach(function(q){q.setAttribute("aria-pressed",q===l)});L.querySelectorAll("[data-lt]").forEach(function(q){q.hidden=q.dataset.lt!==l.dataset.lot});return}
    if(e.target===x||e.target.tagName==="FIGURE")x.close()});
  x.addEventListener("keydown",function(e){if(e.key==="ArrowRight")show(n+1);if(e.key==="ArrowLeft")show(n-1)});
  var sx=0;x.addEventListener("touchstart",function(e){sx=e.changedTouches[0].clientX},{passive:true});x.addEventListener("touchend",function(e){var dx=e.changedTouches[0].clientX-sx;if(Math.abs(dx)>45)show(n+(dx<0?1:-1))},{passive:true});
});
var sl=d.getElementById("sl");
if(sl){var sw=sl.parentNode,tm=0,hold=false;
  function step(v){var w=sl.children[2].offsetLeft-sl.children[0].offsetLeft,m=sl.scrollWidth-sl.clientWidth,c=sl.scrollLeft,k=v*w;
    if(v>0&&c>=m-4)sl.scrollTo({left:0,behavior:"smooth"});else if(v<0&&c<=4)sl.scrollTo({left:m,behavior:"smooth"});else sl.scrollBy({left:k,behavior:"smooth"})}
  function stop(){clearInterval(tm);tm=0}
  sw.addEventListener("click",function(e){var b=e.target.closest("[data-s]");if(b){stop();step(+b.dataset.s*2)}else if(e.target.closest("a"))ev("zukan_slide")});
  ["pointerdown","touchstart","wheel","keydown","focusin"].forEach(function(n){sw.addEventListener(n,stop,{passive:true})});
  sw.addEventListener("mouseenter",function(){hold=true});sw.addEventListener("mouseleave",function(){hold=false});
  if(!matchMedia("(prefers-reduced-motion:reduce)").matches)tm=setInterval(function(){if(!hold&&!d.hidden&&sl.getBoundingClientRect().bottom>0)step(1)},2800)}
var g=d.getElementById("grid");if(!g)return;
var f={size:""},q=d.getElementById("q"),bs=d.getElementById("base"),cards=[].slice.call(g.children),tile="";
function norm(s){return s.toLowerCase().normalize("NFKC").replace(/[\u3041-\u3096]/g,function(c){return String.fromCharCode(c.charCodeAt(0)+96)})}
cards.forEach(function(c){c._w=norm(c.dataset.words)});
var open=false,ga=d.getElementById("ga");ga.addEventListener("click",function(){open=true;run();cards[16].querySelector("a").focus({preventScroll:true})});
function run(){var t=norm(q.value.trim()).split(/\s+/),any=tile?norm(tile).split("|"):null,n=0,all=!open&&!f.size&&!bs.value&&!t[0]&&!any&&cards.length>18;g.classList.toggle("cut",all);ga.hidden=!all;
  cards.forEach(function(c){var ok=(!f.size||c.dataset.size===f.size)&&(!bs.value||c.dataset.base===bs.value)&&t.every(function(x){return c._w.indexOf(x)>=0})&&(!any||any.some(function(x){return c._w.indexOf(x)>=0}));c.hidden=!ok;if(ok)n++});
  d.getElementById("cnt").textContent=n;d.getElementById("none").hidden=n>0}
q.addEventListener("input",run);bs.addEventListener("change",run);
d.querySelectorAll("[data-q]").forEach(function(b){b.addEventListener("click",function(){tile=tile===b.dataset.q?"":b.dataset.q;d.querySelectorAll("[data-q]").forEach(function(x){x.setAttribute("aria-pressed",x.dataset.q===tile)});run();if(tile)ev("zukan_dish",{dish:tile})})});
d.querySelectorAll("[data-f]").forEach(function(b){b.addEventListener("click",function(){var k=b.dataset.f,on=f[k]===b.dataset.v;f[k]=on?"":b.dataset.v;
  d.querySelectorAll('[data-f="'+k+'"]').forEach(function(x){x.setAttribute("aria-pressed",f[k]===x.dataset.v)});run()})});
run();
var D=JSON.parse(d.getElementById("kd").textContent),ka=-1,kd=-1,kt=0,kn=d.getElementById("kn"),kl=d.getElementById("kl"),base0=kl.getAttribute("href"),last=D.areas.length,k0=[kn.textContent,d.getElementById("kc").textContent];
function kz(){var col=ka<0?last:ka,M=D.m[kt],mx=Math.max.apply(null,M.map(function(r){return r[col]}))||1,v=kd<0?D.all[kt][col]:M[kd][col];
  d.querySelectorAll("[data-d]").forEach(function(b){var k=+b.dataset.d,x=M[k][col];b.children[1].style.setProperty("--v",x/mx);b.children[2].textContent=x;b.setAttribute("aria-pressed",k===kd)});
  d.querySelectorAll("[data-a]").forEach(function(b){b.setAttribute("aria-pressed",+b.dataset.a===ka)});
  d.querySelectorAll("[data-t]").forEach(function(b){b.setAttribute("aria-pressed",+b.dataset.t===kt)});
  var al=ka<0&&kd<0&&!kt;kn.textContent=al?k0[0]:v;d.getElementById("ku").textContent=al?"店以上":"店";d.getElementById("kc").textContent=al?k0[1]:"登録しているお店の数";d.getElementById("kt").textContent=(ka<0?"全国":D.areas[ka])+"の"+(kd<0?"":"「"+D.dishes[kd]+"」の")+(kt?D.forms[kt]:"お店");
  var p=[];if(ka>=0)p.push("area="+ka);if(kd>=0)p.push("dish="+kd);if(kt)p.push("form="+kt);kl.setAttribute("href",base0+(p.length?"?"+p.join("&"):""))}
d.getElementById("kazu").addEventListener("click",function(e){var a=e.target.closest("[data-a]"),b=e.target.closest("[data-d]"),t=e.target.closest("[data-t]");if(t)kt=+t.dataset.t;else if(a)ka=+a.dataset.a;else if(b)kd=kd===+b.dataset.d?-1:+b.dataset.d;else return;kz();ev("zukan_count",{area:ka,dish:kd,form:kt})});
})();
'''

CS, CE = "<!--zukan:start-->", "<!--zukan:end-->"


def contact():
    """図鑑から来たとき、選んだ車の名前を相談内容に入れておく。"""
    p = ROOT / "contact.html"
    s = re.sub(re.escape(CS) + ".*?" + re.escape(CE) + "\n?", "", p.read_text(encoding="utf-8"), flags=re.S)
    names = json.dumps({c["id"]: c["name"] for c in CARS}, ensure_ascii=False)
    lists = json.dumps([KAZU["areas"], KAZU["dishes"], KAZU["forms"]], ensure_ascii=False)
    js = f'''{CS}<script>(function(){{var m={names},l={lists},p=new URLSearchParams(location.search),v=(p.get("cars")||"").split(",").filter(function(x){{return Object.prototype.hasOwnProperty.call(m,x)}}).map(function(x){{return m[x]}}),a=l[0][p.get("area")],d=l[1][p.get("dish")],k=+p.get("form")?l[2][p.get("form")]:"",h=[];if(v.length)h.push("呼びたいお店："+v.join(" ／ "));if(d)h.push("呼びたい品目："+d);if(k)h.push("出店の形："+k);if(a)h.push("地域："+a);var t=document.getElementById("yk-body");if(h.length&&t&&!t.value)t.value=h.join("\\n")+"\\n\\n開催日：\\n場所：\\n来場者の見込み：\\n"}})();</script>{CE}
'''
    assert s.count("</body>") == 1
    p.write_text(s.replace("</body>", js + "</body>"), encoding="utf-8")


def main():
    out = ROOT / "kitchencar"
    out.mkdir(exist_ok=True)
    (out / "zukan.css").write_text(CSS + zukan_bg.css(), encoding="utf-8")
    (out / "zukan.js").write_text(JS, encoding="utf-8")
    (out / "index.html").write_text(index(), encoding="utf-8")
    for c in CARS:
        (out / c["id"]).mkdir(exist_ok=True)
        (out / c["id"] / "index.html").write_text(detail(c), encoding="utf-8")
    contact()
    print(f"図鑑 {N}店を書き出しました")


if __name__ == "__main__":
    main()
