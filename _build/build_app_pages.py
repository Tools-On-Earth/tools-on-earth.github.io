#!/usr/bin/env python3
"""Regenerate each app's marketing page (<slug>/index.html).

Every app lives in _build/apps/<slug>/ with two files:
  config.json  slug, name, App Store app ID (null until launch), and page flags
  manual.json  fields Apple's public Lookup API does not provide

Launched app (appId set): pulls title, description, version, price and icon
from Apple's public Lookup API and merges subtitle and promo text from
manual.json. Pre-launch app (appId null): every field comes from manual.json,
the App Store badge is replaced by "Coming soon to the App Store", and no
network calls are made.

Fails safely per app: every fetch and check happens before that app's files
are written, so an API outage never blanks a live page. Other apps still
build; the script exits non-zero if any app failed.

Python standard library only. Run from anywhere:
    python3 _build/build_app_pages.py              # all apps
    python3 _build/build_app_pages.py pitch-pipe   # one app
"""

import datetime
import html
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "_build" / "app-template.html"
APPS = ROOT / "_build" / "apps"
SITE = "https://www.toolsonearth.org"


class BuildError(Exception):
    pass


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "toolsonearth-site-sync"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def paragraphs(text, indent="            "):
    """Apple's plain text → escaped <p> blocks; single newlines become <br>."""
    blocks = [b.strip() for b in re.split(r"\n\s*\n", text.strip()) if b.strip()]
    return "\n".join(
        f"{indent}<p>{'<br>'.join(html.escape(line.strip()) for line in b.splitlines())}</p>"
        for b in blocks
    )


def lookup(config):
    """Live App Store data for a launched app, or BuildError."""
    app_id = config["appId"]
    url = f"https://itunes.apple.com/lookup?id={app_id}&country={config.get('country', 'us')}"
    # Apple's CDN caches each exact lookup URL for ~24h, so a fixed URL can
    # return yesterday's listing. A unique parameter forces a fresh response.
    try:
        data = json.loads(fetch(f"{url}&cb={int(time.time())}"))
    except Exception as e:
        raise BuildError(f"Lookup API request failed ({e})")
    if data.get("resultCount", 0) < 1:
        raise BuildError(f"Lookup API returned no results for app {app_id}")
    app = data["results"][0]

    required = ["trackName", "description", "version", "formattedPrice", "artworkUrl512",
                "price", "currency", "minimumOsVersion"]
    missing = [k for k in required if not str(app.get(k, "")).strip()]
    if missing:
        raise BuildError(f"Lookup API response is missing {', '.join(missing)}")
    return app


def icon_update(slug, artwork_url):
    """Icon bytes to write, or None when the icon hasn't changed.

    Apple's image CDN serves several byte-different encodings of the same
    icon, so comparing bytes made the daily sync commit a "new" icon almost
    every day. Instead, track the artwork URL (its path contains a content
    hash, so it only changes when the artwork does), recorded in
    _build/apps/<slug>/icon-source.txt.
    """
    source_file = APPS / slug / "icon-source.txt"
    icon_file = ROOT / slug / "icon.jpg"
    recorded = source_file.read_text(encoding="utf-8").strip() if source_file.exists() else None
    if icon_file.exists() and recorded == artwork_url:
        return None
    if icon_file.exists() and recorded is None:
        return None  # first run with URL tracking: keep the current icon, just record its source
    try:
        icon = fetch(artwork_url)
    except Exception as e:
        raise BuildError(f"icon download failed ({e})")
    if len(icon) < 1000:
        raise BuildError("icon download looks empty")
    return icon


