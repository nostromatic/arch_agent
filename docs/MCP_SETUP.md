# Connecting Blender & SketchCraft Live (Optional MCP Setup)

You do **not** need this setup to get started — your AI assistant can already run Blender and SketchCraft automatically in the background.

Follow this quick guide only if you want your AI assistant to connect **live** to an open Blender or SketchCraft window on your screen.

---

## 1. Connect Blender Live (`blender-mcp`)

1. Download **`addon.py`** from [github.com/ahujasid/blender-mcp](https://github.com/ahujasid/blender-mcp).
2. Open **Blender**.
3. In the top menu, click **Edit → Preferences → Add-ons → Install from Disk...** and select `addon.py`.
4. Check the box next to **Blender MCP** to enable it.
5. Press the **`N`** key in the 3D window → click the **BlenderMCP** tab on the right → check **Use assets from Poly Haven** → click **Connect to MCP server**.

*(Note: `blender-mcp` uses a tiny helper called `uv`. If you don't have it yet, install it from [docs.astral.sh/uv](https://docs.astral.sh/uv/getting-started/installation/).)*

---

## 2. Connect SketchCraft Live (Optional)

If you also use the **SketchCraft Desktop App** to view or edit walls visually, your AI assistant can sync changes with it live every ~1 second using the `sketchcraft` binary you placed in `cli/`.

---

## 3. Paste the Config into Your AI Assistant

Open your MCP settings in **Antigravity**, **Claude Code**, or **OpenCode**, paste the contents of [`templates/mcp_config.example.json`](../templates/mcp_config.example.json), and replace `/ABSOLUTE/PATH/TO/arch_agent` with the actual path to your `arch_agent` folder:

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
