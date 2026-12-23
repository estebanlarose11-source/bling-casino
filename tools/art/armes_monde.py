# Les armes de la deuxième livraison, posées (sans bras) -> godot/assets/decor/armes.glb ; même repère que objets.py : canon vers -y
# Usage : python3 tools/art/armes_monde.py <dossier zmbdlnd>
import bpy,re,sys,os
from mathutils import Matrix,Vector
Z=sys.argv[1]; bpy.ops.wm.read_factory_settings(use_empty=True); col=bpy.context.scene.collection; mine=[]
RX=re.compile(r"arms|sleeve|glove|cloth|watch|Icosphere|^Body$|bullet",re.I)
def pose(new):
    arm=[o for o in new if o.type=='ARMATURE']; L=[a for a in bpy.data.actions if a.name.endswith('Idle')]
    if arm and L:
        arm=arm[0]; arm.animation_data_create(); arm.animation_data.action=L[-1]
        try: arm.animation_data.action_slot=L[-1].slots[0]
        except Exception: pass
        for t in arm.animation_data.nla_tracks: t.mute=True
    bpy.context.scene.frame_set(1)
# id : (échelle, longueur voulue en m)
for id,lon in {'p38':.216,'deagle':.27,'kdw':.42,'saiga':.66,'sniper':1.12}.items():
    f='/tmp/armes/%s.glb'%id if os.path.exists('/tmp/armes/%s.glb'%id) else 'godot/assets/armes/%s.glb'%id
    if id=='sniper': f='godot/assets/armes/sniper.glb'       # filtre repeint en noir
    if id=='p38': f=Z+'/assets/models/gun_p38.glb'
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    av=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); new=[o for o in bpy.data.objects if o not in av]; pose(new); dg=bpy.context.evaluated_depsgraph_get(); P=[]
    for o in new:
        if o.type!='MESH' or RX.search(o.name) or any(RX.search(m.name) for m in o.data.materials if m): continue
        ev=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(ev); me.transform(ev.matrix_world); xs=[v.co for v in me.vertices]
        if (id=='deagle' and max(v.y for v in xs)>-.2) or (id=='kdw' and min(v.y for v in xs)>-.2): continue            # le 2e chargeur, caché plus loin
        q=bpy.data.objects.new('g',me); col.objects.link(q); P.append(q)
    for o in bpy.data.objects: o.select_set(o in P)
    bpy.context.view_layer.objects.active=P[0]; bpy.ops.object.join() if len(P)>1 else 0; g=bpy.context.object; g.name='arme_'+id; V=[v.co for v in g.data.vertices]
    if id=='p38': g.data.transform(Matrix.Rotation(3.14159265,4,'Z')); V=[v.co for v in g.data.vertices]
    a=Vector([min(v[k] for v in V) for k in range(3)]); b=Vector([max(v[k] for v in V) for k in range(3)]); k=lon/(b.y-a.y); print(id,'k',round(k,3),[round(x,3) for x in a],[round(x,3) for x in b])
    g.data.transform(Matrix.Scale(k,4)@Matrix.Translation(-(a+b)/2)); d=g.modifiers.new('d','DECIMATE'); d.ratio=min(1,3400/len(g.data.polygons)); bpy.ops.object.modifier_apply(modifier='d'); print(id,[round(x,3) for x in g.dimensions],len(g.data.polygons))
    if id=='deagle':
        import numpy as np
        for i in {n.image for m in g.data.materials for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and any(l.to_socket.name=='Base Color' for l in n.outputs['Color'].links)}: a=np.array(i.pixels[:]).reshape(-1,4); a[:,:3]=np.clip(a[:,:3]*1.6+.05,0,1); i.pixels=a.ravel(); i.pack()
        for m in g.data.materials:
            b=m.node_tree.nodes['Principled BSDF']; [m.node_tree.links.remove(l) for l in list(b.inputs['Metallic'].links)+list(b.inputs['Roughness'].links)]; b.inputs['Metallic'].default_value=.7; b.inputs['Roughness'].default_value=.38
    for m in g.data.materials:
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image and max(n.image.size)>512: n.image.scale(512,512)
    mine.append(g)
    for o in new: bpy.data.objects.remove(o)
for o in bpy.data.objects: o.select_set(o in mine)
bpy.ops.export_scene.gltf(filepath='godot/assets/decor/armes.glb',use_selection=True,export_animations=False,export_apply=True,export_image_format='WEBP',export_image_quality=80,export_skins=False)
print(os.path.getsize('godot/assets/decor/armes.glb')>>10,'Ko')
