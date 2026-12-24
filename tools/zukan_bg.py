"""図鑑の背景の絵柄（屋台・提灯・料理）を1枚のくり返しタイルにする。zukan.py が読み込む。"""
import urllib.parse

# それぞれ 100×100 の枠に線だけで描く
PARTS = {
    "yatai": '<path d="M12 40h76l-8-22H20zM12 40a9.5 9.5 0 0 0 19 0 9.5 9.5 0 0 0 19 0 9.5 9.5 0 0 0 19 0 9.5 9.5 0 0 0 19 0M20 50v40M80 50v40M14 68h72v14H14zM36 18l-5 22M64 18l5 22M50 18v22"/><path d="M34 68v-8h12v8M56 68c0-8 10-8 10 0"/>',
    "car": '<path d="M8 74V28q0-6 6-6h50v52M64 38h14l14 18v18H64M8 74h84"/><path d="M16 32h38v18H16zM12 50h46M70 44h6l9 12H70z"/><circle cx="26" cy="76" r="9" class="f"/><circle cx="76" cy="76" r="9" class="f"/>',
    "chochin": '<path d="M38 14h24M38 86h24M50 4v10M50 86v10"/><path d="M38 14C10 24 10 76 38 86M62 14C90 24 90 76 62 86M22 34h56M17 50h66M22 66h56"/>',
    "kebab": '<path d="M50 4v92M34 18h32l-3 14H37zM32 36h36l-3 15H35zM35 55h30l-3 14H38zM38 73h24l-4 11H42z"/>',
    "crepe": '<path d="M22 36l28 58 28-58"/><path d="M22 36c-6-14 10-22 18-14 4-14 24-12 24 0 12-6 22 4 14 14-14 10-42 10-56 0zM34 60l24-18M42 76l28-24"/><circle cx="48" cy="26" r="5"/>',
    "tako": '<path d="M8 58h84l-8 26H16z"/><circle cx="28" cy="46" r="13"/><circle cx="54" cy="46" r="13"/><circle cx="78" cy="48" r="11"/><path d="M60 34L82 8M22 42q6-6 12 0M48 42q6-6 12 0"/>',
    "beer": '<path d="M24 34h42v52q0 6-6 6H30q-6 0-6-6zM66 46h10q8 0 8 8v14q0 8-8 8H66M36 50v28M46 50v28M56 50v28"/><path d="M22 34c-8-10 6-20 12-12 4-12 20-10 22 0 10-6 18 6 10 12z"/>',
    "yaki": '<path d="M8 50c10-26 44-28 62-6l20-16v44L70 56C52 78 18 74 8 50z"/><circle cx="24" cy="46" r="3"/><path d="M36 36q8 14 0 28M48 34q8 16 0 32M60 38q6 12 0 24"/>',
    "kori": '<path d="M20 52h60l-10 26H30zM40 78h20v12H40zM34 90h32"/><path d="M22 52c0-16 8-18 12-24 4-10 26-14 32 0 6 6 12 10 12 24M40 40l4 6M54 30l4 6M60 42l4 5"/>',
    "cup": '<path d="M26 30h48l-6 62H32zM22 20h56v10H22zM29 50h42l-2 22H31z"/>',
    "senko": '<path d="M50 50V24M50 50l22-14M50 50l24 10M50 50l10 24M50 50L36 74M50 50L25 58M50 50L28 36"/><circle cx="50" cy="14" r="3"/><circle cx="82" cy="30" r="3"/><circle cx="84" cy="64" r="3"/><circle cx="64" cy="84" r="3"/><circle cx="32" cy="84" r="3"/><circle cx="15" cy="62" r="3"/><circle cx="19" cy="30" r="3"/>',
    "imo": '<path d="M10 62C16 30 50 14 88 22c4 34-30 62-62 60-12 0-18-8-16-20z"/><path d="M30 56c10-14 26-22 42-24-4 18-20 30-36 34-6 0-8-4-6-10zM22 72l4-3M80 34l3-4"/>',
}
# (部品, x, y, 大きさ, 傾き)。タイルは 520×520
PLACE = [("yatai", 20, 14, 112, -6), ("crepe", 162, 40, 74, 12), ("chochin", 268, 8, 80, -5), ("car", 380, 34, 116, 5),
         ("yaki", 26, 156, 84, -14), ("beer", 142, 146, 80, 8), ("senko", 258, 128, 84, 0), ("imo", 372, 170, 92, 6),
         ("kebab", 40, 270, 84, 10), ("car", 142, 262, 112, -5), ("kori", 286, 248, 82, -8), ("tako", 402, 290, 88, 8),
         ("cup", 16, 396, 74, -9), ("tako", 118, 402, 88, 6), ("yatai", 240, 372, 112, 5), ("chochin", 390, 404, 82, -8)]


