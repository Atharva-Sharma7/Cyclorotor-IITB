"""Render the simulated flight of the v21.1 quad-cyclocopter with Blender Cycles (path tracing).

Run inside Blender (4.2 LTS or newer), from this package folder:
  blender -b -P render_cyclocopter.py -- --preset draft --start 1 --end 30      # quick check
  blender -b -P render_cyclocopter.py -- --preset max                          # final
Options: --preset max|high|fast|draft  --start N --end M  --every K  --out DIR
         --device auto|gpu|cpu  --no-arrows  --save-blend
Frames already rendered are skipped, so an interrupted job resumes where it stopped.
Then: python post_encode.py --preset max   (captions + MP4)

Everything comes from this folder: meshes/ (AutoCAD STLOUT of the CAD blocks), scene.json
(placements, materials, camera plan, captions), track.csv (6-DOF simulation at 240 Hz) and
kin211.py (the four-bar validated against AutoCAD: blade pitch and rod poses).
"""
import argparse
import csv
import json
import math
import os
import sys
import time

import bpy
import bmesh
from mathutils import Matrix, Quaternion, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin211  # noqa: E402

PRESETS = {
    # best available quality: UHD 60 fps, 1024 adaptive samples + OpenImageDenoise, DOF, motion blur, 16-bit
    "max": dict(res=(3840, 2160), fps=60, samples=1024, noise=0.005, png16=True, dof=True, bounces=12),
    "high": dict(res=(2560, 1440), fps=30, samples=384, noise=0.01, png16=True, dof=True, bounces=10),
    "fast": dict(res=(1920, 1080), fps=30, samples=128, noise=0.02, png16=False, dof=True, bounces=8),
    "draft": dict(res=(960, 540), fps=30, samples=16, noise=0.05, png16=False, dof=False, bounces=6),
}


def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--preset", default="draft", choices=list(PRESETS))
    ap.add_argument("--start", type=int, default=None)
    ap.add_argument("--end", type=int, default=None)
    ap.add_argument("--every", type=int, default=1)
    ap.add_argument("--out", default=os.path.join(HERE, "out"))
    ap.add_argument("--device", default="auto", choices=["auto", "gpu", "cpu"])
    ap.add_argument("--no-arrows", action="store_true")
    ap.add_argument("--save-blend", action="store_true")
    ap.add_argument("--fps", type=int, default=None, help="override the preset frame rate")
    ap.add_argument("--samples", type=int, default=None, help="override the preset sample count")
    ap.add_argument("--res", default=None, help="override the preset resolution, e.g. 3840x2160")
    a = ap.parse_args(argv)
    P = dict(PRESETS[a.preset])
    if a.fps:
        P["fps"] = a.fps
    if a.samples:
        P["samples"] = a.samples
    if a.res:
        w, h = a.res.lower().split("x")
        P["res"] = (int(w), int(h))
    a.P = P
    return a


# ----------------------------------------------------------------------------- data
def load():
    scene = json.load(open(os.path.join(HERE, "scene.json")))
    with open(os.path.join(HERE, "track.csv"), newline="") as f:
        rows = list(csv.DictReader(f))
    tr = {k: [float(r[k]) for r in rows] for k in rows[0] if k != "phase"}
    tr["phase"] = [r["phase"] for r in rows]
    return scene, tr


def M4(rows):
    return Matrix([list(r) for r in rows])


def unwrap(vals):
    out, off, prev = [], 0.0, None
    for v in vals:
        if prev is not None:
            d = v + off - prev
            while d > math.pi:
                off -= 2 * math.pi
                d -= 2 * math.pi
            while d < -math.pi:
                off += 2 * math.pi
                d += 2 * math.pi
        prev = v + off
        out.append(prev)
    return out


