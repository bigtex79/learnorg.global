#!/usr/bin/env python3
"""Client changes from 'Webpages.docx' (December 2026), applied to the preview site in both languages:

- new main menu (Services, Research, Courses & Events, Books & Resources, About us, Get in touch) on every page
- 12 new pages in English and Norwegian (research projects, Obeya Coach, CHEF seminar, LC Mirror, people)
- home page headline, About page (foundation + people) and Trippel L page updated

Run once from the repo root:  python3 wordpress/tools/client_update_2026_12.py preview/site
It is safe to run again: new pages are rewritten, existing pages are only changed where still needed.
"""
import os, posixpath, re, sys

SITE = sys.argv[1]
BASE = "https://bigtex79.github.io/learnorg.global/"

# ---------------------------------------------------------------- menu
MENU = {
    "en": [
        ("Services", "services/", "services", [
            ("Sensei Mentorship", "sensei-mentorship/"),
            ("Systems Thinking Training", "training/"),
            ("Obeya Training", "obeya/"),
            ("Learning Culture Assessment", "learning-culture/")]),
        ("Research", "research/", "research", [
            ("Scope 3 Obeya", "research/scope-3-obeya/"),
            ("ALIOS", "research/alios/"),
            ("Brown Belt Cabrera Cohort", "research/brown-belt/"),
            ("Research Summit Piemonte", "research/research-summit-piemonte/")]),
        ("Courses & Events", "events/", "events", [
            ("Trippel L: Systems Thinking & Leadership", "events/trippel-l/"),
            ("Obeya Coach", "events/obeya-coach/"),
            ("Systems Thinking CHEF Seminar", "events/systems-thinking-chef/")]),
        ("Books & Resources", "resources/", "resources", [
            ("Books and Digital Resources", "resources/"),
            ("LC Mirror Assessment", "resources/lc-mirror/"),
            ("Books", "resources/#books"),
            ("Systems Thinking with Obeya", "book-resources/systems-thinking-with-obeya/")]),
        ("About us", "about/", "about", [
            ("About the Institute for Learning Organizations", "about/"),
            ("Bjarne Berg Wig", "about/bjarne-berg-wig/"),
            ("Samer S. Hamadeh", "about/samer-hamadeh/"),
            ("Halvor Evensen", "about/halvor-evensen/"),
            ("Gabriela Wig-Hernandez", "about/gabriela-wig-hernandez/")]),
    ],
    "no": [
        ("Tjenester", "no/services/", "services", [
            ("Sensei-mentorskap", "no/sensei-mentorship/"),
            ("Opplæring i systemtenkning", "no/training/"),
            ("Obeya-opplæring", "no/obeya/"),
            ("Kartlegging av læringskultur", "no/learning-culture/")]),
        ("Forskning", "no/research/", "research", [
            ("Scope 3 Obeya", "no/research/scope-3-obeya/"),
            ("ALIOS", "no/research/alios/"),
            ("Brown Belt Cabrera-kohort", "no/research/brown-belt/"),
            ("Forskningstoppmøte i Piemonte", "no/research/research-summit-piemonte/")]),
        ("Kurs og arrangementer", "no/events/", "events", [
            ("Trippel L: Systemtenkning og lederskap", "no/events/trippel-l/"),
            ("Obeya Coach", "no/events/obeya-coach/"),
            ("Systems Thinking CHEF-seminar", "no/events/systems-thinking-chef/")]),
        ("Bøker og ressurser", "no/resources/", "resources", [
            ("Bøker og digitale ressurser", "no/resources/"),
            ("LC Mirror-kartlegging", "no/resources/lc-mirror/"),
            ("Bøker", "no/resources/#books"),
            ("Systemtenkning med Obeya", "book-resources/systemtenkning-med-obeya/")]),
        ("Om oss", "no/about/", "about", [
            ("Om Institute for Learning Organizations", "no/about/"),
            ("Bjarne Berg Wig", "no/about/bjarne-berg-wig/"),
            ("Samer S. Hamadeh", "no/about/samer-hamadeh/"),
            ("Halvor Evensen", "no/about/halvor-evensen/"),
            ("Gabriela Wig-Hernandez", "no/about/gabriela-wig-hernandez/")]),
    ],
}
CTA = {"en": ("Get in touch", "contact/"), "no": ("Ta kontakt", "no/contact/")}
SHOW = {"en": "Show {} menu", "no": "Vis {}-menyen"}
SECTION_OF = [("services", "services"), ("sensei-mentorship", "services"), ("training", "services"),
              ("learning-culture", "services"), ("obeya", "services"), ("research", "research"),
              ("events", "events"), ("resources", "resources"), ("book-resources", "resources"), ("about", "about")]


