# Tools On Earth LLC — Landing Site

Single-page landing site for Tools On Earth LLC, plus unlinked pages for each iOS app (marketing, App Store compliance, campaign redirects).

## Apps

| App | Slug / URL base | App ID | Status | Extra pages |
|---|---|---|---|---|
| Anagrams | `/anagrams/` | `6800109189` | Live since 2026-10 (v1.0.2 as of 2026-10-23) | `family-friendly/` (curated word list) |
| Pitch Pipe | `/pitch-pipe/` | — (`null`) | **Pre-launch** (pages built 2026-12-11) | none — suitability covered in its Support FAQ |

Every app follows the same page set under `/<slug>/`:
- `index.html` — marketing page. **GENERATED — never edit by hand** (see "App marketing pages").
- `privacy/index.html` — Privacy Policy (App Store requirement).
- `support/index.html` — Support/FAQ (App Store requirement).
- `get/…/index.html` — four campaign redirect pages (see "App Store redirect pages").
- `icon.jpg`, `app-store-badge.svg` (Apple's official black badge — don't modify), `qr-site.svg` (encodes `https://toolsonearth.org/<slug>/get/site/`; never needs regenerating).

The landing page links **only** to each app's marketing page (`/<slug>/`) via its apps row; privacy, support and `get/` pages stay unlinked from it — they're shared directly and listed in the App Store. They reuse the design system (colors, IBM Plex Mono, hairlines, base font size) but are scrollable, left-aligned articles in a `min(92vw, 640px)` column; the one-viewport, centered-grid, and wrap-budget constraints below apply to the landing page only. Contact email everywhere is support@toolsonearth.org. App names: "Anagrams"; "Pitch Pipe" (two words — never "PitchPipe" in user-facing copy).

