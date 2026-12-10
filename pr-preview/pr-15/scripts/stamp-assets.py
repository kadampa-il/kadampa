#!/usr/bin/env python3
"""Add ?v=<content hash> to local CSS, JS and image links in the site's HTML.

Hostinger's CDN caches these files for 7 days but never caches the HTML, so a
changed file needs a new URL or some CDN servers keep serving the old one.
The version is a hash of the file itself, so it only changes when the file does.

  python3 scripts/stamp-assets.py          # update the HTML files in place
  python3 scripts/stamp-assets.py --check  # exit 1 if any version is stale (CI)
"""
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML_FILES = sorted(p for p in ROOT.rglob("*.html") if ".git" not in p.parts)
ASSET_EXT = r"css|js|jpe?g|png|svg|webp|gif|avif|ico"
ATTR = re.compile(
    r'(?P<attr>\b(?:src|href))="(?P<path>(?![a-z]+:|//|#)[^"?#]+\.(?:' + ASSET_EXT + r'))(?:\?v=[^"#]*)?"',
    re.IGNORECASE,
)


def stamp(html_path: Path) -> tuple[str, list[str]]:
    text = html_path.read_text(encoding="utf-8")
    missing = []

    def replace(m: re.Match) -> str:
        asset = (html_path.parent / m["path"]).resolve()
        if not asset.is_file():
            missing.append(m["path"])
            return m[0]
        version = hashlib.sha256(asset.read_bytes()).hexdigest()[:10]
        return f'{m["attr"]}="{m["path"]}?v={version}"'

    return ATTR.sub(replace, text), missing


def main() -> int:
    check = "--check" in sys.argv[1:]
    stale, missing_any = [], False
    for html_path in HTML_FILES:
        new_text, missing = stamp(html_path)
        rel = html_path.relative_to(ROOT)
        for path in missing:
            print(f"{rel}: links to missing file {path}", file=sys.stderr)
            missing_any = True
        if new_text != html_path.read_text(encoding="utf-8"):
            stale.append(str(rel))
            if not check:
                html_path.write_text(new_text, encoding="utf-8")

    if check and stale:
        print("Asset versions are out of date in: " + ", ".join(stale), file=sys.stderr)
        print("Run: python3 scripts/stamp-assets.py, then commit the HTML.", file=sys.stderr)
        return 1
    if not check:
        print("Updated: " + ", ".join(stale) if stale else "All asset versions already up to date.")
    return 1 if missing_any else 0


if __name__ == "__main__":
    sys.exit(main())
