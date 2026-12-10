# ArchAgent

**An agentic, non-destructive workflow for interior architecture, parametric 3D modeling, photorealistic Cycles rendering, real-world IKEA staging, and automated PDF shopping lists.**

[![License: MIT](https://img.shields.io/badge/License-MIT-39422A.svg)](LICENSE)
[![Blender 5.x](https://img.shields.io/badge/Blender-5.x%20Cycles-E87D0D.svg)](https://www.blender.org/download/)
[![SketchCraft](https://img.shields.io/badge/CAD-SketchCraft%20CLI%20%2F%20MCP-2F5B3E.svg)](https://sketchcraft.dev/)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg)](https://www.python.org/downloads/)

ArchAgent pairs **SketchCraft** (parametric CAD source of truth in meters, Z-up) with **Blender 5.x Cycles** (physically-based ground-truth interior photorealism) and a set of self-contained Python utilities so AI coding agents (**Antigravity**, **Claude Code**, **Cursor**, **Codex**, etc.) and architects can iterate on room layouts without ever breaking lighting, cameras, materials, or furniture.

---

## Architecture Overview

```mermaid
flowchart LR
    A["Site Photos & Floor Plans<br/>(input_assets/)"] --> B["SketchCraft CAD<br/>(Existing State & Proposals)"]
    B -->|"export_fbx (1:1 meters)"| C["sync_sketchcraft.py<br/>(Non-Destructive Sync + UVs + Portals)"]
    D["Poly Haven CC0 4K PBR<br/>(fetch_polyhaven_4k.py)"] --> C
    E["IKEA Rotera 3D & Prices<br/>(ikea_fetch.py)"] --> F["Blender 5.x Look-Dev & Cloth Staging<br/>(blender/*.blend)"]
    C --> F
    F -->|"render_interior.py<br/>(Cycles GPU/CPU + OIDN)"| G["Day & Night Photoreal Renders<br/>(renders/)"]
    E --> H["Shopping List & Works Scope<br/>(Markdown -> export_shopping_list_pdf.py)"]
    G --> H
    H --> I["Print-Ready A4 PDF<br/>(Clickable Links & Budget)"]
```

### Key Capabilities
- **Strict CAD vs. Look-Dev Separation:** Re-syncing architectural changes from SketchCraft replaces only `01_Architecture_FBX` and `04_Window_Portals`, preserving all furniture, cameras, lighting, and custom materials.
- **Automatic Interior ArchViz Healing:** `sync_sketchcraft.py` strips opaque SketchCraft window backing polygons, generates true **1:1 world-meter tangent-space UVs (`UVMap`)** so 4K normal maps work properly in Cycles, applies subtle edge micro-bevels, and auto-places Cycles Window Portals.
- **Unified IKEA Product Fetcher (`scripts/ikea_fetch.py`):** Accepts IKEA product URLs or 8-digit SKUs, fetches live retail prices, dimensions, official reference photos, and downloads official **IKEA Rotera 3D `.glb` models** with persistent local caching (`assets/ikea/catalog.json`).
- **One-Command CC0 4K PBR Starter Pack (`scripts/fetch_polyhaven_4k.py`):** Downloads free CC0 4K wood, plaster, and 2K EXR HDRIs directly from the Poly Haven API.
- **Cross-Platform Cycles Renderer (`scripts/render_interior.py`):** Auto-detects `OPTIX -> CUDA -> HIP -> ONEAPI -> METAL -> CPU` and enforces **OpenImageDenoise (`RGB_ALBEDO_NORMAL`, `ACCURATE`)** to preserve fine 4K textures.
- **Print-Ready A4 PDF Deliverables (`scripts/export_shopping_list_pdf.py`):** Converts Markdown shopping lists + renovation scope tables + hero renders into clean A4 PDFs with clickable product links using headless Edge/Chrome/Chromium (zero third-party Python dependencies).
- **Drop-In Agent Playbook (`AGENTS.md`):** Battle-tested rules covering SketchCraft watertight modeling, Blender 5.x API quirks, 2-point vertical architectural cameras, Cloth zero-collision drapery, real-world paint sRGB-to-Linear calibration, and daytime/nighttime lighting.

---

## Requirements & Installation

### 1. Required Software

| Software | Version | Purpose | Download |
|---|---|---|---|
| **Blender** | `5.0+` *(verified on `5.3.0`)* | Cycles rendering, PBR shaders, Cloth physics, glTF/FBX import, bundled Python | [blender.org/download](https://www.blender.org/download/) |
| **SketchCraft CLI** *(+ optional Desktop GUI)* | `0.3.16+` | Parametric architectural CAD, watertight `check`, FBX export, optional MCP server | [sketchcraft.dev](https://sketchcraft.dev/) |
| **Git** | Any recent | Clone & version-control the toolkit | [git-scm.com/downloads](https://git-scm.com/downloads) |
| **Python** | `3.10+` *(or use Blender's bundled Python)* | Running `ikea_fetch.py`, `fetch_polyhaven_4k.py`, `export_shopping_list_pdf.py`, CAD builders | [python.org/downloads](https://www.python.org/downloads/) |
| **uv** *(optional, for Blender MCP)* | Latest | Running `uvx blender-mcp` without manual Python venvs | [docs.astral.sh/uv](https://docs.astral.sh/uv/getting-started/installation/) |
| **Edge / Chrome / Chromium** *(optional, for PDF export)* | Any recent | Headless HTML-to-PDF conversion in `export_shopping_list_pdf.py` | Pre-installed on Windows (Edge) or [chromium.org](https://www.chromium.org/) |

> **GPU Recommendation:** An NVIDIA RTX GPU (`OPTIX`), Apple Silicon (`METAL`), or AMD RDNA (`HIP`) dramatically accelerates Cycles rendering (e.g., `1500×1000 @ 128 spp` takes ~25–35s on an RTX 3060 Laptop GPU). CPU fallback works automatically when no GPU is detected.

---

### 2. Clone & Place SketchCraft CLI

```bash
git clone git@github.com:nostromatic/arch_agent.git
cd arch_agent
```

Place the downloaded **SketchCraft CLI** binary inside `cli/`:
- **Windows:** `cli/sketchcraft.exe`
- **macOS / Linux:** `cli/sketchcraft` (run `chmod +x cli/sketchcraft`)

*(The `cli/` folder is git-ignored so platform binaries are never committed.)*

---

### 3. Configure MCP Servers (Live AI Co-Editing)

ArchAgent works both **headlessly via CLI** and **interactively via MCP** with Antigravity, Claude Desktop, Claude Code, Cursor, or any MCP-compatible client.

Copy [`templates/mcp_config.example.json`](templates/mcp_config.example.json) into your AI client's MCP configuration and replace `/ABSOLUTE/PATH/TO/arch_agent` with your actual workspace path:

```json
{
  "mcpServers": {
    "blender": {
      "command": "uvx",
      "args": ["blender-mcp"]
    },
    "sketchcraft": {
      "command": "/ABSOLUTE/PATH/TO/arch_agent/cli/sketchcraft",
      "args": ["mcp", "--workspace", "/ABSOLUTE/PATH/TO/arch_agent"]
    }
  }
}
```

For full step-by-step instructions (installing the `blender-mcp` addon in Blender, enabling Poly Haven / Sketchfab, connecting on port `9876`, and installing the optional Blender IKEA Browser extension), see **[`docs/MCP_SETUP.md`](docs/MCP_SETUP.md)**.

---

## Quick-Start Walkthrough

> **Tip (Windows):** If `python` is not in your `PATH`, you can invoke Blender's bundled Python directly:
> `"C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe"`

### Step 1 — Download CC0 4K PBR Textures & HDRI
```bash
python scripts/fetch_polyhaven_4k.py
```
Downloads `herringbone_parquet`, `beige_wall_002`, `wood_cabinet_worn_long`, and the `suburban_garden` 2K EXR HDRI into `textures/polyhaven/`.

### Step 2 — Fetch Real IKEA Products (Prices, Photos & Official 3D GLBs)
```bash
python scripts/ikea_fetch.py \
  https://www.ikea.com/fr/fr/p/tonstad-table-extensible-plaque-chene-40593882/ \
  https://www.ikea.com/fr/fr/p/flyghoejd-lampadaire-pied-laiton-beige-50574473/ \
  --country fr --lang fr
```
Outputs structured JSON, caches metadata in `assets/ikea/catalog.json`, saves official product photos to `assets/ikea/refs/`, and downloads official Rotera `.glb` 3D models to `assets/ikea/`.

*(Supports any IKEA country/language pair, e.g. `--country us --lang en`, `--country de --lang de`, `--country gb --lang en`, or keyword search via `--search "oak desk"`.)*

### Step 3 — Build & Validate the Starter Architectural Room
```bash
python examples/starter_room/build_starter_room.py
```
Generates `projects/starter_room.sketchcraft`, validates watertight solids (`all_closed=True`, `floating=0`), and exports `exports/starter_room.fbx` with semantic `Int_*` materials.

### Step 4 — Non-Destructive Sync into Blender
```bash
# Windows PowerShell
$env:OPTIX_CACHE_PATH = $env:TEMP
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" --background --python scripts/sync_sketchcraft.py -- --fbx exports/starter_room.fbx --save blender/starter_room.blend

# macOS / Linux
OPTIX_CACHE_PATH=/tmp blender --background --python scripts/sync_sketchcraft.py -- --fbx exports/starter_room.fbx --save blender/starter_room.blend
```

### Step 5 — Render Photorealistic Views (Cycles + OpenImageDenoise)
```bash
OPTIX_CACHE_PATH=/tmp blender --background blender/starter_room.blend --python scripts/render_interior.py -- \
  --camera Cam_Hero --samples 128 --width 1500 --height 1000 --out renders/starter_hero.png
```

### Step 6 — Generate a Print-Ready A4 PDF Shopping List
```bash
python scripts/export_shopping_list_pdf.py \
  --input templates/shopping_list.template.md \
  --output shopping_list_room1.pdf \
  --images renders/starter_hero.png
```

---

## Reusable Scripts Reference

| Script | Purpose | Key Arguments |
|---|---|---|
| [`scripts/ikea_fetch.py`](scripts/ikea_fetch.py) | Fetch live IKEA prices, dimensions, photos & official Rotera 3D GLBs | `<url_or_sku>...`, `--search`, `--country`, `--lang`, `--force` |
| [`scripts/fetch_polyhaven_4k.py`](scripts/fetch_polyhaven_4k.py) | Download CC0 4K PBR maps & 2K EXR HDRIs from Poly Haven | `--textures`, `--hdris`, `--res`, `--hdri-res` |
| [`scripts/sync_sketchcraft.py`](scripts/sync_sketchcraft.py) | Non-destructively sync SketchCraft FBX into `01_Architecture_FBX` + 1m UVs + Window Portals | `--fbx`, `--save`, `--no-portals` |
| [`scripts/material_library.py`](scripts/material_library.py) | Semantic `Int_*` Cycles PBR shader library (Architectural Glass, plaster, wood, tile, metals) | Imported by `sync_sketchcraft.py` |
| [`scripts/render_interior.py`](scripts/render_interior.py) | Headless Cycles renderer with auto GPU/CPU detection & OpenImageDenoise | `--camera`, `--samples`, `--width`, `--height`, `--exposure`, `--cpu`, `--out` |
| [`scripts/export_shopping_list_pdf.py`](scripts/export_shopping_list_pdf.py) | Convert Markdown shopping list & works recap into a styled A4 PDF | `--input`, `--output`, `--images`, `--title`, `--badge-label` |

---

## Using ArchAgent with Your Own Projects

1. Drop your site photos and floor plans into `input_assets/` *(automatically git-ignored)*.
2. Open the repository in **Antigravity**, **Claude Code**, **Cursor**, or **Codex** — the agent automatically loads **[`AGENTS.md`](AGENTS.md)** as its architectural playbook.
3. Ask the agent to:
   - Model the **Existing State** first (`projects/existing_state.sketchcraft` + `blender/existing_state.blend`),
   - Branch a **Design Proposal** (`proposal_1`) to test wall removals, partitions, furniture, paint codes, and lighting,
   - Track every real product in a persistent `shopping_list_<room>.md` and export a clean A4 PDF.

All personal inputs (`input_assets/`, `projects/`, `blender/`, `exports/`, `renders/`, `shopping_list_*.md/pdf`) and heavy downloads (`cli/`, `assets/`, `textures/`) are **git-ignored by default**, so you can keep private client or home projects inside the same workspace safely.

---

## Troubleshooting

- **`optix7cache.db` appears in the repo:** Set `OPTIX_CACHE_PATH` to your temp directory before running Blender headless.
- **Blender silently renders on CPU instead of GPU:** Ensure you run through `scripts/render_interior.py` (which sets `prefs.compute_device_type` to `OPTIX`/`CUDA`/`HIP`/`METAL`, never leaving it at `'NONE'`).
- **4K normal maps look flat on SketchCraft geometry:** Always import via `scripts/sync_sketchcraft.py` (never raw FBX import), which creates the required `1:1` world-meter tangent-space `UVMap`.
- **Windows PowerShell `sketchcraft run` fails with `bad JSON at line 1 column 1`:** PowerShell 5.1 `Set-Content -Encoding UTF8` writes a UTF-8 BOM. Generate `.jsonl` scripts via Python (`encoding="utf-8"`) or pipe via `sketchcraft serve`.
- **`export_shopping_list_pdf.py` cannot find a browser:** Install Microsoft Edge, Google Chrome, or Chromium, or ensure it is in your `PATH`.

---

## Contributing & License

Contributions, bug fixes, and additional reusable interior modules are welcome — see [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`CHANGELOG.md`](CHANGELOG.md).

Released under the **[MIT License](LICENSE)**.
