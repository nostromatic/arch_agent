# Frequently Asked Questions

### Do I need exact room measurements or a floor plan before starting?
**No.** Dropping 3–5 clear smartphone photos of your room into `input_assets/` is enough for the AI assistant to infer the architecture and build your first 3D model. You can feed in exact laser measurements later without losing your design work.

### Are my personal apartment photos and renders safe if I use Git?
**Yes.** All personal folders (`input_assets/`, `projects/`, `blender/`, `exports/`, `renders/`, and your `shopping_list_*.md/pdf` files) are automatically excluded by `.gitignore`. Only empty placeholder folders and the reusable toolkit files are ever shared.

### Do I need to run any Python scripts myself?
**No.** Just chat with **Antigravity**, **Claude Code**, or **OpenCode** in plain language. The assistant automatically uses the helper scripts inside `scripts/` behind the scenes to fetch IKEA prices & 3D models, download free 4K wood/plaster textures, render your views, and build your PDF shopping list.

### Which AI models work best?
ArchAgent was built and tested with **Gemini Neon**, and should work similarly with other strong multimodal/agentic models such as **Opus 5.5**. Visual understanding is important because the assistant looks at your room photos, IKEA product photos, and its own renders to catch mistakes.

### Do I need a powerful graphics card (GPU)?
An NVIDIA RTX card, Apple Silicon Mac (M1/M2/M3/M4), or modern AMD GPU makes renders very fast (around 25–45 seconds per high-quality image). If you don't have a dedicated GPU, ArchAgent automatically falls back to your computer's normal processor (CPU) — renders simply take a few minutes instead of seconds.

### What happens if an IKEA item (or another store's item) doesn't have an official 3D model?
First, the assistant automatically checks IKEA's official 3D catalog and downloads the exact 3D model whenever it exists. If no 3D model exists (for example, modular wardrobes, curtains, or patterned duvet covers), the assistant downloads the official product photo and exact dimensions and models/textures it faithfully from the photo.

### How do I design a second room or another apartment?
You have two easy options:
- **Another room in the same apartment:** Just ask the assistant to start `room2_existing_state` and `shopping_list_room2.md` in the same workspace.
- **A completely separate project:** Clone or copy this repository into a new folder, drop the new photos into `input_assets/`, and start chatting!
