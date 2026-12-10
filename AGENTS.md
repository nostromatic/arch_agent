# ArchAgent — Interior Architectural 3D Modeling & Photorealistic Rendering Workflow

> **Version:** 2.0 — Agent-ready, cross-project workflow pairing **SketchCraft** (parametric CAD source of truth) with **Blender 5.x** (Cycles GPU/CPU ground-truth interior photorealism), unified **IKEA Rotera 3D & catalog fetching**, **Poly Haven 4K CC0 PBR textures**, and automated **PDF shopping list / scope-of-works generation**.

---

## 1. Division of Responsibilities

Keep a strict boundary between **architectural CAD geometry** and **look-dev / interior staging** so layout revisions never destroy lighting, cameras, materials, or furniture:

| Layer | Tool | Owns |
|---|---|---|
| **Architectural CAD (Source of Truth)** | **SketchCraft** (CLI / Desktop GUI / MCP) | Exact dimensions (meters, Z-up), walls, floor/ceiling slabs, openings (doors/windows), built-in millwork & cabinetry, moldings, stairs, `check` watertight validation, 2D plans/elevations/PDF/IFC. |
| **Photoreal Rendering & Staging** | **Blender 5.x** (Cycles via MCP live + CLI headless) | Cycles rendering (OptiX/CUDA/HIP/Metal/CPU + OpenImageDenoise), 4K PBR shaders, Architectural Glass, Window Portals, HDRI + Sun lighting, practical lamps, 2-point vertical cameras, Cloth-simulated textiles, official IKEA Rotera GLBs & Poly Haven/Sketchfab entourage. |
| **Procurement & Deliverables** | **Reusable Python CLIs (`scripts/`)** | `ikea_fetch.py` (live prices, dimensions, photos & 3D GLBs), `fetch_polyhaven_4k.py` (CC0 4K textures & HDRIs), `export_shopping_list_pdf.py` (print-ready A4 PDF with clickable links & renovation scope). |
| **Optional Editorial Polish (Manual)** | **Multimodal Image Model (e.g., Gemini)** | Subtle lived-in micro-detail or editorial grading on top of a physically lit Cycles ground-truth render (strictly preserving geometry & light direction). |

---

## 2. Project Lifecycle: Existing State vs. Design Proposals

Always separate the **as-built Existing State** from **interior design proposals** so measurements can be updated later without losing the reference baseline:

1. **Existing State (`projects/existing_state.sketchcraft` + `blender/existing_state.blend`)** — Frozen as-built baseline (walls, openings, radiators, moldings, ceiling medallions, no proposed furniture). **Never overwrite** when exploring design concepts.
2. **Design Proposal (`projects/proposal_1.sketchcraft` + `blender/proposal_1.blend`)** — Duplicated from the Existing State to test partition changes, furniture layouts, lighting, textiles, and paint palettes.
3. **Persistent Shopping List & Renovation Scope (`shopping_list_<room>.md` -> `.pdf`)** — Updated on every product addition with exact retailer URL, SKU, unit price (incl. tax), quantity, subtotal, total budget, and a table comparing renovation works against the Existing State.

---

## 3. Semantic Interior Material Contract

Assign these exact material names in SketchCraft (`{"cmd":"material","name":"...","color":[r,g,b]}`) so [scripts/sync_sketchcraft.py](scripts/sync_sketchcraft.py) and [scripts/material_library.py](scripts/material_library.py) automatically bind calibrated Cycles PBR shaders on every non-destructive FBX re-import:

