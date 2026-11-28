
import bpy
from collections import Counter
def verificar(rig_name, obj_name, acts=None, frames=12, tol=0.008, ratio=1.6):
    rig=bpy.data.objects[rig_name]; ob=bpy.data.objects[obj_name]; sc=bpy.context.scene
    acts=acts or ['Mage_Parado','Mage_Correr','Mage_Pulo','Mage_Pulo_Correndo','Mage_Ataque1_Palma','Mage_Ataque2_Costas','Mage_Magia_Mao','Mage_Morte']
    me=ob.data; E=[(e.vertices[0],e.vertices[1]) for e in me.edges]
    rest=[(me.vertices[a].co-me.vertices[b].co).length for a,b in E]
    ad=rig.animation_data; keep=(ad.action, sc.frame_current)
    subs_off=[m for m in ob.modifiers if m.type=='SUBSURF' and m.show_viewport]
    for m in subs_off: m.show_viewport=False
    gn={g.index:g.name for g in ob.vertex_groups}; bones=Counter(); out={}
    for a in acts:
        for pb in rig.pose.bones: pb.location=(0,0,0); pb.rotation_quaternion=(1,0,0,0); pb.rotation_euler=(0,0,0); pb.scale=(1,1,1)
        ad.action=bpy.data.actions[a]; ad.action_slot=ad.action.slots[0]
        f0,f1=[int(x) for x in ad.action.frame_range]; nb=0
        for i in range(frames):
            sc.frame_set(f0+round(i*(f1-f0)/(frames-1)))
            ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=ev.to_mesh()
            for k,(p,q) in enumerate(E):
                L=(m.vertices[p].co-m.vertices[q].co).length; r=rest[k]
                if abs(L-r)>tol and (L/max(r,1e-5)>ratio or r/max(L,1e-5)>ratio):
                    nb+=1; v=me.vertices[p]
                    if v.groups: bones[gn[max(v.groups,key=lambda g:g.weight).group]]+=1
            ev.to_mesh_clear()
        out[a]=nb
    for pb in rig.pose.bones: pb.location=(0,0,0); pb.rotation_quaternion=(1,0,0,0); pb.rotation_euler=(0,0,0); pb.scale=(1,1,1)
    ad.action=keep[0]
    if keep[0]: ad.action_slot=keep[0].slots[0]
    sc.frame_set(keep[1])
    for m in subs_off: m.show_viewport=True
    return out, bones.most_common(8)