# ----------------------------------------------------------------------------- animation helpers
def fcurves_of(obj):
    ad = obj.animation_data or obj.animation_data_create()
    if ad.action is None:
        ad.action = bpy.data.actions.new(obj.name + "_act")
    act = ad.action
    try:
        return act.fcurves                      # Blender <= 4.x legacy action API
    except AttributeError:                       # layered (slotted) actions, Blender 4.4+ / 5.x
        slot = ad.action_slot
        if slot is None:
            slot = act.slots.new(id_type='OBJECT', name=obj.name)
            ad.action_slot = slot
        layer = act.layers[0] if len(act.layers) else act.layers.new("Layer")
        strip = layer.strips[0] if len(layer.strips) else layer.strips.new(type='KEYFRAME')
        return strip.channelbag(slot, ensure=True).fcurves


def keys(obj, path, index, frames, values, constant_after=()):
    fcs = fcurves_of(obj)
    fc = fcs.find(path, index=index) or fcs.new(path, index=index)
    n = len(frames)
    fc.keyframe_points.add(n)
    co = [0.0] * (2 * n)
    co[0::2] = frames
    co[1::2] = values
    fc.keyframe_points.foreach_set("co", co)
    try:
        fc.keyframe_points.foreach_set("interpolation", [1] * n)          # LINEAR
    except Exception:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    for i in constant_after:                                              # hard camera cuts
        fc.keyframe_points[i].interpolation = 'CONSTANT'
    fc.update()


# ----------------------------------------------------------------------------- scene
def new_empty(name, parent=None, mode='XYZ'):
    o = bpy.data.objects.new(name, None)
    o.empty_display_size = 20.0
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    o.rotation_mode = mode
    return o


def set_input(node, names, value):
    for n in names:
        if n in node.inputs:
            node.inputs[n].default_value = value
            return True
    return False


