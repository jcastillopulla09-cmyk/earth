"""Pruebas rapidas: look.py nombre camx camy camz tx ty tz lente ancho alto muestras [sol_az sol_el]"""
import sys,time,os; sys.path.insert(0,'scripts')
from util import *
def world(s,el=28,az=140,strength=.12,rotdeg=True,dust=1.5):
    w=bpy.data.worlds.new('cielo'); s.world=w; w.use_nodes=True; n=Nodes(w.node_tree); w.node_tree.nodes.clear()
    t=n.new('ShaderNodeTexSky',sky_type='MULTIPLE_SCATTERING'); t.sun_elevation=math.radians(el); t.sun_rotation=math.radians(az)
    for k,v in (('aerosol_density',dust),('sun_intensity',.35),('sun_size',math.radians(.9))):
        if hasattr(t,k): setattr(t,k,v)
    b=n.new('ShaderNodeBackground',{0:t,1:strength}); o=n.new('ShaderNodeOutputWorld',{0:b}); return t
def camera(s,loc,tgt,lens,fstop=None,focus=None):
    c=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',c); s.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); c.lens=lens; c.sensor_width=36; c.sensor_fit='HORIZONTAL'; c.clip_end=2e5; c.clip_start=.05
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus or (Vector(tgt)-Vector(loc)).length
    s.camera=o; return o
def setup(s,w,h,spp,exposure=0,look='AgX - Medium High Contrast'):
    s.render.engine='CYCLES'; c=s.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.015; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=8; c.glossy_bounces=4; c.diffuse_bounces=3; c.sample_clamp_indirect=8; c.caustics_reflective=False; c.caustics_refractive=False
    s.render.resolution_x=w; s.render.resolution_y=h; s.view_settings.view_transform='AgX'; s.view_settings.look=look; s.view_settings.exposure=exposure
def render(s,path):
    s.render.filepath=os.path.abspath(path); t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER',path,round(time.time()-t,1),'s')
if __name__=='__main__':
    import json
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath('build/vehiculo.blend')); s=bpy.context.scene
    world(s); g=Batch(); g.box((0,0,-60),(8000,8000,.1)); g.out('suelo',s.collection,simple('suelo',(.16,.14,.10),.9))
    for j in json.loads(sys.argv[1]):
        camera(s,j['c'],j['t'],j['l']); setup(s,j.get('w',540),j.get('h',960),j.get('s',48),j.get('e',0)); render(s,f"out/t_{j['n']}.png")
