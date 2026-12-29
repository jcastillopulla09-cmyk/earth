import sys,json; sys.path.insert(0,'scripts'); from util import *; import vehicle
s=reset(); b,sh,M=vehicle.build(); bpy.context.view_layer.update(); r={}
for o in bpy.data.objects:
    if '_motor' in o.name and o.type=='EMPTY': r[o.name]=[*(o.matrix_world.translation-(Vector((0,0,72.3)) if o.name[0]=='S' else Vector()))]
json.dump(dict(sorted(r.items())),open('cache/eng.json','w')); print(len(r),r['B_motor_01'],r['S_motor_1'],r['S_motor_vac_4'],r['B_motor_14'])
