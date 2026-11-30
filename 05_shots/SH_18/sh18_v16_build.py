"""SH_18 v16 from v15 (client notes, Nov 30).

  blender --factory-startup -b sh_18_architecture_intro_15.blend --python sh18_v16_build.py
  -> saves sh_18_architecture_intro_16.blend next to it (v15 stays untouched). Then re-bake:
  blender --factory-startup -b sh_18_architecture_intro_16.blend --python sh18_v10_photons_snspd_build.py -- rebake
  blender --factory-startup -b sh_18_architecture_intro_16.blend --python sh18_v12_cells_glass_build.py -- rebake
  blender --factory-startup -b sh_18_architecture_intro_16.blend --python sh18_v16_build.py -- clean

1. Floor sketch v5 -> v6 (08b card: every processor line ends on a pin; the detector ->
   processor readout is dashed, so solid lines are only photonic waveguides and outlines).
   Only the two plain sketch materials read v5; circles-glow / uc-circle-glow (v4) are left.
2. Photons on the white lines. The guides used to run flat at z 0.667, i.e. ~0.74 m above the
   floor drawing (z -0.069), so in perspective the photons floated beside their lines. Now every
   curve point's height comes from a height field:
     floor (anywhere on the drawing)            FLOOR_Z, just above the sketch
     generator / entangling wafers               0.667 (unchanged: cell visits stay put)
     router wafer top                            ROUTER_Z
     detector box                                DET_Z
   with short smooth ramps where the lines cross a wafer / router / detector edge. XY is never
   changed, so the top view, the routing and (nearly) the photon timing stay as they were.
   Photons move by curve *factor*, so detector arrivals don't change; the cell glow is re-baked
   because the ramps lengthen each path slightly.
3. Render output -> //Render/sh_18_architecture_v16/ (v15's still named v14's folder).
"""
import bpy, os
from mathutils import Vector

import sys
HERE = os.path.dirname(bpy.data.filepath)
# "-- clean" (run on v16 after both re-bakes): the v12 cell re-bake keys uc_glow on every object in
# the circles collection, which since the user's v15 also holds the main sketch plane and the hidden
# Cylinder. Nothing reads it there; remove the keys and the property.
if "clean" in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else False:
    for n in ("08b_Card_Architecture-simplified_still_v3_4K", "Cylinder"):
        ob = bpy.data.objects[n]
        if "uc_glow" in ob.keys():
            a = ob.animation_data.action if ob.animation_data else None
            ob.animation_data_clear(); del ob["uc_glow"]
            if a and a.users == 0:
                bpy.data.actions.remove(a)
            print("CLEANED", n)
    bpy.ops.wm.save_mainfile()
    raise SystemExit(0)
OUT = os.path.join(HERE, "sh_18_architecture_intro_16.blend")
FRAME = 3146                      # everything landed (Plane.003 settles at 2777)

scene = bpy.context.scene
O = bpy.data.objects
scene.frame_set(FRAME)

# ------------------------------------------------------------------ 1. sketch v6
V6 = "08b_Card_Architecture-simplified_still_v6_4K.jpg"
img6 = bpy.data.images.load("//../../04_assets/props/" + V6, check_existing=True)
img6.filepath = "//..\\..\\04_assets\\props\\" + V6
for mn in ("08b_Card_Architecture-simplified_still_v3_4K", "08b_Card_Architecture-simplified_still_v3_4K.001"):
    for n in bpy.data.materials[mn].node_tree.nodes:
        if n.bl_idname == 'ShaderNodeTexImage' and n.image and 'v5_4K' in n.image.name:
            cs = n.image.colorspace_settings.name
            n.image = img6
            img6.colorspace_settings.name = cs
            print("SKETCH", mn, "->", V6)

# ------------------------------------------------------------------ 2. photon heights
SKETCH_Z = -0.069
FLOOR_Z = SKETCH_Z + 0.03          # photon centre just above the drawing
WAFER_Z = 0.667
ROUTER_Z = 0.47                    # router wafer top is 0.424
DET_Z = 0.46                       # nanowire tiles are 0.40..0.53
RAMP = 0.6                         # m, inside the edge


def px(x, y):                      # sketch card px -> world (measured in v15)
    return -34.862 + 0.037092 * x, 22.53 - 0.037092 * y


# Regions: hard x range, smooth ramp in y from the edge(s) the lines cross.
# (xmin, xmax, ymin, ymax, height, ramp_bottom, ramp_top)
GEN = (-30.07, -24.53, -0.24, 11.07, WAFER_Z, True, False)      # Plane.003, lines leave at the bottom
ENT = (-14.55, -6.61, -0.16, 10.80, WAFER_Z, True, False)       # entangling-cells-wafer
ROU = (-29.85, 8.63, -7.84, -5.93, ROUTER_Z, True, True)        # photonic-router-wafer, crossed both ways
dx0, dy1 = px(900, 400); dx1, dy0 = px(1190, 500)              # detector box SP in the sketch
DET = (dx0, dx1, dy0, dy1, DET_Z, True, False)
REGIONS = [GEN, ENT, ROU, DET]


