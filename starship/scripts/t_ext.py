import sys; sys.path.insert(0,'scripts'); from util import *; import vehicle,sitio,stills,extras as X; from look import camera,setup
s,b,sh=stills.compose([(0,-420,330,200,.55,.018)]); X.regrade(); c=coll('extras'); M=X.mats()
for o in bpy.data.objects: 
    if o.type=='MESH': o.hide_render=True
q=[X.truck(f'CT{i}',c,None,M,(i*3.4,0,0),math.radians(-60),i==1,.0) for i in range(3)]
g=Batch(); g.box((0,0,-.05),(60,60,.1)); g.out('pisot',c,bpy.data.materials['asfalto'])
stills.sky(s,35,-110); camera(s,(9,-11,1.9),(3.2,0,.8),50); setup(s,900,560,40); s.render.filepath='/home/user/earth/starship/out/x_ct.png'; bpy.ops.render.render(write_still=True)
camera(s,(-6,-9,3.2),(3.2,0,.8),50); s.render.resolution_x=600; s.render.filepath='/home/user/earth/starship/out/x_ct2.png'; bpy.ops.render.render(write_still=True)
