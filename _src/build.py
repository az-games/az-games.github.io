import re, json, html, os, sys
from data import CATS, OLD, NEW, HOT, TRENDING, HG

SITE = "https://az-games.github.io"
OUT = sys.argv[1] if len(sys.argv) > 1 else "site"
GA = "G-9P5ZV7N1SY"
GSV = "eQXDDZIL3ojogQVITfnitTkxJvqhfOcIQYF0NDThzvw"

GAMES = [dict(slug=s, name=n, img="/" + i, cat=c, new=False, embed=None) for s, n, i, c in OLD]
GAMES += [dict(slug=s, name=n, img=f"/rs/imgs/{s}.webp", cat=c, new=True, embed=h) for s, n, h, i, c in NEW]
BY = {g["slug"]: g for g in GAMES}
CATN = {k: n for k, n, _ in CATS}
CATI = {k: p for k, _, p in CATS}

def icon(path, cls="ic"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true"><path d="{path}"/></svg>'

I_HOME = "M3 11 12 3l9 8M5 9.5V21h5v-6h4v6h5V9.5"
I_NEW = "M12 2l2.4 6.9H22l-6 4.6 2.3 7L12 16.3 5.7 20.5 8 13.5 2 8.9h7.6z"
I_HOT = "M12 22c4 0 7-3 7-7 0-5-5-7-4-13-3 2-5 5-5 8-1-1-2-2-2-4-2 2-3 5-3 9 0 4 3 7 7 7z"
I_TREND = "M3 17l6-6 4 4 8-8M15 7h6v6"

def md2html(md):
    out, inlist, para = [], False, []
    def inline(s):
        s = html.escape(s, quote=False)
        s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
        def lk(m):
            href = m.group(2).replace(SITE, "")  or "/"
            return f'<a href="{href}">{m.group(1)}</a>'
        return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', lk, s)
    def flush():
        if para: out.append(f"<p>{inline(' '.join(para))}</p>"); para.clear()
    for line in md.splitlines():
        if line.startswith("META:"): continue
        m = re.match(r'^(#{1,3}) (.*)', line)
        if m:
            flush()
            if inlist: out.append("</ul>"); inlist = False
            n = len(m.group(1)); out.append(f"<h{n}>{inline(m.group(2))}</h{n}>"); continue
        if line.startswith("- "):
            flush()
            if not inlist: out.append("<ul>"); inlist = True
            out.append(f"<li>{inline(line[2:])}</li>"); continue
        if not line.strip():
            flush()
            if inlist: out.append("</ul>"); inlist = False
            continue
        para.append(line.strip())
    flush()
    if inlist: out.append("</ul>")
    return "\n".join(out)

def meta_of(md): return re.search(r'^META: (.*)$', md, re.M).group(1)

def tile(g, big=False, badge=None):
    b = badge or ("New" if g["new"] else "")
    bh = f'<span class="badge b-{b.lower().replace(" ", "")}">{b}</span>' if b else ""
    return (f'<a class="tile{" big" if big else ""}" href="/{g["slug"]}" title="{html.escape(g["name"])}">'
            f'<img src="{g["img"]}" alt="{html.escape(g["name"])}" loading="lazy" width="320" height="200">'
            f'{bh}<span class="tn">{html.escape(g["name"])}</span></a>')

def row(title, games, more=None, badge=None, hid=None, rows=2):
    m = f'<a class="more" href="{more}">View more</a>' if more else ""
    idattr = f' id="{hid}"' if hid else ""
    return (f'<section class="sec"{idattr}><div class="sh"><h2>{title}</h2>{m}</div>'
            f'<div class="grid" data-rows="{rows}">{"".join(tile(g, badge=badge) for g in games)}</div></section>')

def sidebar(active=""):
    items = [("/", "Home", I_HOME, "home"), ("/#new-games", "New Games", I_NEW, "new"),
             ("/#hot-games", "Hot Games", I_HOT, "hot"), ("/#trending", "Trending", I_TREND, "trend")]
    top = "".join(f'<a class="nv{" on" if active == k else ""}" href="{h}">{icon(p)}<span>{t}</span></a>' for h, t, p, k in items)
    cats = "".join(f'<a class="nv{" on" if active == k else ""}" href="/{k}-games">{icon(p)}<span>{n} Games</span></a>' for k, n, p in CATS)
    return f'<aside class="side" id="side"><nav>{top}<hr>{cats}</nav></aside>'

CSS = open(os.path.join(os.path.dirname(__file__), "theme.css")).read()
JS = open(os.path.join(os.path.dirname(__file__), "theme.js")).read()

def page(title, desc, path, body, active="", og_img=f"{SITE}/rs/imgs/az-games-cover.png", extra_head=""):
    url = SITE + path
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow">
<meta name="google-site-verification" content="{GSV}">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/rs/imgs/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/rs/imgs/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="AZ Games">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#ff4a26">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@600;700;800;900&display=swap" rel="stylesheet">
<style>{CSS}</style>
{extra_head}
<script async src="https://www.googletagmanager.com/gtag/js?id={GA}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GA}');</script>
</head>
<body>
<header class="top">
<button class="burger" id="burger" aria-label="Toggle menu"><svg viewBox="0 0 24 24"><path d="M3 6h18M3 12h18M3 18h12"/></svg></button>
<a class="logo" href="/" aria-label="AZ Games home"><img src="/rs/imgs/az-games-logo.png" alt="AZ Games" width="175" height="40"></a>
<form class="search" role="search" id="sf"><input id="q" type="search" placeholder="Search free games" aria-label="Search games" autocomplete="off"><svg viewBox="0 0 24 24"><path d="M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM21 21l-5-5"/></svg><div class="sr" id="sr"></div></form>
<a class="rnd" id="rnd" href="/" aria-label="Random game"><svg viewBox="0 0 24 24"><path d="M4 4h16v16H4zM8.5 8.5h.01M15.5 15.5h.01M15.5 8.5h.01M8.5 15.5h.01M12 12h.01"/></svg></a>
</header>
<div class="wrap">
{sidebar(active)}
<main class="main">
{body}
<footer class="foot">
<img src="/rs/imgs/az-games-logo.png" alt="AZ Games" width="140" height="32">
<p class="fc">{" · ".join(f'<a href="/{k}-games">{n} Games</a>' for k, n, _ in CATS)}</p>
<p class="cp">az-games.github.io</p>
</footer>
</main>
</div>
<script>window.AZ={json.dumps([[g["slug"], g["name"]] for g in GAMES])};</script>
<script>{JS}</script>
</body>
</html>"""

def home(md):
    hot = [BY[s] for s in HOT]
    hotgrid = (f'<section class="sec" id="hot-games"><div class="sh"><h2>Hot Free Games</h2></div>'
               f'<div class="hot" data-rows="3">{tile(hot[0], big=True, badge="Hot")}{"".join(tile(g, badge="Hot") for g in hot[1:])}</div></section>')
    parts = [hotgrid,
             row("Trending Unblocked Games", [BY[s] for s in TRENDING], None, "Top rated", "trending"),
             row("New Games", [g for g in GAMES if g["new"]], None, None, "new-games")]
    for k, n, _ in CATS:
        gs = [g for g in GAMES if g["cat"] == k]
        if gs: parts.append(row(f"{n} Games", gs, f"/{k}-games", None, f"cat-{k}", 1))
    parts.append(f'<article class="art">{md2html(md)}</article>')
    ld = {"@context": "https://schema.org", "@type": "WebSite", "name": "AZ Games", "url": SITE + "/",
          "description": meta_of(md)}
    head = f'<script type="application/ld+json">{json.dumps(ld)}</script>'
    return page("AZ Games - Free Games Online Unblocked", meta_of(md), "/", "\n".join(parts), "home", extra_head=head)

import hashlib, random as _random
def related(g):
    rnd = _random.Random(int(hashlib.md5(g["slug"].encode()).hexdigest(), 16))
    same = [x for x in GAMES if x["cat"] == g["cat"] and x["slug"] != g["slug"]]
    rnd.shuffle(same)
    hot = [x for x in GAMES if x["slug"] in HOT and x["cat"] != g["cat"] and x["slug"] != g["slug"]]
    hot.sort(key=lambda x: HOT.index(x["slug"]))
    side = (same + hot)[:24]
    used = {x["slug"] for x in side} | {g["slug"]}
    newg = [x for x in GAMES if x["new"] and x["slug"] not in used][:24]
    if len(newg) < 24:
        newg += [x for x in GAMES if x["new"] and x["slug"] != g["slug"] and x not in newg][:24 - len(newg)]
    side_html = "".join(tile(x) for x in side)
    new_html = (f'<section class="sec newb"><div class="sh"><h2>New Games</h2>'
                f'<a class="more" href="/#new-games">See all</a></div>'
                f'<div class="grid" data-rows="2">{"".join(tile(x, badge="New") for x in newg)}</div></section>')
    return side_html, new_html

def game_page(g, md):
    side, newb = related(g)
    body = f"""<div class="gp">
<div class="gl">
<div class="stage" id="stage" data-src="{g['embed']}">
<img class="bgimg" src="{g['img']}" alt="">
<div class="cover"><img src="{g['img']}" alt="{html.escape(g['name'])}" width="200" height="125"><p class="gt">{html.escape(g['name'])}</p><button class="play" id="play">Play now</button></div>
</div>
<div class="bar"><span class="bn">{html.escape(g['name'])}</span><a class="chip" href="/{g['cat']}-games">{CATN[g['cat']]} Games</a><button class="fs" id="fs" aria-label="Fullscreen"><svg viewBox="0 0 24 24"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg></button></div>
<nav class="crumb"><a href="/">AZ Games</a> › <a href="/{g['cat']}-games">{CATN[g['cat']]} Games</a> › <span>{html.escape(g['name'])}</span></nav>
<article class="art">{md2html(md)}</article>
</div>
<aside class="gr" id="gr"><h2>More Free Games</h2><div class="grid g2" id="sidefill">{side}</div></aside>
</div>
{newb}"""
    ld = {"@context": "https://schema.org", "@type": "VideoGame", "name": g["name"], "url": f"{SITE}/{g['slug']}",
          "description": meta_of(md), "genre": CATN[g["cat"]], "gamePlatform": "Web browser",
          "applicationCategory": "Game", "operatingSystem": "Any",
          "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "AZ Games", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": f"{CATN[g['cat']]} Games", "item": f"{SITE}/{g['cat']}-games"},
        {"@type": "ListItem", "position": 3, "name": g["name"], "item": f"{SITE}/{g['slug']}"}]}
    head = f'<script type="application/ld+json">{json.dumps(ld)}</script><script type="application/ld+json">{json.dumps(bc)}</script>'
    title = f"{g['name']} - Play Free Online Unblocked | AZ Games"
    if len(title) > 60: title = f"{g['name']} - Play Unblocked | AZ Games"
    return page(title, meta_of(md), f"/{g['slug']}", body, g["cat"], og_img=g["img"] if g["img"].startswith("http") else SITE + g["img"], extra_head=head)

def game_shell(g, art_html, title, desc, head_ld=True):
    side, newb = related(g)
    body = f"""<div class="gp">
<div class="gl">
<div class="stage" id="stage" data-src="{html.escape(g['embed'] or '')}">
<img class="bgimg" src="{g['img']}" alt="">
<div class="cover"><img src="{g['img']}" alt="{html.escape(g['name'])}" width="200" height="125"><p class="gt">{html.escape(g['name'])}</p><button class="play" id="play">Play now</button></div>
</div>
<div class="bar"><span class="bn">{html.escape(g['name'])}</span><a class="chip" href="/{g['cat']}-games">{CATN[g['cat']]} Games</a><button class="fs" id="fs" aria-label="Fullscreen"><svg viewBox="0 0 24 24"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg></button></div>
<nav class="crumb"><a href="/">AZ Games</a> › <a href="/{g['cat']}-games">{CATN[g['cat']]} Games</a> › <span>{html.escape(g['name'])}</span></nav>
<article class="art">{art_html}</article>
</div>
<aside class="gr" id="gr"><h2>More Free Games</h2><div class="grid g2" id="sidefill">{side}</div></aside>
</div>
{newb}"""
    img = g["img"] if g["img"].startswith("http") else SITE + g["img"]
    ld = {"@context": "https://schema.org", "@type": "VideoGame", "name": g["name"], "url": f"{SITE}/{g['slug']}",
          "description": desc, "genre": CATN[g["cat"]], "gamePlatform": "Web browser", "image": img,
          "applicationCategory": "Game", "operatingSystem": "Any",
          "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}
    bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "AZ Games", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": f"{CATN[g['cat']]} Games", "item": f"{SITE}/{g['cat']}-games"},
        {"@type": "ListItem", "position": 3, "name": g["name"], "item": f"{SITE}/{g['slug']}"}]}
    head = f'<script type="application/ld+json">{json.dumps(ld)}</script><script type="application/ld+json">{json.dumps(bc)}</script>'
    return page(title, desc, f"/{g['slug']}", body, g["cat"], og_img=img, extra_head=head)

def old_page(g, o):
    art = f"<h1>{html.escape(o['h1'][0] if o['h1'] else g['name'])}</h1>" + o["art"]
    title = re.sub(r"\s+", " ", o["title"]).strip()
    return game_shell(g, art, title, o["desc"].strip() or title)

def cat_page(k, n):
    gs = [g for g in GAMES if g["cat"] == k]
    p = f"content/cat-{k}.md"
    if os.path.exists(p):
        md = open(p).read(); desc = meta_of(md); art = f'<article class="art">{md2html(md)}</article>'
    else:
        desc = f"Play free {n.lower()} games online on AZ Games. Every {n.lower()} game here runs unblocked in your browser, with no download and no sign-up."
        art = f'<article class="art"><p>[Category description - template E - to be written]</p></article>'
    h1 = f"Free {n} Games Online" if k != "io" else "Free IO Games Online"
    body = (f'<section class="sec"><div class="sh"><h1 class="ph">{h1}</h1></div>'
            f'<div class="grid">{"".join(tile(g) for g in gs)}</div></section>{art}')
    return page(f"{h1} - Play Unblocked | AZ Games", desc, f"/{k}-games", body, k)

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    open(f"{OUT}/index.html", "w").write(home(open("content/home.md").read()))
    for g in GAMES:
        p = f"content/{g['slug']}.md"
        if g["new"] and os.path.exists(p):
            open(f"{OUT}/{g['slug']}.html", "w").write(game_page(g, open(p).read()))
    for k, n, _ in CATS:
        open(f"{OUT}/{k}-games.html", "w").write(cat_page(k, n))
    if os.path.exists("old.json"):
        old = json.load(open("old.json"))
        for g in GAMES:
            if not g["new"] and g["slug"] in old:
                g["embed"] = old[g["slug"]]["iframe"]
                open(f"{OUT}/{g['slug']}.html", "w").write(old_page(g, old[g["slug"]]))
    print("built", sorted(os.listdir(OUT)))
