"""python prueba.py : axolotl that walks + octopus, on the wet floor. Checks that the feet do not slide."""
import sys,time,cv2; from ejercito import *; from pulpo import *
class Prueba(Ejercito):
    def __init__(s,W=1080,H_=1920,N=8):
        super().__init__(W,H_,N); s.pul=s.m.carga(forma()); s.P=Pose(0); T=np.arange(0,8,1/240.); ph=T*TAU*1.15; M=s.P.pon(T,anda=1.,paso=ph,amp=.6); PI=[('pie'+n,p) for n,q in(('L',1),('R',-1)) for p in((q*.18,-.29,.0),(q*.17,.05,.0))]; s.T=T; z,xy=camina(E0,M,PI); s.z=z; s.xy=xy
        F=np.stack([(M[:,E0.i[b],:3,:3]@np.array(p))+M[:,E0.i[b],:3,3] for b,p in PI],1); F[...,:2]+=xy[:,None]; F[...,2]+=z[:,None]; k=F[:-1,:,2].argmin(1); i=np.arange(len(T)-1); print('patinazo máx',round(float(np.abs(F[i+1,k,:2]-F[i,k,:2]).max()*1e3),3),'mm · avance',np.round(-xy[-1,1]/8,2),'m/s · bajo el suelo',round(float(F[...,2].min()),4))
    def cuadro(s,f):
        m=s.m; t=f/30; T=np.array([t,t+.5/30]); at=lambda v,q:np.interp(q,s.T,v); Y=[at(s.xy[:,1],q) for q in T]; Z=[at(s.z,q) for q in T]; X_=[at(s.xy[:,0],q) for q in T]; m.t=t; m.fire=0; m.power=1; m.fog=FOG
        M=s.P.nuevo().pon(T,anda=1.,paso=T*TAU*1.15,amp=.6); 
        for i in(0,1): q=np.eye(4); q[:3,3]=X_[i],Y[i]+3.2,Z[i]; M[i]=q@M[i]
        Pu=mueve_pulpo(T); Pv=mueve_pulpo(T,2.1); B_=np.concatenate([M,Pu,Pv,np.broadcast_to(np.eye(4),(2,1,4,4))],1); m.huesos(B_[0],B_[1]); id_=NB+2*NBP; y=Y[0]+3.2
        if f<105: m.cam((1.9-.4*t,y-4.4,.95),(0,y,.72),44,4.6,3.2)
        else: u=(f-105)/75; m.cam((1.5-1.2*u,-3.6+.5*u,.9),(0,.2,.55),42,3.7,3.2)
        m.luces=[]; m.luz((-3,y+5,5),(0,y,.9),3,900,(.32,.58,1),True); m.luz((3.4,y+3.4,3.6),(0,y,.9),2,480,(.4,.66,1),True); m.luz((-2.0,y-3.6,2.6),(0,y,.8),2.4,190,(1,.80,.72),True,False); m.luz((0,24,26),(0,18,0),30,9000,(.36,.58,1)); sc=[(s.suelo,[[0,0,0,1,0,id_,0,0]],False,None),(s.monte,[[0,0,0,1,0,id_,0,0]],False)]
        if f>=105: m.luces=[]; m.luz((-3,4,4.5),(0,0,.6),3,800,(.32,.58,1),True); m.luz((3,3,3.4),(0,0,.6),2,420,(.4,.66,1),True); m.luz((-2,-3.4,2.8),(0,0,.5),2.4,200,(1,.84,.74),True,False); m.luz((0,24,26),(0,18,0),30,9000,(.36,.58,1))
        L=[(s.niv[0],[[0,0,0,1,0,0,.6,0]],True)] if f<105 else [(s.pul,[[0,0,0,1,.25,NB,.5,0],[2.1,3.2,0,.9,-.5,NB+NBP,.2,0]],True)]; m.dibuja(L+sc,s.lluvia(f),s.N)
if __name__=='__main__':
    S_='out'; X=Prueba(); r=[]
    for f in(20,26,32,38,115,160): X.cuadro(f); r.append(cv2.resize(X.m.foto()[...,::-1],(405,720),interpolation=3))
    cv2.imwrite(S_+'/anda.jpg',np.hstack(r)); v=Video(X.m,'prueba.mp4'); t=time.time(); [(X.cuadro(f),v.pon()) for f in range(180)]; v.fin(); print('180 fotos',round(time.time()-t,1),'s')