def make_material(name, spec):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    set_input(b, ["Base Color"], (*spec["base"], 1.0))
    set_input(b, ["Metallic"], spec.get("metallic", 0.0))
    set_input(b, ["Roughness"], spec.get("rough", 0.5))
    if spec.get("coat"):
        set_input(b, ["Coat Weight", "Clearcoat"], spec["coat"])
        set_input(b, ["Coat Roughness", "Clearcoat Roughness"], spec.get("coat_rough", 0.05))
    if spec.get("aniso"):
        set_input(b, ["Anisotropic"], spec["aniso"])
    if spec.get("weave"):
        # 2x2 twill impression: two crossed wave textures in object space drive a fine bump and roughness
        tc = nt.nodes.new("ShaderNodeTexCoord")
        w1 = nt.nodes.new("ShaderNodeTexWave")
        w2 = nt.nodes.new("ShaderNodeTexWave")
        for w, ax in ((w1, 'X'), (w2, 'Y')):
            w.wave_type = 'BANDS'
            try:
                w.bands_direction = ax
            except Exception:
                pass
            w.inputs["Scale"].default_value = 0.35            # object space in mm: ~3 mm tows
            w.inputs["Distortion"].default_value = 0.0
            nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
        mx = nt.nodes.new("ShaderNodeMath")
        mx.operation = 'MAXIMUM'
        nt.links.new(w1.outputs["Fac"], mx.inputs[0])
        nt.links.new(w2.outputs["Fac"], mx.inputs[1])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.06
        nt.links.new(mx.outputs[0], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def emission_material(name, rgb, strength=2.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    set_input(b, ["Base Color"], (*rgb, 1.0))
    set_input(b, ["Emission Color", "Emission"], (*rgb, 1.0))
    set_input(b, ["Emission Strength"], strength)
    set_input(b, ["Alpha"], alpha)
    return m


def import_stl(path, offset_mm):
    before = set(bpy.data.objects)
    try:
        bpy.ops.wm.stl_import(filepath=path)
    except (AttributeError, RuntimeError):
        bpy.ops.import_mesh.stl(filepath=path)
    obj = [o for o in bpy.data.objects if o not in before][0]
    me = obj.data
    me.transform(Matrix.Translation((-offset_mm, -offset_mm, -offset_mm)))
    obj.matrix_world = Matrix.Identity(4)
    # STL triangles are unshared: weld, then split normals only at real edges (> 35 deg)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(35.0):
            e.smooth = False
    bm.to_mesh(me)
    bm.free()
    try:
        me.use_auto_smooth = True                    # Blender < 4.1 honours sharp edges only with this
        me.auto_smooth_angle = math.pi
    except AttributeError:
        pass
    me.use_fake_user = True
    bpy.data.objects.remove(obj)                     # keep the mesh datablock only
    return me


def build(scene_d, tr, opt):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    P = opt.P
    fps = P["fps"]
    rate = scene_d["rate_hz"]
    n = len(tr["t"])
    frames = [1.0 + t * fps for t in tr["t"]]
    sc.render.fps = fps
    sc.frame_start = 1
    sc.frame_end = int(1 + scene_d["duration_s"] * fps)

    mats = {k: make_material(k, v) for k, v in scene_d["materials"].items()}
    meshes = {}
    for m in scene_d["manifest"]:
        me = import_stl(os.path.join(HERE, "meshes", m["file"]), scene_d["mesh_offset_mm"])
        me.materials.append(mats.get(m["material"]))
        meshes.setdefault(m["block"], []).append((m["material"], me))

    body = new_empty("BODY", mode='QUATERNION')
    mm = new_empty("MM", body)
    mm.scale = (0.001, 0.001, 0.001)
    mods = {}
    for k in scene_d["module_keys"]:
        e = new_empty(f"MOD_{k}", mm)
        e.matrix_basis = M4(scene_d["modules"][k])          # det -1 for the mirrored aft modules
        mods[k] = e

    def attach(block, parent, tag, motion_steps=1):
        for mat, me in meshes[block]:
            o = bpy.data.objects.new(f"{tag}|{mat}", me)
            sc.collection.objects.link(o)
            o.parent = parent
            try:
                o.cycles.motion_steps = motion_steps
            except Exception:
                pass

    g = kin211.Geom()
    N = g.N
    for inst in scene_d["instances"]:
        k, part, blk = inst["key"], inst["part"], inst["block"]
        if inst["parent"] == "MM":
            e = new_empty(inst["name"], mm)
            e.matrix_basis = M4(inst["home"])
            attach(blk, e, inst["name"])
        elif part == "FRAME":
            attach(blk, mods[k], inst["name"])
    spin_steps = 7 if fps >= 60 else 9
    for mi, k in enumerate(scene_d["module_keys"]):
        th = tr[f"th{mi + 1}"]
        ep = tr[f"eps{mi + 1}"]
        cage = new_empty(f"CAGE_{k}", mods[k])
        attach("CCX_CAGE", cage, f"{k}:CAGE", spin_steps)
        keys(cage, "rotation_euler", 2, frames, th)
        tt = new_empty(f"TT_{k}", mods[k])
        attach("CCX_TURNTABLE", tt, f"{k}:TT")
        keys(tt, "rotation_euler", 2, frames, [math.radians(v) for v in ep])
        # blades and rods in the rotating cage frame (smooth, so linear keys and motion blur stay exact)
        bl = [[] for _ in range(N)]
        rl = [[] for _ in range(N)]
        rp = [[] for _ in range(N)]
        for i in range(n):
            e = kin211.eccentric(ep[i], g)
            c, s = math.cos(-th[i]), math.sin(-th[i])
            for j in range(N):
                az, p, al, pitch, q = kin211.blade_state(th[i], j, ep[i], g)
                bl[j].append(al - th[i])
                rp[j].append((c * q[0] - s * q[1], s * q[0] + c * q[1]))
                rl[j].append(math.atan2(e[1] - q[1], e[0] - q[0]) - th[i])
        for j in range(N):
            b = new_empty(f"BLADE_{k}_{j + 1}", cage)
            a0 = 2 * math.pi * j / N
            b.location = (g.R * math.cos(a0), g.R * math.sin(a0), 0.0)
            attach(f"CCX_BLADE_{j + 1}", b, f"{k}:BLADE_{j + 1}", spin_steps)
            keys(b, "rotation_euler", 2, frames, unwrap(bl[j]))
            r = new_empty(f"ROD_{k}_{j + 1}", cage)
            attach("CCX_ROD", r, f"{k}:ROD_{j + 1}", spin_steps)
            r.location = (0.0, 0.0, -j * g.ROD_PITCH)          # rod level is fixed; x, y are keyed
            keys(r, "location", 0, frames, [v[0] for v in rp[j]])
            keys(r, "location", 1, frames, [v[1] for v in rp[j]])
            keys(r, "rotation_euler", 2, frames, unwrap(rl[j]))
        if not opt.no_arrows:
            add_arrow(scene_d, k, mods[k], frames, tr, mi)

    # body pose (m, quaternion)
    keys(body, "location", 0, frames, tr["x"])
    keys(body, "location", 1, frames, tr["y"])
    keys(body, "location", 2, frames, tr["z"])
    qs = [tr["qw"], tr["qx"], tr["qy"], tr["qz"]]
    for c in range(4):
        keys(body, "rotation_quaternion", c, frames, qs[c])
    environment(sc)
    camera(sc, scene_d, tr, fps, body)
    render_settings(sc, P, opt)
    return sc


def add_arrow(scene_d, key, mod, frames, tr, mi):
    """Thrust arrow from the rotor centre along the thrust (module frame: angle eps + phi0), length ~ thrust."""
    if "CCX_ARROW_MESH" not in bpy.data.meshes:
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=6.0, radius2=6.0, depth=0.75,
                              matrix=Matrix.Translation((0, 0, 0.375)))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=14.0, radius2=0.0, depth=0.25,
                              matrix=Matrix.Translation((0, 0, 0.875)))
        me = bpy.data.meshes.new("CCX_ARROW_MESH")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(emission_material("CCX_Arrow", (1.0, 0.45, 0.05), 3.0))
    me = bpy.data.meshes["CCX_ARROW_MESH"]
    piv = new_empty(f"ARROW_{key}", mod)
    piv.location = tuple(scene_d["rotor_centre_module_mm"])
    o = bpy.data.objects.new(f"ARROW_{key}|mesh", me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = piv
    # in the module frame the thrust lies in the x-y plane at angle eps + phi0; arrow mesh points +z,
    # so rotate +z onto that direction: Ry(+90 deg) puts +z on +x, then Rz(angle)
    phi0 = scene_d["phi0_deg"]
    ang = unwrap([math.radians(v + phi0) for v in tr[f"eps{mi + 1}"]])
    piv.rotation_mode = 'XYZ'                                # R = Rz(angle) Ry(90 deg): +z onto the thrust
    piv.rotation_euler = (0.0, math.pi / 2, 0.0)
    keys(piv, "rotation_euler", 2, frames, ang)
    L = [40.0 + 14.0 * v for v in tr[f"T{mi + 1}"]]         # mm: 40 + 14 mm/N (about 170 mm in hover)
    o.scale = (1.0, 1.0, L[0])
    keys(o, "scale", 2, frames, L)


def environment(sc):
    w = bpy.data.worlds.new("World")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get("Background")
    try:
        sky = nt.nodes.new("ShaderNodeTexSky")
        for st in ('NISHITA', 'MULTIPLE_SCATTERING', 'SINGLE_SCATTERING', 'HOSEK_WILKIE'):
            try:
                sky.sky_type = st
                break
            except TypeError:
                continue
        for attr, val in (("sun_disc", False), ("sun_elevation", math.radians(32.0)), ("sun_rotation", math.radians(140.0)),
                          ("altitude", 30.0), ("air_density", 1.0), ("dust_density", 1.2)):
            try:
                setattr(sky, attr, val)
            except Exception:
                pass
        nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 0.30
    except Exception:
        bg.inputs["Color"].default_value = (0.55, 0.65, 0.80, 1.0)
        bg.inputs["Strength"].default_value = 0.8
    sun_d = bpy.data.lights.new("Sun", 'SUN')
    sun_d.energy = 4.0
    sun_d.angle = math.radians(0.53)
    sun_d.color = (1.0, 0.95, 0.88)
    sun = bpy.data.objects.new("Sun", sun_d)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(58.0), 0.0, math.radians(140.0 + 90.0))
    # ground: concrete apron (2 m slabs), landing pad, cones every 4 m beside the path
    bpy.ops.mesh.primitive_plane_add(size=400.0, location=(0, 0, 0))
    ground = bpy.context.active_object
    gm = bpy.data.materials.new("Concrete")
    gm.use_nodes = True
    nt = gm.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 0.5
    br.inputs["Mortar Size"].default_value = 0.01
    br.inputs["Color1"].default_value = (0.42, 0.41, 0.39, 1)
    br.inputs["Color2"].default_value = (0.38, 0.37, 0.35, 1)
    br.inputs["Mortar"].default_value = (0.18, 0.18, 0.17, 1)
    br.offset = 0.0
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 18.0
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    try:                                                  # legacy MixRGB (Blender <= 4.x)
        mix = nt.nodes.new("ShaderNodeMixRGB")
        mix.blend_type = 'MULTIPLY'
        mix.inputs["Fac"].default_value = 0.25
        nt.links.new(br.outputs["Color"], mix.inputs["Color1"])
        nt.links.new(nz.outputs["Color"], mix.inputs["Color2"])
        nt.links.new(mix.outputs["Color"], b.inputs["Base Color"])
    except Exception:                                     # Mix node, colour mode (Blender 3.4+)
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = 'RGBA'
        mix.blend_type = 'MULTIPLY'
        mix.inputs[0].default_value = 0.25
        nt.links.new(br.outputs["Color"], mix.inputs[6])
        nt.links.new(nz.outputs["Color"], mix.inputs[7])
        nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    set_input(b, ["Roughness"], 0.85)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.15
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    ground.data.materials.append(gm)
    paint = make_material("Paint", dict(base=(0.85, 0.85, 0.82), rough=0.6))
    yellow = make_material("PadYellow", dict(base=(0.85, 0.62, 0.05), rough=0.6))
    for r_out, r_in, mat in ((1.6, 1.45, yellow),):
        bpy.ops.mesh.primitive_circle_add(vertices=128, radius=r_out, fill_type='NGON', location=(0, 0, 0.001))
        o = bpy.context.active_object
        o.data.materials.append(mat)
    for (sx, sy, x, y) in ((0.12, 1.0, -0.35, 0.0), (0.12, 1.0, 0.35, 0.0), (0.70, 0.12, 0.0, 0.0)):
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(x, y, 0.002))
        o = bpy.context.active_object
        o.scale = (sx, sy, 1.0)
        o.data.materials.append(paint)
    cone_m = make_material("ConeOrange", dict(base=(0.9, 0.25, 0.02), rough=0.5))
    for x in range(-4, 29, 4):
        for y in (-2.6, 2.6):
            bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.12, radius2=0.02, depth=0.4, location=(x, y, 0.2))
            bpy.context.active_object.data.materials.append(cone_m)


