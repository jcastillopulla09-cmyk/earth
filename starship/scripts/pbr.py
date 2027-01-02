"""Texturas PBR escaneadas (color, rugosidad, relieve) sobre los materiales procedurales. cache/pbr/<juego>/{col,rug,alt}.jpg"""
import os,math,cv2,numpy as np,bpy
from util import Nodes
D=os.path.abspath('cache/pbr')+'/'; _m={}
def hay(j): return all(os.path.exists(f'{D}{j}/{k}.jpg') for k in('col','rug','alt'))
def media(j,k):
    if (j,k) not in _m: a=cv2.imread(f'{D}{j}/{k}.jpg').astype(np.float32)[...,::-1]/255; a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4) if k=='col' else a; _m[(j,k)]=a.reshape(-1,3).mean(0)
    return _m[(j,k)]
def imagen(j,k):
    nm=f'pbr_{j}_{k}'; im=bpy.data.images.get(nm)
    if im is None: im=bpy.data.images.load(f'{D}{j}/{k}.jpg'); im.name=nm; im.colorspace_settings.name='sRGB' if k=='col' else 'Non-Color'
    return im
def capa(n,p,j,esc,giro=0.,mov=(0,0,0)):
    """Lee el juego por proyeccion de caja (esc: metros por repeticion). Devuelve color/media, rugosidad-media, altura."""
    mp=n.new('ShaderNodeMapping',{'Vector':p}); mp.inputs['Scale'].default_value=(1/esc,)*3; mp.inputs['Rotation'].default_value=(giro*.3,giro*.2,giro); mp.inputs['Location'].default_value=mov; o=[]
    for k in('col','rug','alt'): t=n.new('ShaderNodeTexImage',{0:mp.outputs[0]}); t.image=imagen(j,k); t.projection='BOX'; t.projection_blend=.3; t.interpolation='Linear'; o.append(t.outputs[0])
    c=n.vm('DIVIDE',o[0],tuple(float(max(v,.02)) for v in media(j,'col'))); return c,n.m('SUBTRACT',n.sep(o[1])[0],float(media(j,'rug')[0])),n.sep(o[2])[0]
def aplicar(mat,j,esc,alb=.7,rug=.6,rel=.004,coord='obj',esc2=0.,lejos=None,gris=True):
    """Suma el juego j al material: multiplica el color, modula la rugosidad y encadena el relieve (rel en metros)."""
    m=bpy.data.materials.get(mat)
    if m is None or not hay(j) or m.get('pbr_'+j): return False
    n=Nodes(m.node_tree); B=[q for q in m.node_tree.nodes if q.type in('BSDF_PRINCIPLED','BSDF_DIFFUSE')]
    p=n.obj() if coord=='obj' else n.new('ShaderNodeAttribute',attribute_name='rest',attribute_type='GEOMETRY').outputs['Vector'] if coord=='rest' else n.new('ShaderNodeNewGeometry').outputs['Position']; c,r,h=capa(n,p,j,esc)
    if esc2:                                            # segunda escala girada: rompe la repeticion
        c2,r2,h2=capa(n,p,j,esc2,2.1,(.37,.71,.13)); f=n.ss(n.noise(p,.8/esc,4,.6),.42,.58); c,r,h=n.mix(f,c,c2),n.fmix(f,r,r2),n.fmix(f,h,h2)
    if gris: l=n.new('ShaderNodeRGBToBW',{0:c}).outputs[0]; c=n.new('ShaderNodeCombineColor',{0:l,1:l,2:l}).outputs[0]
    k=1. if lejos is None else n.ss(n.new('ShaderNodeCameraData').outputs['View Distance'],lejos,lejos*.25)
    for q in B:
        ci=q.inputs['Base Color'] if q.type=='BSDF_PRINCIPLED' else q.inputs['Color']; v=ci.links[0].from_socket if ci.links else tuple(ci.default_value)[:3]; n.set(ci,n.mix(n.m('MULTIPLY',k,alb),v,n.mix(1,v,c,'MULTIPLY')))
        if q.type=='BSDF_PRINCIPLED': ri=q.inputs['Roughness']; v=ri.links[0].from_socket if ri.links else ri.default_value; n.set(ri,n.m('MINIMUM',n.m('MAXIMUM',n.m('ADD',v,n.m('MULTIPLY',n.m('MULTIPLY',r,rug),k)),.03),1.))
        ni=q.inputs['Normal']; v=ni.links[0].from_socket if ni.links else None; n.set(ni,n.bump(h,rel,k,v))
    m['pbr_'+j]=True; return True
def sintetico(j,seed=0):
    """Juego de prueba para verificar los nodos sin descargar nada."""
    os.makedirs(D+j,exist_ok=True); r=np.random.default_rng(seed); a=sum(cv2.resize(r.normal(0,1,(2**i,2**i)).astype(np.float32),(512,512),interpolation=cv2.INTER_CUBIC)/1.6**i for i in range(3,9)); a=(a-a.min())/(a.max()-a.min()); [cv2.imwrite(f'{D}{j}/{k}.jpg',(np.clip(v,0,1)*255).astype(np.uint8)) for k,v in(('col',.3+.4*a),('rug',.4+.4*a),('alt',a))]
