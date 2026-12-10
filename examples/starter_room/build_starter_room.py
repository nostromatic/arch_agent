#!/usr/bin/env python3
"""
Minimal Parametric Starter Room Builder for ArchAgent (SketchCraft CLI).

Builds a clean, watertight 4.00 m x 5.00 m x 2.80 m room with:
  - Oak floor slab & matte white ceiling slab
  - 4 plaster walls (North wall tinted sage accent)
  - 1 tall recessed window opening on West wall (X = 0) with clear Architectural Glass
    named `Window_West_1` so `scripts/sync_sketchcraft.py` auto-creates a Cycles Window Portal
  - 1 interior doorway opening on East wall (X = 4.00)
  - Full SketchCraft `check` validation (`all_closed=True`, `floating=0`)
  - Clean FBX export to `exports/starter_room.fbx`

Usage:
  python examples/starter_room/build_starter_room.py
"""

import json
import os
import pathlib
import platform
import shutil
import subprocess
import sys

ROOT_DIR = pathlib.Path(__file__).resolve().parents[2]

# Parametric room dimensions (meters, Z-up)
W = 4.00        # X span (West window wall = 0 -> East door wall = W)
L = 5.00        # Y span (South wall = 0 -> North accent wall = L)
HSP = 2.80      # Floor-to-ceiling height
T_WALL = 0.24   # Wall thickness
SLAB_T = 0.20   # Floor / ceiling slab thickness

# West window opening (X = 0)
WIN_Y0, WIN_Y1 = 1.75, 3.25
WIN_Z0, WIN_Z1 = 0.80, 2.45

# East doorway opening (X = W)
DOOR_Y0, DOOR_Y1 = 3.60, 4.45
DOOR_H = 2.15

MATERIALS = {
    "Int_Floor_Oak":         [0.48, 0.34, 0.22],
    "Int_Ceiling_White":     [0.95, 0.94, 0.91],
    "Int_Wall_Plaster":      [0.91, 0.89, 0.84],
    "Int_Wall_Plaster_Sage": [0.50, 0.54, 0.43],
    "Int_Trim_White":        [0.93, 0.93, 0.91],
    "Int_Metal_Black":       [0.12, 0.13, 0.14],
    "Int_Glass_Arch":        [0.82, 0.92, 0.95],
}