def esc(t):
    return t.replace("&", "&amp;")


def link(target, page_dir):
    """Relative link from the page's folder to a site path like 'about/' or 'resources/#books'."""
    path, _, frag = target.partition("#")
    rel = posixpath.relpath((path.rstrip("/") or ".") + "/index.html", page_dir or ".")
    return rel + ("#" + frag if frag else "")


def nav_html(lang, page_dir):
    p = page_dir[3:] if page_dir.startswith("no/") or page_dir == "no" else page_dir
    active = next((sec for pre, sec in SECTION_OF if p == pre or p.startswith(pre + "/")), None)
    items = []
    for label, url, key, subs in MENU[lang]:
        cls = "nav-top active" if key == active else "nav-top"
        sub = "".join(f'<li><a href="{link(u, page_dir)}">{esc(l)}</a></li>' for l, u in subs)
        items.append(f'<li class="has-top"><a class="{cls}" href="{link(url, page_dir)}">{esc(label)}</a>'
                     f'<button class="sub-toggle caret-btn" aria-expanded="false" aria-label="{esc(SHOW[lang].format(label))}">'
                     f'<span class="caret">▾</span></button><ul class="sub">{sub}</ul></li>')
    cta_label, cta_url = CTA[lang]
    return (f'<nav class="nav" aria-label="Main">\n    <ul>{"".join(items)}</ul>\n'
            f'    <a class="btn nav-cta" href="{link(cta_url, page_dir)}">{cta_label}</a>\n  </nav>')


def set_nav(src, lang, page_dir):
    i = src.index('<nav class="nav"')
    j = src.index("</nav>", i) + 6
    return src[:i] + nav_html(lang, page_dir) + src[j:]


def relocate(text, from_dir, to_dir):
    def fix(v):
        if re.match(r"(https?:|mailto:|tel:|#|data:|/)", v):
            return v
        m = re.match(r"([^?#]*)(.*)", v)
        absolute = posixpath.normpath(posixpath.join(from_dir or ".", m.group(1)))
        return posixpath.relpath(absolute, to_dir or ".") + m.group(2)
    text = re.sub(r'\b(href|src)="([^"]+)"', lambda m: f'{m.group(1)}="{fix(m.group(2))}"', text)
    return re.sub(r"url\('([^']+)'\)", lambda m: f"url('{fix(m.group(1))}')", text)


def read(p):
    return open(os.path.join(SITE, p, "index.html") if p else os.path.join(SITE, "index.html"), encoding="utf-8").read()


def write(p, s):
    d = os.path.join(SITE, p)
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(s)


# ---------------------------------------------------------------- page builder
TEMPLATE = {"en": "events/trippel-l", "no": "no/events/trippel-l"}
T = {
    "en": dict(book="Book a free consultation", contact="contact/", soon="We are preparing this page. Get in touch to hear more in the meantime.",
               more="Read more"),
    "no": dict(book="Bestill en gratis samtale", contact="no/contact/", soon="Vi jobber med denne siden. Ta kontakt i mellomtiden for å høre mer.",
               more="Les mer"),
}


def hero(lang, eyebrow, eyebrow_url, h1, sub, img):
    t = T[lang]
    eb = (f'<a class="eyebrow hero-eb" href="{{R}}{eyebrow_url}index.html">{esc(eyebrow)}</a>' if eyebrow_url
          else f'<span class="eyebrow hero-eb">{esc(eyebrow)}</span>')
    return (f'<section class="page-hero" style="background-image:url(\'{{R}}assets/img/{img}\')"><div class="container">\n'
            f'  {eb}\n  <h1>{esc(h1)}</h1>\n  <p>{esc(sub)}</p>\n'
            f'  <div class="btn-row"><a class="btn light" href="{{R}}{t["contact"]}index.html">{t["book"]}</a></div>\n'
            f'</div></section>\n')


def prose(body):
    return f'<section class="section"><div class="container"><div class="prose">\n{body}\n</div></div></section>\n'


def make_page(lang, path, title, desc, main):
    """Clone the Trippel L page of the same language, give it a new head, menu and main."""
    tpl = TEMPLATE[lang]
    src = read(tpl)
    en_tpl, en_path = TEMPLATE["en"], (path[3:] if lang == "no" else path)
    cta = src[src.index('<section class="cta-full">'): src.index("</main>")]
    head, tail = src[: src.index("<main>")], src[src.index("</main>"):]
    head = head.replace(en_tpl + "/", en_path + "/").replace('"' + en_tpl + "/", '"' + en_path + "/")
    head = head.replace(f"learnorg.global/{en_tpl}", f"learnorg.global/{en_path}").replace(f"learnorg.global/no/{en_tpl}", f"learnorg.global/no/{en_path}")
    head = re.sub(r"<title>[^<]*</title>", f"<title>{esc(title)} | Institute for Learning Organizations</title>", head)
    for attr in ('name="description"', 'property="og:description"'):
        head = re.sub(rf'<meta {attr} content="[^"]*">', f'<meta {attr} content="{esc(desc)}">', head)
    head = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{esc(title)}">', head)
    doc = relocate(head, tpl, path) + "<main>\n\n" + main.replace("{R}", "../" * path.count("/") + "../") + relocate(cta, tpl, path) + relocate(tail, tpl, path)
    doc = set_nav(doc, lang, path)
    write(path, doc)


