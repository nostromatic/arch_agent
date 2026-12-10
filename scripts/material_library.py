"""
Procedural PBR Interior ArchViz Material Library for Blender 5.3 (Cycles).

Supports:
- Semantic SketchCraft material names (recommended convention):
    Int_Wall_Plaster, Int_Ceiling_White, Int_Floor_Oak, Int_Counter_Quartz,
    Int_Cabinet_Walnut, Int_Cabinet_Sage, Int_Cabinet_White, Int_Metal_BrushedSteel,
    Int_Metal_Black, Int_Glass_Arch, Int_Porcelain, Int_Wood_Oak, Int_Trim_White
- Legacy SketchCraft default/hex material names (for existing models like test_project.sketchcraft)
- Object-name overrides when a legacy SketchCraft model shares one hex color across floor/ceiling/walls.

All textures use Object/World-space procedural coordinates so untextured SketchCraft FBX meshes
(which export with 0 UV maps) render with real-world meter scale and zero UV seams.
"""

import bpy


def _clear_and_setup(mat):
    """Prepare a clean node tree and return (nodes, links, bsdf, output)."""
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (600, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (250, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return nt.nodes, nt.links, bsdf, out


def _add_tex_coord(nodes, links, scale=(1.0, 1.0, 1.0)):
    """Use World Position so FBX rotations or object scales never distort procedural grain/planks."""
    geom = nodes.new("ShaderNodeNewGeometry")
    geom.location = (-900, 0)
    mp = nodes.new("ShaderNodeMapping")
    mp.location = (-700, 0)
    mp.inputs["Scale"].default_value = scale
    links.new(geom.outputs["Position"], mp.inputs["Vector"])
    return mp.outputs["Vector"]


def build_architectural_glass(mat):
    """
    Cycles Architectural Glass:
    Crisp Fresnel reflection/refraction for camera rays, pure Transparent BSDF for shadow rays
    so exterior sunlight enters interiors cleanly with zero caustic fireflies.
    """
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (600, 0)

    lp = nt.nodes.new("ShaderNodeLightPath")
    lp.location = (-100, 260)

    # Combine Is Shadow Ray + Is Diffuse Ray so sunlight and diffuse GI pass through freely
    math_max = nt.nodes.new("ShaderNodeMath")
    math_max.operation = "MAXIMUM"
    math_max.location = (120, 240)
    nt.links.new(lp.outputs["Is Shadow Ray"], math_max.inputs[0])
    nt.links.new(lp.outputs["Is Diffuse Ray"], math_max.inputs[1])

    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.location = (120, 40)
    transp.inputs["Color"].default_value = (0.96, 0.99, 0.98, 1.0)

    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.location = (-100, -140)
    glossy.inputs["Color"].default_value = (0.95, 0.98, 1.0, 1.0)
    glossy.inputs["Roughness"].default_value = 0.02

    fresnel = nt.nodes.new("ShaderNodeFresnel")
    fresnel.location = (-100, -280)
    fresnel.inputs["IOR"].default_value = 1.52

    mix_glass = nt.nodes.new("ShaderNodeMixShader")
    mix_glass.location = (120, -140)
    nt.links.new(fresnel.outputs["Fac"], mix_glass.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix_glass.inputs[1])
    nt.links.new(glossy.outputs["BSDF"], mix_glass.inputs[2])

    mix_final = nt.nodes.new("ShaderNodeMixShader")
    mix_final.location = (380, 0)
    nt.links.new(math_max.outputs["Value"], mix_final.inputs["Fac"])
    nt.links.new(mix_glass.outputs["Shader"], mix_final.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix_final.inputs[2])
    nt.links.new(mix_final.outputs["Shader"], out.inputs["Surface"])


def build_wall_plaster(mat, base_rgb=(0.86, 0.84, 0.79), roughness=0.72, bump_strength=0.04):
    nodes, links, bsdf, _ = _clear_and_setup(mat)
    vec = _add_tex_coord(nodes, links, scale=(3.0, 3.0, 3.0))

    noise_fine = nodes.new("ShaderNodeTexNoise")
    noise_fine.location = (-450, 100)
    noise_fine.inputs["Scale"].default_value = 28.0
    noise_fine.inputs["Detail"].default_value = 8.0
    noise_fine.inputs["Roughness"].default_value = 0.65
    links.new(vec, noise_fine.inputs["Vector"])

    noise_broad = nodes.new("ShaderNodeTexNoise")
    noise_broad.location = (-450, -120)
    noise_broad.inputs["Scale"].default_value = 1.8
    noise_broad.inputs["Detail"].default_value = 4.0
    links.new(vec, noise_broad.inputs["Vector"])

    # Subtle plaster tonal warmth variation
    mix_col = nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.location = (-120, 140)
    mix_col.inputs["A"].default_value = (*[max(0.0, c * 0.94) for c in base_rgb], 1.0)
    mix_col.inputs["B"].default_value = (*[min(1.0, c * 1.02) for c in base_rgb], 1.0)
    links.new(noise_broad.outputs["Fac"], mix_col.inputs["Factor"])
    links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])

    # Roughness variation
    mr = nodes.new("ShaderNodeMapRange")
    mr.location = (-120, -60)
    mr.inputs["To Min"].default_value = max(0.35, roughness - 0.08)
    mr.inputs["To Max"].default_value = min(0.95, roughness + 0.08)
    links.new(noise_broad.outputs["Fac"], mr.inputs["Value"])
    links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nodes.new("ShaderNodeBump")
    bump.location = (0, -240)
    bump.inputs["Strength"].default_value = bump_strength
    bump.inputs["Distance"].default_value = 0.004
    links.new(noise_fine.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


def build_wood(mat, color_light=(0.34, 0.22, 0.13), color_dark=(0.17, 0.10, 0.05),
               roughness=0.34, grain_scale=6.0, plank_mode=False):
    nodes, links, bsdf, _ = _clear_and_setup(mat)
    # Stretch along Y for horizontal/lengthwise grain
    vec = _add_tex_coord(nodes, links, scale=(grain_scale, grain_scale * 0.18, grain_scale))

    wave = nodes.new("ShaderNodeTexWave")
    wave.location = (-460, 140)
    wave.wave_type = "RINGS"
    wave.rings_direction = "Y"
    wave.inputs["Scale"].default_value = 3.2
    wave.inputs["Distortion"].default_value = 6.5
    wave.inputs["Detail"].default_value = 6.0
    wave.inputs["Detail Scale"].default_value = 2.0
    links.new(vec, wave.inputs["Vector"])

    noise = nodes.new("ShaderNodeTexNoise")
    noise.location = (-460, -100)
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 8.0
    links.new(vec, noise.inputs["Vector"])

    mix_col = nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.location = (-120, 160)
    mix_col.inputs["A"].default_value = (*color_dark, 1.0)
    mix_col.inputs["B"].default_value = (*color_light, 1.0)
    links.new(wave.outputs["Fac"], mix_col.inputs["Factor"])

    if plank_mode:
        # Subtle engineered white-oak hardwood floor planks in true world XY (runs along Y)
        geom_p = nodes.new("ShaderNodeNewGeometry")
        geom_p.location = (-900, -340)

        brick = nodes.new("ShaderNodeTexBrick")
        brick.location = (-460, -340)
        brick.offset = 0.5
        brick.offset_frequency = 2
        brick.inputs["Scale"].default_value = 1.0
        brick.inputs["Mortar Size"].default_value = 0.0025
        brick.inputs["Mortar Smooth"].default_value = 0.25
        brick.inputs["Brick Width"].default_value = 1.45
        brick.inputs["Row Height"].default_value = 0.16
        # Keep tonal variance subtle and natural (never zebra-striped!)
        brick.inputs["Color1"].default_value = (0.91, 0.90, 0.88, 1.0)
        brick.inputs["Color2"].default_value = (1.0, 0.99, 0.97, 1.0)
        brick.inputs["Mortar"].default_value = (0.35, 0.26, 0.18, 1.0)
        brick.inputs["Bias"].default_value = 0.0

        # Swap X/Y so planks run lengthwise along Y
        sep = nodes.new("ShaderNodeSeparateXYZ")
        sep.location = (-700, -400)
        comb = nodes.new("ShaderNodeCombineXYZ")
        comb.location = (-580, -400)
        links.new(geom_p.outputs["Position"], sep.inputs["Vector"])
        links.new(sep.outputs["Y"], comb.inputs["X"])
        links.new(sep.outputs["X"], comb.inputs["Y"])
        links.new(sep.outputs["Z"], comb.inputs["Z"])
        links.new(comb.outputs["Vector"], brick.inputs["Vector"])

        mul = nodes.new("ShaderNodeMix")
        mul.data_type = "RGBA"
        mul.blend_type = "MULTIPLY"
        mul.location = (60, 160)
        mul.inputs["Factor"].default_value = 0.85
        links.new(mix_col.outputs["Result"], mul.inputs["A"])
        links.new(brick.outputs["Color"], mul.inputs["B"])
        links.new(mul.outputs["Result"], bsdf.inputs["Base Color"])

        # Combine plank groove + subtle wood grain bump
        math_bump = nodes.new("ShaderNodeMath")
        math_bump.operation = "SUBTRACT"
        math_bump.location = (-160, -280)
        links.new(wave.outputs["Fac"], math_bump.inputs[0])
        mul_seam = nodes.new("ShaderNodeMath")
        mul_seam.operation = "MULTIPLY"
        mul_seam.location = (-280, -340)
        mul_seam.inputs[1].default_value = 1.8
        links.new(brick.outputs["Fac"], mul_seam.inputs[0])
        links.new(mul_seam.outputs["Value"], math_bump.inputs[1])

        bump = nodes.new("ShaderNodeBump")
        bump.location = (40, -260)
        bump.inputs["Strength"].default_value = 0.06
        bump.inputs["Distance"].default_value = 0.004
        links.new(math_bump.outputs["Value"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])
        bump = nodes.new("ShaderNodeBump")
        bump.location = (40, -240)
        bump.inputs["Strength"].default_value = 0.05
        bump.inputs["Distance"].default_value = 0.003
        links.new(wave.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    mr = nodes.new("ShaderNodeMapRange")
    mr.location = (-100, -40)
    mr.inputs["To Min"].default_value = max(0.15, roughness - 0.07)
    mr.inputs["To Max"].default_value = min(0.75, roughness + 0.09)
    links.new(noise.outputs["Fac"], mr.inputs["Value"])
    links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.15
        bsdf.inputs["Coat Roughness"].default_value = 0.25


def build_quartz_stone(mat, base_rgb=(0.91, 0.89, 0.85), vein_rgb=(0.68, 0.65, 0.60), roughness=0.14):
    nodes, links, bsdf, _ = _clear_and_setup(mat)
    vec = _add_tex_coord(nodes, links, scale=(1.2, 1.2, 1.2))

    wave = nodes.new("ShaderNodeTexWave")
    wave.location = (-460, 120)
    wave.wave_type = "BANDS"
    wave.bands_direction = "DIAGONAL"
    wave.inputs["Scale"].default_value = 1.6
    wave.inputs["Distortion"].default_value = 11.0
    wave.inputs["Detail"].default_value = 7.0
    links.new(vec, wave.inputs["Vector"])

    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.location = (-220, 140)
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*vein_rgb, 1.0)
    ramp.color_ramp.elements[1].position = 0.22
    ramp.color_ramp.elements[1].color = (*base_rgb, 1.0)
    links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.25
        bsdf.inputs["Coat Roughness"].default_value = 0.08

    bump = nodes.new("ShaderNodeBump")
    bump.location = (0, -180)
    bump.inputs["Strength"].default_value = 0.015
    bump.inputs["Distance"].default_value = 0.002
    links.new(wave.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


def build_brushed_metal(mat, base_rgb=(0.74, 0.75, 0.76), metallic=0.96, roughness=0.26):
    nodes, links, bsdf, _ = _clear_and_setup(mat)
    vec = _add_tex_coord(nodes, links, scale=(4.0, 4.0, 90.0))

    noise = nodes.new("ShaderNodeTexNoise")
    noise.location = (-440, 0)
    noise.inputs["Scale"].default_value = 16.0
    noise.inputs["Detail"].default_value = 6.0
    links.new(vec, noise.inputs["Vector"])

    bsdf.inputs["Base Color"].default_value = (*base_rgb, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic

    mr = nodes.new("ShaderNodeMapRange")
    mr.location = (-160, 0)
    mr.inputs["To Min"].default_value = max(0.08, roughness - 0.06)
    mr.inputs["To Max"].default_value = min(0.55, roughness + 0.08)
    links.new(noise.outputs["Fac"], mr.inputs["Value"])
    links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bump = nodes.new("ShaderNodeBump")
    bump.location = (0, -200)
    bump.inputs["Strength"].default_value = 0.025
    bump.inputs["Distance"].default_value = 0.001
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


def build_painted_cabinet(mat, base_rgb=(0.25, 0.30, 0.26), roughness=0.35):
    nodes, links, bsdf, _ = _clear_and_setup(mat)
    vec = _add_tex_coord(nodes, links, scale=(6.0, 6.0, 6.0))
    noise = nodes.new("ShaderNodeTexNoise")
    noise.location = (-400, 0)
    noise.inputs["Scale"].default_value = 35.0
    links.new(vec, noise.inputs["Vector"])

    bsdf.inputs["Base Color"].default_value = (*base_rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.12
        bsdf.inputs["Coat Roughness"].default_value = 0.2

    bump = nodes.new("ShaderNodeBump")
    bump.location = (0, -180)
    bump.inputs["Strength"].default_value = 0.01
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


def build_porcelain(mat, base_rgb=(0.95, 0.95, 0.94), roughness=0.10):
    _, _, bsdf, _ = _clear_and_setup(mat)
    bsdf.inputs["Base Color"].default_value = (*base_rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.4
        bsdf.inputs["Coat Roughness"].default_value = 0.05


def get_or_create_material(name, builder_fn, **kwargs):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name=name)
    builder_fn(mat, **kwargs)
    return mat


def build_tile_backsplash(mat, base_rgb=(0.91, 0.89, 0.85), grout_rgb=(0.68, 0.66, 0.62)):
    """Warm glazed ceramic Zellige / handmade subway tile backsplash in world YZ."""
    nodes, links, bsdf, _ = _clear_and_setup(mat)
    geom = nodes.new("ShaderNodeNewGeometry")
    geom.location = (-900, 0)
    sep = nodes.new("ShaderNodeSeparateXYZ")
    sep.location = (-720, 0)
    comb = nodes.new("ShaderNodeCombineXYZ")
    comb.location = (-560, 0)
    links.new(geom.outputs["Position"], sep.inputs["Vector"])
    links.new(sep.outputs["Y"], comb.inputs["X"])
    links.new(sep.outputs["Z"], comb.inputs["Y"])
    links.new(sep.outputs["X"], comb.inputs["Z"])

    brick = nodes.new("ShaderNodeTexBrick")
    brick.location = (-360, 120)
    brick.offset = 0.5
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Brick Width"].default_value = 0.15
    brick.inputs["Row Height"].default_value = 0.075
    brick.inputs["Mortar Size"].default_value = 0.0025
    brick.inputs["Mortar Smooth"].default_value = 0.15
    brick.inputs["Color1"].default_value = (*[c * 0.95 for c in base_rgb], 1.0)
    brick.inputs["Color2"].default_value = (*base_rgb, 1.0)
    brick.inputs["Mortar"].default_value = (*grout_rgb, 1.0)
    links.new(comb.outputs["Vector"], brick.inputs["Vector"])
    links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])

    # Subtle handcrafted glaze ripple
    noise = nodes.new("ShaderNodeTexNoise")
    noise.location = (-360, -180)
    noise.inputs["Scale"].default_value = 14.0
    noise.inputs["Detail"].default_value = 3.0
    links.new(geom.outputs["Position"], noise.inputs["Vector"])

    # Glossy tile glaze, matte grout
    mr = nodes.new("ShaderNodeMapRange")
    mr.location = (-80, 0)
    mr.inputs["To Min"].default_value = 0.14
    mr.inputs["To Max"].default_value = 0.78
    links.new(brick.outputs["Fac"], mr.inputs["Value"])
    links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.35
        bsdf.inputs["Coat Roughness"].default_value = 0.08

    # Combine recessed grout + tiny glaze ripple
    math_sub = nodes.new("ShaderNodeMath")
    math_sub.operation = "SUBTRACT"
    math_sub.location = (-100, -200)
    mul_n = nodes.new("ShaderNodeMath")
    mul_n.operation = "MULTIPLY"
    mul_n.location = (-220, -200)
    mul_n.inputs[1].default_value = 0.15
    links.new(noise.outputs["Fac"], mul_n.inputs[0])
    links.new(mul_n.outputs["Value"], math_sub.inputs[0])
    links.new(brick.outputs["Fac"], math_sub.inputs[1])

    bump = nodes.new("ShaderNodeBump")
    bump.location = (80, -200)
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.004
    links.new(math_sub.outputs["Value"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


def upgrade_material_in_place(mat):
    """Map a SketchCraft material name (semantic or legacy) to a calibrated Cycles PBR shader."""
    key = mat.name.strip().lower()

    # Semantic contract & named materials
    if "oven_glass" in key:
        _, _, bsdf, _ = _clear_and_setup(mat)
        bsdf.inputs["Base Color"].default_value = (0.018, 0.020, 0.026, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.12
        bsdf.inputs["Roughness"].default_value = 0.02
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = 1.0
            bsdf.inputs["Coat Roughness"].default_value = 0.01
    elif "cooktop_glass" in key:
        _, _, bsdf, _ = _clear_and_setup(mat)
        bsdf.inputs["Base Color"].default_value = (0.012, 0.012, 0.015, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.035
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = 0.9
            bsdf.inputs["Coat Roughness"].default_value = 0.02
    elif "glass" in key:
        build_architectural_glass(mat)
    elif "toekick" in key:
        build_wall_plaster(mat, base_rgb=(0.055, 0.055, 0.060), roughness=0.72, bump_strength=0.01)
    elif "cabinet_front" in key:
        build_painted_cabinet(mat, base_rgb=(0.82, 0.79, 0.74), roughness=0.33)
    elif "backsplash" in key or "tile" in key:
        build_tile_backsplash(mat)
    elif "walnut" in key or key == "#5c3826":
        build_wood(mat, color_light=(0.28, 0.17, 0.10), color_dark=(0.13, 0.07, 0.04), roughness=0.32)
    elif "oak" in key or key == "#9e734d":
        build_wood(mat, color_light=(0.56, 0.40, 0.25), color_dark=(0.38, 0.26, 0.15), roughness=0.38)
    elif "quartz" in key or "marble" in key or "stone" in key:
        build_quartz_stone(mat)
    elif "sink_steel" in key:
        build_brushed_metal(mat, base_rgb=(0.64, 0.65, 0.67), metallic=0.96, roughness=0.28)
    elif "steel" in key or "chrome" in key or "metal_brushed" in key:
        build_brushed_metal(mat, base_rgb=(0.74, 0.75, 0.77), metallic=0.96, roughness=0.24)
    elif "metal_black" in key or "bronze" in key or key == "#454a54":
        build_brushed_metal(mat, base_rgb=(0.05, 0.052, 0.058), metallic=0.82, roughness=0.34)
    elif "porcelain" in key:
        build_porcelain(mat)
    elif "appliance" in key:
        build_porcelain(mat, base_rgb=(0.93, 0.93, 0.92), roughness=0.18)
    elif "cabinet_sage" in key:
        build_painted_cabinet(mat, base_rgb=(0.30, 0.36, 0.31), roughness=0.34)
    elif "cabinet" in key:
        build_painted_cabinet(mat, base_rgb=(0.86, 0.84, 0.80), roughness=0.32)
    elif "ceiling" in key:
        build_wall_plaster(mat, base_rgb=(0.94, 0.93, 0.91), roughness=0.86, bump_strength=0.02)
    elif "wall" in key or key in ("#f7f7f2", "#f5f2eb", "#dbd6c7", "#e0e0db"):
        # Warm architectural lime/eggshell interior plaster
        build_wall_plaster(mat, base_rgb=(0.87, 0.85, 0.81), roughness=0.74, bump_strength=0.035)
    elif "concrete" in key or key in ("#bdbab3", "#a8a69e"):
        build_wall_plaster(mat, base_rgb=(0.64, 0.63, 0.60), roughness=0.78, bump_strength=0.08)
    elif "brass" in key or key == "#c7ad6b":
        build_brushed_metal(mat, base_rgb=(0.78, 0.62, 0.32), metallic=0.95, roughness=0.25)
    else:
        # Preserve existing base color if present, just give realistic matte roughness
        bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if mat.node_tree else None
        if bsdf:
            bsdf.inputs["Roughness"].default_value = 0.65


def apply_object_material_overrides(arch_collection):
    """
    For legacy SketchCraft models (like test_project.sketchcraft) where Foundation, Second floor,
    and Window frames share generic hex colors, assign dedicated interior PBR materials by object role.
    Models that already use semantic material names (`Int_*`) are left untouched.
    """
    floor_oak = get_or_create_material(
        "ArchViz_Floor_WhiteOak",
        build_wood,
        color_light=(0.55, 0.41, 0.27),
        color_dark=(0.39, 0.27, 0.17),
        roughness=0.36,
        grain_scale=4.5,
        plank_mode=True,
    )
    ceiling_white = get_or_create_material(
        "ArchViz_Ceiling_MatteWhite",
        build_wall_plaster,
        base_rgb=(0.94, 0.93, 0.91),
        roughness=0.88,
        bump_strength=0.015,
    )
    trim_dark = get_or_create_material(
        "ArchViz_WindowFrame_BlackAnodized",
        build_brushed_metal,
        base_rgb=(0.06, 0.065, 0.07),
        metallic=0.75,
        roughness=0.32,
    )
    cabinet_body = get_or_create_material(
        "ArchViz_Cabinet_WarmTaupe",
        build_painted_cabinet,
        base_rgb=(0.79, 0.76, 0.71),
        roughness=0.36,
    )

    # Prefer already-loaded Poly Haven 2K/4K PBR materials if present in the .blend!
    ph_floor = bpy.data.materials.get("laminate_floor_03")
    ph_wall = bpy.data.materials.get("beige_wall_001")
    ph_walnut = bpy.data.materials.get("natural_walnut_veneer")

    for obj in arch_collection.objects:
        if obj.type != "MESH" or not obj.data.materials:
            continue
        first_mat = obj.data.materials[0].name if obj.data.materials[0] else ""
        oname = obj.name.lower()

        # Rebind Int_Cabinet_Walnut (including .001 FBX suffixes) to real Poly Haven walnut veneer when available
        if "cabinet_walnut" in first_mat.lower() and ph_walnut:
            obj.data.materials[0] = ph_walnut
            continue

        # Skip other semantic Int_* materials (already upgraded by upgrade_material_in_place)
        if first_mat.startswith("Int_"):
            continue

        if oname == "foundation":
            obj.data.materials[0] = ph_floor if ph_floor else floor_oak
        elif oname == "second floor":
            obj.data.materials[0] = ceiling_white
        elif oname == "stairs" and ph_walnut:
            obj.data.materials[0] = ph_walnut
        elif "wall" in oname and ph_wall:
            obj.data.materials[0] = ph_wall
        elif oname.startswith("window"):
            # Keep Glass slot, upgrade frame slot to sleek architectural dark aluminum
            for i, m in enumerate(obj.data.materials):
                if m and "glass" not in m.name.lower():
                    obj.data.materials[i] = trim_dark
        elif "kitchen counter" in oname:
            # Keep Quartz on top face, warm painted cabinetry on sides!
            quartz_mat = bpy.data.materials.get("Quartz")
            if quartz_mat:
                obj.data.materials.clear()
                obj.data.materials.append(cabinet_body)  # slot 0 = sides
                obj.data.materials.append(quartz_mat)    # slot 1 = countertop top
                for poly in obj.data.polygons:
                    world_n = (obj.matrix_world.to_3x3() @ poly.normal).normalized()
                    poly.material_index = 1 if world_n.z > 0.8 else 0
        elif "kitchen island" in oname:
            # Walnut base + Quartz top slab!
            walnut_mat = bpy.data.materials.get("Walnut")
            quartz_mat = bpy.data.materials.get("Quartz")
            if walnut_mat and quartz_mat:
                obj.data.materials.clear()
                obj.data.materials.append(walnut_mat)  # slot 0 = walnut base
                obj.data.materials.append(quartz_mat)  # slot 1 = honed quartz top
                for poly in obj.data.polygons:
                    world_n = (obj.matrix_world.to_3x3() @ poly.normal).normalized()
                    poly.material_index = 1 if world_n.z > 0.8 else 0
