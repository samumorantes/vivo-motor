"""The army of axolotls, same shots as the Blender film (film.py) to compare 1:1.   python ejercito.py foto 30,110 | video a-b out.mp4"""
import sys,time,random,math,numpy as np; from malla import *; from ajolote import *; from motor import *
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,'f8')-a)/(b-a),0,1)); lp=lambda a,b,t:A(*a)*(1-t)+A(*b)*t
CUT=[0,17,47,116,184,208,279,351,369,403,424,504,570,642,720,792,900,1000,1100]; plano=lambda f:next(i for i in range(18) if CUT[i]<=f<CUT[i+1])+1
FOG=A(.030,.080,.165)
class Ejercito:
    def __init__(s,W=1080,H_=1920,N=8):
        m=s.m=Motor(W,H_); s.N=N; s.niv=[m.carga(soldado(i)) for i in range(4)]; s.cor=[m.carga(c) for c in corazon()]
        g=malla([(-260,-80,0),(260,-80,0),(260,260,0),(-260,260,0)],[(0,1,2),(0,2,3)],30,n=np.tile(A(0,0,1),(4,1))); s.suelo=m.carga(g); s.monte=m.carga(s.montes())
        rn=random.Random(2); E=[]
        for j in range(60):
            y=1.7+j*1.45*(1+j*.004); n=int((3+y*.46)/1.62)+1
            for i in range(-n,n+1): x=(i+(.5 if j%2==0 else 0))*1.62+rn.uniform(-.14,.14); yy=y+rn.uniform(-.16,.16); v=rn.randrange(6); q=rn.uniform(.93,1.07); E.append((x,yy,0,q,rn.uniform(-.13,.13),v,rn.random(),1.))
        s.E=np.array(E); s.H=Pose(0); s.S=[Pose(i+1) for i in range(6)]; r=random.Random(3); s.ll=[(r.uniform(1.2,24),r.uniform(-.55,.55),r.uniform(0,9),r.uniform(.16,.34)) for _ in range(2600)]
    def montes(s):
        rn=random.Random(5); O=[]
        for k,(d,h,c) in enumerate(((95,7,(.006,.016,.034)),(135,15,(.013,.035,.075)),(190,30,(.020,.054,.112)))):
            V=[];F=[]; x=-240.
            if k==0:
                while x<240:
                    H_=h*rn.uniform(.55,1.15); y=d+rn.uniform(-5,5); q=len(V); V+=[(x-.18,y,0),(x+.18,y,0),(x,y,H_)]; F.append((q,q+1,q+2))
                    for j in range(13):
                        u=j/13; z=H_*(.12+.86*u); w=H_*.21*(1-u)**.85+.1; dz=H_*.10
                        for sg in(1,-1): q=len(V); V+=[(x,y,z+dz*.9),(x+sg*w*rn.uniform(.7,1.15),y,z-dz*rn.uniform(.25,.75)),(x,y,z-dz*.1)]; F.append((q,q+1,q+2))
                    x+=rn.uniform(.6,1.7)
            else:
                for i in range(501): X=-320+640*i/500; V+=[(X,d,-1),(X,d,max(1,h*(.45+.30*math.sin(X*.021+k*2)+.17*math.sin(X*.057+k)+.07*math.sin(X*.19)+.035*rn.random())))]
                for i in range(500): F+=[(2*i,2*i+2,2*i+3),(2*i,2*i+3,2*i+1)]
            O.append(malla(V,F,20,c,h*1.3))
        return une(O)
    def lluvia(s,f):
        e,to,*_=s.m.C; L=s._ll=getattr(s,'_ll',None) if hasattr(s,'_ll') else None
        if L is None: L=s._ll=np.array(s.ll)
        r,u,d=mira(e,to); yaw=math.atan2(-d[0],d[1]); z=(L[:,2]+9-(f/30*8.5)%9)%9-9*.42; x=L[:,1]*(L[:,0]+2); y=L[:,0]; w=.0011+.00022*y; sl=norm(A(.13,0,-1)); V=np.zeros((len(L),6,10)); c,q=math.cos(yaw),math.sin(yaw)
        for k,(sx,t) in enumerate(((-1,0),(1,0),(1,1),(-1,0),(1,1),(-1,1))): X=x+sx*w+sl[0]*L[:,3]*t; Z=z+sl[2]*L[:,3]*t; V[:,k,0]=X*c-y*q+e[0]; V[:,k,1]=X*q+y*c+e[1]; V[:,k,2]=Z+e[2]
        V[:,:,3:7]=A(.45,.68,1,0)*.42*.38; V[:,:,6]=.38; V=V[(V[:,:,2]>0).all(1)]; return V.reshape(-1,10)
    def rayos(s,P,D_,r,L,k,col,alfa,halo):
        """cones of light. P,D (n,3)"""
        n=len(P); a=norm(np.cross(D_,A(.01,.02,1.))); b=np.cross(D_,a); ns=20 if n<4 else 5; w=TAU*np.arange(ns+1)/ns; V=[]
        zz=((0,.55),(.4,1),(L,k)); R_=[(P+D_*z)[:,None]+(a[:,None]*np.cos(w)[:,None]+b[:,None]*np.sin(w)[:,None])*(np.asarray(r).reshape(-1,1,1)*q) for z,q in zz]; N_=a[:,None]*np.cos(w)[:,None]+b[:,None]*np.sin(w)[:,None]; out=np.zeros((2,n,ns,6,10))
        for j in range(2):
            for k_,(q,o) in enumerate(((0,0),(0,1),(1,1),(0,0),(1,1),(1,0))): i=np.arange(ns)+o; out[j,:,:,k_,:3]=R_[j+q][:,i]; out[j,:,:,k_,7:]=N_[:,i]
        out[...,3:6]=col; out[...,6]=2. if halo else alfa; return out.reshape(-1,10)
    def chispas(s,L,col):
        if not L: return np.zeros((0,10))
        P=np.array([[p,p+d*.5,p+d] for p,d,r in L]); r=np.array([[q*.3,q,q*.2] for _,_,q in L]); p,f=tubos(P,r,4); V=np.zeros((f.size,10)); V[:,:3]=p[f.ravel()]; V[:,3:6]=col; V[:,6]=1; return V
    def cuadro(s,f):
        m=s.m; t=f/30; n=plano(f); fire=1. if n in(9,10) else 0.; ch=float(ss(11.72,12.28,t)) if n==8 else 0; k=1+.9*ch+.5*fire*(1+.12*math.sin(f*2.3)); T=np.array([t,t+.5/30]); H_=s.H.nuevo(); kw={}; cor=[]; tr=[]; sh=0.
        if n==1: k=(.05 if f==0 else 0)+ss(0,.10,t)*(1+1.8*math.exp(-((t-.16)/.12)**2))
        def ola(u): q=ss(0,.35,u); sw=np.sin(T*9.5); H_.brazo('L',np.stack([.60+.05*sw,0*T-.44,0*T+.78],1),np.stack([.30+.55*sw,0*T-.35,0*T+.85],1),np.full(2,q))
        c=None
        if n==1: u=f/16; c=(lp((.02,-1.62,1.10),(.0,-1.86,1.09),u),(0,0,1.085),62,1.25,4)
        elif n==2: u=(f-17)/29; ola(u); kw=dict(roll=.05,yaw=.05); c=(lp((.42,-4.75,1.02),(.30,-4.45,1.02),u),(.07,0,.80),48,4.3,2.4)
        elif n==3: u=(f-47)/68; q=float(ss(0,1,u))**1.25; c=(lp((.05,-1.95,1.12),(0,-9.2,5.4),q),lp((0,0,1.0),(0,7.5,.2),q),50-12*q,1.6+8*q,2.8+4*q)
        elif n==5:
            u=(f-184)/23; q=float(ss(.0,.35,u)*(1-ss(.78,1,u)))
            for z,g in(('L',1),('R',-1)): H_.brazo(z,A(g*.672,.0,1.10),A(-g*.10,-1,.02),q); H_.agarra(z,(-g,-.1,0),.62,.75,q)
            kw=dict(pitch=.16*(1-ss(.3,.8,u)),lean=.10*(1-ss(.2,.8,u))); c=(lp((-.35,-4.7,.95),(-.15,-4.2,1.02),u),(0,0,.84),48,4.0,2.4)
        elif n==7:
            u=(f-279)/71; jn=float(ss(9.45,10.30,t)*(1-ss(10.75,11.15,t))); sep=.105*(1-jn)+.002; bt=sum(math.exp(-((t-b)/.05)**2) for b in(9.52,9.65,10.24,10.37,10.83,10.96,11.38,11.51)); C=A(0,-.50,.60)
            for i,g in enumerate((1,-1)): M=np.eye(4); M[:3,:3]=euler(R(90)-.08,g*.22*(1-jn),0)[0]*(1.12+.05*bt); M[:3,3]=C+A(g*sep,0,.02+.004*bt); cor.append(M)
            for z,g in(('L',1),('R',-1)): p=C+A(g*(sep+.236),.125,.040); H_.g[z]=[p[None],(p+A(-g*.05,-.3,0))[None]]; H_.agarra(z,(-g,0,0),1.02,1.05)
            kw=dict(pitch=.20+.08*ss(10.8,11.5,t)); c=(lp((.16,-4.1,.92),(-.05,-3.25,.88),float(ss(0,1,u))),(0,-.1,.83),50,3.2,2.8)
        elif n==8: u=(f-351)/17; kw=dict(pitch=.22-.52*ss(0,.85,u),shake=ch*.8,lean=-.06*u); c=(lp((0,-4.9,1.0),(0,-4.5,.98),u),(0,0,.95),46,4.3,2.6); sh=.004*ch
        elif n==9: u=(f-369)/33; rc=math.exp(-u*6); kw=dict(pitch=-.30-.10*rc,shake=1.,lean=-.10-.12*rc,yaw=.05); q=float(ss(-.2,1,u)); c=(lp((.55,-4.7,1.22),(.85,-6.0,1.42),q),lp((.05,0,1.30),(.05,0,1.55),u),36,4.8,3.5); sh=.016*(1-.6*u)
        elif n==10: u=(f-403)/20; kw=dict(pitch=-.32,shake=1.,lean=-.10); c=(lp((-1.3,-8.0,3.2),(1.5,-11.5,4.3),u),lp((0,3,2.0),(0,5,2.4),u),33,9,6); sh=.012
        else: u=(f-720)/71; ola(u*2.4); kw=dict(roll=-.05+.03*math.sin(t*3),yaw=.04,pitch=.05); c=(lp((-.10,-4.7,1.0),(.10,-3.75,1.0),float(ss(0,1,u))),(.09,0,.82),48,4.0,2.4)
        e,to,le,fo,fs=c; j=A(math.sin(t*1.9)*.010+sh*math.sin(f*2.9),0,math.sin(t*2.7+1)*.008+sh*math.sin(f*3.7+1)); m.cam(A(*e)+j,A(*to)+j*.5,le,fo,fs); m.t=t; m.fire=fire; m.power=float(k); m.fog=FOG*(1-.3*fire)+A(.30,.075,.018)*.3*fire
        Ms=[H_.pon(T,**kw)]+[p.pon(T,pitch=(-.10*ch if n==8 else -.30 if fire else 0),shake=fire,amp=1.25) for p in s.S]; I=np.broadcast_to(np.eye(4),(2,1,4,4)); C_=[np.broadcast_to(M,(2,1,4,4)) for M in cor]; Bn=np.concatenate(Ms+[I]+C_,1); m.huesos(Bn[0],Bn[1]); id_=7*NB
        m.luces=[]; m.luz((-3,5,5),(0,.3,.9),3,900,(.32,.58,1),True); m.luz((3.4,3.4,3.6),(0,0,.9),2,480,(.4,.66,1),True); m.luz((-2.0,-3.6,2.6),(0,0,.8),2.4,135,(1,.80,.72),True,False); m.luz((0,24,26),(0,18,0),30,9000,(.36,.58,1)); m.luz((0,1,14),(0,9,0),16,1500,(1,.70,.62))
        if fire or ch: m.luz((0,-3.2,3.2),(0,3,.6),5,150*fire+25*ch,(1,.42,.08),False,False); m.luz((0,14,16),(0,14,0),30,5000*fire,(1,.38,.06))
        E=s.E.copy(); E[:,5]=(E[:,5]+1)*NB; r,u_,d=mira(m.C[0],m.C[1]); q=E[:,:3]+A(0,0,.7)-m.C[0]; z=q@d; fy=le/18; fx=fy*m.h/m.w; on=(z>.2)&(np.abs(q@r)*fx<z+1.4*fx)&((q@u_)*fy<z+1.4*fy)&(-(q@u_)*fy<z*1.6+1.4*fy); px=1.35*fy/np.maximum(z,.1)*m.h/2; he=np.array([[0,0,0,1,0,0,.6,0]]); L=[]; q=(1e9,1300,480,160,0); N_=[on&(px<=q[i])&(px>q[i+1]) for i in range(4)]; L.append((s.niv[0],np.concatenate([he,E[N_[0]]]),True,s.niv[1])); o=np.argsort(z)
        for i in(1,2,3): b=o[N_[i][o]]; nr=b[(E[b,1]<4.2)]; fr=b[E[b,1]>=4.2]; v=s.niv[min(i+1,3)]; L.append((s.niv[i],E[nr],True,v)); L.append((s.niv[i],E[fr],False,v))
        for i,_ in enumerate(cor): L.append((s.cor[i],[[0,0,0,1,0,id_+1+i,.5,0]],True))
        L+=[(s.suelo,[[0,0,0,1,0,id_,0,0]],False,None),(s.monte,[[0,0,0,1,0,id_,0,0]],False)]; ad=[s.lluvia(f)]
        if fire:
            up=R(19) if n==9 else R(30); 
            def ranura(M): p=M[:3,:3]@A(0,HC[1]-HR[1]-.012,1.115)+M[:3,3]; q=M[:3,:3]@A(0,-1,0); q[2]=0; q=norm(q); return p,q*math.cos(up)+A(0,0,math.sin(up))
            p,d_=ranura(H_.cab()[0]); w=1.25*(1+.10*math.sin(f*2.7)); X=[ranura(x.cab()[0]) for x in s.S]; v=s.E[:,5].astype(int); PP=np.array([x[0] for x in X])[v]*s.E[:,3:4]+s.E[:,:3]; DD=np.array([x[1] for x in X])[v]; rr=.0085*(1.3+.2*np.sin(f*2.1+v)); o=np.argsort(-PP[:,1])
            b=s.rayos(PP[o],DD[o],rr[o],60,1+.05*60*.12,A(1,.27,.008)*1.9,1.,False); ad+=[b,s.rayos(p[None],d_[None],.040*w,40,1+.40*40*.12,A(1,.27,.008)*1.9,1.,False),s.rayos(p[None],d_[None],.040*w*3.4,40,1+.40*40*.12,A(1,.12,.002)*.9,0.,True)]
            rn=np.random.default_rng(int(f*7)); q=rn.uniform(.1,2.6,60); vv=rn.normal(size=(60,3))*(.04+.09*q)[:,None]; ad.append(s.chispas([(p+d_*a+b_,b_*.25+d_*.05,r_) for a,b_,r_ in zip(q,vv,rn.uniform(.002,.005,60))],A(1,.55,.12)*14))
        s.L=L; m.dibuja(L,np.concatenate(ad),s.N)
