from scipy.ndimage import gaussian_filter
"""Wood frog that acts: sits, hops, holds things, blinks, freezes. looks to -y."""
from malla import *; from huesos import *; from ajolote import guarda,cuatro,tubo1
import math; R=math.radians
OJ=A(.215,-.135,.930); BR={'cuerpo':((0,.10,.16),(0,.02,.56),None),'cabeza':((0,0,.58),(0,-.06,1.0),'cuerpo')}
FD=((-.052,-.075),(-.018,-.115),(.022,-.112),(.060,-.070)); TD=((-.075,-.13),(-.02,-.20),(.045,-.20),(.095,-.13))
for s,n in((1,'L'),(-1,'R')):
    BR['parp'+n]=((s*OJ[0],OJ[1],OJ[2]),(s*OJ[0],OJ[1]-.1,OJ[2]),'cabeza'); BR['boca'+n]=((s*.20,-.27,.735),(s*.20,-.33,.735),'cabeza')
    BR['brazo'+n]=((s*.19,-.05,.50),(s*.30,-.24,.35),'cuerpo'); BR['ante'+n]=((s*.30,-.24,.35),(s*.27,-.40,.10),'brazo'+n); BR['mano'+n]=((s*.27,-.40,.10),(s*.28,-.52,.030),'ante'+n)
    BR['muslo'+n]=((s*.15,.12,.22),(s*.37,-.06,.29),'cuerpo'); BR['pierna'+n]=((s*.37,-.06,.29),(s*.33,.27,.055),'muslo'+n); BR['pie'+n]=((s*.33,.27,.055),(s*.42,.03,.030),'pierna'+n)
