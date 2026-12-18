"""3D動画(箱キャラ)の共通部品。3d-video-semi-auto スキルで使う。
箱を積んで作るローポリ(ボクセル風)のキャラ・箱・光・カメラ・動き。キャラは -Y を向く。
場面(部屋・お店)と小物は sets.py、カットを書き出す入口は run_shot.py、まとめて回すのは render3d.py。
"""
import math

import bmesh
import bpy
from mathutils import Vector

MATS = {}


def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1.0]


def mat(hexcol, rough=0.95, emit=0.0):
    key_ = (hexcol, rough, emit)
    if key_ in MATS:
        return MATS[key_]
    m = bpy.data.materials.new("m_" + hexcol.lstrip("#") + ("_e" if emit else ""))
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(hexcol)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.15
    if emit:
        b.inputs["Emission Color"].default_value = srgb(hexcol)
        b.inputs["Emission Strength"].default_value = emit
    MATS[key_] = m
    return m


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    o.empty_display_size = 0.1
    o.location = loc
    bpy.context.scene.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


def box(name, size, loc, col, parent=None, pivot=(0, 0, 0), bevel=0.012, rot=None, rough=0.95, emit=0.0):
    """size=(x,y,z)。pivot は箱の中心から見た原点の位置(-0.5〜0.5、例: 上の面の中心=(0,0,0.5))。
    loc は親から見た原点の位置。"""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    off = Vector((-pivot[0] * size[0], -pivot[1] * size[1], -pivot[2] * size[2]))
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])) + off
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.location = loc
    if rot:
        o.rotation_euler = [math.radians(a) for a in rot]
    me.materials.append(mat(col, rough, emit) if isinstance(col, str) else col)
    bpy.context.scene.collection.objects.link(o)
    if parent:
        o.parent = parent
    if bevel and min(size) > bevel * 3:
        md = o.modifiers.new("bevel", "BEVEL")
        md.width = bevel
        md.segments = 2
    return o


def cyl(name, radius, depth, loc, col, parent=None, verts=12, rot=None, emit=0.0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=radius, radius2=radius, depth=depth)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.location = loc
    if rot:
        o.rotation_euler = [math.radians(a) for a in rot]
    me.materials.append(mat(col, emit=emit))
    bpy.context.scene.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


BLOB_SHADOW = False


def shadow_mat():
    m = bpy.data.materials.get("blob_shadow")
    if m:
        return m
    m = bpy.data.materials.new("blob_shadow")
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.05, 0.03, 0.02, 1)
    bsdf.inputs["Alpha"].default_value = 0.22
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.0
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        m.blend_method = "BLEND"
    return m


# ---------------------------------------------------------------- キャラ

SKIN = "#F2CFA9"

TANAKA = dict(  # 主人公 田中さん(60歳)
    hair="#A39A92", hair_dark="#8C837B", top="#EE8B7A", inner="#FBF6EC", pants="#3F4A6B",
    shoes="#8A6A4F", glasses="#5A4634", cheek="#F2A79B", mouth="#B5574F", style="bob",
)
TANAKA_WORK = dict(TANAKA, apron="#FF9F4D")
TENCHO = dict(  # 店長(パン屋)
    hair="#4A4038", hair_dark="#342C27", top="#FBF6EC", inner=None, pants="#4B4038",
    shoes="#2B2522", glasses=None, cheek="#F0B39E", mouth="#8E4A40", style="short",
    apron="#3E7F5E",
)
TENCHO_SUPER = dict(TENCHO, top="#DDE8F3", apron="#2F6FB0")  # 店長(スーパー)


