"""An octopus, to prove that the engine works with any animal: ellipsoids + bones + a movement."""
from malla import *; from huesos import *; from ajolote import guarda,cuatro
import math
NT=9; BO={'cuerpo':((0,0,.30),(0,0,.60),None),'cab':((0,0,.60),(0,.10,1.05),'cuerpo')}; AN=[(i+.5)*TAU/8 for i in range(8)]
def pt(i,u): a=AN[i]; r=.17+1.02*u; return A(math.sin(a)*r,-math.cos(a)*r,.24*(1-u)**2.2+.055*(1-u)+.018)
for i in range(8):
    for j in range(NT): BO[f't{i}_{j}']=(tuple(pt(i,j/NT)),tuple(pt(i,(j+1)/NT)),'cuerpo' if j==0 else f't{i}_{j-1}')
EP=Esqueleto(BO,{n:(0,0,1) for n in BO if n[0]=='t'}); NBP=len(EP.N)
def forma(vox=.0085):
    def f():
        L=[(0,.13,.93,.33,.36,.37),(0,.02,.66,.24,.23,.20),(0,0,.38,.23,.23,.17)]+[(s*.185,-.13,.70,.105,.105,.105) for s in(1,-1)]
        for i in range(8): L+=limb([pt(i,u) for u in np.linspace(0,1,12)],list(.088*(1-np.linspace(0,1,12))**.8+.012),6)
        c=Campo(L,vox,.05,.9); p,f=c.piel(); n=normales(p,f); ao=c.ao(p,n); D=[]
        for k in EP.N: h,t,_=BO[k]; q=segd(p,h,t); D.append(np.maximum(q/(.24 if k=='cuerpo' else .33 if k=='cab' else .07),.05))
        D=np.array(D); an=np.arctan2(p[:,0],-p[:,1]); rr=np.hypot(p[:,0],p[:,1])
        for k,nm in enumerate(EP.N):
            if nm[0]=='t': d=np.abs((an-AN[int(nm[1])]+np.pi)%TAU-np.pi); D[k,(d>TAU/16+.05)&(rr>.26)]=99
        w=1/D**5; w/=w.sum(0); w[w<.02]=0; bi,bw=cuatro((w/w.sum(0)).T); u=np.clip((p[:,2]-.02)/.9,0,1)[:,None]; col=A(.72,.13,.045)*(1-u)+A(.88,.22,.07)*u; und=np.clip(-n[:,2]*1.5,0,1)[:,None]*(p[:,2]<.4)[:,None]; col=col*(1-und)+A(.95,.55,.38)*und; O=[malla(p,f,10,col,ao,bi=bi,bw=bw)]; V,F=bola(1,40,24)
        for s in(1,-1):
            c_=A(s*.195,-.175,.715); d=norm(A(s*.42,-1,.10)); O.append(malla(V*.082+c_,F,11,(.80,.62,.16),hueso=0)); ax=norm(np.cross(d,A(0,0,1))); up=np.cross(ax,d); q=V[:,:1]*ax*.050+V[:,2:]*up*.017+V[:,1:2]*d*.010; O.append(malla(q+c_+d*.077,F,11,(.004,.003,.004),hueso=0))
        return une(O)
    return guarda('pulpo'+str(vox),f)
def mueve_pulpo(t,k=0.,v=1.):
    t=np.atleast_1d(t); E=EP.empieza(len(t)); q=t*2.2*v+k; E.rot['cuerpo']=(.05*np.sin(q),.05*np.sin(q*.7),0); E.rot['cab']=(.10*np.sin(q-.7),.09*np.sin(q*.8-.5),0); s=1+.035*np.sin(q*1.3); E.esc['cab']=(s,s,1/s)
    for i in range(8):
        for j in range(NT): h=q+i*2.4-j*.62; g=.35+j/NT; E.rot[f't{i}_{j}']=(.17*g*np.maximum(-.04,np.sin(h)),0,.26*g*np.sin(h*.8+i))
    return E.resuelve()