ZR={'mano'+n:(0,0,1) for n in 'LR'}|{'pie'+n:(0,0,1) for n in 'LR'}; ER=Esqueleto(BR,ZR); NR=len(ER.N); HI=ER.i
RAD={'cuerpo':.25,'cabeza':.27,'brazo':.060,'ante':.052,'mano':.055,'muslo':.10,'pierna':.062,'pie':.06}
def lados(k): return (1 if k[-1]=='L' else -1) if k[-1] in 'LR' else 0
def cuerpo_rana(vox,ella,campo=False,nalgas=False,suit=False):
    L=[(0,.05,.33,.265,.245,.26),(0,0,.50,.215,.185,.16),(0,-.05,.775,.375,.300,.190),(0,-.20,.745,.285,.200,.135),(0,-.06,.66,.27,.22,.12)]
    for s in(1,-1):
        L+=[(s*.205,-.085,.905,.135,.135,.125)]+limb([(s*.17,-.05,.50),(s*.30,-.24,.35),(s*.27,-.40,.10)],[.070,.052,.040],9)+[(s*.275,-.43,.062,.052,.050,.034)]
        for a,b in FD: L+=limb([(s*.275,-.43,.052),(s*(.28+a),-.43+b,.028)],[.024,.017],7)+[(s*(.28+a),-.43+b-.012,.030,.028,.028,.023)]
        L+=limb([(s*.13,.13,.21),(s*.25,.03,.27),(s*.37,-.06,.28)],[.115,.105,.078],8)+limb([(s*.37,-.06,.28),(s*.36,.11,.17),(s*.33,.27,.060)],[.074,.064,.044],8)+limb([(s*.33,.27,.055),(s*.39,.13,.042)],[.046,.042],7)
        for a,b in TD: L+=limb([(s*.39,.14,.040),(s*(.41+a),.13+b,.026)],[.030,.016],8)+[(s*(.41+a),.13+b-.012,.028,.026,.026,.021)]
    if nalgas: L+=[(s*.19,.27,.265,.255,.245,.245) for s in(1,-1)]      # cartoon gag: a huge behind, seen as she walks away
    c=Campo(L,vox,.030,.9)
    if campo: return c
    p,f=c.piel(); n=c.grad(p,.016); x,y,z=p.T; ax=np.abs(x)
    mz=.738-.030*(1-(ax/.30)**2)*0-.020*np.exp(-(ax/.12)**2)+.012*np.clip((ax-.16)/.12,0,1); fr=(y<-.02)&(ax<.335)&(z>.62); d=z-mz; q=np.exp(-(d/.0115)**2)*fr*np.clip((.335-ax)/.05,0,1); nar=np.exp(-((ax-.055)/.011)**2-((z-.835)/.010)**2)*(y<-.25); ao=c.ao(p,n)*(1-.45*q)*(1-.7*nar)
    p=suaviza(p-n*(q*.024+nar*.012)[:,None],f,np.clip(q*2.5,0,1)*.6,18)
    up=np.clip(n[:,2]*1.3+.35,0,1)[:,None]; lomo,barr,masc=((A(.30,.60,.16),A(.85,.86,.55),A(.12,.33,.10)) if ella else (A(.52,.235,.075),A(.90,.72,.46),A(.075,.030,.014)))
    vien=np.clip((-n[:,1]-.15)*1.6,0,1)*np.exp(-((z-.40)/.22)**2)*(ax<.24); garg=np.clip((.735-z)*14,0,1)*(z>.54)*(y<-.05); b=np.clip(vien+garg+np.clip(-n[:,2]*1.2-.2,0,1),0,1)[:,None]; col=lomo*(1-b)+barr*b
    m=np.exp(-((z-(.865-.10*np.clip((y+.30)/.4,0,1)))/.050)**2)*(ax>.13)*(z<.93)*np.clip((ax-.12)*14,0,1)*(z>.755); m=np.clip(m*1.5,0,1)[:,None]*(1-b); col=col*(1-m)+masc*m
    labio=(np.exp(-((z-.765)/.012)**2)*(ax>.10)*(y<.12)*(z>.7))[:,None]*.8; col=col*(1-labio)+barr*labio
    banda=np.zeros(len(p))
    for w in(.30,.62): banda+=np.exp(-((ax-(.37-.22*abs(w-.46)))/.10)**2)*np.exp(-((y+.06-.22*w)/.022)**2)*(z<.38)*(z>.05)
    banda=np.clip(banda,0,1)[:,None]*.75; col=col*(1-banda)+masc*1.6*banda; col=col*(1-.8*nar[:,None])
    if ella: ch=np.exp(-((ax-.235)/.05)**2-((z-.80)/.035)**2)*(y<-.1); col=col*(1-.7*ch[:,None])+A(.95,.28,.30)*.7*ch[:,None]
    D=[]; K=[k for k in ER.N if k[:4] not in('parp','boca')]
    for k in K: h,t,_=BR[k]; v=np.maximum(segd(p,h,t)/RAD[k.rstrip('LR')],.05); v[(lados(k)*x<-.01)&(lados(k)!=0)]=99; D.append(v)
    D=np.array(D); D[K.index('cabeza'),z>.70]=.01
    pt=lambda g:np.min([segd(p*A(1,1,1),A(q,1,1)*BR[k+'L'][0],A(q,1,1)*BR[k+'L'][1])/RAD[k] for k in g for q in(1,-1)],0); da,dl=pt(('brazo','ante','mano')),pt(('muslo','pierna','pie'))
    for k in K:
        if k[:-1] in('muslo','pierna','pie'): D[K.index(k),da<dl]=99
        if k[:-1] in('brazo','ante','mano'): D[K.index(k),dl<da]=99
    for k in('cuerpo','cabeza'): D[K.index(k),(z<.085)&(ax>.225)]=99      # toes never follow the belly
    w=1/D**5; w/=w.sum(0); w[w<.02]=0; W=np.zeros((len(p),NR)); W[:,[HI[k] for k in K]]=(w/w.sum(0)).T
    for s,n_ in((1,'L'),(-1,'R')): g=.75*np.exp(-((x-s*.235)/.09)**2-((z-.735)/.045)**2)*(y<-.03)*(x*s>0); W*=(1-g)[:,None]; W[:,HI['boca'+n_]]+=g
    bi,bw=cuatro(W); M=malla(p,f,10,col,ao,bi=bi,bw=bw)
    if suit:      # comic Cyclops suit: blue, yellow gloves, boots, belt and chest straps with a red X badge
        mano=(y<-.33)&(z<.19)&(ax>.17); bota=(z<.15)&(ax>.24)&~mano; traje=(z<.668)|mano|bota; az=A(.012,.055,.30); am=A(.90,.52,.006)
        tira=(np.abs(ax-np.abs(z-.475)*.95)<.024)&(ax<.20)&(y<0)&(z>.33)&(z<.62); cinto=(z>.335)&(z<.368)&(ax<.27); cuello=(z>.64)&(z<.668)
        insig=np.hypot(x,z-.475); roja=(insig<.058)&(y<0); equis=roja&((np.abs(np.abs(x)-np.abs(z-.475))<.011)|(insig>.047))
        col2=np.where((mano|bota|tira|cinto)[:,None],am,az); col2[cuello]=az*.5; col2[roja]=(.55,.006,.006); col2[equis]=am
        M['tint'][traje]=col2[traje]; M['mat'][traje]=16
    return M