def character(name, look, loc=(0, 0, 0), yaw=0.0):
    """箱キャラを作る。戻り値は部品の辞書(root/body/head/arm_l/arm_r/leg_l/leg_r/mouth/apron)。
    足の裏が root の z=0。身長は約1.27。arm_r は本人の右手(-x 側)。"""
    P = {}
    root = empty(name, loc)
    root.rotation_euler = (0, 0, math.radians(yaw))
    P["root"] = root
    if BLOB_SHADOW:  # 足もとの丸い影(本物の影の計算は重いので、うすい黒の円で代用)
        sh = cyl(f"{name}_blob", 0.36, 0.004, (0, 0.02, 0.006), "#000000", root, verts=20)
        sh.scale = (1.0, 0.82, 1.0)
        sh.data.materials[0] = shadow_mat()
    HIP = 0.34
    skin = look.get("skin", SKIN)
    for side, x in (("l", 0.095), ("r", -0.095)):
        leg = box(f"{name}_leg_{side}", (0.16, 0.18, 0.27), (x, 0, HIP), look["pants"], root, pivot=(0, 0, 0.5))
        box(f"{name}_shoe_{side}", (0.17, 0.22, 0.08), (0, -0.02, -0.26), look["shoes"], leg, pivot=(0, 0, 0.5))
        P["leg_" + side] = leg
    body = box(f"{name}_body", (0.42, 0.25, 0.44), (0, 0, HIP - 0.01), look["top"], root, pivot=(0, 0, -0.5))
    P["body"] = body
    if look.get("inner"):
        box(f"{name}_inner", (0.11, 0.02, 0.36), (0, -0.12, 0.08), look["inner"], body, pivot=(0, 0, -0.5), bevel=0)
    P["apron"] = None
    if look.get("apron"):
        ap = empty(f"{name}_apron", (0, 0, 0.2), body)
        box(f"{name}_apron_f", (0.36, 0.03, 0.40), (0, -0.135, -0.2), look["apron"], ap, pivot=(0, 0, -0.5), bevel=0)
        box(f"{name}_apron_w", (0.45, 0.28, 0.06), (0, 0, -0.06), look["apron"], ap, pivot=(0, 0, -0.5), bevel=0)
        box(f"{name}_apron_p", (0.14, 0.035, 0.10), (0, -0.14, -0.17), "#FFFFFF", ap, pivot=(0, 0, -0.5), bevel=0)
        P["apron"] = ap
    for side, x in (("l", 0.27), ("r", -0.27)):
        arm = box(f"{name}_arm_{side}", (0.12, 0.15, 0.30), (x, 0, 0.42), look["top"], body, pivot=(0, 0, 0.5))
        box(f"{name}_hand_{side}", (0.11, 0.14, 0.10), (0, 0, -0.29), skin, arm, pivot=(0, 0, 0.5))
        P["arm_" + side] = arm
    head = box(f"{name}_head", (0.50, 0.50, 0.48), (0, 0, 0.42), skin, body, pivot=(0, 0, -0.5), bevel=0.02)
    P["head"] = head
    F = -0.25
    hc, hd = look["hair"], look["hair_dark"]
    st = look["style"]
    if st in ("bob", "long"):
        box(f"{name}_hair_top", (0.56, 0.56, 0.15), (0, 0.01, 0.36), hc, head, pivot=(0, 0, -0.5), bevel=0.02)
        bh = 0.44 if st == "bob" else 0.60
        box(f"{name}_hair_back", (0.56, 0.14, bh), (0, 0.22, 0.50 - bh), hc, head, pivot=(0, 0, -0.5), bevel=0.02)
        sh = 0.34 if st == "bob" else 0.50
        for sx in (0.255, -0.255):
            box(f"{name}_hair_side", (0.06, 0.34, sh), (sx, 0.06, 0.46 - sh), hc, head, pivot=(0, 0, -0.5), bevel=0.015)
        box(f"{name}_bang_a", (0.34, 0.05, 0.11), (-0.11, F - 0.01, 0.34), hc, head, pivot=(0, 0, -0.5), bevel=0.012)
        box(f"{name}_bang_b", (0.22, 0.05, 0.07), (0.17, F - 0.01, 0.38), hd, head, pivot=(0, 0, -0.5), bevel=0.012)
    else:
        box(f"{name}_hair_top", (0.54, 0.54, 0.13), (0, 0.01, 0.38), hc, head, pivot=(0, 0, -0.5), bevel=0.02)
        box(f"{name}_hair_back", (0.54, 0.12, 0.30), (0, 0.22, 0.20), hc, head, pivot=(0, 0, -0.5), bevel=0.02)
        box(f"{name}_bang", (0.50, 0.04, 0.06), (0, F - 0.005, 0.40), hc, head, pivot=(0, 0, -0.5), bevel=0)
        if st == "bun":
            box(f"{name}_bun", (0.22, 0.22, 0.20), (0, 0.16, 0.50), hc, head, pivot=(0, 0, -0.5), bevel=0.03)
    f = F - 0.004
    for sx in (0.115, -0.115):
        box(f"{name}_eye", (0.05, 0.012, 0.075), (sx, f, 0.215), "#2A2422", head, bevel=0)
        box(f"{name}_brow", (0.085, 0.012, 0.018), (sx, f, 0.30), hd, head, bevel=0)
        box(f"{name}_cheek", (0.075, 0.012, 0.04), (sx * 1.55, f, 0.135), look["cheek"], head, bevel=0)
    P["mouth"] = box(f"{name}_mouth", (0.10, 0.012, 0.028), (0, f, 0.114), look["mouth"], head, bevel=0, pivot=(0, 0, 0.5))
    for sx in (0.062, -0.062):  # 口の端を少し上げる
        box(f"{name}_mouth_c", (0.026, 0.012, 0.026), (sx, f, 0.118), look["mouth"], head, bevel=0)
    if look.get("glasses"):
        g = look["glasses"]
        gy = F - 0.02
        for sx in (0.115, -0.115):
            w, h, t = 0.15, 0.125, 0.016
            box(f"{name}_gl_t", (w, 0.02, t), (sx, gy, 0.215 + h / 2), g, head, bevel=0)
            box(f"{name}_gl_b", (w, 0.02, t), (sx, gy, 0.215 - h / 2), g, head, bevel=0)
            box(f"{name}_gl_l", (t, 0.02, h + t), (sx - w / 2, gy, 0.215), g, head, bevel=0)
            box(f"{name}_gl_r", (t, 0.02, h + t), (sx + w / 2, gy, 0.215), g, head, bevel=0)
        box(f"{name}_gl_br", (0.08, 0.02, 0.016), (0, gy, 0.235), g, head, bevel=0)
    return P


