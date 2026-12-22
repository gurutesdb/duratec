# Duratec website: working notes

Static marketing site for **Duratec Carbide Co., Ltd.** (carbide cutting tools: inserts, holders, boring bars, U-drills).
Factory in Zhuzhou, China; R&D centre in Osaka, Japan. Audience: export buyers and distributors.
Plain HTML + CSS + vanilla JS. No framework, no npm packages, no backend. Not a git repo yet.

## Golden rule: the HTML is generated

All 11 `*.html` files are **written by `tools/build-pages.js`**. Never edit the HTML by hand; it gets overwritten.

```
node tools/build-pages.js      # rewrites every page; prints "wrote <file> <size>" then "done"
```

Edit the DATA section or a page function in that script, then rebuild. CSS and JS files are hand-edited (not generated).

## Layout

| Path | What |
|---|---|
| `tools/build-pages.js` | Page generator. DATA at the top, then helpers, shared header/drawer/footer, then one `page({...})` call per page |
| `tools/partials/` | `preloader.html` (intro animation), `sprite-defs.html` (SVG gradients), `map.svg.html` (global map) |
| `assets/css/style.css` | Base components (buttons, header, mega menu, footer, forms, catalog) |
| `assets/css/swiss.css` | Active theme "Modern Swiss Industrial", loaded after style.css. Homepage sections use the `sx-` prefix; the homepage carousel uses `pc` |
| `assets/js/main.js` | All behaviour, one IIFE split into numbered sections (see below) |
| `assets/images/` | `brand/` logos, `products/` real Duratec photos, `products/cutouts/` + `grades/` + `turning-grades/` transparent WebP cut-outs, `photos/` Unsplash context shots. See `assets/images/README.md` |
| `assets/fonts/` | Self-hosted Inter + Montserrat (variable woff2) |

## Pages

`index.html` (home), `products.html` (hub), `turning/milling/drilling/threading/grooving.html` (family pages, built in a loop under `// FAMILY PAGES`), `industries.html`, `global.html` (map), `about.html`, `contact.html`.

## Key data in build-pages.js

- `SITE`: company name, email, WeChat ID, addresses, distributor markets
- `FAMILIES`: the 5 product families and their 20 items (`img` = a real product photo; no `img` shows a "Photo coming soon" tile)
- `INDUSTRIES`, `ISO` / `ISO_C` / `ISO_N` (ISO 513 material groups and colours)
- `GRADES`, `THREAD_TABLES`, `DRILL_TABLES`: grade data from the Duratec catalogue (m.s.r.pdf, pages 23–25)
- `TURN_SERIES`: turning insert showcase on `turning.html` (SS and Steel grade posters)
- `PHOTOS`: Unsplash context photos (banners only)
- `PC_ORDER`, `PC_BANNER`, `PC_FAMILY`: the homepage product carousel (below)

## Homepage product carousel (`heroCarousel()`)

The homepage hero is a 6-slide carousel (`<section class="pc" data-pc>`):
1. A banner modelled on a reference screenshot: product cut-outs on both sides, with the heading "Precision carbide cutting tools" and buttons in the centre.
2–6. One family per slide, in `PC_ORDER` = threading, drilling, grooving, milling, turning. Each slide shows the family name, text, item chips, "Explore" and "Enquire" buttons, and product images.

- To place an image ("piece"), set `{ s, x, y, w, r, z }`: `s` = path under `assets/images/products/`; `x`/`y` = centre in % of its box; `w` = width in %; `r` = tilt in degrees; `z` = stacking order. Banner pieces also take `mx/my/mw`: their position in the product band shown under the heading at ≤980px. `mw: 0` hides the piece there. `main: 1` marks the piece that gets the alt text.
- CSS: end of `swiss.css` (`.pc`, `.pc-slide`, `.pc-piece`, `.pc-banner*`, `.pc-fam*`, `.pc__bar/tabs/btn`). Slide height is set by `.pc-slide { min-height: clamp(420px, calc(74svh - var(--header-h)), 580px) }`. Reduce it if the hero looks too tall.
- JS: `main.js` section **6b**. Autoplays every 6.5s. It pauses on hover, on focus inside it, and while the browser tab is hidden. The pause button stops it until play is pressed. Reduced motion starts it paused. Arrow keys, tabs and swipe change slides. The first slide's clock starts after the intro preloader has finished (`onReady`).
- The `.pc-bar` controls keep `margin-right: 4.4rem` so they stay clear of the floating help (WeChat) button.