def build(slug):
    """Return (title_line, {path: bytes}) for one app, or raise BuildError."""
    app_dir = APPS / slug
    config = json.loads((app_dir / "config.json").read_text(encoding="utf-8"))
    manual = json.loads((app_dir / "manual.json").read_text(encoding="utf-8"))
    name = config["name"]
    launched = bool(config.get("appId"))
    page_url = f"{SITE}/{slug}/"
    install_url = f"https://toolsonearth.org/{slug}/get/site/"

    subtitle = manual.get("subtitle", "").strip()
    promo = manual.get("promoText", "").strip()

    if launched:
        app = lookup(config)
        icon = icon_update(slug, app["artworkUrl512"])
        title = app["trackName"].strip()
        description = app["description"]
        min_os = app["minimumOsVersion"]
    else:
        icon = None
        title = manual.get("title", "").strip()
        description = manual.get("description", "")
        min_os = manual.get("minimumOsVersion", "").strip()
        missing = [k for k, v in [("title", title), ("minimumOsVersion", min_os)] if not v]
        if missing:
            raise BuildError(f"pre-launch manual.json is missing {', '.join(missing)}")

    first_sentence = description.strip().split(". ")[0].rstrip(".") + "." if description.strip() else ""
    summary = promo or subtitle or first_sentence or title

    ld = {
        "@context": "https://schema.org",
        "@type": "MobileApplication",
        "name": title,
        "alternateName": name,
        "description": summary,
        "url": page_url,
    }
    if launched:
        ld["installUrl"] = f"{SITE}/{slug}/get/site/"
    ld["image"] = f"{page_url}icon.jpg"
    ld["operatingSystem"] = f"iOS {min_os} or later"
    ld["applicationCategory"] = config["applicationCategory"]
    if launched:
        ld["softwareVersion"] = app["version"]
        ld["offers"] = {"@type": "Offer", "price": f"{app['price']:.2f}", "priceCurrency": app["currency"]}
    ld["publisher"] = {"@type": "Organization", "name": "Tools On Earth LLC", "url": f"{SITE}/"}
    json_ld = json.dumps(ld, indent=4, ensure_ascii=False).replace("</", "<\\/")

    if launched:
        meta_block = (f'        <p class="meta">{html.escape(app["formattedPrice"].strip())} &middot; '
                      f'Version {html.escape(app["version"].strip())}</p>\n')
        cta_block = (f'        <a class="badge" href="{install_url}"><img src="/{slug}/app-store-badge.svg" '
                     f'width="144" height="48" alt="Download on the App Store"></a>\n')
        scan_block = (
            f'        <div class="scan">\n'
            f'            <img class="qr" src="/{slug}/qr-site.svg" width="176" height="176" '
            f'alt="QR code that opens {html.escape(name)} on the App Store">\n'
            f'            <p>Scan with your iPhone or iPad camera</p>\n'
            f'            <p class="scan-link"><a href="{install_url}">'
            f'toolsonearth.org/<wbr>{slug}/<wbr>get/<wbr>site</a></p>\n'
            f'        </div>\n\n'
        )
    else:
        meta_block = ""
        cta_block = '        <p class="coming-soon">Coming soon to the App Store</p>\n'
        scan_block = ""

    links = [f'<a href="/{slug}/support/">Support</a>', f'<a href="/{slug}/privacy/">Privacy Policy</a>']
    if config.get("familyFriendlyPage"):
        links.append(f'<a href="/{slug}/family-friendly/">Family-Friendly</a>')

    values = {
        "slug": slug,
        "name": html.escape(name),
        "title": html.escape(title),
        "meta_description": html.escape(summary),
        "json_ld": json_ld,
        "subtitle_block": f'        <p class="subtitle">{html.escape(subtitle)}</p>\n' if subtitle else "",
        "meta_block": meta_block,
        "cta_block": cta_block,
        "promo_block": f'            <p class="promo">{html.escape(promo)}</p>\n' if promo else "",
        # Pre-launch apps without copy yet show a large placeholder instead.
        "description_html": (paragraphs(description) if description.strip()
                             else '            <p class="placeholder">Coming soon!</p>'),
        "scan_block": scan_block,
        "footer_links": " &middot; ".join(links),
        "year": str(datetime.date.today().year),
    }

    page = TEMPLATE.read_text(encoding="utf-8")
    for key, value in values.items():
        page = page.replace("{{" + key + "}}", value)
    leftover = re.findall(r"\{\{\w+\}\}", page)
    if leftover:
        raise BuildError(f"template has unfilled placeholders: {', '.join(sorted(set(leftover)))}")

    outputs = {ROOT / slug / "index.html": page.encode("utf-8")}
    if launched:
        outputs[APPS / slug / "icon-source.txt"] = (app["artworkUrl512"] + "\n").encode("utf-8")
    if icon is not None:
        outputs[ROOT / slug / "icon.jpg"] = icon
    elif not (ROOT / slug / "icon.jpg").exists():
        raise BuildError(f"{slug}/icon.jpg is missing")

    status = (f"{title} · version {app['version']} · {app['formattedPrice']}" if launched
              else f"{title} · pre-launch (no App ID yet)")
    return status, outputs


def main():
    slugs = sys.argv[1:] or sorted(p.name for p in APPS.iterdir() if (p / "config.json").exists())
    failed = []
    for slug in slugs:
        try:
            status, outputs = build(slug)
        except BuildError as e:
            print(f"ERROR [{slug}]: {e} — no files were changed for {slug}.", file=sys.stderr)
            failed.append(slug)
            continue
        changed = []
        for path, data in outputs.items():
            if not path.exists() or path.read_bytes() != data:
                path.write_bytes(data)
                changed.append(path.relative_to(ROOT))
        print(f"[{slug}] {status}")
        print(f"[{slug}] " + ("Updated: " + ", ".join(map(str, changed)) if changed else "No changes."))
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