def rot(o, x=0.0, y=0.0, z=0.0):
    o.rotation_euler = (math.radians(x), math.radians(y), math.radians(z))


# ---------------------------------------------------------------- 画作り

def setup_render(w=1080, h=1920, samples=48, world="#DCE6F0", world_strength=0.6, raytrace=True):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    ee = sc.eevee
    ee.taa_render_samples = samples
    for k, v in (("use_shadows", True), ("use_raytracing", raytrace), ("use_gtao", True)):
        try:
            setattr(ee, k, v)
        except Exception:
            pass
    try:
        ee.ray_tracing_options.resolution_scale = "2"
        ee.fast_gi_method = "GLOBAL_ILLUMINATION"
    except Exception:
        pass
    wd = bpy.data.worlds.new("world")
    wd.use_nodes = True
    bg = wd.node_tree.nodes["Background"]
    bg.inputs[0].default_value = srgb(world)
    bg.inputs[1].default_value = world_strength
    sc.world = wd
    return sc


def sun(rot_deg=(52, 0, -32), strength=2.3, col="#FFF3E0", angle=14):
    ld = bpy.data.lights.new("sun", "SUN")
    ld.energy = strength
    ld.color = srgb(col)[:3]
    ld.angle = math.radians(angle)
    o = bpy.data.objects.new("sun", ld)
    o.rotation_euler = [math.radians(a) for a in rot_deg]
    bpy.context.scene.collection.objects.link(o)
    return o


def area(loc, target, size=2.0, strength=120, col="#FFFFFF"):
    ld = bpy.data.lights.new("area", "AREA")
    ld.energy = strength
    ld.size = size
    ld.color = srgb(col)[:3]
    o = bpy.data.objects.new("area", ld)
    o.location = loc
    bpy.context.scene.collection.objects.link(o)
    look_at(o, target)
    return o


def look_at(o, target):
    d = Vector(target) - Vector(o.location)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def camera(loc, target, lens=50, ortho=None):
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    if ortho:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho
    o = bpy.data.objects.new("cam", cd)
    o.location = loc
    bpy.context.scene.collection.objects.link(o)
    look_at(o, target)
    bpy.context.scene.camera = o
    return o


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("RENDERED", path)


# ---------------------------------------------------------------- 動き

def key(o, f, loc=None, rot=None, scale=None):
    """フレーム f にキーを打つ。rot は度。"""
    if loc is not None:
        o.location = loc
        o.keyframe_insert("location", frame=f)
    if rot is not None:
        o.rotation_euler = [math.radians(a) for a in rot]
        o.keyframe_insert("rotation_euler", frame=f)
    if scale is not None:
        o.scale = scale if isinstance(scale, (tuple, list)) else (scale, scale, scale)
        o.keyframe_insert("scale", frame=f)


def _interp(o, mode):
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = mode


def cam_move(cam, f0, f1, loc0, tgt0, loc1, tgt1):
    """カメラを f0→f1 で一定の速さで動かす。"""
    for f, loc, tgt in ((f0, loc0, tgt0), (f1, loc1, tgt1)):
        cam.location = loc
        look_at(cam, tgt)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    _interp(cam, "LINEAR")


