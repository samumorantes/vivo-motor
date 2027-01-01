"""ONE time only, inside Blender: writes the exact colour table (AgX) so the engine does not need Blender again."""
import bpy,os,sys,glob,numpy as np
out,look=sys.argv[sys.argv.index('--')+1:]; import PyOpenColorIO as O
r=bpy.utils.resource_path('LOCAL'); c=O.Config.CreateFromFile(r+'/datafiles/colormanagement/config.ocio'); print('looks',[l for l in c.getLookNames()]); lk='AgX - '+look
t=O.DisplayViewTransform(src=O.ROLE_SCENE_LINEAR,display='sRGB',view='AgX',looksBypass=True); g=O.GroupTransform(); g.appendTransform(O.LookTransform(src=O.ROLE_SCENE_LINEAR,dst=O.ROLE_SCENE_LINEAR,looks=lk)); g.appendTransform(t); p=c.getProcessor(g).getDefaultCPUProcessor()
n=64; x=np.exp2(np.linspace(-12.5,4.5,n)); x[0]=0; b,gg,rr=np.meshgrid(x,x,x,indexing='ij'); a=np.stack([rr,gg,b],-1).reshape(-1,3).astype('f4').copy(); p.applyRGB(a); np.save(out,a.reshape(n,n,n,3).astype('f2')); print('LUT',a.min(),a.max(),a.reshape(n,n,n,3)[50,50,50])