def bio(lang, pid):
    src = read("no/about" if lang == "no" else "about")
    m = re.search(rf'<article class="bio-card" id="{pid}".*?</article>', src, re.S)
    card = relocate(m.group(0), "no/about" if lang == "no" else "about", ".")  # links now relative to the site root
    return re.sub(r'(href|src)="(?!https?:|mailto:|tel:|#)', r'\1="{R}', card)


# ---------------------------------------------------------------- content
def boxes(items, cols=2):
    out = "".join(f'<div class="pdf-group"><h3>{esc(h)}</h3><p>{p}</p>'
                  + (f'<p><a href="{{R}}{u}index.html">{esc(more)} →</a></p>' if u else "") + "</div>"
                  for h, p, u, more in items)
    return f'<div class="grid cols-{cols}" style="margin-top:24px">{out}</div>'


PAGES = []  # (lang, path, title, description, main)

# Research overview
for lang, R in (("en", ""), ("no", "no/")):
    t = T[lang]
    if lang == "en":
        lead = "Alongside our services and courses, the Institute for Learning Organizations runs and takes part in research and development projects with universities, industry clusters and public funders."
        items = [("Scope 3 Obeya", "Mapping what helps and what blocks collaboration across supply chains on Scope 3 climate targets.", "research/scope-3-obeya/"),
                 ("ALIOS", "Accelerated Learning in Organizations and Society: a three-year R&amp;D project co-funded by the Research Council of Norway.", "research/alios/"),
                 ("Brown Belt Cabrera Cohort", "Brown Belt is Cabrera Research Lab's R&amp;D network.", "research/brown-belt/"),
                 ("Research Summit Piemonte", "A research symposium at Albergo del Vino, 9–14 June.", "research/research-summit-piemonte/")]
        PAGES.append((lang, "research", "Research", "Research and development projects from the Institute for Learning Organizations: Scope 3 Obeya, ALIOS, the Brown Belt network and the Research Summit Piemonte.",
                      hero(lang, "Research", None, "Research", "Research and development that builds future prepared systems thinkers.", "obeya-wall.jpg")
                      + prose(f'<p class="lead">{lead}</p>\n</div>\n' + boxes([(h, p, R + u, t["more"]) for h, p, u in items]) + '\n<div>')))
    else:
        lead = "Ved siden av tjenester og kurs driver og deltar Institute for Learning Organizations i forsknings- og utviklingsprosjekter sammen med universiteter, industriklynger og offentlige finansiører."
        items = [("Scope 3 Obeya", "Kartlegger hva som fremmer og hemmer samarbeid på tvers av leverandørkjeder om Scope 3-klimamål.", "research/scope-3-obeya/"),
                 ("ALIOS", "Akselerert læring i organisasjoner og samfunn: et treårig FoU-prosjekt delfinansiert av Norges forskningsråd.", "research/alios/"),
                 ("Brown Belt Cabrera-kohort", "Brown Belt er Cabrera Research Labs FoU-nettverk.", "research/brown-belt/"),
                 ("Forskningstoppmøte i Piemonte", "Et forskningssymposium på Albergo del Vino, 9.–14. juni.", "research/research-summit-piemonte/")]
        PAGES.append((lang, "no/research", "Forskning", "Forsknings- og utviklingsprosjekter fra Institute for Learning Organizations: Scope 3 Obeya, ALIOS, Brown Belt-nettverket og forskningstoppmøtet i Piemonte.",
                      hero(lang, "Forskning", None, "Forskning", "Forskning og utvikling som bygger fremtidsrettede systemtenkere.", "obeya-wall.jpg")
                      + prose(f'<p class="lead">{lead}</p>\n</div>\n' + boxes([(h, p, R + u, t["more"]) for h, p, u in items]) + '\n<div>')))

