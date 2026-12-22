# Personnages Microsoft Rocketbox (MIT) -> GLB léger : un seul matériau (atlas), os du visage et bouts de doigts fusionnés, maillage allégé.
# Usage : python3 persos.py <dossier rocketbox> <sortie> <nom> [nom...]
import bpy,glob,sys,os,re
import numpy as np
from PIL import Image
RB,OUT=sys.argv[1:3]
TRI=5200
TINT={'Construction_Male_02':1,'Construction_Female_01':1}
def tex(d,mat,kind):
    c=glob.glob(f'{d}/Textures/{mat}_{kind}*.tga') or glob.glob(f'{d}/Textures/{mat}_opacity_{kind}*.tga')
    return Image.open(c[0]) if c else None
def tint(im):                                     # combinaison bleu nuit de la Troupe
    a=np.asarray(im.convert('RGB')).astype(float)/255; l=a.mean(2,keepdims=True)
    return Image.fromarray(np.uint8(np.clip((l**1.05)*np.array([.36,.46,.82])*255+4,0,255)))
for n in sys.argv[3:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    d=glob.glob(f'{RB}/Assets/Avatars/*/{n}')[0]
    bpy.ops.import_scene.fbx(filepath=f'{d}/Export/{n}.fbx')
    arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]; me=[o for o in bpy.data.objects if o.type=='MESH'][0]
    mats=[m.name.split('.')[0] for m in me.data.materials]; print(n,mats)
    # atlas 2:1 : le corps à gauche, la tête et le reste à droite
    W,H=2048,1024; col=Image.new('RGBA',(W,H),(90,90,90,255)); nor=Image.new('RGB',(W,H),(128,128,255))
    slots=[(1024,0,512),(1536,0,512),(1024,512,512),(1536,512,256),(1792,512,256),(1536,768,256),(1792,768,256)]; box={}; si=0
    order=sorted(range(len(mats)),key=lambda i:(0 if mats[i].endswith('body') else 1 if mats[i].endswith('head') else 2))
    for i in order:
        if mats[i].endswith('body') : b=(0,0,1024)
        else: b=slots[si]; si+=1
        box[i]=b; c=tex(d,mats[i],'color'); m=tex(d,mats[i],'normal')
        if c:
            op='opacity' in mats[i] or 'glasses' in mats[i]
            c=c.convert('RGBA' if op else 'RGB').convert('RGBA')
            if n in TINT and mats[i].endswith('body'): c=tint(c).convert('RGBA')
            col.paste(c.resize((b[2],b[2]),Image.LANCZOS),b[:2])
        if m: nor.paste(m.convert('RGB').resize((b[2],b[2]),Image.LANCZOS),b[:2])
    uv=me.data.uv_layers[0].data
    for p in me.data.polygons:
        b=box[p.material_index]; us=[uv[l].uv[:] for l in p.loop_indices]
        fu=np.floor(np.mean([u[0] for u in us])); fv=np.floor(np.mean([u[1] for u in us]))
        for l,u in zip(p.loop_indices,us):
            x=min(max(u[0]-fu,.001),.999); y=min(max(u[1]-fv,.001),.999)
            uv[l].uv=((b[0]+x*b[2])/W, 1-(b[1]+(1-y)*b[2])/H)
    # os : visage -> tête, dernière phalange -> précédente
    keep=re.compile(r'Bip01 (Pelvis|Spine\d?|Neck|Head|[LR] (Clavicle|UpperArm|Forearm|Hand|Thigh|Calf|Foot|Toe0|Finger\d1?))$')
    bones={b.name:b for b in arm.data.bones}
    def target(b):
        while b and not keep.match(b.name): b=b.parent
        return b.name if b else 'Bip01 Head'
    remap={}
    for g in list(me.vertex_groups):
        t=target(bones[g.name]) if g.name in bones else 'Bip01 Pelvis'
        remap[g.index]=t
    acc={}
    for v in me.data.vertices:
        w={}
        for g in v.groups: w[remap[g.group]]=w.get(remap[g.group],0)+g.weight
        acc[v.index]=sorted(w.items(),key=lambda k:-k[1])[:4]
    me.vertex_groups.clear(); G={k:me.vertex_groups.new(name=k) for k in sorted(set(remap.values()))}
    for i,w in acc.items():
        s=sum(x for _,x in w) or 1
        for k,x in w: G[k].add([i],x/s,'REPLACE')
    bpy.context.view_layer.objects.active=arm; bpy.ops.object.mode_set(mode='EDIT')
    for b in list(arm.data.edit_bones):
        if not keep.match(b.name): arm.data.edit_bones.remove(b)
    bpy.ops.object.mode_set(mode='OBJECT')
    if me.data.shape_keys: me.shape_key_clear()
    for p in me.data.polygons: p.material_index=0
    me.data.calc_loop_triangles(); t=len(me.data.loop_triangles)
    if t>TRI:
        m=me.modifiers.new('d','DECIMATE'); m.ratio=TRI/t; m.use_collapse_triangulate=True
        bpy.context.view_layer.objects.active=me
        while me.modifiers[0]!=m: bpy.ops.object.modifier_move_up(modifier='d')
        bpy.ops.object.modifier_apply(modifier='d')
    col.resize((1536,768),Image.LANCZOS).save(f'/tmp/ch/{n}_c.png'); nor.resize((1024,512),Image.LANCZOS).save(f'/tmp/ch/{n}_n.png')
    mt=bpy.data.materials.new('perso'); mt.use_nodes=True; nt=mt.node_tree; bs=nt.nodes['Principled BSDF']
    a=nt.nodes.new('ShaderNodeTexImage'); a.image=bpy.data.images.load(f'/tmp/ch/{n}_c.png'); nt.links.new(a.outputs[0],bs.inputs['Base Color'])
    q=nt.nodes.new('ShaderNodeTexImage'); q.image=bpy.data.images.load(f'/tmp/ch/{n}_n.png'); q.image.colorspace_settings.name='Non-Color'
    nm=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(q.outputs[0],nm.inputs[1]); nt.links.new(nm.outputs[0],bs.inputs['Normal'])
    if any('opacity' in x or 'glasses' in x for x in mats): nt.links.new(a.outputs[1],bs.inputs['Alpha'])
    bs.inputs['Roughness'].default_value=.78; bs.inputs['Metallic'].default_value=0
    me.data.materials.clear(); me.data.materials.append(mt); me.name='corps'
    if arm.animation_data: arm.animation_data_clear()
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{n}.glb',export_animations=False,export_image_format='WEBP',export_image_quality=82,export_tangents=False)
    print(n,'ok',t,'->',len(me.data.polygons),os.path.getsize(f'{OUT}/{n}.glb')//1024,'Ko')
