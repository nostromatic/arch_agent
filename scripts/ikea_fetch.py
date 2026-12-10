#!/usr/bin/env python3
"""
Unified, reusable IKEA France data, reference-photo & official 3D GLB fetcher.

Single self-contained workspace CLI so future IKEA items never require ad-hoc scripts
or %APPDATA% access. Run with a consistent prefix-matchable command:

  & "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" scripts/ikea_fetch.py <url_or_sku> [...]

Examples:
  ... scripts/ikea_fetch.py https://www.ikea.com/fr/fr/p/tonstad-table-extensible-plaque-chene-40593882/
  ... scripts/ikea_fetch.py 40593882 50574473 60597959 30563871
  ... scripts/ikea_fetch.py --search "tapis laine beige"

Outputs & persistent local cache (under assets/ikea/):
  - assets/ikea/catalog.json               : Structured metadata (name, ref, price_ttc, dims, url, paths)
  - assets/ikea/ikea_<sku>_<slug>.glb      : Official IKEA Rotera 3D model (when available)
  - assets/ikea/refs/<sku>.jpg             : Official IKEA main product photo
"""

import argparse
import http.client
import json
import os
import pathlib
import re
import ssl
import sys
import urllib.parse

ROTERA_CLIENT_ID = "4863e7d2-1428-4324-890b-ae5dede24fc6"
ROTERA_USER_AGENT = "Blender IKEA Browser ( https://github.com/shish/blender-ikea-browser/ )"
BROWSER_USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent
ASSETS_DIR = ROOT_DIR / "assets" / "ikea"
REFS_DIR = ASSETS_DIR / "refs"
CATALOG_PATH = ASSETS_DIR / "catalog.json"


def http_get(url: str, params=None, headers=None, timeout: int = 15) -> bytes:
    hdrs = dict(headers or {})
    if "web-api.ikea.com" in url:
        hdrs.setdefault("X-Client-Id", ROTERA_CLIENT_ID)
        hdrs.setdefault("User-Agent", ROTERA_USER_AGENT)
    else:
        hdrs.setdefault("User-Agent", BROWSER_USER_AGENT)

    parsed = urllib.parse.urlparse(url)
    path = parsed.path or "/"
    if parsed.query:
        path += "?" + parsed.query
    if params:
        sep = "&" if "?" in path else "?"
        path += sep + urllib.parse.urlencode(params)

    ctx = ssl.create_default_context()
    conn = http.client.HTTPSConnection(parsed.netloc, timeout=timeout, context=ctx)
    try:
        conn.request("GET", path, headers=hdrs)
        resp = conn.getresponse()
        if resp.status in (301, 302, 303, 307, 308):
            loc = resp.getheader("Location")
            if loc:
                if loc.startswith("/"):
                    loc = f"{parsed.scheme}://{parsed.netloc}{loc}"
                return http_get(loc, headers=headers, timeout=timeout)
        if resp.status < 200 or resp.status >= 300:
            raise RuntimeError(f"HTTP {resp.status} {resp.reason} for {url}")
        return resp.read()
    finally:
        conn.close()


def http_get_json(url: str, params=None, headers=None):
    return json.loads(http_get(url, params=params, headers=headers).decode("utf-8"))


def parse_input_token(token: str):
    """Return (raw_id, digits_8, is_combo, explicit_url_or_None)."""
    t = token.strip()
    url = t if t.startswith("http") else None
    if url:
        # Match trailing -s99614444/ or -40593882/ in IKEA FR URL
        m = re.search(r"-(s?\d{8})(?:/|#|$|\?)", url, re.I)
        if not m:
            raise ValueError(f"Cannot extract IKEA SKU from URL: {url}")
        raw_id = m.group(1).lower()
    else:
        cleaned = re.sub(r"[^0-9sS]", "", t).lower()
        m = re.match(r"^(s?\d{8})$", cleaned)
        if not m:
            raise ValueError(f"Invalid IKEA SKU or URL: {token}")
        raw_id = m.group(1)
    is_combo = raw_id.startswith("s")
    digits = raw_id[1:] if is_combo else raw_id
    return raw_id, digits, is_combo, url