def tile(color, w=3.2):
    g = "".join(f'<g transform="translate({x} {y}) scale({s / 100}) rotate({r} 50 50)">{PARTS[p]}</g>' for p, x, y, s, r in PLACE)
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="3.4" fill="{color}" stroke="none"/>' for x, y in [(146, 24), (252, 92), (368, 132), (130, 250), (246, 236), (384, 268), (20, 254), (504, 262), (104, 372), (224, 382), (376, 366), (508, 388), (360, 508), (106, 506), (500, 148), (8, 132)])
    s = f'<svg xmlns="http://www.w3.org/2000/svg" width="520" height="520" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{g}{dots}</svg>'
    return "url(\"data:image/svg+xml," + urllib.parse.quote(s, safe=" ='/:;,()<>").replace('"', "'").replace("%22", "'") + "\")"


def css():
    # 絵柄は文字の後ろに敷かない。広い画面の左右の余白だけに出す
    return f".zk{{--pb:{tile('#d9a441')}}}" + """
.zk,.zk .card,.zk .mos a,.zk .hero,.zk [style*="--c"]{--c:#c4321a!important}
.zk{position:relative;isolation:isolate;font-weight:500;--ln:#e6dfd2;--ye:#fff3cf}
.zk .cap,.top .tg,.card .no,.card .sz,.film span,.own{color:#4a443d}
.zk .aw{border-bottom:0}
.zk .card>a,.zk .also li,.intro .tx,.sig{border:1px solid var(--ln)}
.zk .card>a{box-shadow:0 2px 10px #1e1b180d}
.zk .card .gn{color:#1e1b18}
.more,.info,.log{border-top-color:var(--ln)}
.flt input,.flt select{border:1.5px solid #cfc5b3}.flt .pill{border-color:#cfc5b3}
.pick{border-color:#c4321a}
/* 一覧の最初の画面 */
.top0{position:relative;isolation:isolate;border-bottom:0;margin-bottom:24px}
.top0::after{content:"";position:absolute;inset:0;z-index:-2;pointer-events:none;background:repeating-conic-gradient(from 4deg at 30% 118%,#ffffff2e 0 7deg,#fff0 7deg 14deg)}
.awn{position:absolute;left:0;right:0;bottom:-24px;height:24px;background:radial-gradient(circle at 18px 6px,#c4321a 17px,#0000 17.5px) 0 0/72px 24px,radial-gradient(circle at 54px 6px,#fffdf8 17px,#0000 17.5px) 0 0/72px 24px}
.tt h1{line-height:0}.tt h1 img{display:block;width:100%;max-width:470px;height:auto}
/* お店のページ */
.zk .hero{background:var(--ye);border-bottom:0}
.zk .hero,.zk .band,.zk .last,.zk .sig{color:#1e1b18!important}
.zk .call,.zk .hero .call,.zk .last .call,.kr .call{background:#c4321a!important;color:#fffdf8!important}
.fact dt{color:#4a443d;opacity:1}.zk .crumb{opacity:1;color:#4a443d}
.zk .band{background:var(--ye)}
.look>div{background:#fffdf8;border-radius:16px;padding:18px 18px 20px}
.zk .fit{border-top:0;margin-top:18px;padding-top:0}
.zk .last{background:#ffc533}
.zk .sig{background:#fffdf8}.sig h3{font-size:clamp(23px,3.4vw,38px)}
.intro .tx{background:#fffdf8;border-radius:18px;padding:22px 20px 6px}
.intro .tx p:last-child{margin-bottom:1em}.intro.solo{grid-template-columns:1fr}
.intro.solo .tx p{max-width:44em}
/* 品目で探す */
.zk .kz{background:var(--ye);color:#1e1b18}
.kz .pill{border-color:#cfc5b3;background:#fffdf8;color:#1e1b18}
.kz .pill[aria-pressed=true]{background:#1e1b18;border-color:#1e1b18;color:#fffdf8}
.bars i{background:#f0a91e}.bars [aria-pressed=true]{background:#fffdf8;color:#c4321a}.bars [aria-pressed=true] i{background:#c4321a}
.kr .kn b{color:#c4321a}.kr .cap{color:#4a443d}
.mb{display:none}
.fd:has(img:nth-child(2):last-child){grid-template-columns:1fr 1fr}.fd:has(img:nth-child(2):last-child) img{aspect-ratio:3/2}.card>a:not(:has(.fd)) .cp img{aspect-ratio:.925}
@media(min-width:960px){.tiles:has(button:nth-child(11)){grid-template-columns:repeat(6,1fr)}.tiles:has(button:nth-child(13)){grid-template-columns:repeat(7,1fr);gap:18px 12px}
.hero .ph{border-left:0}}
@media(min-width:1240px){.zk::before{content:"";position:absolute;inset:0;z-index:-1;pointer-events:none;background:var(--pb) 0 0/340px;opacity:.3;-webkit-mask:linear-gradient(90deg,#000 0,#000 calc(50% - 600px),#0000 calc(50% - 550px),#0000 calc(50% + 550px),#000 calc(50% + 600px));mask:linear-gradient(90deg,#000 0,#000 calc(50% - 600px),#0000 calc(50% - 550px),#0000 calc(50% + 550px),#000 calc(50% + 600px))}}
@media(min-width:760px){.intro .tx{padding:36px 38px 20px}.look>div{padding:26px 28px 28px}}
@media(min-width:640px) and (max-width:959px){.top0 .w{grid-template-columns:1fr 1.15fr;align-items:center}.mos{grid-template-columns:1.5fr 1fr;grid-template-rows:1fr 1fr;height:330px}.mos a:first-child{grid-column:1;grid-row:1/3}.mos a:nth-child(n+2){grid-column:2}.mos a:nth-child(n+4){display:none}.mos img{position:absolute;inset:0;aspect-ratio:auto}}
@media(max-width:639px){.grid{gap:10px}.bars:not(.all) li:nth-child(n+7){display:none}.mb{display:block;margin:12px 0 0}.bars.all+.mb{display:none}.flt{grid-template-columns:1fr auto auto;gap:8px;margin-top:18px}.flt input{grid-column:1/-1}.flt .pills{display:contents}.flt .pill{padding:0 11px}.top0 .w{gap:14px;padding-top:14px;padding-bottom:16px}.top0 .crumb{display:none}.tt h1{margin:0 0 10px}.tt h1 img{max-width:300px;margin:0 auto}.tt .ld{font-size:15px;line-height:1.65;margin:0}.tt .big{display:flex;flex-wrap:wrap;gap:0 16px;margin-top:8px;font-size:13.5px}.tt .big br{display:none}.tt .big b{font-size:25px}
.card .gn{font-size:13px;letter-spacing:-.01em}.fd img{aspect-ratio:5/4}.fd:has(img:nth-child(2):last-child) img{aspect-ratio:15/8}.card>a:not(:has(.fd)) .cp img{aspect-ratio:1}.card .no,.card .sz{font-size:12.5px}
.mos{grid-template-columns:1.5fr 1fr;grid-template-rows:1fr 1fr;height:180px}.mos a:first-child{grid-column:1;grid-row:1/3}.mos a:nth-child(n+2){grid-column:2}.mos a:nth-child(n+4){display:none}.mos img{position:absolute;inset:0;width:100%;height:100%;aspect-ratio:auto;object-fit:cover}}
"""
