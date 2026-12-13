# ILO WordPress site

The WordPress version of the learnorg.global redesign (the preview at `/preview/site/`).

| File | What it is |
| --- | --- |
| `ilo-theme.zip` | The ILO theme: upload under Appearance → Themes → Add New → Upload Theme |
| `ilo-1-pages-and-pictures.xml` | All 42 pages (English and Norwegian) and their 57 pictures: Tools → Import → WordPress |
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
python3 -I tools/build_theme.py preview/site theme-source <out>   # header, footer, hero backgrounds
```