def extras(ella):
    O=[]; V,F=bola(1,48,28)
    for s,n in((1,'L'),(-1,'R')):
        c=OJ*A(s,1,1); O.append(malla(V*.117+c,F,11,(.62,.36,.07) if not ella else (.35,.60,.25),hueso=HI['cabeza'])); d=norm(A(s*.20,-1,.02)); ax=norm(np.cross(d,A(0,0,1))); up=np.cross(ax,d); esf=lambda P,r0:norm(P)*r0; O.append(malla(esf(V[:,:1]*ax*.080+V[:,2:]*up*.074+d*.105,.1200)+(V[:,1:2]*d*.0015)+c,F,11,(.003,.003,.004),hueso=HI['cabeza']))
        for a,b,r in((.034,.036,.021),(-.030,-.030,.010)): O.append(malla(esf(V[:,:1]*ax*r+V[:,2:]*up*r+d*.110+ax*a*s*-1+up*b,.1222)+V[:,1:2]*d*.0012+c,F,11,(1.,1.,1.),hueso=HI['cabeza']))
        q=np.linspace(0,np.pi/2,14); P,G=torno([(np.sin(t)*.1275,np.cos(t)*.1275) for t in q][::-1],44); M=euler(R(-42),0,0)[0]; col=(.42,.19,.065) if not ella else (.26,.52,.15); O.append(malla(P@M.T+c,G,10,col,hueso=HI['parp'+n]))
        if ella:
            for w in np.linspace(-.9,.9,7): v=A(math.sin(w)*.128,-math.cos(w)*.128,0)@M.T*1.; b=c+v; t=norm(A(math.sin(w)*1.1,-1,.55)); p,f=tubos(np.array([[b,b+t*.035,b+t*.065+A(0,0,.02)]]),np.array([[.006,.005,.0015]]),6); O.append(malla(p,f,11,(.004,.004,.005),hueso=HI['parp'+n]))
    if ella:
        for s in(1,-1): O.append(malla(V*A(.085,.035,.060)@euler(0,s*.35,0)[0].T+A(s*.085,-.05,1.03),F,10,(.95,.10,.28),hueso=HI['cabeza']))
        O.append(malla(V*.036+A(0,-.07,1.03),F,10,(.98,.25,.42),hueso=HI['cabeza']))
    return une(O)