# Scope 3 Obeya
PAGES.append(("en", "research/scope-3-obeya", "Scope 3 Obeya",
              "Scope 3 Obeya: a project funded by Telemark County Council with Østfold University College and Herøya Industry Cluster on supply-chain collaboration for Scope 3 climate targets.",
              hero("en", "Research", "research/", "Scope 3 Obeya", "Better collaboration across supply chains for Scope 3 climate targets.", "obeya-wall.jpg")
              + prose('<p class="lead">Scope 3 Obeya is a project funded by Telemark County Council in collaboration with Østfold University College and Herøya Industry Cluster.</p>\n'
                      '<p>The project aims to map out drivers and barriers to cross-supply chain collaboration when working towards Scope 3 targets – climate targets related to emissions across supply chains. Based on these insights, we will explore how different collaboration architectures can better address the needs identified in the study, with the intention of testing these approaches in a larger follow-up project.</p>\n'
                      '<h2>Partners</h2>\n<ul><li>Telemark County Council (funding)</li><li>Østfold University College</li><li>Herøya Industry Cluster</li><li>Institute for Learning Organizations</li></ul>')))
PAGES.append(("no", "no/research/scope-3-obeya", "Scope 3 Obeya",
              "Scope 3 Obeya: et prosjekt finansiert av Telemark fylkeskommune sammen med Høgskolen i Østfold og Herøya Industripark om samarbeid i leverandørkjeder for Scope 3-klimamål.",
              hero("no", "Forskning", "no/research/", "Scope 3 Obeya", "Bedre samarbeid på tvers av leverandørkjeder for Scope 3-klimamål.", "obeya-wall.jpg")
              + prose('<p class="lead">Scope 3 Obeya er et prosjekt finansiert av Telemark fylkeskommune i samarbeid med Høgskolen i Østfold og Herøya Industripark.</p>\n'
                      '<p>Prosjektet skal kartlegge drivere og barrierer for samarbeid på tvers av leverandørkjeder i arbeidet mot Scope 3-mål – klimamål knyttet til utslipp gjennom hele leverandørkjeden. Basert på denne innsikten vil vi utforske hvordan ulike samarbeidsarkitekturer bedre kan møte behovene som avdekkes i studien, med mål om å teste disse tilnærmingene i et større oppfølgingsprosjekt.</p>\n'
                      '<h2>Partnere</h2>\n<ul><li>Telemark fylkeskommune (finansiering)</li><li>Høgskolen i Østfold</li><li>Herøya Industripark</li><li>Institute for Learning Organizations</li></ul>')))

# ALIOS
MEMBERS = [("Sidsel W. Storaas", "Independent quality of leadership consultant", "Uavhengig konsulent i lederskapskvalitet"),
           ("Johannes O. Borge", "Independent management consultant", "Uavhengig ledelseskonsulent"),
           ("Kari Heggholmen", "Bergen University of Applied Sciences", "Høgskulen på Vestlandet, Bergen"),
           ("Elsa Haagensen Karlsen", "Bergen University of Applied Sciences", "Høgskulen på Vestlandet, Bergen"),
           ("Einar Jørgensen", "Independent researcher and consultant", "Uavhengig forsker og konsulent"),
           ("Dr. Gunnar Anderson", "Østfold University of Applied Sciences", "Høgskolen i Østfold"),
           ("Bjarne Berg Wig", "Institute for Learning Organizations (project leader)", "Institute for Learning Organizations (prosjektleder)"),
           ("Halvor Evensen", "Institute for Learning Organizations", "Institute for Learning Organizations")]
PAGES.append(("en", "research/alios", "ALIOS – Accelerated Learning in Organizations and Society",
              "ALIOS is a three-year R&D project from the Institute for Learning Organizations, co-funded by the Research Council of Norway, developing future prepared systems thinkers.",
              hero("en", "Research", "research/", "ALIOS – Accelerated Learning in Organizations and Society", "A three-year R&D project co-funded by the Research Council of Norway.", "training-session.jpg")
              + prose('<p class="lead">The Institute for Learning Organizations has a three-year R&amp;D project called ALIOS – Accelerated Learning in Organizations and Society. ALIOS is co-funded by the Research Council of Norway.</p>\n'
                      '<p>To develop ALIOS, we have organized a think tank. The ALIOS Research Collective\'s vision is <strong>“Planet and People Respected”</strong> and its mission is to develop <strong>“Future Prepared Systems Thinkers”</strong>.</p>\n'
                      '<h2>The ALIOS R&amp;D project</h2>\n'
                      '<h3>Thinking maturity and systems leadership</h3>\n<p>This systems leadership and systems thinking development, in combination with the laboratory environment, will be experimentally tested to obtain knowledge and a measurable effect on leaders\' ability to lead adaptively. There is an ongoing systems leadership course (<a href="{R}events/trippel-l/index.html">Trippel L</a>), and an STG Obeya study is under development at Bergen University of Applied Sciences.</p>\n'
                      '<h3>Obeya for better systems thinking and systems leadership</h3>\n<p>A physical laboratory environment has been developed, consisting of physical, digital and virtual aids that will be used to practically test and improve systems thinking before, during and after the development program.</p>\n'
                      '<h3>Thinking maturity test and development</h3>\n<p>This sub-goal will result in tools for assessing thinking maturity, mapping challenges, and measuring and developing maturity of thought and systems thinking.</p>\n'
                      '<h2>Our values: VYRG</h2>\n<p>ALIOS is founded on the Norwegian expression “VYRG”, which stands for the core values of <strong>friendship, humility, generosity and groundbreaking</strong>.</p>\n'
                      '<h2>The ALIOS members</h2>\n<ul>' + "".join(f"<li><strong>{n}</strong> – {e}</li>" for n, e, _ in MEMBERS) + '</ul>\n'
                      '<p class="note">More information about ALIOS is coming soon.</p>')))
