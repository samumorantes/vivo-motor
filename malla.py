"""Shapes without Blender. Bodies = union of ellipsoids (a distance field) turned into one smooth skin.
A mesh is a dict: p,n (N,3) · f (M,3) · tint (N,3) · mat (N,) · ao (N,) · bi (N,4) bw (N,4). z is up, the animal looks to -y, 1 unit = 1 m."""
import numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
TAU=2*np.pi; A=lambda *v:np.array(v,'f8')
def norm(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def limb(P,r,k=9):
    out=[]; P=[np.asarray(p,'f8') for p in P]
    for i in range(len(P)-1):
        for j in range(k): t=j/k; q=r[i]+(r[i+1]-r[i])*t; out.append((*(P[i]*(1-t)+P[i+1]*t),q,q,q))
    return out+[(*P[-1],r[-1],r[-1],r[-1])]
def normales(p,f):
    a,b,c=p[f[:,0]],p[f[:,1]],p[f[:,2]]; g=np.cross(b-a,c-a); n=np.zeros_like(p)
    for i in range(3):
        for k in range(3): n[:,k]+=np.bincount(f[:,i],g[:,k],len(p))
    return norm(n)
class Campo:
    """distance field on a grid. L=[(x,y,z,rx,ry,rz)] joined with a soft edge of size k"""
    def __init__(s,L,vox,k=.025,sig=.7):
        L=np.array(L,'f8'); s.v=vox; m=4*vox+k; s.o=(L[:,:3]-L[:,3:]).min(0)-m; n=np.ceil(((L[:,:3]+L[:,3:]).max(0)+m-s.o)/vox).astype(int)+1; D=np.full(n,1e3,'f4')
        for q in L:
            c,r=q[:3],q[3:]; i0=np.maximum(np.floor((c-r-m-s.o)/vox).astype(int),0); i1=np.minimum(np.ceil((c+r+m-s.o)/vox).astype(int)+1,n); sl=tuple(slice(a,b) for a,b in zip(i0,i1))
            x,y,z=np.meshgrid(*[(np.arange(a,b)*vox+o-ce) for a,b,o,ce in zip(i0,i1,s.o,c)],indexing='ij',sparse=True)
            k0=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); k1=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)+1e-9; d=np.where(k0<.02,-r.min(),k0*(k0-1)/k1); e=D[sl]; kk=min(k,r.min()*(.7 if r.min()>.05 else .4)); h=np.clip(kk-np.abs(d-e),0,None)/kk; D[sl]=np.minimum(d,e)-h*h*kk*.25
        s.D=gaussian_filter(np.clip(D,-.4,.2),sig)
    def en(s,p): return map_coordinates(s.D,((p-s.o)/s.v).T,order=1,mode='nearest')
    def grad(s,p,e=None):
        e=e or s.v; return norm(np.stack([s.en(p+d)-s.en(p-d) for d in np.eye(3)*e],1))
    def piel(s):
        """surface nets: one vertex per cell that the surface crosses"""
        D=s.D; I=D<0; n=np.array(D.shape); c=np.zeros(n-1,'i4'); P=np.zeros((*(n-1),3),'f4')
        co=[(i,j,k) for i in(0,1) for j in(0,1) for k in(0,1)]; g=lambda M,q:M[tuple(slice(a,m-1+a) for a,m in zip(q,n))]
        for q in co:
            for ax in range(3):
                if q[ax]: continue
                w=list(q); w[ax]=1; a,b=g(D,q),g(D,w); x=(a<0)!=(b<0); t=np.where(x,a/(np.where(x,a-b,1)),0)
                c+=x
                for m in range(3): P[...,m]+=x*(q[m]+(t if m==ax else 0))
        on=c>0; idx=np.full(c.shape,-1,'i4'); idx[on]=np.arange(on.sum()); cel=np.stack(np.nonzero(on),1); p=(P[on]/c[on][:,None]+cel)*s.v+s.o; F=[]
        for ax in range(3):
            u,v=(ax+1)%3,(ax+2)%3; a=np.take(I,range(n[ax]-1),ax); b=np.take(I,range(1,n[ax]),ax); e=np.stack(np.nonzero(a!=b),1); e=e[(e[:,u]>0)&(e[:,v]>0)&(e[:,u]<n[u]-1)&(e[:,v]<n[v]-1)]; ins=a[tuple(e.T)]
            q=[]
            for du,dv in((1,1),(0,1),(0,0),(1,0)): w=e.copy(); w[:,u]-=du; w[:,v]-=dv; q.append(idx[tuple(w.T)])
            q=np.stack(q,1); q[~ins]=q[~ins][:,::-1]; F.append(q)
        q=np.concatenate(F); f=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
        for _ in range(2): p=p-s.grad(p)*np.clip(s.en(p),-s.v,s.v)[:,None]
        return p.astype('f8'),f
    def ao(s,p,n,H=(.02,.05,.10,.18)):
        o=np.zeros(len(p))
        for i,h in enumerate(H): o+=np.clip(h-s.en(p+n*h),0,h)/h*(.34,.30,.24,.18)[i]
        return np.clip(1-o,.08,1)
