import sys; sys.argv=['x','z','--force']; sys.path.insert(0,'scripts')
exec(open('scripts/elementos.py').read().split("if __name__=='__main__':")[0])
haze_on(); sol(30,-150); sitio.pose_arms(CZ,9); wear(sh,soot=.22,heat=.22)
for n,(c,tz,l,zz) in enumerate([((70,-95,4),82,58,20),((58,-78,4),84,62,20),((48,-88,4),86,70,3.5)]):
    sh.location.z=SB+zz; cam(c,(-3.0,0,ZP+tz),l); show('env','torre','mesa','car','af','an','s'); bpy.context.view_layer.update(); shot(f'tg{n}',270,480,6,False)
