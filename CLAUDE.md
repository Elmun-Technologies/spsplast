# SPS Plast — CLAUDE.md (redesign 2027)

**Yangi sessiya boshida**: joriy holat va keyingi qadam — `docs/NEXT-SESSION-PROMPT.md`.
Katta ish tugagach shu faylni yangilang (bu fayl boshqa loyihalardagi `HOLAT.md` bilan
bir xil vazifani bajaradi — shu nom bilan qoldirildi, chunki tayyor va batafsil).

## Overview

Uch tilli (uz/ru/en) **lead-generating website** for SPS, an Uzbek manufacturer of
plastic molds for concrete paving slabs, facade, fence and decor elements.
Business model: **no shop**. A visitor leaves a **zayafka** (request) → the message
goes to the company's Telegram group → a manager calls back with price and mold count.
Prices, cart and checkout do not exist anywhere on the site.

The site is being rebuilt (2026 → 2027) from the approved design package in
`docs/design-handoff/`. **Single source of truth: `docs/design-handoff/HANDOFF.md`**;
visual reference `screens/`, exact CSS/sizes `source/*.dc.html` + `source/site.css`
(style B override at the end of `site.css`). On conflict: HANDOFF → screens → source.

## Tech Stack

- **Framework**: Next.js 16 (App Router) + React 19, TypeScript
- **Styling**: plain CSS only (`src/app/globals.css`, design tokens = HANDOFF §2, style B).
  **Tailwind removed** (no `tailwind.config.js`, no `postcss.config.js`).
- **Font**: **Onest** (400/500/600 via variable wght), self-hosted woff2 latin + cyrillic
  in `public/fonts/` (from `@fontsource-variable/onest`, OFL 1.1). `next/font/google` is banned.
- **State**: client-only localStorage lists `sps_request` / `sps_compare`
  (`src/lib/store/spsLists.ts`, memory fallback when storage is blocked).
- **Validation**: Zod (leads API) · **Catalog data**: static JSON (public site stays static).
- **Database (Stage 7+, user decision 2026-10-18)**: PostgreSQL (Neon/Supabase) via Drizzle ORM
  (`postgres` driver), only for leads + admin panel + rate limit. `DATABASE_URL` optional in dev
  (site falls back to Telegram-only leads). Tests use PGlite (`@electric-sql/pglite`).
- **Deploy target**: Hetzner + Coolify (Nixpacks, Traefik); Vercel was retired 2026-11-23.

## Folder Structure

```
data/models-2027.json        # GENERATED catalog (216 models, 7 sections); do not hand-edit
data/catalog3d-2027.json     # GENERATED from public/3d/*/index.html (206 products: code, RU name, size, depth, renders)
data/moved-2027.json         # GENERATED: merged/retired old models -> build_redirects_2027.py makes 301s
data/image-jobs-2027.json    # GENERATED source→webp job list
docs/data-questions.md       # GENERATED business question list (nulls live here)
docs/design-handoff/         # HANDOFF.md, PROMPT.md, screens/, source/, images/, data-sources/
scripts/extract/             # build_models_2027.py, build_images_2027.py, build_3d_catalog_2027.py (python3 + ImageMagick)
media-src/live/              # LIVE product photos `<KOD>[-qolip|-plitka|-sahna].jpg` (README.md) — highest image priority
.github/workflows/live-photos.yml  # on push to media-src/live/**: photos:import + commit back to the same branch
scripts/validate-models-2027.mjs   # XATO (exit 1) / OGOH (business-pending) split
src/app/[lang]/              # public site, locale-prefixed (uz, ru, en)
src/app/api/leads|health|track  # the ONLY /api route handlers (test-enforced); track = visit beacon
src/app/media/[file]         # admin-uploaded images from DB (/media/{sha}.webp, immutable cache)
src/data/site.generated.ts   # build-time snapshot from DB (scripts/export-snapshot.mjs); MUST be `null` in git
scripts/export-snapshot.mjs  # runs first in `npm run build`: DB → published products/sections/settings
scripts/catalog-import.ts    # one-off: data/models-2027.json + data/termopanel-2027.json → DB
data/termopanel-2027.json    # GENERATED from xlsx sheet 6 (scripts/extract/build_termopanel_2027.py)
src/app/admin/               # admin panel (login, dashboard, leads CRM, CSV, users, analytics, SEO, content CMS) — noindex
src/app/admin/seo|content|analytics/  # SEO center (meta/H1/noindex, 301, IndexNow, health), text CMS, API reports
src/server/reports/          # Google (JWT RS256: Search Console, GA4), Yandex (Metrica, Webmaster), IndexNow clients
src/data/redirects.generated.json  # admin 301s, written by export-snapshot; MUST be `[]` in git
src/app/indexnow-key.txt/    # IndexNow key file (static, from admin setting `indexnow_key`)
src/server/                  # DB layer: db/schema.ts, db/client.ts, leads.ts, auth.ts, session.ts (Next glue)
drizzle/                     # GENERATED SQL migrations (`npm run db:generate`), applied by `npm run db:migrate`
vercel.json                  # buildCommand: `npm run db:migrate:deploy && npm run build` (overrides the dashboard)
.nvmrc                       # Node version pin (also package.json `engines`, CI's node-version-file)
docs/topshirish/             # HANDOVER package (uz): admin guide, launch checklist (Coolify), quality report, access list (no secrets)
src/lib/patterns.ts          # mold line-ornament backgrounds: PATTERNS, sectionPattern(), patternStyle() → `.pat` CSS mask
docs/ADMIN.md                # admin setup (Neon/Supabase, migrate, first admin) + security notes
docs/ROADMAP-2027.md         # gap analysis + stages 7–12
src/components/site/         # new layer: SiteHeader, HeaderClient, SiteFooter, LangSwitch, icons, MotionLayer
src/lib/siteContent.ts       # admin numbers/contacts → `{years}` `{countries}` `{contactLine}`… tokens in getPages()
src/lib/integrations.ts      # admin settings fields (integrations, contacts, stats) + validation regexes
scripts/3d/sahna/            # "natija" sahnasini 3D modeldan render (three.js + HDRI): run.mjs, glb.js, kerb.js — README.md
scripts/3d/build-tering.mjs  # QR 3D sahifalariga "Соберите сами" tabi: bundle + sahifalarni yangilash (`npm run 3d:tering`)
scripts/3d/tering/builder.js # o'sha rejim manbasi (three.js, terilgan.glb dan slotlar); glb-layout.mjs — ko'tarilgan plitka teshigi
public/3d/assets/tering-<hash>.js  # GENERATED bundle (three 0.186.1 + builder, ~162 KB gzip), faqat tab ochilganda import qilinadi
public/admin-ai/             # onnxruntime-web + u2netp.onnx (16 MB) — admin-only browser background removal
src/dictionaries/ui/{uz,ru,en}.ts   # UI copy for the new layer (uz = type source)
src/dictionaries/pagesServer/      # server-only page copy: `seo` (tag/export landings) + `privacy` → getSitePages()
src/lib/catalog2027.ts       # synchronous catalog access + derived filter fields + calculator
src/lib/contacts2027.ts      # contacts per HANDOFF §1 (single source for new layer)
src/lib/store/spsLists.ts    # request list + compare list (localStorage)
src/lib/ui.ts                # getUi(lang), pluralModels(), formatNumber()
src/instrumentation.ts       # server start: rasm keshini isitish -> src/server/imageWarmup.ts (IMAGE_WARMUP=0 o'chiradi)
src/lib/seo.ts               # metadata + hreflang + JSON-LD builders (uz/ru/en, no price)
src/app/sitemap.ts           # 1110 URLs (2026-11-24): molds (6 fixed + sections + tags + 8 export + models WITH an image) + ready products (`/ready`), × 3 langs
src/lib/seoPages.ts          # SEO landing logic: TAG_DEFS (MIN_TAG_MODELS=6), EXPORT_COUNTRIES (9)
src/components/seo2028/SeoBlocks.tsx  # TagChips, CountriesStrip, PavingGuide (server components)
src/app/robots.ts            # allow all; disallow /api/, /*/compare, /*/request
src/components/site/JsonLd.tsx     # server-only <script type="application/ld+json"> renderer
src/server/testimonials.ts  # customer reviews admin CRUD (list/save/delete), "trust signals" prep (3.3)
src/app/admin/testimonials/ # admin "Sharhlar" page + TestimonialForm.tsx + actions.ts
src/lib/testimonials2027.ts # getTestimonials() (snapshot, empty-safe) + lang fallback + aggregateRating()
src/lib/video2027.ts        # factory_video_url setting → safe YouTube/Vimeo embed URL (ID-only, never raw src)
src/components/site/Testimonials.tsx  # home-page reviews section, renders null when empty
src/components/site/FactoryVideo.tsx  # production-page video embed, renders null when unset
scripts/redirects-2027.json  # GENERATED 301 map (499 entries, incl. 63 moved/retired 2027 models) — read by next.config.js
scripts/extract/build_redirects_2027.py  # generator: legacy catalog × models-2027 name match
scripts/lib/routes.mjs       # audit routes (AUDIT_ROUTES) + screenshot plan (SHOT_PLAN) + viewports
scripts/lib/dom-rules.mjs    # the SEO/DOM rule set itself (unit-tested by tests/audits2027.test.js)
scripts/audit-seo-dom.mjs    # jsdom audit: meta, hreflang, headings, links, forms, JSON-LD, weight
scripts/audit-a11y.mjs       # axe-core (WCAG 2.1 AA) audit over the same routes
scripts/visual/compare-screens.mjs  # Playwright: 390/1440/360 shots + overflow + tap targets + pixelmatch
scripts/visual/lighthouse.mjs       # Lighthouse CLI runner with HANDOFF §7 budgets
.github/workflows/checks.yml        # CI: gates + audits + Playwright shots + Lighthouse (artifacts)
docs/audits/                 # GENERATED reports (seo-dom-*, a11y-*, visual-*, lighthouse-*)
docs/checks.md               # how to verify HANDOFF §7 acceptance criteria (what runs where)
docs/unresolved-questions.md # open business questions + accepted deviations with reasons
docs/legacy/                 # archive of the deleted 2026 data (catalog-2026.json, molds-2026.json)
tests/helpers/load-alias.mjs # runs `@/`-aliased TS in Node (writes .tmp-tests/<pid>/, gitignored)
screens-actual/              # GENERATED screenshots from `npm run shots` (gitignored)
media-src/                   # SOURCE photos the image pipeline reads (factory/, studio/, pdf/ — 86 MB)
media-src/studio-2026/       # 44 archived 2026 studio JPGs (mold + quyma) for jobs that say public/catalog/2026/
media-src/clean/             # bg-removal masks (PNG) + manifest.json — committed, see images:bg
public/catalog/2027/         # generated WebP (scene 1400/720w, mold/tile 1200w)
public/catalog/pdf/          # PDF catalog (2026, uz) — header download link
public/fonts/                # onest-latin/cyrillic-wght-normal.woff2
```

The old 2026 layer was **deleted in Stage 5**: `src/components/{layout,catalog,product,
projects,ui,lead}`, `src/lib/{catalog/*,constants,hooks,blogContent,faq,slug,utils}`,
the old stores, `src/dictionaries/{uz,ru}.json`, the routes
`[lang]/{about,blog,projects,wishlist,search,returns,delivery-payment,how-to-order,terms,product}`,
`src/app/catalog-preview`, `scripts/{build-static-catalog.js,build-media.py,static/}`,
`data/{content-2026,category-seo-2026}.json`, `public/{catalog/2026,media,search-index.json,manifest.json}`.
Everything a visitor could still hit is answered by a 301 (`scripts/redirects-2027.json`).
`src/components/layout/` keeps only `HtmlLangSync.tsx` and `SWCleanup.tsx` (both still used).

## Routes (redesign 2027, HANDOFF §4)

| Page | Route |
|---|---|
| Home | `/{lang}` |
| Catalog / section | `/{lang}/catalog`, `/{lang}/catalog/{section}` |
| Model | `/{lang}/catalog/{section}/{slug}` |
| Ready products (zayafka only) | `/{lang}/ready`, `/{lang}/ready/{section}`, `/{lang}/ready/{section}/{slug}` (indexed + in sitemap; product `<title>` via `readySeoTitle()` adds the type when the name lacks it) |
| Compare | `/{lang}/compare` |
| Request list | `/{lang}/request` |
| Wholesale & partners | `/{lang}/partners` |
| Production & export | `/{lang}/production` (`#eksport`) |
| Contact | `/{lang}/contact` |
| Privacy | `/{lang}/privacy` |
| Tag landing (SEO) | `/{lang}/catalog/{section}/tag/{tag}` (only tags with ≥ 6 models) |
| Export country (SEO) | `/{lang}/export/{country}` (9 countries, `EXPORT_COUNTRIES`) |
| AI summary | `/llms.txt` (static, built from dictionaries) |
| 404 | `not-found` (root + `[lang]`) |
| Sitemap / robots | `/sitemap.xml` (rewrite → `/sitemap`), `/robots.txt` |

Section slugs: `paving|facade|thermal-panels|facade-decor|fence|decor|bench` → data sections
`trotuar|fasad|termopanel|fasad_dekor|zabor|dekor|skameyka` (mapping lives in `SECTION_SLUGS`; static
`DEFAULT_SECTIONS` in `catalog2027.ts` mirrors the admin DB `DEFAULT_SECTIONS` in `src/server/catalog.ts`).
**Every catalog link must go through `SECTION_SLUGS`** — the uz section name is not a
route (`/uz/catalog/trotuar` 404s); `tests/platform.test.js` test 11 enforces it.

`/compare` and `/request` are `noindex` (user-state pages) and are absent from the
sitemap; a section with zero models keeps its route but is left out of the sitemap — thin
content should not be indexed (since 2026-11-12 all 7 sections have models).

## Business Rules (never break)

0. **Two directions (decision 2026-11-17)**: *Qoliplar* (molds, `/catalog`) and *Tayyor mahsulotlar* (ready products, `/ready`). Home shows two big panels. Ready products are also **zayafka only, no prices**. Since 2026-11-24 `/ready` has 95 products: 80 facade items of the printed "FASAD MAHSULOT" catalog (9 sections), 6 bench sides, 9 euro fences. `/ready` links its own PDF (`fasad-mahsulot`), molds keep the mold catalogs.

1. **No prices, no cart, no checkout.** Only "zayafka". Terms: "Zayafka",
   "Zayafka qoldirish", "Zayafka ro'yxati", "Ulgurji va hamkorlik".
2. **The word "yaratish" (any form) is banned in Uzbek copy** — use "ishlab chiqarilgan".
   Enforced by `tests/models2027.test.js` and `tests/foundation2027.test.js`.
3. Approved numbers only: 20 yil tajriba, 18 000 m²/oy, 740+ obyekt, 9 eksport davlati (2026-12-01: + Afg‘oniston; admin → Sozlamalar qiymati ustun),
   catalog counts from `data/models-2027.json` (never hardcode 152 in UI).
