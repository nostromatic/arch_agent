# Getting Started (No Technical Background Required)

This guide walks you through installing everything you need in about 5–10 minutes. You do **not** need to know how to code or how to use 3D modeling software — your AI assistant drives the tools for you.

---

## Quick Automatic Setup (Windows)

After downloading or cloning this folder, you can install **Blender**, **`uv`**, the **Blender MCP addon**, and generate your ready-to-paste **`mcp_config.json`** in one command:

```powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1
```

Then just install **SketchCraft** (step 2 below) and open the folder in your AI assistant!

---

## Step 1 — Download the 3 Free Tools

### 1. Blender (for Realistic 3D Lighting & Photos)
- **Download:** [blender.org/download](https://www.blender.org/download/) *(version 5.0 or newer — tested on 5.3; installed automatically by `setup.ps1` on Windows)*
- **Install:** Run the installer with the default settings.
- *What it does:* Turns your room layout and furniture into realistic daytime and evening interior photos.

### 2. SketchCraft (for Accurate Room Architecture)
- **Download:** [sketchcraft.dev](https://sketchcraft.dev/)
- **Install:** Install **SketchCraft CLI** (and optionally the SketchCraft Desktop app) on your system so `sketchcraft` is available globally in your `PATH` (for example in `%USERPROFILE%\.local\bin` on Windows or `/usr/local/bin` on Mac/Linux). Do **not** place binaries inside the project repository.
- *What it does:* Keeps your room dimensions, walls, doors, windows, and moldings mathematically accurate.

### 3. Your AI Assistant
Choose any one of these AI coding/agent apps:
- **Antigravity** — [antigravity.google](https://antigravity.google/)
- **Claude Code** — [docs.anthropic.com/en/docs/claude-code](https://docs.anthropic.com/en/docs/claude-code)
- **OpenCode** — [opencode.ai](https://opencode.ai/)

> **Which AI model should I pick?**  
> This setup was tested end-to-end with **Gemini Neon** and works best with strong visual/multimodal models (such as **Gemini Neon** or equivalents like **Opus 5.5**) because the assistant looks at your room photos and inspects its own renders.

*(Optional — for generating PDF shopping lists automatically: Microsoft Edge is already built into Windows; on Mac/Linux, having Google Chrome or Chromium installed is enough.)*

---

## Step 2 — Get This Project Folder

Download or clone the project onto your computer:

```bash
git clone git@github.com:nostromatic/arch_agent.git
```

*(If you prefer not to use commands, click **Code → Download ZIP** on GitHub and unzip it anywhere, such as your Documents folder.)*

When you open the folder, all the empty working folders (`input_assets/`, `projects/`, `blender/`, `renders/`, etc.) are already created and ready to use.

---

## Step 3 — Add Your Room Photos

1. Take **3 to 5 clear photos** of your room with your phone (try to capture each wall, the windows, the ceiling, the floor, and any moldings or radiators).
2. Drop those pictures directly into the **`input_assets/`** folder.
   - **Just a few photos are completely enough to begin** — you do not need an architectural plan or exact measurements first. You can always give exact dimensions later!

---

## Step 4 — Open the Folder in Your AI Assistant

1. Launch **Antigravity**, **Claude Code**, or **OpenCode**.
2. Open the **`arch_agent`** folder as your workspace.
3. The assistant automatically reads **`AGENTS.md`** in the background and immediately knows how to use SketchCraft, Blender, real IKEA 3D models, and the PDF shopping list generator.

*(Optional: If you also want to watch Blender or SketchCraft update live on screen while chatting, follow the quick 3-step setup in [`MCP_SETUP.md`](MCP_SETUP.md).)*

---

## Next Step

Head to **[Workflow & Example Prompts](WORKFLOW_AND_PROMPTS.md)** to copy-paste your first message and watch your room come to life!