PAGES.append(("no", "no/research/alios", "ALIOS – Akselerert læring i organisasjoner og samfunn",
              "ALIOS er et treårig FoU-prosjekt fra Institute for Learning Organizations, delfinansiert av Norges forskningsråd, som utvikler fremtidsrettede systemtenkere.",
              hero("no", "Forskning", "no/research/", "ALIOS – Akselerert læring i organisasjoner og samfunn", "Et treårig FoU-prosjekt delfinansiert av Norges forskningsråd.", "training-session.jpg")
              + prose('<p class="lead">Institute for Learning Organizations har et treårig FoU-prosjekt kalt ALIOS – Accelerated Learning in Organizations and Society (akselerert læring i organisasjoner og samfunn). ALIOS er delfinansiert av Norges forskningsråd.</p>\n'
                      '<p>For å utvikle ALIOS har vi etablert en tenketank. Visjonen til ALIOS-forskningskollektivet er <strong>«Planet and People Respected»</strong>, og misjonen er å utvikle <strong>«fremtidsrettede systemtenkere»</strong>.</p>\n'
                      '<h2>FoU-prosjektet ALIOS</h2>\n'
                      '<h3>Tenkemodenhet og systemlederskap</h3>\n<p>Denne utviklingen av systemlederskap og systemtenkning, kombinert med laboratoriemiljøet, skal testes eksperimentelt for å gi kunnskap og målbar effekt på lederes evne til adaptivt lederskap. Det pågår et kurs i systemlederskap (<a href="{R}no/events/trippel-l/index.html">Trippel L</a>), og en STG Obeya-studie er under utvikling ved Høgskulen på Vestlandet i Bergen.</p>\n'
                      '<h3>Obeya for bedre systemtenkning og systemlederskap</h3>\n<p>Det er utviklet et fysisk laboratoriemiljø med fysiske, digitale og virtuelle hjelpemidler som skal brukes til å teste og forbedre systemtenkning i praksis før, under og etter utviklingsprogrammet.</p>\n'
                      '<h3>Test og utvikling av tenkemodenhet</h3>\n<p>Dette delmålet skal gi verktøy for å vurdere tenkemodenhet, kartlegge utfordringer og måle og utvikle tankemodenhet og systemtenkning.</p>\n'
                      '<h2>Våre verdier: VYRG</h2>\n<p>ALIOS bygger på det norske uttrykket «VYRG», som står for kjerneverdiene <strong>vennskap, ydmykhet, raushet og grensesprengende</strong>.</p>\n'
                      + '<h2>ALIOS-medlemmene</h2>\n<ul>' + "".join(f"<li><strong>{n}</strong> – {no}</li>" for n, _, no in MEMBERS) + '</ul>\n'
                      '<p class="note">Mer informasjon om ALIOS kommer snart.</p>')))

# Brown Belt
BB = "https://camp.stsi.pro/spaces/17264898/list9"
PAGES.append(("en", "research/brown-belt", "Brown Belt Cabrera Cohort",
              "Brown Belt is Cabrera Research Lab's R&D network, with the Institute for Learning Organizations taking part.",
              hero("en", "Research", "research/", "Brown Belt Cabrera Cohort", "Cabrera Research Lab's research and development network.", "gemba-team.jpg")
              + prose(f'<p class="lead">Brown Belt is Cabrera Research Lab\'s R&amp;D network.</p>\n<div class="btn-row"><a class="btn" href="{BB}" target="_blank" rel="noopener">Learn more</a></div>')))
PAGES.append(("no", "no/research/brown-belt", "Brown Belt Cabrera-kohort",
              "Brown Belt er Cabrera Research Labs FoU-nettverk, der Institute for Learning Organizations deltar.",
              hero("no", "Forskning", "no/research/", "Brown Belt Cabrera-kohort", "Cabrera Research Labs nettverk for forskning og utvikling.", "gemba-team.jpg")
              + prose(f'<p class="lead">Brown Belt er Cabrera Research Labs FoU-nettverk.</p>\n<div class="btn-row"><a class="btn" href="{BB}" target="_blank" rel="noopener">Les mer</a></div>')))

