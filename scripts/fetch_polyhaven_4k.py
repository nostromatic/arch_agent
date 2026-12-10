#!/usr/bin/env python3
"""
Download CC0 4K PBR textures and 2K HDRIs from the Poly Haven API into textures/polyhaven/.

Default interior starter pack:
  - herringbone_parquet     (4K: Diffuse, nor_gl, Rough, Displacement) -> Oak herringbone flooring
  - beige_wall_002          (4K: Diffuse, nor_gl, Rough, Displacement) -> Architectural plaster walls
  - wood_cabinet_worn_long  (4K: nor_gl, Rough) -> Painted woodwork & millwork grain
  - suburban_garden         (2K EXR HDRI) -> Natural daytime exterior sky dome

Usage:
  python scripts/fetch_polyhaven_4k.py
  python scripts/fetch_polyhaven_4k.py --textures herringbone_parquet plaster_grey_04 --hdris suburban_garden
  python scripts/fetch_polyhaven_4k.py --res 2k
"""

import argparse
import json
import os
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "textures", "polyhaven")
HEADERS = {"User-Agent": "ArchAgent/1.0 (+https://github.com/nostromatic/arch_agent)"}

DEFAULT_TEXTURES = [
    ("herringbone_parquet", ("Diffuse", "nor_gl", "Rough", "Displacement")),
    ("beige_wall_002", ("Diffuse", "nor_gl", "Rough", "Displacement")),
    ("wood_cabinet_worn_long", ("nor_gl", "Rough")),
]
DEFAULT_HDRIS = ["suburban_garden"]


def fetch_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_file(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 1024:
        print(f"  [skip] {os.path.basename(dest)} (already cached)")
        return
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as resp, open(dest, "wb") as f:
        while True:
            chunk = resp.read(65536)
            if not chunk:
                break
            f.write(chunk)
    print(f"  [ok]   {os.path.basename(dest)} ({os.path.getsize(dest) // 1024} KB)")


def download_texture_maps(slug, res="4k", maps=("Diffuse", "nor_gl", "Rough", "Displacement")):
    print(f"[PolyHaven] Texture: {slug} ({res})")
    data = fetch_json(f"https://api.polyhaven.com/files/{slug}")
    asset_dir = os.path.join(OUT_DIR, slug)
    for m in maps:
        if m not in data or res not in data[m]:
            print(f"  [warn] {slug}: map '{m}' @ {res} not found (available: {list(data.get(m, {}).keys())})")
            continue
        formats = data[m][res]
        fmt = "jpg" if "jpg" in formats else ("png" if "png" in formats else next(iter(formats)))
        url = formats[fmt]["url"]
        fname = os.path.basename(url.split("?")[0])
        download_file(url, os.path.join(asset_dir, fname))


def download_hdri(slug, res="2k"):
    print(f"[PolyHaven] HDRI: {slug} ({res})")
    data = fetch_json(f"https://api.polyhaven.com/files/{slug}")
    formats = data["hdri"][res]
    fmt = "exr" if "exr" in formats else next(iter(formats))
    url = formats[fmt]["url"]
    fname = os.path.basename(url.split("?")[0])
    download_file(url, os.path.join(OUT_DIR, slug, fname))


def main():
    p = argparse.ArgumentParser(description="Download CC0 PBR textures & HDRIs from Poly Haven.")
    p.add_argument("--textures", nargs="*", default=None, help="Poly Haven texture slugs (default: starter pack)")
    p.add_argument("--hdris", nargs="*", default=None, help="Poly Haven HDRI slugs (default: suburban_garden)")
    p.add_argument("--res", default="4k", choices=("1k", "2k", "4k", "8k"), help="Texture resolution (default: 4k)")
    p.add_argument("--hdri-res", default="2k", choices=("1k", "2k", "4k", "8k"), help="HDRI resolution (default: 2k)")
    args = p.parse_args()

    if args.textures is None and args.hdris is None:
        for slug, maps in DEFAULT_TEXTURES:
            download_texture_maps(slug, res=args.res, maps=maps)
        for slug in DEFAULT_HDRIS:
            download_hdri(slug, res=args.hdri_res)
    else:
        for slug in (args.textures or []):
            download_texture_maps(slug, res=args.res)
        for slug in (args.hdris or []):
            download_hdri(slug, res=args.hdri_res)

    print("[PolyHaven] All downloads complete!")


if __name__ == "__main__":
    main()
