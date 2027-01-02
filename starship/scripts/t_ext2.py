import sys; sys.path.insert(0,'scripts'); from util import *; import vehicle,sitio,stills,extras as X; from look import camera,setup
w=sys.argv[1]; out='/home/user/earth/starship/out/'
s,b,sh=stills.compose([(0,-420,330,200,.55,.018)]); X.regrade(); c=coll('extras')
def r(n,W,H,spp): setup(s,W,H,spp); s.render.filepath=out+n; bpy.ops.render.render(write_still=True)
if w=='sat':
    X.dispenser(sh,c); body,pans=X.sat_protos(c); [setattr(o,'hide_render',True) for o in body.children]; [setattr(o,'hide_render',True) for p in pans for o in p]
    kp={o.name for o in sh.children_recursive}
    for o in bpy.data.objects:
        if o.type=='MESH' and o.name not in kp: o.hide_render=True
    sh.location.z=0
    for i in range(5):
        q=X.clone_sat(i,c,body,pans); x=-2.2-i*4.2; X.pose_sat(i,Matrix.Translation((x,0,X.ZD-.02-i*.25))@Matrix.Rotation(.05*i,4,'Y'),max(0,(i-1.6)/2.6))
    bpy.data.objects['COMPUERTA'].location.z=.92
    w_=bpy.data.worlds.new('e'); s.world=w_; w_.use_nodes=True; w_.node_tree.nodes['Background'].inputs[0].default_value=(.05,.09,.17,1); w_.node_tree.nodes['Background'].inputs[1].default_value=1
    L=bpy.data.lights.new('sol','SUN'); L.energy=6; L.angle=.009; o=bpy.data.objects.new('sol',L); s.collection.objects.link(o); o.rotation_euler=Vector((-.75,-.35,.55)).to_track_quat('Z','Y').to_euler()
    camera(s,(-19,-15,40),(-8.5,0,33.8),30); r('x_sat.png',800,800,32)
if w=='ct':
    M=X.mats(); [setattr(o,'hide_render',True) for o in bpy.data.objects if o.type=='MESH']
    for i in range(3): X.truck(f'CT{i}',c,None,M,(i*3.4,0,0),math.radians(-60),i==1,1.)
    g=Batch(); g.box((0,0,-.05),(60,60,.1)); g.out('pisot',c,bpy.data.materials['asfalto']); stills.sky(s,35,-110); camera(s,(-6,-9,3.2),(3.2,0,.8),50); r('x_ct2.png',800,560,32)
