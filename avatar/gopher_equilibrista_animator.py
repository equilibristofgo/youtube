#!/usr/bin/env python3
"""
Gopher Equilibrista v4 (Equilibrist of Go)
- Chaleco de equilibrista completo con escote en V crema y solapas (ya no parece fajin),
  manteniendo el cuello y la boca 100% despejados.
- Brazos de siguiente nivel: malla continua sin costuras en codo/muneca, deformados por
  Armature real de Blender (UpperArm -> ForeArm -> Hand) con skinning suave.
- Diccion real por fonemas con Rhubarb Lip Sync (Preston Blair X/A/B/C/D/E/F/G/H).
- Exporta .blend editable, frames RGBA transparentes (MP4/WebM) y STL 100% watertight.
"""
import argparse
import json
import math
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

OUT_DIR = Path("/home/jose/workspace/sandbox/3d/animacion2d/output_gopher")
RHUBARB_BIN = Path("/mnt/registry-data/general-backup/venvs/rhubarb/rhubarb")


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument(
        "--wav",
        type=str,
        default="/home/jose/workspace/equilibristofgo/youtube/06-post/audio/wav/s01_jose_bienvenida.wav",
    )
    p.add_argument("--out-dir", type=str, default=str(Path(__file__).resolve().parent / "output"))
    p.add_argument("--name", type=str, default="gopher_equilibrista")
    p.add_argument("--max-sec", type=float, default=8.0)
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--res", type=int, default=512)
    p.add_argument("--transparent", action="store_true")
    p.add_argument("--export-stl", action="store_true")
    p.add_argument("--lipsync-json", type=str, default="")
    return p.parse_args(argv)


def read_wav_rms(wav_path: str, fps: int, max_sec: float):
    with wave.open(wav_path, "rb") as wf:
        sr, nch, sw, nframes = wf.getframerate(), wf.getnchannels(), wf.getsampwidth(), wf.getnframes()
        raw = wf.readframes(min(nframes, int(sr * max_sec)))

    dtype = np.int16 if sw == 2 else np.int32
    samples = np.frombuffer(raw, dtype=dtype).astype(np.float32)
    if nch > 1:
        samples = samples.reshape(-1, nch).mean(axis=1)
    samples /= max(1.0, float(np.max(np.abs(samples))))

    dur = min(max_sec, len(samples) / sr)
    total_frames = max(1, int(round(dur * fps)))
    win = max(1, int(sr / fps))

    amps = [
        float(np.sqrt(np.mean(samples[f * win : (f + 1) * win] ** 2))) if len(samples[f * win : (f + 1) * win]) else 0.0
        for f in range(total_frames)
    ]
    a = np.array(amps, dtype=np.float32)
    p95 = max(0.05, float(np.percentile(a, 95)))
    a = np.clip((a - 0.018) / (p95 - 0.018), 0.0, 1.0)
    if len(a) >= 3:
        a = np.convolve(a, [0.22, 0.56, 0.22], mode="same")
    return a.tolist(), dur


def get_rhubarb_cues(wav_path: str, max_sec: float, fps: int, precomputed_json: str = ""):
    cues = None
    if precomputed_json and Path(precomputed_json).is_file():
        cues = json.loads(Path(precomputed_json).read_text()).get("mouthCues", [])
    elif RHUBARB_BIN.is_file():
        with tempfile.TemporaryDirectory() as td:
            wav16, out_json = Path(td) / "clip.wav", Path(td) / "lipsync.json"
            subprocess.run(
                ["ffmpeg", "-y", "-i", wav_path, "-t", str(max_sec), "-ar", "16000", "-ac", "1", str(wav16)],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
            )
            subprocess.run(
                [str(RHUBARB_BIN), "-r", "phonetic", "-f", "json", "-o", str(out_json), str(wav16)],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
            )
            cues = json.loads(out_json.read_text()).get("mouthCues", [])

    if not cues:
        return None
    nframes = max(1, int(round(max_sec * fps)))
    per_frame = ["X"] * nframes
    for cue in cues:
        for f in range(max(0, int(round(cue["start"] * fps))), min(nframes, int(round(cue["end"] * fps)))):
            per_frame[f] = cue["value"]
    return per_frame


VISEME_MAP = {
    "X": (0.042, 0.005, 0.000, 0.00, 0.000, 0.000),
    "A": (0.044, 0.006, 0.002, 0.00, 0.000, 0.000),
    "B": (0.056, 0.018, 0.010, 0.15, 0.000, 0.000),
    "C": (0.066, 0.036, 0.020, 0.55, 0.002, 0.000),
    "D": (0.072, 0.056, 0.032, 0.95, 0.003, 0.000),
    "E": (0.050, 0.038, 0.022, 0.50, 0.001, -0.006),
    "F": (0.056, 0.014, 0.006, 0.05, -0.004, 0.008),
    "G": (0.042, 0.034, 0.020, 0.35, 0.000, -0.009),
    "H": (0.064, 0.030, 0.018, 0.85, 0.002, 0.000),
}