def smooth(a):
    a = max(0.0, min(1.0, a))
    return a * a * (3 - 2 * a)


def weight(r, x, y):
    xmin, xmax, ymin, ymax, h, rb, rt = r
    if not (xmin <= x <= xmax and ymin <= y <= ymax):
        return 0.0
    w = 1.0
    if rb:
        w = min(w, smooth((y - ymin) / RAMP))
    if rt:
        w = min(w, smooth((ymax - y) / RAMP))
    return w


def height(x, y):
    z = FLOOR_Z
    for r in REGIONS:
        w = weight(r, x, y)
        if w > 0:
            z = max(z, FLOOR_Z + w * (r[4] - FLOOR_Z))
    return z


def in_ramp(x, y):
    return any(0.0 < weight(r, x, y) < 1.0 for r in REGIONS)


STEP = 0.06


def relevel(ob):
    mw = ob.matrix_world.copy()
    inv = mw.inverted()
    sp = ob.data.splines[0]
    assert sp.type == 'POLY' and len(ob.data.splines) == 1
    P = [mw @ p.co.xyz for p in sp.points]
    end_drop = P[-1].z < P[-2].z - 0.3          # guides end with a drop into the detector
    out = []
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]
        out.append(a.xy.copy())
        L = (b.xy - a.xy).length
        n = int(L / STEP)
        for k in range(1, n):
            q = a.xy.lerp(b.xy, k / n)
            if in_ramp(q.x, q.y):
                out.append(q)
    out.append(P[-1].xy.copy())
    pts = [Vector((q.x, q.y, height(q.x, q.y))) for q in out]
    if end_drop:                                 # keep the final drop below the tile
        pts[-1].z = P[-1].z
    sp.points.add(len(pts) - len(sp.points))
    for p, w in zip(sp.points, pts):
        p.co = (*(inv @ w), 1.0)
    zs = [w.z for w in pts]
    print(f"RELEVEL {ob.name}: {len(P)} -> {len(pts)} pts, z {min(zs):.3f}..{max(zs):.3f}")


# Delay lines: in v15 their XY followed the v4 drawing. Since v5 the loops are drawn at card px
# outer 556/754 (y 960), middle 586/724 (y 930), inner 616/694 (y 900), and the only lines
# between the entangling wafer and the router are the cell waveguide trios 551/562/573 and
# 739/750/761. Re-route each loop: down a trio line, jog across on the router (its centre line,
# RY = px 795), round the drawn loop (the coil points are kept: they already sit on the drawing),
# then back the same way. Each loop gets its own trio line on both sides.
def wx(p):
    return -34.862 + 0.037092 * p


def wy(p):
    return 22.53 - 0.037092 * p


DELAY = {  # name: (right trio px, right loop px, left loop px, left trio px)
    "DelayLine_Outer": (761, 754, 556, 551),
    "DelayLine_Middle": (750, 724, 586, 562),
    "DelayLine_Inner": (739, 694, 616, 573),
}
RY_W = wy(795)


def reroute_delay(ob, tr, lr, ll, tl):
    assert ob.parent is None
    sp = ob.data.splines[0]
    P = [p.co.xyz.copy() for p in sp.points]
    rad, tilt = sp.points[0].radius, sp.points[0].tilt
    z = P[0].z
    assert P[0].x > P[-1].x, "expected right-to-left loops"
    low = [i for i, p in enumerate(P) if p.y < -9.0]          # the drawn loop below the router
    i0, i1 = low[0], low[-1]
    loop = [p.copy() for p in P[i0:i1 + 1]]
    loop[0].x, loop[-1].x = wx(lr), wx(ll)                    # loop corners onto the drawn verticals
    y_top = P[0].y
    new = ([Vector((wx(tr), y_top, z)), Vector((wx(tr), RY_W, z)), Vector((wx(lr), RY_W, z))]
           + loop
           + [Vector((wx(ll), RY_W, z)), Vector((wx(tl), RY_W, z)), Vector((wx(tl), y_top, z))])
    # rebuild the spline with exactly len(new) points
    ob.data.splines.remove(sp)
    s2 = ob.data.splines.new('POLY')
    s2.points.add(len(new) - 1)
    for p, v in zip(s2.points, new):
        p.co = (*v, 1.0)
        p.radius, p.tilt = rad, tilt
    print(f"REROUTE {ob.name}: trio {tr}/{tl}, loop {lr}/{ll}, {len(P)} -> {len(new)} pts")


for n, args in DELAY.items():
    reroute_delay(O[n], *args)

for n in ("Curve_Waveguide.001", "Curve_Waveguide.002", "Curve_Waveguide.004",
          "DelayLine_Outer", "DelayLine_Middle", "DelayLine_Inner"):
    relevel(O[n])

# ------------------------------------------------------------------ 3. output path
scene.render.filepath = "//Render\\sh_18_architecture_v16\\sh_18_architecture_v16_"

scene.frame_set(scene.frame_start)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
