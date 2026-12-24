#!/usr/bin/env python3
"""Builds the BoxBiz static site into ./docs from data/reviews.json.

Add or edit a review in data/reviews.json, then run:  python3 build.py
"""
import json, html, os, shutil, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "docs")
SITE = "https://boxbiz.co"
INSTAGRAM = "https://www.instagram.com/worldofboxbiz/"
X_URL = "https://x.com/worldofboxbiz"
YOUTUBE = "https://www.youtube.com/@WorldOfBoxBiz"

VERDICTS = {
    "must-watch": {"label": "Must watch", "short": "Watch", "cls": "v-watch"},
    "worth-a-watch": {"label": "Worth a watch", "short": "Worth", "cls": "v-watch"},
    "watch-once": {"label": "Watch once", "short": "Once", "cls": "v-once"},
    "skip": {"label": "Skip it", "short": "Skip", "cls": "v-skip"},
}

e = html.escape


def fmt_date(s):
    d = datetime.date.fromisoformat(s)
    return d.strftime("%-d %b %Y")


def page(title, desc, path, body, extra_head="", image="/og/home.png"):
    url = SITE + path
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="BoxBiz">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{SITE}{image}">
<meta name="twitter:site" content="@worldofboxbiz">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Anton&family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,500;0,9..40,700;1,9..40,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/style.css">
<meta name="theme-color" content="#15131c">
<link rel="icon" href="/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
{extra_head}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <a class="mark" href="/"><img src="/logo-light.png" alt="BoxBiz" width="69" height="52"></a>
  <nav aria-label="Main">
    <a href="/">Latest</a>
    <a href="/ratings/">All verdicts</a>
    <a href="/about/">About</a>
  </nav>
</header>
<main id="main">
{body}
</main>
<footer class="site-foot">
  <p class="foot-mark"><img src="/logo-light.png" alt="BoxBiz" width="64" height="48"></p>
  <p>Honest movie and series verdicts, so you know whether to watch it or skip it.</p>
  <p class="follow">
    <a href="{INSTAGRAM}" rel="me">Instagram</a>
    <a href="{YOUTUBE}" rel="me">YouTube</a>
    <a href="{X_URL}" rel="me">X</a>
  </p>
  <p class="small">© {datetime.date.today().year} BoxBiz. Ratings are personal opinions.</p>
</footer>
</body>
</html>
"""


def certificate(r, big=False):
    v = VERDICTS[r["verdict"]]
    score = f'<span class="cert-score">{r["rating"]}<small>/10</small></span>' if r.get("rating") else ""
    return f"""<div class="cert {v['cls']}{' cert-big' if big else ''}" role="img" aria-label="BoxBiz verdict for {e(r['title'])}: {v['label']}{', ' + str(r['rating']) + ' out of 10' if r.get('rating') else ''}">
  <div class="cert-top"><span>BoxBiz verdict</span><span>{e(r['language'])}</span></div>
  <div class="cert-mid">
    <span class="cert-verdict">{v['label']}</span>
    {score}
  </div>
  <div class="cert-bot">{e(r['title'])}</div>
</div>"""


def ticket(r, big=False, link=True):
    v = VERDICTS[r["verdict"]]
    tag = "a" if link else "div"
    href = f' href="/reviews/{r["slug"]}/"' if link else ""
    score = (f'<b>{r["rating"]:g}</b><span>out of 10</span>' if r.get("rating")
             else '<b class="tk-none">No score</b><span>verdict only</span>')
    title = f'<h3 class="tk-title">{e(r["title"])}</h3>' if link else f'<p class="tk-title">{e(r["title"])}</p>'
    return f"""<{tag} class="tk {v['cls']}{' tk-big' if big else ''}" data-verdict="{r['verdict']}"{href} aria-label="{e(r['title'])}: {v['label']}{', ' + format(r['rating'], 'g') + ' out of 10' if r.get('rating') else ''}">
  <div class="tk-l">
    <span class="tk-adm">Admit one · {e(r['language'])}</span>
    {title}
    <span class="tk-where">{e(r['where'])}</span>
    <span class="tk-stamp">{v['label']}</span>
  </div>
  <div class="tk-r">{score}</div>
