# Changelog

All notable changes to **ArchAgent** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.0] - 2026-12-10

### Added
- **Agent Playbook (`AGENTS.md` v2.0):** Complete, cross-project workflow rules covering SketchCraft CAD vs. Blender 5.x Cycles division of responsibilities, Existing State vs. Design Proposal separation, semantic `Int_*` material contract, 2-point vertical architectural cameras, zero-collision Cloth drapery, real-world paint sRGB-to-Linear calibration, and daytime/nighttime lighting.
- **Non-Destructive CAD-to-Blender Sync (`scripts/sync_sketchcraft.py`):** Replaces only `01_Architecture_FBX` and `04_Window_Portals` on FBX re-import, automatically heals opaque SketchCraft window backing polygons, generates 1:1 world-meter tangent-space `UVMap`s for 4K normal maps, adds subtle architectural edge micro-bevels, and creates Cycles Window Portals.
- **Semantic Cycles PBR Material Library (`scripts/material_library.py`):** Automatic shader upgrades for `Int_Wall_Plaster`, `Int_Ceiling_White`, `Int_Floor_Oak`, `Int_Cabinet_*`, `Int_Counter_Quartz`, `Int_Tile_Backsplash`, `Int_Metal_*`, `Int_Brass`, `Int_Porcelain`, and shadow-bypass `Int_Glass_Arch`.
- **Unified IKEA Fetcher (`scripts/ikea_fetch.py`):** Self-contained CLI accepting IKEA URLs or 8-digit SKUs across any IKEA locale (`--country`/`--lang`) to fetch live prices, dimensions, official reference photos, and Rotera 3D `.glb` models with persistent local caching (`assets/ikea/catalog.json`).
- **Poly Haven CC0 4K Asset Downloader (`scripts/fetch_polyhaven_4k.py`):** CLI to download 4K PBR texture sets and 2K EXR HDRIs directly from the Poly Haven API.
- **Cross-Platform Cycles Renderer (`scripts/render_interior.py`):** Automatic compute backend detection (`OPTIX -> CUDA -> HIP -> ONEAPI -> METAL -> CPU`) with OpenImageDenoise (`RGB_ALBEDO_NORMAL`, `ACCURATE`).
- **Print-Ready A4 PDF Exporter (`scripts/export_shopping_list_pdf.py`):** Zero-dependency Markdown-to-PDF pipeline using headless Edge/Chrome/Chromium with clickable product links, hero render strips, and clean page breaks.
- **Starter Room Example & Templates:** Added `examples/starter_room/build_starter_room.py`, `templates/mcp_config.example.json`, `templates/shopping_list.template.md`, `docs/MCP_SETUP.md`, `README.md`, `CONTRIBUTING.md`, `.gitignore`, `.gitattributes`, and MIT `LICENSE`.