def make_toon_mat(name: str, rgba, emit_fac: float = 0.74, emit_strength: float = 1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
    diff.inputs["Color"].default_value = rgba
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = rgba
    emit.inputs["Strength"].default_value = emit_strength
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = emit_fac
    nt.links.new(diff.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emit.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def create_capsule_mesh(name: str, rx: float, ry: float, cyl_h: float, cap_h: float, segs: int = 36, rings: int = 12):
    bm = bmesh.new()
    profile = []
    for i in range(rings):
        ang = -math.pi / 2.0 + (math.pi / 2.0) * (i / rings)
        profile.append((math.cos(ang), -cyl_h * 0.5 + math.sin(ang) * cap_h))
    for i in range(3):
        profile.append((1.0, -cyl_h * 0.5 + (i / 2.0) * cyl_h))
    for i in range(1, rings + 1):
        ang = (math.pi / 2.0) * (i / rings)
        profile.append((math.cos(ang), cyl_h * 0.5 + math.sin(ang) * cap_h))

    ring_verts = []
    for r, z in profile:
        if r < 1e-4:
            ring_verts.append([bm.verts.new((0.0, 0.0, z))])
        else:
            ring_verts.append([
                bm.verts.new((math.cos(2.0 * math.pi * s / segs) * r * rx, math.sin(2.0 * math.pi * s / segs) * r * ry, z))
                for s in range(segs)
            ])

    for i in range(len(ring_verts) - 1):
        r0, r1 = ring_verts[i], ring_verts[i + 1]
        if len(r0) == 1 and len(r1) > 1:
            for s in range(segs):
                bm.faces.new((r0[0], r1[(s + 1) % segs], r1[s]))
        elif len(r0) > 1 and len(r1) == 1:
            for s in range(segs):
                bm.faces.new((r0[s], r0[(s + 1) % segs], r1[0]))
        elif len(r0) > 1 and len(r1) > 1:
            for s in range(segs):
                sn = (s + 1) % segs
                bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    for p in mesh.polygons:
        p.use_smooth = True
    return obj


def add_part(prim_fn, name, loc, scale=(1, 1, 1), rot=(0, 0, 0), mat=None, parent=None, smooth=True):
    prim_fn(location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.rotation_euler = rot
    if smooth and obj.type == "MESH":
        bpy.ops.object.shade_smooth()
    if mat is not None:
        obj.data.materials.append(mat)
    if parent is not None:
        obj.parent = parent
    return obj


def _pt_seg_dist(p: Vector, a: Vector, b: Vector) -> float:
    ab = b - a
    d2 = ab.dot(ab)
    if d2 < 1e-8:
        return (p - a).length
    t = max(0.0, min(1.0, (p - a).dot(ab) / d2))
    return (p - (a + ab * t)).length


def build_seamless_rigged_arm(side: str, sx: float, body_ctrl, m_white, m_beige):
    """
    Brazo de siguiente nivel:
    - Malla continua organica (hombro -> codo -> muneca -> palma) sin costuras negras en el codo!
    - Armature real de 3 huesos (UpperArm -> ForeArm -> Hand) con skinning suave.
    - Deditos emparentados al hueso Hand.
    """
    origin = Vector((sx * 0.285, -0.01, 0.545))

    # 1) Armature del brazo (en pose de reposo extendida horizontalmente hacia sx)
    arm_data = bpy.data.armatures.new(f"ArmRigData_{side}")
    arm_obj = bpy.data.objects.new(f"ArmRig_{side}", arm_data)
    arm_obj.location = origin
    arm_obj.parent = body_ctrl
    bpy.context.scene.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    arm_obj.select_set(True)

    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones
    b_upper = eb.new("UpperArm")
    b_upper.head = Vector((0.0, 0.0, 0.0))
    b_upper.tail = Vector((sx * 0.16, 0.0, 0.0))

    b_fore = eb.new("ForeArm")
    b_fore.head = Vector((sx * 0.16, 0.0, 0.0))
    b_fore.tail = Vector((sx * 0.30, 0.0, 0.0))
    b_fore.parent = b_upper
    b_fore.use_connect = True

    b_hand = eb.new("Hand")
    b_hand.head = Vector((sx * 0.30, 0.0, 0.0))
    b_hand.tail = Vector((sx * 0.38, 0.0, 0.0))
    b_hand.parent = b_fore
    b_hand.use_connect = True
    bpy.ops.object.mode_set(mode="OBJECT")

    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"

    # 2) Malla continua del brazo (tubo organico de x = 0.0 hasta x = 0.36 con palma integrada!)
    bm = bmesh.new()
    segs = 24
    stations = [
        (0.00, 0.046, 0.046),
        (0.03, 0.047, 0.047),
        (0.07, 0.044, 0.044),
        (0.11, 0.042, 0.042),
        (0.14, 0.042, 0.042),
        (0.16, 0.043, 0.043),
        (0.18, 0.041, 0.041),
        (0.21, 0.039, 0.039),
        (0.25, 0.036, 0.036),
        (0.285, 0.034, 0.036),
        (0.305, 0.036, 0.045),
        (0.335, 0.034, 0.048),
        (0.360, 0.025, 0.036),
        (0.372, 0.000, 0.000),
    ]
    rings = [[bm.verts.new((-sx * 0.02, 0.0, 0.0))]]
    for tx, ry, rz in stations:
        if ry < 1e-4:
            rings.append([bm.verts.new((sx * tx, 0.0, 0.0))])
        else:
            rings.append([
                bm.verts.new((sx * tx, math.cos(2.0 * math.pi * s / segs) * ry, math.sin(2.0 * math.pi * s / segs) * rz))
                for s in range(segs)
            ])

    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        if len(r0) == 1 and len(r1) > 1:
            for s in range(segs):
                bm.faces.new((r0[0], r1[(s + 1) % segs], r1[s]))
        elif len(r0) > 1 and len(r1) == 1:
            for s in range(segs):
                bm.faces.new((r0[s], r0[(s + 1) % segs], r1[0]))
        elif len(r0) > 1 and len(r1) > 1:
            for s in range(segs):
                sn = (s + 1) % segs
                bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))

    # Integrar pulgar y 3 deditos DIRECTAMENTE en la misma malla del brazo (imposible que se suelten!)
    from mathutils import Matrix
    def add_bm_ellipsoid(center, radii, rot_y=0.0):
        ret = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=1.0)
        mat = Matrix.Translation(center) @ Matrix.Rotation(rot_y, 4, "Y") @ Matrix.Diagonal((radii[0], radii[1], radii[2], 1.0))
        bmesh.ops.transform(bm, matrix=mat, verts=ret["verts"])

    add_bm_ellipsoid((sx * 0.340, -0.010, 0.044), (0.019, 0.016, 0.028), rot_y=-sx * 0.42)
    for dz, ang in [(0.023, 0.22), (0.0, 0.0), (-0.023, -0.22)]:
        add_bm_ellipsoid((sx * 0.378, -0.004, dz), (0.027, 0.015, 0.015), rot_y=-sx * ang)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    arm_mesh = bpy.data.meshes.new(f"SeamlessArmMesh_{side}")
    bm.to_mesh(arm_mesh)
    bm.free()
    arm_mesh_obj = bpy.data.objects.new(f"SeamlessArm_{side}", arm_mesh)
    bpy.context.scene.collection.objects.link(arm_mesh_obj)
    for p in arm_mesh.polygons:
        p.use_smooth = True
    arm_mesh_obj.data.materials.append(m_beige)

    # Vincular malla continua al Armature con pesos suaves a lo largo de X
    arm_mesh_obj.parent = arm_obj
    mod = arm_mesh_obj.modifiers.new(name="Armature", type="ARMATURE")
    mod.object = arm_obj
    mod.use_deform_preserve_volume = True

    vg_u = arm_mesh_obj.vertex_groups.new(name="UpperArm")
    vg_f = arm_mesh_obj.vertex_groups.new(name="ForeArm")
    vg_h = arm_mesh_obj.vertex_groups.new(name="Hand")

    for v in arm_mesh.vertices:
        x = v.co.x * sx
        if x <= 0.12:
            wu, wf, wh = 1.0, 0.0, 0.0
        elif x < 0.20:
            t = (x - 0.12) / 0.08
            s = t * t * (3.0 - 2.0 * t)
            wu, wf, wh = 1.0 - s, s, 0.0
        elif x <= 0.27:
            wu, wf, wh = 0.0, 1.0, 0.0
        elif x < 0.31:
            t = (x - 0.27) / 0.04
            s = t * t * (3.0 - 2.0 * t)
            wu, wf, wh = 0.0, 1.0 - s, s
        else:
            wu, wf, wh = 0.0, 0.0, 1.0
        if wu > 0:
            vg_u.add([v.index], wu, "REPLACE")
        if wf > 0:
            vg_f.add([v.index], wf, "REPLACE")
        if wh > 0:
            vg_h.add([v.index], wh, "REPLACE")

    # 3) Manga blanca abullonada fija en el hombro del torso (siempre encajada en el chaleco!)
    add_part(
        bpy.ops.mesh.primitive_uv_sphere_add,
        f"Sleeve_{side}",
        (origin.x + sx * 0.025, origin.y, origin.z),
        (0.088, 0.084, 0.082),
        mat=m_white,
        parent=body_ctrl,
    )

    return arm_obj


