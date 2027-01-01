"""Forest with seasons: winter -> spring with one number (cielo uModo.w). Pines, trunks, grass, flowers, snow in the air."""
from malla import *; import math
def pino(seed=1,h=5.):
    r=np.random.default_rng(seed); O=[]; p,f=tubos(np.array([[(0,0,-.1),(0,0,h*.5),(0,0,h)]]),np.array([[.13,.08,.01]])*h/5,10); O.append(malla(p,f,33)); nl=17
    for i in range(nl):
        u=i/nl; z=h*(.14+.84*u); rr=(h*.25*(1-u)**.8+.08)*r.uniform(.85,1.1); n=44; dz=h*.15*(1-.5*u); w=TAU*np.arange(n)/n+r.random(); ri=rr*r.uniform(.72,1.12,n)*(np.where(np.arange(n)%2,1,.60)); V=[]
        for q,k in((0.03,1.),(.45,.62),(1.,.0),(.93,-.10)): R_=ri*q if q>.03 else np.full(n,.03); V.append(np.stack([np.cos(w)*R_,np.sin(w)*R_,z+dz*k*.8+r.uniform(-.03,.03,n)*q*rr],1))
        V=np.stack(V,1).reshape(-1,3); O.append(malla(V,rejilla(n,4,True),34,ao=np.tile([.55,.8,1.,.35],n)))
    return une(O)
def tronco(seed=1,h=9.):
    r=np.random.default_rng(seed); n=14; z=np.linspace(-.1,h,n); P=np.stack([np.cumsum(r.normal(0,.03,n)),np.cumsum(r.normal(0,.03,n)),z],1); R_=.24*(1-z/h*.55)+.16*np.exp(-np.maximum(z,0)*3.5); p,f=tubos(P[None],R_[None],22); O=[malla(p,f,33)]
    for i in range(7):
        k=r.integers(5,n-1); a=r.uniform(0,TAU); d=A(math.cos(a),math.sin(a),.55); l=r.uniform(.8,1.9); q=P[k]+np.linspace(0,1,6)[:,None]*d*l+np.linspace(0,1,6)[:,None]**2*A(0,0,.4); p,f=tubos(q[None],np.linspace(.07,.012,6)[None],7); O.append(malla(p,f,33))
    return une(O)
def hierba(seed=1,n=70):
    r=np.random.default_rng(seed); a=r.uniform(0,TAU,n); R_=.22*np.sqrt(r.random(n)); b=np.stack([np.cos(a)*R_,np.sin(a)*R_,0*a],1); h=r.uniform(.07,.20,n); d=r.uniform(-.6,.6,(n,2)); w=r.uniform(0,TAU,n); V=[];C=[]
    for u in(0,.4,.75,1.): c=b+np.stack([d[:,0]*h*u*u,d[:,1]*h*u*u,h*u],1); s=np.stack([np.cos(w),np.sin(w),0*w],1)*(.0075*(1-u)**.6)[None].T if False else np.stack([np.cos(w),np.sin(w),0*w],1)*(.0075*(1-u)**.6); V+=[c-s,c+s]; C+=[(.06+.13*u,.17+.22*u,.02+.03*u)]*2
    V=np.stack(V,1); C=np.tile(np.array(C),(n,1)); f=np.array([[0,1,3],[0,3,2],[2,3,5],[2,5,4],[4,5,7],[4,7,6]]); F=(f[None]+np.arange(n)[:,None,None]*8).reshape(-1,3); return malla(V.reshape(-1,3),F,36,C)
def flor(col=(.95,.80,.12)):
    p,f=tubos(np.array([[(0,0,0),(.012,0,.10),(0,0,.20)]]),np.array([[.006,.005,.005]]),6); O=[malla(p,f,36,(.10,.30,.04))]; V,F=bola(1,16,10); O.append(malla(V*.018+A(0,0,.205),F,12,(.85,.45,.05)))
    for i in range(7): a=TAU*i/7; M=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]); O.append(malla((V*A(.030,.016,.006)+A(.036,0,.006))@M.T+A(0,0,.205),F,36,col))
    return une(O)
def suelo(): return malla([(-260,-260,0),(260,-260,0),(260,260,0),(-260,260,0)],[(0,1,2),(0,2,3)],32,n=np.tile(A(0,0,1),(4,1)))
def cuadro_plano(w,h,mat,luz=0.):
    """flat picture standing up, looks to -y"""
    return malla([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[(0,1,2),(0,2,3)],mat,[(0,0,luz),(1,0,luz),(1,1,luz),(0,1,luz)],n=np.tile(A(0,-1,0),(4,1)))
def caja(w,d,h,mat,col):
    V=[];F=[]; 
    for ax in range(3):
        for s in(-1,1):
            u,v=(ax+1)%3,(ax+2)%3; k=len(V)
            for a,b in((-1,-1),(1,-1),(1,1),(-1,1)): q=[0,0,0]; q[ax]=s; q[u]=a*s; q[v]=b; V.append((q[0]*w/2,q[1]*d/2,q[2]*h/2))
            F+=[(k,k+1,k+2),(k,k+2,k+3)]
    return malla(V,F,mat,col)
def copos(cam,f,n=1500,vel=.9,caja_=6.,tam=.0065,seed=3):
    """snow in the air around the camera -> triangles for `adi`"""
    from motor import mira
    r=np.random.default_rng(seed); e,to,*_=cam; P=r.random((n,3))*caja_*2; t=f/30; P[:,2]-=t*vel*r.uniform(.6,1.3,n); P[:,0]+=t*.35+.12*np.sin(t*1.7+P[:,1]*5); P=(P-np.asarray(e)+caja_)%(caja_*2)-caja_+e; P=P[P[:,2]>0]; r_,u,d=mira(e,to); q=(P-e)@d; P=P[q>.35]; w=TAU*np.arange(6)/6; s=tam*r.uniform(.5,1.4,len(P))[:,None,None]; ring=P[:,None]+(r_*np.cos(w)[:,None]+u*np.sin(w)[:,None])*s; V=np.zeros((len(P),12,10)); I=[0,1,2,0,2,3,0,3,4,0,4,5]; V[:,:,:3]=ring[:,I]; V[:,:,3:6]=A(.75,.85,1.)*.75; V[:,:,6]=.85; return V.reshape(-1,10)
