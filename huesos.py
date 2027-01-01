"""Skeleton: rest bones -> pose -> skin matrices. Everything works on a batch of moments (T) at once."""
import numpy as np
I4=np.eye(4)
def reposo(a,b,zdir=None):
    """rest matrix of a bone, y along the bone (same convention as Blender, so old poses can be reused)"""
    a,b=np.array(a,'f8'),np.array(b,'f8'); x,y,z=v=(b-a)/np.linalg.norm(b-a); th=1+y
    if th>6e-3: X=np.array([1-x*x/th,-x,-x*z/th]); Z=np.array([-x*z/th,-z,1-z*z/th])
    else: X=np.array([-1.,0,0]); Z=np.array([0,0,1.])
    if zdir is not None: Z=np.array(zdir,'f8'); Z=Z-v*(Z@v); Z/=np.linalg.norm(Z); X=np.cross(v,Z)
    M=np.eye(4); M[:3,0],M[:3,1],M[:3,2],M[:3,3]=X,v,Z,a; return M
def euler(x,y,z):
    """XYZ euler, arrays (T,) -> (T,3,3)"""
    x,y,z=np.broadcast_arrays(*[np.atleast_1d(np.asarray(q,'f8')) for q in(x,y,z)]); cx,sx,cy,sy,cz,sz=np.cos(x),np.sin(x),np.cos(y),np.sin(y),np.cos(z),np.sin(z)
    return np.stack([cy*cz,sx*sy*cz-cx*sz,cx*sy*cz+sx*sz,cy*sz,sx*sy*sz+cx*cz,cx*sy*sz-sx*cz,-sy,sx*cy,cx*cy],-1).reshape(-1,3,3)
def gira(u,v):
    """smallest rotation that takes direction u to v, (T,3)"""
    c=(u*v).sum(-1); w=np.cross(u,v); K=np.zeros((len(u),3,3)); K[:,0,1],K[:,0,2],K[:,1,0],K[:,1,2],K[:,2,0],K[:,2,1]=-w[:,2],w[:,1],w[:,2],-w[:,0],-w[:,1],w[:,0]; return np.eye(3)+K+K@K/np.maximum(1+c,1e-4)[:,None,None]
class Esqueleto:
    def __init__(s,B,zdir={}):
        """B={name:(head,tail,parent)}, parents first"""
        s.N=list(B); s.i={n:k for k,n in enumerate(s.N)}; s.par=[s.i[B[n][2]] if B[n][2] else -1 for n in s.N]; s.B=B; s.R=np.stack([reposo(*B[n][:2],zdir.get(n)) for n in s.N]); s.Ri=np.linalg.inv(s.R); s.L=np.stack([s.Ri[p]@s.R[k] if p>=0 else s.R[k] for k,p in enumerate(s.par)]); s.len={n:np.linalg.norm(np.subtract(B[n][1],B[n][0])) for n in s.N}
    def empieza(s,T): s.T=T; s.rot={}; s.esc={}; s.fija={}; return s
    def resuelve(s,brazos=None):
        """-> skin matrices (T,bones,4,4). s.rot[name]=(x,y,z); s.esc[name]=(x,y,z); brazos(name,M)->M or None changes a bone once its parent is known"""
        P=np.zeros((s.T,len(s.N),4,4)); s.P=P
        for k,n in enumerate(s.N):
            M=(P[:,s.par[k]] if s.par[k]>=0 else np.broadcast_to(I4,(s.T,4,4)))@s.L[k]
            if n in s.rot: M=M.copy(); M[:,:3,:3]=M[:,:3,:3]@euler(*s.rot[n])
            if brazos:
                q=brazos(n,M); M=M if q is None else q
            if n in s.esc: M=M.copy(); M[:,:3,:3]*=np.stack(np.broadcast_arrays(*[np.asarray(e,'f8')*np.ones(s.T) for e in s.esc[n]]),-1)[:,None]
            P[:,k]=M
        return P@s.Ri
def limpia(M):
    """remove scale"""
    M=M.copy(); M[:,:3,:3]/=np.linalg.norm(M[:,:3,:3],axis=1,keepdims=True); return M
def apunta(M,to,largo=None):
    """turn bone matrix so y looks at point `to`; with largo, stretch until it arrives"""
    d=to-M[:,:3,3]; L=np.linalg.norm(d,axis=1); M=limpia(M); M[:,:3,:3]=gira(M[:,:3,1],d/L[:,None])@M[:,:3,:3]
    if largo: M[:,:3,1]*=(L/largo)[:,None]
    return M
def codo(sh,wr,l1,l2,pole):
    """two-bone arm: elbow point"""
    d=wr-sh; L=np.linalg.norm(d,axis=1); m=np.maximum(1,L/(l1+l2)*1.001); l1=l1*m; l2=l2*m; a=(l1*l1-l2*l2+L*L)/(2*L); h=np.sqrt(np.maximum(0,l1*l1-a*a)); dn=d/L[:,None]; p=pole-dn*(pole*dn).sum(1,keepdims=True); p/=np.linalg.norm(p,axis=1,keepdims=True); return sh+dn*a[:,None]+p*h[:,None]
def camina(E,P,pies):
    """no sliding: from the posed feet, gives the height and the forward distance (T,) of the body. P (T,bones,4,4) skin matrices, pies=[(bone,point)].
    The foot that is lowest is glued to the ground; the body moves exactly what that foot goes back."""
    F=np.stack([(P[:,E.i[b],:3,:3]@np.array(p))+P[:,E.i[b],:3,3] for b,p in pies],1); k=F[...,2].argmin(1); z=-F[...,2].min(1); T=len(P); i=np.arange(1,T); q=k[:-1]; dy=np.zeros((T,2)); dy[1:]=-(F[i,q,:2]-F[i-1,q,:2]); return z,np.cumsum(dy,0)
