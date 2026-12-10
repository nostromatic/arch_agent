# Contributing to ArchAgent

Thank you for your interest in contributing to **ArchAgent**!

## Guiding Principles
1. **Keep CAD and Look-Dev Strictly Separated:** Architectural geometry belongs in SketchCraft; materials, staging, lighting, and cameras belong in Blender.
2. **Zero Hardcoded User Paths or Private Data:** Never commit absolute local paths (e.g., `C:\Users\...` or `/Users/...`), personal site photos, addresses, `.blend`, `.sketchcraft`, `.glb`, `.fbx`, or heavy textures.
3. **Zero Third-Party Python Dependencies Where Practical:** Standalone utilities (`scripts/ikea_fetch.py`, `scripts/fetch_polyhaven_4k.py`, `scripts/export_shopping_list_pdf.py`) should run cleanly using Python's standard library (or Blender's bundled Python).
4. **English Documentation & Code Comments:** Keep all docs, docstrings, CLI flags, and commit messages in clear English.

## Before Opening a Pull Request
- Verify any Python script parses cleanly:
  ```bash
  python -m py_compile scripts/*.py examples/starter_room/*.py
  ```
- If you modify CAD generation examples, confirm SketchCraft validation passes with `all_closed: true` and `floating: 0`.
- If you modify Blender shaders or sync scripts, test a headless sync + render on `examples/starter_room/build_starter_room.py` with Blender 5.x.
- Update `CHANGELOG.md` under `[Unreleased]` for user-facing changes.
- Check `git status` to ensure no private project files, renders, caches, or `optix7cache.db` are staged.