## main.js sections

1 utils (`$`, `$$`, `reducedMotion`, `canHover`, `isDesktop`, `rafThrottle`, `onReady`) · 2 preloader (once per session; `?intro=1` forces it; 7s failsafe) · 3 header, mega menu, drawer · 4 anchors, catalog tabs · 5 reveals (`data-reveal`), counters · **6 `[data-hero]` carousel: still used by the "Featured grades" section on the homepage, not the hero** · 6b homepage product carousel · 7 featured scroll-story · 8 showroom · 9 ISO material dial · 10 global map · 11 industries · 12 quote form, WeChat copy, floating contact card, back-to-top · 13 product image slots · 14 `[data-spot]` insert showcase (turning.html).

## Behaviour worth knowing

- **The quote form doesn't send anything to a server.** It validates the input, then opens a `mailto:` to export@durateccarbide.com with the enquiry filled in. Links elsewhere pass `?product=` (and `?material=`/`?ref=`) to pre-select fields.
- The floating contact card opens automatically once the visitor has scrolled past `.pc` (desktop only, once per session).
- `sessionStorage` keys: `duratec-intro` (intro already seen), `duratec-card-closed`.
- Accessibility patterns already in place: skip link, focus-trapped drawer, `aria-current`/`inert` on carousel slides, reduced-motion fallbacks everywhere. Keep them when changing things.

## Rules for content and images

- Only images in `products/` (and its sub-folders) are Duratec products. Images in `photos/` are Unsplash machining shots: use them only for banners and call-to-action bands, and **never label them as Duratec products**.
- The reference screenshots the client sends are low resolution. Rebuild layouts using the sharp cut-outs in the project instead of cropping the screenshots.
- Grade or product data must come from the Duratec catalogue or the original site. Don't invent specifications.

## Testing locally

Open `index.html` directly (`file://` works). To check the layout without a browser window, use headless Chrome:
```
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --hide-scrollbars --window-size=1440,900 --virtual-time-budget=6000 --screenshot=out.png "file:///D:/TesDB/Dev/Duratec/index.html"
```
Gotchas found while testing:
- Headless Chrome won't go below about 490px wide, so test phones at 500px.
- With `--virtual-time-budget`, CSS transitions often stall and `decoding="async"` images often don't paint, so slides look blank or pieces go missing. In a test copy, add `<style>.pc *{transition:none!important}</style>` and swap `decoding="async"` for `"sync"`. These are artefacts of the test, not bugs in the site.
- Skip the intro in a test copy by calling `sessionStorage.setItem("duratec-intro","1")` in `<head>`.
- Delete any test copies (`_*.html`) afterwards.

## History

- 2026-12-22: the old homepage hero (`heroSpot()`, a 3D insert viewer built on three.js with `insert3d.js`, `insert3d-data.js` and `build-insert3d-data.py`, plus its `.hx`/`.h3d` CSS) was replaced by the 6-slide product carousel. All of those files and that code were deleted.

## Future work / ideas

- Send the quote form to a real backend (form service or email API) instead of `mailto:`.
- Add photos for catalog items that still show "Photo coming soon" (see `assets/images/README.md`).
- Run `git init` and commit, so changes can be tracked and undone.
- Optional: lazy-load the images on carousel slides 2–6 after the first slide has painted (they currently load with the page, about 760 KB in total).
- At 1024px the "Global Presence" nav link wraps onto two lines. This was already the case before the carousel work.