# Research Summit Piemonte
PAGES.append(("en", "research/research-summit-piemonte", "Research Summit Piemonte",
              "Research symposium at Albergo del Vino in Piemonte, 9–14 June, with the Institute for Learning Organizations.",
              hero("en", "Research", "research/", "Research Summit Piemonte", "A research symposium at Albergo del Vino, 9–14 June.", "hero-coffee.jpg")
              + prose('<p class="lead">Research symposium at Albergo del Vino, Piemonte, 9–14 June.</p>\n<p class="note">More information is coming. Get in touch if you would like to hear more.</p>')))
PAGES.append(("no", "no/research/research-summit-piemonte", "Forskningstoppmøte i Piemonte",
              "Forskningssymposium på Albergo del Vino i Piemonte, 9.–14. juni, med Institute for Learning Organizations.",
              hero("no", "Forskning", "no/research/", "Forskningstoppmøte i Piemonte", "Et forskningssymposium på Albergo del Vino, 9.–14. juni.", "hero-coffee.jpg")
              + prose('<p class="lead">Forskningssymposium på Albergo del Vino i Piemonte, 9.–14. juni.</p>\n<p class="note">Mer informasjon kommer. Ta kontakt hvis du vil høre mer.</p>')))

# Obeya Coach
PAGES.append(("en", "events/obeya-coach", "Obeya Coach Training",
              "Obeya Coach training from the Institute for Learning Organizations and Storaas Quality Consulting, in alliance with the Obeya Association.",
              hero("en", "Courses & Events", "events/", "Obeya Coach Training", "In alliance with the Obeya Association.", "obeya-day-seminar.jpg")
              + prose('<p class="lead">The Institute for Learning Organizations and Storaas Quality Consulting run Obeya Coach training in alliance with the Obeya Association.</p>\n'
                      '<p>To learn more, get in touch with Sidsel W. Storaas through us, and we will connect you.</p>\n'
                      '<div class="btn-row"><a class="btn" href="{R}contact/index.html">Learn more</a><a class="btn ghost" href="{R}obeya/index.html">About Obeya</a></div>')))
PAGES.append(("no", "no/events/obeya-coach", "Obeya Coach-opplæring",
              "Obeya Coach-opplæring fra Institute for Learning Organizations og Storaas Quality Consulting, i allianse med Obeya Association.",
              hero("no", "Kurs og arrangementer", "no/events/", "Obeya Coach-opplæring", "I allianse med Obeya Association.", "obeya-day-seminar.jpg")
              + prose('<p class="lead">Institute for Learning Organizations og Storaas Quality Consulting gjennomfører Obeya Coach-opplæring i allianse med Obeya Association.</p>\n'
                      '<p>Ta kontakt med oss for å høre mer, så setter vi deg i kontakt med Sidsel W. Storaas.</p>\n'
                      '<div class="btn-row"><a class="btn" href="{R}no/contact/index.html">Les mer</a><a class="btn ghost" href="{R}no/obeya/index.html">Om Obeya</a></div>')))

# Systems Thinking CHEF (no text yet)
PAGES.append(("en", "events/systems-thinking-chef", "Systems Thinking CHEF Seminar",
              "The Systems Thinking CHEF seminar from the Institute for Learning Organizations.",
              hero("en", "Courses & Events", "events/", "Systems Thinking CHEF Seminar", "A seminar in systems thinking.", "training-session.jpg")
              + prose(f'<p class="note">{T["en"]["soon"]}</p>')))
PAGES.append(("no", "no/events/systems-thinking-chef", "Systems Thinking CHEF-seminar",
              "Systems Thinking CHEF-seminaret fra Institute for Learning Organizations.",
              hero("no", "Kurs og arrangementer", "no/events/", "Systems Thinking CHEF-seminar", "Et seminar i systemtenkning.", "training-session.jpg")
              + prose(f'<p class="note">{T["no"]["soon"]}</p>')))

