# limb directions of a real walk / idle / sit, sampled from the rigged CC-BY man
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from common import *
reset(); bpy.ops.import_scene.gltf(filepath=f'{SRC}/caac59c9.glb'); A = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); sc = bpy.context.scene
def bone(rx): return next(b for b in A.pose.bones if re.match(rx + r'_\d+$', b.name))
S = {k: bone(v) for k, v in dict(hips='Hips', spine='Spine', chest='Chest', neck='Neck', head='Head', uL='Upper_Arm_L', lL='Lower_Arm_L', hL='hand_L', mL='Middle_L', uR='Upper_Arm_R', lR='Lower_Arm_R', hR='hand_R', mR='Middle_R', tL='Upper_Leg_L', kL='Lower_Leg_L', fL='Foot_L', tR='Upper_Leg_R', kR='Lower_Leg_R', fR='Foot_R').items()}
toe = {s: next((b for b in A.pose.bones if re.match(r'(Toe|toe|Foot_1|Ball)\w*_' + s, b.name)), None) for s in 'LR'}; print({k: b.name for k, b in S.items()}, toe)
out = {}
for clip, n in (('man_walk_in_place', 16), ('man_idle', 8), ('man_sitting', 1), ('man_sit_idle', 1)):
    act = next(a for a in bpy.data.actions if a.name.endswith(clip) or clip + '_' in a.name or clip in a.name); A.animation_data_create(); A.animation_data.action = act
    try: A.animation_data.action_slot = act.slots[0]
    except Exception as e: print(e)
    f0, f1 = act.frame_range; fr = []
    for i in range(n):
        f = f0 + (f1 - f0) * i / n; sc.frame_set(int(f), subframe=f - int(f)); bpy.context.view_layer.update(); W = {k: A.matrix_world @ b.head for k, b in S.items()}
        for s in 'LR': W['t' + s + 'oe'] = A.matrix_world @ (toe[s].head if toe[s] else S['f' + s].tail)
        fr.append({k: [round(x, 4) for x in v] for k, v in W.items()})
    out[clip] = fr; print(clip, act.name, (f0, f1), {k: fr[0][k] for k in ('hips', 'head', 'uL', 'lL', 'hL', 'kL', 'fL', 'tLoe')})
json.dump(out, open(f'{OUT}/mocap.json', 'w'))