| SketchCraft Material Name | Blender Cycles PBR Shader |
|---|---|
| `Int_Wall_Plaster` | Warm matte architectural lime/eggshell plaster (4K normal + micro-stipple) |
| `Int_Wall_Plaster_Sage` *(or accent)* | Tinted matte architectural plaster (exact sRGB -> Linear paint conversion) |
| `Int_Ceiling_White` | High-albedo matte architectural ceiling white (`roughness ≈ 0.88`) |
| `Int_Floor_Oak` | World-meter 4K herringbone or staggered white-oak planks (`Coat Normal` wired) |
| `Int_Cabinet_Walnut` | Rich matte-satin natural walnut wood grain + subtle clearcoat |
| `Int_Cabinet_Sage` / `Int_Cabinet_White` | Satin painted millwork cabinetry (`roughness ≈ 0.32–0.35`) |
| `Int_Trim_DarkOlive` / `Int_Trim_White` | Satin-lacquered architectural woodwork, moldings, doors & radiators |
| `Int_Counter_Quartz` | Honed Calacatta quartz with warm diagonal veining + soft sheen |
| `Int_Tile_Backsplash` | Glazed handmade Zellige/subway ceramic tile (`15cm × 7.5cm`) with recessed grout |
| `Int_Metal_BrushedSteel` | Brushed stainless steel (`metallic = 0.96`) |
| `Int_Metal_Black` | Matte anodized architectural black metal (window frames, hardware) |
| `Int_Brass` | Brushed/antiqued architectural brass (`metallic = 0.95`) |
| `Int_Porcelain` | Glossy glazed ceramic / sanitaryware |
| `Int_Glass_Arch` (or `Glass`) | **Cycles Architectural Glass** (`Light Path` shadow/diffuse bypass -> zero sun fireflies) |
| `Int_Glass_Frosted` | Acid-etched frosted translucent glass (interior glazed doors) |

---

## 4. Battle-Tested Rules & Gotchas (Empirically Verified)

### SketchCraft CAD Rules
1. **UTF-8 Without BOM for `.jsonl` Scripts:** On Windows PowerShell 5.1, `Set-Content -Encoding UTF8` writes a BOM that breaks `sketchcraft run`. Always write UTF-8 **without BOM** (e.g., from Python `encoding="utf-8"` or pipe into `sketchcraft serve`).
2. **`"as"` Goes on `begin_group`, NOT `end_group`:** `begin_group` returns `{"group": ID}`; `end_group` returns `{"ok": true}`.
3. **Units & Orientation:** Always **meters, Z-up**, front faces **`-Y`**.
4. **Always `check` Before Exporting:** Confirm `all_closed: true` and `floating.count == 0`. Use `split_solids=True` on pierced walls and `0.4 mm` sibling inset inside multi-box groups so coplanar faces never create non-manifold shells.
5. **Built-in `Window` Opaque Backing:** SketchCraft's built-in `insert {asset: "window"}` creates 2 large opaque backing triangles that block interior sunlight. `sync_sketchcraft.py` strips them automatically on every sync.

### Export Bridge: SketchCraft -> Blender
| Format | Objects | Material Names | Scale | Verdict |
|---|---|---|---|---|
| **`export_fbx`** | **Preserved** (individual meshes per group) | **Preserved** (`Int_*`, `Glass`, etc.) | 1:1 meters | **REQUIRED DEFAULT** |
| `export_obj` | Partially merged | Renamed to `c_<hex>` | 1:1 meters | Avoid |
| `export_glb` | Flattened to **1 single mesh** | Destroyed (`Material_0..N`) | 1:1 meters | **DO NOT USE** |

### Blender 5.x Interior Photorealism Rules
1. **1:1 World-Meter Tangent-Space UVs (`UVMap`) — CRITICAL:**
   - SketchCraft FBX meshes export with `0` UV layers. Cycles `ShaderNodeNormalMap` **requires** tangent-space UVs; without them, 4K normal maps silently fail.
   - `scripts/sync_sketchcraft.py` automatically runs `generate_world_meter_uvs(obj)` (`1.0 UV = 1.0 real meter`) on every imported mesh.
   - Always connect stacked `Normal Map -> Bump` to **BOTH `BSDF.Normal` AND `BSDF.Coat Normal`** whenever `Coat Weight > 0`. Never leave `Coat Normal` unconnected or surfaces look plastic-coated.
2. **GPU Compute & Denoiser (`scripts/render_interior.py`):**
   - Auto-detects `OPTIX -> CUDA -> HIP -> ONEAPI -> METAL -> CPU`. On NVIDIA RTX GPUs, always verify `prefs.compute_device_type = 'OPTIX'` (leaving `'NONE'` silently falls back to CPU!).
   - Always use **`OPENIMAGEDENOISE` (`RGB_ALBEDO_NORMAL`, `ACCURATE`)** instead of OptiX denoiser to preserve crisp 4K wood pores, plaster stipple, woven textiles, and brushed metal grain.
   - **OptiX Cache Hygiene:** Set `OPTIX_CACHE_PATH` to your system temp directory (`$env:OPTIX_CACHE_PATH = $env:TEMP` on Windows, `OPTIX_CACHE_PATH=/tmp` on Linux/macOS) before headless Blender runs so `optix7cache.db` is never written into the workspace.