if __name__=='__main__':
    import cv2; O=sys.argv[1:]; S_='out'
    if O[0]=='foto':
        X=Ejercito(1080,1920,int(O[2]) if len(O)>2 else 8); r=[]
        for f in map(int,O[1].split(',')):
            t=time.time(); X.cuadro(f); X.m.c.finish(); d=time.time()-t; im=X.m.foto()[...,::-1].copy(); cv2.imwrite(f'{S_}/v{f}.png',im); b=cv2.imread(f'../externos/ajolote/ejercito/pruebas/b2p/{f:04d}.png'); print(f,round(d*1e3),'ms',im.mean((0,1)).round(),b.mean((0,1)).round()); r.append(np.vstack([cv2.resize(b,(405,720),interpolation=3),cv2.resize(im,(405,720),interpolation=3)]))
        X.m.reloj={}; X.cuadro(30); print({k:round(v*1e3) for k,v in X.m.reloj.items()},'ms'); X.m.reloj=None
        cv2.imwrite(S_+'/vs.jpg',np.hstack(r))
    if O[0]=='video':
        a,b=map(int,O[1].split('-')); W=int(O[3]) if len(O)>3 else 1080; N=int(O[4]) if len(O)>4 else 8; X=Ejercito(W,W*16//9,N); X.cuadro(a); v=Video(X.m,O[2]); t=time.time(); n=0
        for f in range(a,b+1):
            if plano(f) in(4,6,11,12,13,14,16,17,18): continue
            X.cuadro(f); v.pon(); n+=1
        v.fin(); t=time.time()-t; print(n,'fotos',round(t,1),'s',round(t/n*1e3),'ms por foto',round(n/30/t,2),'x tiempo real')
