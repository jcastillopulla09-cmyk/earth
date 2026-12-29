"""LUT 3D del revelado AgX de Blender (entrada log2 lineal Rec.709) -> cache/lut_*.npy"""
import bpy,numpy as np,os,sys
n=48;lo,hi=-10.,6.5
s=bpy.context.scene;s.render.engine='CYCLES'
g=2**np.linspace(lo,hi,n);R=np.broadcast_to(g[None,None,:],(n,)*3);G=np.broadcast_to(g[None,:,None],(n,)*3);B=np.broadcast_to(g[:,None,None],(n,)*3)
px=np.stack([R,G,B,np.ones((n,)*3)],-1).reshape(-1,4).astype(np.float32)
for nm,look in(('mhc','AgX - Medium High Contrast'),('punchy','AgX - Punchy'),('base','AgX - Base Contrast')):
    im=bpy.data.images.new('l'+nm,n*n,n,float_buffer=True,alpha=False);im.colorspace_settings.name='Linear Rec.709';im.pixels.foreach_set(px.ravel());im.update()
    s.view_settings.view_transform='AgX';s.view_settings.look=look;st=s.render.image_settings;st.file_format='PNG';st.color_mode='RGB';st.color_depth='16'
    f=os.path.abspath(f'cache/lut_{nm}.png');im.save_render(f,scene=s)
    import cv2
    a=cv2.imread(f,cv2.IMREAD_UNCHANGED)[::-1,:,::-1].astype(np.float32)/65535
    np.save(f'cache/lut_{nm}.npy',a.reshape(n,n,n,3).copy());print(nm,a.reshape(n,n,n,3)[[20,28,30,32,36,44],[20,28,30,32,36,44],[20,28,30,32,36,44]].round(3).tolist())