def build_equilibrist_gopher():
    m_cyan = make_toon_mat("GopherCyan", (0.04, 0.72, 0.89, 1.0), 0.75, 1.02)
    m_white = make_toon_mat("GopherWhite", (1.0, 1.0, 1.0, 1.0), 0.85, 1.02)
    m_cream = make_toon_mat("ShirtCream", (0.99, 0.96, 0.88, 1.0), 0.82, 1.02)
    m_black = make_toon_mat("GopherBlack", (0.04, 0.05, 0.08, 1.0), 0.92, 0.95)
    m_beige = make_toon_mat("GopherBeige", (0.98, 0.80, 0.55, 1.0), 0.74, 1.0)
    m_lip = make_toon_mat("GopherLip", (0.86, 0.55, 0.42, 1.0), 0.74, 0.98)
    m_mouth = make_toon_mat("GopherMouth", (0.56, 0.06, 0.14, 1.0), 0.88, 0.95)
    m_tongue = make_toon_mat("GopherTongue", (0.97, 0.34, 0.44, 1.0), 0.85, 1.0)
    m_hat = make_toon_mat("HatNavy", (0.12, 0.16, 0.30, 1.0), 0.72, 0.95)
    m_red = make_toon_mat("CircusRed", (0.92, 0.13, 0.19, 1.0), 0.76, 1.02)
    m_blue = make_toon_mat("CircusBlue", (0.06, 0.44, 0.78, 1.0), 0.76, 1.02)
    m_navy = make_toon_mat("LapelNavy", (0.08, 0.24, 0.48, 1.0), 0.74, 0.98)
    m_gold = make_toon_mat("CircusGold", (1.0, 0.82, 0.16, 1.0), 0.85, 1.08)

    root = bpy.data.objects.new("GopherRoot", None)
    bpy.context.scene.collection.objects.link(root)

    body_ctrl = bpy.data.objects.new("BodyCtrl", None)
    body_ctrl.parent = root
    bpy.context.scene.collection.objects.link(body_ctrl)

    # 1) Cuerpo capsula continuo y estilizado (Z = 0.06 .. 1.14)
    body = create_capsule_mesh("GopherBody", rx=0.335, ry=0.278, cyl_h=0.60, cap_h=0.24)
    body.location = (0.0, 0.0, 0.60)
    body.data.materials.append(m_cyan)
    body.parent = body_ctrl

    # 2) CHALECO DE EQUILIBRISTA REAL (mas alto: Z=0.24..0.60, escote en V crema + solapas!)
    vest = create_capsule_mesh("VestRed", rx=0.348, ry=0.290, cyl_h=0.30, cap_h=0.05)
    vest.location = (0.0, 0.0, 0.43)
    vest.data.materials.append(m_red)
    vest.parent = body_ctrl

    # Pechera azul central del chaleco (en forma de chaleco abierto arriba)
    add_part(bpy.ops.mesh.primitive_cube_add, "VestBlueFront", (0, -0.274, 0.39), (0.130, 0.044, 0.145), mat=m_blue, parent=body_ctrl, smooth=False)

    # Camisa crema en escote V (invertido: plano arriba en Z=0.565, punta hacia abajo dentro del chaleco!)
    bm_v = bmesh.new()
    verts_v = [
        bm_v.verts.new((-0.095, -0.295, 0.568)),
        bm_v.verts.new((0.095, -0.295, 0.568)),
        bm_v.verts.new((0.0, -0.298, 0.480)),
        bm_v.verts.new((-0.095, -0.255, 0.568)),
        bm_v.verts.new((0.095, -0.255, 0.568)),
        bm_v.verts.new((0.0, -0.255, 0.480)),
    ]
    bm_v.faces.new((verts_v[0], verts_v[1], verts_v[2]))
    bm_v.faces.new((verts_v[5], verts_v[4], verts_v[3]))
    bm_v.faces.new((verts_v[0], verts_v[3], verts_v[4], verts_v[1]))
    bm_v.faces.new((verts_v[1], verts_v[4], verts_v[5], verts_v[2]))
    bm_v.faces.new((verts_v[2], verts_v[5], verts_v[3], verts_v[0]))
    bmesh.ops.recalc_face_normals(bm_v, faces=bm_v.faces)
    mv = bpy.data.meshes.new("ShirtVMesh")
    bm_v.to_mesh(mv)
    bm_v.free()
    shirt_v = bpy.data.objects.new("ShirtV", mv)
    bpy.context.scene.collection.objects.link(shirt_v)
    shirt_v.data.materials.append(m_cream)
    shirt_v.parent = body_ctrl

    # Solapas azul marino en V limpias bordeando el escote
    for side, sx in (("L", -1.0), ("R", 1.0)):
        add_part(
            bpy.ops.mesh.primitive_cube_add,
            f"Lapel_{side}",
            (sx * 0.098, -0.286, 0.535),
            (0.036, 0.020, 0.072),
            rot=(0.0, sx * math.radians(32.0), 0.0),
            mat=m_navy,
            parent=body_ctrl,
            smooth=False,
        )

    # Pajarita roja bien definida y destacada al frente del escote crema
    add_part(bpy.ops.mesh.primitive_uv_sphere_add, "BowCenter", (0.0, -0.328, 0.556), (0.020, 0.015, 0.019), mat=m_red, parent=body_ctrl)
    for side, sx in (("L", -1.0), ("R", 1.0)):
        add_part(
            bpy.ops.mesh.primitive_cone_add,
            f"BowWing_{side}",
            (sx * 0.036, -0.324, 0.556),
            (0.028, 0.016, 0.034),
            rot=(0.0, sx * math.radians(90.0), 0.0),
            mat=m_red,
            parent=body_ctrl,
            smooth=False,
        )

    for zbtn in (0.47, 0.39, 0.31):
        add_part(bpy.ops.mesh.primitive_uv_sphere_add, f"Btn_{zbtn:.2f}", (0.0, -0.326, zbtn), (0.020, 0.014, 0.020), mat=m_gold, parent=body_ctrl)

    # Lentejuelas doradas repartidas por los laterales rojos del chaleco
    for idx, sc in enumerate([
        (-0.22, -0.252, 0.51), (-0.26, -0.212, 0.43), (-0.20, -0.268, 0.35), (-0.25, -0.220, 0.31),
        (0.22, -0.252, 0.51), (0.26, -0.212, 0.43), (0.20, -0.268, 0.35), (0.25, -0.220, 0.31),
    ]):
        add_part(bpy.ops.mesh.primitive_uv_sphere_add, f"Sequin_{idx}", sc, (0.014, 0.012, 0.014), mat=m_gold, parent=body_ctrl)

    # 3) Orejas
    for side, sx in (("L", -1.0), ("R", 1.0)):
        add_part(bpy.ops.mesh.primitive_uv_sphere_add, f"Ear_{side}", (sx * 0.28, 0.0, 1.04), (0.092, 0.058, 0.092), mat=m_cyan, parent=body_ctrl)
        add_part(bpy.ops.mesh.primitive_uv_sphere_add, f"EarIn_{side}", (sx * 0.28, -0.044, 1.04), (0.046, 0.026, 0.046), mat=m_black, parent=body_ctrl)

    # 4) Ojos + pupilas + PARPADOs visera de 180 grados (cero blanco arriba!) + PESTANAS protagonistas
    no_fs_col = bpy.data.collections.new("NoFreestyle")
    bpy.context.scene.collection.children.link(no_fs_col)

    def build_eyelid_visor(side: str, ex: float):
        piv = bpy.data.objects.new(f"EyelidPivot_{side}", None)
        piv.location = (ex, -0.236, 0.915)
        piv.parent = body_ctrl
        bpy.context.scene.collection.objects.link(piv)

        # Semiesfera REAL de radio uniforme (rx = ry = rz = 0.121 > 0.114) para que al rotar alrededor
        # del eje X nunca se encoja ni deje asomar blanco arriba!
        bm = bmesh.new()
        ret = bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=0.121)
        del_faces = [f for f in bm.faces if f.calc_center_median().z < -0.002]
        bmesh.ops.delete(bm, geom=del_faces, context="FACES")
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(f"EyelidDomeMesh_{side}")
        bm.to_mesh(me)
        bm.free()
        dome = bpy.data.objects.new(f"EyelidDome_{side}", me)
        no_fs_col.objects.link(dome)
        for p in me.polygons:
            p.use_smooth = True
        dome.data.materials.append(m_cyan)
        dome.parent = piv

        # Pestanas oscuras curvas en el borde frontal de la semiesfera (radio 0.123)
        bm_l = bmesh.new()
        l_segs = 16
        lash_r = 0.0095
        prev_ring = None
        for i in range(l_segs + 1):
            al = -math.pi * 0.48 + math.pi * 0.96 * (i / l_segs)
            cx = math.sin(al) * 0.123
            cy = -math.cos(al) * 0.123
            ring = [
                bm_l.verts.new((cx, cy - lash_r * math.cos(a), lash_r * math.sin(a)))
                for a in [2.0 * math.pi * k / 8 for k in range(8)]
            ]
            if prev_ring is not None:
                for k in range(8):
                    kn = (k + 1) % 8
                    bm_l.faces.new((prev_ring[k], prev_ring[kn], ring[kn], ring[k]))
            prev_ring = ring
        bmesh.ops.recalc_face_normals(bm_l, faces=bm_l.faces)
        ml = bpy.data.meshes.new(f"EyelashMesh_{side}")
        bm_l.to_mesh(ml)
        bm_l.free()
        lash = bpy.data.objects.new(f"Eyelash_{side}", ml)
        no_fs_col.objects.link(lash)
        for p in ml.polygons:
            p.use_smooth = True
        lash.data.materials.append(m_black)
        lash.parent = piv

        # Abierto: borde frontal rotado arriba/atras (rot_x = -0.52*pi) oculto dentro de la cabeza
        piv.rotation_euler = (-math.pi * 0.52, 0.0, 0.0)
        return piv

    eyelids, pupils = [], []
    for side, sx in (("L", -1.0), ("R", 1.0)):
        ex = sx * 0.130
        add_part(bpy.ops.mesh.primitive_uv_sphere_add, f"EyeWhite_{side}", (ex, -0.236, 0.915), (0.114, 0.074, 0.114), mat=m_white, parent=body_ctrl)
        pupil_piv = bpy.data.objects.new(f"PupilPivot_{side}", None)
        pupil_piv.location = (ex, -0.236, 0.915)
        pupil_piv.parent = body_ctrl
        bpy.context.scene.collection.objects.link(pupil_piv)
        add_part(bpy.ops.mesh.primitive_uv_sphere_add, f"Pupil_{side}", (0.0, -0.071, 0.0), (0.047, 0.025, 0.047), mat=m_black, parent=pupil_piv)
        add_part(bpy.ops.mesh.primitive_uv_sphere_add, f"Glint_{side}", (0.016, -0.092, 0.020), (0.016, 0.010, 0.016), mat=m_white, parent=pupil_piv)
        pupils.append(pupil_piv)
        eyelids.append(build_eyelid_visor(side, ex))

    # 5) Hocico, nariz, boca con fonemas Rhubarb y dientes (cuello libre de sobra!)
    add_part(bpy.ops.mesh.primitive_uv_sphere_add, "SnoutL", (-0.048, -0.292, 0.795), (0.068, 0.052, 0.045), mat=m_beige, parent=body_ctrl)
    add_part(bpy.ops.mesh.primitive_uv_sphere_add, "SnoutR", (0.048, -0.292, 0.795), (0.068, 0.052, 0.045), mat=m_beige, parent=body_ctrl)
    add_part(bpy.ops.mesh.primitive_uv_sphere_add, "Nose", (0.0, -0.336, 0.824), (0.049, 0.032, 0.029), mat=m_black, parent=body_ctrl)

    mouth_piv = bpy.data.objects.new("MouthCtrl", None)
    mouth_piv.location = (0.0, -0.296, 0.755)
    mouth_piv.parent = body_ctrl
    bpy.context.scene.collection.objects.link(mouth_piv)

    mouth_cav = add_part(bpy.ops.mesh.primitive_uv_sphere_add, "MouthCavity", (0.0, -0.004, -0.014), (0.056, 0.026, 0.016), mat=m_mouth, parent=mouth_piv)
    tongue = add_part(bpy.ops.mesh.primitive_uv_sphere_add, "Tongue", (0.0, -0.018, -0.028), (0.032, 0.016, 0.013), mat=m_tongue, parent=mouth_piv)
    lower_lip = add_part(bpy.ops.mesh.primitive_uv_sphere_add, "LowerLip", (0.0, -0.016, -0.026), (0.054, 0.024, 0.013), mat=m_lip, parent=mouth_piv)

    teeth_piv = bpy.data.objects.new("TeethCtrl", None)
    teeth_piv.location = (0.0, -0.024, -0.002)
    teeth_piv.parent = mouth_piv
    bpy.context.scene.collection.objects.link(teeth_piv)
    for side, sx in (("L", -1.0), ("R", 1.0)):
        add_part(bpy.ops.mesh.primitive_cube_add, f"Tooth_{side}", (sx * 0.021, 0.0, 0.0), (0.018, 0.012, 0.024), mat=m_white, parent=teeth_piv, smooth=False)

    # 6) Chistera inclinada
    hat_piv = bpy.data.objects.new("HatCtrl", None)
    hat_piv.location = (0.12, 0.0, 1.105)
    hat_piv.rotation_euler = (0.0, math.radians(16.0), 0.0)
    hat_piv.parent = body_ctrl
    bpy.context.scene.collection.objects.link(hat_piv)
    add_part(bpy.ops.mesh.primitive_cylinder_add, "HatBrim", (0, 0, 0.01), (0.175, 0.175, 0.015), mat=m_hat, parent=hat_piv)
    add_part(bpy.ops.mesh.primitive_cylinder_add, "HatCrown", (0, 0, 0.11), (0.115, 0.115, 0.102), mat=m_hat, parent=hat_piv)
    add_part(bpy.ops.mesh.primitive_cylinder_add, "HatBand", (0, 0, 0.044), (0.121, 0.121, 0.026), mat=m_red, parent=hat_piv)

    # 7) Brazos organicos continuos con Armature real (cero costuras en codos!)
    arm_l = build_seamless_rigged_arm("L", -1.0, body_ctrl, m_white, m_beige)
    arm_r = build_seamless_rigged_arm("R", 1.0, body_ctrl, m_white, m_beige)

    # 8) Pies emparentados a BodyCtrl
    for side, sx in (("L", -1.0), ("R", 1.0)):
        add_part(bpy.ops.mesh.primitive_uv_sphere_add, f"Foot_{side}", (sx * 0.15, -0.065, 0.06), (0.082, 0.115, 0.058), mat=m_beige, parent=body_ctrl)

    return {
        "root": root,
        "body": body_ctrl,
        "mouth_cav": mouth_cav,
        "tongue": tongue,
        "lower_lip": lower_lip,
        "teeth": teeth_piv,
        "hat": hat_piv,
        "arm_l": arm_l,
        "arm_r": arm_r,
        "eyelids": eyelids,
        "pupils": pupils,
    }