</{tag}>"""


def tickets(reviews, with_filter=False):
    filt = ""
    if with_filter:
        filt = """<div class="filters" role="group" aria-label="Filter by verdict">
  <button type="button" data-f="all" aria-pressed="true">All</button>
  <button type="button" data-f="must-watch" aria-pressed="false">Must watch</button>
  <button type="button" data-f="watch-once" aria-pressed="false">Watch once</button>
  <button type="button" data-f="skip" aria-pressed="false">Skip it</button>
</div>
<p class="empty" hidden>No verdicts like that yet.</p>"""
    return filt + '<div class="tickets">' + "\n".join(ticket(r) for r in reviews) + "</div>"


def ledger(reviews, with_filter=False):
    rows = []
    for r in reviews:
        v = VERDICTS[r["verdict"]]
        score = f"{r['rating']}/10" if r.get("rating") else "–"
        rows.append(f"""<li class="row" data-verdict="{r['verdict']}">
  <a href="/reviews/{r['slug']}/">
    <span class="r-date"><time datetime="{r['reviewed']}">{fmt_date(r['reviewed'])}</time></span>
    <span class="r-title">{e(r['title'])}</span>
    <span class="r-meta">{e(r['language'])}, {e(r['where'][0].lower()+r['where'][1:] if r['where'].split()[0] in ('In','Streaming') else r['where'])}</span>
    <span class="r-verdict"><span class="pill {v['cls']}">{v['label']}</span></span>
    <span class="r-score">{score}</span>
  </a>
</li>""")
    filt = ""
    if with_filter:
        filt = """<div class="filters" role="group" aria-label="Filter by verdict">
  <button type="button" data-f="all" aria-pressed="true">All</button>
  <button type="button" data-f="must-watch" aria-pressed="false">Must watch</button>
  <button type="button" data-f="watch-once" aria-pressed="false">Watch once</button>
  <button type="button" data-f="skip" aria-pressed="false">Skip it</button>
