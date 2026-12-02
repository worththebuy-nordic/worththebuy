"""Build Swedish buying guides (köpguider) for the Worth The Buy site.

Usage: python3 tools/build_guide.py guides/<slug>.json [more.json ...]
       python3 tools/build_guide.py --all            # rebuild every guide + guide index + sitemap

Guide JSON:
{
  "slug": "julklappar-till-bilagaren",
  "title": "Julklappar till bilägaren – 5 smarta prylar för vintern",
  "description": "Meta description, max ~155 tecken.",
  "date": "2026-12-02",
  "intro": ["Stycke 1", "Stycke 2"],
  "items": [
    {"key": "noco40", "name": "NOCO Boost Plus GB40", "heading": "Starthjälp utan startkablar",
     "text": "Varför den passar (egna ord, inga priser/betyg/superlativ).",
     "facts": ["1000 A toppström", "..."], "note": "Tänk på: ...",
     "link": "https://www.amazon.se/dp/<ASIN>?tag=worththebuy0c-21"}
  ],
  "outro": "Avslutande stycke"
}
Images: the product illustration from index.html (card with the same id) is saved as img/<key>.png.
Rules: only verified facts, no prices, ratings or superlatives, no Amazon images.
"""
import base64, html, json, os, re, sys, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://worththebuy-nordic.github.io/worththebuy"
TAG = "worththebuy0c-21"
E = html.escape

CSS = """:root{--dark:#0b3340;--deep:#08262f;--mint:#3ddc97;--coral:#ff8a65;--soft:#c4dee4;--card:#11414f}
*{box-sizing:border-box}body{margin:0;background:var(--deep);color:#fff;font-family:Inter,system-ui,sans-serif;-webkit-font-smoothing:antialiased;line-height:1.6}
a{color:var(--mint)}header{background:var(--dark);padding:18px 20px;border-bottom:1px solid #1b5566}
.top{max-width:760px;margin:0 auto;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
.logo{color:#fff;text-decoration:none;font-weight:800;letter-spacing:.5px;font-size:18px}.nav a{color:var(--soft);text-decoration:none;font-weight:600;margin-left:14px;font-size:14px}
article{max-width:760px;margin:0 auto;padding:26px 18px 10px}h1{font-size:32px;line-height:1.2;margin:6px 0 10px}
.meta{color:var(--soft);font-size:13px}.disc{background:#0f3a46;border-left:4px solid var(--coral);padding:10px 14px;border-radius:8px;color:var(--soft);font-size:14px;margin:16px 0}
.lead{font-size:17px;color:#e6f2f5}.toc{background:var(--card);border-radius:14px;padding:14px 18px;margin:18px 0}.toc ol{margin:6px 0 0;padding-left:20px}
.item{background:var(--card);border:1px solid #1d5869;border-radius:18px;padding:18px;margin:22px 0;display:grid;grid-template-columns:130px 1fr;gap:18px}
.item img{width:130px;height:130px;object-fit:contain;background:var(--dark);border-radius:14px}
.num{color:var(--mint);font-weight:800;font-size:13px;letter-spacing:1px;text-transform:uppercase}
.item h2{margin:2px 0 8px;font-size:22px;line-height:1.25}.item h3{margin:0 0 6px;font-size:15px;color:var(--soft);font-weight:600}
.item ul{margin:8px 0 12px;padding-left:20px;color:#e6f2f5}.note{color:var(--soft);font-size:14px}
.btn{display:inline-block;background:var(--mint);color:var(--dark);font-weight:800;text-decoration:none;padding:11px 18px;border-radius:12px;margin-top:6px}
footer{max-width:760px;margin:0 auto;padding:24px 18px 40px;color:var(--soft);font-size:13px}
@media(max-width:560px){.item{grid-template-columns:1fr}.item img{width:110px;height:110px}h1{font-size:26px}}
.list a.g{display:block;background:var(--card);border:1px solid #1d5869;border-radius:14px;padding:16px;margin:12px 0;color:#fff;text-decoration:none}
.list a.g span{display:block;color:var(--soft);font-size:14px;margin-top:4px}"""

def head(title, desc, url, extra=""):
    return f"""<!DOCTYPE html>
<html lang="sv"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{url}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:type" content="article"><meta property="og:url" content="{url}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap" rel="stylesheet">
<style>{CSS}</style>{extra}</head><body>
<header><div class="top"><a class="logo" href="{SITE}/">WORTH THE BUY</a><div class="nav"><a href="{SITE}/guider/">Köpguider</a><a href="{SITE}/">Alla produkter</a></div></div></header>"""

FOOT = """<footer><p><strong>Annonslänkar.</strong> Som Amazon-partner tjänar jag pengar på kvalificerade köp – det kostar inget extra för dig.
Bilderna är egna animerade illustrationer, inte produktfoton. Kontrollera alltid pris, mått och kompatibilitet på produktsidan innan du köper.</p></footer></body></html>"""

def save_image(key):
    os.makedirs(os.path.join(ROOT, "img"), exist_ok=True)
    out = os.path.join(ROOT, "img", f"{key}.png")
    if os.path.exists(out): return f"{SITE}/img/{key}.png"
    s = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    m = re.search(rf'<article class="card[^"]*" id="{re.escape(key)}">.*?src="data:image/png;base64,([^"]+)"', s, re.S)
    if not m: return None
    open(out, "wb").write(base64.b64decode(m.group(1)))
    return f"{SITE}/img/{key}.png"

