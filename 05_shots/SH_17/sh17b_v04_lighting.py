"""SH_17 tween (Tile Break) v04: bring SH_17's back-lighting rig into the tween.
Opens sh_17_QS_Tile_Break_Shot_03.blend, appends SH_17's backlit translucent card (Plane.002),
its blue back light (Area.003) and the white Point from sh_17_architecture_intro_10.blend,
places them relative to the tween camera the same way they sit relative to SH_17's camera at
frame 213, adds a hero rim light tracking Strip_HERO, and saves v04. Old lights are kept, hidden.
Run:  blender -b sh_17_QS_Tile_Break_Shot_03.blend -P sh17b_v04_lighting.py
Don't re-run over a hand-edited v04."""
import bpy, math, os
from mathutils import Matrix, Vector

HERE = os.path.dirname(bpy.data.filepath)
SRC = os.path.join(HERE, "sh_17_architecture_intro_10.blend")
OUT = os.path.join(HERE, "sh_17_QS_Tile_Break_Shot_04.blend")
s = bpy.context.scene
HERO_GLINT_W = 150.0
HERO_RIM_W = 800.0
CHIPS_FILL_W = 250.0

# --- SH_17 camera at its last frame (213) and tween camera at mid-shot (46)
C1, D1 = Vector((-0.63, 16.9, 2.24)), Vector((-0.29, -0.95, -0.09))
s.frame_set(46)
cm = s.camera.matrix_world
C2 = cm.translation.copy()
D2 = cm.to_quaternion() @ Vector((0, 0, -1))
theta = math.atan2(D2.y, D2.x) - math.atan2(D1.y, D1.x)
T = Matrix.Translation(C2) @ Matrix.Rotation(theta, 4, 'Z') @ Matrix.Translation(-C1)

# --- park the old lights (kept for reference, not rendered)
old = bpy.data.collections.new("OLD_v03_lights"); s.collection.children.link(old)
for n in ("Fill_Top", "Key_Area", "Rim_Cyan"):
    o = bpy.data.objects.get(n)
    if o:
        for c in list(o.users_collection): c.objects.unlink(o)
        old.objects.link(o); o.hide_render = True; o.hide_viewport = True
old.hide_render = True

# --- append SH_17 rig
rig = bpy.data.collections.new("SH17_Backlight_Rig"); s.collection.children.link(rig)
names = ["Plane.002", "Area.003", "Point"]
with bpy.data.libraries.load(SRC, link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n in names]
for o in dst.objects:
    rig.objects.link(o)
    M = Matrix.LocRotScale(o.location.copy(), o.rotation_euler.to_quaternion(), o.scale.copy())
    o.matrix_basis = T @ M
ren = {"Plane.002": "BG_Backlit_Card", "Area.003": "Back_Blue_Area", "Point": "Back_White_Point"}
for o in list(rig.objects):
    for k, v in ren.items():
        if o.name.startswith(k): o.name = v

# --- hero lights: both follow Strip_HERO (Copy Location with offset) and aim at it (Track To)
hero = bpy.data.objects["Strip_HERO"]
def follow(o, offset):
    rig.objects.link(o)
    c = o.constraints.new('COPY_LOCATION'); c.target = hero; c.use_offset = True
    o.location = offset
    t = o.constraints.new('TRACK_TO'); t.target = hero; t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'
    o.visible_camera = False
# Glint: above and a little behind the hero. Its face tilts toward camera, so the mirror
# direction points up (frame 46: up-back, frame 91: straight up) -> the face flashes as it turns.
ld = bpy.data.lights.new("Hero_Glint_Area", 'AREA')
ld.shape = 'RECTANGLE'; ld.size = 1.2; ld.size_y = 0.4
ld.energy = HERO_GLINT_W; ld.color = (0.85, 0.95, 1.0)
follow(bpy.data.objects.new("Hero_Glint_Area", ld), (0.0, 0.6, 2.4))
# Rim: low behind the hero (as seen from camera), catches its edges against the backdrop.
ld = bpy.data.lights.new("Hero_Rim_Spot", 'SPOT')
ld.energy = HERO_RIM_W; ld.color = (0.55, 0.8, 1.0); ld.spot_size = math.radians(14); ld.spot_blend = 0.7
ld.shadow_soft_size = 0.2
follow(bpy.data.objects.new("Hero_Rim_Spot", ld), (0.3, 2.5, 0.35))
# Light linking: the two hero lights only illuminate the hero piece.
ll = bpy.data.collections.new("LL_Hero_Only"); ll.objects.link(hero)
for n in ("Hero_Glint_Area", "Hero_Rim_Spot"):
    bpy.data.objects[n].light_linking.receiver_collection = ll
# Dim top fill for the other chips, so they read teal (as in SH_17) but stay below the hero.
ld = bpy.data.lights.new("Chips_Top_Fill", 'AREA')
ld.shape = 'RECTANGLE'; ld.size = 10.0; ld.size_y = 3.0; ld.energy = CHIPS_FILL_W; ld.color = (0.8, 0.9, 1.0)
o = bpy.data.objects.new("Chips_Top_Fill", ld); rig.objects.link(o)
o.location = (9.0, 0.6, 4.0); o.visible_camera = False

# --- world off, like SH_17 (was colour (0.004,0.006,0.009), strength 1)
bg = s.world.node_tree.nodes.get("Background")
if bg: bg.inputs["Strength"].default_value = 0.0

bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=False)
print("SAVED", OUT, "theta deg", math.degrees(theta))
bpy.context.view_layer.update()
for o in rig.objects: print(" ", o.name, tuple(round(v, 2) for v in o.matrix_world.translation))
