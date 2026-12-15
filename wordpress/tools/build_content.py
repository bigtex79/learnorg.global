#!/usr/bin/env python3
"""Turn the learnorg.global preview site into a WordPress import file (WXR).

Each page's <main> becomes block markup: sections and containers become Group
blocks, headings/paragraphs/lists/images become their own blocks, and anything
more complex (cards, icons, embeds) is kept as a Custom HTML block so it looks
exactly like the preview.
"""
import html, json, os, re, sys
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse
from xml.sax.saxutils import escape

SITE = sys.argv[1]          # local copy of preview/site
OUT = sys.argv[2]           # output folder
REMOTE = "https://bigtex79.github.io/learnorg.global/preview/site/"
BG_CLASSES = {}             # image file -> css class

VOID = {"img", "br", "hr", "input", "meta", "link", "source", "wbr", "path", "circle", "rect", "line", "polyline", "polygon"}
INLINE = {"a", "b", "strong", "em", "i", "span", "br", "small", "code", "sup", "sub", "mark", "abbr", "time", "u", "s"}
CONTAINERS = {"section", "div", "article", "aside", "header", "footer"}


SVG_TAGS = {"lineargradient": "linearGradient", "radialgradient": "radialGradient", "clippath": "clipPath", "textpath": "textPath"}


class Node:
    def __init__(self, tag, attrs, parent=None):
        self.tag, self.attrs, self.parent, self.children = tag, dict(attrs), parent, []


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.root = Node("root", [])
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)

    def handle_entityref(self, name):
        self.cur.children.append(f"&{name};")

    def handle_charref(self, name):
        self.cur.children.append(f"&#{name};")

    def handle_comment(self, data):
        pass


SVG_CASE = {"viewbox": "viewBox", "preserveaspectratio": "preserveAspectRatio", "gradientunits": "gradientUnits", "gradienttransform": "gradientTransform"}


def attrs_html(attrs):
    out = ""
    for k, v in attrs.items():
        k = SVG_CASE.get(k, k)
        out += f" {k}" if v is None else f' {k}="{html.escape(v, quote=True)}"'
    return out


def ser(n):
    if isinstance(n, str):
        return n
    inner = "".join(ser(c) for c in n.children)
    tag = SVG_TAGS.get(n.tag, n.tag)
    if n.tag in VOID:
        return f"<{n.tag}{attrs_html(n.attrs)}>" if n.tag in ("img", "br", "hr", "source", "wbr", "input") else f"<{n.tag}{attrs_html(n.attrs)}/>"
    return f"<{tag}{attrs_html(n.attrs)}>{inner}</{tag}>"


def inner(n):
    return "".join(ser(c) for c in n.children)


def elements(n):
    return [c for c in n.children if not isinstance(c, str)]


def has_text(n):
    return any(isinstance(c, str) and c.strip() for c in n.children)


def inline_only(n):
    for c in n.children:
        if isinstance(c, str):
            continue
        if c.tag not in INLINE or not inline_only(c):
            return False
    return True


# ---------- URL rewriting ----------
def fix_urls(node, page_url):
    if isinstance(node, str):
        return
    for attr in ("href", "src"):
        v = node.attrs.get(attr)
        if not v or v.startswith(("mailto:", "tel:", "#", "javascript:", "data:")):
            continue
        absu = urljoin(page_url, v)
        ROOT = "https://bigtex79.github.io/learnorg.global/"
        if absu.startswith(REMOTE):
            rel = absu[len(REMOTE):]
        elif absu.startswith(ROOT):
            rel = absu[len(ROOT):]
        else:
            continue
        path, _, frag = rel.partition("#")
        path = path.split("?")[0]
        if path.startswith("assets/"):
            node.attrs[attr] = REMOTE + path
            ASSETS.add(path)  # files are identical in both copies; one URL is used
        else:
            if path.endswith("index.html"):
                path = path[: -len("index.html")]
            node.attrs[attr] = "/" + path + (("#" + frag) if frag else "")
    style = node.attrs.get("style")
    if style and re.fullmatch(r"\s*scroll-margin-top:\s*\d+px;?\s*", style):
        del node.attrs["style"]  # handled by [id]{scroll-margin-top} in wp.css
        style = None
    if style:
        m = re.search(r"background-image:url\('([^']+)'\)", style)
        if m:
            img = urljoin(page_url, m.group(1))[len(REMOTE):].split("?")[0]
            name = os.path.basename(img)
            cls = "bg-" + os.path.splitext(name)[0]
            BG_CLASSES[name] = cls
            node.attrs["class"] = (node.attrs.get("class", "") + " " + cls).strip()
            style = re.sub(r"background-image:url\('[^']+'\);?", "", style).strip()
            if style:
                node.attrs["style"] = style
            else:
                del node.attrs["style"]
    for c in node.children:
        fix_urls(c, page_url)