def format_sku(digits: str) -> str:
    return f"{digits[0:3]}.{digits[3:6]}.{digits[6:8]}"


def slugify(text: str) -> str:
    s = text.lower().strip()
    repl = {"å": "a", "ä": "a", "ö": "o", "é": "e", "è": "e", "ê": "e", "à": "a", "ç": "c", "ô": "o", "î": "i", "ù": "u"}
    for k, v in repl.items():
        s = s.replace(k, v)
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    return s[:40] or "item"


def load_catalog() -> dict:
    if CATALOG_PATH.exists():
        try:
            return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_catalog(cat: dict):
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    CATALOG_PATH.write_text(json.dumps(cat, indent=2, ensure_ascii=False), encoding="utf-8")


def search_ikea(query: str, country="fr", lang="fr", size=10):
    url = f"https://sik.search.blue.cdtapps.com/{country}/{lang}/search-result-page"
    params = {
        "types": "PRODUCT",
        "q": query,
        "size": str(size),
        "c": "sr",
        "v": "20210322",
        "autocorrect": "true",
    }
    data = http_get_json(url, params=params)
    items = data.get("searchResultPage", {}).get("products", {}).get("main", {}).get("items", [])
    out = []
    for it in items:
        p = it.get("product", {})
        if not p:
            continue
        price_obj = p.get("salesPrice") or {}
        out.append({
            "itemNo": p.get("itemNo"),
            "itemNoGlobal": p.get("itemNoGlobal"),
            "name": p.get("name"),
            "typeName": p.get("typeName"),
            "measure": p.get("itemMeasureReferenceText"),
            "price_ttc": price_obj.get("numeral"),
            "currency": price_obj.get("currencyCode", "EUR"),
            "pipUrl": p.get("pipUrl"),
            "mainImageUrl": p.get("mainImageUrl"),
            "mainImageAlt": p.get("mainImageAlt"),
        })
    return out


def fetch_html_price_and_title(pip_url: str):
    """Fallback HTML scraper for exact live TTC price and full product title."""
    try:
        html = http_get(pip_url).decode("utf-8", "ignore")
    except Exception:
        return None, None
    price = None
    name = None
    for block in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
        try:
            d = json.loads(block)
            if isinstance(d, dict) and d.get("@type") == "Product":
                name = d.get("name") or name
                off = d.get("offers")
                if isinstance(off, dict):
                    p = off.get("price") or off.get("lowPrice")
                    if p is not None:
                        price = float(str(p).replace(",", "."))
        except Exception:
            pass
    if price is None:
        m = re.search(r'"price"\s*:\s*([0-9]+(?:\.[0-9]{1,2})?)', html)
        if m:
            price = float(m.group(1))
    return price, name


