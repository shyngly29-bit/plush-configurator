# Blender headless script: builds a modular plush mascot ("Pip the bear") and exports GLB.
# Run:  blender -b -P build_plush.py -- <out.glb>
import bpy, bmesh, sys, math
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "plush.glb"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------- materials ----------
def mat(name, color, rough=0.9, sheen=0.0, metal=0.0, clearcoat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    for k, v in (("Sheen Weight", sheen), ("Sheen Roughness", 0.6), ("Coat Weight", clearcoat)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    return m

M = {
    "Fur":       mat("Fur", (0.80, 0.52, 0.32), 0.95, 1.0),
    "FurAccent": mat("FurAccent", (0.98, 0.88, 0.76), 0.95, 1.0),
    "Nose":      mat("Nose", (0.12, 0.07, 0.06), 0.35, 0, 0, 0.6),
    "EyeBlack":  mat("EyeBlack", (0.02, 0.02, 0.03), 0.15, 0, 0, 1.0),
    "EyeWhite":  mat("EyeWhite", (1, 1, 1), 0.2),
    "Cheek":     mat("Cheek", (1.0, 0.45, 0.50), 0.9, 1.0),
    "Hat":       mat("Hat", (0.25, 0.55, 0.95), 0.8, 0.5),
    "HatTrim":   mat("HatTrim", (1, 1, 1), 0.9, 1.0),
    "Gold":      mat("Gold", (1.0, 0.76, 0.30), 0.3, 0, 1.0),
    "Scarf":     mat("Scarf", (0.90, 0.20, 0.25), 0.9, 1.0),
    "Glasses":   mat("Glasses", (0.08, 0.08, 0.1), 0.3, 0, 0.5),
}

def finish(o, name, m, smooth=True):
    o.name = name
    o.data.name = name
    o.data.materials.clear()
    o.data.materials.append(M[m])
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    return o

def ell(name, loc, scale, m, rot=(0, 0, 0), seg=48, rings=24, r=1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r, location=loc)
    o = bpy.context.active_object
    o.scale = scale
    o.rotation_euler = [math.radians(a) for a in rot]
    return finish(o, name, m)

def apply_tf(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

# ---------- body (front = -Y) ----------
ell("Body", (0, 0, 0.95), (0.76, 0.68, 0.80), "Fur")
ell("Belly", (0, -0.50, 0.85), (0.50, 0.20, 0.55), "FurAccent")
ell("Head", (0, 0, 2.0), (0.84, 0.76, 0.72), "Fur")
for s, lab in ((1, "R"), (-1, "L")):
    ell(f"Ear{lab}", (s * 0.58, 0.02, 2.62), (0.30, 0.14, 0.28), "Fur", rot=(0, s * -25, 0))
    ell(f"EarInner{lab}", (s * 0.57, -0.08, 2.60), (0.18, 0.06, 0.17), "FurAccent", rot=(0, s * -25, 0))
    ell(f"Arm{lab}", (s * 0.78, -0.12, 1.08), (0.22, 0.22, 0.44), "Fur", rot=(10, s * 28, 0))
    ell(f"Leg{lab}", (s * 0.40, -0.22, 0.26), (0.27, 0.40, 0.25), "Fur")
    ell(f"Paw{lab}", (s * 0.40, -0.60, 0.26), (0.17, 0.03, 0.15), "FurAccent", rot=(0, 0, 0))
    ell(f"Cheek{lab}", (s * 0.47, -0.60, 1.92), (0.12, 0.04, 0.08), "Cheek", rot=(0, 0, s * -30))
ell("Muzzle", (0, -0.64, 1.84), (0.34, 0.20, 0.24), "FurAccent")
ell("Nose", (0, -0.83, 1.94), (0.11, 0.06, 0.075), "Nose")

# ---------- eye variants ----------
for s, lab in ((1, "R"), (-1, "L")):
    x, y, z = s * 0.30, -0.68, 2.15
    # round glossy eyes
    ell(f"EyesRound_{lab}", (x, y, z), (0.095, 0.05, 0.11), "EyeBlack", rot=(0, 0, s * -20))
    ell(f"EyesRound_hl{lab}", (x + 0.03, y - 0.05, z + 0.045), (0.028, 0.012, 0.028), "EyeWhite", seg=16, rings=8)
    # happy closed eyes (arch)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.075, minor_radius=0.019, major_segments=32, minor_segments=10)
    t = bpy.context.active_object
    bm = bmesh.new(); bm.from_mesh(t.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.005], context="VERTS")
    bm.to_mesh(t.data); bm.free()
    t.rotation_euler = (math.radians(90), 0, math.radians(s * -20))
    t.location = (x, y - 0.03, z - 0.03)
    finish(t, f"EyesHappy_{lab}", "EyeBlack")
    # button eyes
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.085, depth=0.035, location=(x, y - 0.01, z),
                                        rotation=(math.radians(90), 0, math.radians(s * -20)))
    finish(bpy.context.active_object, f"EyesButton_{lab}", "Nose")
    bpy.ops.mesh.primitive_torus_add(major_radius=0.085, minor_radius=0.014, major_segments=32, minor_segments=8,
                                     location=(x, y - 0.03, z), rotation=(math.radians(90), 0, math.radians(s * -20)))
    finish(bpy.context.active_object, f"EyesButton_rim{lab}", "EyeBlack")

# ---------- party hat ----------
bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.27, radius2=0.0, depth=0.58, location=(0.08, 0, 2.95),
                                rotation=(0, math.radians(14), 0))