def rana(ella=False,nalgas=False,suit=False): return guarda('rana'+str(int(ella))+('n' if nalgas else '')+('s' if suit else ''),lambda:une([cuerpo_rana(.0072,ella,False,nalgas,suit),extras(ella)])|{})
def trozos(N=260,migas=700):
    """the frozen frog broken into ~1000 solid pieces. bi[:,0]=piece; cen (K,3), rad (K,). Outside = its skin (10), inside = frozen blood-red ice (42)"""
    from scipy.spatial import cKDTree
    rn=np.random.default_rng(11); c=cuerpo_rana(.0072,False,True); vox=.011; q=[np.arange(c.o[i],c.o[i]+c.D.shape[i]*c.v,vox) for i in range(3)]; G=np.stack(np.meshgrid(*q,indexing='ij'),-1); sh=G.shape[:3]; d=c.en(G.reshape(-1,3)).reshape(sh); dentro=np.nonzero(d.ravel()<vox)[0]; P=G.reshape(-1,3)[dentro]
    S=P[rn.choice(len(P),N,replace=False)]; W=P+np.stack([np.sin(P[:,(i+1)%3]*55+i*2.)+.6*np.sin(P[:,(i+2)%3]*131+i) for i in range(3)],1)*.011; dd,ii=cKDTree(S).query(W,2); lab=np.full(d.size,-1); lab[dentro]=ii[:,0]; lab=lab.reshape(sh)
    R_=rana(); arbol=cKDTree(R_['p']); O=[]; cen=[]; rad=[]
    def pon(p,f,mat,tint,ao,k):
        m=malla(p,f,0,tint,ao); m['mat']=mat; m['bi'][:,0]=k; O.append(m)
    for k in range(N):
        w=np.nonzero(lab==k)
        if len(w[0])<8: continue
        lo=np.maximum(np.min(w,1)-3,0); hi=np.minimum(np.max(w,1)+4,sh); sl=tuple(slice(a,b) for a,b in zip(lo,hi)); g=G[sl].reshape(-1,3); Wg=g+np.stack([np.sin(g[:,(i+1)%3]*55+i*2.)+.6*np.sin(g[:,(i+2)%3]*131+i) for i in range(3)],1)*.011
        dist=np.linalg.norm(Wg-S[k],axis=1); vec=cKDTree(S).query(Wg,2); otro=np.where(vec[1][:,0]==k,vec[0][:,1],vec[0][:,0]); celda=(dist-otro)/2+.0012
        t=Campo.__new__(Campo); t.v=vox; t.o=G[lo[0],lo[1],lo[2]]; t.D=np.maximum(d[sl].ravel(),celda).reshape(d[sl].shape).astype('f4'); t.D[[0,-1]]=np.maximum(t.D[[0,-1]],vox); t.D[:,[0,-1]]=np.maximum(t.D[:,[0,-1]],vox); t.D[:,:,[0,-1]]=np.maximum(t.D[:,:,[0,-1]],vox)
        if not (t.D<0).any(): continue
        p,f=t.piel()
        if len(f)<4: continue
        roja=c.en(p[f].mean(1))<-.0045; n=len(cen); _,j=arbol.query(p)
        if (~roja).any(): pon(p,f[~roja],R_['mat'][j],R_['tint'][j],R_['ao'][j],n)
        if roja.any(): q_=p[f[roja]].reshape(-1,3); pon(q_,np.arange(len(q_)).reshape(-1,3),np.full(len(q_),42.),(0,0,0),1.,n)
        cen.append(p.mean(0)); rad.append(np.linalg.norm(p-p.mean(0),axis=1).mean()*.75)
    E_=extras(False)
    for m_,sel in((E_,E_['p'][:,0]>0),(E_,E_['p'][:,0]<0)):      # both eyes fly off whole (the pocket is lost in the burst: it floated)
        f=m_['f'][sel[m_['f']].all(1)]; u,inv=np.unique(f,return_inverse=True); n=len(cen); pon(m_['p'][u],inv.reshape(-1,3),m_['mat'][u],m_['tint'][u],m_['ao'][u],n); cen.append(m_['p'][u].mean(0)); rad.append(.085)
    for k in range(migas):
        r=rn.uniform(.007,.022); v=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)],'f8')*r*rn.uniform(.45,1.5,(6,1)); f=np.array([(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]); o=S[rn.integers(N)]+rn.normal(0,.03,3); q_=(v[f].reshape(-1,3))+o; n=len(cen); pon(q_,np.arange(len(q_)).reshape(-1,3),np.full(len(q_),42. if rn.random()<.82 else 14.),(0,0,0),1.,n); cen.append(o); rad.append(r*.7)
    m=une(O); m['cen']=np.array(cen); m['rad']=np.array(rad); return m
def carambanos():
    r=np.random.default_rng(4); O=[]
    for (x0,x1,y,z,h) in((-.27,.27,-.305,.690,'cabeza'),(-.30,-.20,-.21,.80,'cabeza'),(.20,.30,-.21,.80,'cabeza'),(-.17,.17,-.15,.31,'cuerpo')):
        for x in np.arange(x0,x1,.045): l=r.uniform(.05,.15); yy=y+.55*x*x*3; P=np.array([[(x,yy,z),(x+.002,yy,z-l*.5),(x,yy,z-l)]]); p,f=tubos(P,np.array([[.015,.009,.001]]),8); O.append(malla(p,f,14,hueso=HI[h]))
    return une(O)
def visor_rana():
    zc,h,a0,rx,ry,yc=.945,.074,R(112),.350,.225,-.06; O=[]
    def up(rows,mat,a=a0): w=np.linspace(-a,a,91)[:,None]; z=np.array([q[0] for q in rows]); o=np.array([q[1] for q in rows]); V=np.stack([np.sin(w)*(rx+o),yc-np.cos(w)*(ry+o),np.broadcast_to(z,(91,len(z)))],-1).reshape(-1,3); O.append(malla(V,rejilla(91,len(z)),mat,hueso=HI['cabeza']))
    up([(zc-h,-.02),(zc-h,.030),(zc-h+.01,.040),(zc-.030,.044),(zc-.026,.022),(zc+.026,.022),(zc+.030,.044),(zc+h-.01,.038),(zc+h,.028),(zc+h,-.02)],2)
    for z in(zc-h,zc+h): up([(z+.011*math.sin(w),.032+.011*math.cos(w)) for w in np.linspace(0,TAU,11)],4)
    up([(zc-.027,.023),(zc+.027,.023)],5,R(108)); up([(zc-.010,.029),(zc+.010,.029)],6,R(107)); return une(O)
def bolsillo(suit=False):
    """small pocket sewn on the belly: open at the top (z .335), centre x=0"""
    by=lambda x,z:np.interp(z,[.12,.16,.20,.24,.28,.32,.36],[-.108,-.142,-.167,-.183,-.192,-.195,-.194])+1.6*x*x; a,b=33,17; x,k=np.meshgrid(np.linspace(-1,1,a),np.linspace(0,1,b),indexing='ij'); O=[]
    def pared(sal,mat,col,z0=0.):
        X=x*(.088+.022*np.clip(k*3,0,1)**.5); Z=.175+z0+(.160-z0)*k; Y=by(X,Z)-.005-sal*(1-x**4)*k**1.3; O.append(malla(np.stack([X,Y,Z],-1).reshape(-1,3),rejilla(a,b),mat,col,hueso=HI['cuerpo'])); return X,Y,Z
    pared(0.,10,((.10,.05,.002) if suit else (.05,.018,.008))); X,Y,Z=pared(.042,10,((.80,.45,.008) if suit else (.36,.14,.045))); q=lambda P,r,c:(lambda t:O.append(malla(t[0],t[1],10,c,hueso=HI['cuerpo'])))(tubos(np.array([P]),np.full((1,len(P)),r),8))
    q(np.stack([X[:,-1],Y[:,-1]-.002,Z[:,-1]],1),.008,((.45,.24,.004) if suit else (.24,.085,.03))); borde=np.concatenate([np.stack([X[0,::-1],Y[0,::-1],Z[0,::-1]],1),np.stack([X[1:,0],Y[1:,0],Z[1:,0]],1),np.stack([X[-1,1:],Y[-1,1:],Z[-1,1:]],1)]); q(borde,.006,((.45,.24,.004) if suit else (.24,.085,.03)))
    m=A(0,0,.255); I=borde*.86+m*.14; I[:,1]=np.interp(I[:,2],[.17,.34],[0,0])+by(I[:,0],I[:,2])-.005-.042*(1-(I[:,0]/.11)**4)*np.clip((I[:,2]-.175)/.16,0,1)**1.3-.003
    for i in range(2,len(I)-4,4): q(I[i:i+3],.0032,((.012,.05,.28) if suit else (.95,.80,.55)))
    return une(O)
class Rana:
    def __init__(s,k=0.): s.k=k; s.E=Esqueleto(BR,ZR); s.nuevo()
    def nuevo(s): s.polo={}; s.g={n:[A(q*.26,-.27,.085)[None],A(q*.29,-.39,.030)[None]] for n,q in(('L',1),('R',-1))}; s.p={n:[A(q*.33,.27,.055)[None],A(q*.42,.03,.030)[None]] for n,q in(('L',1),('R',-1))}; return s
    def brazo(s,n,wr,di): wr=np.atleast_2d(wr); s.g[n]=[wr,wr+np.atleast_2d(di)*.15]
    def pata(s,n,an,di): an=np.atleast_2d(an); s.p[n]=[an,an+np.atleast_2d(di)*.27]
    def pon(s,t,pitch=0,yaw=0,roll=0,lean=0,parp=0.,ceja=0.,boca=0.,resp=1.,G=None):
        """parp 0 open 1 closed · ceja sad brows · boca >0 sad, <0 smile · resp breathing · G (T,4,4) moves the whole animal"""
        t=np.atleast_1d(np.asarray(t,'f8')); T=len(t); E=s.E.empieza(T); b=np.sin(t*3.1+s.k)*resp; E.esc['cuerpo']=(1+.018*b,1+.028*b,1+.012*b); E.rot['cuerpo']=(lean,0,0); E.rot['cabeza']=(pitch+.018*np.sin(t*3.1+s.k-.7)*resp,yaw,roll); el={}; bl=np.exp(-(((t+s.k)%2.9-1.3)/.055)**2)*(np.asarray(resp)>.5); cl=np.clip(np.maximum(np.asarray(parp)+.10,bl),0,1); body=[None]
        def f(n,M):
            l=n[-1]; q=n[:-1]; si=1 if l=='L' else -1; Rr=ER.R[HI[n]][:3,:3]
            if n in('cuerpo',) and G is not None: return np.asarray(G)@M
            if q=='parp': M=M.copy(); M[:,:3,:3]=M[:,:3,:3]@(Rr.T@(euler(0,si*np.asarray(ceja)*.42*np.ones(T),0)@euler((R(118))*cl,0,0))@Rr); return M
            if q=='boca': M=M.copy(); M[:,:3,3]+=(M[:,:3,:3]@(Rr.T@A(0,0,1)))*(-.080*np.asarray(boca)*np.ones(T))[:,None]; return M
            w=lambda P:np.broadcast_to(P,(T,3)) if G is None else (np.asarray(G)[:,:3,:3]@np.broadcast_to(P,(T,3))[...,None])[...,0]+np.asarray(G)[:,:3,3]
            wd=lambda v:np.broadcast_to(v,(T,3)) if G is None else (np.asarray(G)[:,:3,:3]@v)
            if q in('brazo','muslo'):
                g=s.g if q=='brazo' else s.p; a=w(g[l][0]); el[q+l]=codo(M[:,:3,3],a,E.len[n],E.len['ante'+l if q=='brazo' else 'pierna'+l],wd(A(si*1.,.55,-.3) if q=='brazo' else s.polo.get(l,A(si*.9,-1.,.55)))); return apunta(M,el[q+l],E.len[n])
            if q in('ante','pierna'): return apunta(M,w((s.g if q=='ante' else s.p)[l][0]),E.len[n])
            if q in('mano','pie'):
                g=(s.g if q=='mano' else s.p)[l]; M=apunta(M,w(g[1])); M[:,:3,3]=w(g[0]); y=M[:,:3,1]; z=wd(A(0,0,1)) if q=='pie' or s.g[l][1][0,2]<.2 else wd(A(0,1,.0)); z=norm(z-y*(z*y).sum(1,keepdims=True)); M[:,:3,2]=z; M[:,:3,0]=np.cross(y,z); return M
        return E.resuelve(f)
    def rodilla(s,k):
        """0 = standing on two legs, 1 = one knee on the ground. Returns the height of the body: use it as z of G"""
        z=.20*(1-k)+.06*k; al=.07*math.sin(math.pi*k); th=math.pi*.93*k; s.pata('L',A(.30,.16-.34*k,.055+al-z),A(.18,-1.,-.09)); s.pata('R',A(-.30+.08*k,.16+.18*k,.055+.01*k+al-z),A(-.18-math.sin(th),-math.cos(th),-.09)); s.polo={'R':A(-.9+.65*k,-1.,.55-1.55*k)}; return z
    def rodillas(s,k):
        """0 = standing, 1 = both knees on the ground, wide apart. Returns the height of the body: use it as z of G"""
        z=.20*(1-k)+.06*k; al=.05*math.sin(math.pi*k); th=math.pi*.93*k
        for l,g in(('L',1),('R',-1)): s.pata(l,A(g*(.30+.03*k),.16+.18*k,.055+.01*k+al-z),A(g*(.18+math.sin(th)),-math.cos(th),-.09)); s.polo[l]=A(g*(.9-.25*k),-1.,.55-1.55*k)
        return z
    def cab(s): return s.E.P[:,HI['cabeza']]@ER.Ri[HI['cabeza']]

def franja(M,L,col,alfa=1.,halo=False,gordo=1.,abre=.02,zc=.945,ancho=.30,alto=.024,rx=.38,ry=.262,yc=-.06,lejos=.015,cx=0.):
    """the light of a visor: a flat band as wide as the slit, always perpendicular to the visor (goes where the head looks).
    M = head matrix (Rana.cab()); `lejos` = how strong it still is at the far end. Vertices for `adi`"""
    ns=40; w=TAU*np.arange(ns+1)/ns; c,s_=np.cos(w),np.sin(w); X=c*ancho; Y0=yc-np.sqrt(np.clip(1-(X/rx)**2,0,1))*ry; Z=s_*alto*gordo; N=np.stack([c*alto/ancho,0*w,s_],1); N/=np.linalg.norm(N,axis=1,keepdims=True); q=np.array([0,.25,1.,3.,8.,20.,L]); q=q[q<=L]; R=[];F=[]
    for z in q: k=1+abre*z; R.append(np.stack([cx+X*k,Y0*1.-z,zc+Z*k],1)); F.append(lejos+(1-lejos)*math.exp(-z/9.))
    R=np.array(R)@M[:3,:3].T+M[:3,3]; N=N@M[:3,:3].T; O=np.zeros((len(q)-1,ns,6,10))
    for j in range(len(q)-1):
        for k_,(a,o) in enumerate(((0,0),(0,1),(1,1),(0,0),(1,1),(1,0))): i=np.arange(ns)+o; O[j,:,k_,:3]=R[j+a][i]; O[j,:,k_,3:6]=np.asarray(col)*F[j+a]; O[j,:,k_,6]=2. if halo else alfa*F[j+a]; O[j,:,k_,7:]=N[i]
    return O.reshape(-1,10)

def corazon_real(hielo=False):
    """an anatomical heart: two ventricles down to a tilted apex, atria, great vessels, fat and coronary arteries"""
    L=[(-.008,0,.012,.112,.090,.092),(.006,-.004,-.038,.100,.082,.088),(.030,-.006,-.088,.072,.062,.072),(.052,-.008,-.128,.042,.040,.052),(.064,-.008,-.150,.022,.022,.028),
       (-.058,-.012,.004,.070,.068,.090),(-.088,.008,.074,.052,.052,.056),(.070,.016,.078,.050,.048,.048),(-.020,.026,.074,.066,.052,.052)]
    c=Campo(L,.0042,.030,.8); p,f=c.piel(); x,y,z=p.T; ao=c.ao(p,c.grad(p)); col=np.zeros((len(p),3))+A(.33,.012,.018)
    col[z>.052]=A(.17,.010,.035); surco=np.abs(x-(.012-z*.20+.010*np.sin(z*55))); grasa=np.clip(1-surco/.016,0,1)*(y<0)*(z<.07)+np.clip(1-np.abs(z-.050)/.012,0,1); col=col+(A(.72,.40,.08)-col)*(np.clip(grasa,0,1)*.62)[:,None]
    O=[malla(p,f,17,col,ao)]
    def curva(P,n=26):
        P=np.array(P,'f8'); t=np.linspace(0,len(P)-1,n); return np.stack([np.interp(t,np.arange(len(P)),gaussian_filter(P[:,k],0)) for k in range(3)],1)
    def suave(P): P=curva(P,40); P[1:-1]=gaussian_filter(P,(2.0,0))[1:-1]; return P
    def vaso(P,r0,r1,tinte):
        P=suave(P); r=np.linspace(r0,r1,len(P)); O.append(tubo1(P,r,17,14,tint=tinte)); d=norm(P[-1]-P[-2]); O.append(tubo1(np.array([P[-1]-d*.006,P[-1]+d*.004]),[r1*1.14,r1*1.14],17,14,tint=A(*tinte)*.8)); O.append(tubo1(np.array([P[-1]+d*.0041,P[-1]+d*.0052]),[r1*.62,r1*.62],17,14,tint=(.015,.001,.002)))
    vaso([(-.010,.004,.070),(-.016,.000,.130),(.004,.008,.172),(.048,.026,.176),(.078,.046,.140)],.033,.027,(.52,.045,.040))      # aorta
    for dx,z1 in((.000,.212),(.028,.214),(.052,.204)): vaso([(dx-.004,.012,.160),(dx+.004,.014,z1)],.012,.010,(.52,.045,.040))
    vaso([(.020,-.052,.056),(.030,-.050,.104),(.058,-.020,.128),(.110,.004,.134)],.029,.022,(.075,.075,.34))      # pulmonary trunk
    vaso([(-.092,.020,.080),(-.098,.022,.130),(-.100,.022,.190)],.027,.024,(.040,.055,.30)); vaso([(-.080,.020,-.030),(-.092,.040,-.085),(-.094,.046,-.120)],.024,.021,(.040,.055,.30))      # venae cavae
    def arteria(pts,r0,tinte):
        P=suave([(a,-.13,b) for a,b in pts])
        for _ in range(14): P=P-c.grad(P)*np.clip(c.en(P)-.0012,-.01,.01)[:,None]
        O.append(tubo1(P,np.linspace(r0,r0*.25,len(P)),17,8,tint=tinte))
    rj=(.42,.008,.008); az=(.045,.020,.17)
    arteria([(.004,.058),(.020,.020),(.010,-.020),(.034,-.062),(.040,-.105),(.060,-.142)],.0085,rj)
    for q in([(.018,.022),(.052,.004),(.070,-.030),(.074,-.062)],[(.012,-.022),(-.022,-.046),(-.030,-.084)],[(.032,-.060),(.062,-.078),(.066,-.108)],[(.008,.040),(.046,.038),(.090,.012)]): arteria(q,.0055,rj)
    for q in([(-.030,.052),(-.074,.040),(-.104,.002),(-.096,-.040)],[(-.074,.040),(-.062,-.004),(-.040,-.044),(.004,-.090)],[(-.104,.002),(-.070,-.026),(-.058,-.070)]): arteria(q,.0058,az)
    M=une(O)
    if hielo:
        g=M['tint']@A(.35,.55,.10); M['tint']=np.clip(A(.020,.14,.45)+g[:,None]*A(.55,1.7,2.3),0,1)
        M['tint'][g<.01]=(.004,.02,.07)
    return M
