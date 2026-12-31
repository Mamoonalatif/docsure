# ruff: noqa: E501  (markup and styles read better unwrapped)
"""Shared page frame: logo, animated 3D header and styles. Pure CSS and SVG: no scripts, no external assets."""

import time

LOGO = """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64' width='64' height='64'><defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='#2c8f77'/><stop offset='1' stop-color='#14503f'/></linearGradient></defs><circle cx='32' cy='32' r='32' fill='url(#g)'/><path fill='none' stroke='#fff' stroke-width='3.6' stroke-linecap='round' stroke-linejoin='round' d='M18 12h28v40l-5-4-5 4-4-4-4 4-5-4-5 4z'/><path fill='none' stroke='#fff' stroke-width='3.6' stroke-linecap='round' stroke-linejoin='round' d='M25 30l5 5 10-11'/></svg>"""
SMALL = LOGO.replace("width='64' height='64'", "width='40' height='40'", 1)
FAVICON = "data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64' width='64' height='64'><defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'><stop offset='0' stop-color='%232c8f77'/><stop offset='1' stop-color='%2314503f'/></linearGradient></defs><circle cx='32' cy='32' r='32' fill='url(%23g)'/><path fill='none' stroke='%23fff' stroke-width='3.6' stroke-linecap='round' stroke-linejoin='round' d='M18 12h28v40l-5-4-5 4-4-4-4 4-5-4-5 4z'/><path fill='none' stroke='%23fff' stroke-width='3.6' stroke-linecap='round' stroke-linejoin='round' d='M25 30l5 5 10-11'/></svg>"
HERO = """<section class=hero><figure class=pal><span>I check the sums twice.</span><svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 160 180' width='160' height='180' role='img' aria-label='Raseed the owl'><ellipse cx='80' cy='171' rx='44' ry='6' fill='#000' opacity='.2'/><g><animateTransform attributeName='transform' type='translate' values='0 0;0 -5;0 0' dur='3.4s' repeatCount='indefinite'/><path d='M36 36L40 8l26 20zM124 36L120 8 94 28z' fill='#8a5a33'/><ellipse cx='80' cy='94' rx='56' ry='70' fill='#a9744a'/><ellipse cx='80' cy='120' rx='36' ry='40' fill='#f3dfc1'/><path d='M66 108l7 7 7-7 7 7 7-7M62 126l9 8 9-8 9 8 9-8' fill='none' stroke='#c9a57a' stroke-width='3'/><circle cx='57' cy='62' r='23' fill='#fff'/><circle cx='103' cy='62' r='23' fill='#fff'/><g><circle cx='59' cy='63' r='9' fill='#111827'/><circle cx='61' cy='61' r='3.0' fill='#fff'/><circle cx='101' cy='63' r='9' fill='#111827'/><circle cx='103' cy='61' r='3.0' fill='#fff'/><animate attributeName='opacity' values='1;1;0;1' keyTimes='0;0.94;0.97;1' dur='4.2s' repeatCount='indefinite'/></g><g fill='none' stroke='#1f2937' stroke-width='3.5'><circle cx='57' cy='62' r='23'/><circle cx='103' cy='62' r='23'/></g><path d='M72 80h16l-8 14z' fill='#e8a23a'/><path d='M26 88q-8 40 20 58 2-32-8-56zM134 88q8 40-20 58-2-32 8-56z' fill='#8a5a33'/><g transform='rotate(10 128 132)'><path d='M114 108h30v46l-5-4-5 4-5-4-5 4-5-4-5 4z' fill='#fffdf7' stroke='#8a7f6a'/><path d='M120 118h18M120 127h12M120 140h18' stroke='#1f6f5c' stroke-width='3'/></g><path d='M62 163v7M72 163v7M88 163v7M98 163v7' stroke='#e8a23a' stroke-width='5' stroke-linecap='round'/></g></svg><figcaption>Raseed</figcaption></figure><div class=words><h3>Approve only what you can trust</h3><span class=badge>Local OCR</span><span class=badge>Arithmetic checks</span><span class=badge>Calibrated threshold</span></div><div class=scene aria-hidden=true><div class=world><span class=sheet style='transform:translate3d(-14px,8px,-48px)'><i></i><i></i><i></i><i></i></span><span class=sheet style='transform:translate3d(0px,0px,0px)'><i></i><i></i><i></i><i></i></span><span class=sheet style='transform:translate3d(14px,-8px,48px)'><i></i><i></i><i></i><i></i><i class=sum></i></span><span class=scan></span><span class=tick style='transform:translate3d(48px,46px,80px)'>&#10003;</span></div></div></section>"""
CSS = """
:root{--bg:#f6f7f9;--card:#fff;--ink:#111827;--muted:#6b7280;--line:#e5e7eb;--accent:#2c8f77;--ok:#047857;--ok-bg:#ecfdf5;--warn:#b45309;--warn-bg:#fffbeb;--bad:#b91c1c;--bad-bg:#fef2f2}
@media (prefers-color-scheme:dark){:root{--bg:#0f1115;--card:#171a21;--ink:#e5e7eb;--muted:#9ca3af;--line:#2a2f3a;--accent:#2c8f77;--ok:#34d399;--ok-bg:#0c2a21;--warn:#fbbf24;--warn-bg:#2b210a;--bad:#f87171;--bad-bg:#2d1315}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,"Segoe UI",sans-serif}
header{background:var(--card);border-bottom:1px solid var(--line)}
header div{max-width:68rem;margin:0 auto;padding:.9rem 1.25rem;display:flex;align-items:center;gap:.75rem;flex-wrap:wrap}
.logo{width:2rem;height:2rem;border-radius:.5rem;background:var(--accent);color:#fff;display:grid;place-items:center;font-weight:700}
header h1{font-size:1.1rem;margin:0}header p{margin:0;color:var(--muted);font-size:.85rem}
nav{margin-left:auto;display:flex;gap:1rem}a{color:var(--accent);text-decoration:none}
main{max-width:68rem;margin:0 auto;padding:1.25rem}
h2{font-size:.8rem;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin:1.5rem 0 .6rem}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(10rem,1fr));gap:.75rem}
.stat,.card{background:var(--card);border:1px solid var(--line);border-radius:.75rem;padding:1rem}
.stat b{display:block;font-size:1.7rem;line-height:1.2}.stat span{color:var(--muted);font-size:.85rem}
.card{margin-bottom:.75rem}.row{display:flex;gap:.75rem;align-items:center;flex-wrap:wrap}
.badge{font-size:.75rem;font-weight:600;border-radius:99px;padding:.15rem .6rem;background:var(--line)}
.ok{color:var(--ok);background:var(--ok-bg)}.warn{color:var(--warn);background:var(--warn-bg)}.bad{color:var(--bad);background:var(--bad-bg)}
.note{border-radius:.5rem;padding:.45rem .75rem;margin:.5rem 0;font-size:.9rem}
.muted{color:var(--muted)}.right{margin-left:auto}
input,select,button{font:inherit;color:inherit}
input,select{background:var(--card);border:1px solid var(--line);border-radius:.5rem;padding:.45rem .65rem}
button{background:var(--accent);color:#fff;border:0;border-radius:.5rem;padding:.5rem 1rem;font-weight:600;cursor:pointer}
button.ghost{background:transparent;color:var(--ink);border:1px solid var(--line)}
table{width:100%;border-collapse:collapse;font-size:.9rem}th,td{text-align:left;padding:.45rem .5rem;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--muted);font-weight:600}code,pre{font:.85rem/1.5 Consolas,monospace}pre{background:var(--bg);border-radius:.5rem;padding:.75rem;overflow:auto;margin:.5rem 0}
.empty{text-align:center;color:var(--muted);padding:2rem}

.hero{background:radial-gradient(120% 140% at 85% 20%,color-mix(in srgb,var(--accent) 45%,#0b1020),#0b1020 70%);
color:#fff;border-radius:1rem;padding:1.5rem 2rem;display:flex;gap:1.5rem;align-items:center;justify-content:space-between;
margin-bottom:1.25rem;overflow:hidden;flex-wrap:wrap}
.hero h3{font-size:1.7rem;line-height:1.25;margin:0 0 .8rem;max-width:24rem}
.hero .badge{background:rgba(255,255,255,.14);color:#fff;margin-right:.35rem;display:inline-block;margin-bottom:.35rem}
.pal{margin:0;text-align:center;font:600 12px system-ui;position:relative}
.pal span{display:inline-block;background:#fff;color:#111827;border-radius:12px 12px 12px 2px;padding:5px 11px;margin-bottom:2px}
.pal svg{display:block;width:9.5rem;height:auto;margin:0 auto}.words{flex:1;min-width:14rem}
.scene{width:17rem;height:12.5rem;perspective:700px;position:relative;margin:0 auto}
.world{position:absolute;left:50%;top:50%;width:0;height:0;transform-style:preserve-3d;
animation:spin 16s linear infinite;animation-delay:var(--t,0s)}
.world>*{position:absolute;left:0;top:0;transform-style:preserve-3d}
@keyframes spin{from{transform:rotateX(-14deg) rotateY(0)}to{transform:rotateX(-14deg) rotateY(360deg)}}
@keyframes sway{0%,100%{transform:rotateX(8deg) rotateY(-34deg)}50%{transform:rotateX(-6deg) rotateY(34deg)}}
@keyframes sweep{0%,100%{translate:0 -62px}50%{translate:0 62px}}
@keyframes pulse{50%{box-shadow:0 0 22px 8px rgba(248,113,113,.75)}}
@keyframes counter{from{transform:rotateY(0)}to{transform:rotateY(-360deg)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
@media (max-width:40rem){.hero{padding:1.25rem}.hero h3{font-size:1.3rem}}
.card{box-shadow:0 1px 2px rgba(0,0,0,.05),0 8px 24px -18px rgba(0,0,0,.35)}
.stat{transition:transform .2s}.stat:hover{transform:translateY(-3px)}
header img{width:2.4rem;height:2.4rem}

.world{animation:sway 9s ease-in-out infinite}
.sheet{width:108px;height:140px;margin:-70px -54px;background:linear-gradient(#fff,#e0e7ff);border-radius:6px;padding:16px 14px;
box-shadow:0 10px 30px rgba(0,0,0,.35)}
.sheet i{display:block;height:7px;border-radius:4px;background:#c7d2fe;margin-bottom:13px}
.sheet i:nth-child(2){width:72%}.sheet i:nth-child(3){width:86%}.sheet i.sum{background:var(--accent);height:10px}
.scan{width:150px;height:2px;margin-left:-75px;transform:translateZ(70px);background:#22d3ee;box-shadow:0 0 16px 4px #22d3ee;animation:sweep 3s ease-in-out infinite}
.tick{width:34px;height:34px;margin:-17px;border-radius:50%;background:#10b981;text-align:center;font:700 20px/34px system-ui}

:root{--bg:#f3ecdd;--card:#fffdf7;--ink:#2b2a26;--muted:#6f6a5c;--line:#d8ceb6;--accent:#1f6f5c;--ok:#1f6f5c;--ok-bg:#e1f0e6;--warn:#a2540c;--warn-bg:#fdebcf;--bad:#a12622;--bad-bg:#fbe1dc}
body{font-family:Cambria,Georgia,serif;background-image:repeating-linear-gradient(var(--bg) 0 31px,#e6ddc8 31px 32px)}
header{background:var(--bg);border-bottom:3px double var(--ink)}header h1{font-size:1.5rem;font-variant:small-caps;letter-spacing:.04em}
.hero{background:var(--card);color:var(--ink);border:1.5px dashed #a89c7c;border-radius:0;flex-direction:row-reverse}
.hero h3{font-style:italic;font-size:1.9rem}.hero .badge{background:transparent;color:var(--accent);border:1.5px solid var(--accent);border-radius:2px}
.pal span{background:var(--ink);color:var(--card)}
.stats{gap:0;border:1px solid var(--line);background:var(--card)}.stat{border:0;border-right:1px dashed var(--line);border-radius:0;box-shadow:none;text-align:center}
.stat b,input,td{font-family:'Courier New',monospace}.stat b{font-size:2.1rem}
.card{border-radius:0;border-bottom:0;padding-bottom:1.4rem;position:relative;box-shadow:0 6px 14px -10px rgba(60,45,10,.5)}
.card::after{content:'';position:absolute;left:0;right:0;bottom:-8px;height:8px;background:linear-gradient(135deg,var(--card) 50%,transparent 50%) 0 0/14px 14px,linear-gradient(-135deg,var(--card) 50%,transparent 50%) 0 0/14px 14px}
.card{margin-bottom:1.6rem}input,select,button,.badge,.note{border-radius:2px}
"""


def frame(body: str, nav: str = "", head: str = "", extra_css: str = "") -> str:
    """`body`, `nav` and `head` are HTML: callers escape anything that did not come from this code."""
    phase = f"--t:-{time.time() % 1584:.2f}s"  # keeps animations in step when a page reloads itself
    return (
        "<!doctype html><html lang=en><head><meta charset=utf-8>"
        "<meta name=viewport content='width=device-width,initial-scale=1'>"
        f"<title>DocSure</title><link rel=icon href=\"{FAVICON}\">{head}<style>{CSS}{extra_css}</style></head>"
        f"<body style='{phase}'><header><div>{SMALL}"
        "<section><h1>DocSure</h1><p>Receipt reader that knows when it is unsure</p></section>"
        f"<nav>{nav}</nav></div></header><main>{HERO}{body}</main></body></html>"
    )


def stat(value: object, label: str, tone: str = "") -> str:
    return f"<div class='stat {tone}'><b>{value}</b><span>{label}</span></div>"
