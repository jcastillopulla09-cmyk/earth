"""Imagenes de aprobacion. stills.py '<json opciones>' plano1 plano2 ..."""
import sys,os,json; sys.path.insert(0,'scripts')
from util import *
import vehicle, sitio
from look import camera, setup, render
from sitio import ZP

def sky(s, el, az, strength=.12, dust=1.6):
    """az: azimut del sol medido como atan2(y,x) en grados."""
    w=bpy.data.worlds.new('cielo'); s.world=w; w.use_nodes=True; w.node_tree.nodes.clear(); n=Nodes(w.node_tree)
    t=n.new('ShaderNodeTexSky',sky_type='MULTIPLE_SCATTERING'); t.sun_elevation=math.radians(el); t.sun_rotation=math.radians(90-az)
    t.aerosol_density=dust; t.sun_intensity=.5; t.sun_size=math.radians(.7)
    # nubes altas tenues y cumulos bajos procedurales
    d=n.new('ShaderNodeTexCoord').outputs['Generated']; x,y,z=n.sep(d)
    zz=n.m('MAXIMUM',z,.02); p=n.xyz(n.m('DIVIDE',x,zz),n.m('DIVIDE',y,zz),0)
    ci=n.noise(n.vm('MULTIPLY',p,(.35,1.1,1)),.55,8,.62,.8); cu=n.noise(p,.42,9,.56,.25)
    f=n.m('MULTIPLY',n.ss(ci,.50,.80),.38); f2=n.m('MULTIPLY',n.ss(cu,.56,.70),.80)
    fade=n.ss(z,.015,.12); f=n.m('MULTIPLY',n.m('MAXIMUM',f,f2),fade)
    base=n.vm('MULTIPLY',t.outputs[0],(strength,)*3)
    cl=n.mix(n.ss(cu,.60,.78),(.92,.92,.93),(.56,.59,.64))
    warm=max(0,min(1,(22-el)/22)); cl=n.mix(warm*.6,cl,(1.,.72,.50))
    cl=n.vm('MULTIPLY',cl,(1.05*strength/.12*(.45+.55*min(1,el/30)),)*3)
    col=n.mix(f,base,cl)
    n.new('ShaderNodeOutputWorld',{0:n.new('ShaderNodeBackground',{0:col,1:1.})})

def haze(L=9000., col=(.50,.60,.72)):
    """Perspectiva aerea: mezcla con el color del horizonte segun la distancia a camara."""
    for m in bpy.data.materials:
        if not m.node_tree or m.name.startswith(('lampara','baliza','llama','vol')): continue
        o=next((x for x in m.node_tree.nodes if x.type=='OUTPUT_MATERIAL'),None)
        if not o or not o.inputs[0].links or m.get('haze'): continue
        n=Nodes(m.node_tree); sh=o.inputs[0].links[0].from_socket; lp=n.new('ShaderNodeLightPath')
        f=n.m('SUBTRACT',1,n.m('EXPONENT',n.m('DIVIDE',lp.outputs['Ray Length'],-L)))
        f=n.m('MULTIPLY',f,lp.outputs['Is Camera Ray'])
        mx=n.new('ShaderNodeMixShader',{0:f,1:sh,2:n.new('ShaderNodeEmission',{0:(*col,1),1:1.})}); n.set(o.inputs[0],mx); m['haze']=1

def compose(grass=None):
    s=reset(); b,sh,M=vehicle.build(); sitio.build(grass)
    b.location.z=ZP; sh.location.z=ZP+vehicle.H_BOOSTER
    return s,b,sh

FAR=(0,-120,620,110000,.6,.05)
SH={
 "conjunto":dict(c=(440,-1000,7),t=(-7,0,82),l=385,sun=(27,-125),grass=[(0,-420,330,90000,.55,.016),FAR],arms=(ZP+30,26),frost=.5,e=-.3),
 "motores":dict(c=(4.2,-7.4,ZP-10.2),t=(-.05,.1,ZP+.55),l=36,sun=(16,-62),fill=7000,hide=['PLATAFORMA','TORRE','CARRO'],e=.7,grass=[FAR]),
 "losetas":dict(c=(14,-19,ZP+100),t=(.2,-1.0,ZP+111.6),l=50,sun=(34,-95),arms=(ZP+30,26),grass=[FAR]),
 "torre":dict(c=(40,-47,ZP+121),t=(-3.2,-1,ZP+92),l=42,sun=(27,-125),catch=True,grass=[FAR]),
 "apoyo":dict(c=(26,-24,ZP+101),t=(1,-5.6,ZP+98.4),l=85,sun=(27,-125),catch=True),
 "torre_lejos":dict(c=(235,-330,ZP+72),t=(-4.5,0,ZP+91),l=235,sun=(27,-125),catch=True,grass=[FAR]),
 "acero":dict(c=(-34,-52,ZP+92),t=(-1,0,ZP+93),l=70,sun=(27,-125),arms=(ZP+30,26),grass=[FAR],hide=['TORRE']),
}
if __name__=='__main__':
    o=json.loads(sys.argv[1]); 
    for nm in sys.argv[2:]:
        q=SH[nm]; s,b,sh=compose(q.get('grass'))
        vehicle.set_wear(b,soot=q.get('soot',.12),frost=q.get('frost',0)); vehicle.set_wear(sh,frost=q.get('frost',0),soot=.05)
        if q.get('catch'):
            b.location.z=ZP+38; vehicle.set_wear(b,soot=.8); sitio.pose_arms(b.location.z+60.81,0)
            for x in [sh,*sh.children_recursive]: x.hide_render=True
        elif q.get('arms'): sitio.pose_arms(*q['arms'])
        for h in q.get('hide',[]):
            for x in bpy.data.objects[h].children_recursive: x.hide_render=True
        sky(s,*q['sun']); haze(14000.); camera(s,q['c'],q['t'],q['l'])
        if q.get('fill'):
            L=bpy.data.lights.new('relleno','AREA'); L.energy=q['fill']; L.size=14; L.color=(1,.93,.84); lo=bpy.data.objects.new('relleno',L); s.collection.objects.link(lo)
            lo.location=(9,-13,ZP-11); lo.rotation_euler=(Vector((0,0,ZP+1))-lo.location).to_track_quat('-Z','Y').to_euler(); lo.visible_camera=False
        k=o.get('k',.5); setup(s,int(1080*k),int(1920*k),o.get('s',40),q.get('e',0)); 
        if o.get('crop'): 
            x0,y0,x1,y1=o['crop']; s.render.use_border=True; s.render.use_crop_to_border=True; s.render.border_min_x,s.render.border_min_y,s.render.border_max_x,s.render.border_max_y=x0,y0,x1,y1
        render(s,f"out/{o.get('p','p_')}{nm}.png")