</div>
<p class="empty" hidden>No verdicts like that yet.</p>"""
    return filt + '<ol class="ledger">' + "\n".join(rows) + "</ol>"


FILTER_JS = """<script>
document.querySelectorAll('.filters button').forEach(function(b){
  b.addEventListener('click', function(){
    var f=b.dataset.f, shown=0;
    document.querySelectorAll('.filters button').forEach(function(x){x.setAttribute('aria-pressed', x===b?'true':'false');});
    document.querySelectorAll('.tickets .tk').forEach(function(r){
      var ok = f==='all' || r.dataset.verdict===f; r.hidden=!ok; if(ok) shown++;
    });
    document.querySelector('.empty').hidden = shown>0;
  });
});
</script>"""


def review_page(r, all_reviews=None):
    v = VERDICTS[r["verdict"]]
    works = "".join(f"<li>{e(x)}</li>" for x in r["works"])
    doesnt = "".join(f"<li>{e(x)}</li>" for x in r["doesnt"])
    cols = f'<section class="col"><h2>What works</h2><ul>{works}</ul></section>' if works else ""
    if doesnt:
        cols += f'<section class="col"><h2>What doesn\'t</h2><ul>{doesnt}</ul></section>'
    who = f'<section class="who"><h2>Who it\'s for</h2><p>{e(r["who_for"])}</p></section>' if r.get("who_for") else ""
    cols_html = f'<div class="cols">{cols}</div>' if cols else ""
    bottom = f'<section class="bottom"><h2>Bottom line</h2><p>{e(r["bottom_line"])}</p></section>' if r.get("bottom_line") else ""
    cast = f'<p class="facts-line"><span>Cast</span> {e(", ".join(r["cast"]))}</p>' if r["cast"] else ""
    rating_txt = f" · {r['rating']}/10" if r.get("rating") else ""
    desc = f"{r['title']} review: {v['label']}{rating_txt}. {r['quick_take']}"
    if len(desc) > 155:
        desc = desc[:152].rsplit(" ", 1)[0].rstrip(",.;") + "…"
    schema = {
        "@context": "https://schema.org",
        "@type": "Review",
        "name": f"{r['title']} review",
        "author": {"@type": "Organization", "name": "BoxBiz", "url": SITE},
        "datePublished": r["reviewed"],
        "dateModified": r.get("updated", r["reviewed"]),
        "reviewBody": (r["quick_take"] + " " + r.get("transcript", "") + " " + r.get("bottom_line", "")).strip(),
        "itemReviewed": {"@type": r.get("type", "Movie"), "name": r["title"], "inLanguage": r["language"]},
    }
    if r.get("rating"):
        schema["reviewRating"] = {"@type": "Rating", "ratingValue": r["rating"], "bestRating": 10, "worstRating": 1}
    head = f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>'
    ig_url = r.get("instagram_url") or INSTAGRAM
    yt_url = r.get("youtube_url") or (YOUTUBE + "/shorts")
    transcript_html = ""
    if r.get("transcript"):
        paras = "".join(f"<p>{e(p)}</p>" for p in r["transcript"].split("\n\n") if p.strip())
        transcript_html = f'<section class="transcript"><h2>The 60-second verdict, in full</h2>{paras}</section>'
    related_html = ""
    if all_reviews:
        rel = [x for x in all_reviews if x["slug"] != r["slug"]][:3]
        if rel:
            items = "".join(f'<li><a href="/reviews/{x["slug"]}/">{e(x["title"])} review</a>: {VERDICTS[x["verdict"]]["label"].lower()}{" · " + format(x["rating"], "g") + "/10" if x.get("rating") else ""}</li>' for x in rel)
            related_html = f'<section class="related"><h2>More verdicts</h2><ul>{items}</ul></section>'
    body = f"""<article class="review">
  <div class="review-head">
    <div class="review-title">
      <p class="crumb"><a href="/ratings/">All verdicts</a></p>
      <h1>{e(r['title'])} review: {v['label'].lower()}{rating_txt}</h1>
      <p class="facts-line"><span>Language</span> {e(r['language'])}</p>
      <p class="facts-line"><span>Where</span> {e(r['where'])} (at the time of review)</p>
      {cast}
      <p class="facts-line"><span>Reviewed</span> <time datetime="{r['reviewed']}">{fmt_date(r['reviewed'])}</time></p>
    </div>
    {ticket(r, big=True, link=False)}
  </div>
  <p class="quick">{e(r['quick_take'])}</p>
  {who}
  {cols_html}
  {bottom}
  {transcript_html}
  <p class="watch-short">Watch the 60-second video review on <a href="{ig_url}">Instagram</a> or <a href="{yt_url}">YouTube Shorts</a>.</p>
  {related_html}
</article>"""
    return page(f"{r['title']} review: {v['label']}{rating_txt} | BoxBiz", desc, f"/reviews/{r['slug']}/", body, head,
                f"/og/{r['slug']}.png" if os.path.exists(os.path.join(ROOT, "static", "og", r["slug"] + ".png")) else "/og/home.png")


def main():
    reviews = json.load(open(os.path.join(ROOT, "data", "reviews.json")))
    reviews.sort(key=lambda r: r["reviewed"], reverse=True)
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, "static"), OUT, dirs_exist_ok=True)

    latest = reviews[0]
    lv = VERDICTS[latest["verdict"]]
    home = f"""<section class="hero">
  <div class="hero-text">
    <h1>Your ticket money, <em>sorted.</em></h1>
    <p class="lede">Straight verdicts on new films and series. No spoilers, no fence-sitting.</p>
  </div>
  <div class="hero-latest">
    <span class="hero-label">Latest verdict, {fmt_date(latest['reviewed'])}</span>
    {ticket(latest, big=True)}
    <p class="hero-quote">{e(latest['quick_take'])}</p>
  </div>
