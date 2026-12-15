#!/usr/bin/env python3
"""Write the header/footer template parts and the hero background CSS of the ILO theme
from the preview site's own header, menu and footer."""
import html, json, os, re, sys
from urllib.parse import urljoin

SITE, THEME, CONTENT = sys.argv[1], sys.argv[2], sys.argv[3]
REMOTE = "https://bigtex79.github.io/learnorg.global/preview/site/"


def site_path(href, page):
    a = urljoin(REMOTE + page, href)
    rel = a[len(REMOTE):]
    path, _, frag = rel.partition("#")
    if path.endswith("index.html"):
        path = path[:-10]
    return "/" + path + ("#" + frag if frag else "")


def j(d):
    return json.dumps(d, ensure_ascii=False, separators=(",", ":"))


def nav_block(page):
    src = open(os.path.join(SITE, page), encoding="utf-8").read()
    nav = src[src.index('<nav class="nav"'): src.index("</nav>", src.index('<nav class="nav"'))]
    out = []
    for top in re.finditer(r'<li class="has-top"><a class="nav-top" href="([^"]+)">([^<]+)</a>.*?<ul class="sub">(.*?)</ul></li>', nav):
        url, label, subs = top.groups()
        kids = "".join(
            f'<!-- wp:navigation-link {j({"label": html.unescape(l), "url": site_path(u, page), "kind": "custom", "isTopLevelLink": False})} /-->'
            for u, l in re.findall(r'<a href="([^"]+)">([^<]+)</a>', subs))
        out.append(f'<!-- wp:navigation-submenu {j({"label": html.unescape(label), "url": site_path(url, page), "kind": "custom"})} -->{kids}<!-- /wp:navigation-submenu -->')
    cta = re.search(r'<a class="btn nav-cta" href="([^"]+)">([^<]+)</a>', nav)
    out.append(f'<!-- wp:navigation-link {j({"label": html.unescape(cta.group(2)), "url": site_path(cta.group(1), page), "kind": "custom", "className": "nav-cta", "isTopLevelLink": True})} /-->')
    attrs = {"ref": None}
    attrs = {"overlayMenu": "mobile", "className": "ilo-nav", "layout": {"type": "flex", "justifyContent": "right", "flexWrap": "nowrap"}}
    return f'<!-- wp:navigation {j(attrs)} -->\n' + "\n".join(out) + "\n<!-- /wp:navigation -->"


def header(page, lang):
    return f'''<!-- wp:html -->
[ilo_topbar lang="{lang}"]
<!-- /wp:html -->

<!-- wp:group {j({"tagName": "header", "className": "site-header", "layout": {"type": "default"}})} -->
<header class="wp-block-group site-header"><!-- wp:group {j({"className": "container", "layout": {"type": "default"}})} -->
<div class="wp-block-group container"><!-- wp:html -->
[ilo_brand lang="{lang}"]
<!-- /wp:html -->

{nav_block(page)}

<!-- wp:html -->
[ilo_lang_switch lang="{lang}"]
<!-- /wp:html --></div>
<!-- /wp:group --></header>
<!-- /wp:group -->
'''


def footer(page):
    src = open(os.path.join(SITE, page), encoding="utf-8").read()
    f = src[src.index('<footer class="site-footer">'): src.index("</footer>") + 9]
    f = re.sub(r'<img class="footer-logo"[^>]*>', "[ilo_footer_logo]", f)
    f = re.sub(r'href="([^"]+)"', lambda m: f'href="{m.group(1) if m.group(1).startswith(("mailto:", "tel:", "http")) else site_path(m.group(1), page)}"', f)
    f = f.replace('<span id="year">2025</span>', "[ilo_year]")
    return f"<!-- wp:html -->\n{f}\n<!-- /wp:html -->\n"


US_WORD = re.compile(r"\b(organi)(s)(ations?|ational(?:ly)?|e[sdr]?|ers|ing)\b", re.I)


def us(t):
    """American spelling (Organizations) in the visible text of the parts; links are never touched."""
    return "".join(p if p.startswith("<") else US_WORD.sub(lambda m: m.group(1) + ("Z" if m.group(2) == "S" else "z") + m.group(3), p)
                   for p in re.split(r"(<[^>]+>)", t))


os.makedirs(os.path.join(THEME, "parts"), exist_ok=True)
open(os.path.join(THEME, "parts/header.html"), "w").write(us(header("index.html", "en")))
open(os.path.join(THEME, "parts/header-no.html"), "w").write(us(header("no/index.html", "no")))
open(os.path.join(THEME, "parts/footer.html"), "w").write(us(footer("index.html")))
open(os.path.join(THEME, "parts/footer-no.html"), "w").write(us(footer("no/index.html")))

bg = json.load(open(os.path.join(CONTENT, "bg-classes.json")))
css = "/* Hero background pictures (the class is set on the section in the page) */\n"
css += "".join(f".{c}{{background-image:url('../img/{img}')}}\n" for img, c in sorted(bg.items()))
open(os.path.join(THEME, "assets/css/backgrounds.css"), "w").write(css)
print("parts and backgrounds written")