def camera(sc, scene_d, tr, fps, body):
    cam_d = bpy.data.cameras.new("Camera")
    cam = bpy.data.objects.new("Camera", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.rotation_mode = 'QUATERNION'
    aim = new_empty("AIM")
    t = tr["t"]
    n_frames = int(scene_d["duration_s"] * fps) + 1
    pos, quat, lens, aimp, cuts = [], [], [], [], []
    sm = None
    prev_shot = None
    j = 0
    for f in range(n_frames):
        tf = f / fps
        while j + 1 < len(t) and t[j + 1] <= tf:
            j += 1
        P = Vector((tr["x"][j], tr["y"][j], tr["z"][j] - 0.03))
        shot = next(s for s in scene_d["shots"] if s["t0"] <= tf < s["t1"])
        if shot is not prev_shot:
            if prev_shot is not None:
                cuts.append(f - 1)
            sm = None
            prev_shot = shot
        if shot["mode"] == "fixed":
            c = Vector(shot["pos"])
        elif shot["mode"] == "follow":
            target = P + Vector(shot["off"])
            a = min(1.0, (1.0 / fps) / max(shot.get("smooth", 0.5), 1e-3))
            sm = target if sm is None else sm.lerp(target, a)
            c = sm
        else:   # orbit
            u = (tf - shot["t0"]) / (shot["t1"] - shot["t0"])
            ang = math.radians(shot["a0"] + (shot["a1"] - shot["a0"]) * u)
            c = P + Vector((shot["radius"] * math.cos(ang), shot["radius"] * math.sin(ang), shot["height"]))
        d = P - c
        quat.append(d.to_track_quat('-Z', 'Y'))
        pos.append(c)
        lens.append(float(shot["lens"]))
        aimp.append(P)
    fr = [1.0 + f for f in range(n_frames)]
    for i in range(3):
        keys(cam, "location", i, fr, [p[i] for p in pos], cuts)
        keys(aim, "location", i, fr, [p[i] for p in aimp], cuts)
    q = [quat[0]]
    for qq in quat[1:]:
        q.append(-qq if q[-1].dot(qq) < 0 else qq)
    for i in range(4):
        keys(cam, "rotation_quaternion", i, fr, [qq[i] for qq in q], cuts)
    cam_d.lens = lens[0]
    try:
        ad = cam_d.animation_data_create()
        ad.action = bpy.data.actions.new("lens_act")
        for f, L in zip(fr, lens):
            cam_d.lens = L
            cam_d.keyframe_insert("lens", frame=f)
        for fc in (ad.action.fcurves if hasattr(ad.action, "fcurves") else []):
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'
    except Exception:
        pass
    cam_d.sensor_width = 36.0
    cam_d.dof.focus_object = aim
    cam_d.dof.aperture_fstop = 5.6
    return cam


def render_settings(sc, P, opt):
    sc.render.engine = 'CYCLES'
    cy = sc.cycles
    device = 'CPU'
    if opt.device in ("auto", "gpu"):
        try:
            prefs = bpy.context.preferences.addons["cycles"].preferences
            for dt in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'METAL'):
                try:
                    prefs.compute_device_type = dt
                except TypeError:
                    continue
                try:
                    prefs.refresh_devices()
                except Exception:
                    prefs.get_devices()
                devs = [d for d in prefs.devices if d.type == dt]
                if devs:
                    for d in prefs.devices:
                        d.use = d.type == dt
                    device = dt
                    break
        except Exception as e:
            print("GPU setup failed:", e)
    cy.device = 'GPU' if device != 'CPU' else 'CPU'
    print("render device:", device)
    cy.samples = P["samples"]
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = P["noise"]
    cy.use_denoising = True
    try:
        cy.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    cy.max_bounces = P["bounces"]
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    sc.camera.data.dof.use_dof = P["dof"]
    sc.render.resolution_x, sc.render.resolution_y = P["res"]
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_depth = '16' if P["png16"] else '8'
    for vt in ('AgX', 'Filmic'):
        try:
            sc.view_settings.view_transform = vt
            break
        except TypeError:
            continue
    for look in ('AgX - Medium High Contrast', 'Medium High Contrast', 'None'):
        try:
            sc.view_settings.look = look
            break
        except TypeError:
            continue


def main():
    opt = args()
    scene_d, tr = load()
    t0 = time.time()
    sc = build(scene_d, tr, opt)
    print(f"scene built in {time.time() - t0:.1f} s: {len(bpy.data.objects)} objects")
    out = os.path.join(opt.out, f"frames_{opt.preset}")
    os.makedirs(out, exist_ok=True)
    if opt.save_blend:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(opt.out, f"cyclocopter_v21_1_{opt.preset}.blend"))
    start = opt.start or sc.frame_start
    end = opt.end or sc.frame_end
    done = 0
    tr0 = time.time()
    todo = list(range(start, end + 1, opt.every))
    for f in todo:
        path = os.path.join(out, f"f_{f:05d}.png")
        if os.path.exists(path) and os.path.getsize(path) > 0:
            continue
        sc.frame_set(f)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        done += 1
        el = time.time() - tr0
        left = len([g for g in todo if g > f])
        print(f"frame {f} done ({el / done:.1f} s/frame, about {el / done * left / 3600:.2f} h left)", flush=True)
    print("all frames in", out)


if __name__ == "__main__":
    main()