# LC Mirror
PAGES.append(("en", "resources/lc-mirror", "LC Mirror Assessment",
              "Learning Culture Mirror is an assessment tool that helps organizations and individuals understand, assess and strengthen their learning culture.",
              hero("en", "Books & Resources", "resources/", "LC Mirror Assessment", "Understand, assess and strengthen your learning culture.", "desk-laptop.jpg")
              + prose('<p class="lead">Learning Culture Mirror is an assessment tool that helps organizations and individuals understand what constitutes learning culture, assess and reflect on their own conditions, and most importantly provide a basis to enable discussion and discovery.</p>\n'
                      '<p>It helps groups to collectively progress and converge towards a common understanding of what to do, and how, to make their ability to learn stronger. This in turn puts them in a better position to continuously adapt to change.</p>\n'
                      '<p>The assessment is typically done online, for a few or for thousands of participants. A comprehensive analysis report is provided to facilitate discussion, discovery, action and learning across the organization.</p>\n'
                      '<div class="btn-row"><a class="btn" href="{R}contact/index.html">Ask about an assessment</a><a class="btn ghost" href="{R}learning-culture/index.html">Learning culture</a></div>')))
PAGES.append(("no", "no/resources/lc-mirror", "LC Mirror-kartlegging",
              "Learning Culture Mirror er et kartleggingsverktøy som hjelper organisasjoner og enkeltpersoner å forstå, vurdere og styrke læringskulturen sin.",
              hero("no", "Bøker og ressurser", "no/resources/", "LC Mirror-kartlegging", "Forstå, vurder og styrk læringskulturen deres.", "desk-laptop.jpg")
              + prose('<p class="lead">Learning Culture Mirror er et kartleggingsverktøy som hjelper organisasjoner og enkeltpersoner å forstå hva læringskultur består av, vurdere og reflektere over egne forhold, og – viktigst av alt – gi et grunnlag for dialog og oppdagelse.</p>\n'
                      '<p>Verktøyet hjelper grupper å bevege seg sammen mot en felles forståelse av hva som skal til, og hvordan, for å styrke evnen til å lære. Det setter dem i bedre stand til å tilpasse seg endringer kontinuerlig.</p>\n'
                      '<p>Kartleggingen gjøres vanligvis digitalt, for noen få eller for tusenvis av deltakere. Dere får en grundig analyserapport som legger til rette for dialog, oppdagelse, handling og læring i hele organisasjonen.</p>\n'
                      '<div class="btn-row"><a class="btn" href="{R}no/contact/index.html">Spør om en kartlegging</a><a class="btn ghost" href="{R}no/learning-culture/index.html">Læringskultur</a></div>')))

# People
PEOPLE = [("bjarne-berg-wig", "Bjarne Berg Wig", "Author and sensei with more than 30 years of experience in quality management and Lean.", "Forfatter og sensei med mer enn 30 års erfaring med kvalitetsledelse og Lean.", "obeya-wall.jpg"),
          ("samer-hamadeh", "Samer S. Hamadeh", "Specialist in learning culture transformation.", "Spesialist i transformasjon av læringskultur.", "gemba-team.jpg"),
          ("halvor-evensen", "Halvor Evensen", "Institute for Learning Organizations and the ALIOS research team.", "Institute for Learning Organizations og ALIOS-forskningsteamet.", "training-session.jpg"),
          ("gabriela-wig-hernandez", "Gabriela Wig-Hernandez", "Institute for Learning Organizations.", "Institute for Learning Organizations.", "desk-laptop.jpg")]
PROFILE_SOON = {"en": "A full profile is coming soon. Get in touch in the meantime.", "no": "En fullstendig profil kommer snart. Ta kontakt i mellomtiden."}
for pid, name, sub_en, sub_no, img in PEOPLE:
    for lang in ("en", "no"):
        path = ("no/" if lang == "no" else "") + "about/" + pid
        about = ("no/" if lang == "no" else "") + "about/"
        sub = sub_en if lang == "en" else sub_no
        if pid in ("bjarne-berg-wig", "samer-hamadeh"):
            card = bio(lang, pid).replace(' id="' + pid + '" style="scroll-margin-top:120px"', "")
            body = f'<section class="section alt bios"><div class="container"><div class="bio-grid" style="grid-template-columns:1fr;max-width:820px;margin:0 auto">{card}</div></div></section>\n'
        else:
            body = prose(f'<p class="lead">{esc(sub)}</p>\n<p class="note">{PROFILE_SOON[lang]}</p>')
        PAGES.append((lang, path, name, f"{name} – {sub}",
                      hero(lang, "About us" if lang == "en" else "Om oss", about, name, sub, img) + body))

# ---------------------------------------------------------------- write new pages
for lang, path, title, desc, main in PAGES:
    make_page(lang, path, title, desc, main)
print("new pages:", len(PAGES))

# ---------------------------------------------------------------- updates to existing pages
def update(path, fn):
    s = read(path)
    n = fn(s)
    if n != s:
        write(path, n)
        print("updated", path or "home")


update("", lambda s: re.sub(r"<h1>We help organisations learn faster and improve every day</h1>", "<h1>Future prepared systems thinkers</h1>", s))
update("no", lambda s: re.sub(r"<h1>Vi hjelper virksomheter å lære raskere og bli bedre hver dag</h1>", "<h1>Fremtidsrettede systemtenkere</h1>", s))