finish(bpy.context.active_object, "HatParty", "Hat")
bpy.ops.mesh.primitive_torus_add(major_radius=0.26, minor_radius=0.05, major_segments=48, minor_segments=12,
                                 location=(0.0, 0, 2.68), rotation=(0, math.radians(14), 0))
finish(bpy.context.active_object, "HatParty_trim", "HatTrim")
ell("HatParty_pom", (0.15, 0, 3.24), (0.09, 0.09, 0.09), "HatTrim", seg=24, rings=12)

# ---------- crown ----------
N = 20
me = bpy.data.meshes.new("Crown")
verts, faces = [], []
for i in range(N):
    a = 2 * math.pi * i / N
    verts.append((0.27 * math.cos(a), 0.27 * math.sin(a), 0))
for i in range(N):
    a = 2 * math.pi * i / N
    h = 0.26 if i % 2 == 0 else 0.12
    verts.append((0.30 * math.cos(a), 0.30 * math.sin(a), h))
for i in range(N):
    j = (i + 1) % N
    faces.append((i, j, N + j, N + i))
me.from_pydata(verts, [], faces)
crown = bpy.data.objects.new("Crown", me)
scene.collection.objects.link(crown)
crown.location = (0, 0.02, 2.62)
crown.rotation_euler = (math.radians(-6), math.radians(8), 0)
bpy.context.view_layer.objects.active = crown
crown.select_set(True)
mod = crown.modifiers.new("solid", "SOLIDIFY"); mod.thickness = 0.03
bpy.ops.object.modifier_apply(modifier="solid")
finish(crown, "Crown", "Gold")
for i in range(0, N, 2):
    a = 2 * math.pi * i / N
    p = Vector((0.30 * math.cos(a), 0.30 * math.sin(a), 0.27))
    from mathutils import Euler
    p.rotate(Euler(crown.rotation_euler))
    ell(f"Crown_gem{i}", tuple(crown.location + p), (0.03, 0.03, 0.03), "Gold", seg=12, rings=6)

# ---------- scarf ----------
bpy.ops.mesh.primitive_torus_add(major_radius=0.60, minor_radius=0.12, major_segments=64, minor_segments=16,
                                 location=(0, 0.0, 1.43))
sc = bpy.context.active_object
sc.scale = (1.0, 0.92, 0.75)
finish(sc, "Scarf", "Scarf")
bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.30, -0.62, 1.08), rotation=(math.radians(-12), 0, math.radians(8)))
tail = bpy.context.active_object
tail.scale = (0.24, 0.07, 0.50)
apply_tf(tail)
mod = tail.modifiers.new("sub", "SUBSURF"); mod.levels = 2
bpy.ops.object.modifier_apply(modifier="sub")
finish(tail, "Scarf_tail", "Scarf")

# ---------- glasses ----------
for s, lab in ((1, "R"), (-1, "L")):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.14, minor_radius=0.016, major_segments=40, minor_segments=8,
                                     location=(s * 0.30, -0.80, 2.15), rotation=(math.radians(90), 0, math.radians(s * -18)))
    finish(bpy.context.active_object, f"Glasses_{lab}", "Glasses")
bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.014, depth=0.22, location=(0, -0.84, 2.17),
                                    rotation=(0, math.radians(90), 0))
finish(bpy.context.active_object, "Glasses_bridge", "Glasses")

# ---------- export ----------
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=False, export_apply=True, export_yup=True)
print("EXPORTED", out, len(bpy.data.objects), "objects")
