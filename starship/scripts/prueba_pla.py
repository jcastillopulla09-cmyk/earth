import sys; sys.argv=['x','z','--force']; sys.path.insert(0,'scripts')
exec(open('scripts/elementos.py').read().split("if __name__=='__main__':")[0])
sh.matrix_world=Matrix(); wear(sh,heat=.25); show('s')
cam((-3.4,8.6,14.),(.2,5.0,5.2),26); H_={'hinge':[(0,4.6,.6),(0,4.6,13),(0,7.9,.6),(0,7.9,8)]}
space((-.7,.3,.6),1.8,(.12,.18,.30),.05); shot('pb_frio',1080,1920,28,True,H_)
space((.9,.25,-.12),3.2,(.34,.08,.26),.10); SUN[0].data.color=(1,.42,.36); SUN[0].data.angle=.9; shot('pb_calor',1080,1920,28,True,H_)
