# Planche d'aperçu d'un .glb : python3 tools/art/apercu.py <fichier.glb> <image.png> [colonnes]     (chaque objet ramené à la même taille)
import bpy,sys,math
from mathutils import Vector
f,o=sys.argv[1:3]; K=int(sys.argv[3]) if len(sys.argv)>3 else 9
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); L=sorted([x for x in bpy.data.objects if x.type=='MESH' and not x.parent],key=lambda x:x.name) or [x for x in bpy.data.objects if x.type=='MESH']
sc=bpy.context.scene; R=math.ceil(len(L)/K)
for i,x in enumerate(L):
    x.rotation_mode='XYZ'; V=[Vector(c) for c in x.bound_box]; a=Vector([min(v[k] for v in V) for k in range(3)]); b=Vector([max(v[k] for v in V) for k in range(3)]); s=.84/max(b-a); c=(a+b)/2
    x.matrix_world=__import__('mathutils').Matrix.Translation((i%K,0,-(i//K)))@__import__('mathutils').Euler((.35,0,-.55)).to_matrix().to_4x4()@__import__('mathutils').Matrix.Scale(s,4)@__import__('mathutils').Matrix.Translation(-c)
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=max(K,R)+.1; co=bpy.data.objects.new('c',cam); co.location=((K-1)/2,-10,-(R-1)/2); co.rotation_euler=(math.pi/2,0,0); sc.collection.objects.link(co); sc.camera=co
w=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.6,.7,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7; sc.world=w
for p,e in(((-6,-8,8),3.5),((12,-6,3),1.2)): l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=.3; q=bpy.data.objects.new('s',l); q.rotation_euler=(Vector(((K-1)/2,0,-R/2))-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(q)
sc.render.engine='CYCLES'; sc.cycles.samples=20; sc.cycles.use_denoising=True; sc.render.resolution_x=180*K; sc.render.resolution_y=180*R; sc.render.filepath=o; sc.view_settings.view_transform='AgX'; bpy.ops.render.render(write_still=True); print([x.name for x in L])
