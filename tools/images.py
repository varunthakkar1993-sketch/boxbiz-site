#!/usr/bin/env python3
"""Renders share images from data/reviews.json using the site's own ticket CSS.
  static/og/<slug>.png  1200x630 link preview (WhatsApp, X, Facebook)
  static/og/home.png    1200x630 home preview
  stories/<slug>.png    1080x1920 Instagram/WhatsApp Story
Run after adding a review:  python3 tools/images.py && python3 build.py
Needs: pip install playwright && playwright install chromium; fonts Anton + DM Sans installed locally.
"""
import json, os, sys, asyncio, html
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import build
ROOT = build.ROOT
CSS = open(os.path.join(ROOT, "static", "style.css")).read()
import base64
LOGO = "data:image/png;base64," + base64.b64encode(open(os.path.join(ROOT, "static", "logo-light.png"), "rb").read()).decode()
e = html.escape

def doc(inner, w, h, extra=""):
    return f"""<!doctype html><html><head><meta charset=utf-8><style>{CSS}
html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;background:var(--paper)}}{extra}</style></head><body>{inner}</body></html>"""

OG_CSS = """.og{width:1200px;height:630px;padding:56px 64px;display:flex;flex-direction:column;justify-content:space-between}
.og-top{display:flex;justify-content:space-between;align-items:center}.og-top img{height:64px}
.og-top span{font-weight:700;font-size:26px;color:var(--marquee)}
.og .tk{--stub:12rem}.og .tk-title{font-size:84px}.og .tk-r b{font-size:96px}.og .tk-r span{font-size:22px}
.og .tk-adm{font-size:18px}.og .tk-where{font-size:24px}.og .tk-stamp{font-size:24px;border-width:4px;padding:6px 16px}
.og .tk-l{padding:34px 40px 40px;gap:8px}"""
ST_CSS = """.st{width:1080px;height:1920px;padding:160px 72px 300px;display:flex;flex-direction:column;justify-content:space-between}
.st img{height:110px;align-self:flex-start}.st-mid{flex:1;display:flex;flex-direction:column;justify-content:center}
.st h2{font-family:var(--poster);font-weight:400;font-size:92px;line-height:1.05;margin:0 0 48px}.st h2 em{font-style:normal;color:var(--marquee)}
.st .tk{--stub:15rem}.st .tk-title{font-size:104px}.st .tk-r b{font-size:120px}.st .tk-r span{font-size:26px}
.st .tk-adm{font-size:22px}.st .tk-where{font-size:30px}.st .tk-stamp{font-size:30px;border-width:5px;padding:8px 20px;margin-top:18px}
.st .tk-l{padding:48px 52px 56px;gap:10px}
.st .quick{font-size:44px;line-height:1.4;color:var(--ink-2);margin:48px 0 0;max-width:none}
.st .cta{font-weight:700;font-size:44px;color:var(--ink)}.st .cta b{color:var(--marquee)}"""

async def main():
    from playwright.async_api import async_playwright
    reviews = json.load(open(os.path.join(ROOT, "data", "reviews.json")))
    os.makedirs(os.path.join(ROOT, "static", "og"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "stories"), exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        async def shot(markup, w, h, path):
            pg = await b.new_page(viewport={"width": w, "height": h})
            await pg.set_content(markup); await pg.evaluate("document.fonts.ready")
            await pg.screenshot(path=path); await pg.close()
        for r in reviews:
            t = build.ticket(r, big=True, link=False)
            await shot(doc(f'<div class=og><div class=og-top><img src="{LOGO}"><span>boxbiz.co</span></div>{t}</div>', 1200, 630, OG_CSS),
                       1200, 630, os.path.join(ROOT, "static", "og", r["slug"] + ".png"))
            q = r["quick_take"] if len(r["quick_take"]) < 170 else r["quick_take"][:165].rsplit(" ", 1)[0] + "..."
            await shot(doc(f'<div class=st><img src="{LOGO}"><div class=st-mid><h2>BoxBiz <em>verdict</em></h2>{t}<p class=quick>{e(q)}</p></div><p class=cta>Full review on <b>boxbiz.co</b></p></div>', 1080, 1920, ST_CSS),
                       1080, 1920, os.path.join(ROOT, "stories", r["slug"] + ".png"))
        home = f'<div class=og><div class=og-top><img src="{LOGO}"><span>boxbiz.co</span></div><h1 style="font-family:var(--poster);font-weight:400;font-size:120px;line-height:1.02;margin:0">Your ticket money, <em style="font-style:normal;color:var(--marquee)">sorted.</em></h1><p style="font-size:30px;color:var(--ink-2);margin:0">Straight verdicts on new films and series.</p></div>'
        await shot(doc(home, 1200, 630, OG_CSS), 1200, 630, os.path.join(ROOT, "static", "og", "home.png"))
        await b.close()
    print("Rendered", len(reviews), "reviews")

asyncio.run(main())
