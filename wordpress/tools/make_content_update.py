#!/usr/bin/env python3
"""Write a content update the ILO theme applies once to an existing site (pages created or replaced).

    python3 make_content_update.py OUT_FOLDER THEME_FOLDER VERSION path1 path2 ...

OUT_FOLDER is where build_content.py wrote pages.json. Paths are page paths such as "research/alios"
("" is the home page). Parents are written before their children.
"""
import json, os, sys

out, theme, version, wanted = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
pages = json.load(open(os.path.join(out, "pages.json"), encoding="utf-8"))
missing = [p for p in wanted if p not in pages]
if missing:
    sys.exit(f"not in pages.json: {missing}")
items = [dict(path=p or "home", title=pages[p]["title"], lang=pages[p]["lang"], desc=pages[p]["desc"], content=pages[p]["content"])
         for p in sorted(wanted, key=lambda x: (x.count("/") if x else -1, x))]
folder = os.path.join(theme, "assets/content")
os.makedirs(folder, exist_ok=True)
json.dump(dict(version=version, pages=items), open(os.path.join(folder, f"update-{version}.json"), "w", encoding="utf-8"), ensure_ascii=False)
print(f"update-{version}.json: {len(items)} pages")