def talk(P, f0, f1, step=3):
    """口をぱくぱくさせる(f0〜f1)。"""
    m = P["mouth"]
    key(m, max(1, f0 - 1), scale=(1, 1, 1))
    f, i = f0, 0
    while f < f1:
        key(m, f, scale=(1, 1, 2.8 if i % 2 == 0 else 1.0))
        f += step
        i += 1
    key(m, f1, scale=(1, 1, 1))
    _interp(m, "CONSTANT")


def deg(o):
    return [math.degrees(a) for a in o.rotation_euler]


def nod(P, f0, n=2, amp=12, period=10):
    h = P["head"]
    b = deg(h)
    for i in range(n):
        key(h, f0 + i * period, rot=b)
        key(h, f0 + i * period + period // 2, rot=(b[0] + amp, b[1], b[2]))
    key(h, f0 + n * period, rot=b)


def hop(P, f0, h=0.12, period=10, n=1):
    r = P["root"]
    x, y, z = r.location
    for i in range(n):
        key(r, f0 + i * period, loc=(x, y, z))
        key(r, f0 + i * period + period // 2, loc=(x, y, z + h))
    key(r, f0 + n * period, loc=(x, y, z))


def sway(o, f0, f1, axis=2, amp=4, period=40):
    """ゆっくり左右にゆれる(生きている感じを出す)。"""
    b = deg(o)
    f, i = f0, 0
    while f <= f1 + period:
        r = list(b)
        r[axis] = b[axis] + (amp if i % 2 == 0 else -amp)
        key(o, f, rot=r)
        f += period // 2
        i += 1


def render_anim(outdir, f0, f1, still=None):
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = f0, f1
    sc.render.fps = 30
    if still is not None:
        sc.frame_set(still)
        sc.render.filepath = outdir
        bpy.ops.render.render(write_still=True)
        print("RENDERED", outdir)
        return
    sc.render.use_overwrite = False  # 途中で止まっても続きから
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 93
    sc.render.filepath = outdir.rstrip("/\\") + "/f_"
    bpy.ops.render.render(animation=True)
    print("RENDERED_ANIM", outdir)


# ---------------------------------------------------------------- 速くする

def _has_anim(o):
    return bool(o.animation_data and o.animation_data.action)


def join_static():
    """動かない物(キーが1つも無い木)を1つのメッシュにまとめる。物の数が多いと1コマごとの準備が重いので。"""
    sc = bpy.context.scene
    tops = [o for o in sc.objects if o.parent is None]
    statics = []
    for t in tops:
        tree = [t] + list(t.children_recursive)
        if any(_has_anim(o) for o in tree):
            continue
        if any(o.type in ("CAMERA", "LIGHT") for o in tree):
            continue
        statics.append(tree)
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    mats = []
    n = 0
    for tree in statics:
        for o in tree:
            if o.type != "MESH":
                continue
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            m = o.data.materials[0] if o.data.materials else None
            if m not in mats:
                mats.append(m)
            idx = mats.index(m)
            tmp = bmesh.new()
            tmp.from_mesh(me)
            tmp.transform(o.matrix_world)
            for f in tmp.faces:
                f.material_index = idx
            tm = bpy.data.meshes.new("tmp")
            tmp.to_mesh(tm)
            tmp.free()
            bm.from_mesh(tm)
            bpy.data.meshes.remove(tm)
            ev.to_mesh_clear()
            n += 1
    me = bpy.data.meshes.new("static_all")
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    for tree in statics:
        for o in reversed(tree):
            bpy.data.objects.remove(o, do_unlink=True)
    ob = bpy.data.objects.new("static_all", me)
    sc.collection.objects.link(ob)
    print("JOINED", n, "objects ->", len(me.polygons), "faces; left", len(sc.objects), "objects")


def bake_modifiers():
    """動く物のベベルも形に焼きこむ(1コマごとの計算を減らす)。"""
    dg = bpy.context.evaluated_depsgraph_get()
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and o.modifiers:
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            o.modifiers.clear()
            o.data = me


def set_shadow(mode):
    """影の計算。"0"=なし(いちばん軽い。足もとの丸い影 BLOB_SHADOW と組で使う)/"sun"=太陽だけ/"1"=全部。
    内蔵GPUのPCでは影が1コマ約2秒かかる。"""
    sc = bpy.context.scene
    if mode == "sun":
        for o in sc.objects:
            if o.type == "LIGHT" and o.data.type != "SUN":
                o.data.use_shadow = False
    elif mode == "0":
        sc.eevee.use_shadows = False
        for o in sc.objects:
            if o.type == "LIGHT":
                o.data.use_shadow = False