def export_watertight_stl(rig, stl_path: Path, target_height_mm: float = 100.0):
    """Pone una pose natural de pie (brazos ligeramente bajados), evalua deformaciones y exporta STL watertight."""
    # Pose amigable de estanteria para impresion 3D (eje local X sube/baja en plano frontal!)
    rig["arm_l"].pose.bones["UpperArm"].rotation_euler = (-0.55, 0.0, 0.0)
    rig["arm_l"].pose.bones["ForeArm"].rotation_euler = (0.35, 0.0, 0.0)
    rig["arm_r"].pose.bones["UpperArm"].rotation_euler = (-0.55, 0.0, 0.0)
    rig["arm_r"].pose.bones["ForeArm"].rotation_euler = (0.35, 0.0, 0.0)
    bpy.context.view_layer.update()

    depsgraph = bpy.context.evaluated_depsgraph_get()
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.name.startswith(("Eyelid", "Eyelash"))]
    dups = []
    for o in meshes:
        ev = o.evaluated_get(depsgraph)
        me = bpy.data.meshes.new_from_object(ev)
        d = bpy.data.objects.new(o.name + "_stl", me)
        bpy.context.scene.collection.objects.link(d)
        d.matrix_world = ev.matrix_world.copy()
        dups.append(d)

    bpy.ops.object.select_all(action="DESELECT")
    for d in dups:
        d.select_set(True)
    bpy.context.view_layer.objects.active = dups[0]
    bpy.ops.object.join()
    joined = bpy.context.active_object
    joined.name = "GopherPrintTemp"
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    bbox = [joined.matrix_world @ Vector(c) for c in joined.bound_box]
    min_z, max_z = min(v.z for v in bbox), max(v.z for v in bbox)
    scale = target_height_mm / max(1e-5, (max_z - min_z))
    joined.scale = (scale, scale, scale)
    bpy.ops.object.transform_apply(scale=True)

    bbox = [joined.matrix_world @ Vector(c) for c in joined.bound_box]
    cx = 0.5 * (min(v.x for v in bbox) + max(v.x for v in bbox))
    cy = 0.5 * (min(v.y for v in bbox) + max(v.y for v in bbox))
    joined.location = (-cx, -cy, -min(v.z for v in bbox))
    bpy.ops.object.transform_apply(location=True)

    rem = joined.modifiers.new(name="VoxelRemesh", type="REMESH")
    rem.mode = "VOXEL"
    rem.voxel_size = 0.35
    bpy.ops.object.modifier_apply(modifier=rem.name)

    bpy.ops.object.select_all(action="DESELECT")
    joined.select_set(True)
    bpy.ops.wm.stl_export(filepath=str(stl_path), export_selected_objects=True)
    bpy.data.objects.remove(joined, do_unlink=True)
    print(f"[Gopher v4 STL] Exportado watertight -> {stl_path}")