</section>
<section class="recent">
  <div class="sec-head"><h2>Recent verdicts</h2><a href="/ratings/">See all verdicts</a></div>
  {tickets(reviews[1:9])}
</section>
<section class="how">
  <h2>How the verdicts work</h2>
  <dl class="scale">
    <div><dt><span class="pill v-watch">Must watch</span></dt><dd>Clear it from your calendar. Worth the ticket or the subscription.</dd></div>
    <div><dt><span class="pill v-once">Watch once</span></dt><dd>Good enough for one watch, with real flaws you should know about.</dd></div>
    <div><dt><span class="pill v-skip">Skip it</span></dt><dd>Save your time and money for something else.</dd></div>
  </dl>
</section>"""
    open(os.path.join(OUT, "index.html"), "w").write(page(
        "BoxBiz: honest movie verdicts, watch it or skip it",
        "Honest movie and series reviews from Mumbai. Every review ends with one clear verdict: must watch, watch once or skip it.",
        "/", home))

    os.makedirs(os.path.join(OUT, "ratings"))
    counts = {k: sum(1 for r in reviews if r["verdict"] == k) for k in VERDICTS}
    ratings = f"""<section class="page-head">
  <h1>All verdicts</h1>
  <p class="lede">Every film and series reviewed on BoxBiz, newest first. {len(reviews)} verdicts so far: {counts['must-watch']} must watch, {counts['watch-once']} watch once, {counts['skip']} skip it.</p>
</section>
<section class="recent">{tickets(reviews, with_filter=True)}</section>
{FILTER_JS}"""
    open(os.path.join(OUT, "ratings", "index.html"), "w").write(page(
        "All verdicts | BoxBiz", "Every BoxBiz movie and series verdict in one place.", "/ratings/", ratings))

    os.makedirs(os.path.join(OUT, "about"))
    about = f"""<section class="page-head about">
  <h1>About BoxBiz</h1>
  <p class="lede">BoxBiz is a movie and series review channel based in Mumbai.</p>
  <p>It started years ago as film reviews on Facebook that people relied on before picking a film. BoxBiz keeps the same promise: watch the film, then give you one honest verdict, with no fence-sitting.</p>
  <p>Every genre and every language is fair game, from Hollywood tentpoles and Hindi releases to Malayalam thrillers and OTT series. The verdict always comes first: must watch, watch once or skip it.</p>
  <p>New reviews go up on <a href="{INSTAGRAM}">Instagram</a>, <a href="{YOUTUBE}">YouTube</a> and <a href="{X_URL}">X</a>, often on release day.</p>
</section>"""
    open(os.path.join(OUT, "about", "index.html"), "w").write(page(
        "About | BoxBiz", "About BoxBiz, honest movie verdicts from Mumbai.", "/about/", about))

    for r in reviews:
        d = os.path.join(OUT, "reviews", r["slug"])
        os.makedirs(d)
        open(os.path.join(d, "index.html"), "w").write(review_page(r, reviews))

    today = datetime.date.today().isoformat()
    entries = [("/", latest.get("updated", latest["reviewed"])), ("/ratings/", latest.get("updated", latest["reviewed"])), ("/about/", today)]
    entries += [(f"/reviews/{r['slug']}/", r.get("updated", r["reviewed"])) for r in reviews]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in entries) + "</urlset>\n"
    open(os.path.join(OUT, "sitemap.xml"), "w").write(sm)
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    open(os.path.join(OUT, "CNAME"), "w").write("boxbiz.co\n")
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    print(f"Built {len(reviews)} reviews into {OUT}")


if __name__ == "__main__":
    main()
