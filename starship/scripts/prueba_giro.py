import sys; sys.argv=['x','z','--force']; sys.path.insert(0,'scripts')
exec(open('scripts/elementos.py').read().split("if __name__=='__main__':")[0])
haze_on(); g_giro(0,solo=(0,22,45),R=480,sp=8)
