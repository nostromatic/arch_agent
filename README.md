# ArchAgent

**AI-assisted interior architecture: from raw smartphone photos and real-world materials to 2D/3D models, photorealistic renders, and shopping list reports.**

[![License](https://img.shields.io/badge/License-Apache_2.0-39422A.svg)](LICENSE)
[![Blender 5.x](https://img.shields.io/badge/Blender-5.x-E87D0D.svg)](https://www.blender.org/download/)
[![SketchCraft](https://img.shields.io/badge/SketchCraft-CAD-2F5B3E.svg)](https://sketchcraft.dev/)

Drop a few pictures of your room into `input_assets/`, open this folder in **Antigravity**, **Claude Code**, or **OpenCode**, and describe what you want in plain language. Your AI assistant builds the 3D room, tests wall changes, places real IKEA furniture (with live prices and real 3D models), renders daytime and evening views, and produces a shareable **PDF shopping list & renovation recap**.

> **Tested With:** **Gemini Neon** — expected to work similarly with comparable frontier models such as **Opus 5.5**.

---

## Documentation (Plain-English Guides)

Everything you need is in [`docs/`](docs/):

| Guide | What you'll learn |
|---|---|
| **[Getting Started](docs/GETTING_STARTED.md)** | What to install (Blender, SketchCraft, AI assistant), where to download it, and how to prepare your folder in 5 minutes |
| **[Workflow & Example Prompts](docs/WORKFLOW_AND_PROMPTS.md)** | Step-by-step conversation workflow — from smartphone photos in `input_assets/` to IKEA 3D staging, PDF shopping list, and bonus **Gemini Nano Banana 3** photoreal photo & silent virtual-visit video prompts |
| **[Live Connection Setup (MCP)](docs/MCP_SETUP.md)** | Optional setup so your AI assistant can work live inside Blender and SketchCraft |
| **[FAQ & Privacy](docs/FAQ.md)** | Common questions, computer requirements, privacy of your room photos, and how to start a new room |

---

## 3-Step Overview

1. **Install** [Blender 5.x](https://www.blender.org/download/), [SketchCraft](https://sketchcraft.dev/), and an AI assistant (**Antigravity**, **Claude Code**, or **OpenCode**) — on Windows, just run `.\setup.ps1` to install Blender, `uv`, the Blender MCP addon, and generate your MCP config automatically.
2. **Drop 3–5 photos** of your room into the `input_assets/` folder — **no floor plan or technical drawing needed to start**.
3. **Open this folder** in your AI assistant and start chatting using the example prompts in **[docs/WORKFLOW_AND_PROMPTS.md](docs/WORKFLOW_AND_PROMPTS.md)**.

---

## Ready-to-Use Workspace Folders

When you download or clone this project, all folders are already in place:

- `input_assets/` — Put your room photos (and optional floor plan) here *(kept private on your computer)*.
- `projects/` & `blender/` — Where your 3D room files are automatically saved.
- `renders/` — Where your daytime & evening images appear.
- `docs/` — Plain-English guides and prompt examples.
- `setup.ps1` — Tiny Windows setup script (installs software & prepares MCP config).
- `AGENTS.md` — Behind-the-scenes instructions automatically read by your AI assistant.

---

## License & Changelog

- Licensed under the **[Apache License 2.0](LICENSE)**.
- See [`CHANGELOG.md`](CHANGELOG.md) and [`CONTRIBUTING.md`](CONTRIBUTING.md).