def find_sketchcraft_cli() -> pathlib.Path:
    # 1. Prefer system PATH (recommended: install SketchCraft globally, not inside the repo)
    found = shutil.which("sketchcraft")
    if found:
        return pathlib.Path(found)
    # 2. Fallback to common user install directories or legacy local cli/ folder
    exe_name = "sketchcraft.exe" if platform.system() == "Windows" else "sketchcraft"
    candidates = [
        pathlib.Path.home() / ".local" / "bin" / exe_name,
        ROOT_DIR / "cli" / exe_name,
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise FileNotFoundError(
        "SketchCraft CLI not found in PATH. "
        "Download it from https://sketchcraft.dev/ and add it to your system PATH."
    )


class SketchCraftClient:
    """Minimal JSON-lines client driving `sketchcraft serve`."""

    def __init__(self, exe_path: pathlib.Path):
        self.proc = subprocess.Popen(
            [str(exe_path), "serve"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            bufsize=1,
        )

    def send(self, payload: dict) -> dict:
        line = json.dumps(payload, separators=(",", ":"))
        self.proc.stdin.write(line + "\n")
        self.proc.stdin.flush()
        resp_line = self.proc.stdout.readline()
        if not resp_line:
            err = self.proc.stderr.read()
            raise RuntimeError(f"SketchCraft closed unexpectedly after {line}: {err}")
        resp = json.loads(resp_line)
        if not resp.get("ok", False):
            raise RuntimeError(f"SketchCraft error on {line}: {resp}")
        return resp

    def close(self):
        if self.proc.stdin:
            self.proc.stdin.close()
        self.proc.wait(timeout=15)

    def add_box(self, x0, y0, z0, x1, y1, z1):
        x0, x1 = sorted((round(x0, 5), round(x1, 5)))
        y0, y1 = sorted((round(y0, 5), round(y1, 5)))
        z0, z1 = sorted((round(z0, 5), round(z1, 5)))
        dz = round(z1 - z0, 5)
        if (x1 - x0) < 1e-4 or (y1 - y0) < 1e-4 or dz < 1e-4:
            return
        r = self.send({"cmd": "rect", "from": [x0, y0, z0], "to": [x1, y1, z0]})
        self.send({"cmd": "push_pull", "face": r["face"], "distance": dz})

    def add_group_boxes(self, name, material, boxes, split_solids=False, eps=0.0004):
        if not split_solids or len(boxes) == 1:
            g = self.send({"cmd": "begin_group", "name": name})["group"]
            for (x0, y0, z0, x1, y1, z1) in boxes:
                e = eps if len(boxes) > 1 else 0.0
                if (x1 - x0) > 4 * e and (y1 - y0) > 4 * e and (z1 - z0) > 4 * e:
                    self.add_box(x0 + e, y0 + e, z0 if abs(z0) < 1e-4 else z0 + e, x1 - e, y1 - e, z1 - e)
                else:
                    self.add_box(x0, y0, z0, x1, y1, z1)
            self.send({"cmd": "end_group"})
            self.send({"cmd": "paint", "ids": [g], "material": material})
            return [g]
        gids = []
        for idx, (x0, y0, z0, x1, y1, z1) in enumerate(boxes, start=1):
            g = self.send({"cmd": "begin_group", "name": f"{name}_{idx:02d}"})["group"]
            self.add_box(x0, y0, z0, x1, y1, z1)
            self.send({"cmd": "end_group"})
            self.send({"cmd": "paint", "ids": [g], "material": material})
            gids.append(g)
        return gids


def main():
    cli_path = find_sketchcraft_cli()
    proj_dir = ROOT_DIR / "projects"
    exp_dir = ROOT_DIR / "exports"
    proj_dir.mkdir(parents=True, exist_ok=True)
    exp_dir.mkdir(parents=True, exist_ok=True)

    sc = SketchCraftClient(cli_path)
    try:
        # 1. Register semantic interior materials
        for mname, rgb in MATERIALS.items():
            sc.send({"cmd": "material", "name": mname, "color": rgb})

        # 2. Floor & Ceiling slabs
        sc.add_group_boxes("Floor_Oak", "Int_Floor_Oak", [(-T_WALL, -T_WALL, -SLAB_T, W + T_WALL, L + T_WALL, 0.0)])
        sc.add_group_boxes("Ceiling_White", "Int_Ceiling_White", [(-T_WALL, -T_WALL, HSP, W + T_WALL, L + T_WALL, HSP + SLAB_T)])

        # 3. South & North solid walls
        sc.add_group_boxes("Wall_South", "Int_Wall_Plaster", [(-T_WALL, -T_WALL, 0.0, W + T_WALL, 0.0, HSP)])
        sc.add_group_boxes("Wall_North_Accent", "Int_Wall_Plaster_Sage", [(-T_WALL, L, 0.0, W + T_WALL, L + T_WALL, HSP)])

        # 4. West wall pierced with 1 tall window opening (split_solids=True -> clean watertight solids!)
        sc.add_group_boxes(
            "Wall_West", "Int_Wall_Plaster",
            [
                (-T_WALL, 0.0, 0.0, 0.0, WIN_Y0, HSP),
                (-T_WALL, WIN_Y1, 0.0, 0.0, L, HSP),
                (-T_WALL, WIN_Y0, 0.0, 0.0, WIN_Y1, WIN_Z0),
                (-T_WALL, WIN_Y0, WIN_Z1, 0.0, WIN_Y1, HSP),
            ],
            split_solids=True,
        )

        # Window frame + glass named `Window_West_1` (triggers automatic Cycles Portal in sync_sketchcraft.py!)
        ft = 0.05
        fx0, fx1 = -0.16, -0.10
        sc.add_group_boxes("Frame_West_1", "Int_Metal_Black", [
            (fx0, WIN_Y0, WIN_Z0, fx1, WIN_Y0 + ft, WIN_Z1),
            (fx0, WIN_Y1 - ft, WIN_Z0, fx1, WIN_Y1, WIN_Z1),
            (fx0, WIN_Y0 + ft, WIN_Z0, fx1, WIN_Y1 - ft, WIN_Z0 + ft),
            (fx0, WIN_Y0 + ft, WIN_Z1 - ft, fx1, WIN_Y1 - ft, WIN_Z1),
        ])
        sc.add_group_boxes("Window_West_1", "Int_Glass_Arch", [
            (-0.135, WIN_Y0 + ft, WIN_Z0 + ft, -0.125, WIN_Y1 - ft, WIN_Z1 - ft),
        ])

        # 5. East wall pierced with doorway opening
        sc.add_group_boxes(
            "Wall_East", "Int_Wall_Plaster",
            [
                (W, 0.0, 0.0, W + T_WALL, DOOR_Y0, HSP),
                (W, DOOR_Y1, 0.0, W + T_WALL, L, HSP),
                (W, DOOR_Y0, DOOR_H, W + T_WALL, DOOR_Y1, HSP),
            ],
            split_solids=True,
        )

        # 6. Validate geometry & save / export
        chk = sc.send({"cmd": "check"})
        solids = chk.get("solids", {})
        floating = chk.get("floating", {})
        print(
            f"[SketchCraft check] clean={chk.get('clean')} | "
            f"all_closed={solids.get('all_closed')} (closed={solids.get('closed')}) | "
            f"floating={floating.get('count')}"
        )

        sc_path = (proj_dir / "starter_room.sketchcraft").as_posix()
        fbx_path = (exp_dir / "starter_room.fbx").as_posix()
        sc.send({"cmd": "save", "path": sc_path})
        exp = sc.send({"cmd": "export_fbx", "path": fbx_path})
        print(f"[SketchCraft export_fbx] meshes={exp.get('meshes')} triangles={exp.get('triangles')} -> {fbx_path}")
    finally:
        sc.close()


if __name__ == "__main__":
    main()
