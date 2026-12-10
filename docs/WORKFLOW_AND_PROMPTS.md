# Real-World Workflow & Example Prompts

This is the exact step-by-step workflow used to renovate and furnish a real apartment room from scratch — starting with nothing more than a few smartphone pictures in `input_assets/`.

You never need to type technical commands. Just chat with **Antigravity**, **Claude Code**, or **OpenCode** the way you would talk to an interior designer.

---

## Phase 1 — Capture the Existing Room (Your Safe Reference)

### Step 1: Put Photos in `input_assets/`
Drop 3–5 photos of your room into `input_assets/`. That alone is enough for the assistant to recognize wall colors, windows, doors, radiators, moldings, ceiling medallions, flooring, and even adjoining hallways.

### Step 2: Ask the Assistant to Model What Exists Today
> **Example prompt:**  
> *"Look at the photos in `input_assets/` and build the existing room in 3D. Match the walls, paint colors, floor, moldings, windows, radiators, doors, and ceiling light, then render comparison views from the same angles as my photos."*

### Step 3: Correct Any Proportions or Details
Review the images the assistant shows you and point out anything that looks off:

> **Example prompt:**  
> *"The room is actually 5m × 4m, the windowsill is 70cm high, and you can see the archway in the hallway on photo 4. Please adjust that."*

### Step 4: Freeze the "Existing State" and Branch a Working Proposal
Always keep the original room untouched so you can update exact measurements later without losing your reference:

> **Example prompt:**  
> *"Let's keep this project frozen as our `existing_state` reference, because I will finalize exact measurements later. Create a copy called `proposal_1` so we can work on the interior design."*

---

## Phase 2 — Test Structural Changes & Cameras

On `proposal_1`, test removing or closing doors/walls and set up clean wide views:

> **Example prompt:**  
> *"On `proposal_1`, close off the glazed double door and the side door near the windows with solid walls, keeping only the door to the arched hallway. Set up 3 wide architectural cameras that show the full volumes of the room — I want 3 daytime renders on every update."*

---

## Phase 3 — Furnish with Real Product Links & Build Your Shopping List

You can paste real IKEA product links directly into the chat! The assistant automatically looks up the exact live price, dimensions, official photo, and downloads the real 3D model whenever available.

### Start the Room & Shopping List
> **Example prompt:**  
> *"Start a Markdown shopping list for Bedroom 1 keeping the link, product name, price, SKU reference, and a tax-included total.*  
> *- Bed + nightstands: `<paste IKEA URL>` — place the headboard against the new closed wall.*  
> *- Bedside lamps on both nightstands: `<paste IKEA URL>`."*

### Swap Lighting & Add a Cozy Nighttime View
> **Example prompt:**  
> *"For the ceiling light, replace the chandelier with `<paste IKEA URL>`, keeping the gilded ceiling medallion.*  
> *Also save these two lamps in a separate 'Ideas for other rooms' section of the shopping list (not counted in Bedroom 1's total): `<URL 1>`, `<URL 2>`.*  
> *From now on, in addition to the 3 daytime views, also render 1 cozy nighttime view of the bed lit warmly by the lamps."*

---

## Phase 4 — Iterate Naturally on Layout, Styling & Details

Keep refining as ideas come to you — just describe what you see in the renders:

### Move Furniture & Add Curtains / Wardrobe
> **Example prompt:**  
> *"Rotate the bed 90° so the headboard is on the same wall as the entry door, and move the nightstands with it. Add these sheer curtains `<paste IKEA URL>` on the original green rods (one window open, one closed) going all the way to the floor. Note that this curtain has a slightly darker band at the top — check the product photo carefully. Put this wardrobe `<paste IKEA URL>` centered in the alcove."*

### Add a Desk Zone, Mirrors & Gallery Wall
> **Example prompt:**  
> *"Along the north wall, starting from the window in this exact order, place:*  
> *1. This floor lamp in the corner: `<paste IKEA URL>`*  
> *2. This gold arch mirror leaning on the floor against the wall: `<paste IKEA URL>`*  
> *3. This oak desk: `<paste IKEA URL>` with this swivel chair: `<paste IKEA URL>`*  
> *Put natural lived-in items on the desk (laptop, notebook, mug, small plant) and hang a destructured gallery wall of small photo frames above it."*

### Fine-Tune Realism, Textiles & Framing
> **Example prompt:**  
> *"Close the bedroom door. Hang this rattan mirror horizontally above the headboard: `<paste IKEA URL>`, and dress the bed with this duvet cover set: `<paste IKEA URL>`.*  
> *Make the bed drapes and reading pillows look more natural with zero collisions, refine the textures and natural sunlight so nothing is overexposed, and adjust camera 3 so the wardrobe stays outside the right edge of the frame."*

---

## Phase 5 — Renovation Recap & Shareable PDF Shopping List

Once you're happy with the design, ask for a clean document you can print or send to contractors/family:

> **Example prompt:**  
> *"In the shopping list, add a recap table of the renovation works compared to the Existing State (closing the two doors, kept moldings/radiators, paint touch-ups), and convert the shopping list into a clean PDF."*

The assistant generates a print-ready A4 PDF with your latest room views at the top, the renovation summary, clickable product links, and the total budget.

---

## Phase 6 — Optional Magazine-Grade Photo Polish & Video Tour

Blender produces physically accurate, true-to-scale images. If you want an extra layer of lived-in editorial micro-detail (or a short animated room walkthrough):

1. Open your favorite daytime/nighttime renders from `renders/` in a multimodal image/video generator (such as Gemini).
2. Paste the geometry-preserving finishing prompt found at the bottom of [`AGENTS.md`](../AGENTS.md) so the room proportions, furniture, and lighting stay 100% faithful.

---

## Quick Tips for Great Results
- **Work one small batch of changes at a time** (3–5 tweaks per message) so you can judge each update visually.
- **Give visual feedback directly** — e.g., *"the pillows look too stiff"*, *"shift the desk a few cm to the left"*, *"the sunlight is slightly overexposed"*, *"check the wood tone on the wardrobe against the original IKEA photo"*.
- **Keep your Existing State frozen** — that way you can branch `proposal_1`, `proposal_2`, etc. to compare completely different layouts side by side!