# ---------- block conversion ----------
def comment(name, attrs, body):
    a = (" " + json.dumps(attrs, ensure_ascii=False, separators=(",", ":"))) if attrs else ""
    return f"<!-- wp:{name}{a} -->\n{body}\n<!-- /wp:{name} -->"


def html_block(n):
    return comment("html", None, ser(n))


def classes(n):
    return n.attrs.get("class", "").split()


def to_blocks(n):
    if isinstance(n, str):
        return ""
    tag, cls = n.tag, n.attrs.get("class")
    other_attrs = {k for k in n.attrs if k not in ("class", "id")}

    if re.fullmatch(r"h[1-6]", tag) and not other_attrs and inline_only(n):
        level = int(tag[1])
        a = {}
        if level != 2:
            a["level"] = level
        if n.attrs.get("id"):
            a["anchor"] = n.attrs["id"]
        if cls:
            a["className"] = cls
        idattr = f' id="{n.attrs["id"]}"' if n.attrs.get("id") else ""
        return comment("heading", a, f'<{tag}{idattr} class="wp-block-heading{(" " + cls) if cls else ""}">{inner(n)}</{tag}>')

    if tag == "p" and not other_attrs and inline_only(n):
        a = {}
        if n.attrs.get("id"):
            a["anchor"] = n.attrs["id"]
        if cls:
            a["className"] = cls
        idattr = f' id="{n.attrs["id"]}"' if n.attrs.get("id") else ""
        clsattr = f' class="{cls}"' if cls else ""
        return comment("paragraph", a, f"<p{idattr}{clsattr}>{inner(n)}</p>")

    # <span class="eyebrow"> on its own -> paragraph with the same class
    if tag == "span" and "eyebrow" in classes(n) and not other_attrs and not n.attrs.get("id") and inline_only(n):
        return comment("paragraph", {"className": cls}, f'<p class="{cls}">{inner(n)}</p>')

    if tag == "img" and not cls and set(n.attrs) <= {"src", "alt", "loading", "width", "height"}:
        alt = n.attrs.get("alt", "")
        return comment("image", None, f'<figure class="wp-block-image"><img src="{n.attrs["src"]}" alt="{html.escape(alt, quote=True)}"/></figure>')

    if tag in CONTAINERS and not other_attrs and not has_text(n) and elements(n):
        a = {}
        if tag != "div":
            a["tagName"] = tag
        if n.attrs.get("id"):
            a["anchor"] = n.attrs["id"]
        if cls:
            a["className"] = cls
        a["layout"] = {"type": "default"}
        idattr = f' id="{n.attrs["id"]}"' if n.attrs.get("id") else ""
        body = "".join(to_blocks(c) for c in elements(n))
        return comment("group", a, f'<{tag}{idattr} class="wp-block-group{(" " + cls) if cls else ""}">{body}</{tag}>')

    return html_block(n)


US_WORD = re.compile(r"\b(organi)(s)(ations?|ational(?:ly)?|e[sdr]?|ers|ing)\b", re.I)


def us_text(t):
    """organisation -> organization (and organise, organised...), keeping capitals."""
    return US_WORD.sub(lambda m: m.group(1) + ("Z" if m.group(2) == "S" else "z") + m.group(3), t)


def us_html(h):
    """American spelling in visible text and alt/title/aria-label only; links, block comments untouched."""
    out = []
    for part in re.split(r"(<!--.*?-->|<[^>]+>)", h, flags=re.S):
        if part.startswith("<!--"):
            out.append(part)
        elif part.startswith("<"):
            out.append(re.sub(r'\b(alt|title|aria-label)="([^"]*)"', lambda m: f'{m.group(1)}="{us_text(m.group(2))}"', part))
        else:
            out.append(us_text(part))
    return "".join(out)