def animate_gopher(rig, amps, cues, fps: int):
    scene = bpy.context.scene
    nframes = len(amps)
    scene.frame_start = 1
    scene.frame_end = nframes
    scene.render.fps = fps

    body = rig["body"]
    mouth_cav = rig["mouth_cav"]
    tongue = rig["tongue"]
    lower_lip = rig["lower_lip"]
    teeth = rig["teeth"]
    hat = rig["hat"]
    pb_l = rig["arm_l"].pose.bones
    pb_r = rig["arm_r"].pose.bones
    eyelids = rig["eyelids"]
    pupils = rig["pupils"]

    def get_mood(t):
        if t < 1.9:
            return "saludo"
        elif t < 4.2:
            return "hablando"
        elif t < 6.4:
            return "girando_codigo"
        return "celebrando"

    blink_centers = [int(t * fps) for t in (1.5, 3.8, 6.2)]
    cur_v = list(VISEME_MAP["X"])

    for i, amp in enumerate(amps):
        f = i + 1
        t = i / float(fps)
        mood = get_mood(t)

        # 1) Diccion real con Rhubarb Lip Sync
        code = cues[i] if (cues and i < len(cues)) else ("D" if amp > 0.6 else ("C" if amp > 0.25 else "X"))
        tgt = VISEME_MAP.get(code, VISEME_MAP["X"])
        cur_v = [cur_v[k] + 0.65 * (tgt[k] - cur_v[k]) for k in range(6)]
        mw, mh, mdrop, tvis, tshift, ltuck = cur_v

        mouth_cav.scale = (mw, 0.026, mh)
        mouth_cav.location = (0.0, -0.004, -0.010 - mdrop * 0.60)
        mouth_cav.keyframe_insert(data_path="scale", frame=f)
        mouth_cav.keyframe_insert(data_path="location", frame=f)

        ts = max(0.001, tvis)
        tongue.scale = (mw * 0.56 * ts, 0.016 * ts, 0.013 * ts)
        tongue.location = (0.0, -0.018, -0.018 - mdrop * 0.80)
        tongue.keyframe_insert(data_path="scale", frame=f)
        tongue.keyframe_insert(data_path="location", frame=f)

        lower_lip.scale = (mw * 0.90, 0.024, 0.013)
        lower_lip.location = (0.0, -0.016 + ltuck, -0.018 - mdrop * 1.12)
        lower_lip.keyframe_insert(data_path="scale", frame=f)
        lower_lip.keyframe_insert(data_path="location", frame=f)

        teeth.location = (0.0, -0.024, -0.002 + tshift)
        teeth.keyframe_insert(data_path="location", frame=f)

        # 2) Respiracion + rebote + giro 3D
        breath = math.sin(t * 2.8) * 0.012
        talk_bounce = amp * 0.024
        jump_z = abs(math.sin(t * 9.0)) * 0.075 if mood == "celebrando" else 0.0
        body.location = (0.0, 0.0, talk_bounce + jump_z)
        body.scale = (1.0 - (breath + talk_bounce * 0.3), 1.0, 1.0 + breath + talk_bounce * 0.45)

        if mood == "saludo":
            tilt_y, turn_z = math.sin(t * 5.0) * 0.06, 0.10
        elif mood == "hablando":
            tilt_y, turn_z = math.sin(t * 2.2) * 0.04, math.sin(t * 1.6) * 0.14
        elif mood == "girando_codigo":
            tf = min(min(1.0, max(0.0, (t - 4.2) / 0.45)), min(1.0, max(0.0, (6.4 - t) / 0.45)))
            tilt_y, turn_z = -0.07 * tf, -0.58 * tf
        else:
            tilt_y, turn_z = math.sin(t * 10.0) * 0.09, math.sin(t * 5.0) * 0.16

        body.rotation_euler = (0.0, tilt_y, turn_z)
        body.keyframe_insert(data_path="location", frame=f)
        body.keyframe_insert(data_path="scale", frame=f)
        body.keyframe_insert(data_path="rotation_euler", frame=f)

        # 3) Sombrero con inercia
        hat.location = (0.12, 0.0, 1.105 + amp * 0.020 + jump_z * 0.55)
        hat.rotation_euler = (0.0, math.radians(16.0) - tilt_y * 0.7, 0.0)
        hat.keyframe_insert(data_path="location", frame=f)
        hat.keyframe_insert(data_path="rotation_euler", frame=f)

        # 4) Brazos continuos con Armature:
        # En huesos horizontales con roll=0, local X sube (+X) o baja (-X) en el plano frontal!
        # Y local Z mueve adelante/atras (hacia camara).
        if mood == "saludo":
            pb_r["UpperArm"].rotation_euler = (0.25, 0.0, 0.15)
            pb_r["ForeArm"].rotation_euler = (1.15 + math.sin(t * 14.0) * 0.30, 0.0, 0.10)
            pb_r["Hand"].rotation_euler = (math.sin(t * 14.0) * 0.25, 0.0, 0.0)
            pb_l["UpperArm"].rotation_euler = (-0.65, 0.0, -0.10)
            pb_l["ForeArm"].rotation_euler = (0.45, 0.0, -0.15)
            pb_l["Hand"].rotation_euler = (0.0, 0.0, 0.0)
        elif mood == "hablando":
            pb_r["UpperArm"].rotation_euler = (-0.45 + amp * 0.25, 0.0, 0.20)
            pb_r["ForeArm"].rotation_euler = (0.85 + amp * 0.30, 0.0, 0.25)
            pb_r["Hand"].rotation_euler = (amp * 0.20, 0.0, 0.0)
            pb_l["UpperArm"].rotation_euler = (-0.45 + amp * 0.20, 0.0, -0.20)
            pb_l["ForeArm"].rotation_euler = (0.85 + amp * 0.25, 0.0, -0.25)
            pb_l["Hand"].rotation_euler = (amp * 0.20, 0.0, 0.0)
        elif mood == "girando_codigo":
            pb_r["UpperArm"].rotation_euler = (0.12, 0.0, 0.15)
            pb_r["ForeArm"].rotation_euler = (0.18 + math.sin(t * 5.0) * 0.08, 0.0, 0.05)
            pb_r["Hand"].rotation_euler = (0.10, 0.0, 0.0)
            pb_l["UpperArm"].rotation_euler = (-0.65, 0.0, -0.10)
            pb_l["ForeArm"].rotation_euler = (0.95, 0.0, -0.25)
            pb_l["Hand"].rotation_euler = (0.0, 0.0, 0.0)
        else:  # celebrando
            pb_r["UpperArm"].rotation_euler = (0.55, 0.0, 0.10)
            pb_r["ForeArm"].rotation_euler = (0.70 + math.sin(t * 12.0) * 0.25, 0.0, 0.08)
            pb_r["Hand"].rotation_euler = (math.sin(t * 12.0) * 0.20, 0.0, 0.0)
            pb_l["UpperArm"].rotation_euler = (0.55, 0.0, -0.10)
            pb_l["ForeArm"].rotation_euler = (0.70 - math.sin(t * 12.0) * 0.25, 0.0, -0.08)
            pb_l["Hand"].rotation_euler = (-math.sin(t * 12.0) * 0.20, 0.0, 0.0)

        for pb in (pb_l["UpperArm"], pb_l["ForeArm"], pb_l["Hand"], pb_r["UpperArm"], pb_r["ForeArm"], pb_r["Hand"]):
            pb.keyframe_insert(data_path="rotation_euler", frame=f)

        # 5) Parpadeo con semiesfera de radio uniforme (0.121):
        # Abierto: rot_x = -0.52*pi (escondido arriba/atras); Cerrado: rot_x = +0.50*pi (100% cian!)
        blink_val = max([0.0] + [1.0 - abs(f - bc) / 3.5 for bc in blink_centers if abs(f - bc) <= 3.5])
        lid_angle = -0.52 * math.pi + blink_val * (1.02 * math.pi)
        for lid_piv in eyelids:
            lid_piv.rotation_euler = (lid_angle, 0.0, 0.0)
            lid_piv.keyframe_insert(data_path="rotation_euler", frame=f)

        # 6) Pupilas
        look_z = -0.35 if mood == "girando_codigo" else math.sin(t * 1.2) * 0.08
        for piv in pupils:
            piv.rotation_euler = (0.0, 0.0, look_z)
            piv.keyframe_insert(data_path="rotation_euler", frame=f)


