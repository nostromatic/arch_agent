# Changelog

All notable changes to **ArchAgent** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.0] - 2026-12-10

### Added
- **Agent Playbook (`AGENTS.md`):** End-to-end interior architecture rules for AI coding agents (Antigravity, Claude Code, OpenCode) combining SketchCraft CAD, Blender 5.x Cycles rendering, Cloth drapery, and IKEA staging.
- **Non-Destructive CAD-to-Blender Sync (`scripts/sync_sketchcraft.py` & `scripts/material_library.py`):** Replaces only `01_Architecture_FBX` and `04_Window_Portals` on FBX re-import, strips opaque window backings, generates 1:1 world-meter UVs, and binds semantic `Int_*` PBR shaders.
- **Unified IKEA Fetcher (`scripts/ikea_fetch.py`):** Fetches live prices, dimensions, official photos, and official Rotera 3D `.glb` models from IKEA URLs or SKUs with local caching.
- **Poly Haven 4K PBR Downloader (`scripts/fetch_polyhaven_4k.py`):** Downloads CC0 4K textures and 2K EXR HDRIs.
- **Cross-Platform Cycles Renderer (`scripts/render_interior.py`):** Auto-detects `OPTIX -> CUDA -> HIP -> ONEAPI -> METAL -> CPU` with OpenImageDenoise (`RGB_ALBEDO_NORMAL`, `ACCURATE`).
- **A4 PDF Shopping List Exporter (`scripts/export_shopping_list_pdf.py`):** Converts Markdown shopping lists + renovation scope tables into print-ready A4 PDFs with clickable links.
- **Agent-First Documentation & Templates:** Simple prompt-driven `README.md`, `docs/MCP_SETUP.md`, `templates/`, `examples/starter_room/`, `CONTRIBUTING.md`, `.gitignore`, and **Apache-2.0** `LICENSE`.