def convert_page(rel):
    src = open(os.path.join(SITE, rel), encoding="utf-8").read()
    lang = re.search(r'<html lang="([a-z]+)"', src).group(1)
    title = html.unescape(re.search(r"<title>([^<]*)</title>", src).group(1)).split(" | ")[0].strip()
    desc = re.search(r'<meta name="description" content="([^"]*)"', src)
    main = src[src.index("<main>") + 6: src.index("</main>")]
    tb = TreeBuilder()
    tb.feed(main)
    page_url = REMOTE + rel
    for c in tb.root.children:
        fix_urls(c, page_url)
    blocks = "\n\n".join(b for b in (to_blocks(c) for c in elements(tb.root)) if b)
    return dict(lang=lang, title=us_text(title), content=us_html(blocks),
                desc=us_text(html.unescape(desc.group(1))) if desc else "")


# ---------- pages ----------
ASSETS = set()
pages = []
for dirpath, _, files in os.walk(SITE):
    if "/assets" in dirpath or "index.html" not in files:
        continue
    rel = os.path.relpath(os.path.join(dirpath, "index.html"), SITE)
    txt = open(os.path.join(SITE, rel), encoding="utf-8").read()
    if 'http-equiv="refresh"' in txt:
        continue
    pages.append(rel)
pages.sort(key=lambda r: (r.count("/"), r))

paths = {}  # "a/b" -> page dict
for rel in pages:
    path = os.path.dirname(rel)  # "" for home
    paths[path] = convert_page(rel)

# Parent placeholder pages missing from the preview
if "book-resources" not in paths:
    paths["book-resources"] = dict(lang="en", title="Book resources", content="", desc="")

TITLES_FIX = {"": "Home", "no": "Hjem"}
ids, next_id = {}, 1000
for p in sorted(paths, key=lambda x: (x.count("/") if x else -1, x)):
    ids[p] = next_id
    next_id += 1

# ---------- attachments ----------
att = []
for a in sorted(ASSETS):
    att.append((next_id, a))
    next_id += 1


def cdata(s):
    return "<![CDATA[" + s.replace("]]>", "]]]]><![CDATA[>") + "]]>"


def item_page(p, d):
    slug = p.split("/")[-1] if p else "home"
    parent = ids.get("/".join(p.split("/")[:-1]), 0) if "/" in p else 0
    tpl = "page-no" if d["lang"] == "nb" else ""
    title = TITLES_FIX.get(p, d["title"])
    meta = ""
    if tpl:
        meta += f"<wp:postmeta><wp:meta_key>_wp_page_template</wp:meta_key><wp:meta_value>{cdata(tpl)}</wp:meta_value></wp:postmeta>"
    if d["desc"]:
        meta += f"<wp:postmeta><wp:meta_key>_ilo_description</wp:meta_key><wp:meta_value>{cdata(d['desc'])}</wp:meta_value></wp:postmeta>"
    return f"""<item>
<title>{escape(title)}</title>
<dc:creator>{cdata('ilo')}</dc:creator>
<content:encoded>{cdata(d['content'])}</content:encoded>
<excerpt:encoded>{cdata('')}</excerpt:encoded>
<guid isPermaLink="false">https://learnorg.global/?page_id={ids[p]}</guid>
<wp:post_id>{ids[p]}</wp:post_id>
<wp:post_date>2026-12-13 12:00:00</wp:post_date>
<wp:post_date_gmt>2026-12-13 11:00:00</wp:post_date_gmt>
<wp:comment_status>closed</wp:comment_status>
<wp:ping_status>closed</wp:ping_status>
<wp:post_name>{escape(slug)}</wp:post_name>
<wp:status>publish</wp:status>
<wp:post_parent>{parent}</wp:post_parent>
<wp:menu_order>0</wp:menu_order>
<wp:post_type>page</wp:post_type>
<wp:post_password></wp:post_password>
<wp:is_sticky>0</wp:is_sticky>
{meta}
</item>"""


