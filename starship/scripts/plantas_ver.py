import bpy,glob,os,numpy as np
for f in sorted(glob.glob('cache/plantas/*/m.blend')):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(f) as (a,b): b.objects=a.objects
    for o in b.objects:
        if o is None or o.type!='MESH': continue
        print(f.split('/')[2],o.name,len(o.data.polygons),[round(v,2) for v in o.dimensions],[m.name for m in o.data.materials],[i.filepath for i in bpy.data.images][:1])
