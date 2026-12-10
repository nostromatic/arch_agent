# MCP & Extension Setup Guide

ArchAgent works completely headlessly via CLI, and can also connect **live** to **Blender 5.x** and the **SketchCraft Desktop App** via Model Context Protocol (MCP) servers.

---

## 1. Blender MCP (`blender-mcp`)

Blender MCP lets your AI agent inspect the live Blender scene, execute Python code directly in an open viewport, capture viewport/rendered screenshots (`look`), and search/import assets from Poly Haven or Sketchfab.

### Step A — Install `uv`
Install Astral's `uv` so your MCP client can launch `blender-mcp` via `uvx`:
- **Windows (PowerShell):**
  ```powershell
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
  ```
- **macOS / Linux:**
  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```

### Step B — Install the Blender MCP Addon
1. Download `addon.py` from the official repository: [github.com/ahujasid/blender-mcp](https://github.com/ahujasid/blender-mcp).
2. Open **Blender 5.x**.
3. Go to **Edit → Preferences → Add-ons → Install from Disk...** and select `addon.py`.
4. Enable **Interface: Blender MCP**.
5. In the 3D Viewport, press **`N`** to open the sidebar → open the **BlenderMCP** tab:
   - *(Recommended)* Check **Use assets from Poly Haven** for free CC0 4K PBR textures, HDRIs, and models.
   - Click **Connect to MCP server** (listens on `localhost:9876`).

### Step C — Register in Your AI Client
Add the `blender` entry to your MCP client config (Antigravity, Claude Desktop, Cursor, etc.):

```json
{
  "mcpServers": {
    "blender": {
      "command": "uvx",
      "args": ["blender-mcp"]
    }
  }
}
```

---

## 2. SketchCraft MCP (Optional Live CAD Co-Editing)

The SketchCraft CLI includes a built-in MCP server that syncs bidirectionally with the open **SketchCraft Desktop App** (~1 second latency, with separate undo stacks).

### Step A — Download SketchCraft
1. Download **SketchCraft CLI** (and optionally **SketchCraft Desktop App**) from [sketchcraft.dev](https://sketchcraft.dev/).
2. Place the CLI executable inside your workspace at `cli/sketchcraft.exe` (Windows) or `cli/sketchcraft` (macOS/Linux).

### Step B — Register in Your AI Client
```json
{
  "mcpServers": {
    "sketchcraft": {
      "command": "/ABSOLUTE/PATH/TO/arch_agent/cli/sketchcraft",
      "args": ["mcp", "--workspace", "/ABSOLUTE/PATH/TO/arch_agent"]
    }
  }
}
```
*(On Windows, use double backslashes, e.g. `"C:\\path\\to\\arch_agent\\cli\\sketchcraft.exe"`.)*

- Use **SketchCraft CLI (`serve` / `run`)** via Python scripts for reproducible parametric room builds and batch FBX exports.
- Use **SketchCraft MCP** when co-editing interactively with the SketchCraft Desktop GUI open.

---

## 3. IKEA 3D Models (Two Options)

### Option A — Standalone Workspace CLI (Recommended for Agents)
No Blender addon required! ArchAgent ships [`scripts/ikea_fetch.py`](../scripts/ikea_fetch.py), which fetches live prices, dimensions, official reference photos, and official IKEA Rotera 3D `.glb` models directly into `assets/ikea/`:

```bash
python scripts/ikea_fetch.py https://www.ikea.com/fr/fr/p/tonstad-table-extensible-plaque-chene-40593882/ --country fr --lang fr
```

### Option B — Blender IKEA Browser Extension (Interactive GUI)
If you also want a visual IKEA search panel inside Blender's 3D Viewport:
1. In Blender, enable **Edit → Preferences → System → Allow Online Access**.
2. Go to **Edit → Preferences → Get Extensions** and search for **IKEA Browser** (`extensions.blender.org/add-ons/ikea-browser`).
3. Install & enable it — access it via **`N` Sidebar → IKEA tab**.