4. Business-pending values are **never shown as `[...]` on the site** (decision 2026-10-18,
   UI audit: they made the site look fake). Use honest neutral copy ("Menejer bilan
   kelishiladi" / "По договорённости" / "By agreement") or omit the row; keep the open
   question in `docs/data-questions.md` / `docs/unresolved-questions.md`.
   `tests/pages2027.test.js` test 5 fails on any visible `[PLACEHOLDER]`.
5. Languages uz (default) / ru / en; RU model names Cyrillic, codes identical everywhere.
6. Mobile-first: 390 px matches `screens/mobile` first, then desktop 1440 px.
7. Secrets only via env: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`.
8. **No price anywhere — including structured data.** `jsonLdProduct()` emits an `Offer`
   without `price`/`priceSpecification` (`itemOffered: Service`, `priceCurrency: UZS`);
   `tests/seo2027.test.js` test 9 fails if a price field ever appears.

## Data Pipeline

```bash
npm run models:build   # xlsx (+2026 images) -> data/models-2027.json + image jobs + questions
npm run models:images  # ImageMagick -> public/catalog/2027/*.webp, prunes failed refs to null
npm run models:check   # validator: XATO exit 1, OGOH = business-pending
npm run redirects:build # regenerate scripts/redirects-2027.json from docs/legacy/catalog-2026.json
npm run images:variants # sharp: container-ratio crops (1:1/4:3/16:9) -> public/images/site/*-<ratio>.webp
npm run images:bg      # LOCAL rembg (isnet-general-use) -> media-src/clean/*.png masks + transparent mold/tile WebP
npm run catalog3d:build # public/3d/*/index.html -> data/catalog3d-2027.json (run when a 3D package is added)
npm run 3d:tering      # QR 3D sahifalari: "Соберите сами" bundle + 91 trotuar sahifasi (`-- --check` = faqat tekshirish)
npm run photos:import  # media-src/live/* -> models:build + images:bg (live only) + models:images + redirects + check
```

**Image priority (2026-11-12)**: live photo (`media-src/live/`) → 2026 studio → sheet-5 DSC → **3D render**
(`public/3d/<id>/qolip_tik.jpg` → mold cutout, `r_04`/`r_05` → scene). Render files are named `*-3d.webp`
(`-mold-a-3d.webp`, `-scene-3d.webp`, `-scene-sm-3d.webp`); `isRenderImage()` labels them "3D vizualizatsiya"
in the model gallery — no extra data field, and a live photo (named `-mold-a.webp`) drops the label by itself.
`build_images_2027.py` refuses a mask whose `manifest.json` `src` differs from the job's source (stale mask after a
source swap) and writes the image with its background instead — run `npm run images:bg` then.
`thumb.jpg` in a 3D package is a normal map — never an image source. `MODEL3D` (`model3d.generated.ts`) is now
written by `build_models_2027.py` (paving map from PR #42 preserved + every non-paving 3D product).

**Background removal (mold/tile cutouts).** Every `*-mold-*.webp` / `*-tile-*.webp` is a
transparent square WebP (object trimmed, centred, 7% padding, 1200px, q82, alpha eroded 1px +
feathered). The masks live in `media-src/clean/<dst-name>.png` (+ `manifest.json`: method,
status, notes) and are **committed**, so `npm run models:images` rebuilds the cutouts with
ImageMagick only — rembg is needed only to regenerate a mask
(`pip install --user rembg onnxruntime`; models download from GitHub releases, nothing is
uploaded anywhere). Shared code: `scripts/extract/cutout_2027.py`. Per-file tweaks go in
`OVERRIDES` in `remove_bg_2027.py`; the 22 yellow-board 2026 studio molds use a colour key
(isnet keeps the yellow board). `*-scene*.webp` and `public/images/site` keep their
backgrounds. Image jobs whose `src` still says `public/catalog/2026/...` resolve to the
archived copies in `media-src/studio-2026/` (`resolve_src()`); a job with no source but an
existing WebP (the 2026 `-env` scenes) is kept, not nulled. Report:
`docs/audits/bg-removal-2026-10-18.md` (contact sheets: `npm run images:bg -- --compose --sheets` -> `docs/audits/bg-removal/*.jpg`, gitignored).

## Visuals & measurement (Stage 6)

```bash
npm run shots          # Playwright: 28 screen @390/1440 + 360px scroll check -> screens-actual/ + docs/audits/visual-*.md
npm run lighthouse     # 8 targets x {mobile,desktop}, 3 runs each, MEDIAN -> docs/audits/lighthouse-*.md
```

- `SHOTS_MAX_TOTAL_MS` / `SHOTS_MAX_SHOT_MS` cap the shots step (a hung page must
  not stall CI); `LH_RUNS` changes repeats (median-of-3 because single CI runs
  swing ±10 points). CI uses `LH_RUNS=1` on pull requests (fast) and 3 on pushes to `main`. Both scripts exit 0 with a hint when no Chromium exists
  (agent sandbox) — real numbers come from CI or a machine with Chrome.
- **Playwright viewports**: `width/height` must live inside a `viewport` object
  (`VIEWPORTS` in `scripts/lib/routes.mjs`); flat options are silently ignored
  and every "mobile" shot becomes 1280×720. Width assertions run only after
  `goto` — on `about:blank` mobile emulation reports 980px (no meta viewport).
- **Pre-installed Chromium** (cloud sandbox: `/opt/pw-browsers/chromium-*/chrome-linux/chrome`)
  that does not match the Playwright version: `PW_CHROMIUM_PATH=<path> npm run shots`.
- **Restart the server after every `npm run build`**: a running `next start`
  keeps serving the previous build and probes/audits then measure stale HTML.
- Pixel diffs vs `screens/` are directional (mock content, JPG refs, DPR);
  hard gates are: no horizontal scroll (390/1440/360) and interactive states
  opening (menu, filter sheet, quick-lead). Methodology: `docs/unresolved-questions.md` §C.

`npm run build` = `models:check` + `next build` (the old `build-static-catalog.js --check`
step is gone with the 2026 layer). `public/catalog/2026` (18 MB of served JPGs) was
deleted in Stage 5; the **source** photos the pipeline reads live in `media-src/`
(tracked: `factory/` 37 MB, `studio/` 3.4 MB, `pdf/` 46 MB) — `build_images_2027.py`
takes its inputs from there, so `npm run models:images` stays reproducible from a clean
checkout. What is still missing from the repo are the 2027 assets listed in
`docs/data-questions.md` (final catalog PDFs and the render archives).

Missing sources (ask business, see `docs/data-questions.md`): `SPS_katalog_A.pdf`
(+ `_RU`, `_EN`) and live product photos (`media-src/live/`). Since 2026-11-12 the product list,
RU names, sizes and depths of all non-paving sections come from the 3D packages (`public/3d`),
and images missing elsewhere are 3D renders (`*-3d.webp`). Paving RU/EN names are still `null`
(UI transliterates).

## Environment Variables

Required for lead delivery: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`.
Canonical domain: **`https://spsplast.uz`** (decision 2026-11-17: official domain; previously `spsplast.com`,
decision 2026-11-01, `docs/SEO-2028-RU.md` §0 — a `.uz` ccTLD geo-targets Uzbekistan, so RU/KZ rankings rely on hreflang).
It is the `SITE_URL` default; `spsplast.com`, `sps.uz` and all `www.*` 301 to it (`next.config.js`).
Hosting: Hetzner + Coolify (Nixpacks, port 3000) with `sps-postgres`; Vercel project `spsplast` was deleted (2026-11-23).
Prod analytics (2026-11-23, Coolify env, build-time → needs Redeploy to change): GA4 `G-9EMS6FEXHF`, Metrica `114622159`,
Webmaster verification meta set (Owner verified). Hetzner firewall `coolify-fw` no longer opens Postgres 5432 — `DATABASE_URL`
uses the internal Docker host. Yandex Webmaster's sitemap tool was read-only that day; Yandex reads `Sitemap:` from `robots.txt`.
Admin accounts: `npm run admin:create -- --email E --name "Ism" --role admin` in the Coolify app terminal (prints a temporary password; the user changes it on "Profil").
Forgotten password: `npm run admin:reset -- --email E` in the same terminal.
Optional, env-gated: `NEXT_PUBLIC_SITE_URL`, `NEXT_PUBLIC_GTM_ID`,
`NEXT_PUBLIC_GA_MEASUREMENT_ID`, `NEXT_PUBLIC_YANDEX_METRICA_ID`, `NEXT_PUBLIC_YANDEX_VERIFICATION` (Webmaster meta-teg, build-time), `NEXT_PUBLIC_META_PIXEL_ID`.
`IMAGE_WARMUP=0` turns off the start-up image cache warm-up.
`DATABASE_URL` (Postgres) is required in production for lead storage and `/admin`; see `docs/ADMIN.md`.

## Known Pitfalls

- **Audit 2026-11-02 fixes (`tests/auditFixes2611.test.js`)** — keep them:
  - `/api/leads` returns **503 `not_delivered`** in production when neither the DB nor Telegram took the
    lead (never a silent `ok`); forms then show call/Telegram/WhatsApp buttons (`LeadFeedback.tsx`).
    Telegram/DB/deploy-hook calls have timeouts.
  - Phones: `normalizePhone(input, dial?)` — `8 701…` → `+7`, local `0…` only with the form's country
    code (`dial`, sent by PartnersForm/export pages). Known codes are length-checked.
  - Lead forms are `noValidate` + `checkLead()` (our own uz/ru/en messages, not the browser's), success
    blocks get focus + scroll (`useRevealOnShow`).
  - **No `[lang]/loading.tsx`**: on static pages it streamed every page as a skeleton inside `<main>` with
    the real H1 in a hidden `<div>`. `audit:seo` now fails if the H1 is outside `<main>` or under `[hidden]`.
  - Catalog `<title>`s come from `src/lib/seoTitles.ts` + `getUi().seo.sectionMolds/modelMold`
    ("Формы для тротуарной плитки …", "… qoliplari", "… molds"), ≤ 53 chars before " · SPS Plast".
  - Admin 301 sources must not contain `( ) * + ? :` (path-to-regexp), and `/*`, `/{lang}/*` are refused;
    `export-snapshot.mjs` drops unsafe rows again at build time (`safeRedirect`).
  - Deps: next 15.5.28+, zod 4, drizzle-orm 0.45+, `overrides.postcss`; CI runs
    `npm audit --omit=dev --audit-level=high`, Dependabot is weekly.
- **Audit 2026-11-02, stage 2 (`tests/auditStage2.test.js`, `tests/leadsE2E.test.js`)** — keep them:
  - **`getPages()` vs `getSitePages()`**: `pages/{lang}.ts` is shipped to the browser by client components
    (ModelClient, RequestClient, CompareClient, PartnersForm). SEO-landing copy (`seo`) and `privacy` live in
    `src/dictionaries/pagesServer/` and are read only via `getSitePages()` (server). Never import `pagesServer` in
    a `'use client'` file. CMS keys stay `pages.seo.*` / `pages.privacy.*`. This split saved ~7 KB gzip per page.
  - Models **without any image** are `noindex, follow` and absent from the sitemap (`autoNoindex` in `sitePaths.ts`);
    they come back automatically once an image is published. The model page then shows a "WhatsApp'da so'rash" CTA.
  - Model tab panels are always rendered (`hidden` when inactive) so tab/FAQ copy is in the SSR HTML;
    `[role='tabpanel'][hidden]` has `display:none !important`. Section pages end with `ModelIndex` (all models).
  - Search matches the **displayed** names too (`modelName(m,'ru'|'en')`, ё→е): `/ru/catalog?q=монако`.
  - WhatsApp: hero + footer links, mobile floating `.wa-fab` (inside `<footer>` for the `region` landmark rule,
    hidden on model pages where `.mbar` has its own WA button with the model name).
  - Telegram message is built in `src/server/leadMessage.ts` (route + admin "qayta yuborish"). Rate-limit keys store an
    HMAC of the IP (`src/server/privacy.ts`, `IP_HASH_SECRET`), rows older than 24 h are purged; admins can anonymize a lead.
  - Admin uploads are shrunk in the browser to ≤ 3.5 MB WebP (`shrinkImage.ts`, Vercel 4.5 MB body limit).
  - Publishing: on Vercel Production with `DATABASE_URL` the snapshot is required (`SNAPSHOT_REQUIRED=0` to opt out);
    optional `VERCEL_API_TOKEN` + `VERCEL_PROJECT_ID` show the last deploy state; a published product's slug/section
    change auto-creates 3 × 301 (`redirectMovedProduct`).
  - JSON-LD Organization/WebSite are in `[lang]/layout.tsx` (localized description/address from `CONTACTS_2027`).
  - CI: `defaults.run.shell: bash` (pipefail); audit/shots steps continue for the report, the last step fails the job.
  - Only real SPS images: the port/container stock photos were deleted (export map + mold photo instead).

- **Audit 2026-11-02, stage 3 (`tests/auditStage3.test.js`)** — keep them:
  - **CSP**: `next.config.js` sets a site-wide CSP (prod only) with `'unsafe-inline'` for script/style
    (pages are statically prerendered — no per-request nonce is possible there) but a real allowlist for
    `connect-src`/`img-src`/`script-src` (only the analytics hosts actually used) plus `object-src 'none'`,
    `base-uri 'self'`, `form-action 'self'`, `frame-ancestors 'none'`. **`/admin` REPLACES this entirely**
    (verified live: only one `Content-Security-Policy` header reaches the browser there) with a stricter,
    self-contained, nonce-based policy from `src/middleware.ts` (`script-src 'self' 'nonce-x' 'strict-dynamic'`,
    no `'unsafe-inline'` for scripts — admin has zero hand-written `<script>`, only Next's own hydration
    scripts, which Next auto-nonces when it sees the nonce in the *request* header, not just the response).
    Don't assume the two CSPs merge — if you touch either, re-verify with a real browser (zero console/CSP
    errors) that admin pages still hydrate, since a nonce-wiring mistake silently breaks every admin form.
  - `/api/leads` and `/api/track` reject cross-site writes via `src/lib/requestGuard.ts`'s `isCrossOrigin()`
    (Origin vs. Host, not a hardcoded domain — works on Preview/localhost too) and read the body through
    `readLimitedText()` (a real streamed byte cap, not a `Content-Length` check) instead of `req.json()`
    directly; `/api/leads` also requires `Content-Type: application/json` (blocks the classic `text/plain`
    CORS-preflight-bypass trick). Honeypot/validation behavior is unchanged.
  - `/api/health`'s detailed body (Telegram/DB/analytics config, error text) is gated behind an optional
    `HEALTH_CHECK_TOKEN` (`Authorization: Bearer` or `?token=`); unset (default) keeps today's open behavior.
    The admin Settings page link appends the token server-side when configured. Uptime monitors only need
    `status` + the HTTP code, both still returned without a token.
  - Admin login rate-limits by **IP and by e-mail** (`ipKey('login_email', normalizeEmail(...))`), so a
    botnet can't brute-force one account by rotating IPs — the IP limit alone didn't stop that.

- **Audit 2026-11-02, stage 3.2 (mobile & a11y)** — keep them:
  - **`[lang]` catch-all for truly unmatched paths** (`src/app/[lang]/[...slug]/page.tsx` +
    co-located `not-found.tsx`): without it, a path matching no file segment at all (e.g.
    `/ru/xato-manzil`) skipped `[lang]/layout.tsx` entirely and fell to the root
    `src/app/not-found.tsx` — always Uzbek, wrong status metadata, outside the `[lang]` tree.
    **Must have `generateStaticParams` returning `[]` AND `dynamicParams = false`** — with the
    default (`dynamicParams: true`, no static params), this sibling dynamic segment breaks the
    SSR of *other*, already-correct dynamic 404s elsewhere under `[lang]` (e.g.
    `catalog/[section]/[slug]`'s own not-found lost `<head>`/`h1`/`<main>` — confirmed by a clean
    before/after rebuild, not a caching artifact). Has its own `generateMetadata` (noindex, per-lang
    title/description) so `tests/seo2027.test.js` test 12's `pageMetadata(` scan passes.
  - **404 language — FIXED 2026-11-12**: with `dynamicParams = false` Next answers EVERY unknown URL
    (`/ru/xato-yol`, `/en/catalog/paving/nope`) with the single prebuilt ROOT `app/not-found.tsx` (verified with curl —
    `[lang]/not-found.tsx` is effectively unused; it now just re-exports the root one). The root 404 renders
    `SiteHeader` + `NotFoundBody` + `SiteFooter` for all 3 languages on the server and the client
    `NotFoundLangPick` picks one from `window.location.pathname` (`useSyncExternalStore`, server snapshot `uz`) and
    sets `<html lang>`. `useParams()`/`usePathname()` do NOT work in this render path — don't go back to them.
  - **`dom-rules.mjs`'s ru/en "o'zbekcha matn qolgan" description check now skips `expect.status
    === 404`** too (same reasoning as the existing description-length exemption just above it):
    a 404 page's inherited fallback description isn't SERP-relevant since it's `noindex`.
  - Mobile header/pdp/`.mbar` spacing trimmed (`.hd-logo` 60→52px, `.hd-search`/`.hd-tabs` padding,
    `.pd-sec`/`.pdp` gaps, `.mbar` padding/button height) so the model page H1 clears the sticky
    bottom bar at 390×844 (measured via Playwright `boundingBox()`, not guessed) — the gallery-
    before-H1 order itself is the approved design, only the whitespace around it was too generous.
  - Mobile menu (`HeaderClient.tsx`) has a Tab/Shift+Tab focus trap inside `#sps-mobile-menu` while
    open (axe needs a real browser for this, not `audit-a11y.mjs`'s jsdom pass).

- **Audit 2026-11-02, stage 3.3 (trust signals, `tests/testimonials2027.test.js`)** — keep them:
  - **Technical preparation only** — no fake reviews/photos were invented. Built: `testimonials` table
    (migration `0003`) + admin CRUD (`/admin/testimonials`) + `factory_video_url` setting (admin →
    Sozlamalar → "Ishonch dalillari"). Both are **empty-safe**: 0 testimonials or no video URL means
    the corresponding component (`Testimonials.tsx`/`FactoryVideo.tsx`) returns `null` — nothing fake
    ever renders, consistent with Business Rule 4. Remaining asks (project photos, certificates,
    concrete min-order/timeline/payment ranges) are pure business content with no code blocker —
    tracked in `docs/unresolved-questions.md` §1.13–1.16.
  - `src/lib/testimonials2027.ts`'s `getTestimonials()` reads `siteSnapshot?.testimonials ?? []` —
    never throws when `DATABASE_URL` is unset (same empty-safe pattern as `catalog2027.ts`).
  - `jsonLdOrganization()` takes an optional 3rd `rating` param (`AggregateRating`, computed from
    testimonials that have a `rating`) — only emitted when at least one testimonial has a rating,
    so an unrated review doesn't silently count toward a fake average.
  - **Video embed never renders an admin-supplied URL as a raw iframe `src`.** `video2027.ts`
    extracts the YouTube/Vimeo video ID via regex and rebuilds a known-shape `/embed/` URL — so even
    a compromised admin account can't point the iframe at an arbitrary origin. CSP `frame-src` in
    `next.config.js` only allows `youtube.com`/`player.vimeo.com` (plus the existing GTM host).
  - Caught during review, not after: a hidden input named `id` in `TestimonialForm.tsx` (the exact
    `form.id`-collision bug already documented below under "Admin forms") — renamed to
    `testimonialId` before it ever shipped.
  - New admin section follows the existing small-CRUD template exactly (`src/app/admin/products/
    sections/{page.tsx,SectionForm.tsx}`): `tests/admin2027.test.js` test 12's generic `requireUser()`
    scan covers it with no test changes needed.
  - No HANDOFF design exists for a reviews/video section (new functionality, not in the approved
    package) — intentionally built with existing tokens/classes only (`.sec`, `.sps-eyebrow`, `.h1`),
    no bespoke CSS, so it doesn't invent unapproved visual language; a future design pass can refine it.

- **Audit 2026-11-02, stage 3.4 (JS size, `tests/speed2027.test.js`)** — keep them:
  - `src/lib/pages.ts`/`src/lib/ui.ts` unconditionally import **all 3 locale dictionaries** at module
    top level. Four client components (`ModelClient`, `CompareClient`, `RequestClient`,
    `PartnersForm`) used to call `getPages(lang)`/`getUi(lang)` themselves, which shipped **all 3
    languages'** `pages.ts`/`ui.ts` modules (not just the one rendered) into their browser bundle on
    every page. Fixed by having the **server parent** (`page.tsx`, which already needs the dictionary
    for metadata/SSR anyway) resolve it once and pass only the needed sections down as props —
    `Pick<PagesDictionary, 'model' | 'partners'>` etc., never the whole `p`. Measured ~15-20 KB
    (raw, per Next's own "First Load JS") off `/catalog/[section]/[slug]`, `/compare`, `/request`,
    `/partners`. `tests/speed2027.test.js` guards both the `getPages(`/`getUi(` call sites and (see
    next bullet) the function-field hazard, so this doesn't silently regress.
  - **A dictionary function field crashes the production build, not just lint/typecheck**, the moment
    it's passed as a prop to a Client Component: *"Functions cannot be passed directly to Client
    Components"* — `next build`'s static export step fails with no warning beforehand. Several
    `pages/{uz,ru,en}.ts` fields were plain JS functions (`home.h1(n)`, `model.photoAskMessage(label)`,
    `compare.subtitle(n, diff)`, `compare.setValue(n, letters)`, `request.approx(n)`) for the exact
    reason template literals are normally reached for — a value that depends on an argument known
    only at render time. Converted to **plain data** instead: `{label}`/`{n}` string templates
    (`.replace('{label}', ...)`) for args known server-side (`photoAskMessageTemplate`,
    `waAboutTemplate`, `approxTemplate`), or `{one, few, many}` plural-form objects
    (`subtitleForms`) for args that are genuinely client-dynamic (list length), resolved via the new
    dictionary-free `pluralCategory(lang, n, forms)` in `src/lib/i18n.ts` (same `Intl.PluralRules`
    logic as `pluralModels`, minus the `getUi()` call so it doesn't reintroduce the bundle problem it's
    fixing). `compare.setValue` had no actual translatable content at all (identical in uz/ru/en) —
    just inlined as plain formatting in `CompareClient.tsx`, removed from the dictionary entirely.
    `home.h1`/`home.seoTitle` are still functions (fine — `getPages()` is never passed to a client
    component from the home page).
  - **Done 2026-11-23 differently** (see "JS hajmi 2026-11-23" below): instead of trimming, client files no longer
    import the catalog at all. Original note: "katalog ma'lumotini kartochkaga keraklisigacha qisqartirish" (trim
    catalog data to what the card needs) from the same audit item. Investigated: `Model` (
    `catalog2027.ts`) is already fairly lean (no FAQ/long text — that's dictionary-side, per-model
    `name`/`subtitle` carry all 3 locales but are short strings) — lower value, higher risk than the
    dictionary fix above, deferred rather than rushed. Real Lighthouse/LCP numbers are still
    unavailable here (`npm run lighthouse` needs a real browser + reachable network; even with the
    sandbox's pre-installed Chromium pointed at via `CHROME_PATH`, it did not complete in this
    environment) — CI or a real machine is the source of truth, per `docs/checks.md`.

- **Audit 2026-11-02, stage 3.6 (repo/docs hygiene)**:
  - `README.md`/`docs/ARCHITECTURE.md`/`docs/DEPLOYMENT.md`/`docs/SECURITY.md` described the
    **pre-redesign (2026, "backendsiz") architecture** — no database, Tailwind, Zustand, a `/blog`
    and `/product/` that no longer exist. Rewritten to match the current redesign (2027 storefront
    + Stage 7–11 admin/Postgres), pointing to `CLAUDE.md` as the detailed, actively-maintained
    source of truth rather than duplicating it. The other `docs/*-2026.md`/`MADANI-RAQOBAT-AUDITI.md`
    style files are left alone — they're genuinely historical (self-dated planning/decision logs,
    not "current state" docs), unlike these four which claimed to describe *now*.
  - **Node version pinned**: `.nvmrc` (`22.6.0`) + `package.json` `engines.node` (`>=22.6.0`) +
    CI's `actions/setup-node` now reads `node-version-file: .nvmrc` instead of a hardcoded `22` —
    one source of truth. `--experimental-strip-types` (used by `npm test` and several scripts)
    needs Node ≥ 22.6; nothing enforced that version anywhere before.
  - Removed `sps-design-handoff.zip` (8.8 MB) from the working tree — dead weight: it's the
    original zip of what's already fully extracted into `docs/design-handoff/` (9.7 MB), and
    nothing in the build/scripts ever reads the zip itself.
  - **`.git` is ~485 MB — investigated, not rewritten.** The large blobs still in the *current*
    tree (`media-src/pdf/*.pdf` ~46 MB, `public/catalog/pdf/*.pdf` ~15 MB, `public/admin-ai/*.wasm`+
    `*.onnx` ~15 MB) are all legitimate, documented, currently-used assets (source PDFs the extract
    pipeline reads, the public catalog download, the admin background-removal model) — nothing to
    remove there. The bulk of the 485 MB is **historical**: blobs from files already deleted from
    HEAD (a stray ~20 MB binary, dozens of ~3 MB auto-named `Изображение*` images from an old
    import, superseded by the Stage 5 "old 2026 layer deleted" cleanup) that `git rm` never
    shrinks — only a history rewrite (`git filter-repo`/BFG) does, which needs a force-push and
    breaks every existing clone/fork. That's a hard-to-reverse, shared-history-affecting call for
    the user/team to make deliberately, not something to do unilaterally mid-audit; left open.

- **Audit 2026-11-02, stage 3.5 (international signals)** — keep them:
  - **`x-default` hreflang is now `/ru`, not `/uz`** (`hreflang()` in `src/lib/seo.ts`, enforced
    by `scripts/lib/dom-rules.mjs`'s hreflang check and `tests/seo2027.test.js`/`platform.test.js`).
    A visitor whose browser is in Kazakh, Georgian, or another CIS language that doesn't match
    uz/ru/en falls to `x-default` — Russian is usually understood far better than Uzbek in those
    markets. `src/middleware.ts`'s `preferredLocale()` mirrors this with an explicit
    `CIS_LANGUAGE_TAGS` list (`kk, ky, tg, az, hy, ka, be` — exactly `EXPORT_COUNTRIES`'s
    languages) → `ru`; a genuinely unrelated language (French, Chinese, …) still falls to `uz`,
    the primary market default — this is a targeted CIS fallback, not a blanket default change.
  - **`robots.txt` no longer `Disallow`s `/compare`/`/request`.** They were both `Disallow`'d
    *and* `noindex, follow` — a real conflict: `Disallow` stops crawlers from ever visiting the
    page, so `follow: true` (meant to let link equity flow to the model pages linked from
    compare/request) was silently doing nothing. `noindex` alone already keeps them out of the
    index; removing the `Disallow` is what actually lets `follow` work as intended (HANDOFF B8).
  - Partners/export form's country dropdown (`p.partners.countries`) only had 5 of the 8
    `EXPORT_COUNTRIES` (missing Azerbaijan/Armenia/Georgia/Belarus) — `src/lib/phone.ts` already
    had working dial-code normalization for all 4 (`374`/`994`/`995`/`375`), just nothing in the
    UI could select them. Added to all 3 locale dictionaries + `PartnersForm.tsx`'s
    `COUNTRY_DIALS` (must stay index-aligned with `p.partners.countries` — same order, same length).
  - **Not done, still open**: Yandex `Clean-param` directive for `robots.txt`. Next's typed
    `MetadataRoute.Robots` (the `app/robots.ts` file convention) has no field for it — only
    `userAgent`/`allow`/`disallow`/`crawlDelay`/`sitemap`/`host` — so emitting it needs converting
    `robots.ts` to a manual `route.ts` text handler, a bigger change for a minor win: `canonical`
    (no query string) already tells every search engine, Yandex included, to ignore `?q=`
    variants — `Clean-param` would only save Yandex some redundant crawl budget, not fix a real
    indexing gap. Deferred rather than rushed; `docs/unresolved-questions.md` tracks it.

- **Catalog expansion 2026-11-12 (3D catalog, `tests/models2027.test.js`, `seo2027` test 14)** — keep them:
  - 216 models / 7 sections. Non-paving products come from `data/catalog3d-2027.json` (+ uz names/specs from
    `data/termopanel-2027.json`, reused slugs so `catalog:import` does not duplicate them — termo drafts are now all
    skipped). Old 3-varaq models are reconciled in `build_models_2027.py` (`OLD_MERGE` → merged + 301, `OLD_KEEP` →
    stay, the rest retired + 301 to the section); the list goes to `data/moved-2027.json` → `build_redirects_2027.py`.
    Report + open questions: `docs/unresolved-questions.md` 1.17.
  - `build_models_2027.py` was broken since Stage 5 (read the deleted `src/data/catalog.json`) — it now reads
    `docs/legacy/catalog-2026.json`; DSC file choice is `sorted()` (was filesystem order → nondeterministic).
  - **Header**: 7 tabs do not fit next to logo+search at 1440 → tabs always in their own row on desktop, short names
    (`sectionShortLabel`), full name in `title` + mobile menu. Sticky offsets (`.cat-side`, `.side-sticky`) = 132px.
  - **Paving-only facets**: size/set facets count only `trotuar` (`pavingSize`/`pavingSet` in `catalogFilters.ts`);
    a section with no facet group hides the filter column and the mobile "Filtr" button (`.cat--nofilters`).
  - **JS weight**: `CompareBar` (layout, every page) is a light shell that `dynamic()`-loads `CompareBarPanel` only
    when the compare list is non-empty; `NotFoundBody` is a server component (`[lang]/not-found.tsx` renders it in all
    3 langs and the client `NotFoundLangPick` picks one). Before, both pulled the whole catalog (and all 3 `pages`
    dictionaries) into EVERY page — the 216-model catalog pushed pages over the 200 KB budget. Never import
    `catalog2027` data helpers (`getModelBySlug`, `getModels`, counts) into a layout-level client component.
  - `audit-seo-dom` price rule: `евро(?![а-яё])` — "Z05 Еврозабор" is not a price.
  - **"Turi" facet** (`kind`, `?kind=karniz`): key = slug of `subtitle.uz` (`modelKind()` in `catalogFilters.ts`), label =
    localized subtitle; shown only where ≥ 2 types exist (fasad dekor, `/catalog`). Test: `tests/catalogFilters2027.test.js`.
  - **Catalog/section head band** (`CatalogHead.tsx`, server): light band, crumbs, H1, lead (`ui.catalog.headLead` with
    `{n}` `{models}` `{s}`), "PDF katalog" + "Zayafka qoldirish" — HANDOFF 02-katalog. Catalog H1 = `ui.seo.catalogTitle`.
  - **Uzbek apostrophes**: o‘/g‘ = U+2018, tutuq = U+2019 in all uz dictionaries and model names (`uz_typo()` in the
    extractor runs AFTER the slug is computed — URLs unchanged). `modelName()` maps them back to ASCII before the RU/EN
    word maps. Guard: `tests/typography2027.test.js`. Write new uz copy with ‘/’, never `'`.
  - Mobile list view (`.cat-grid--list`, ≤ 640px) is a compact row (112px image, compare button bottom-right, 44px).
  - CI summary/PR comment print only the LATEST report per type (`docs/audits` keeps dated history).
- **Printed-catalog photos & scenes 2026-11-14 (PR #44 merged + fixed, `tests/livePhotos2027.test.js`)** — keep them:
  - **Live photo file names: site code OR 3D id.** Paving site codes and 3D ids DIFFER (site №70 = 3D `t75`,
    3D `t70` = site №65). Printed-catalog/QR numbers are 3D ids → name those files `tNN-qolip.jpg`. PR #44 named 29
    photos `NN-qolip.jpg`, the pipeline read them as site codes and 28 photos landed on the WRONG products — caught
    by comparing each photo with the 3D render of its model (`live1/tnum` contact sheets), fixed by renaming to `tNN`.
    `live_photos()` matches slug, site code and 3D id (`model3d.generated.ts`); the internal `key` (`t70` = site №70)
    is deliberately NOT matched — it collides with 3D ids. After any photo batch, eyeball photo vs 3D render.
  - `build_images_2027.py` prunes every catalog WebP that no job produces and no `src/` file names (+ its mask and
    manifest row) — wrong/old images don't linger. `write_catalog()` (cutout_2027.py) writes JSON **and** the TS module.
  - **Cache**: catalog images keep their file name when the content changes (live photo replaces studio/render, new
    `r_04` scene), so `/catalog/*` max-age and `images.minimumCacheTTL` are **1 h** (ETag revalidation). Per-URL
    content hashes (`?v=`) were tried and rejected: +3–5 KB gzip of incompressible JS on every page. Locally, clear
    `.next/cache/images` after regenerating images or `next start` serves stale optimized copies.
  - **Incremental image pipeline**: `build_images_2027.py` re-encodes only when the signature (source sha + mask sha +
    width + `PIPELINE_VERSION`) in `media-src/clean/encoded.json` changed; `remove_bg_2027.py` re-runs rembg only when
    the source photo's `sha` in `manifest.json` changed (`--force` to override). Reason: the "Tirik suratlar" Action
    (different ImageMagick/libwebp/onnxruntime) re-encoded all 599 images (+21%, 30.3 → 36.8 MB) on its first run —
    reverted. Bump `PIPELINE_VERSION` when changing encode settings on purpose.
  - `public/3d/<id>/r_04.jpg` = final printed-catalog scene (205 products) → site `*-scene-3d.webp` (still renders,
    labelled "3D vizualizatsiya"). Open: `t33-qolip.jpg` (3D t33 "Эксклюзив 20×20") has no site product; `t60` photo vs
    "55 Aziya 3" 3D render only partly matches; Z10 not in the printed catalog — `docs/unresolved-questions.md` 1.18.

- **QR 3D "Соберите сами" (2026-11-16, `tests/tering3d.test.js`)** — keep them:
  - `public/3d/<id>/index.html` are produced by an EXTERNAL 3D pipeline (no generator in this repo).
    `scripts/3d/build-tering.mjs` is an idempotent post-process for paving pages (`t<NN>` with `terilgan.glb`,
    91 pages): it adds a 5th tab, the panel skeleton, CSS and a tiny connector, and asserts
    `unpatch(patch(html)) === html`, so the 4 original tabs stay byte-identical. After a new 3D package or a
    re-export of the pages: `npm run 3d:tering`. Non-paving pages are never touched (test).
  - Slots come from `terilgan.glb` (real laying pattern, sets of 2–3 pieces, rotations, edge pieces), not from a
    uniform grid of `mahsulot.glb`. The lifted tile there sits at `+9°`, shifted `(0.62·m, 0.18·m)` (m = longest
    side) — `findHole()` puts it back; verified for all 91 models (no overlap, no gap).
  - three.js is bundled (esbuild, exact pins, Dependabot ignores both) into one hashed file — CSP allows only
    `'self'` scripts and `/3d/*` is cached 7 days. The "Multiple instances of Three.js" console warning (model-viewer
    has its own copy) is stripped at bundle time. Bumping three: change `THREE_VERSION` + package.json, rebuild,
    check `/3d/t12/#tering` in a browser.
  - Tap vs orbit: a pointer that moved > 8 px, lasted > 650 ms or had a second finger is never a tap.
    Rendering is on-demand (no idle rAF loop); `prefers-reduced-motion` = no drop animation, no damping.
- **PDF veb nusxa (2026-11-24)**: bosma katalog (150–200 MB) → `python3 scripts/pdf/compress_catalog.py <in> <out>` (pikepdf: rasm
  uzun tomoni 1500 px, JPEG q72, SMask saqlanadi, `qpdf --linearize`). Fasad qolip 96 bet → 35 MB, FASAD MAHSULOT 108 bet → 24 MB.
- **"Соберите сами" ranglari (2026-11-24)**: plitka katakdan `SEAM`=0.955 kichik (orada qora chok — bir rangli qo'shni plitkalar
  bitta dog'ga qo'shilmaydi), bo'sh katak ko'kish (`GHOST_WHITE` 0x8fb6e0 — palitradagi kulrang/grafitdan farqli), asos 0x1c1d1f.
- **Fasad 3D v2: quyish, asos, plankalar (2026-12-25, egasi: «qolipligi bilinmayapti», «orqa foni, temirchasi yo'q»; `tests/fasad3d.test.js`)** — keep them:
  - `Detal3D.tsx` (53 fasad kodi, `detal3d.generated.ts`), qolganlari eski `Model3D.tsx` oynasida; fon hammasida och `.d3`. Qolip GLB ichida `quyish`
    animatsiyasi: beton to'ladi → quyma ko'tarilib qolip orqasida tik turadi. Mahsulot tik, orqasida asosi va osma plankalar: `TP-*` — alohida qatlam,
    `penoplast` / `bazalt` (KHR_materials_variants); qolganlari — «Asosi: Penoplast» (tayyor mahsulot spec'idagidek). Terilgan — g'isht devorda.
    Asos qalinligi (25 mm) va plankalar soni egasining renderidan chamalangan — raqam sifatida yozilmaydi.
  - Generator `scripts/3d/fasad/gen3d_fasad.py`, fakturalar `asos.py`. GLB o'zgarsa `Detal3D.tsx` `V` ni oshiring; naqsh o'zgarsa `npm run 3d:lego` va
    `engine.ts` `V` ham. 0-mesh = quymaning o'zi (konstruktor shuni o'qiydi).
  - **Relyef teskari edi**: FSD-001/002/007/009/011/013/015 xaritasi qolipdan olingan (`inv`), 012/014 180° burilgan (`rot`) — egasining studiya
    renderlari bilan hisoblab solishtirildi, `items.json` da yozilgan. FSD-015 500×500 ga keltirildi; KPL-007 — juft qolip (`juft`), mahsulot bitta dona.
    Bosma katalogdagi eski bukletlar QR sahifalari (`/3d/<id>`) ham shu fayllarni ko'rsatadi.
- **Och studiya va ustiga borganda lupa (2026-12-25, egasi: «atrofi qoracha, g'alati»; `tests/studiya2027.test.js`)** — keep them:
  - Tayyor mahsulot (`…-tayyor-scene[-sm][-3d].webp`) va «quyma» (`…-mahsulot[-3d].webp`) rasmlari endi hammasi bir xil: kvadrat, shaffof emas,
    och studiya foni rasmning O'ZIDA, mahsulot kadrning ~84% i — `scripts/extract/studiya_2026_12_25.py`. Sayt ularni `cover` bilan ko'rsatadi
    (`isStudioImage()`), ostiga boshqa fon qo'yilmaydi: grafit fonda `contain` bilan turganda har kartochkada qora ramka chiqardi. Yangi shunday
    rasm qo'shsangiz shu skriptdan o'tkazing (fonsiz kesmani ham). Fayl nomlari o'zgarmagan → baza sync kerak emas.
  - `--studio` (qolip kartochkasi, model sahifasi, lupa) ham och sovuq kulrang — quyidagi 2026-11-24 dagi to'q / `--studio-deep` fon o'rniga.
  - Lupa: `data-lens="<asl rasm>"` (`src/lib/hoverLens.ts`, `ZoomLayer` ulaydi) — sichqoncha borganda 2×, kursor ortidan suriladi, asl fayl
    faqat shunda yuklanadi. Sensorli ekranda ishlamaydi (u yerda bosib ochiladigan to'liq ekran lupasi). Bosish avvalgidek.
  - O'lcham chizig'i (`.dimline`) faqat bitta KVADRAT qolipda chiqadi (`ModelClient`): to'rtburchakda qaysi tomon yotiqligi noma'lum edi.
  - CSP'da `mc.yandex.com` ham bor (Metrika; `connect-src` da `wss://`, `frame-src` da `https://` bilan) — olib tashlamang, aks holda tashriflarning bir qismi sanalmaydi.
- **Studiya kartochkalari (2026-11-24, PR "ui-studio")** — keep them:
  - Fonsiz buyum (qolip) hamma joyda bir xil o'rta-to'q `--studio` fonida: oq ABS ham, qora PP ham aniq ko'rinadi (och bej
    fonda oq qoliplar yo'qolardi). Tayyor mahsulot — `--studio-deep`. Qiya (tilt) olib tashlangan.
  - Kartochka sahnasi ikki oynali (`.sps-card__media--duo`): buyum + natija surati (`.sps-card__pane`, chip "Natija" /
    "Obyektda"); mobilda natija buyum ostida tasma. Hover'dagi to'liq sahna qatlami va kichik inset yo'q.
  - Tayyor mahsulotning fonli haqiqiy surati `…-foto[-sm][-3d].webp` deb nomlanadi (`isPhotoImage()`): cover, kesilmaydi.
    Skameykalar shunday (avtomatik fonsiz kesmada skameykaning yarmi kesilgan edi) — `refresh` orqali baza ham yangilanadi.
  - Bosh sahifa hero: `public/images/site/home/{molds,ready}-hero.webp` (kesmalardan yig'ilgan kompozitsiya, pastki rangi
    panel foni bilan bir xil: `#e2ddd3` / `#1f2125`). Qayta yig'ish kerak bo'lsa — panel rangini ham moslang.
- **Girih qolipi va sahnasi (2026-11-24)**: bosma katalogdagi №004 Girih rasmlari haqiqiy qolipga MOS EMAS edi (boshqa naqsh).
  `media-src/live/girih-qolip.jpg` / `girih-sahna.jpg` endi haqiqiy qolip suratlaridan (`media-src/ref/girih/` — 30×30 o'n qirrali
  yulduz, 10×30, 10×10) chiqarilgan naqsh bilan qilingan 3D vizualizatsiya: surat to'g'rilanadi (gomografiya + simmetriya), kataklar
  vektorga aylanadi, shundan normal/rang teksturasi va three.js sahnasi. Generator repoda yo'q (bir martalik); niqob
  `media-src/clean/trotuar-girih-mold-a.png` = render alfa kanali (manifestda `method: render alpha`, sha bilan — `images:bg` qayta yasamaydi).
  Fayl nomi o'zgarmagan → bazaga sync kerak emas. Ochiq: sayt yorlig'i bu rasmni "haqiqiy surat" deydi (bosma katalog renderlari bilan bir xil holat).
- **Terratsso №1 / №2 / №3 (2026-11-24, novinka)**: `scripts/catalog-add-2026-11-24-terratsso.json` (`add`, deploy'da o'zi tushadi). Chuqurlik
  uchalasida **50 mm** (egasi; kartochkadagi 45 xato edi). Qolip suratlari mijoz kartochkalaridan kesilgan (~450 px, 2× kattalashtirilgan — xiraroq;
  asl surat kelsa `media-src/live/terratsso-N-qolip.jpg` ni almashtiring). Terilgan surat faqat №2 da (egasining surati); №1 va №3 natijasi
  (2026-11-30) — qolip suratidagi fakturadan relyef + `scripts/3d/sahna` render (`nv=terr1` / `terr3`, ranglar №2 suratidan; DB: `catalog-add-2026-11-30-terratsso-sahna.json`).
  Egasining haqiqiy terilgan surati kelsa — shu `-sahna.jpg` larni almashtiring.
- **Novinkalar nomi/o'lchami (2026-11-24, `tests/catalogPatch2027.test.js`)**: egasining ro'yxati — `scripts/catalog-add-2026-11-24-z-nomlar.json`
  ning **`patch`** kaliti: mavjud mahsulotning `name/subtitle/note/kg/molds/tiles/sizeEstimated` maydonlarini USTIDAN yozadi (bazada `catalog-sync.ts`,
  statik katalogda `apply_patches()` — ikkalasidagi `PATCHABLE` bir xil bo'lishi shart). `add` mavjud slug'ni o'tkazib yuboradi, shuning uchun
  nom/o'lcham tuzatishi faqat `patch` bilan. Fayl nomidagi `z-` — `add` fayllaridan KEYIN qo'llanishi uchun (fayllar nom bo'yicha tartibda).
  **Slug (URL) o'zgarmagan** — nomi boshqa: `oltiburchak-galka` = Антара, `antara-1` = Антара 2, `kristall` = Национал 1, `girih` = Национал 4,
  `meandr-30-30` = Лабиринт (400×400×50!), `taktil-konus-30-30` / `taktil-chiziq-30-30` = Дорожка круглая / полоса, `taxta-parket` = Паркет,
  `oyoq-izi` = Кадам, `naqshli-bordyur` = Бордюр Версаче. `kg` = 1 m² ga ketadigan qoliplar to'plami vazni. Fayl mazmuni (sha) o'zgarsa `patch`
  qayta qo'llanadi va admin shu maydonlarga kiritgan tuzatishni bosib ketadi — tuzatishni adminda emas, shu faylda qiling.
- **Bordyurlar — IKKI alohida model (2026-11-24, egasi)**: `naqshli-bordyur` = **Бордюр Версаче** (bosma №015; tubida yurakcha tasmasi, faskada zanjir)
  va `versache-setka-bordyur` = **Бордюр Версаче сетка** (№016; tubida romb to'r, faskada meandr; `scripts/catalog-add-2026-11-24-bordyur-setka.json`,
  `add` + **`after: "naqshli-bordyur"`** — tartibda shu modeldan keyin: bazada `sort + 5`, statik katalogda `_pop + 0.5`). Rasmlar
  (`media-src/live/<slug>-qolip.jpg` / `-sahna.jpg`) — haqiqiy qolip suratlari (`media-src/ref/bordyur/`) bo'yicha chizilgan naqshli three.js 3D
  vizualizatsiya (generator repoda yo'q, bir martalik); niqob = render alfa kanali (manifestda `method: render alpha` + sha). O'lchamlari hali
  noma'lum ("уточняется"); renderdagi nisbatlar (500×129×64, faska 45°) suratdan chamalangan — o'lcham kelganda `patch` bilan yozing.
- **Kesmalar: oq hoshiya va tiniqlik (2026-11-24, kechki tuzatish)** — keep them:
  - **Sabab**: "studiya" dizayni (to'q `--studio` fon) chiqqach, oq fonli bosma katalog suratlaridan kesilgan qoliplar atrofida oq hoshiya
    ko'rindi — floodfill niqobi soyani (och kulrang) kesma ichida qoldirgan, och fonda bilinmasdi. Fonni o'zgartirsangiz kesmalarni
    HAR DOIM to'q va och fonda ko'rib chiqing (kontakt varaq: eski | yangi).
  - **`scripts/extract/defringe_2027.py`** (PIL + numpy + scipy; `remove_bg_2027.py` floodfill niqobidan keyin o'zi chaqiradi; hammasi uchun:
    `python3 scripts/extract/defringe_2027.py`): TO'Q obyektlarda tashqi chetdan ichkariga soyaga o'xshash piksellar (rangsiz, och, silliq,
    ichkariga tomon faqat to'qlashadigan) topiladi va "oq ustidagi soya" deb qayta yoziladi — rang qora, alfa = 1 − yorqinlik; obyekt bilan
    soya orasidagi oq tirqish ham olinadi. To'siqlar: keskin chet/faktura (DoG), ichkariga tomon ochroq gardish (monoton qoida), masofa
    chegarasi. Och obyektlarga (oq ABS, beton plitka) tegilmaydi. 129 floodfill niqobidan 115 tasi tozalangan (manifestda `defringe`).
  - Niqob formati: **RGB PNG — R = alfa, G = rang ko'paytiruvchisi** (0 = qora soya); kulrang niqob avvalgidek faqat alfa.
    `compose_cutout` ikkalasini ham o'qiydi (ImageMagick `%[channels]`).
  - **Kesma kengligi 800 → 1200** (`CUT_W` — `build_models_2027.py`; `MOLD_W` — `build_ready_fasad_2027.py`; `PIPELINE_VERSION = "2"`):
    model sahifasi sahnasi retina ekranda ~1400 qurilma pikseli, 800 px fayl cho'zilib xiralashardi. Sahna rasmi `sizes` 760px,
    `quality={90}` (`next.config.js` → `images.qualities: [75, 90]` — ro'yxatda bo'lmagan sifat Next 16 da xato beradi).
  - **Manba chegarasi**: fasad dekor / termopanel qolip renderlari (katalog agenti ZIP'i) atigi 600–1100 px — Lanczos + yengil unsharp
    bilan 1200 ga chiqarilgan, lekin haqiqiy detal qo'shilmaydi. Tiniqroq kerak bo'lsa ≥ 1600 px asl renderlar so'ralsin
    (bosma PDF'da qolip yarim betlik fon rasmiga quyilgan — alohida ajratib bo'lmaydi). Terratsso qoliplari ham ~450 px manbadan.
- **Rasmni katta ko'rish — lupa (2026-11-24)**: `ZoomLayer` (`[lang]/layout.tsx`, kichik qobiq) hujjat darajasida `data-zoom="<src>"`
  li elementga bosishni ushlaydi (`data-zoom-alt`, `data-zoom-bg="studio|deep"` — fonsiz kesma uchun fon; galereya: `data-zoom-list` JSON +
  `data-zoom-index`) va `ZoomPanel` ni birinchi bosishda `dynamic()` bilan yuklaydi: bosish = 250%, tortish = surish, g'ildirak / ikki barmoq =
  masshtab (5× gacha), ← → / yon surish = keyingi rasm, Esc. Rasm asl fayldan (`<img>`, optimizatsiyasiz) — kattalashganda tiniq.
  Ko'zga ko'rinadigan belgi va klaviatura uchun `ZoomButton` (o'zi hech narsa qilmaydi, bosish otaga ko'tariladi; server komponentda ham ishlaydi).
  Ulangan: model sahifasi (asosiy rasm + tablar), tayyor mahsulot galereyasi, tez ko'rish oynasi. Kartochka rasmi havola bo'lib qoladi.
  Dasturdan: `window.dispatchEvent(new CustomEvent('sps:zoom', { detail: { items } }))` — PDF varaqlagich ochiq sahifani ~2400 px da qayta chizib beradi.
  Yangi rasm bloki qo'shsangiz — `data-zoom` + `ZoomButton` qo'ying, alohida modal yozmang.
- **Natija renderlari (2026-11-25, egasining katalog bo'yicha izohlari)** — keep them:
  - **Sabab**: "natija" (terilgan plitka) rasmlari AI generatsiya edi — naqsh taxminiy ("izlar mos emas / ko'rinmaydi", boshqa qolipning
    naqshi). Endi `scripts/3d/sahna/` (README.md): `public/3d/<id>/terilgan.glb` → davr avtomatik → katta maydon → HDRI (Poly Haven, CC0) +
    tuvak/stol → 1700×2400. GLB'siz novinkalar (Antara, Natsional 1/2, Labirint) — qolip suratidan olingan relyef + JSON tartib; bordyurlar —
    `kerb.html` (sun'iy shar butalar olib tashlandi, fon — HDRI). Resurslar repoda emas (`$SAHNA_ASSETS`), qayta yuklash README'da.
  - **9 ta** sahna almashtirildi (sayt + veb PDF + MAX PDF). Egasi so'rovi bilan **asl holatida qoldirilgan** (render ularni buzdi, 2026-11-25 07:17):
    Азия / 1 / 2 / 3 (t57–t60), Бухоро (t61), Рокки (t63), **Кабанчик 17,5 naqshli** (t75 — renderda naqsh uzoqdan ko'rinmadi), **Николай 3 гладкий** (t79 — `terilgan.glb` da 175×175 naqshli
    kvadrat yo'q, render qolipga mos kelmadi), **Аллея 1 / 2 / 3 / узор** (t34, t71, t89, t73 — 2026-11-25 kechki: GLB'da
    relyef faqat normal xaritada, render izni bermadi; chuqurcha-soya varianti ham, Азия 1 qayta renderi ham rad etildi) — bu modellar sahnasini 3D renderga almashtirmang.
    **2026-11-26: egasi bergan terilgan rasmlar** (asl ~1000×1400, katalog nisbati 0.708 ga markazdan kesilgan; `r_04.jpg` = 1700×2400 Lanczos, q95;
    PDF MAX = shu, veb PDF = asl o'lchamda q90) qo'yildi — Аллея 1/2/3 (t34 t71 t89), Азия / 1 / 2 (t57 t58 t59), Бухоро (t61), Афина (t62), Рокки (t63),
    Рояль 1 (t68), Вентилятор (t83), Виндовс (t84), Ромбик новый (t42). Bular eng ustun manba — 3D render bilan almashtirmang. Sahna WebP'lari
    **2-to'plam (egasining ZIP'i "Qolip_va_terim_13_model")**: Травертино №025 (t08), Занжир (t10), Версал, Чорогон 1/2, Гладкий 18×36 (t49), Орнамент 18×36
    (yangi sahna — `scripts/catalog-add-2026-11-26-sahna.json` refresh), Астана (t30), Юлдуз (t31), Томир 4, Бодом 3, Шерша 2 (t74), Кабанчик 17,5 (t75).
    Versal/Chorog'on sahnasining manbasi yo'q (fayl `catalog-add` da) — WebP to'g'ridan-to'g'ri qayta yozilgan, `public/3d/t105–t107/sahna.jpg` ham.
    **3-to'plam (2026-11-26)**: Ромбик старый (t41), Ромбик новый (t42 — oldingi qizil yulduzli rasm o'rniga egasining "New diamond"i), Азалия 1 (t53),
    Азалия 2 (t54; egasi 3 variant berdi, "quatrefoil-2" tanlandi), Рояль 2 (t69), Хоккей (t81), Афсона (t104 — WebP to'g'ridan-to'g'ri + `public/3d/t104/sahna.jpg`).
    Egasi qarori (2026-11-26): **Рокки (t63)** — "Limestone and taupe" rasmi (oldingi o'rniga); **Сетка (t11)** va **Орхидея (t85)** — render olib tashlandi, eski katalog rasmi qaytarildi (PDF'da ham).
    ZIP'dagi `*_qolip.jpg` = katalogdagi qolip bilan bir xil (ma'lumot uchun), almashtirilmadi. Sahna WebP'lari
    endi **q92** (`SCENE_QUALITY` — `build_images_2027.py`; imzoga qo'shilgan, qolip/plitka q80 da qoladi).
    Madani katalogida bu modellarning aynan o'zi yo'q (eng yaqini: Беш панжа ≈ Азия 1, lekin boshqa qolip); ularning rasmlari ishlatilmaydi (logotip, suv belgisi).
    **Антара** — egasining yagona talabi: qo'shni plitkalardagi izlar bir-biriga to'g'ri kelsin, "kamon emas, to'g'ri chiziq". Yangi sahna
    (`scripts/3d/sahna/antara-2026-11-25.py`, egasi tasdiqladi): ranglar/faktura/kamera eskisidek, iz chet nuqtasi = C1 → qo'shni plitka C2
    chizig'ining qirra bilan kesishishi (0.892·W, 0.23·H) — shunda iz qo'shni plitkada bukilmay davom etadi. Boshqa narsasini o'zgartirmang. Saytda fayl NOMI o'zgarmasin (baza sync kerak bo'lmasligi uchun): tirik sahnasi
    borlarga `media-src/live/<id|slug>-sahna.jpg`, 3D render ko'rsatiladiganlarga **`public/3d/<id>/r_04.jpg`** almashtirildi (QR 3D sahifada ham shu).
  - Ranglar egasi aytgandek: Natsional 1/2 — katta kvadrat + kubik bir xil, uzunchoq boshqa rang; Labirint — shaxmat (terrakota + bej).
    Qolganlari GLB'dagi dizayner ranglari. Bordyur bo'yalmadi (dunyo amaliyotida tabiiy kulrang beton).
  - **Nomlar** (`scripts/catalog-add-2026-11-25-nomlar.json`): №004 = **Национал 2** (4 emas); Antara = 290×190×45 (Antara 2 bilan bir xil);
    bir xil nomli har xil qoliplar raqamlandi — Томир 1–4 (`tomir-20-20-kvadrat`, `tomir-20-20-x1`, `32-tomir`, `tomir-15-15`),
    Бодом 1–3 (`36-bodom-20-20`, `25-bodom`, `bodom-15-15`); PDF'da yana Шерша 1/2; saytda `69-kabanchik-15-15` = **Шерша 2** (egasi, 2026-11-25: `scripts/catalog-add-2026-11-25-z-shersha.json`, slug o'zgarmagan).
  - **`retire`** (yangi kalit): `{"eski-slug": "qoladigan-slug"}` — takror kiritilgan qolip statik katalogdan chiqadi (`apply_retire`), bazada
    `archived`, sahifasi 301 (`data/moved-2027.json` → `redirects:build`). Birinchi qo'llanishi: `kaliforniya` → `kaliforniya-g` (qoliplari bir xil).
  - **PDF**: `scripts/pdf/build7-2026-11-25.py <web|max>` (ma'lumot uchun nusxa — kirish fayllari repoda emas; 2026-11-24 dagi usulning davomi): eski 38-bet (Kaliforniya) o'chadi, undan keyingi
    raqamlar −1 (Вегас 2 = №121, 129 bet); katalog betlarida nom = 15.33 Tf matn bloki olinib, ustiga shaffof qatlam; sahna = betdagi yagona
    Image XObject almashtiriladi (nisbat 0.708). Bosilgan nusxalarda №036 dan keyin raqamlar farq qiladi.
  - **Old/oxirgi betlar + «Коллекция 2027» (2026-11-26, egasi)**: 1–3 (muqova — Афсона sahnasi + yulduz qolipi; «Завод в Ташкенте» — saytdagi haqiqiy
    zavod surati; «Коллекция 2027» — to'q bet, 17 novinka sahnasi katakchalarda) va 127–129 (buyurtma, kontaktlar — WhatsApp/Telegram/sayt QR, orqa muqova)
    qayta terildi: `scripts/pdf/pages9-2026-11-26.py` (+ `pages9-assets-…py`; HTML → Chromium, Inter woff2 — tizim OTF'i Type 3 bo'lib tushadi). Novinka
    betlariga (4–20) osma qizil «НОВИНКА · 2027 · КОЛЛЕКЦИЯ» belgisi shaffof qatlam bilan qo'yiladi. Yangi novinka qo'shilsa `NV` ro'yxati va qatlamlar soni (17) yangilansin.
    **Muqova (2-tahrir, o'sha kuni, egasi)**: rasmsiz tipografik — grafit fon + girih naqshi (`pages9-covbg-…py`), logo, «КАТАЛОГ», 4 raqam va eksport davlatlari
    ro'yxati (zavod betida ham). **«2026» so'zi katalogda umuman ishlatilmaydi** (muqova, orqa muqova, fayl nomi: `sps-qoliplar-katalogi.pdf`, eski nomdan 301 —
    `build_redirects_2027.py` 3b); novinkalar «Коллекция 2027» bo'lib qoladi. Muqobil muqovalar: `COVER=light|red` (ko'rish: `COVERS=1`).
    Model SONI hech qayerda yozilmaydi (egasi: sonlar kerak emas) — saytda ham footer/menyu/bosh sahifa/katalog sarlavhalaridan olib tashlangan (meta title/description'da qolgan).
  - Antara eskizi PDF'da TIK olti burchak (190 eni × 290 bo'yi, tekis tepa/past) — qolip shunday; Antara 2 esa yotiq.
  - Ochiq: Цветок (egasi yangi rasm beradi); Сланец o'lchamlari; Николай nomlari; Эксклюзив (qolip surati ≠ 3D model); Zina 1, Ornament 18×36 (GLB yo'q).
- **Mijoz bilan katalog uchrashuvi (2026-11-26, `scripts/catalog-add-2026-11-26-z-uchrashuv.json`)** — keep them:
  - **Trotuar qoliplari faqat PP** (mijoz: «ABS emas»): `materialTagPaving` / `spec.materialValuePaving` (lug'at), `ProductCard`,
    `ModelClient`, `CompareClient` bo'limga qarab tanlaydi; fasad/zabor/dekor `PP / ABS` bo'lib qoladi. PavingGuide matni ham PP.
  - **Rim** — SPS ishlab chiqarmaydi: `retire: {"rim-1-2-3": null}` — `null` = o'rnini bosuvchi model yo'q, 301 bo'lim sahifasiga.
  - Raqamlar: Antara 1/2 — 23 dona/m², 6,8 / 7 kg; `17-versachi` = **Версаче 2** (3,96 kg); Astana 30×30 (bosma katalog: 298→300);
    Bordyur Versache (oddiy + setka) 600×160×50. Vetnam (155 g?), Nikolay (125 g?), Natsional 1 (~5,8 kg) — qaysi qolipga tegishliligi aniqlanmaguncha yozilmagan.
  - **PDF** (`scripts/pdf/build8-2026-11-26.py` + `fix8-2026-11-26.py`, kirish fayllari repoda emas): Rim beti o'chirildi — Krym №005 dan
    boshlab barcha model va bet raqamlari −1 (Вегас 2 = №120, 128 bet; novinkalar 16 ta, «Коллекция 2027» katakchalari ham); hamma betda
    «Полипропилен» (asl matn bloklarida glif darajasida kesilgan), «Материал» beti — faqat PP; Antara 1/2 jadvali, Astana 300, Bordyur
    600×160×50, Versache 2 jadvali (Versache 1 betidan ko'chirilgan). Glif tahriri: Inter gid'lari subset'da asl raqamida, ToUnicode bor.
  - **Sayt ≠ PDF**: statik katalogdagi 37 trotuar modelining o'lcham/dona/og'irligi bosma katalogdan (`/home/claude/cat2/items6.json`) farq
    qiladi (masalan Tomir/Parket B qolipi 2,08 vs 12,5 dona). Ikkalasida ham xato bor (PDF'dagi 12,5 jami kg bilan mos kelmaydi) —
    ommaviy sinxronlash qilinmadi, mijoz birka bo'yicha tasdiqlashi kerak.
- **Yangi qoliplar: g‘isht, ustun qopqog‘i, gidroponika (2026-11-27, `scripts/catalog-add-2026-11-27-gisht-gidroponika.json`)**:
  `gidroponika-patnisi` (trotuar, `after: gidroponika-eko-gazon`; **boshqa mahsulot** — eko-gazon panjarasi SPS katalogida «Гидропоника (эко-газон)»
  deb nomlangan, u o'zgarmadi), `silliq-ustun-qopqogi` / `naqshli-ustun-qopqogi` (zabor, subtitle «Ustun qopqog‘i» → zabor'da «Turi» filtri chiqadi),
  4 ta g‘isht (fasad, subtitle «G‘isht»): `qoya-relyefli-gisht` (egasining kartochkasi = ZIP'dagi 02), `qatlamli-relyefli-gisht`, `chuqur-silliq-gisht`,
  `pogonali-gisht-paneli` (ZIP «G‘isht va bruschatka 4 model» 3D renderlari; `-plitka` = quyma). O'lchamlar yo'q (ZIP'dagi 100 mm taxminiy) — `patch` bilan.
  Niqob: yangi qoliplar `OVERRIDES` da isnet (floodfill soyani qoldirdi); panelda `solid: 24` — yaxlit soha ichi 255 (isnet yarim shaffof dog' qoldirgan).
  `tests/livePhotos2027.test.js` endi `images.tiles` ni ham ko'radi (`-plitka` birinchi marta ishlatildi).
- **Kubik qolipi — Royal 2 (№101) va Windows (№107) (2026-11-29, egasi surati `media-src/ref/kubik-100x100-4yacheyka.png`)**:
  jadvaldagi В 100×100×25 (4 katakli, naqshli; ikkalasida bitta qolip) rasmda va eskizda yo'q edi. `media-src/live/t69-qolip.jpg` / `t84-qolip.jpg`
  = asl 2 qolip (×0.76 / ×0.80) + kubik o'ng pastda; PDF'da shu kompozitsiya qolip rasmi o'rniga, eskizga kubik kvadrati (o'lcham 100, «h 25»),
  Windows В og'irligi «—» → 320 г (`fix8` 8-qadam; sayt: `catalog-add-2026-11-29-z-kubik.json` patch). Windows niqobi = «kompozitsiya alfa»
  (isnet kubikni tashlab yuborardi, floodfill oq hoshiya qoldirardi) — manifestda sha bilan, `images:bg` qayta yasamaydi.
  Royal 2 natija rasmida kubik hali yo'q (egasining terilgan rasmi kerak).
- **Natsional 1 (`kristall`) — haqiqiy qolip (2026-11-30, egasi: "qolipi ham, natijasi ham boshqa")**: eski rasm bosma katalog renderi edi
  (naqsh boshqa). Endi qolip = egasining 3 ta surati (`media-src/ref/natsional-1/`, perspektiva to'g'rilangan kompozitsiya; B eskizdagidek tik),
  natija = **egasining haqiqiy terilgan surati** (`media-src/ref/natsional-1/terilgan.png`; bir rangli kulrang, terilishi Natsional 2 dagidek) —
  3D renderni almashtirmang. Qolip jarayoni: `scripts/3d/sahna/natsional1-2026-11-30/README.md`; PDF: `scripts/pdf/fix9-2026-11-30.py` (out7 → out9: 6-bet qolip+sahna, 3-bet «Коллекция 2027»
  katakchasi). Niqob `kompozitsiya alfa` (sha bilan — `images:bg` qayta yasamaydi). Fayl nomlari o'zgarmagan → baza sync kerak emas.
- **Национал 3 (2026-11-30, egasi)**: `natsional-3` — 3 qolip to'plami (sakkiz burchakli naqshli kvadrat + xoch + 2 katakli arqonli qora plitka),
  `scripts/catalog-add-2026-11-30-natsional-3.json` (`after: girih`). Qolip rasmi egasining 3 suratidan: perspektiva to'g'rilangan, akslar va qo'l
  olingan, kvadrat tubi takrorlanuvchi naqshdan qayta yig'ilgan, **katalog grafit toni** (mat, ~75 kulrang; yaltiroq qora EMAS — egasi rad etdi),
  niqob «kompozitsiya alfa». Natija = egasi bergan sahna (oq plitkalarda naqsh bor). O'lchamlari hali noma'lum («уточняется»).
  PDF: `scripts/pdf/fix10-2026-11-30.py` (out9 → out10) — Сланец beti nusxasidan №005 bet, keyingi barcha model/bet raqamlari +1 (Вегас 2 = №121,
  129 bet; raqam glifi shriftda bo'lmasa — Терраццо — qatlam bilan), «Коллекция 2027» 17 katakcha (qizil katak 1 ustun). Bosilgan nusxalarda №005 dan boshlab raqamlar farq qiladi.
- **Сланец olib tashlandi (2026-12-01, egasi: «bizda bunday model yo'q»)**: saytda `retire: {"slanets": null}`
  (`scripts/catalog-add-2026-12-01-z-slanets.json`, 301 → bo'lim); PDF'da 10-bet o'chirildi, Лабиринт №007 dan boshlab model va bet raqamlari −1
  (Вегас 2 = №120, **128 bet**), «Коллекция 2027» — 16 katakcha (qizil katak 2 ustun): `scripts/pdf/fix12-2026-12-01.py` (out10 → out12).
  Terratsso raqami fix10 qatlamida edi — eski qatlam olib, yangisi qo'yiladi. Altay (6 katakli) o'rniga kelishi kutilmoqda (rasm/o'lcham yo'q).
  Национал 3 o'lchamlari (egasi, 2026-12-01): A 300×300 · Б 170×170 · В 200×170 — sayt `catalog-add-2026-12-01-z-natsional-3.json` (patch),
  PDF 8-bet `scripts/pdf/fix13-2026-12-01.py` (out12 → out13, qatlam). Qalinlik va 1 m² dagi soni hali yo'q.
- **Миллион (2026-12-01, egasi)**: «Национал 3» ning haqiqiy nomi — **Миллион** (uz/en Million). Slug `natsional-3` o'zgarmagan (fayl nomlari
  ham), nom `scripts/catalog-add-2026-12-01-z-million.json` (`patch`). PDF: 8-bet sarlavha/yorliq qatlami va 3-bet «Коллекция 2027» katakchasi —
  `fix15-2026-12-01.py` (out14 → out15), `pages9` `NV` ro'yxati.
- **Кирпич 7 см olib tashlandi (2026-12-01, egasi: «hozir yo'q»)**: saytda `retire: {"43-kerpich-10-20-7": "42-kerpich-10-20-5"}`
  (`catalog-add-2026-12-01-z-kirpich-7.json`, 301 → Кирпич 5 см). PDF'da 57-bet o'chirildi, Парус №054 dan boshlab model va bet raqamlari −1
  (Вегас 2 = №119, **127 bet**): `fix16-2026-12-01.py` (out15 → out16). `catalogPatch2027` testi retire qilingan modelning eski patch'ini o'tkazib yuboradi.
- **Kubik izi — Рояль 2 va Виндовс natijasi (2026-12-01, egasi: «kubikchalar izli bo'lishi kerak»)**: egasining terilgan rasmlaridagi
  100×100 kubiklarga qolip naqshi perspektivaga moslab qo'yildi (AI emas): `scripts/3d/sahna/kubik-izi-2026-12-01/` → `public/3d/t69|t84/r_04.jpg`
  (fayl nomi o'zgarmagan → baza sync kerak emas). PDF 104 va 110-betlar: `fix17-2026-12-01.py` (out16 → out17).
- **Рокки natijasi qolipdan (2026-12-01, egasi)**: 2026-11-26 da qo'yilgan «Limestone and taupe» rasmida boshqa plitka (Farovonga
  o'xshash) edi — endi `scripts/3d/sahna/rokki-2026-12-01/` (GLB shakli/terilishi + qolip suratidan relyef) → `public/3d/t63/r_04.jpg`, PDF 102-bet (`fix17`).
  Farovon (`65-farovon`) ga egasi aytmaguncha tegilmaydi.
- **Fasad qoliplari — namuna rakursi (2026-12-10, egasi)**: karniz/tyaga/pilyastr/kapitel qolip rasmi = tik turgan uzun kesim, old tomondan, chap-oldindan past
  rakurs (uchidan ~65°, ustdan yorug'lik — profil kesimi va pog'onalar aniq ko'rinsin; yon tomondan qarash rad etilgan), KATTA CHIQISH TEPADA, ichi bo'sh yupqa devor + orqada gardish (qolipligi bilinsin). Izdeliya (massiv musbat) ham, tepadan «tray» ham RAD ETILGAN.
  Profil — katalog betidagi chizmadan (`scripts/pdf/fasad-2026-12-07/qolip_*`, README oxiri); 17 kod 89-betli PDF (MAX/BOSMA/veb) va 8 ta mavjud sayt `-qolip.webp` da yangilandi.
  KRN-011 pog'onali profil (muqarnas emas), NL-003/PL-016 da STL va chizma mos emas — ochiq.
- **Алтай — 2027 novinkasi, birinchi (2026-12-01, egasi)**: `scripts/catalog-add-2026-12-01-altay.json` (`add`, `novinka` + **`top: true`** —
  statik katalogda ham eng boshida; bazada catalog-sync yangi novinkani baribir tepaga qo'yadi). 9 katakli qolip, 200×100×40, 1 m² ga 6 qolip,
  qolip vazni noma'lum. Rasmlar: `media-src/live/altay-qolip.jpg` (mijoz kartochkasidagi surat, oq fon → floodfill niqob) va `altay-sahna.jpg`
  (egasining terilgan rasmi). PDF: `fix18-2026-12-01.py` (out17 → out18) — yangi 4-bet №001 (to'liq bet, sayt QR), keyingi barcha model/bet
  raqamlari +1 (Вегас 2 = №120, **128 bet**), «Коллекция 2027» 17 katak (pages9 `NV` boshida АЛТАЙ, qizil katak 1 ustun).
- **Терраццо raqamsiz (2026-12-01, egasi: «№1 №2 №3 kabi raqamlash kerak emas»)**: saytda nomlar o'lcham bilan — Терраццо 40×40 / 40×20 /
  20×20 (`catalog-add-2026-12-01-z-terratsso-nomlar.json`, `patch`; slug `terratsso-1/2/3` o'zgarmagan). PDF 20-bet sarlavhasi «КОМПЛЕКТ ИЗ 3 ФОРМ»:
  `fix19-2026-12-01.py` (out18 → out19). Model nomlariga «№N» qo'shmang.
- **Katalogda model raqamlari yo'q (2026-12-01, egasi: «raqamlar kerak emas», butun katalogdan)**: barcha model betlaridan «№ 0NN» olib
  tashlandi, logo o'ng chetga surildi; «Коллекция 2027» katakchalarida raqam yo'q, «Заказ» betida «назовите модель». `fix20-2026-12-01.py`
  (out19 → out20), pages9. Bet raqamlari (pastda) qoladi. Yangi bet terganda «№» qo'ymang.
- **Telefonlar (2026-12-01, egasi)**: `+998 33 338 77 72` ishlatilmaydi. Savdo raqamlari faqat `+998 98 300 77 72` (asosiy, WhatsApp) va
  `+998 33 888 77 72`. `phone_sales2` standarti = 888, `phone_sales3` bo'sh; `CONTACTS_2027.sales` takror raqamni tashlaydi. Admin → Sozlamalar →
  Kontaktlarda 338 yozilgan bo'lsa — o'chiring. PDF: trotuar 127-bet (`fix14-2026-12-01.py`, out13 → out14), fasad 71-bet va fasad-mahsulot 107-bet
  (`fix-telefon-fasad-2026-12-01.py`: qator o'chadi, pastdagilar ko'tariladi, «spsplast.com» → «spsplast.uz»). Test: `tests/foundation2027.test.js`.
- **Fasad kataloglari — raqamsiz, .uz, haqiqiy dekor qoliplari (2026-12-02, `scripts/pdf/fasad-2026-12-02/`, README)**: ikkala fasad
  PDF'ida (qolip 72 bet, «FASAD MAHSULOT» 108 bet) model raqamlari «№ 0NN» yo'q (logo raqam o'rniga — o'ng chetga, chap yarim rastrda),
  mundarijada ham; «spsplast.com» → «spsplast.uz» (matn glif darajasida — Chromium Type3 gliflari + `donor.pdf`, pdftotext toza),
  barcha QR → `https://spsplast.uz/...`; vaqtinchalik `spsplast.2.29.137.243.sslip.io` QR'lari (qolip 70–72, mahsulot 3, 6, 105–108)
  sayt sahifalariga; mahsulot katalogidagi QR osti «SPSPLAST.COM» (katta harf, 80 bet) ham .uz. Orqa muqovadagi «Chaos Corona» yozuvi olindi.
  **Dekor qoliplari (2-o'tish, `rerender/`, README jadvali)**: egasining suratlari faqat NAMUNA — betga surat qo'ymang (egasi rad etdi:
  «o'zim ham qo'ya olardim», yaltirash qolgan). FSD-001/002 asl dizayner renderi (STL) haqiqiy qolipga mos — qaytarildi; FSD-008
  (olti burchakli piramida chuqurcha, 34,6 mm qadam) va FSD-016 (6 qator 2·3·2·2·3·2, pona yuzli g'isht) suratlardan o'lchanib qayta
  qurildi va katalog uslubida render qilindi (qolip beti, ИЗДЕЛИЕ, sahna, mahsulot katalogi p41/p49, sayt rasmlari, 3D GLB). IMG_3928–3930 dagi g'isht
  qolipida «KORUN PLAST» belgisi bor — boshqa ishlab chiqaruvchi, ishlatilmadi. Veb nusxalar: qolip `--max 1900 --q 80`, mahsulot
  `--max 1800 --q 80` (ikkalasi ~38 MB). Tayyor mahsulot kartochka rasmi (`tayyor-*-scene.webp`) 1100 → 2000 px gacha
  (`scripts/extract/ready_hires_2026_12_02.py`, fayl nomi o'zgarmagan → baza sync kerak emas).
- **PL-004 «Рифленый» qayta qurildi (2026-12-06, egasi suratlari IMG_3903–3905, `scripts/pdf/fasad-2026-12-02/README.md`)**: haqiqiy qolip — 7 teng
  yassi tasma (57,14 mm), qolipda 2·4·6-tasmalar ~10 mm ko'tarilgan (qiya devor ~2,5 mm), ko'tarilgan qismlar ramkadan 25 mm oldin tugaydi → mahsulotda
  4 yassi qirra + 3 yassi kanal (10 mm, fotodan taxmin), uchlari 25 mm yopiq; eski «yumaloq rifli / yarim doira» noto'g'ri edi. Yangilangan: p47 / p71
  (MAX + veb PDF, `?v=20261206a`), sayt `…riflyoniy…` rasmlari, `public/3d/pl-004/r_04.jpg` + GLB (`hm/62`). Boshqa qoliplar suratlar bilan solishtirildi:
  PL-002 (IMG_3922–25) mos — tegilmadi; PL-014 (IMG_3918–21) va NL-001/003 (IMG_3935–37) aniq tanilmadi — o'zgartirilmadi (ochiq savol). «Филёнка»
  (IMG_3931–34) faqat ko'rinish rasmi, katalogga/saytga qo'shilmagan.
- **Fasad qolip katalogi, FSD betlari (19–34): faqat qolip** (2026-12-08, egasi: «oq va qora qolip bo'lsa bo'ldi, mahsulot «ИЗДЕЛИЕ» da bor»):
  `scripts/pdf/fasad-2026-12-07/compose.py` `MOLDS_ONLY=1` → `new2/sq<bet>.png` (qora PP tepada, oq ABS pastda; 50×50 yonma-yon),
  bet chap rasmiga `SQ=(206,516)` qo'yiladi. Mahsulot qatlami (`product_layer`) endi ishlatilmaydi. Veb: `--max 2400 --q 90 --ss 0`.
- **Fasad qolip katalogi: karniz oilasi egasining suratlaridan** (2026-12-09, egasining 2-tekshiruvi yakuni; `scripts/pdf/fasad-2026-12-07/`):
  **35–62-betlarda hamma qolip bir xil sutrang** (`cut4/cream.npy`; oq ABS — kanal ko'paytiruvchisi, kulrang PP — yorqinlik nisbati: `mk5.py tint`).
  FSD 19–34 — egasining o'zi so'ragan qora PP + sutrang ABS jufti (o'zgarmagan). Moslik (`compose.py SINGLE`, sayt: `site_imgs.py K2026`):
  KRN-005←K02, **KRN-007←K03** (S-profil; K04 — egasi rad etgan), KRN-010←K27, KRN-006/008 — egasining renderlari (to'g'ri),
  NL-001←P06 «15×120 Nalichnik 150×60», **NL-003←P07 «15×120» 150×80** (chuqurligi mos emas — eng yaqini), PL-002←K18, **PL-004←P29 «Taroq 2»**
  (3 keng kanal = mahsulotdagi 3 o'yiq; Taroq 1 da 4 chiziq), PL-006←K36 (+ sahnada strelka), PL-007 eski rasm, **PL-008←K14** (pog'onali chet),
  **PL-014** — o'sha qolip (shakli mahsulotga mos) sutrang tusda, **PL-016←zavod surati IMG_3919** (kulrang PP, 3 pog'ona; `mk5f.py`: perspektiva to'g'rilangan + sutrang; P02 plakati oq-oq, xira edi — egasi «aniq ko'rinmayapti»), PL-009/012/015 — avvalgi
  rasm (mahsulotga mos; P05/Taroq 2/K17 rad etilgan). Kapitel-baza: profil bir xil, uzunlik har xil — KPL-001←K05, KPL-002←K09, KPL-006←K12,
  **KPL-005 (450) va KPL-004 (350) = K12 suratining o'rta (bir tekis) qismi perspektivaga mos qisqartirilgan** (`mk5d.py relen`: gomografiya
  yon chiziqlardan — aks holda qirra bukiladi; AI emas), **KPL-007 = juft qolip K08 + K09** (K10/K11 — rad etilgan, boshqa mahsulotniki).
  **KPL-001 natijasi** = nalichnik sahnasi (etagidagi baza aynan shu mahsulot), strelka bazaga: `patch_2tekshiruv.py` (PDF 52-bet) va
  `kpl001_sahna_sayt.py` (sayt: `public/3d/kpl-001/r_04.jpg`, `-scene(-sm)-3d.webp`, `tayyor-…-fasad.webp`). Mahsulot katalogi 81-beti hali eski sahnada.
  K-kesmalar: `mk5c.py` (rembg + faqat chetdagi pushti piksellar; `cut_k.py` rang kaliti chetda nuqtali iz qoldirardi).
  **Kesma cheti tishli bo'lmasin** (egasi 2026-12-09: «orqasi g'adir-budir kesilgan»): `mk5e.py smooth` — kontur egri chiziq bo'ylab
  silliqlanadi (faqat alfa). Yangi K-kesmadan keyin albatta ishlating va chetni 2× kattalashtirib ko'ring.
  KPL-004 va KPL-005 rasmlari bir xil ko'rinadi — ikkalasi K12 suratidan (profil bir xil, uzunligi 350/450, chuqurligi 65/85); asl surat kelsa almashtiring.
  **Ochiq (egasining javobi kerak):** sokol — 5 xil qolip surati tayyor (SL-001 4 kvadrat, SL-003 ramka, Sokol 650×300 katalogda yo'q; bet
  qo'shilsa keyingi bet raqamlari suriladi); F27–F29 — rasmdagi qolip «silikon»ga o'xshaydi, haqiqiy qolip surati faqat F29 da (qora PP);
  dekor — render o'rniga zavod suratlari (faqat ~6 dizaynda bor); KRN-005/007 profil chizmasi; K01/K04/K10/K11/K15/K17/K19–K25/K33–K35 kodlari.
- **Fasad qolip katalogi 89 bet: eski mahsulot katalogidagi hamma kod qolipi bilan (2026-12-09, `scripts/pdf/fasad-2026-12-07/README.md` oxiri)** — keep them:
  - +21 kod (BP-001…005, KRN-001/002/003/004×2/009/011/012, NL-002, PL-003/005/010/011/013, KPL-003/008), 10 bet tuzatildi; `build9.py` → `finish9.py`
    (bet raqamlari, mundarija qayta teriladi). Veb nusxa 94 MB (GitHub chegarasi 100 MiB — yana bet qo'shilsa `--max`/`--q` ni pasaytiring).
  - **Qolipni kodga moslashda relyefni mahsulot bilan solishtiring** (ariqcha/pog'ona soni, tartibi). Egasi kodlarni o'zi ham aniq bilmaydi;
    tasdiqlagan juftlaridan K10→KRN-001 va K23→KRN-011 baribir noto'g'ri chiqdi. Mos surat bo'lmasa — mahsulot profilidan Blender renderi
    (egasi ruxsati: «nimani topolmasang render qil»; `blender_qolip.py`, sutrang, fonsiz). Rad etilgan mosliklar ro'yxati README'da.
  - Katalog chizgilarining bir qismi qolipga mos emas edi (NL-002/003, KRN-002/003/004-18, KPL) — qolip toretsidan qayta chizildi
    (qolip katalogida va mahsulot katalogida — `sync9.py`). `scripts/3d/fasad/hm` (sayt 3D, QR sahifalar) hali eski chizgida — ochiq:
    katalogdagi QR ochadigan 3D model shu 21 kodda katalogdagi qolipdan farq qiladi.
  - Ochiq: saytda bu 21 kodning qolip sahifasi (2026-11-29 da `retire` qilingan — `restore` + rasmlar kerak); sokol SL-001/003 beti; F27–F29.
- **Yevrozabor qoliplari (2026-12-01, egasi: «maksimal sifat», `scripts/catalog-add-2026-12-01-yevrozabor.json`)**: 9 ta yangi zabor qolipi
  (Milli arka / doira / labirint, Ornament, G‘isht, G‘isht meandr, Tosh, Plitnyak, Tosh bloklar) + Z03 Reykalar rasmi — hammasi zavoddagi asl DSC
  suratlaridan (6000 px, perspektiva to‘g‘rilangan). Sahna = qolip relyefidan qurilgan beton seksiya (`scripts/3d/yevrozabor-2026-12-01/`, AI emas).
  Z01/Z02/Z04–Z09 ning faqat eski suv belgili rasmi bor — egasi surat bermaguncha o‘zgartirilmadi. Kod (Z..) yangi qoliplarga berilmagan.
  Eksport: **9 davlat** (Afg‘oniston qo‘shildi) — `integrations.ts` fallback; admin → Sozlamalar'da 8 yozilgan bo‘lsa, o‘sha ustun.
- **«Soty» qopqoqlari (2026-12-02, `scripts/catalog-add-2026-12-02-z-qopqoq-soty.json`, `scripts/3d/sahna/qopqoq-2026-12-02/README.md`)** — keep them:
  - Ikki yangi oq ABS qolip (egasining IMG_3941–3948 suratlari — faqat ma'lumot, saytga/katalogga QO'YILMAYDI): `soty-ustun-qopqogi`
    (to'rt qiyali piramida, X tizma) va `soty-ikki-qiyali-qopqoq` (uzun, tizma uzunasiga), bo'lim zabor, subtitle «Ustun qopqog‘i» / «Devor qopqog‘i».
    Rasmlar — suratdan o'lchangan naqshdan balandlik xaritasi (`hm.py`) → three.js (`scripts/3d/sahna/qopqoq.{html,js}`): qolip (`-qolip`),
    beton quyma (`-plitka`, model sahifasida «tayyor» rasm), sahna (`-sahna`, g'isht ustun + devor, hovli devori orqada). AI generatsiya yo'q.
  - **O'lchamlar NOMA'LUM**: saytda `size: null`, matnda «уточняется»; renderdagi o'lcham (piramida ≈ 450 mm, ikki qiyali ≈ 320×640 mm, olti burchak
    uchidan-uchiga 70 mm) TAXMINIY — egasi haqiqiy o'lchamni bersa `hm.py` dagi `S/W/L/HT` ni va `patch` ni yangilang. Niqoblar «kompozitsiya alfa» (sha bilan).
  - Katalog (`yevrozabor-2026-12-01.py`): panellardan keyin 2 ta qopqoq beti (23 bet), eskizlar `cap_svg()`; kirish rasmlari `$KQ/{studio,inset,sc}`.
- **Yevrozabor + skameyka: bitta katalog, «chok»siz qoliplar (2026-12-02, egasi)** — keep them:
  - Oq qoliplar o‘rtasidagi vertikal tasma CHOK EMAS — zavod tom ustunining soyasi (qolip bir butun). `scripts/3d/yevrozabor-2026-12-01/`
    `deseam_all.py`: tekis relyefli qoliplarda `relight.py` (soya log-domenda olinadi, haqiqiy relyef saqlanadi), tosh bloklar va g‘isht
    qatorlarida `quilt.py` (shu qolipning boshqa joyidan yo‘naltirilgan parcha + Poisson). Davr bo‘yicha siljitish (`deseam.py`) chok
    joylashuvini buzgani uchun ishlatilmaydi. Qora PP: tomchi/chang nuqtalari inpaint, osmon aksi tekislanadi. Yangi surat kelsa — 100% kesmada tekshiring.
  - Sahna: `scripts/3d/sahna/fence.html` (three.js, HDRI bog‘, quyosh/soya, brusçatka, poydevor), 1500×2120, birinchi ustun kadrda.
  - **Ustunlar jigarrang** (2026-12-08, egasi): beton ustun + qopqoq `#6a4c3d` (shokolad) — panel kulrang qoladi. Qayta render shart emas
    (aktivlar yo'q): `fence.js` `mask=1` (o'sha kamera, ustun oq / qolgani qora) → `ustun_rang.py <sahna> <niqob> <chiqish> 6a4c3d`
    (yorug'lik/soya saqlanadi, beton faktura 35%). Yangi sahnaga ham shu rang. PDF'da sahna XObject'lari almashtirilgan (muqova + 9 bet).
  - **Kamen (yevrozabor-tosh) to'g'rilandi** (2026-12-08, egasi: «qolip va natija egri»): `rect.py` dagi DSC00131 burchaklari yuqoridagi
    qo'shni qolip gardishiga tushgan edi. Endi gomografiya ichki tosh maydoni burchaklaridan (801,611 · 4840,440 · 4867,1328 · 802,1449;
    haqiqiy nisbat ~4.7 — ikki yo'qolish nuqtasidan), cast CROP (66,140,3934,1046), soya tasmasi 2800–2990. Sahna to'liq qayta render
    qilinmadi: `fence.js` `mask=2` (panel yuzasi niqobi) + faqat panellar yangi tekstura bilan render → eski sahnaga qo'yildi
    (tekshiruv: o'zgarmagan naqsh_tor paneli qayta renderda Δ=0.05). HDR (`garden_nook`) qayta yuklandi; conc/pave/lawn o'rnida tekis
    vaqtinchalik tekstura (panel hududiga ta'sir qilmaydi).
  - **Skameyka qoliplari va natijalari: naqsh aniq** (2026-12-08, egasi: «gullari bilinmayapti, kir»): `skameyka/enhance.py` — past
    chastotali yorug'lik tekislanadi (oq qolip toza oq, qora — bir xil grafit), relyef nisbati kuchaytiriladi, suv tomchisi/chang nuqtalari
    olinadi; `skameyka/sc_enh.py` — natija suratida faqat oq beton yon devorda lokal kontrast + tekis joydagi chang. Panjara sahnasi
    (o'zi tiniq) va Klassik saytdagi rasmi o'zgarmagan. AI ishlatilmagan.
  - **Alohida skameyka katalogi yo‘q**: skameyka qoliplari (Klassik S02, Usimlik S04, Panjara S07, Royal, Komfort, Modern) shu katalogda;
    `catalogKeyForSection('skameyka')` va tayyor skameyka/zabor → `yevrozabor`; `sps-katalog-skameyka.pdf` o‘chirildi (301 → yevrozabor PDF);
    flip tab: «Еврозаборы и скамейки». S02/S04/S07 nomi — `catalog-add-2026-12-02-z-skameyka.json` `patch` (slug o‘zgarmagan).
    Skameyka qolip rasmlari zavoddagi DSC00141–00153 dan rembg kesma (`skameyka/`), sahna — asl DSC surat; Klassik rasmi va Panjara sahnasi o‘zgarmagan.
  - Katalog: `scripts/pdf/yevrozabor-2026-12-01.py <web|max>` (A4 yotiq, 21 bet; yevrozabor 10 + skameyka 6). Model raqami («№») va «2026» yo‘q.
- **Tayyor skameyka va urnalar (2026-12-14, egasi)**: yevrozabor + skameyka PDF'iga 4 bet «Готовые скамейки и урны» (S-001…S-020,
  U-001…U-004 — egasining narx jadvalidagi kodlar; narx yozilmaydi) — 22–25-betlar, «ЗАКАЗ» oxirida, jami 26 bet.
  `scripts/pdf/skameyka-tayyor-2026-12-14.py` (rasmlar — egasining «SPS_24_unikal_model_HD» arxivi, repoda yo'q) → `qpdf --pages`
  bilan eski 1–21 + yangi 4 + eski 22. Saytda bu mahsulotlar hali yo'q (faqat PDF).
- **Sutrang qoliplar katalogi 2027 (2026-12-14, egasi)** — keep them:
  - `public/catalog/pdf/sps-sutrang-qoliplar-2027.pdf` (o'zbekcha, 60 bet, 55 qolip; Telegram nusxasi, linearized). Maket va manba
    sayt repozitoriysida yo'q (`sk/sps-katalog`: `data/make_data.py` → `build.py`). `CATALOG_PDFS` kaliti `sutrang`:
    fasad / termopanel / fasad dekor bo'limida **uz** tilida shu ochiladi, ru/en da — ruscha `fasad` (`catalogKeyForSection(sec, lang)`).
  - **2026-12-23: yangi nashr — 78 bet, 87 qolip** («Fasad dekori uchun qoliplar. Katalog 2027»; fayl nomi eski, `?v=20261223c`).
    Bir xil shakldagi, faqat o'lchami boshqa qoliplar bitta betda; juft qoliplar birga; «3D maket» belgisi (21 bet) — fasad sahnasi
    3D da qurilgan betlar. Qolip rasmi iloji boricha egasining surati (egasi, 2026-12-23: «qoliplar tabiiy bo'lsin, yo'qlarini generatsiya»);
    qolipning o'zi 3D model bo'lgan betlar 10 ta («Qolip · 3D»: Q-53, Q-54/71, Q-61, 62, 63, 66, 67, 68, Q-73, Q-81) — surat kelsa almashtiring. Veb nusxa: `compress_catalog.py --max 2000 --q 82 --ss 0 --recompress` (93 MiB — **chegaraga yaqin**,
    bet qo'shilsa `--q` ni pasaytiring). Pilyastra betlari (Q-53, Q-71/Q-54): natija — mijozning mahsulot katalogi PDF'idagi sahnaning o'zi
    (PL-016 83-bet 1726×2480, PL-005 73-bet 1640×2356; `pdfimages` bilan olinadi — sayt `r_04.jpg` dan tiniqroq), mahsulot rasmi —
    mijozning o'z renderi (Drive «tayyor render / karnizla»). Bu betlarga o'z 3D fasadimizni qo'ymang (egasi rad etdi). Q-61…Q-95 kodlari va Q-01 / Q-40 o'lchamlari egasi tasdig'ini kutmoqda — sayt kartochkalariga
    ko'chirilmadi. Dekor (FSD) betlarida egasining o'z sahnasi va studiya renderi — 3D render bilan almashtirmang (egasi rad etdi). **Diqqat**: FSD-001/002/007/009/011/013/015 xaritalarida
    chetda baland devor bor — STL qolipdan olingan, mahsulot relyefi shu xaritaning teskarisi va ko'zgusi (`gen3d_fasad.py` buni hisobga
    olmaydi — saytdagi 3D mahsulot shu kodlarda teskari bo'lishi mumkin, tekshirish kerak). Q-04, 08, 21, 22, 29, 30, 34, 37, 41, 56 o'lchamlari noma'lum («so'rov bo'yicha»).
  - 15 ta qolip rasmi sutrang suratiga almashtirildi (fayl nomi o'zgarmagan → baza sync kerak emas): TP-001/003/004/007/008/009/012,
    FSD-001/002, NL-001, PL-006/007/008, KPL-006, SL-002 — faqat katalog bilan TASDIQLANGAN juftlar. WebP to'g'ridan-to'g'ri yozilgan
    (1200², 86% to'ldirish); `termopanel-tp-012-…-mold-a.webp` pipeline fayli — manba/niqob o'zgarsa `models:images` uni qayta yozadi.
  - Taxminiy juftlar (karniz, kapitel, pilyastra — ~28 ta) saytga qo'yilmadi: ichki en/chuqurlik o'lchanmaguncha kod aniq emas.
  - TP-010: egasining bukletida nomi «25×50 Билайн», rasmi g'ovak faktura — ochiq savol. KRN-004 kodi bukletda ikki mahsulotda.
  - SL-003 qolipi = Q-56 (ko'p pog'onali ramka; saytdagi SL-003 rasmi — egasining o'z surati), Q-29 emas.
- **Fasad konstruktori («Lego») va katalog QR'lari (2026-12-25, egasi; `tests/fasadLego.test.js`)** — keep them:
  - `/{lang}/facade-builder` — 3D uy devoriga SPS mahsulotlarini terish: devor (termopanel/bilayn), dekor, pilyastra, kapitel, karniz, deraza (yon + tepa/ost),
    sokol. Kod: `src/components/lego/` — `pieces.ts` (82 detal, o'lchamlar katalogdan), `layout.ts` (devor sxemasi, sof hisob, testlanadi), `engine.ts`
    (three.js, faqat dynamic import), `FacadeBuilder.tsx` (UI), `text.ts` (3 til), `links.ts` (server: detal → sayt sahifasi).
  - Detallar `public/3d/fasad-lego/` — `npm run 3d:lego` (`scripts/3d/fasad-lego/gen.py`: `public/3d/<id>/mahsulot.glb` → yengil shakl + 1 mm/px relyef
    normali; profil — aniq ekstruziya). Fayl mazmuni o'zgarsa `engine.ts` dagi `V` (`?v=`) ni oshiring. 6 ta qolipning 3D paketi yo'q (g'ovak-ramkali,
    g'ovak-tarqoq, donador-tokchali, tishli-karniz, sokol-bir, sokol-ikki) — surat va chizmaga qarab `gen.py` da modellangan; `size: null` = o'lcham egasidan kutilmoqda.
  - **Bosma katalogdagi QR'lar `https://spsplast.uz/q/<kod>` ga olib boradi** (`src/app/q/[id]/route.ts`, 307). Kitob bosilgach o'zgartirib bo'lmaydi: `/q/` qoidasini va
    `pieces.ts` dagi `id` larni O'CHIRMANG / nomini almashtirmang (test ro'yxati bor). Noma'lum kod — konstruktor odatiy holatda ochiladi.
  - Devor asosi tanlanadi (`walls.ts`, katalog 3-betidagi 6 asos) va har detal tartib bilan o'rnatiladi: yupqa qatlam → yelim → panel (egasi, 2026-12-25).
    Yelim — `engine.ts` da canvas niqob (`drawMask`), fakturalar Poly Haven (CC0) dan `scripts/3d/fasad-lego/walls.py`. Bo'sh joylar faqat hoshiya bilan
    ko'rsatiladi — devorni bo'yab yopadigan to'la rang qaytarilmasin.
  - Eski bosma kataloglar QR'i `/3d/<id>` ni ochadi — fasad sahifalarida «Собрать на фасаде дома» tugmasi (`npm run 3d:lego-link`, idempotent; tashqi pipeline qayta eksport qilsa ishga tushiring).
  - Telefonda uy tepada qotib turadi (`.lg-stage` sticky, `.lg` da `overflow: clip` — `hidden` sticky'ni buzadi); `touch-action: pan-y` — sahifa aylanadi.
  - KPL-007 = 125×200, KPL-008 = 125×350 (eski bukletdagi 400×1200 / 500×1200 xato edi) — `catalog-add-2026-12-25-z-kapitel.json`.
- **AI yordamchi — yashil tugma (2026-12-25, egasi; `docs/ASSISTANT.md`, `tests/assistant.test.js`)** — keep them:
  - `MessengerFab` → `AssistantFab` (kichik qobiq) → oyna birinchi bosishda, `@elevenlabs/client` birinchi savolda yuklanadi. Oyna `createPortal` bilan `body` da.
  - Agent ID ochiq (maxfiy emas), himoya: ElevenLabs'dagi domen ro'yxati va kunlik chegara. API kalitni saytga QO'YMANG.
  - Zayafkani agent o'zi yubormaydi — to'ldirilgan formani mijoz tekshirib yuboradi (ovozdan telefon xato eshitilishi mumkin).
  - CSP: `connect-src` da `api.elevenlabs.io`; worklet'lar `public/vendor/elevenlabs/<versiya>` da (CDN emas); `Permissions-Policy: microphone=(self)`.
- **Bruschatka va skameyka kataloglari — bosmaga tayyor nashr + hamma trotuar modeli 3D/lego (2026-12-25, egasi)** — keep them:
  - **Trotuar PDF** (`scripts/pdf/fix22-2026-12-25.py`, 128 bet, 94,7 MiB): 76-bet Эксклюзив — haqiqiy qolip (egasining IMG_3939 suratidan relyef,
    `scripts/3d/sahna/eksklyuziv-2026-12-25/`), 40/42/77/119-betlardagi suv belgisi va telefon izi olindi, 9 betda eskiz o'lchamlari, 18 betda umumiy QR o'rniga
    modelning o'z 3D sahifasi (`/3d/t113`…`/3d/t130`). **Bu manzillar bosmada — o'chirmang va raqamini almashtirmang.**
  - **3D paketlar t93–t135** — `scripts/3d/trotuar/` (`models.py` — kontur/o'lcham/terilish/qolip suratidagi burchaklar, `gen.py` — GLB): relyef haqiqiy qolip suratidan,
    terilish katalog natijasidagidek (ustma-ust tushish 0 — gen.py har modelda chop etadi). Yangi trotuar modeli = `models.py` ga yozuv + `EXTRA_3D` (build_models_2027.py).
    Tartib: `gen.py` → `models:build` → `node scripts/3d/trotuar/pages.mjs` → `3d:tering` → `3d:fit` → `node scripts/gen-3d-photos.mjs` → `catalog3d:build`.
    Lego yo'q: Дубай окружность (o'lchamlari noma'lum), bordyurlar (terilmaydi), gidroponika lotogi.
  - `pages.mjs` barcha trotuar QR sahifalarining nomi, o'lchami, 1 m² sonini `data/models-2027.json` dan oladi va «Оставить заявку» / WhatsApp tugmalarini qo'yadi —
    katalog o'lchami o'zgarsa qayta ishga tushiring (qo'lda tahrirlamang). Lotok kartochkasi plitkaning o'z rangi va shaklida (`outline()` — `tering/builder.js`).
  - **Sayt = bosma katalog**: 74 trotuar modeli `catalog-add-2026-12-25-z-trotuar-katalog.json` (`patch`) bilan tenglashtirildi. `tiles[].cap` — qolipdagi katak soni,
    kalkulyator har o'lchamni `per / cap` bilan hisoblab qo'shadi. Афсона va Юлдуз (звезда) da `per` — QOLIPLAR soni (bitta yulduz = 6 romb), shuning uchun `cap: null`.
  - **Skameyka** (`scripts/3d/skameyka-2026-12-25/`): 6 qolip va 5 natija egasining 6000×4000 asl suratlaridan qayta ishlangan (rang tabiiy, chet to'liq, AI yo'q); qora qolip — och fonda,
    krem qolip — to'q fonda. Komfort natijasi — 116-kadr. 22–25-betlardagi rasm foni toza oq.
  - Ochiq (egasidan): `docs/data-questions-katalog-2026-12-25.md`.
- **Jami 4 ta katalog (2026-12-26, egasi)** — keep them: 1) Bruschatka qoliplari (`trotuar`), 2) Fasad qoliplari (`fasad` = `sps-fasad-dekori-qoliplari.pdf`,
  85 bet, o'zbekcha, hamma tilda), 3) Tayyor fasad (`fasad-mahsulot`), 4) Skameyka va zabor qoliplari (`yevrozabor`). Beshinchi katalog qo'shmang (test sanaydi).
  Ruscha 89 betlik `sps-katalog-fasad.pdf` olib tashlandi: fayl → 301, `?c=sutrang` → `fasad` (`CATALOG_ALIASES`).
  - Mijozga (Instagram) har katalogning o'z Google Drive havolasi beriladi — yengil telefon nusxasi (13–44 MB, 1100 px), QR'lari bosiladigan havola.
    Bosma nusxalar (3 mm vylet) Drive'da alohida «Bosma uchun (tipografiya)» papkasida. Ikkalasi ham repoda yo'q; sayt PDF'i o'zgarsa Drive'dagini ham yangilang.
- **Kataloglar 3 tilda, mijozga sayt havolasi beriladi (2026-12-26, egasi; `tests/catalogLinks.test.js`)** — keep them:
  - 4 katalog × uz/ru/en = 12 PDF. Manba til nusxasi (nomida til yo'q) — eng yuqori sifat; tarjimalar (`-uz` / `-ru` / `-en`) telefon nusxasidan:
    `scripts/pdf/tarjima-2026-12-26/README.md`. Asl katalog o'zgarsa tarjimalarni ham qayta yasang va `catalogPdf.ts` dagi `V` ni oshiring.
  - Mijozga: `spsplast.uz/k/<slug>-<til>` (`bruschatka`, `fasad`, `tayyor-fasad`, `zabor-skameyka`) → `/{til}/catalog/flip/<slug>` (utm bilan, hisobotda
    ajralib turadi). Bu manzillar tarqatilgan — O'CHIRMANG / nomini almashtirmang. Drive — faqat zaxira. Havola rasmi: `public/images/site/katalog/`.
  - Tarjima nusxalaridagi QR'lar tilni biladi: `/q/<kod>?l=`, `/3d/<id>/?l=` (`public/3d/assets/i18n.js`, `npm run 3d:i18n` — sahifalar qayta eksport qilinsa ishga tushiring).
- **Muqova: «Relyef» (2026-12-26, egasi tanladi; `scripts/pdf/muqova-2026-12-26/README.md`)** — keep them: to'rttala katalogda bitta tizim —
  chapda tekis panel (logo, nomi, spsplast.uz), o'ngda relyef: bruschatka qora, fasad qoliplari qizil, tayyor fasad krem, zabor/skameyka kulrang. Orqa muqova
  (1–3) shu relyefning davomi; 4-katalogning oxirgi beti — «Как заказать формы», almashtirilmaydi. Muqovaga yil, model soni, raqam yozilmaydi.
  Muqova sayt, telefon va bosma nusxalarga birga qo'yiladi (`swap.py`). Bosma: `bosma_vylet.py` betning o'z vyletini (TrimBox) ishlatadi —
  2026-12-26 gacha fasad qoliplari bosma nusxasi A4 o'rniga 303×216 mm chiqqan edi.
- **Devor g'ishti qoliplari — haqiqiy surat (2026-12-26, egasi: «qolipini tabiiysini qo'ymagan»; `scripts/3d/sahna/devor-gishti-2026-12-26/README.md`)** — keep them:
  - `qoya-relyefli-gisht`, `qatlamli-relyefli-gisht`, `pogonali-gisht-paneli`: qolip = egasining surati (perspektiva to'g'rilangan, fon va qo'l olingan), quyma va devor
    relyefi shu suratdan olingan, terilishi qolipdagidek. Natija sahnasi — egasining asl fasad
    renderi (SPS karnizi, nalichnigi, pilyastri bilan), faqat devor yuzasi g'ishtga almashtirilgan (`comp.py`); o'ylab topilgan deraza/uy qo'ymang. Arxivdagi 3D model/renderlar taxminiy edi — qaytarmang. Fayl nomlari o'zgarmagan → baza sync kerak emas.
  - Fasad qoliplari katalogiga «Devor gʻishti» bo'limi qo'shildi (81–84-betlar, jami 85 bet). Betdagi QR'lar `/uz/catalog/facade/<slug>` ga olib boradi —
    bu uch slug'ni o'zgartirmang. O'lchamlar noma'lum («Soʻrov boʻyicha»); `chuqur-silliq-gisht` ning surati yo'q — egasidan kutilmoqda.
  - «4 ТАЛИ» → «4 ШТ» (F23–F25, tayyor fasad 5, 95–97-betlar; sayt nomi `catalog-add-2026-12-26-z-tali.json`, slug o'zgarmagan).
- **«FASAD MAHSULOT» (tayyor fasad) katalogi — bosmaga tayyor nashr (2026-12-25, egasi; `scripts/pdf/fasad-mahsulot-2026-12-25.py`)** — keep them:
  - Har model betida mahsulot BIR XIL och studiya oynasida (manba — saytdagi `tayyor-<slug>-scene.webp`, ya'ni katalog = sayt). Oldin yarmi oynasiz, sariq/pushti
    kesma edi; ularning rangi egasining krem renderiga moslandi (`scripts/extract/studiya_krem_2026_12_25.py`, AI yo'q).
  - 9–11-bet devorlaridagi suv belgi va telefon teskari hisob bilan olindi (g'isht/beton fakturasi asl), fon — bet rangi. 29/38-bet sahnasi (FSD-009) AI bilan
    buzilgan suv belgili nusxa edi — asl renderga almashtirildi. KPL-007 = 125×200. BP-005 sahnasi saytda ham suv belgisiz.
  - Ochiq: KRN-004 kodi ikki mahsulotda (18×120 va 35×120); «4 ТАЛИ / 6 ТАЛИ» — ruscha nomi egasidan.
- **3D ro'yxatlari mijozga tushmasin (2026-12-25)**: `Model3D` yozuvni prop bilan oladi (`model3dEntry()` — serverda); `*.generated` xaritalarni mijoz
  komponentiga import qilsangiz har model sahifasi 200 KB chegaradan oshadi (`tests/tering3d.test.js`).
- **Fasad dekori katalogi — yangi nashr (2026-12-25, egasi)**: `sps-fasad-dekori-qoliplari.pdf` (81 bet, `?c=sutrang`; eski `sps-sutrang-qoliplar-2027.pdf` dan 301):
  bo'limlarga ajratilgan, Q-kodlarsiz, yilsiz («2027» yozilmaydi), har qolip betida QR. Veb nusxa: `compress_catalog.py --max 2400 --q 88 --ss 0 --recompress --flate`
  (65 MB); bosma asl nusxa (134 MB, 3 mm vylet) repoda yo'q — egasida.
- **Trotuar PDF (veb nusxa) qo'lda yangilangan (2026-11-24)**: 7-bet (№004 Girih) — qolip va sahna rasmlari PDF ichida almashtirilgan (pikepdf,
  obyektlar 93/100; qolip `Multiply` bilan qo'yiladi — oq fonli JPEG kerak); 19-bet — yangi "Терраццо №2 · №3" (**№016**, novinkalar bo'limi oxirida, HTML → Chromium PDF, Inter).
  Undan keyingi 105 model **qayta raqamlangan** (Монако №016 → №017 … Вегас 2 №120 → №121) va bet raqamlari +1: eski raqam matni kontent oqimidan
  olib tashlangan (`26.66 Tf` = model raqami, `6 Tf` = bet raqami; glif → raqam xaritasi bet raqamlaridan tekshirilgan), yangisi shaffof qatlam
  (`add_overlay`) bilan qo'yilgan. Sayt kodlari bu raqamlarga bog'liq emas. Avval bosilgan nusxalarda raqamlar bittaga farq qiladi. Jami 129 bet. Bosma (150–200 MB) asl fayl repoda yo'q — u alohida yangilanishi kerak, aks holda bosma va veb nusxa farq qiladi.
  **2-tahrir (o'sha kuni)**: 4–19-betlar (№001–016) yangi nomlar/o'lchamlar bilan. Usul: chap yarim forma oqimidan sarlavha guruhi (15.33 px nom,
  "НОВИНКА" belgisi, ost yozuv) va tana (eskiz + jadval: fon naqshidan keyingi `q…` dan sarlavha to'rtburchagigacha) kesib olinadi, o'ng yarimdagi
  yorliq (`… 18 re f` + `6 Tf` matni) olib tashlanadi, ustiga Chromium'da px-aniq terilgan shaffof qatlam qo'yiladi (forma XObject, `cm 1.00053792 0 0
  0.99888095` — asl PDF ham shunday cho'zilgan; px o'lchamlar: yorliq 5.46/ls 1.088, qiymat 8.39, nom 15.33/ls 1.992, Inter SemiBold; satr asosi =
  `top + 0.86378·fs`). Ikki qatorli sarlavha bir qatorga tushsa sarlavha balandligi 82 → 64 px (№001, №015). №016 Terratsso beti to'liq qayta terilgan
  (3 qolip, h 50), №015 da qolip va sahna rasmi almashtirilgan. Matn qatlami toza (pdftotext eski nomlarni ko'rsatmaydi).
  **3-tahrir (o'sha kuni)**: bordyurlar ikki betga ajratildi — 18-bet №015 Бордюр Версаче, 19-bet **№016 Бордюр Версаче сетка** (to'liq yangi bet);
  Terratsso **№017** (20-bet), undan keyingi 105 model yana +1 (Монако №018 … Вегас 2 №122), bet raqamlari +2. Jami **130 bet**, 42.6 MB.
  Bosilgan nusxalarda №016 dan boshlab raqamlar ikkitaga farq qiladi.
- **Bosh sahifa v3 — «qolip → natija» (2026-12-26, egasi: «juda xom», `tests/home2027.test.js`)** — keep them (v2 «santehnika-online» o'rniga):
  - Tartib (`src/app/[lang]/page.tsx`, CSS `.hx-*`): `MoldStage` (qolip + undan terilgan hovli, 6 model, `STAGE`) va raqamlar → yo'nalishlar mozaikasi
    (`DIRS`, trotuarda teg havolalari) → bitta tabli polka (`HomeTabs`, `#yangi`; eski 4 ta polka o'rniga) → raqamli fasad (`FACADE_PARTS`,
    `/facade-decor?kind=…`) → ishlaydigan kalkulyator (`HomeCalc` → hajmi bilan `/request` ga) + uch qadam → natijalar (`GALLERY`) → 9 davlat → sharhlar → zavod + FAQ.
  - `MoldStage` ga faqat tirik sahnali va qolip kesmasi bor model qo'shing (test); faqat birinchi juftlik SSR'da (LCP), qolganlari navbati kelganda yuklanadi.
  - Mozaika rasmlari (egasi, 2026-12-26): bruschatka = qizil terrasa (Labirint sahnasi, qora-oq Terratsso EMAS); fasad g'ishti = SPS karnizi, kapiteli va deraza bezagi
    ko'ringan fasad (`fasad-qoya-relyefli-gisht-scene`); «3D» belgisi chapda — o'ngda karnizni yopardi.
  - Fasad raqamlari rasm foizida: rasm KESILMAYDI (`aspect-ratio: 2559 / 1568`) — balandligini o'zgartirsangiz raqamlar siljiydi. Render rasmda «3D vizualizatsiya» belgisi turadi.
  - Matnlar `pages.home.v3` (3 tilda); `HeroSlider` / `HomeShelf` va `home.v2` o'chirilgan. Model soni ko'rsatilmaydi (egasi qarori).
- **Tezlik (2026-12-26, egasi: «raketaday tez», `tests/tezlik.test.js`)** — keep them:
  - **Sabab**: `next/image` har rasmni birinchi so'ralganda AVIF qiladi, kesh konteynerda — har deploy'dan keyin bo'sh (birinchi mehmonda bosh sahifa LCP 2,2 s, tayyor keshda 0,7 s;
    lokal, 4G taqlidi). `src/instrumentation.ts` → `src/server/imageWarmup.ts`: server ishga tushgach bosh sahifa, katalog, bo'limlar to'liq, model sahifalarining birinchi ekrani
    (~1700 fayl, bittadan, dam olib) tayyorlanadi; o'lchamlar HTML'dan (`src/lib/imageSizes.ts`). O'chirish: `IMAGE_WARMUP=0`; CI'da ishlamaydi. Lokal o'lchovda ham `IMAGE_WARMUP=0` qo'ying.
  - Coolify'da `/app/.next/cache/images` ga doimiy disk (Persistent Storage) ulansa, kesh deploy'dan o'tadi: manbasi o'zgarmagan rasm qayta kodlanmaydi (Next upstream ETag bo'yicha solishtiradi).
  - Havolalar — oddiy `<a>` (to'liq o'tish), shuning uchun `SpeculationRules` keyingi HTML'ni oldindan oladi. **Faqat `prefetch`** — `prerender` tashrif/analitikani ikki marta sanaydi.
  - GA4 va Metrika kutubxonasi sahifa yuklangach keladi; navbat (`dataLayer`, `ym.a`) avvalgidek ochiq, voqealar yo'qolmaydi. `HomeTabs`: yashirin tab kartochkalari HTML'da yo'q (elementlar 2551 → 1071).
- **SEO + GEO (AI qidiruv), 2026-12-26** — keep them:
  - Asosiy so'zlar: bruschatka, trotuar plitkasi, qolip, fasad, termopanel, termodekor — H1/`<title>`/FAQ da. **Bo'lim H1 = `seo.sectionMolds`** («Формы для тротуарной
    плитки и брусчатки»), faqat bo'lim nomi emas: sahifa plitka emas, qolip sotadi.
  - FAQ (`home.v3.faq`) → sahifa, `FAQPage` JSON-LD va `/llms.txt` (`src/app/llms.txt/route.ts`, statik) — uchalasi bitta manbadan. Faqat tasdiqlangan faktlar.
  - Organization JSON-LD: `@id`, `alternateName` (Stone Profy Servise), `areaServed` = O'zbekiston + `EXPORT_COUNTRIES` (test sanaydi), `knowsAbout`.
  - **Afg‘oniston** 9-eksport sahifasi (`/export/afghanistan`); davlat qo'shilsa birga yangilang: `EXPORT_COUNTRIES`, `AREA_SERVED`, 3 ta `partners.countries` + `COUNTRY_DIALS`, `phone.ts` `LENGTHS`.
  - Kodda hal bo'lmaydigan qismi (Google Business, Yandex Бизнес, kataloglardagi eski yozuvlar, sharhlar): `docs/unresolved-questions.md` 1.20.
- **ESKIRGAN (2026-12-25 dan och fon, yuqorida) — tayyor mahsulot rasmi grafit fonda** (`.sps-card--ready`, `.hm-secs--ready`, `.rd-gal__*`, `.rc--ready`): mahsulotlar och
  (krem, oq beton) — och fonda ko'rinmay qolardi; rasm `contain` (kesilmaydi).
- **"Natija" sahnalari tiniq (2026-11-29, egasi: sifat birinchi o'rinda)** — keep them:
  - Kartochkadagi natija oynasi `sceneSm` (720 px) ni `sizes=200px` bilan olardi: tor-baland oynada yotiq sahna `cover` bilan
    ~2–4× cho'zilib xira chiqardi. Endi to'liq `scene`, `PANE_SIZES` = 50vw / 55vw / 480px, `quality={90}` (`ProductCard.tsx`).
  - Sahna eng uzun tomoni 1400 → **2600** (`SCENE_W`, `build_models_2027.py`; kichik manba kattalashtirilmaydi).
  - Model sahifasi sahnasi KVADRAT oynada `cover`: yotiq rasm balandlik bo'yicha to'ldiriladi → 2x ekranda ~1400 px balandlik kerak.
    Shuning uchun `sizes="(max-width: 1100px) 150vw, 1150px"` va `deviceSizes` ga 2560 qo'shilgan; `r_04` asl renderning TO'LIQ kadri
    (kesilmagan — balandlik yo'qolmasin). Termopanel va 120×40 dekor asl renderlari atigi 1800×1273: bundan tiniq bo'lmaydi,
    kattaroq (3508 px) render kelsa `r_04.jpg` ni almashtiring. Manba xaritasi: sessiya fayli `fqlive/sahna_asl_manba.json` (repoda emas).
  - 48 ta fasad/termopanel/dekor `public/3d/<id>/r_04.jpg` 1400 px, suv belgili va AI bilan qayta ishlangan nusxa edi (dekor naqshlari
    buzilgan). Endi **egasining asl renderidan** (1800–3508 px, bosma PDF ham shundan) to'liq kadr, hech qanday AI
    ishlovisiz; 2600 px dan kattasi kichraytirilgan. Fayl nomi o'zgarmagan → baza sync kerak emas.
    **AI bilan "tiniqlashtirilgan" nusxalarni (krea va h.k.) ISHLATMANG** — egasi rad etdi: deraza/parda va g'isht choklari chaplanadi.
    **Sahna = bosma katalogdagi sahna** (egasi, 2026-11-29: "katalogda qanaqa bo'lsa, shunaqa"): har mahsulotga katalog beti
    (`fsd/focus.py` + `sc/NNN.jpg`) ishlatgan asl render, mahsulot markazda. Oq fasadli `30x60_*_render.png` larni QO'YMANG (egasi rad etdi).
    `pl-006/007/008` — asl render yo'q, katalog kesmasining o'zi (1420×2040).
  - Saytdagi fasad PDF endi rasterlanmagan: vektor matn + rasmlar 2000 px q82 (`compress_catalog.py --max 2000 --q 82`).
- **Fasad 3D modellari aniq xaritadan (2026-11-29, `tests/fasad3d.test.js`)** — keep them:
  - Model sahifasidagi "3D ko‘rinish" va QR sahifalar uchun 53 ta fasad / termopanel / fasad dekor mahsulotining
    `public/3d/<id>/{qolip,mahsulot,terilgan}.glb` fayllari endi `scripts/3d/fasad/` (README.md) dan: egasining STL va
    AutoCAD chizmalaridan olingan balandlik xaritasi (`hm/<p>.npz`) → `npm run 3d:fasad`. 2026-11-14 dagi tashqi paketda
    bu modellar suratdan chamalangan edi (egasi: "3D lari eskicha"). Fayl nomi / o‘lcham / o‘qlar o‘zgarmagan.
  - "Obyektda" tabi (sayt + QR sahifa): faqat bosma katalogdagi sahna `r_04.jpg`. Eski `r_03/r_05/r_10..12` (eski 3D
    modeldan renderlar, ba'zisida naqsh boshqa) fayl sifatida qoladi (`build_3d_catalog_2027.py` ro‘yxatga oladi), lekin
    ko‘rsatilmaydi — `node scripts/gen-3d-photos.mjs` (QR sahifa galereyasi va posterini ham shu tozalaydi).
  - Tashqi 3D pipeline bu sahifalarni/modellarni qayta eksport qilsa: `npm run 3d:fasad && node scripts/gen-3d-photos.mjs`.
  - Zabor, skameyka, dekor (`z*`, `s*`, `d*`) 3D modellari hali eski paketda (aniq xarita yo‘q).
  - **Telefonda model kadrdan chiqmaydi (2026-12-23, `tests/fit3d.test.js`)**: `camera-orbit … 72%` keng ekran uchun tanlangan — tor (tik)
    ekranda uzun mahsulot (karniz, pilyastra, yevrozabor) ikki chetidan kesilardi. `public/3d/assets/mv-fit.js` model yuklangach kamera
    masofasini modelning istalgan aylanish burchagida sig‘adigan qilib oshiradi (faqat oshiradi: kadrning 90% idan kam joy olgan model
    o‘zgarmaydi). Keng ekranda ham ishlaydi — baland «terilgan» devor (fasad dekor, yevrozabor) kompyuterda tepa-pastdan kesilardi.
    QR sahifalarga `npm run 3d:fit` (`scripts/3d/fit-viewer.mjs`, idempotent) ulaydi, sayt komponenti (`Model3D.tsx`) ham shu faylni
    yuklaydi. Tashqi pipeline sahifalarni qayta eksport qilsa: `npm run 3d:dark && npm run 3d:tering && npm run 3d:fit`. Fayl mazmuni
    o‘zgarsa `FIT_VERSION` (va `Model3D.tsx` dagi `?v=`) ni oshiring — `/3d/*` 7 kun keshlanadi.
- **Eng yuqori sifat — sayt rasmlari va PDF (2026-12-07, egasi: «hammasi eng tiniq»)** — keep them:
  - **ImageMagick 6.9.12-98 WebP yozishda `-quality` ni e'tiborsiz qoldiradi** (har doim libwebp standarti 75; JPEG'da
    ishlaydi). Shuning uchun 2026-11-25 dagi «sahna q92» ham, «kesma q82» ham aslida **q75** edi (fayl hajmi Pillow q75 bilan
    baytma-bayt teng chiqdi). Endi WebP faqat `encode_webp()` (`cutout_2027.py`: ImageMagick → PNG → Pillow) orqali yoziladi:
    sahna **q92**, qolip/plitka **q90**, alfa 100; `PIPELINE_VERSION = "3"`. Yangi skriptda `convert … -quality N x.webp`
    YOZMANG — `encode_webp()` ni chaqiring va natija hajmini q75 bilan solishtirib tekshiring.
  - Manbasi repoda yo'q statik rasmlar (tayyor fasad 80 ta, 2026-11-29 fasad qoliplari) eski q75 da qolgan — manba ZIP'i kelsa
    `build_ready_fasad_2027.py` qayta ishga tushsin (u ham endi `encode_webp`).
  - `next/image`: mahsulot/sahna/zavod rasmlarining hammasida `quality={90}` (standart 75 edi). Yangi `<Image>` ga ham qo'ying
    (logo va xarita bundan mustasno); `images.qualities` da 90 bor.
  - **Sayt PDF'lari** (`compress_catalog.py … --recompress [--ss 0|2]`): fasad qolip `--max 2400 --q 90 --ss 0` (68 MB),
    fasad mahsulot `--max 2400 --q 90 --ss 2` (84 MB), zabor/skameyka = MAX faylning o'zi (`qpdf --linearize`, 34 MB),
    trotuar `--max 1700 --q 82 --ss 2` (99 MB — **GitHub bitta faylga 100 MiB dan ko'p qabul qilmaydi**; MAX 342 MB, to'liq
    o'lchamda q74 ham 139 MB). MAX nusxalar saytga qo'yilmaydi — egasiga alohida beriladi. Trotuar PDF'iga bet qo'shilsa
    hajmni tekshiring; sig'masa `--max`/`--q` ni pasaytiring.
  - Varaqlagich (`FlipBook.tsx`): sahifa kanvasi 2000 px gacha (eski «2.2×» chegarasi A5 katalogni retina ekranda 1310 px da
    qoldirardi), lupa 3000 px (telefonda 2400). PDF rasmlari bundan katta bo'lsa ekranda farqi ko'rinmaydi, faqat og'irlashadi.
- **Rasm O'LCHAMI ham manba yetgancha (2026-12-07 kunduzi, egasi: «saytda tiniq emas, hammasi shunaqa»)** — keep them:
  - Sifat (q) ni ko'tarish yetmadi: xiralikning asosiy sababi fayl **o'lchami** edi. Model sahifasidagi kvadrat oyna retina
    ekranda ~1300 qurilma pikseli; `cover` bilan rasmning KICHIK tomoni shuncha bo'lishi kerak (yotiq surat — eni ≥ 1850).
    Yangi rasm qo'shganda faylni ochib o'lchamini tekshiring: `-scene`/`-foto` kichik tomoni ≥ 1300 bo'lmasa — manbani so'rang.
  - **78 trotuar sahnasi** (`media-src/live/*-sahna.jpg`, 1050×1400) bosma katalog MAX PDF'idagi asl nusxa bilan almashtirildi
    (1532×2160 / 1700×2400; o'sha rasmning o'zi, faqat katalog nisbati 0.708 ga kesilgan). Moslashtirish avtomatik
    (kichik nusxalar korrelyatsiyasi) + ko'z bilan tekshirilgan; ro'yxat `scripts/pdf/sahna-pdfdan-2026-12-07.json`.
    Antara sahnasiga tegilmagan (egasi tasdiqlagan maxsus render).
  - **Skameyka / yevrozabor** (`scripts/extract/hires_bench_fence_2026_12_07.py <ZIP papkasi>`): surat 1400 → 2600 px (manba
    4000 px), kesma 800 → 1600 px. Skript faqat o'sha manbadan yozilgan fayllarni almashtiradi (boshqa manbadan qayta yozilgan
    nomlar o'tkazib yuboriladi). Fayl nomlari o'zgarmagan → baza sync kerak emas.
  - Hali manba cheklagan (bundan tiniq bo'lmaydi, asl fayl kerak): PDF'da topilmagan ~40 trotuar sahnasi (1050×1400),
    dekor/skameyka/zabor 3D sahnalari (1168–1400 px), trotuar plitka kesmalari (800 px), tayyor fasad rasmlari (1100–1400 px).
- **Bosmaxona nusxasi (2026-12-08, egasi: «katalog qilib chiqaramiz, eng max»)**: `python3 scripts/pdf/bosma_vylet.py <MAX> <BOSMA>` —
  3 mm vylet (bet mazmunining vektor ko'zgu aksi, rasmlar qayta kodlanmaydi) + kesish belgilari + TrimBox/BleedBox; ranglar RGB.
  Fasad sahnalari ~180 dpi (manba 1800 px), karniz/pilyastr/kapitel asl renderlari 3508 px edi — sessiyada qolmagan, kelsa ~270 dpi.
- **Zabor / skameyka katalogi: takrorsiz, faqat PP, kodsiz (2026-12-07, egasi)** — keep them:
  - «Кирпич» va «Кирпич меандр» — BITTA qolipning qora va oq surati edi. Katalogda bitta bet («Кирпич», oq surat; 22 bet), saytda
    `yevrozabor-gisht` arxivga (`retire` → `yevrozabor-gisht-meandr`, nomi «G‘isht» / «Кирпич»; `catalog-add-2026-12-07-z-gisht-takror.json`).
    Bir qolipni oq va qora variantda ikki model qilib ko'rsatmang — yangi surat kelganda naqshni mavjudlari bilan solishtiring.
  - Material: yevrozabor va skameyka qoliplari uchun faqat **PP** (katalog va sayt: `isPpOnlySection()` — trotuar, zabor, skameyka).
    Fasad bo'limlari hozircha «PP / ABS».
  - Katalogda model kodlari (Z03, S02, S04, S07) yozilmaydi (egasi: «barcha kataloglarda kod/raqam bo'lmasin»). «Панжара» betida natija —
    skameyka (`PANJARA-sahna.jpg`), qolipning yaqin surati emas. Generator: `scripts/pdf/yevrozabor-2026-12-01.py max` (kirishlar repoda emas),
    veb nusxa `compress_catalog.py --max 2000 --q 82`. Soty qalpoq/parapet studiya rasmi — egasining suratidan (`$KQ/studio`).
- **Egasining qolip suratlari — fasad dekor, sokol, soty (2026-12-07, `scripts/pdf/fasad-2026-12-07/README.md`)** — keep them:
  - Egasi yuborgan toza (bir tekis fondagi) qolip suratlari **uning o'z materiali** — «generatsiya» deb o'tkazib yubormang,
    shubha bo'lsa SO'RANG (2026-12-06 da ikki zip shunday o'tkazib yuborilgan edi). O'lcham/chuqurlik eski katalogdan, rasm suratdan.
  - Qolip katalogi (68 bet): FSD-001…016 studiya kvadratida qora PP + oq ABS (suratdan) va asl betdagi mahsulot; KRN-005/006/007/008/010,
    NL-003, PL-002/004/014, SL-002/004 — bitta qolip. Och qolipda rembg ichini teshadi → niqob = qavariq qobiq yoki fon rangi kaliti.
  - Sokollar: SL-001 (4 kvadrat), SL-002 (3 kvadrat), SL-003 (kulrang ichma-ich ramka), SL-004 (2 maydon + valik), «Sokol» 650×300
    (1 uzun to'rtburchak). SL-001/SL-003 qoliplari qaytarildi (`restore` — yangi kalit, `catalog-sync.ts`). Eski SL-004 rasmi
    (maydon + 2 to'rtburchak) noto'g'ri edi; o'sha qolipning kodi hali aniqlanmagan.
  - Sokol sahnalari: egasi so'ragan — AI faqat MUHITNI almashtiradi (zamonaviy hovlilar), panel naqshi asl rasmdagidek qolishi shart
    va har safar ko'z bilan solishtiriladi (kvadratlar soni!). Saytda `-scene-3d` («3D vizualizatsiya») — haqiqiy surat deb ko'rsatilmaydi.
    Bu faqat sokol sahnalariga tegishli ruxsat: boshqa joyda AI «tiniqlashtirish» / generatsiya hamon taqiqlangan.
  - Yangi `gul-naqshli-dekor` (kodsiz, o'lchamsiz). Zabor katalogida soty qalpoq/parapet rasmlari egasining suratidan.
- **Fasad kataloglari: termopanel o'lchamlari birlashtirildi (2026-12-06, egasi)**: bir dizaynning 30×60 / 25×50 (/20×40) variantlari bitta betda (`scripts/pdf/fasad-2026-12-02/termo_merge.py`, README oxiri); qolip katalogi 68 bet, mahsulot katalogi 104 bet. Saytda termopanel modellari alohida URL bo'lib qoladi (`tp-0NN-<o'lcham>-<nom>`). Veb PDF: `compress_catalog.py --max 2000 --q 82`.
- **Sahnada hamma narsa SPS mahsuloti (2026-12-07, egasi: «sokollarni orqa foniga ham fasad — termopanel terib, hamma narsasi
  o'zimizniki bo'lsin, oyoq osti mos bruschatka»)** — keep them:
  - 5 ta sokol sahnasi (SL-001…004, Sokol 650×300; katalog 58–59 va mahsulot 90–93-betlar, sayt): sokol panellari o'zgarmagan,
    devor — SPS termopanellari (TP-009 Brilliant, TP-003 Bilayn, TP-001 Kirpich, TP-002 Gladkiy, TP-006 Kruglaya), yer — SPS
    bruschatkasi (Travertino 40×40, Gladkiy 18×36, Kirpich 10×20, Travertino 30×40, Nikolay gladkiy). Termopanel namunasi
    egasining aniq xaritasidan (`scripts/3d/fasad/hm`) chizilgan, bruschatka — saytdagi haqiqiy sahna; AI (Seedream) shu
    namunalar bilan tahrir qilgan. PDF: `scripts/pdf/fasad-2026-12-07/sokol_sahna_pdf.py`, sayt: `sokol_sayt.py`.
  - Yangi sahna qilganda shu qoida: fonda SPS'da yo'q material (g'isht devor, granit sokol, begona plitka) bo'lmasin.
    Ochiq: pilyastr betlari (masalan 49 — g'isht devor, 50 — granit sokol) hali eski sahnada.
- **Karniz profillari qolip suratidan (2026-12-07, egasi: «karnizlarda chizma va natija qolipga mos emas»)** — keep them:
  - KRN-005/006/007/008/010 ning AutoCAD xaritasi (`scripts/3d/fasad/hm/47–52.npz`) egasining qolip suratlariga mos EMAS edi
    (masalan KRN-005: suratda tepada keng yelka + pastda 2 zina, chizmada yo'q). Endi manba — qolip uchidagi kesim:
    `scripts/3d/sahna/karniz-2026-12-07/traces.json` (surat pikselida, ko'z bilan tekshirilgan) → `profil.py` → `profil.json`
    (mm; shakl suratdan, eni × chuqurlik katalogdagi raqam — suratdan mm o'lchab bo'lmaydi).
  - Shu profildan: katalog chizmasi (`chizma.py`, 900×900, eski uslub), «изделие» (`karniz.html`/`karniz.js` `m=cast`), sayt 3D modeli (`hm.py` → `npm run 3d:fasad`),
    sayt rasmlari (`sayt.py`: `public/3d/<id>/r_04.jpg`, `*-mahsulot-3d.webp`). PDF: `scripts/pdf/fasad-2026-12-07/karniz_pdf.py`
    (35–39-betlar; sahna tik, betning o'ng yarmini to'liq qoplaydi). Hammasi bitta profildan — chizma, natija va 3D bir-biriga mos.
  - **Sahna = egasining asl renderi (2026-12-08, egasi: «after renderlarni o'zim bergan edim, o'shalardan qil, hovli generatsiya
    qilma»)**: 2026-12-07 da qo'yilgan o'z sahnalarimiz (rustlangan devor + osmon, keyin SPS mahsulotlaridan qurilgan uy sinovi)
    rad etildi va olib tashlandi — PDF 35–39 / 52–55, 57 betlarida va saytda (`r_04.jpg`, `*-scene-3d.webp`, `/ready` `-fasad.webp`)
    asl render qaytarildi (`karniz_sahna_qaytar.py`). Skriptlarda `SAHNA = False` — sahnani qayta yozmaydi. Asl renderlardagi karniz
    qolip suratlariga ko'z bilan solishtirilgan — mos (tepada tokcha, kov, pastda zinalar). KRN-008 va KRN-010 ga egasi bitta render
    bergan («25 лик карниз фасадда») — ikkalasida bir xil sahna, alohida render kelsa almashtiring.
    Karniz uchun yangi sahna/uy GENERATSIYA QILMANG (AI ham, 3D ham) — egasi so'ramaguncha.
  - Haqiqiy mm (eni, chuqurlik, zina balandliklari) egasidan kelsa: `traces.json` ga tegmang, `W`/`D` ni yangilab zanjirni qayta yurgizing.
  - Mahsulot katalogi (52–55, 57-betlar: `karniz_mahsulot_pdf.py` — chap yarim betdagi mahsulot fon davri 504 px bilan o'chiriladi)
    va `/ready` tayyor karnizlari (`karniz_ready_sayt.py`) — mahsulot rasmi va chizma shu profildan, sahna asl render; `build_ready_fasad_2027.py` va
    `ready_hires_2026_12_02.py` bu 5 ta tayyor karnizni agent PNG'i bilan qayta yozmaydi. Tekshiruv (2026-12-07): qolip surati izi ↔
    chizma ↔ изделие ↔ sahna ↔ 3D xarita (`hm` = `profil.json`, farq 0 mm) — mos. KRN-001…004, 009, 011, 012 (faqat tayyor
    mahsulot, qolip surati yo'q) — tekshirib bo'lmaydi, agent rasmida qolgan.
  - **Mahsulot rasmi = egasining studiya renderi (2026-12-08, egasi: «hammasi shunaqa»)**: KRN-005/006/007/008/010 (+ KRN-004-35 mahsulot 51-bet, /ready) «изделие» (qolip katalogi 35–39, mahsulot
    katalogi 52–55, 57, sayt `*-mahsulot-3d.webp`, `/ready` `-tayyor-scene`) — `egasi_render.py` (egasining studiya JPG'lari 12_3 / 14_1 / 13_2 / 08 / 09 / 10_6
    — o'z och fonida, KESILMAGAN, egasi: «studiya renderini»; niqoblar `niqob/` faqat zaxira). Kodga moslash fayl nomi bo'yicha emas, profil shakli bo'yicha (README jadvali).
    15 ta suv belgili `public/3d/<id>/r_04.jpg` (krn-001…004, 009, 011, 012, nl-002, pl-003/005/010/011/013, kpl-003) egasining toza
    renderidan xuddi shu kadrga o'tkazildi (`scripts/pdf/fasad-2026-12-07/suv_belgisiz.py`, SIFT gomografiya, AI yo'q).
    Egasining katalogda yo'q renderlari (tishli karnizlar, penoplast/agraf kesimlari va b.) — kod so'ralgan, qo'shilmagan.
- **Termopanel / bilayn / dekor — egasining studiya renderi; sahnada strelka (2026-12-08, `scripts/pdf/fasad-2026-12-07/README.md` oxiri)** — keep them:
  - Mahsulot rasmi (qolip katalogi ИЗДЕЛИЕ, mahsulot katalogi chap yarim, sayt `*-mahsulot-3d.webp`, `/ready` `-tayyor-scene`) =
    egasining studiya renderi o'z och fonida, kesilmagan (`egasi_studiya.py`, karnizdagi kabi). Kodga moslash naqsh bo'yicha —
    egasining fayl raqamlari ishonchsiz. Render yo'q: TP-011, BP-005, FSD-008, FSD-013 (eski rasm qoldi).
  - Karniz / tyaga / kapitel sahnalarida mahsulot joyi kichik qizil strelka bilan (`strelka.py`; PDF'da vektor, saytda rasmda).
    Yangi sahna qo'ysangiz — strelkani ham qo'ying (`TIP`), aks holda mahsulot qayerda ekani bilinmaydi.
  - Bilayn BP-001…004 `r_04.jpg` dagi suv belgisi egasining toza renderi bilan almashtirildi; BP-005 hali suv belgili.
- **Takroriy title/description (2026-12-25, SEO monitoring)**: jonli sitemap'da 37 ta takroriy `<title>` (fasad dekor: KPL-001/007, PL-002/012/014, KRN-001…004 va `/ready` ikkilamchilari) — nom+o'lcham bir xil, kod yo'q edi. Endi `modelSeoTitle` kodni o'lchamdan USTUN qo'yadi (`· № KPL-001`), `readySeoTitle(…, code)` sig'sa kod qo'shadi, description'da `Nom (KOD)`. Kodsiz modellar o'zgarmaydi.
- **Model meta description (2026-12-12)**: qolip sahifasi tavsifi `modelDescription()` bilan nom bilan boshlanadi — oldin ~560 model sahifasi (bo'lim+o'lcham bir xil) takroriy description olardi. Nom allaqachon tavsifda bo'lsa yoki >160 belgi bo'lsa o'zgarmaydi.
- **Fasad qoliplari bosma katalog bilan tenglashtirildi (2026-11-29, `scripts/catalog-add-2026-11-29-fasad-jonli.json`)**:
  37 ta qolip (12 termopanel + karniz/tyaga/pilyastr/kapitel/sokol) rasmi 3D render o'rniga haqiqiy qolip suratidan
  (`*-qolip.webp`, fonsiz, 1200 px; eski `-qolip-3d` yo'llari `catalog-keep-2026-11-29.txt` da). Faqat render bo'lgan yoki
  qolipi mahsulot kesimiga mos kelmagan 27 ta qolip `retire` — arxiv + eng yaqin modelga 301 (BP→TP-003; F23–F26 — bo'limga).
  `apply_retire` dan keyin eski 301 zanjiri yangi joyga to'g'ridan-to'g'ri ulanadi; `catalog-import.ts` moved
  slug'larni qoralama qilmaydi. Fasad PDF — 72 bet.
- **PDF kataloglar + varaqlagich (2026-11-16)**: `public/catalog/pdf/` — 3 ta ruscha yotiq PDF (trotuar 2026-11-23 dan — A5 bosma katalog 128 bet, veb nusxa ~39 MB; fayli eski nom
  `sps-qoliplar-katalogi.pdf` (2026-11-26 dan; avval `…-2026.pdf`, 301 bor) bilan, fasad, skameyka+yevrozabor; ~26 MB, linearized). Barcha "PDF katalog" havolalari
  `flipHref()` (`src/lib/catalogPdf.ts`) orqali `/{lang}/catalog/flip[?c=fasad]` ga boradi — `FlipBook.tsx` (pdf.js legacy + page-flip,
  sahifalar Range bilan bo'laklab, faqat atrofdagilar chiziladi; worker `public/pdfjs/`, `?c=` brauzerda o'qiladi). Sahifa `noindex`.
  PDF yangilansa fayl nomini saqlang (yoki `CATALOG_PDFS` ni o'zgartiring). Katta (≥50 MB) PDF'lar repoga kirmaydi — yengil versiya.

- **JS hajmi 2026-11-23 (213–222 → 167–186 KB, `tests/speed2027.test.js` test 3)** — keep them:
  - **`'use client'` fayllarda `@/lib/ui`, `@/lib/pages`, `@/lib/catalog2027` va `dictionaries/{ui,pages}/<til>` ni qiymat
    sifatida import qilmang** (faqat `import type`). Ular uch tilning barcha lug'atini (~30 KB gzip) va modellar ro'yxatini
    (~15 KB) har sahifa JS'iga olib kirardi — error boundary, header va til almashtirgich layout'da.
  - O'rniga: UI matnlari — `useUi()` (`UiProvider`, `[lang]/layout.tsx` joriy tilning `catalog/alt/a11y/header/models`
    bo'limlarini beradi) yoki server ota komponentdan prop (`HeaderClient` `t`, `LangSwitch` `label` majburiy);
    yordamchilar — `@/lib/catalogCore` (ma'lumotsiz: turlar, bo'limlar, `modelName`, `calcMolds`…), `formatNumber`/
    `pluralCategory` — `@/lib/i18n`; localStorage ro'yxatidan model topish — `useModelLookup()` (katalog `import()` bilan
    kechiktirib, yuklanguncha `null` → "ro'yxat bo'sh" emas, yuklanish holati). Katalog soni — server prop (`total`).
  - `[lang]/error.tsx` matnlari `dictionaries/pages/error.ts` da (pages lug'ati ham shu obyektni ishlatadi; admin
    override `pages.error.*` ishlaydi). Istisno: `CompareBarPanel` (faqat ro'yxat bo'sh bo'lmasa `dynamic()`).
- **Bosma katalog 2026 → sayt (2026-11-23)** — keep them:
  - Prod katalog **bazadan** keladi. Har to'plam — `scripts/catalog-add-<sana>.json` (`add` — yangi modellar, `novinka: true`
    trotuar boshida; `refresh` — rasm yo'llari, `/media/` admin rasmiga tegilmaydi). **2026-11-24 dan deploy'da o'zi qo'llanadi**:
    `db:migrate:deploy` = migratsiya + `catalog-sync.ts --pending` — har fayl `catalog_sync_log` (migratsiya 0005) da sha bilan
    bir marta yoziladi, keyingi deploy'larda admin o'zgarishlari ustidan yozilmaydi; xato deploy'ni to'xtatmaydi (keyingisi qayta
    uradi). Fayl mazmuni o'zgarsa (sha) — qayta qo'llanadi. Qo'lda: `npm run catalog:sync -- <fayl>`. Muammo: 2026-11-23 gacha
    sync qo'lda edi va hech kim ishga tushirmagani uchun prod eski rasmlarda qolgan edi.
  - Extractor `catalog-add-*.json` dagi `add` modellarni statik katalogga ham qo'shadi (bazasiz build = prod), `model3d`
    maydoni `.glb` bo'lsa 3D xaritaga yoziladi; `EXTRA_3D` — ko'z bilan tasdiqlangan qo'shimcha 3D raqamlar.
  - `.glb` siz 3D paketlar (t93–t112) xaritada yo'q → ularning tirik suratlari **slug** bilan nomlanadi.
  - Eski yo'llar o'chmasin: `build_images_2027.py` barcha `scripts/catalog-keep-*.txt` va `catalog-add-*.json` dagi nomlarni
    saqlaydi (baza sync'gacha eski fayllar kerak).
  - `remove_bg_2027.py` manifest'da `sha` bo'lmasa niqobni qayta yasaydi → boshqa muhitda boshqa piksel → barcha rasm qayta
    kodlanadi. Manbasi o'zgarmagan niqob/WebP'ni `git checkout` bilan qaytaring (sha'ni manifestga yozib).
- **Traefik http→https (2026-11-23, Coolify)**: SPS konteyner label'lari "Managed manually". Redirect middleware nomi **`redirect-to-https-sps`**
  (`redirectscheme.scheme=https` + `permanent=true`) — umumiy `redirect-to-https` nomini ISHLATMANG: serverdagi boshqa ilovalar ham shu nomni
  boshqa sozlama bilan e'lon qiladi, Traefik "middleware defined multiple times" deb uni tashlaydi va http router'lar 503 beradi (2026-11-23 da
  ~12 daqiqa shunday bo'ldi). Traefik 3.x `permanent=true` ni **308** qaytaradi (301 emas) — Google uchun teng, xato emas. Yangi domen qo'shilsa
  `http-N` va `https-N` router label'larini qo'lda qo'shing. Label o'zgarsa Redeploy kerak (build o'tkazib yuboriladi).
- **Coolify avtomatik deploy (2026-11-23, `deploy-coolify.yml`)**: `checks` main'da yashil bo'lgach workflow
  `POST $COOLIFY_URL/api/v1/deploy?uuid=…` ni chaqiradi — Coolify 4.7 GET'ga **405** qaytaradi ("changed to a POST request").
  Secret'lar: `COOLIFY_URL` (hozir `http://<IP>:8000` — token ochiq kanalda ketadi; DNS tayyor bo'lgach Coolify'ni HTTPS domenga
  ko'chirib secret'ni yangilang), `COOLIFY_APP_UUID`, `COOLIFY_TOKEN` (faqat deploy + read, faqat shu ilova). Secret'lar yo'q bo'lsa
  workflow jimgina o'tkazib yuboradi va "success" ko'rinadi — haqiqiy natija logdagi `Coolify javobi: HTTP 200` qatorida.
- **Admin parolini tiklash**: Coolify terminalida `npm run admin:reset -- --email E` (tasodifiy parol bir marta chiqadi, eski
  sessiyalar yopiladi, shu e-pochtaning login limiti tozalanadi). Coolify terminali har deployda yangi konteynerga ochiladi —
  `admin:create`/`admin:reset` chiqargan vaqtinchalik parol deploydan keyin terminalda qolmaydi, darhol nusxalang.
- **Docker image hajmi (2026-11-22, `.dockerignore`)**: Coolify/Nixpacks `COPY . /app/.` butun repo'ni image'ga solardi (5.4 GB:
  `media-src` 111 MB, docs, tests + dev paketlar + playwright apt kutubxonalari 558 MB). `.dockerignore` endi `media-src`, `docs`,
  `tests`, `catalog_build`, `.git` va `*.md` ni chiqarib tashlaydi — build (`models:check` + `next build`) va runtime ularni o'qimaydi.
  Yangi build-vaqti fayl (masalan `docs/…` dan o'qiydigan skript) qo'shsangiz, uni `.dockerignore` da qoldirmang. Server diski
  to'lib qolsa: Coolify → Server → Docker Cleanup lock'i qotishi mumkin (`docker exec coolify php artisan cleanup:redis --clear-locks`).

- **UX + naqshlar (2026-11-23)** — keep them:
  - **Patterns** (`src/lib/patterns.ts`, `public/images/site/patterns/<nom>.webp` — 8 line tiles cut from printed-catalog
    molds, 8-colour lossless, alpha): `<el className="pat [pat--fade-x|pat--fade-y] [pat--ink]" style={patternStyle(name, tone)}>`.
    Drawn by `.pat::before` as a **CSS mask** (colour = `--pat-c`, fade = second mask layer `--pat-fade`), NOT a
    `background-image`: a full-width background image became the LCP element (home `hm-fork`, `cat-head`) and cost
    ~1 s of simulated LCP; masks are not LCP candidates, so no preload is needed. Per-block opacity/size via
    `--pat-o`/`--pat-size` (`.hm-fork.pat`, `.hm-band.pat`, `.ft.pat`, `.geo-hero.pat`, `.ct-sec.pat`).
    Placements: home fork (girih) + stats band (yulduz, light), catalog/section head (`sectionPattern(section)`),
    footer CTA (yulduz, light), export hero (girih, light), `/ready` (charogon). Not on cards, forms or the model page.
  - **Home** (`[lang]/page.tsx`): fork (two directions) → dark stats band → sections + help card → popular 12
    (`CatalogClient variant="home"`: cards only — no filters/search/sort/view toggle, `cat--nofilters`) → steps +
    calculator example (first popular model where `calcMolds()` is not null — "33 + 33" sets are skipped) → factory →
    testimonials (null when empty) → wholesale.
  - Header search (`.hd-search`) is hidden on list pages (catalog, section, tag) — they have their own search box.
  - Card "quick view" button exists only at ≥1101 px (as before); on hover-capable devices it appears on card hover/focus.
- **Tayyor mahsulotlar (2026-11-23, `tests/ready2027.test.js`)** — keep them:
  - **One products table, two directions**: `catalog_sections.kind` (`molds` | `ready`, migration `0004` — also seeds the 11
    ready sections `tayyor_*`; slug unique per kind, so `/catalog/thermal-panels` and `/ready/thermal-panels` coexist).
    Snapshot exports `kind`. `catalogCore`: `SECTIONS` = molds only (header tabs, filters, /catalog routes, sitemap
    /catalog paths stay mold-only), `READY_SECTIONS`, `sectionPath()`/`modelPath()` (**build product links with
    `modelPath`** — a ready product under /catalog 404s), `readySectionFromSlug()`. `catalog2027`: `getModels()`/
    `getPopular()`/counts = molds only; `getReady*()`; `getModelBySlug()` finds BOTH (request list, Telegram message).
  - Ready card: no compare / quick view (mold fields), 3rd column = 1 m² or weight, never "PP / ABS". Quick-request
    form asks "Kerakli miqdor (m² yoki dona)"; `/api/leads` does not compute molds for ready items; Telegram line
    `• TAYYOR: …`. Product page `/ready/{section}/{slug}`: `ReadyGallery` (product shot → facade view → extras),
    spec table (size, 1 m², weight + free `specs`), `ReadyActions` (zayafka / list / WhatsApp), Product JSON-LD
    without price, related items. Mold page shows a "tayyor holda ham bor" link when `<mold-slug>-tayyor` exists.
  - Data (2026-11-23, catalog agent's source ZIPs — not in the repo): `scripts/extract/build_ready_fasad_2027.py <dir>`
    (`data/fasad.json` + transparent `<KOD>-mahsulot.png`/`-qolip.png`/`-sahna.jpg`) → `catalog-add-2026-11-23-tayyor-fasad.json`
    (80 ready, slug `<mold slug>-tayyor`) + `catalog-add-2026-11-24-fasad-qolip.json` (`refresh`: PP+ABS mold cutout
    `-qolip-3d.webp` + cast product `-mahsulot-3d.webp` for 78 molds; molds with a live photo are skipped);
    `build_ready_bench_fence_2027.py <dir>` → `catalog-add-2026-11-24-skameyka-zabor.json` (KLASSIK/USIMLIK/PANJARA =
    S02/S04/S07 get the real mold photo; ROYAL/KOMFORT/MODERN are new molds **without a code** — the printed catalog has
    no S-codes, none invented; 6 ready bench sides + 9 ready euro fences). `"applyStatic": true` makes
    `build_models_2027.py` (`apply_refresh`) apply a file's `refresh` to the static catalog too; replaced old paths go to
    `scripts/catalog-keep-2026-11-24.txt` (prod DB still points at them until sync). Catalog "Толщина" = mold depth,
    so ready facade items show no thickness (only stone 15 mm, fence 50 mm). KRN-013 (agent's proposal for the
    second KRN-004) is NOT applied until SPS confirms. Section intros: `pages.ready.sectionIntros` (agent's
    `sections.json`). Prod: `npm run catalog:sync -- <file>` for each file.
  - Admin: section form has "Yo'nalish" (molds/ready; can't change for a section that has products), product form
    groups sections by direction, live URL / auto-301 follow the direction.
- **Never reintroduce Tailwind.** The database is back (Stage 7, user decision) **only** behind
  `src/server/` — public pages (`[lang]`, `components`, `lib`) must never import it
  (`tests/platform.test.js` test 6), otherwise the storefront stops being static.
- **Admin forms: never name a hidden input `id`** — `form.id` then returns that input (DOM named
  property) and React drops the submit button's `name/value` (status buttons silently did nothing).
  Use `leadId` / `userId`.
- **Catalog source**: `catalog2027.ts` reads `siteSnapshot` (DB, via build) and falls back to the
  static JSON. Sections are dynamic (`Section = string`, `SECTIONS`/`SECTION_SLUGS`/`sectionLabel`
  from the snapshot or built-in defaults) — never `getUi().sections` (removed). Navigation uses
  `getActiveSections()` (sections with ≥1 model that has an image). Models with images sort first.
- **Never commit a DB snapshot**: a local `npm run build` with `DATABASE_URL` overwrites
  `src/data/site.generated.ts` (settings/sections/seo/texts), `src/data/models2027.ts` (published
  products) **and** `src/data/redirects.generated.json` (admin 301s). Run `git checkout src/data`
  (and reset the redirects file to `[]`) before committing (`tests/catalogAdmin2027.test.js` test 8).
- **API secrets never go to `site_settings`**: that table is exported into the public JS bundle by the
  snapshot. Report keys (Yandex OAuth, Google service account) live in `integration_secrets`, which
  `export-snapshot.mjs` must never read (`tests/adminSeo2028.test.js` test 6).
- **Admin SEO/text overrides apply centrally**: `pageMetadata()` reads `seoOverride(lang, path)` (title,
  description, noindex) and `getPages()`/`getUi()` apply `texts` via `applyTextOverrides` before tokens — do not
  re-implement per page. H1/intro overrides exist only on section, tag and export pages (`H1_KINDS`).
  New indexable page types go into `src/lib/sitePaths.ts` (sitemap + admin list share it).
- **Migrations run on Vercel Production builds** (`vercel.json` → `db:migrate:deploy`): skipped without
  `DATABASE_URL` and on Preview unless `MIGRATE_PREVIEW=1` (Preview often shares the production DB); a failing
  migration fails the deploy. Keep migrations additive/backward-compatible — the old deployment keeps serving
  until the new one is live. Manual `npm run db:migrate` still exits 1 without `DATABASE_URL`.
- Every `actions.ts` under `src/app/admin` is scanned by `tests/admin2027.test.js` test 12 (each export calls `requireUser`).
- **Motion**: only below-the-fold elements get `data-rv` (never hide the first screen — LCP/flicker);
  animate transform/opacity only; `prefers-reduced-motion` disables everything (global CSS rule + early
  return in `MotionLayer`). Admin pages auto-refresh every 60 s unless a form is on the page (`AutoRefresh`).
- **Site numbers/contacts are tokens**: dictionaries use `{years}`, `{capacity}`, `{objects}`,
  `{countries}`, `{countryList}`, `{contactLine}`, `{addressLine}`, `{address}` — never write the
  literal 8/20/18 000/740+ or a phone into copy (`tests/pages2027.test.js` test 13).
- **`useSyncExternalStore` snapshots must be stable**: `spsLists.ts` `get()` caches the parsed array
  until the raw localStorage string changes. Returning a fresh `JSON.parse` result each call crashed the whole
  site with React #185 as soon as one model was in the compare/request list (`tests/stores2027.test.js`).
- **React 19 forms reset after a server action**: controlled `<select>`s then show the first
  option in the DOM. Big client forms (ProductForm) submit via `onSubmit` + `startTransition`.
- Analytics IDs/verification come from admin settings (`src/lib/integrations.ts`,
  `analyticsConfig()`/`verificationMeta()` in the root layout) with env fallback; values are
  validated with strict regexes because they are interpolated into inline scripts.
- Our own visit tracking (`src/lib/visitTracker.ts` → `/api/track`) filters bots (incl.
  HeadlessChrome — set a real UA in Playwright when testing it), stores no IP and no cookies.
- Every admin `page.tsx`/`route.ts` and server action calls `requireUser()` (test 12 in
  `tests/admin2027.test.js`); middleware only redirects cookie-less requests to `/admin/login?next=`.
- `tests/admin2027.test.js` imports `src/server/*` directly (relative `.ts` imports), not through
  `load-alias`. `load-alias` materializes into a **per-process** dir `.tmp-tests/<pid>` (removed on exit):
  a shared dir let one file's `cleanupTmp()` delete modules another parallel file was importing
  (random `ERR_MODULE_NOT_FOUND` in `stores2027`, CI run 41318919818).
- **Only `/api/leads`, `/api/health` and `/api/track` may exist** under `src/app/api` (admin uses
  server actions and `/admin/leads/export`) (`tests/foundation2027.test.js` enforces it).
- **`data/models-2027.json` is generated** — edit the extractor, not the JSON.
- **Fonts are self-hosted**; builds must work without outbound internet.
- Next 15: `params`/`searchParams` are promises (`await params` in server components).
- `[lang]/layout.tsx` exports `generateStaticParams()` + `dynamicParams = false`,
  so the whole storefront prerenders; keep pages free of request-time APIs.
- RU header: **no "Экспорт" link** (it lives inside "Производство") and tighter section tabs —
  see `SiteHeader.tsx` and `.hd-tabs--ru`. The active tab is set client-side from `usePathname()`
  (`[lang]/layout.tsx` renders the header once, so the server does not know the current page).
- **Redesign 2028 UI** ("Beton laboratoriyasi", canvas `docs/REDESIGN-2028-PLAN.md`): tokens in
  `:root` (concrete `#f2f0eb`, graphite `#15171a`, red `#d7262e`/text `#b51e25`, `--red-on-ink` on dark);
  buttons/inputs 8px, cards 12px, pill only for chips and the language switch. Card CTA is graphite —
  red is for the page's main CTA. **Images: only real SPS material** (studio mold photos in
  `public/images/site/molds/` with `mix-blend-mode: multiply`, laid-tile scenes, factory, export map) —
  no stock people/warehouses. Home hero = variant A (light, scene + spec card).
- **Never put `data-rv` in markup**: `MotionLayer` adds it itself and skips elements that already have
  it, so a static `data-rv` stays `opacity: 0` forever. Register new blocks in `REVEAL` instead.
- **`.x span` selectors hit nested spans**: e.g. `.sps-stat span` also matched `<span data-countup>`
  inside the number and shrank it to 14px — use `> span` for labels.
- Tap targets ≥ 44px on mobile (`npm run shots` report): text links get the hit area via
  `padding-block` + negative `margin-block` so the layout does not move (see "Tegish maydonlari" in CSS).
- **Sitemap alternates must be absolute**: metadata `alternates.languages` accepts
  relative paths (Next resolves them against `metadataBase`), the sitemap XML does not —
  use `hreflangAbsolute()` there, never `hreflang()`.
- **301s live in `scripts/redirects-2027.json`**, not in `next.config.js`. Add/regenerate
  entries there (`npm run redirects:build`); the config only prepends the canonical-host rule
  (`www.spsplast.uz`, `spsplast.com`, `www.spsplast.com`, `sps.uz`, `www.sps.uz` → `https://spsplast.uz/:path*`, one regex host rule).
- After deleting routes, run `rm -rf .next` before `npm run typecheck` — stale
  `.next/types` produces bogus TS2307 errors for files that no longer exist.
- `<html lang>` is `uz` in the SSR markup for every locale (single root layout) and is
  corrected after hydration by `HtmlLangSync`. Fixing it server-side requires route
  groups with per-locale root layouts — deliberate deferral, see Stage 5 notes.
- **jsdom audits cannot see layout**: `color-contrast` and `target-size` are disabled in
  `scripts/audit-a11y.mjs` (documented in the report) — those two need a real browser
  (`npm run lighthouse` / `npm run shots`).
- **Page weight must exclude `nomodule` bundles**: Next ships `polyfills-*.js` (39 KB gzip)
  with the `nomodule` attribute; modern browsers never download it. `audit-seo-dom.mjs`
  counts it separately — do not merge it into the per-page budget.
- **`undici` fetch hides compression**: `Content-Encoding`/`Content-Length` are stripped,
  so the audit measures transfer size with `zlib.gzipSync(body).length` (the server does
  gzip — verified with curl).
- **jsdom `body.textContent` includes the Next RSC flight payload** (`self.__next_f.push(...)`,
  e.g. `["__PAGE__",{}]`) — `dom-rules.text()` strips `script/style/noscript/template` from a
  clone first, otherwise placeholder/copy rules fire on serialization noise.
- **Every landmark needs a unique accessible name** (axe `landmark-unique`): the site has
  three language switchers, so `LangSwitch` takes a `label` prop and each call site passes
  its own (`a11y.langNavHeader` / `langNavMenu` / `langNavFooter`), and the mobile menu nav
  uses `a11y.mobileNav` (not the header's `sectionsNav`).
- **The root `not-found.tsx` renders outside `[lang]/layout.tsx`**, so it must wrap its own
  `<main id="main-content">` — otherwise axe reports `region` (content outside a landmark).
- `ASSET_PREFIXES` in `dom-rules.mjs` must stay file-specific (`/catalog/2027/`,
  `/catalog/pdf/`): a bare `/catalog/` would hide lang-less internal links like
  `/catalog/paving` from the audit.

## Common Commands

```bash
npm run dev            # local dev server
npm run build          # models:check + next build (~740 static HTML pages)
npm run typecheck      # tsc --noEmit
npm run lint           # eslint . (next lint Next 16 da olib tashlangan)
npm test               # node --test --experimental-strip-types tests/*.test.js (214 tests)
npm run models:build && npm run models:images && npm run models:check
npm run db:generate    # after editing src/server/db/schema.ts → new SQL in drizzle/
DATABASE_URL=... npm run db:migrate
DATABASE_URL=... ADMIN_PASSWORD=... npm run admin:create -- --email E --name "Ism" --role admin
DATABASE_URL=... npm run admin:reset -- --email E   # parolni tiklash (tasodifiy parol chiqadi)

# Stage 6 checks — server must be running (`npm run start` or `npm run dev`)
npm run audit          # audit:seo + audit:a11y → docs/audits/*.md
npm run audit:seo      # SEO/DOM rules over 35 routes (jsdom, no browser needed)
npm run audit:a11y     # axe-core WCAG 2.1 AA over 31 pages (jsdom, no browser needed)
npm run shots          # NEEDS a browser: npm i -D playwright && npx playwright install chromium
npm run lighthouse     # NEEDS a browser: npm i -D lighthouse
AUDIT_ORIGIN=https://<preview>.vercel.app npm run audit   # audit a deployed preview
LH_ORIGIN=https://<preview>.vercel.app npm run lighthouse
```

**CI** (`.github/workflows/checks.yml`) runs all of the above on every PR and push to
`main`, including the browser steps: it installs chromium (`npx playwright install
--with-deps chromium`), takes the 390/1440/360 shots, runs Lighthouse
(`continue-on-error` — CI perf scores are noisy), writes the report heads into the run
summary and uploads `docs/audits/` + `screens-actual/` as the `tekshiruv-hisobotlari`
artifact (30 days). The `shots` step is strict: horizontal scroll fails the job.

Audit-only devDependencies: `axe-core`, `jsdom` (no browser needed); browser checks add
`playwright`, `lighthouse`, and `pixelmatch` + `pngjs` + `sharp` (optional pixel diff —
`pixelDiff()` returns `null` and the report prints `—` when they are absent).

## Texnik qoidalar (Stage 2–3 da tasdiqlangan)

- `src/data/models2027.ts` — GENERATED (extractor yozadi). `catalog2027.ts` JSON emas shu modulni import qiladi: node testlari JSON importni qila olmaydi.
- Testlar orqali yuklanadigan TS fayllarda: import yo'llari nisbiy va `.ts` kengaytmasi bilan (`allowImportingTsExtensions` yoqilgan), tip-only importlar `import type {...}` ko'rinishida bo'lsin (aks holda node `@/` aliasni hal qilolmaydi).
- Dinamik parametrlar bilan statik sahifalar (`catalog/[section]`) `searchParams` o'qimaydi va `dynamicParams = false` bo'ladi — aks holda noma'lum slug uchun soft-404 (200) qaytadi. Filtrlar mijoz tomonida `window.location.search` dan o'qiladi.
- `/api` da faqat `leads`, `health` va `track` bo'lishi kerak (test nazorat qiladi).
- `not-found.tsx` chegarasiga Next `params` uzatmaydi va amalda har 404 ildiz `app/not-found.tsx` dan keladi: `NotFoundBody` — server komponent (3 tilda), til brauzerda URL'dan tanlanadi (`NotFoundLangPick`).
- Sahifa matnlari `src/dictionaries/pages/{uz,ru,en}.ts` (`getPages(lang)`); tuzilma bir xil bo'lishi shart (test 4 tekshiradi).
- Kontaktlar faqat `CONTACTS_2027` dan; sahifalarda telefon raqamini qattiq yozish mumkin emas (test 7).
- Ichki havolalar statik string bo'lsa `next/link` ishlatilsin (eslint `no-html-link-for-pages`); dinamik `${lang}` havolalarda `<a>` qolishi mumkin.
- Node testlari yuklaydigan modullar (`lib/pages.ts`, `lib/catalog2027.ts`, `lib/catalogFilters.ts`) nisbiy yo'l + `.ts` kengaytmasidan foydalanadi.
- Analitika: ro'yxat/solishtirish voqealari `store/spsLists.ts` ichida, `generate_lead` esa `lib/leadSubmit.ts` da — chaqiruv joylarida takror kod yozilmaydi. Analitika ID'lari admin → Sozlamalar (yoki env), kodda qattiq yozish taqiqlangan (test).
- **`/api/leads` `items[].code` — `.nullish()`** (2026-12-24): kodsiz modellar (327 tadan 60 tasi, masalan Altay) `code: null` yuboradi; `.optional()` ularning zayafkasini 400 `validation` bilan rad etardi va mijozga «Ism va telefon raqamini tekshiring» chiqardi. Test: `tests/leadsE2E.test.js`.
- `/api/leads` xato kodlari: `bad_json`, `validation`, `bad_phone` (faqat telefon xato bo'lsa), `rate_limit` (429). Honeypot `website` to'la bo'lsa — soxta `ok`, Telegram yuborilmaydi.

## Stage Status (redesign)

- [x] UI 2028 (Claude Design canvas → code, 2026-11-01): tokens, header (dark utility row + section
  tabs), mobile menu, footer CTA band; catalog block (card with code tag, inset mold, spec dl, graphite
  CTA; filters; compare bar); home (hero A + spec card, stats, sections + help card, steps + calculator
  example, factory, wholesale with real mold photos); model (drawing-board mold view with dimension line,
  ±10 calculator); partners/production stock photos replaced; canonical domain `spsplast.com` (since 2026-11-17: `spsplast.uz`).
  Fixed on the way: React #185 site crash with a non-empty compare/request list, footer red button
  contrast, production stats font bug, tap targets. Checks: 124 tests, audit:seo 35/0/0, audit:a11y 0,
  browser axe color-contrast 0 (14 pages × 1440/390), `npm run shots` 28 screens without horizontal scroll.

- [x] Admin A–Z (2026-11-01): SEO center (per-page title/description/H1/intro ×3 langs with SERP preview, noindex,
  301 manager → `redirects.generated.json`, sitemap submit to Search Console/Yandex Webmaster via API, IndexNow,
  health checks), Analytics (Yandex Metrica, Search Console, Yandex Webmaster, GA4 reports; secrets table),
  Matnlar CMS (620 strings incl. `{1}` templates). Migration `0002_seo_content_reports`. 142 tests; publish flow
  verified end-to-end on a local PGlite socket DB (override → build → title/H1/301/menu text live).

- [x] SEO landing (2026-11-01, `docs/SEO-2028-RU.md` §2a): 7 tag pages + 8 export country pages × 3 langs
  (static, own H1/title/canonical, Breadcrumb/ItemList/FAQPage JSON-LD), footer "Eksport" column, tag chips +
  paving guide + countries strip on the section page, sitemap 432. Checks: 130 tests, audit:seo 41/0/0,
  audit:a11y 37 pages 0, browser contrast 0, `npm run shots` 32 screens without horizontal scroll.

Next stages (7–12: database + lead storage, admin CRM, admin catalog/images, analytics
dashboard, content/global, launch) and the full gap analysis: **`docs/ROADMAP-2027.md`**.

- [x] 11 — animatsiyalar (`MotionLayer.tsx` + CSS: modal/sheet/menyu/panel ochilishi, pastdagi bloklar
  aylantirganda chiqadi — birinchi ekran hech qachon yashirilmaydi, header soyasi, tugma/ikon/badge,
  galereya o'tishi; reduced-motion hurmat qilinadi); admin: kontaktlar va raqamlar (3 tilda tokenlar),
  brauzerda AI fon olib tashlash (u2netp), yangi zayafkalar badge + 60 s avto-yangilanish, mahsulot
  nusxasi; snapshot modellari `src/data/models2027.ts` ga (bundle'da ikki marta emas). Testlar 122.
  Ishga tushirish rejasi: `docs/LAUNCH-CHECKLIST.md`.
- [x] 9+10 — admin: Tashriflar (o'z statistikamiz, mijoz yo'li), Integratsiyalar (GTM/GA4/Metrica/
  Pixel/TikTok/Search Console/Webmaster/Bing), Mahsulotlar + Bo'limlar + rasm yuklash, "Nashr qilish"
  (deploy hook + build snapshot); 89 qolip/plitka rasmi fonsiz (`npm run images:bg`); UI audit
  tuzatishlari (rasmsiz kartochkalar, `[...]`, bo'lim rasmlari, RU kirill nomlar, hamkorlar). Testlar 120.
- [x] 7+8 — Postgres (Drizzle) + zayafkalarni saqlash (ketma-ket SPS-YYMM-NNNN, avval baza → keyin
  Telegram, bazadagi rate limit) + admin panel `/admin` (login/sessiya, rollar admin/menejer,
  dashboard, zayafkalar CRM: holat/mas'ul/izoh/tarix, CSV, xodimlar). `docs/ADMIN.md`. Testlar 108.

- [x] 0 — data: models-2027.json, WebP set, validator, data-questions.md
- [x] 1 — foundation: tokens/style B, Onest, layout, header, mobile menu, footer, i18n uz/ru/en
- [x] 2 — catalog blocks (filters+facets, search, sort, grid/list, card, quick zayafka, quick view, compare bar) + `/uz/catalog`, `/uz/catalog/[section]`; `/api/leads` HANDOFF §5 sxemasi oldinga tortildi (formalar ishlashi uchun)
- [x] 3 — pages: bosh, model (`catalog/[section]/[slug]`), solishtirish, zayafka ro'yxati, ulgurji, ishlab chiqarish, kontakt, maxfiylik, 404 (uz/ru/en)
- [x] 4 — API + analitika: `/api/leads` (Zod, honeypot, rate limit, xalqaro telefon, Telegram, `requestId`, `bad_phone`) va voqealar `generate_lead` / `add_to_request` / `add_to_compare` (+ view_item, view_item_list, search); `/api/health` katalog va analitika tekshiruvlari bilan. Ro'yxat: docs/analytics-events.md
- [x] 5 — SEO + migratsiya: `src/lib/seo.ts` (pageMetadata/noindexMetadata, hreflang uz/ru/en + x-default, JSON-LD Organization/WebSite/LocalBusiness/Breadcrumb/Product/FAQ/ItemList — Product narxsiz), `JsonLd.tsx`, sitemap (387 URL, mutlaq alternate'lar, bo'sh bo'lim va compare/request kiritilmagan), robots, 436 ta 301 (`scripts/redirects-2027.json` + generator), eski 2026 qatlam va `public/catalog/2026` o'chirildi, `error.tsx`/`loading.tsx` yangi dizayn tilida qayta yozildi, header/footer bo'lim havolalari `SECTION_SLUGS` orqali tuzatildi. Testlar: 82 pass (`tests/seo2027.test.js` — 17)
- [~] 6 — checks (qisman): brauzersiz tekshiruvlar bajarildi va yashil — `npm run audit:seo` (35 marshrut, **0 xato / 0 ogohlantirish**, JS+CSS gzip ~167 KB/sahifa), `npm run audit:a11y` (31 sahifa, axe WCAG 2.1 AA, **0 buzilish**, 1139 o'tgan qoida), ichki havolalar krawli (186 manzil, 0 buzilgan), curl 200/301/404 matritsasi, `tests/audits2027.test.js` (audit qoidalarining o'zi fixture'lar bilan sinaldi). Testlar jami: **93 pass**. Brauzer talab qiladigan qism (sandbox'da Chromium yo'q) skript sifatida tayyor va foydalanuvchi tomonidan ishga tushiriladi: `npm run shots` (390/1440/360 px skrinshot + gorizontal scroll + <44px tegish maydonlari, `screens/` bilan juftlanadi) va `npm run lighthouse` (mobil Perf ≥ 90 / A11y ≥ 95 / SEO 100, desktop Perf ≥ 95). Batafsil: `docs/checks.md`; ochiq savollar: `docs/unresolved-questions.md`

## SEO qoidalari (Stage 5 da tasdiqlangan)

- Har bir sahifa `generateMetadata` da `pageMetadata({ lang, path, title, description, image })` chaqiradi; `path` til prefiksisiz (`''`, `/catalog`, `/catalog/paving/01-monako`). Canonical va hreflang shu `path` dan yig'iladi.
- `noindexMetadata(lang, title)` faqat `/compare` va `/request` layout'larida: foydalanuvchi holatiga bog'liq sahifalar indekslanmaydi, lekin `follow: true` (havolalar kuchi saqlanadi).
- Metadata matnlari **faqat lug'atdan** (`getUi`/`getPages`): sahifa kodida o'zbekcha CTA qattiq yozilmaydi (test 17 tekshiradi). SERP snippet'ida rus sahifasi o'zbekcha matn ko'rsatmasligi kerak.
- JSON-LD server komponenti `JsonLd.tsx` orqali chiqadi (`<` escape qilinadi) va sahifa matni bilan **bir manbadan** yasaladi — masalan PDP FAQ: `getPages(lang).model.faq` ham tabda, ham `FAQPage` da (test 11).
- Sahifalar bo'yicha JSON-LD: root layout — Organization + WebSite (SearchAction `/uz/catalog?q=`); model — BreadcrumbList + Product(`additionalProperty`: o'lcham, qalinlik, 1 m² uchun, qolip vazni) + FAQPage; contact — LocalBusiness (geo/ish vaqti `CONTACTS_2027` dan); partners — Breadcrumb + FAQPage; bo'lim/katalog/production/privacy — Breadcrumb.
- Telefon, manzil, geo va ijtimoiy tarmoqlar JSON-LD da ham `CONTACTS_2027` dan olinadi — ikkinchi joyda qattiq yozish taqiqlangan.
- Sitemap: 6 doimiy sahifa + modeli bor bo'limlar + 119 model, har biri 3 tilda (`alternates.languages` mutlaq URL). `zabor` (0 model) kiritilmaydi; ma'lumot to'ldirilgach o'zi qo'shiladi.
- 301 xaritasi: nom mos kelsa aniq model sahifasi (80 ta), kelmasa eski kategoriyaning yangi bo'limi (304 ta), eski kategoriya slug'lari (6), statik sahifalar (18), 2017-yilgi CMS manzillari + wildcard zaxira qoidalari (22). Hammasi `statusCode: 301` (308 emas).
- Yagona root layout tufayli SSR `<html lang="uz">`; til gidratatsiyadan keyin `HtmlLangSync` bilan to'g'rilanadi. Muqobil (route groups + til bo'yicha root layout) butun marshrut daraxtini ko'chirishni talab qiladi — Stage 5 da ataylab qoldirildi.

## Audit qoidalari (Stage 6 da tasdiqlangan)

- **Ikki audit, ikki xil maqsad.** `audit-seo-dom.mjs` — SERP/indeks sifati va kontent
  intizomi (title/description uzunligi va tili, canonical, hreflang to'plami, meta robots,
  OG/Twitter, bitta `h1` va daraja sakramasligi, `alt`, ichki havolalar, forma maydonlari,
  JSON-LD turlari va **narx yo'qligi**, sahifa og'irligi). `audit-a11y.mjs` — axe-core
  WCAG 2.1 AA + best-practice. Ikkalasi ham jsdom ustida, brauzersiz ishlaydi.
- **Yangi sahifa qo'shilsa — `scripts/lib/routes.mjs` ga qo'shing** (`AUDIT_ROUTES`:
  `expect` bloki bilan; kerak bo'lsa `SHOT_PLAN`: qaysi o'lchamda suratga olinadi va qanday
  interaktiv holat — `menu`, `filters`, `quickLead`, `seedCompare`, `seedRequest`).
  Qo'shilmasa, sahifa tekshiruvdan tashqarida qoladi.
- **Rasm `alt` qoidalari.** SSR'da chiqadigan mazmunli rasm (model, sahna, plitka, bo'lim
  muqovasi) `alt` talab qiladi — bo'sh `alt` faqat bezak uchun to'g'ri: `aria-hidden`
  havolada, nomli tugmada yoki yonidagi matn bilan bir xil ma'noni takrorlaydigan holda
  (audit buni *qayd* deb hisoblaydi, xato emas). `alt` matnlari lug'atda:
  `getUi(lang).alt.{scene,mold,tile,logo}` — sahifa kodida qattiq yozilmaydi.
- **Sarlavha ierarxiyasi.** `h1 → h2 → h3`; daraja sakrash (masalan kartochka nomini `h3`
  qilish) audit'da ogohlantirish. Katalog/bo'lim sahifalarida filtr guruhlari `.fgroup h2`
  (vizual ko'rinishi CSS bilan kichraytirilgan), kartochka nomi `h3`.
- **Forma maydonlari.** Har bir `input/select/textarea` `label[for]`, `aria-label` yoki
  `label` ichiga o'ralgan bo'lishi shart; `name/tel/email/shahar` maydonlarida
  `autocomplete` (`name`, `tel`, `email`, `address-level2`) — mobil klaviatura va
  avtoto'ldirish uchun. Honeypot `aria-hidden="true"` ichida bo'ladi.
- **`<title>` H1 dan farq qilishi mumkin va kerak.** Bosh sahifada `p.home.seoTitle(count)`
  (SERP'da 65 belgigacha sig'adi), H1 esa maket matni (`p.home.h1`) — H1'ni qisqartirish
  taqiqlangan. `tests/seo2027.test.js` testi 18 ikkalasini ham nazorat qiladi.
- **Landmark nomlari unikal.** Bir sahifada bir nechta `nav`/`aside` bo'lsa, har biriga
  alohida `aria-label` (til almashtirgichlari: header/mobil menyu/footer — uch xil nom).
- **Og'irlik byudjeti.** Sahifa boshiga zamonaviy JS+CSS gzip ~170 KB (`nomodule` polyfill
  39 KB bundan tashqari). Yangi kutubxona qo'shishdan oldin auditni ishga tushiring —
  200 KB dan oshsa ogohlantirish chiqadi.
- **PDF varaqlagich tez ochiladi (2026-12-23, `tests/pdfRange.test.js`)** — keep them:
  - **Sabab 1**: Coolify'dagi Traefik `compress` PDF'ni yo'l-yo'lakay gzip/br qilardi (foyda ~3%) — javobda `Content-Length` yo'qolib,
    pdf.js Range bilan bo'laklab yuklay olmasdi: «Sahifa 1 / 78» chiqishi uchun butun fayl (95 MB) kutilardi (ofis internetida 24 s,
    4 Mbit/s da 3 daqiqadan ko'p). `next.config.js`: `/catalog/pdf/(.*)` → `Content-Encoding: identity` — Traefik bunday javobni siqmaydi
    (lokal Traefik 3.3 da tekshirilgan). Bu qoidani olib tashlamang; yangi katta statik fayl turi qo'shilsa shu usul.
  - **Sabab 2**: pdf.js hujjatni ochishda oxirgi betni tekshiradi va tekis bet daraxtida hamma bet lug'atini birma-bir o'qiydi.
    Linearizatsiyalangan faylda ular butun fayl bo'ylab sochilgan (har bet = alohida so'rov, 78 betda ~15 s). Shuning uchun saytdagi
    PDF'lar **linearizatsiyasiz, obyekt oqimlari bilan** saqlanadi (`qpdf --object-streams=generate`; `compress_catalog.py` endi shunday
    yozadi) — bet lug'atlari bir joyda, hujjat ~3 s da ochiladi (4 Mbit/s, 5 katalogda o'lchangan). `qpdf --linearize` ISHLATMANG
    (ilgarigi qaydlarda «linearized» deyilgan — eskirgan). Rasmlar qayta kodlanmagan: betlar piksel-ma-piksel va matn bir xil.
  - PDF almashtirilsa `src/lib/catalogPdf.ts` dagi `?v=` ni oshiring (`/catalog/*` 1 soat + SWR 7 kun keshlanadi).
- **3D sahifalar: qora fon + lotok (2026-11-16)** — `npm run 3d:dark` (`scripts/3d/dark-viewer.mjs`) barcha `public/3d/<id>/index.html`
  dagi och bej `model-viewer` fonini qoraga almashtiradi (oq/och mahsulot qo'shilib ketardi); tashqi pipeline sahifani qayta eksport
  qilsa qayta ishga tushiring (`tests/tering3d.test.js` tekshiradi). "Соберите сами": plitka turlari uchun **lotok** (`.tr`/`.tc`) —
  kartochkani sudrab katakka qo'yiladi (mos bo'sh kataklar amber, tushadigan katak yashil, qoldiq soni ko'rinadi), bosish = eng yaqin
  katakka. `/3d/:id/index.html` keshi `max-age=0` (HTML 7 kun keshlanib, yangilanish ko'rinmay qolardi).