def item_att(i, a):
    url = REMOTE + a
    name = os.path.basename(a)
    t = os.path.splitext(name)[0].replace("-", " ").replace("_", " ")
    return f"""<item>
<title>{escape(t)}</title>
<dc:creator>{cdata('ilo')}</dc:creator>
<content:encoded>{cdata('')}</content:encoded>
<excerpt:encoded>{cdata('')}</excerpt:encoded>
<guid isPermaLink="false">{escape(url)}</guid>
<wp:post_id>{i}</wp:post_id>
<wp:post_date>2026-12-13 12:00:00</wp:post_date>
<wp:post_date_gmt>2026-12-13 11:00:00</wp:post_date_gmt>
<wp:comment_status>closed</wp:comment_status>
<wp:ping_status>closed</wp:ping_status>
<wp:post_name>{escape(os.path.splitext(name)[0])}</wp:post_name>
<wp:status>inherit</wp:status>
<wp:post_parent>0</wp:post_parent>
<wp:menu_order>0</wp:menu_order>
<wp:post_type>attachment</wp:post_type>
<wp:post_password></wp:post_password>
<wp:is_sticky>0</wp:is_sticky>
<wp:attachment_url>{escape(url)}</wp:attachment_url>
</item>"""


def wxr(items):
    return f"""<?xml version="1.0" encoding="UTF-8" ?>
<rss version="2.0" xmlns:excerpt="http://wordpress.org/export/1.2/excerpt/" xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:wfw="http://wellformedweb.org/CommentAPI/" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:wp="http://wordpress.org/export/1.2/">
<channel>
<title>Institute for Learning Organizations</title>
<link>https://learnorg.global</link>
<description>Better learning shapes the future</description>
<language>en-GB</language>
<wp:wxr_version>1.2</wp:wxr_version>
<wp:base_site_url>https://learnorg.global</wp:base_site_url>
<wp:base_blog_url>https://learnorg.global</wp:base_blog_url>
<wp:author><wp:author_id>1</wp:author_id><wp:author_login>{cdata('ilo')}</wp:author_login><wp:author_email>{cdata('')}</wp:author_email><wp:author_display_name>{cdata('ILO')}</wp:author_display_name><wp:author_first_name>{cdata('')}</wp:author_first_name><wp:author_last_name>{cdata('')}</wp:author_last_name></wp:author>
{chr(10).join(items)}
</channel>
</rss>
"""


os.makedirs(OUT, exist_ok=True)
images = [x for x in att if x[1].startswith("assets/img/")]
downloads = [x for x in att if not x[1].startswith("assets/img/")]
# File 1: pictures first (so they are in the library), then the pages
open(os.path.join(OUT, "ilo-1-pages-and-pictures.xml"), "w", encoding="utf-8").write(
    wxr([item_att(*x) for x in images] + [item_page(p, paths[p]) for p in sorted(ids, key=ids.get)]))
# File 2: the downloads (PDFs, Word, PowerPoint, Excel)
open(os.path.join(OUT, "ilo-2-downloads.xml"), "w", encoding="utf-8").write(wxr([item_att(*x) for x in downloads]))
json.dump(BG_CLASSES, open(os.path.join(OUT, "bg-classes.json"), "w"), indent=1)
# Every page as data, for content updates the theme applies to an existing site (tools/make_content_update.py)
json.dump({p: dict(paths[p], title=TITLES_FIX.get(p, paths[p]["title"])) for p in paths},
          open(os.path.join(OUT, "pages.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)

missing = [a for _, a in att if not os.path.exists(os.path.join(SITE, a))]
print("missing files:", missing)
total = sum(os.path.getsize(os.path.join(SITE, a)) for _, a in downloads if os.path.exists(os.path.join(SITE, a)))
print(f"pages {len(ids)} | images {len(images)} | downloads {len(downloads)} ({total/1e6:.0f} MB)")
print("bg classes", BG_CLASSES)
for p in sorted(ids, key=ids.get):
    c = paths[p]["content"]
    print(f"{p or '(home)':55} {paths[p]['lang']} html:{c.count('<!-- wp:html')} group:{c.count('<!-- wp:group')} p:{c.count('<!-- wp:paragraph')} h:{c.count('<!-- wp:heading')}")