def malla(p,f,mat=0,tint=(0,0,0),ao=1.,n=None,hueso=0,bi=None,bw=None):
    p=np.asarray(p,'f8'); f=np.asarray(f,'i4').reshape(-1,3); N=len(p); t=np.zeros((N,3)); t[:]=tint; a=np.ones(N); a[:]=ao
    if bi is None: bi=np.zeros((N,4),'i4'); bi[:,0]=hueso; bw=np.zeros((N,4)); bw[:,0]=1
    return dict(p=p,n=normales(p,f) if n is None else n,f=f,tint=t,mat=np.full(N,mat,'f8'),ao=a,bi=bi,bw=bw)
def une(L):
    o={}; k=np.cumsum([0]+[len(m['p']) for m in L]); o['f']=np.concatenate([m['f']+d for m,d in zip(L,k)])
    for c in('p','n','tint','mat','ao','bi','bw'): o[c]=np.concatenate([m[c] for m in L])
    return o
def suaviza(p,f,w,n=6):
    E=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); a,b=E.T; N=len(p); d=np.bincount(a,minlength=N)+np.bincount(b,minlength=N)
    for _ in range(n): q=np.stack([np.bincount(a,p[b,i],N)+np.bincount(b,p[a,i],N) for i in range(3)],1)/np.maximum(d,1)[:,None]; p=p+(q-p)*w[:,None]
    return p
def mueve(m,M):
    M=np.asarray(M,'f8'); m=dict(m); m['p']=m['p']@M[:3,:3].T+M[:3,3]; m['n']=norm(m['n']@np.linalg.inv(M[:3,:3])); return m
def rejilla(a,b,cierra=False):
    """triangles of an a x b grid of points (index i*b+j)"""
    i,j=np.meshgrid(np.arange(a if cierra else a-1),np.arange(b-1),indexing='ij'); i,j=i.ravel(),j.ravel(); q=((i*b+j),((i+1)%a*b+j),((i+1)%a*b+j+1),(i*b+j+1)); return np.concatenate([np.stack([q[0],q[1],q[2]],1),np.stack([q[0],q[2],q[3]],1)])
def tubos(P,r,lados=6):
    """many tubes at once. P (K,n,3), r (K,n) or (n,) -> p,f and (K,n,lados) order"""
    P=np.asarray(P,'f8'); K,n,_=P.shape; r=np.broadcast_to(np.asarray(r,'f8'),(K,n)); d=norm(np.concatenate([P[:,1:2]-P[:,:1],P[:,2:]-P[:,:-2],P[:,-1:]-P[:,-2:-1]],1)); a=norm(np.cross(d,A(.13,.31,.94))); b=np.cross(d,a); w=TAU*np.arange(lados)/lados
    V=P[:,:,None]+(a[:,:,None]*np.cos(w)[:,None]+b[:,:,None]*np.sin(w)[:,None])*r[:,:,None,None]
    i,k=np.meshgrid(np.arange(n-1),np.arange(lados),indexing='ij'); i,k=i.ravel(),k.ravel(); q=(i*lados+k,i*lados+(k+1)%lados,(i+1)*lados+(k+1)%lados,(i+1)*lados+k); f=np.concatenate([np.stack([q[0],q[1],q[2]],1),np.stack([q[0],q[2],q[3]],1),np.array([[(n-1)*lados,(n-1)*lados+k,(n-1)*lados+k+1] for k in range(1,lados-1)])])
    return V.reshape(-1,3),(f[None]+np.arange(K)[:,None,None]*n*lados).reshape(-1,3)
def torno(perfil,ns=40):
    """lathe around +z. perfil=[(radius,z)]"""
    w=TAU*np.arange(ns)/ns; R=np.array(perfil,'f8'); V=np.stack([np.cos(w)[:,None]*R[:,0],np.sin(w)[:,None]*R[:,0],np.broadcast_to(R[:,1],(ns,len(R)))],-1).reshape(-1,3); return V,rejilla(ns,len(R),True)
def bola(r=1.,a=32,b=18): q=np.linspace(0,np.pi,b); return torno([(np.sin(x)*r,-np.cos(x)*r) for x in q],a)
def segd(p,a,b):
    a=np.array(a);b=np.array(b);d=b-a;t=np.clip(((p-a)@d)/(d@d),0,1); return np.linalg.norm(p-(a+t[:,None]*d),axis=1)
def cuatro(W):
    """(N,bones) weights -> best 4"""
    i=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,i,1); return i.astype('i4'),w/w.sum(1,keepdims=True)