**Pitch Pipe copy rules** (from its repo, `…/Xcode/PitchPipe`): never name a pitch-pipe manufacturer or model; it has **no microphone/tuner** (playback only) — don't imply pitch detection; tuning is fixed at A4 = 440 Hz; requires iOS/iPadOS 18.0+. Its privacy facts: no networking, analytics, SDKs, ads, IAP, accounts or iCloud; on-device only = settings, songs and song lists. **Never present the app's internal automatic backups as user protection** (they're deleted with the app) — instead say user data is included in the device's own backups (iCloud Backup or computer), does **not** sync between devices (no CloudKit), and is deleted with the app. Use the in-app Help's vocabulary (`…/Features/Help/HelpContent.swift`): the three "scales" (C to C, E♭ to E♭, F to F), the staff/keyboard **tabs**, the keyboard **slider**, the **key note** (reference pitch for every voice part), and the **first note** of each voice part. Saving notes for a song is optional and saves only key note, time signature and voice-part starting notes — never the song itself.

**Privacy policy convention (all apps):** each section about something we don't do starts with **"None."** under a neutral heading — Data We Collect, Microphone Use (Pitch Pipe), Tracking, Ads, and Analytics, Data Collected from Children; Purchases says "**None** of your payment information reaches us". Data Stored on Your Device mentions the device's own backups. Section order: all "None." sections first (in their existing order), then Data Stored on Your Device, Purchases, Changes to This Policy, Contact. Update "Last updated" whenever a policy changes.

`temp/` — local working assets, **git-ignored** via `.gitignore`, never published. `temp/qr/` holds each app's **print** QR code (`<slug>-print-qr.svg` + ~2000px PNG, error correction Q) with a README of print tips; it encodes `https://toolsonearth.org/<slug>/get/print/` and never needs regenerating — the redirect page controls the destination. Don't print a pre-launch app's code until its App ID is filled in.

### App Store redirect pages (`<slug>/get/…`)
Static meta-refresh pages that forward to Apple **campaign links**, so App Store Connect's App Analytics (Acquisition → Campaigns) reports page views/downloads per distribution channel. Same four channels for every app; each page differs only in its `ct` campaign token:

| Channel | URL | `ct` token |
|---|---|---|
| Word of mouth (short, speakable) | `/<slug>/get/` | `grapevine` |
| QR code / print | `/<slug>/get/print/` | `print` |
| Email / direct message | `/<slug>/get/email/` | `email` |
| Website visitors | `/<slug>/get/site/` | `site` |

They carry `<meta name="robots" content="noindex">`, use the design system for the visible fallback (four rows, each its own `<p>`: **App name** (`.title`, weight 600) / Redirecting to the App Store… (`.status`, followed by one blank line via `margin-bottom: 1.7em`) / If nothing happens, / [tap or click here]. — always "the App Store", never "Apple App Store", per Apple's marketing guidelines), and are exempt from the landing-page layout constraints. Target: `https://apps.apple.com/app/apple-store/id<APP_ID>?pt=2423924&ct=<token>&mt=8` — provider token `2423924` is **account-wide** (same for every app); only the App ID and `ct` differ. Each URL appears twice per page (meta refresh and fallback `<a>`), with `&` escaped as `&amp;`. Pre-launch pages hold the literal placeholder `idAPPLE_ID` plus a TODO comment. To add a channel: copy a page folder, change `ct` in both places and the channel comment. App Store Connect doesn't save generated links; a campaign appears under Analytics → Acquisition → Campaigns only after ≥24h and ~5 first-time downloads. Never rename or delete a distributed URL.

### App marketing pages (`<slug>/index.html`) — generated, auto-synced from the App Store
Layout (shared template): icon, title, subtitle, [price · version], CTA, then (40px gap, no hairline) promo text, one blank line, the description, [(40px gap) QR code + printed link], then a hairline and the footer links. Launched apps: CTA = official "Download on the App Store" badge; badge, QR and link all go to the `site` campaign (`/<slug>/get/site/`). **Pre-launch apps:** CTA = plain "Coming soon to the App Store" (Apple allows the badge only for available apps); no price · version, no QR block, JSON-LD without version/offers/installUrl.

- **Per-app data:** `_build/apps/<slug>/config.json` (`slug`, `name`, `appId` — `null` until launch, `country`, schema.org `applicationCategory`, `familyFriendlyPage` footer flag) and `_build/apps/<slug>/manual.json`.
- **Build:** `python3 _build/build_app_pages.py` (all apps) or `… build_app_pages.py <slug>` (stdlib only). Launched apps: fetches Apple's public Lookup API (`itunes.apple.com/lookup?id=<appId>&country=us`) for title, description, version, price, minimum iOS and icon; merges subtitle/promo from manual.json. Pre-launch apps: everything (title, subtitle, promoText, description, minimumOsVersion) comes from manual.json, the local `icon.jpg` is used, and no network calls are made. Fills `_build/app-template.html`; writes `<slug>/index.html` (and `icon.jpg` for launched apps) only if changed. **Fails safely per app:** any API/validation error skips that app without writing anything; other apps still build; exit code is non-zero if any app failed. The request carries a unique `&cb=<timestamp>` because Apple's CDN (Akamai) caches each exact lookup URL for ~24h — without it a page lagged a day behind a new release (found with Anagrams v1.0.2, 2026-10-23). **Icon changes are detected by artwork URL, not bytes:** Apple's image CDN serves several byte-different encodings of the same icon, and byte comparison made the bot commit a "new" `anagrams/icon.jpg` 22 times (Oct–Dec 2026) with no real change — which kept rejecting local pushes. The current artwork URL (its path contains a content hash) is recorded in `_build/apps/<slug>/icon-source.txt`; the icon is re-downloaded only when that URL changes.
- **Subtitle and promo text are NOT in the public API** (only the authenticated App Store Connect API has them) — they're hand-maintained in each app's manual.json; an empty value hides that line. Decided (2026-10) not to use the App Store Connect API: it would add a credential to protect and a third-party JWT-signing dependency to save a few manual edits a year. Revisit only if promo text starts changing frequently.
- **Layout changes** go in `_build/app-template.html` (affects every app), then re-run the build. `_build/` is excluded from publishing because Jekyll skips `_`-prefixed folders.
- **Automation:** `.github/workflows/sync-app-listings.yml` runs daily at 10:00 UTC, on the manual "Run workflow" button, and on pushes touching `_build/**`. Builds all apps (continue-on-error so one app's failure doesn't block others; the job is marked failed at the end), commits each app's `index.html`/`icon.jpg`/`icon-source.txt` as `github-actions[bot]` only when something changed, then requests a Pages build. No secrets.
- **Because the bot commits to `main`, always `git pull` before starting local work.**
- Visitors' browsers load nothing from Apple — launched apps' icons are downloaded at build time.
- **Generated head metadata:** meta description (promo text → subtitle → first sentence of description, first available), canonical URL, Open Graph/Twitter link-preview tags (icon as image), and `MobileApplication` JSON-LD. The JSON-LD `<script type="application/ld+json">` is an inert data block, not executable JavaScript, so it doesn't violate the no-JS rule.

### Adding a new app
Add the app to the landing page's apps row **in alphabetical order**, then copy the Pitch Pipe pattern: `_build/apps/<slug>/{config.json (appId null), manual.json}`, `<slug>/icon.jpg` (512px JPEG via `sips -s format jpeg -Z 512` from the app's `AppIcon-1024.png`), `app-store-badge.svg`, `qr-site.svg`, `privacy/` and `support/` from an existing app (rewrite content from the app's verified facts), four `get/` pages with `idAPPLE_ID`, print QR in `temp/qr/`, sitemap entries, and a row in the Apps table.

### Launch checklist (Pitch Pipe is pending this)
1. **Before submitting for review:** App Store Connect → App Information: **Privacy Policy URL** `https://www.toolsonearth.org/<slug>/privacy/`, **Support URL** `https://www.toolsonearth.org/<slug>/support/`, **Marketing URL** `https://www.toolsonearth.org/<slug>/`. Make App Store subtitle/promo/description match `manual.json` (or update manual.json to match).
2. **After release:** set `appId` in `_build/apps/<slug>/config.json`; replace `idAPPLE_ID` with `id<APP_ID>` in the four `<slug>/get/` pages (meta refresh + fallback link = 8 spots) and delete the TODO comments. Optionally generate the four campaign links in App Store Connect to confirm they match.
3. Push → the sync switches the page to live mode (badge, price · version, QR, full JSON-LD) and replaces the icon with Apple's. Update the Apps table status. Then the print QR in `temp/qr/` is safe to print.

### Search discovery
- Canonical host is **`https://www.toolsonearth.org`** (the bare domain 301-redirects to `www`); use it in canonical tags, the sitemap and structured data.
- `robots.txt` allows everything and points to `sitemap.xml`. `sitemap.xml` lists the public pages (`/`, and per app: `/<slug>/`, support, privacy, plus Anagrams' family-friendly); add new public pages there. The `get/…` redirect pages are deliberately excluded and carry `noindex` — don't block them in robots.txt, or crawlers can't see the `noindex`.
- Every public page has a `<meta name="description">` and `<link rel="canonical">`. Don't add `<meta name="keywords">` — Google ignores it and Bing treats it as a spam signal. App Store keywords only affect App Store search.
- Google Search Console (domain property `toolsonearth.org`, DNS-verified) is where the sitemap is submitted and indexing is monitored. Each app's App Store Connect **Marketing URL** should point at `https://www.toolsonearth.org/<slug>/`.

## Tech constraints
- Static HTML + CSS only. No JavaScript. No build tools. (Exceptions: inert JSON-LD data blocks are allowed; app marketing pages are generated by `_build/`, see above.)
- Single self-contained `index.html` with embedded `<style>`.
- Only external dependency is IBM Plex Mono from Google Fonts (via CSS `@import`).

## Layout constraint
- Must fit in one viewport with no scrolling on standard desktop and mobile sizes.
- Content centered horizontally and vertically using `display: grid; place-items: center; min-height: 100dvh`.
- Use `100dvh` (not `100vh`) so mobile browser chrome does not cause a scrollbar.

## Content inventory (exhaustive — do not add without being asked)
- Organization name (single line)
- Description — same sentence, responsive line count:
  - Desktop (viewport > 600px): 2 lines, break after "building"
  - Mobile (viewport ≤ 600px): 3 lines, breaks after "company" and "tools"
- Apps row: a `<nav class="apps" aria-label="Apps">` of same-tab links to each app's marketing page, **alphabetical**, separated by a muted ` · ` (`aria-hidden`), single line (2026-12: `Anagrams · Pitch Pipe`). Links are always underlined with a muted-gray underline (`text-decoration-color: #8a8a82`) because touch screens have no hover; hover brightens the underline. Decided 2026-12 after research: **no dropdown/jump menu** (navigate-on-select violates WCAG 3.2.2 On Input, a Go button makes it 2–3 actions, and it would need JavaScript); **no `target="_blank"`** (NN/g and W3C: same tab for links within your own site). Beyond ~4 apps, consider an `/apps/` page instead of a longer row.
- Email contact (`support@toolsonearth.org`, single line)
- Copyright — responsive:
  - Desktop: 1 line (`© YEAR Tools On Earth LLC. All rights reserved.`)
  - Mobile: 2 lines (`© YEAR Tools On Earth LLC.` / `All rights reserved.`)

Sections, navigation, CTAs, images, social links, and section headings are out of scope.

## Design system
- Background: `#13141a` (warm near-black)
- Primary text: `#e8e6e1` (warm off-white)
- Secondary text: `#8a8a82` (muted warm gray — copyright only)
- Hairline divider: `#2a2b33` (40px wide, 1px tall, centered between name and description)
- Typography: IBM Plex Mono, weights 400 and 600 only. All content uses this family; hierarchy comes from size and weight, not multiple families.
- Base font size: `clamp(16px, 1rem + 0.3vw, 18px)` for fluid scaling.
- Vertical rhythm: name → 28px → hairline → 28px → description → 16px → apps row → 28px → hairline → 28px → email → 32px → copyright. Twin hairlines frame the description, creating a three-part composition (name / description / contact).

## Wrap rule (hard constraint)
Responsive layout switches at **600px** via `@media (max-width: 600px)`. Default markup holds both views; classed `<br>` elements (`.br-desktop` and `.br-mobile`) are toggled by CSS — no duplicated content.

### Default (desktop) view — viewport > 600px
Container `min(92vw, 560px)`. At the breakpoint edge (V=601), 92vw = 553px.

| Element | Font-size | Max chars per line at 553px |
|---|---|---|
| Title (`h1`) | 1.75rem (~28px) | ~32 |
| Description | 1rem (~18px) | ~51 |
| Apps row | 0.95rem (~15.2px) | ~60 |
| Email | 0.95rem (~15.2px) | ~60 |
| Copyright | 0.8rem (~12.8px) | ~71 |

### Mobile view — viewport ≤ 600px
Smallest supported viewport: 360px (Galaxy S class). 92vw = ~331px.

| Element | Font-size | Max chars per line at 331px |
|---|---|---|
| Title (`h1`) | 1.75rem (~28px) | **19** |
| Description | 1rem (~17px) | **32** |
| Apps row | 0.95rem (~15.2px) | **36** |
| Email | 0.95rem (~15.2px) | **36** |
| Copyright | 0.8rem (~12.8px) | **43** |

### Rule
Before changing any copy, count characters for **both** views against the budget above. If a line exceeds its budget, shorten the content or add a `<br>` at the appropriate position using the `.br-desktop` / `.br-mobile` classes.

### Current content conformance

**Default (desktop) view, 2-line description, 1-line copyright:**
- Title `Tools On Earth LLC` = 18 / 32
- Description line 1 `An independent software company building` = 40 / 51
- Description line 2 `simple, edifying tools for people of all ages.` = 47 / 51
- Apps row `Anagrams · Pitch Pipe` = 21 / 60
- Email `support@toolsonearth.org` = 24 / 60
- Copyright `© 2026 Tools On Earth LLC. All rights reserved.` = 47 / 71

**Mobile view, 3-line description, 2-line copyright:**
- Title `Tools On Earth LLC` = 18 / 19
- Description line 1 `An independent software company` = 31 / 32
- Description line 2 `building simple, edifying tools` = 31 / 32
- Description line 3 `for people of all ages.` = 23 / 32
- Apps row `Anagrams · Pitch Pipe` = 21 / 36
- Email `support@toolsonearth.org` = 24 / 36
- Copyright line 1 `© 2026 Tools On Earth LLC.` = 26 / 43
- Copyright line 2 `All rights reserved.` = 20 / 43

## Values the design serves
Credible, engineered, quality, mature, for people of all ages. When in doubt, choose restraint over decoration — the whole aesthetic *is* the precision signal.
