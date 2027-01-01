"""Check: the colours that go into the video = the colours of the picture"""
from ejercito import *; import cv2,subprocess as sp
X=Ejercito(); X.cuadro(340); m=X.m; im=m.foto().astype('f4'); m.nv12(); b=np.frombuffer(m.cola()[-1],'u1').astype('f4'); n=m.w*m.h
Y=b[:n].reshape(m.h,m.w); C=b[n:].reshape(m.h//2,m.w//2,2).repeat(2,0).repeat(2,1)
def rgb(Y,C): y=(Y-16)/219; u,v=(C[...,0]-128)/224,(C[...,1]-128)/224; r=y+1.5748*v; b=y+1.8556*u; return np.clip(np.stack([r,(y-.2126*r-.0722*b)/.7152,b],-1),0,1)*255
q=rgb(Y,C); print('foto RGB',im.mean((0,1)).round(1),'| datos en bruto',q.mean((0,1)).round(1),'| error medio',np.abs(q-im).mean().round(2))
v=Video(m,'out/_c.mp4')
for _ in range(4): X.cuadro(340); v.pon()
v.fin(); d=np.frombuffer(sp.run(['ffmpeg','-v','error','-i','out/_c.mp4','-frames:v','1','-pix_fmt','nv12','-f','rawvideo','-'],stdout=sp.PIPE).stdout,'u1').astype('f4'); q=rgb(d[:n].reshape(m.h,m.w),d[n:n*3//2].reshape(m.h//2,m.w//2,2).repeat(2,0).repeat(2,1)); print('mp4 leído a mano',q.mean((0,1)).round(1),'| error medio',np.abs(q-im).mean().round(2)); os.remove('out/_c.mp4')