3. **Non-Destructive Collections:**
   - `01_Architecture_FBX` — **Owned by SketchCraft.** Replaced cleanly on every `sync_sketchcraft.py` run.
   - `04_Window_Portals` — **Auto-rebuilt** on every sync (`ldata.cycles.is_portal = True`).
   - `02_Site_Exterior`, `03_Entourage_Interior`, `03_Mobilier_*`, `04_Lighting_Cameras` — **Owned by Blender.** Preserved across every CAD edit!
4. **True 2-Point Architectural Cameras:**
   - Lens `19mm–28mm` (36mm full-frame sensor), eye height `1.30m–1.45m`.
   - **Never pitch/tilt cameras up or down** (`rotation_euler.x = 90°`, `rotation_euler.y = 0°` strictly). Use `cam_data.shift_y` to balance floor/ceiling framing while keeping all vertical lines 100% plumb.
5. **Daytime & Nighttime Photographic Lighting Playbook:**
   - **Daytime:** Natural window light (Poly Haven HDRI + single coherent directional `SUN` at `18°–22°` elevation, `5150K`, soft `angle ≈ 4.5°` + restrained cool sky window bounce `AREA` lights with `visible_camera = False`, `visible_glossy = False`, `visible_transmission = False`) must supply 85–90% of room illumination. Keep daytime practical bulbs OFF (`0 W`) to avoid unnatural double-lighting or blown highlights.
   - **Nighttime:** Switch in-memory (without overwriting the daytime `.blend`): deep twilight exterior world, sunlight & sky bounce OFF, warm practical lamps (`2300K–2600K`) with physical fabric/paper translucency + shadow-ray transparent bypass ONLY on lampshade polygons (never metal stems or wooden furniture!).
   - **Color Management:** `AgX` (`AgX - Medium High Contrast`), `max_bounces = 12`, `diffuse_bounces = 8`, `transmission_bounces = 8`, `sample_clamp_direct = 0.0`, `sample_clamp_indirect = 10.0`.
6. **Zero-Collision Cloth Drapery (Bedding & Curtains):**
   - Measure exact millimeter bounds of imported bed frames (side rails, footboard, tilted headboard) and construct a multi-part collision shell BEFORE simulating Cloth.
   - Bake `UVMap` (`1.0 UV = 1.0 meter`) onto flat cloth meshes **before** simulation so printed textile patterns deform naturally across every fold.
   - Enable `use_self_collision = True` and simulate layered blankets/cuffs directly over an **evaluated collider of the already-solidified duvet** (never use `SHRINKWRAP` over folded cloth, which creates pinched notches).
   - For curtains, pin the top heading-tape rows in a vertex group (`Pin_Top`) and run real gravity Cloth relaxation over wall/radiator & floor colliders.
7. **Blender 5.x API Gotchas:**
   - `ShaderNodeTexSky.sky_type`: Use `'MULTIPLE_SCATTERING'` (`'NISHITA'` removed in 5.3).
   - `AreaLight` portal flag lives on `ldata.cycles.is_portal = True`.
   - Look up shader nodes by `node.type` (never localized node names).
   - `Material.use_nodes` / `World.use_nodes` are deprecated in 5.x (node trees always exist).
8. **Real-World Paint Calibration:**
   - Always verify official manufacturer HEX/sRGB values and convert **sRGB -> Linear Rec.709** before writing to `Base Color`.
   - Multiply linear paint color with a **`1.00`-centered (`0.95–1.05`)** 4K plaster luminance pass + tight corner-only AO (`Distance <= 0.22m`, `Factor <= 0.25`).
