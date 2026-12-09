"""Gumroad 상품: Small Business One-Page Website Templates 생성기."""
import html, json, pathlib, sys

BASE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<!-- =========================================================
  EDIT ME: everything you need to change is marked "EDIT".
  1) Colors  -> :root variables below
  2) Text    -> search for the section comments
  3) Photo   -> replace .hero-art with <img src="your-photo.jpg">
  Deploy free: drag this folder onto app.netlify.com/drop
========================================================== -->
<title>{name} | {tagline}</title>
<meta name="description" content="{lead}">
<style>
/* EDIT: brand colors */
:root{{--ink:{ink};--bg:{bg};--accent:{accent};--soft:{soft};--muted:{muted};--dark:{dark};--dark-sub:{darksub}}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,"Helvetica Neue",Arial,sans-serif;color:var(--ink);background:var(--bg);line-height:1.65}}
a{{color:inherit;text-decoration:none}}
.wrap{{max-width:1080px;margin:0 auto;padding:0 24px}}
header{{position:sticky;top:0;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(8px);border-bottom:1px solid var(--soft);z-index:10}}
header .wrap{{display:flex;align-items:center;justify-content:space-between;height:64px}}
.logo{{font-weight:800;letter-spacing:-.02em;font-size:20px}}.logo span{{color:var(--accent)}}
nav a{{margin-left:24px;font-size:15px;color:var(--muted)}}nav a:hover{{color:var(--accent)}}
.btn{{display:inline-block;background:var(--accent);color:#fff;padding:14px 26px;border-radius:999px;font-weight:700;transition:transform .15s}}
.btn:hover{{transform:translateY(-2px)}}.btn.ghost{{background:transparent;color:var(--ink);border:1.5px solid var(--ink)}}
.hero{{padding:96px 0 80px;display:grid;grid-template-columns:1.1fr .9fr;gap:56px;align-items:center}}
.eyebrow{{color:var(--accent);font-weight:700;font-size:13px;letter-spacing:.12em;text-transform:uppercase}}
h1{{font-size:clamp(34px,5vw,56px);line-height:1.12;letter-spacing:-.03em;margin:14px 0 20px}}
.lead{{font-size:18px;color:var(--muted);margin-bottom:32px}}
.cta{{display:flex;gap:12px;flex-wrap:wrap}}
.hero-art{{aspect-ratio:1;border-radius:32px;background:{art};position:relative;overflow:hidden;box-shadow:0 30px 60px -24px color-mix(in srgb,var(--accent) 60%,transparent)}}
.hero-art::after{{content:"{artword}";position:absolute;right:24px;bottom:16px;font-size:64px;font-weight:900;color:rgba(255,255,255,.88);letter-spacing:-.04em}}
.hero img{{width:100%;aspect-ratio:1;object-fit:cover;border-radius:32px}}
.badges{{display:flex;gap:32px;margin-top:40px;flex-wrap:wrap}}.badges b{{display:block;font-size:26px;color:var(--accent)}}.badges small{{color:var(--muted)}}
section{{padding:80px 0}}h2{{font-size:32px;letter-spacing:-.02em;margin-bottom:12px}}.sub{{color:var(--muted);margin-bottom:40px}}
.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}}
.card{{background:#fff;border:1px solid var(--soft);border-radius:20px;padding:28px}}
.tag{{display:inline-block;font-size:12px;background:var(--soft);padding:4px 10px;border-radius:999px;margin-bottom:14px}}
.card h3{{font-size:20px;margin-bottom:6px}}.card p{{color:var(--muted);font-size:15px;margin-bottom:16px}}.price{{font-weight:800;font-size:18px}}
.dark{{background:var(--dark);color:#fff}}.dark .sub{{color:var(--dark-sub)}}
.steps{{display:grid;grid-template-columns:repeat(4,1fr);gap:20px;counter-reset:s}}
.steps div{{border-top:2px solid var(--accent);padding-top:18px}}
.steps div::before{{counter-increment:s;content:"0" counter(s);font-weight:900;color:var(--accent);font-size:14px}}
.steps h4{{font-size:18px;margin:6px 0}}.steps p{{color:var(--dark-sub);font-size:14px}}
.quote p{{color:var(--ink)!important;font-size:16px}}.who{{color:var(--muted);font-size:14px}}
.visit{{display:grid;grid-template-columns:1fr 1fr;gap:40px}}
dt{{font-weight:700;margin-top:16px}}dd{{color:var(--muted)}}
.map{{aspect-ratio:4/3;border-radius:20px;overflow:hidden;background:var(--soft)}}.map iframe{{width:100%;height:100%;border:0}}
.final{{background:var(--accent);color:#fff;border-radius:28px;padding:56px;text-align:center}}
.final .btn{{background:#fff;color:var(--accent);margin-top:24px}}
footer{{padding:40px 0;color:var(--muted);font-size:13px;text-align:center}}
@media(max-width:820px){{.hero,.visit{{grid-template-columns:1fr}}.grid{{grid-template-columns:1fr}}.steps{{grid-template-columns:1fr 1fr}}nav{{display:none}}.hero{{padding-top:56px}}.final{{padding:40px 24px}}}}
</style>
</head>
<body>
<header><div class="wrap"><a class="logo" href="#">{logo}<span>.</span></a>
<nav><a href="#offer">{nav1}</a><a href="#process">{nav2}</a><a href="#visit">Visit</a></nav>
<a class="btn" href="#book" style="padding:10px 20px;font-size:14px">{cta_short}</a></div></header>
<main>
<!-- EDIT: hero -->
<div class="wrap hero"><div>
<div class="eyebrow">{eyebrow}</div><h1>{h1}</h1><p class="lead">{lead}</p>
<div class="cta"><a class="btn" href="#book">{cta}</a><a class="btn ghost" href="#offer">{cta2}</a></div>
<div class="badges">{badges}</div></div>
<div class="hero-art" role="img" aria-label="{name}"></div><!-- swap for <img src="photo.jpg" alt=""> --></div>
<!-- EDIT: offer / menu / services -->
<section id="offer"><div class="wrap"><h2>{offer_h}</h2><p class="sub">{offer_sub}</p><div class="grid">{cards}</div></div></section>
<!-- EDIT: process -->
<section class="dark" id="process"><div class="wrap"><h2>{proc_h}</h2><p class="sub">{proc_sub}</p><div class="steps">{steps}</div></div></section>
<!-- EDIT: testimonials -->
<section><div class="wrap"><h2>What people say</h2><p class="sub">Replace with real reviews from your customers.</p><div class="grid">{quotes}</div></div></section>
<!-- EDIT: visit / contact -->
<section id="visit"><div class="wrap visit"><div><h2>{visit_h}</h2><dl>{info}</dl></div>
<div class="map"><!-- Paste a Google Maps embed <iframe> here --></div></div></section>
<section id="book"><div class="wrap"><div class="final"><h2>{final_h}</h2><p>{final_p}</p><a class="btn" href="{final_link}">{final_btn}</a></div></div></section>
</main><footer>© {name}. All rights reserved.</footer>
</body></html>
"""

T = json.loads(pathlib.Path(__file__).with_name("templates.json").read_text())
out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "product/gumroad/templates")
for key, d in T.items():
    e = {k: html.escape(v) if isinstance(v, str) and k not in ("h1", "art") else v for k, v in d.items()}
    e["badges"] = "".join(f"<div><b>{html.escape(a)}</b><small>{html.escape(b)}</small></div>" for a, b in d["badges"])
    e["cards"] = "".join(f'<div class="card"><span class="tag">{html.escape(t)}</span><h3>{html.escape(h)}</h3><p>{html.escape(p)}</p><div class="price">{html.escape(pr)}</div></div>' for t, h, p, pr in d["cards"])
    e["steps"] = "".join(f"<div><h4>{html.escape(h)}</h4><p>{html.escape(p)}</p></div>" for h, p in d["steps"])
    e["quotes"] = "".join(f'<div class="card quote"><p>“{html.escape(q)}”</p><div class="who">— {html.escape(w)}</div></div>' for q, w in d["quotes"])
    e["info"] = "".join(f"<dt>{html.escape(a)}</dt><dd>{html.escape(b)}</dd>" for a, b in d["info"])
    p = out / key; p.mkdir(parents=True, exist_ok=True)
    (p / "index.html").write_text(BASE.format(**e), encoding="utf-8")
    print("built", p)