def setup_render(out_path: Path, res: int, transparent: bool):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 12
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 2
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.film_transparent = transparent
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"

    scene.render.use_freestyle = True
    scene.render.line_thickness = 2.2
    vl = bpy.context.view_layer
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new("GopherOutline")
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_crease = False
    if "NoFreestyle" in bpy.data.collections:
        ls.select_by_collection = True
        ls.collection = bpy.data.collections["NoFreestyle"]
        ls.collection_negation = "EXCLUSIVE"
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new("GopherStyle")
    ls.linestyle.color = (0.06, 0.08, 0.12)
    ls.linestyle.thickness = 2.0

    world = bpy.data.worlds.new("GopherWorld")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.90, 0.96, 0.98, 1.0)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0

    cam_data = bpy.data.cameras.new("Cam2D")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 1.82
    cam = bpy.data.objects.new("Cam2D", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = (0.0, -2.5, 0.67)

    target = bpy.data.objects.new("Target", None)
    target.location = (0.0, 0.0, 0.65)
    scene.collection.objects.link(target)
    track = cam.constraints.new(type="TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    for name, loc, energy, size in [
        ("Key", (1.6, -2.2, 2.2), 185.0, 1.5),
        ("Fill", (-1.8, -1.4, 1.4), 95.0, 2.0),
    ]:
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy
        ld.size = size
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        scene.collection.objects.link(lo)

    if transparent:
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_mode = "RGBA"
        scene.render.filepath = str(out_path / "frame_")
    else:
        scene.render.image_settings.file_format = "FFMPEG"
        scene.render.ffmpeg.format = "MPEG4"
        scene.render.ffmpeg.codec = "H264"
        scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
        scene.render.filepath = str(out_path)


def main():
    args = parse_args()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)

    amps, dur = read_wav_rms(args.wav, args.fps, args.max_sec)
    cues = get_rhubarb_cues(args.wav, dur, args.fps, args.lipsync_json)
    print(f"[Gopher Equilibrista] Audio: {args.wav} | {dur:.2f}s | {len(amps)} frames | Rhubarb={'OK' if cues else 'RMS fallback'}")

    rig = build_equilibrist_gopher()

    if args.export_stl:
        export_watertight_stl(rig, out_dir / f"{args.name}_print.stl", target_height_mm=100.0)

    animate_gopher(rig, amps, cues, args.fps)

    if args.transparent:
        frames_dir = out_dir / f"frames_{args.name}"
        frames_dir.mkdir(parents=True, exist_ok=True)
        setup_render(frames_dir, args.res, transparent=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(out_dir / f"{args.name}.blend"))
        bpy.ops.render.render(animation=True)
    else:
        mp4_silent = out_dir / f"{args.name}_silent.mp4"
        setup_render(mp4_silent, args.res, transparent=False)
        bpy.ops.wm.save_as_mainfile(filepath=str(out_dir / f"{args.name}.blend"))
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