9. **Exact Real-World Product Modeling Hierarchy (Never Model Named Products From Memory!):**
   - **Step 1 — Fetch Official Data, Photo & 3D GLB First:**
     Always run the unified workspace CLI with a single consistent command shape:
     ```bash
     python scripts/ikea_fetch.py <url_or_sku> [...] --country fr --lang fr
     ```
     *(Uses local cache `assets/ikea/catalog.json`, saves official `.glb` to `assets/ikea/` and photo to `assets/ikea/refs/`.)*
   - **Step 2 — Inspect Before Placing / Modeling:**
     Always inspect downloaded GLB bounding boxes, axes, and material slots in Blender (some GLBs lie flat in XY or have off-center origins; mirror glass slots should be upgraded to physical silvered mirror shaders `Metallic = 1.0, Roughness = 0.005`). If no GLB exists, inspect the official product photo & dimensions BEFORE custom modeling.
   - **Step 3 — Visual Verification:**
     Inspect close-ups or isolated views before running final high-sample room renders.

---

## 5. Workspace Layout

```text
arch_agent/
├── AGENTS.md                        # AI agent architectural workflow rules (this file)
├── README.md                        # Full installation, MCP setup & quick-start guide
├── CHANGELOG.md                     # Version history
├── CONTRIBUTING.md                  # Contribution & validation guidelines
├── LICENSE                          # Apache-2.0 License
├── setup.ps1                        # Tiny Windows setup & MCP config generator
├── docs/
│   ├── GETTING_STARTED.md           # Plain-English installation guide
│   ├── WORKFLOW_AND_PROMPTS.md      # Step-by-step agentic workflow & example prompts
│   ├── MCP_SETUP.md                 # Optional live Blender & SketchCraft MCP setup
│   └── FAQ.md                       # Common questions & privacy notes
├── templates/
│   ├── mcp_config.example.json      # Copy-paste MCP server configuration
│   └── shopping_list.template.md    # Reusable shopping list & renovation works template
├── examples/
│   └── starter_room/
│       └── build_starter_room.py    # Minimal parametric SketchCraft starter room example
├── scripts/
│   ├── ikea_fetch.py                # Unified IKEA live price, photo & Rotera 3D GLB fetcher
│   ├── fetch_polyhaven_4k.py        # CC0 4K PBR texture & 2K HDRI downloader
│   ├── material_library.py          # Semantic Int_* Cycles PBR shader library
│   ├── sync_sketchcraft.py          # Non-destructive FBX sync + UVs + window portals
│   ├── render_interior.py           # Auto GPU/CPU Cycles + OpenImageDenoise renderer
│   └── export_shopping_list_pdf.py  # Markdown -> print-ready A4 PDF converter
├── input_assets/                    # (Git-ignored contents) Your site photos & floor plans
├── projects/                        # (Git-ignored) Your .sketchcraft CAD source files
├── exports/                         # (Git-ignored) Disposable FBX sync exports
├── blender/                         # (Git-ignored) Your persistent .blend look-dev scenes
├── assets/ikea/                     # (Git-ignored) Cached IKEA GLBs, photos & catalog.json
├── textures/polyhaven/              # (Git-ignored) Cached CC0 4K PBR textures & HDRIs
└── renders/                         # (Git-ignored) Draft & final PNG/JPG/MP4 renders
```

---

## 6. Optional Cherry on the Cake — Gemini Nano Banana 3 Finishing Prompts

When polishing physically lit Cycles renders (or generating a silent virtual visit video) in **Gemini Nano Banana 3** / Gemini video:

- **Photorealistic Still Photo:**
  > *"Turn this 3D render into a candid, unedited real-life photograph shot on a full-frame DSLR (28mm lens, f/5.6). Strictly preserve the exact room geometry, camera angle, proportions, furniture placement, and aspect ratio — do not add, remove, or move any object. Replace CGI smoothness with natural physical textures and subtle imperfections: slightly uneven painted plaster, real wood grain and minor wear, natural linen creases and fabric weave, deep contact shadows, faint reflections on glass and metal, and authentic daylight falloff with natural highlights near windows. True-to-life white balance, fine sensor grain, indistinguishable from a real interior photograph."*

- **Silent Virtual Visit Video (always without sound):**
  > *"Create a smooth, photorealistic architectural virtual tour video starting from this interior photo. Slowly glide forward and gently pan across the room at eye level (28mm full-frame camera on a stabilized gimbal), revealing the space naturally without warping walls or proportions. Strictly preserve the exact room layout, furniture, fabrics, mirrors, and lighting direction — do not morph, add, or remove any objects. Natural camera physics, crisp mirror reflections, subtle film grain. Completely silent video: no sound, no music, no ambient noise, no voiceover."*
