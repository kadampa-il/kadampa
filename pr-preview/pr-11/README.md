# Kadampa Israel website

Plain static site (Hebrew, RTL): landing page plus the "איך להיות חבר טוב של עצמי ושל אחרים" series page. No build step, no dependencies.

Run: open `index.html` directly, or serve the folder with `python3 -m http.server` and visit http://localhost:8000.

- `index.html`: landing page (hero sunrise, about, upcoming series, past events photos in `assets/past/`, December note, gallery, WhatsApp band)
- `series.html`: series details page
- `styles.css`: all styles; colors are CSS custom properties named after the design tokens
- `main.js`: the hero sunrise (adds `.is-risen` to `.sun`), navbar active-section highlight and scroll shadow
- `assets/`: photos

Gallery: in `index.html` under `<section id="gallery">`, replace each `<figure class="placeholder ...">` with a figure holding `<img class="photo" ...>` (keep the `gallery-item--*` class for the aspect ratio).

## Hosting

- **Production is https://kadampa.org.il**, hosted on Hostinger behind its CDN (`server: hcdn`). The Hostinger deploy is set up outside this repo.
- https://kadampa-il.github.io/kadampa/ is the GitHub Pages copy, deployed from `main` by `.github/workflows/` (PRs get previews under `pr-preview/`). It is not production.
- Hostinger's CDN caches `styles.css`, `main.js` and `assets/` for up to 7 days, but not the HTML. Without a new URL, some CDN servers keep serving an old file next to the new HTML, so the site looks broken or shows old styles, and a hard reload doesn't help.
- **So every local CSS, JS and image link in the HTML carries `?v=<hash of the file>`.** After changing any of those files (or adding a new link), run `python3 scripts/stamp-assets.py` and commit the updated HTML. CI (`asset-versions.yml`) fails if a version is stale. Hostinger serves a plain checkout of `main` with no build step, so the versions have to be committed.
- To check what prod serves, fetch a file a few times (`curl -s https://kadampa.org.il/styles.css | md5`) and compare it with `git show origin/main:styles.css | md5`. Flushing the CDN cache in Hostinger hPanel clears stale copies.