def check_and_download_glb(digits: str, slug: str, country="fr", lang="fr", force=False):
    """Query IKEA Rotera 3D API and save official GLB into assets/ikea/."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    # Reuse any existing GLB for this 8-digit SKU unless --force
    if not force:
        existing = sorted(ASSETS_DIR.glob(f"ikea_{digits}_*.glb"))
        if existing:
            return True, str(existing[0].relative_to(ROOT_DIR)).replace("\\", "/")

    try:
        exists_data = http_get_json(f"https://web-api.ikea.com/{country}/{lang}/rotera/data/exists/{digits}/")
        if not exists_data.get("exists", False):
            return False, None
        model_meta = http_get_json(f"https://web-api.ikea.com/{country}/{lang}/rotera/data/model/{digits}/")
        model_url = model_meta.get("modelUrl")
        if not model_url:
            return False, None
        glb_bytes = http_get(model_url, timeout=30)
        out_path = ASSETS_DIR / f"ikea_{digits}_{slug}.glb"
        out_path.write_bytes(glb_bytes)
        return True, str(out_path.relative_to(ROOT_DIR)).replace("\\", "/")
    except Exception:
        return False, None


def fetch_item(token: str, country="fr", lang="fr", force=False, download_glb=True, download_photo=True):
    raw_id, digits, is_combo, explicit_url = parse_input_token(token)
    catalog = load_catalog()
    if not force and raw_id in catalog:
        entry = catalog[raw_id]
        glb_ok = (not entry.get("has_glb")) or (entry.get("glb_path") and (ROOT_DIR / entry["glb_path"]).exists())
        img_ok = (not entry.get("photo_path")) or (ROOT_DIR / entry["photo_path"]).exists()
        if glb_ok and img_ok:
            return entry

    # 1. Search IKEA FR catalog API by SKU (returns name, typeName, measure, live TTC price, pipUrl, image!)
    hits = search_ikea(raw_id, country=country, lang=lang, size=3)
    if not hits and is_combo:
        hits = search_ikea(digits, country=country, lang=lang, size=3)
    hit = next((h for h in hits if (h.get("itemNo") or "").lower() in (raw_id, digits)), hits[0] if hits else {})

    pip_url = explicit_url or hit.get("pipUrl")
    price_ttc = hit.get("price_ttc")
    full_name = hit.get("name") or ""
    type_name = hit.get("typeName") or ""
    measure = hit.get("measure") or ""
    img_url = hit.get("mainImageUrl")

    # 2. Fallback to product page JSON-LD if price or title missing
    if pip_url and (price_ttc is None or not full_name):
        h_price, h_title = fetch_html_price_and_title(pip_url)
        if price_ttc is None and h_price is not None:
            price_ttc = h_price
        if not full_name and h_title:
            full_name = h_title

    slug = slugify(f"{full_name}_{type_name.split(',')[0]}" if full_name else raw_id)

    # 3. Download official product photo
    photo_rel = None
    if download_photo and img_url:
        REFS_DIR.mkdir(parents=True, exist_ok=True)
        photo_path = REFS_DIR / f"{raw_id}.jpg"
        if force or not photo_path.exists():
            try:
                photo_path.write_bytes(http_get(img_url, timeout=20))
            except Exception:
                photo_path = None
        if photo_path and photo_path.exists():
            photo_rel = str(photo_path.relative_to(ROOT_DIR)).replace("\\", "/")

    # 4. Check & download official 3D GLB from IKEA Rotera
    has_glb, glb_rel = (False, None)
    if download_glb:
        has_glb, glb_rel = check_and_download_glb(digits, slug, country=country, lang=lang, force=force)

    entry = {
        "id": raw_id,
        "sku": format_sku(digits),
        "digits": digits,
        "is_combo": is_combo,
        "name": full_name,
        "typeName": type_name,
        "measure": measure,
        "price_ttc": price_ttc,
        "currency": "EUR",
        "url": pip_url,
        "mainImageUrl": img_url,
        "photo_path": photo_rel,
        "has_glb": has_glb,
        "glb_path": glb_rel,
    }
    catalog[raw_id] = entry
    save_catalog(catalog)
    return entry


def main():
    p = argparse.ArgumentParser(description="Unified IKEA France metadata, photo & 3D GLB fetcher.")
    p.add_argument("items", nargs="*", help="One or more IKEA URLs or 8-digit SKUs (e.g. 40593882, s99614444)")
    p.add_argument("--search", help="Keyword search on IKEA France catalog")
    p.add_argument("--country", default="fr")
    p.add_argument("--lang", default="fr")
    p.add_argument("--force", action="store_true", help="Ignore local cache and re-fetch")
    p.add_argument("--no-glb", action="store_true", help="Skip 3D GLB download")
    p.add_argument("--no-photo", action="store_true", help="Skip reference photo download")
    args = p.parse_args()

    if args.search:
        res = search_ikea(args.search, country=args.country, lang=args.lang, size=8)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return

    if not args.items:
        p.print_help()
        sys.exit(1)

    results = []
    for tok in args.items:
        try:
            results.append(fetch_item(
                tok,
                country=args.country,
                lang=args.lang,
                force=args.force,
                download_glb=not args.no_glb,
                download_photo=not args.no_photo,
            ))
        except Exception as e:
            results.append({"input": tok, "error": str(e)})
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
