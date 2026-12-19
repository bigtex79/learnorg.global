# ILO WordPress site

The WordPress version of the learnorg.global redesign (the preview at `/preview/site/`).

| File | What it is |
| --- | --- |
| `ilo-theme.zip` | The ILO theme: upload under Appearance → Themes → Add New → Upload Theme |
| `ilo-1-pages-and-pictures.xml` | All 66 pages (English and Norwegian) and their 57 pictures: Tools → Import → WordPress |
| `ilo-2-downloads.xml` | The 30 PDF, Word, PowerPoint and Excel downloads (125 MB): import after file 1 |
| `theme-source/` | The theme's files, unzipped |
| `playground-blueprint.json` | Opens a throwaway test copy in the browser: https://playground.wordpress.net/?blueprint-url=https://bigtex79.github.io/learnorg.global/wordpress/playground-blueprint.json |
| `tools/` | Scripts that rebuild the theme parts and the import files from the preview |

## Install order

1. Upload and activate `ilo-theme.zip`.
2. Tools → Import → WordPress → Install Now → Run Importer, choose `ilo-1-pages-and-pictures.xml`, assign the posts to your own user and tick **Download and import file attachments**.
3. Repeat with `ilo-2-downloads.xml`.
4. Open the WordPress dashboard once: the theme then sets the page "Home" as the front page.

## Rebuilding

```
python3 -I tools/build_content.py preview/site <out>   # import files
python3 -I tools/build_theme.py preview/site theme-source <out>   # header and hero backgrounds (the footers in theme-source/parts are hand-written)
python3 -I tools/make_content_update.py <out> theme-source <version> <page paths...>   # pages a theme update adds to an existing site
```

## Updating a site that is already live

The importer skips pages that already exist, so changes reach a live site through the theme instead:
upload the new `ilo-theme.zip` (Replace active with uploaded), then open the Dashboard once. Each theme
version applies its own one-time fixes and shows a green notice:

| Theme | What it does on an existing site |
|---|---|
| 1.0.1 | Repairs picture addresses from the first import |
| 1.0.2 | Changes "Organisations" to "Organizations" in all page text |
| 1.1.0 | Client changes, December 2026 (below): adds 24 pages and updates 6 (Home, About and Trippel L, in both languages) |
| 1.1.1 | New footer listing every page, grouped like the main menu (English and Norwegian). No page changes |
| 1.1.2 | Home (English and Norwegian): the two bio cards in "Meet ILO" are replaced by the About page's "Their focus is…" text and its three links (Mentorship, On-site training, E-learning) |
| 1.1.3 | Books & Resources and Systems Thinking with Obeya (English): the 19 Norwegian-only downloads now link to English translations, each with a "Norwegian original" link beside it |
| 1.1.4 | Books & Resources and Systems Thinking with Obeya (English): the "Norwegian original" links are removed, so the English site offers only the English downloads |
| 1.1.5 | Home (English and Norwegian): "Their focus is…" now reads "Our focus is…" ("De hjelper…" becomes "Vi hjelper…") |

## Client changes, December 2026 (theme 1.1.0)

From the client's change list. `tools/client_update_2026_12.py` applied them to the preview site, in English and Norwegian:

- Home headline "Future prepared systems thinkers" / "Fremtidsrettede systemtenkere"
- New menu on every page: Services, Research, Courses & Events, Books & Resources, About us, Get in touch
- New pages: Research overview, Scope 3 Obeya, ALIOS, Brown Belt Cabrera Cohort, Research Summit Piemonte,
  Obeya Coach, Systems Thinking CHEF Seminar, LC Mirror, and a page each for Bjarne Berg Wig,
  Samer S. Hamadeh, Halvor Evensen and Gabriela Wig-Hernandez
- About: the foundation facts and the people section. Trippel L: the three modules

Still to come from the client: the Trippel L PDF, a link for Sidsel (Obeya Coach), the ALIOS "Learn more" link,
the year and details of the Piemonte summit, text for the CHEF seminar, bios and photos for Halvor and Gabriela,
and whether Learning Culture Assessment and LC Mirror are the same thing.