FOUNDATION = {
    "en": ("Our foundation", "Founded in 1999 as TQM Center Norway", "Renamed and refocused from 2015.",
           [("Our purpose", "Future prepared systems thinkers"), ("Our mission", "Inspire, educate and train"),
            ("Our capacity", "30+ years of experience, and a national and global network of experts"), ("Our learning", "Continuous improvement and systematic research")],
           "Our people", "Read profile"),
    "no": ("Vårt grunnlag", "Etablert i 1999 som TQM Center Norway", "Nytt navn og ny retning fra 2015.",
           [("Vårt formål", "Fremtidsrettede systemtenkere"), ("Vår misjon", "Inspirere, utdanne og trene"),
            ("Vår kapasitet", "30+ års erfaring og et nasjonalt og globalt nettverk av eksperter"), ("Vår læring", "Kontinuerlig forbedring og systematisk forskning")],
           "Våre folk", "Se profil"),
}


def about_update(lang):
    eb, h2, sub, facts, people_h, read_more = FOUNDATION[lang]
    pre = "no/" if lang == "no" else ""
    def fn(s):
        if 'id="foundation"' in s:
            return s
        fbox = "".join(f'<div class="pdf-group"><h3>{h}</h3><p>{p}</p></div>' for h, p in facts)
        pbox = "".join(f'<div class="pdf-group"><h3>{name}</h3><p>{(sub_en if lang == "en" else sub_no)}</p><p><a href="{pid}/index.html">{read_more} →</a></p></div>'
                       for pid, name, sub_en, sub_no, _ in PEOPLE)
        block = (f'<section class="section" id="foundation" style="scroll-margin-top:120px"><div class="container">\n'
                 f'  <div class="section-head center"><span class="eyebrow">{eb}</span><h2>{h2}</h2><p class="lead">{sub}</p></div>\n'
                 f'  <div class="grid cols-4">{fbox}</div>\n</div></section>\n'
                 f'<section class="section alt" id="people" style="scroll-margin-top:120px"><div class="container">\n'
                 f'  <div class="section-head center"><span class="eyebrow">{people_h}</span><h2>{people_h}</h2></div>\n'
                 f'  <div class="grid cols-4">{pbox}</div>\n</div></section>\n')
        i = s.index('<section class="section alt bios">')
        return s[:i] + block + s[i:]
    update(pre + "about", fn)


about_update("en")
about_update("no")

TRIPPEL = {
    "en": ("Trippel L – Systems Thinking &amp; Leadership",
           '<p class="lead">Trippel L is a Norwegian systems leadership certification, in three modules:</p>\n  <ul><li><strong>Module 1.</strong> Lean as a Learning System</li><li><strong>Module 2.</strong> Learning Organization</li><li><strong>Module 3.</strong> Learning Leadership</li></ul>\n  <p class="note">A detailed course description (PDF) is coming.</p>\n'),
    "no": ("Trippel L – Systemtenkning og lederskap",
           '<p class="lead">Trippel L er en norsk sertifisering i systemlederskap, i tre moduler:</p>\n  <ul><li><strong>Modul 1.</strong> Lean som læringssystem</li><li><strong>Modul 2.</strong> Lærende organisasjon</li><li><strong>Modul 3.</strong> Lærende lederskap</li></ul>\n  <p class="note">En utfyllende kursbeskrivelse (PDF) kommer.</p>\n'),
}
for lang in ("en", "no"):
    h1, intro = TRIPPEL[lang]
    def fn(s, h1=h1, intro=intro):
        if "Trippel L is a Norwegian" in s or "Trippel L er en norsk" in s:
            return s
        s = re.sub(r"<h1>[^<]*</h1>", f"<h1>{h1}</h1>", s, count=1)
        s = re.sub(r"<title>[^|<]*\|", f"<title>{h1.replace('&amp;', '&')} |", s, count=1)
        return s.replace('<div class="prose">\n', '<div class="prose">\n  ' + intro, 1)
    update(("no/" if lang == "no" else "") + "events/trippel-l", fn)

# ---------------------------------------------------------------- new menu on every page
count = 0
for dirpath, _, files in os.walk(SITE):
    if "index.html" not in files or "/assets" in dirpath:
        continue
    rel = os.path.relpath(dirpath, SITE)
    rel = "" if rel == "." else rel
    s = read(rel)
    if '<nav class="nav"' not in s or 'http-equiv="refresh"' in s:
        continue
    lang = "no" if re.search(r'<html lang="nb"', s) else "en"
    n = set_nav(s, lang, rel)
    if n != s:
        write(rel, n)
        count += 1
print("menus updated:", count)
