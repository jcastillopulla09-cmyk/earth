import sys; sys.argv=['x','z','--force']+sys.argv[1:]; sys.path.insert(0,'scripts')
exec(open('scripts/elementos.py').read().split("if __name__=='__main__':")[0])
haze_on(); capcam(); sol(27,-125); 
if 'brazos' in sys.argv:
    for a in range(0,27):
        sitio.pose_arms(CZ,a)
        for k in('an','af'): show(k); shot(f'cap_{k}_{a}',W,H,20,True,crop=crop_of([(-12,-16,CZ-6),(12,16,CZ+3),(12,-16,CZ-6),(-12,16,CZ+3)],W,H,6))
if 'espacio' in sys.argv: sh.matrix_world=Matrix(); b.matrix_world=Matrix(); g_espacio()
