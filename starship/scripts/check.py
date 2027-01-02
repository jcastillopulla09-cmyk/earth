"""Control de calidad geometrico: conteos, altura y contacto brazos-propulsor / brazos-nave."""
import sys; sys.path.insert(0,'scripts')
from util import *; import stills, sitio, vehicle
from mathutils.bvhtree import BVHTree
s,b,sh=stills.compose(); O=bpy.data.objects
cnt=lambda p: len([o for o in O if o.name.startswith(p) and o.type=='EMPTY'])
print('motores B/S, aletas:',cnt('B_motor'),cnt('S_motor'),cnt('ALETA_'))
assert (cnt('B_motor'),cnt('S_motor'),cnt('ALETA_'))==(33,6,3)
def tree(o,dz=0):
    M=o.matrix_world; me=o.data; return BVHTree.FromPolygons([M@v.co+Vector((0,0,dz)) for v in me.vertices],[p.vertices[:] for p in me.polygons])
def test(root,z,zpin,label):
    sitio.pose_arms(z+zpin,0); bpy.context.view_layer.update()
    arms=[o for n in ('ARM_I','ARM_D','CARRO') for o in O[n].children if o.type=='MESH' and o.name!='CABLES']
    tot=0
    for dz in (.01,-.03):
        hits={}
        for p in [o for o in root.children_recursive if o.type=='MESH' and not o.hide_render and 'motor' not in o.name and 'losetas' not in o.name]:
            tp=tree(p,dz)
            for a in arms:
                k=len(tp.overlap(tree(a)))
                if k: hits[(p.name,a.name)]=k
        print(label,'desplazado',dz,'m ->',hits or 'sin contacto')
b.location.z=70; test(b,70,60.81,'propulsor')
b.location.z=-500; sh.location.z=60; test(sh,60,37.2-.16,'nave')
