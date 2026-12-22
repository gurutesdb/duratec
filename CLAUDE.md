# Duratec website: working notes

Static marketing site for **Duratec Carbide Co., Ltd.** (carbide cutting tools: inserts, holders, boring bars, U-drills).
Factory in Zhuzhou, China; R&D centre in Osaka, Japan. Audience: export buyers and distributors.
Plain HTML + CSS + vanilla JS. No framework, no npm packages, no backend. Git repo on branch `main`, pushed to the private GitHub repo `gurutesdb/duratec` (`origin`).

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
| `tools/build-banner.py` | Python (Pillow + numpy). Builds the two product groups for carousel slide 1 (`assets/images/products/banner/banner-left.webp`, `banner-right.webp`) |
| `tools/build-slide-images.py` | Python (PyMuPDF + Pillow). Extracts the product photos for the carousel showcases from `pdf/NATO 1.pdf` into `assets/images/products/slides/<key>-hero.webp` and `<key>-1..n.webp`. Configured per slide in `SLIDES`: threading = page 66, drilling = page 64, grooving = pages 56–57, milling = page 39, turning = page 8. Needs numpy too. Needs the local `pdf/` folder; `python tools/build-slide-images.py [key]` |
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
- `GRADES`, `THREAD_TABLES`, `DRILL_TABLES`: grade data from the Duratec catalogue (`pdf/m.s.r.pdf`, pages 23–25)
- `TURN_SERIES`: turning insert showcase on `turning.html` (SS and Steel grade posters)
- `PHOTOS`: Unsplash context photos (banners only)
- `PC_ORDER`, `PC_BANNER` (slide 1 image files + sizes), `PC_FAMILY`: the homepage product carousel (below)

## Homepage product carousel (`heroCarousel()`)

The homepage hero is a 6-slide carousel (`<section class="pc" data-pc>`):
1. A banner in the style of the client's reference screenshot (a "CNC cutting tool" banner; none of its text is used). Two product groups stand on a glossy floor with reflections: on the left a U-drill standing upright behind a row of inserts, on the right colourful inserts. The centre holds the heading "Precision carbide cutting tools", a boxed line of the five operations, one line of text and two buttons.
   - The two groups are **pre-composed images** made by `python tools/build-banner.py`. Edit the `LEFT` / `RIGHT` lists there (file, height, x, bottom y, rotation) and run it again. If an image's pixel size changes, update the sizes in `PC_BANNER` and rebuild the pages.
   - The floor sits at 80% of each group image's height. CSS lines it up with the slide floor (`--floor`, 79% of the slide) using `bottom: calc(100% - var(--floor)); translate: 0 20%`.
2–6. One family per slide, in `PC_ORDER` = threading, drilling, grooving, milling, turning. Each slide shows the family name, text, item chips, "Explore" and "Enquire" buttons, and product images.

