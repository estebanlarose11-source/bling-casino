import bpy,sys,glob,os
RB,OUT=sys.argv[1:3]
for f in glob.glob(f'{RB}/Assets/Animations/*/*.fbx'):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps=30
    bpy.ops.import_scene.fbx(filepath=f)
    for o in list(bpy.data.objects):
        if o.type!='ARMATURE': bpy.data.objects.remove(o)
    r=[a for a in bpy.data.actions if a.name.startswith('Bip01|')][0].frame_range
    bpy.context.scene.frame_start=int(r[0]); bpy.context.scene.frame_end=int(r[1])
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/{os.path.basename(f).split('.')[0]}.glb",export_animations=True,export_force_sampling=True,export_animation_mode='ACTIVE_ACTIONS')