def build(path):
    g = json.load(open(path, encoding="utf-8"))
    url = f"{SITE}/guider/{g['slug']}.html"
    for it in g["items"]:
        assert it["link"].startswith("https://www.amazon.se/dp/") and f"tag={TAG}" in it["link"], it["link"]
    items_ld = [{"@type": "ListItem", "position": i + 1, "name": it["name"], "url": f"{url}#{it['key']}"} for i, it in enumerate(g["items"])]
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": g["title"], "description": g["description"],
          "datePublished": g["date"], "dateModified": g.get("updated", g["date"]), "inLanguage": "sv-SE",
          "author": {"@type": "Organization", "name": "Worth The Buy"},
          "mainEntity": {"@type": "ItemList", "itemListElement": items_ld}}
    out = [head(g["title"], g["description"], url, f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>')]
    out.append(f'<article><div class="meta">Köpguide · uppdaterad {E(g.get("updated", g["date"]))}</div><h1>{E(g["title"])}</h1>')
    out.append('<div class="disc">Guiden innehåller annonslänkar till Amazon.se. Som Amazon-partner tjänar jag pengar på kvalificerade köp.</div>')
    for i, p in enumerate(g["intro"]):
        out.append(f'<p class="{"lead" if i == 0 else ""}">{E(p)}</p>')
    out.append('<nav class="toc"><strong>I guiden</strong><ol>' + "".join(f'<li><a href="#{it["key"]}">{E(it["name"])}</a> – {E(it["heading"])}</li>' for it in g["items"]) + "</ol></nav>")
    for i, it in enumerate(g["items"]):
        img = save_image(it["key"])
        pic = f'<img src="{img}" alt="Illustration av {E(it["name"])}" loading="lazy" width="130" height="130">' if img else "<div></div>"
        facts = "".join(f"<li>{E(f)}</li>" for f in it.get("facts", []))
        note = f'<p class="note">{E(it["note"])}</p>' if it.get("note") else ""
        out.append(f'''<section class="item" id="{it["key"]}">{pic}<div><div class="num">{i + 1}. {E(it.get("cat", ""))}</div>
<h2>{E(it["name"])}</h2><h3>{E(it["heading"])}</h3><p>{E(it["text"])}</p><ul>{facts}</ul>{note}
<a class="btn" href="{E(it["link"])}" target="_blank" rel="sponsored nofollow noopener">Se på Amazon.se</a></div></section>''')
    if g.get("outro"): out.append(f"<p>{E(g['outro'])}</p>")
    out.append(f'<p><a href="{SITE}/guider/">Fler köpguider →</a></p></article>' + FOOT)
    os.makedirs(os.path.join(ROOT, "guider"), exist_ok=True)
    open(os.path.join(ROOT, "guider", f"{g['slug']}.html"), "w", encoding="utf-8").write("\n".join(out))
    print("guide:", url)
    return g

def index_and_sitemap():
    guides = sorted((json.load(open(p, encoding="utf-8")) for p in glob.glob(os.path.join(ROOT, "guides", "*.json"))),
                    key=lambda g: g.get("updated", g["date"]), reverse=True)
    url = f"{SITE}/guider/"
    body = [head("Köpguider – Worth The Buy", "Svenska köpguider med smarta prylar från Amazon.se: julklappar, laddtillbehör, vinterprylar och mer.", url),
            '<article class="list"><h1>Köpguider</h1><p class="lead">Smarta prylar sorterade efter behov – från videorna och lite till.</p>']
    for g in guides:
        body.append(f'<a class="g" href="{SITE}/guider/{g["slug"]}.html"><strong>{E(g["title"])}</strong><span>{E(g["description"])}</span></a>')
    body.append("</article>" + FOOT)
    open(os.path.join(ROOT, "guider", "index.html"), "w", encoding="utf-8").write("\n".join(body))
    urls = [f"{SITE}/", url] + [f"{SITE}/guider/{g['slug']}.html" for g in guides]
    lastmod = {f"{SITE}/guider/{g['slug']}.html": g.get("updated", g["date"]) for g in guides}
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        lm = f"<lastmod>{lastmod[u]}</lastmod>" if u in lastmod else ""
        sm.append(f"<url><loc>{u}</loc>{lm}</url>")
    sm.append("</urlset>")
    open(os.path.join(ROOT, "sitemap.xml"), "w").write("\n".join(sm))
    open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    # link to the guides from the product page header (once)
    p = os.path.join(ROOT, "index.html"); s = open(p, encoding="utf-8").read()
    if 'class="guidelink"' not in s:
        s = s.replace('<div class="stamp">', f'<p><a class="guidelink" href="{SITE}/guider/" style="color:#3ddc97;font-weight:800">Köpguider: julklappar och smarta prylar →</a></p><div class="stamp">', 1)
        open(p, "w", encoding="utf-8").write(s)
    print("index + sitemap:", len(guides), "guides")

if __name__ == "__main__":
    files = glob.glob(os.path.join(ROOT, "guides", "*.json")) if "--all" in sys.argv else [a for a in sys.argv[1:] if a.endswith(".json")]
    for f in files: build(f)
    index_and_sitemap()