- **Slide 07 = Cermet** (not a product family): defined in `PC_EXTRA` (title, text, `links` chips, `explore` button), shown after the five families with the same showcase. Images from `NATO 1.pdf` page 26 (`SLIDES['cermet']`). Facts come from Duratec's own catalogue `m.s.r.pdf` p17 + p19: NZ1330 = coated cermet for carbon steel, wear resistant, turning + G-class fine turning. The chips are insert styles listed there. The quote form has a "Cermet inserts" option (an "Other" group built from `PC_EXTRA`).
- **All five family slides (02–06) use a showcase** instead of loose pieces: `PC_FAMILY.<key> = { hero, strip }`, rendered by `pcShowcase()`. It shows one large insert that visitors can **turn round in 3D** (`slides/<key>-hero.webp`, a plain cut-out), with a row of small inserts below it (`slides/<key>-1..n.webp`; the row's column count = `--n`, the number of images). The gap between them is the strip's `margin-top`.
  - Threading: the 3D insert is **Duratec's own NZ6130 external threading insert** (`products/grades/nz6130-er.webp`, from the Duratec catalogue `m.s.r.pdf` p23; sharp 900px cut-out, no lettering, so `flipBack` is safe). The small row = the 7 inserts of `NATO 1.pdf` page 66. The page-66 big photo was tried first, but it is only 1131px and soft, and the client found it not exact. Freely licensed web images (Unsplash, Pexels, Wikimedia) had no threading insert, and other makers' product photos must not be used.
  - Drilling: a WCMX insert **cut out of the full-page photo** on `NATO 1.pdf` page 64 (`hero_photo` in `SLIDES`), + 6 small inserts from that page.
    - The cut-out (`cutout()`) is classical image processing, not AI: a brightness threshold relative to the local background, morphology, a clip polygon for the floor shadow under the flank, small gaps filled while the through-hole stays open, and the outline smoothed and pulled in 3px.
    - The photo is a 3/4 view, so this slide sets `flipBack: true` (the back face is mirrored to match the front's outline; fine here because the insert has no lettering).
  - Grooving: the large grey double-ended insert + 8 small inserts, from `NATO 1.pdf` pages 56–57.
    - Page 56 shows its four inserts cut off by the page edge, but the embedded images are complete. The only half one (MGMN-TF) is complete on page 57.
    - The 3D insert leans 30° like the page (`tilt: -30` in `PC_FAMILY` → `--rz`), and the shadow follows its lower end (`--shdx`). The small images are pre-tilted 30° by the script (`rotate_small`).
    - **Never tilt a hero image itself:** the 3D back face is drawn mirrored left-to-right, so a tilted flat image shows as an "X". Keep hero images upright and use `tilt`.
  - Milling: the HNMX insert + 6 small inserts from `NATO 1.pdf` page 39 (the large image is 619px in the PDF, enlarged 1.5×).
  - Turning: the SF insert + 8 small inserts from page 8.
  - The small photos are only about 95–140px in the PDF (enlarged 2×), so keep them small on the page.
  - To add another slide: add its page to `SLIDES` in `tools/build-slide-images.py`, run it, then set `{ hero, strip }` in `PC_FAMILY`.
- **The 3D insert** (`.i3d`, `main.js` section 15) is pure CSS 3D, with no library. It's a solid built from one photo:
  - **Faces:** the photo is the front face, with a back face behind it.
  - **Edge:** JS stacks shaded copies between the faces (40 on desktop, 18 on phones), lighter near each face and darker in the middle. `--t` = thickness, 10% of the height.
  - **Floor:** a lighter copy of the whole stack is mirrored in the floor (`.i3d__mirror`), plus a two-part contact shadow.
  - **Light** comes from the upper left (`LIGHT` in JS). Each frame sets the face brightness (`--lf`/`--lb`), a moving highlight masked to the insert's shape (`.i3d__gloss`, `--gx`), and the shadow width (`--sw`).
  - **Motion:** by itself it sways gently like a product on a turntable (`SWAY`). Drag (with inertia) or arrow keys turn it all the way round; Home resets. 3s after the last interaction it eases back into the sway. Its events never reach the carousel. Reduced motion: no sway.
  - **Flash entrance:** each time a showcase slide opens, a light burst (`.i3d__flash`: white core, blue halo, lens streaks; animation `i3dFlash`) flares and the insert comes through it (`i3dIn`: over-bright and blurred, then settling). JS swings it round to face you (`SWAY.mid - 75` → eases into the sway). CSS animations restart whenever `.is-active` is re-added, so it replays on every visit. The flash lives in `.i3d-wrap`, **outside** `.i3d`, because `.i3d` starts at opacity 0; fading or filtering `.i3d__obj` itself would flatten the 3D. Reduced motion: no flash or swing.
  - **Colour sweep on the outlined word** behind the product (`.pc-fam__word`, text from `data-word`): `::after` is a copy with a glowing red outline. A moving mask (`pcWordSweep`, 6s cycle) shows only a narrow band of it, so the colour travels through the letter strokes left to right (~2.4s), starting with the flash and repeating every 6s while the slide is open. Reduced motion: off.
  - **Gotcha (Pillow 13):** an image made with `Image.fromarray(...)` shares memory with the array, and `ImageDraw.floodfill` on it silently changes nothing. Call `.copy()` first (done in `tools/build-slide-images.py`).
  - **Gotcha:** never put `mix-blend-mode` on anything inside the 3D stack. It breaks Chrome's depth sorting, so the back face vanishes and the front face shows through mirrored.
- Slides 2–5 place images ("pieces") from `PC_FAMILY` with `{ s, x, y, w, r, z }`: `s` = path under `assets/images/products/`; `x`/`y` = centre in % of its box; `w` = width in %; `r` = tilt in degrees; `z` = stacking order. `main: 1` marks the piece that gets the alt text.
- CSS: end of `swiss.css` (`.pc`, `.pc-slide` + its `::before` floor, `.pc-cluster`, `.pc-piece`, `.pc-banner*`, `.pc-fam*`, `.pc__bar/tabs/btn`). At ≤980px slide 1 stacks the heading above a product band that has its own floor. Slide height is set by `.pc-slide { min-height: clamp(420px, calc(74svh - var(--header-h)), 580px) }`. Reduce it if the hero looks too tall.
- JS: `main.js` section **6b**. Autoplays every 6.5s. It pauses on hover, on focus inside it, and while the browser tab is hidden. The pause button stops it until play is pressed. Reduced motion starts it paused. Arrow keys, tabs and swipe change slides. The first slide's clock starts after the intro preloader has finished (`onReady`).
- The `.pc-bar` controls keep `margin-right: 4.4rem` so they stay clear of the floating help (WeChat) button.

## main.js sections

Sections at the end: 15 = 3D insert (slide 06).

1 utils (`$`, `$$`, `reducedMotion`, `canHover`, `isDesktop`, `rafThrottle`, `onReady`) · 2 preloader (once per session; `?intro=1` forces it; 7s failsafe) · 3 header, mega menu, drawer · 4 anchors, catalog tabs · 5 reveals (`data-reveal`), counters · **6 `[data-hero]` carousel: still used by the "Featured grades" section on the homepage, not the hero** · 6b homepage product carousel · 7 featured scroll-story · 8 showroom · 9 ISO material dial · 10 global map · 11 industries · 12 quote form, WeChat copy, floating contact card, back-to-top · 13 product image slots · 14 `[data-spot]` insert showcase (turning.html).

## Behaviour worth knowing

- **The quote form doesn't send anything to a server.** It validates the input, then opens a `mailto:` to export@durateccarbide.com with the enquiry filled in. Links elsewhere pass `?product=` (and `?material=`/`?ref=`) to pre-select fields.
- The floating contact card opens automatically once the visitor has scrolled past `.pc` (desktop only, once per session).
- `sessionStorage` keys: `duratec-intro` (intro already seen), `duratec-card-closed`.
- Accessibility patterns already in place: skip link, focus-trapped drawer, `aria-current`/`inert` on carousel slides, reduced-motion fallbacks everywhere. Keep them when changing things.

## Reference PDFs (`pdf/`, git-ignored)

The client's reference material, kept locally only. **Never commit it or copy it into `assets/`**: it's listed in `.gitignore` as `/pdf/`, and the files are large (about 65 MB). Use them as sources: extract text with PyMuPDF (`import pymupdf`) and render pages to look at them, in the scratchpad, not the project.

| File | What it is | Use |
|---|---|---|
| `m.s.r.pdf` | **Duratec's own catalogue**, 27 A4 pages, in Chinese. For each grade it gives insert designations, notes and photos. Pages 1–5: milling grades (T50, P20, NZ9005S, NZ3308, NZ2001). 6–9: high-efficiency milling (T50, K50, T60, M50, NZ6530, NZ6130). 10: face milling. 11–17: turning grades (T50, T60, M50, NZ3080, NZ400X, NZ300H, NZ1330 cermet). 18–19: fine turning (G class). 20–22: grooving and parting (T50, TGF32, NZ6530/NZ6130 MGMN). 23–24: threading (NZ6130 HH, M60, NZ3308 SL, NZ6530). 25–27: holemaking (T50, NZ6130, NZ6130B deep-hole) | Source for all Duratec grade data. The site so far uses pages 23–25 (`GRADES`, `THREAD_TABLES`, `DRILL_TABLES`); the grade photos in `products/grades/` came from these pages |
| `SS GRADE_POSTER_V1-B.pdf` | Duratec poster: SS grade turning inserts (DTM 8125 M20–M25, DTM 8115 M10–M20, DTS 7135 S30–S40; styles A35, A41, GS, MA, MS, HA, HS, SL-CCMT/TCMT/DCMT/VBMT) | Source of `TURN_SERIES` (ss) and `products/turning-grades/ss-*` |
| `STEEL GRADE_POSTER_V4.pdf` | Duratec poster: steel grade turning inserts (DTP 9125 P15–P25, DTP 9115 P15–P20; CCMT, TCMT, DCMT, HQ, MT, CQ) | Source of `TURN_SERIES` (steel) and `products/turning-grades/st-*` |
| `NATO 1.pdf` | **Another company's catalogue**: Sichuan NATO Cutting Tools ("Product Promotion Manual"), 69 landscape pages, Chinese/English | **Client's chosen source of product photos** (decision of 2026-12-22: "refer NATO 1.pdf for all images"). Extract photos at their original resolution with PyMuPDF. Rework them only by resampling, mild sharpening and adding a reflection; never repaint them, so the markings on the inserts (SF, 40, PF …) stay unchanged. Still never use NATO's name, logo, contact details or grade codes (NTP…, NH01, PV720) on the site, and don't present NATO grade data as Duratec's. Also useful for structure ideas (grade recommendations, ISO naming rules, chipbreaker overviews, wear troubleshooting) |

## Rules for content and images

- Only images in `products/` (and its sub-folders) are Duratec products. Images in `photos/` are Unsplash machining shots: use them only for banners and call-to-action bands, and **never label them as Duratec products**.
- The reference screenshots the client sends are low resolution. Rebuild layouts using the sharp cut-outs in the project instead of cropping the screenshots.
- Grade or product data must come from the Duratec catalogue (`pdf/m.s.r.pdf`), the Duratec posters or the original site. Don't invent specifications, and don't borrow them from `NATO 1.pdf`.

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

- 2026-12-22: slide 07 (Cermet) was added. Slides 02–06 were rebuilt as 3D showcases from `NATO 1.pdf` (threading p66, drilling p64, grooving p56–57, milling p39, turning p8). The older "loose pieces" layout (`pcPiece`, `.pc-fam__art`) is now unused. (a 3D insert + a row of small inserts). `tools/build-slide-images.py` was added.
- 2026-12-22: slide 1 was redesigned to match the reference banner more closely (grounded product groups with reflections, boxed subtitle). `tools/build-banner.py` was added.

## Future work / ideas

- Send the quote form to a real backend (form service or email API) instead of `mailto:`.
- Add photos for catalog items that still show "Photo coming soon" (see `assets/images/README.md`).
- Remove the now-unused loose-pieces layout (`pcPiece`, `.pc-fam__art*`, `.pc-piece`) if it isn't needed as a fallback.
- Optional: lazy-load the images on carousel slides 2–6 after the first slide has painted (they currently load with the page).
- At 1024px the "Global Presence" nav link wraps onto two lines. This was already the case before the carousel work.
