"""The axolotl: skin, gills, armour, bones and movements. Same proportions as externos/ajolote/ejercito/blender/ajo.py."""
import numpy as np,math,random,hashlib,os
from malla import *; from huesos import *
R=math.radians; PIEL,BRAN,NEGRO,PETO,ORO,LUZ,NUCLEO,OJO,LAGR,COR=range(10)
FD=((-.070,-.050,.125),(-.026,-.042,.178),(.026,-.028,.180),(.074,-.005,.150))
def FI(s): return [((s*(.475+dx*.55),-.138+dy*.35,.185),(s*(.475+dx*1.75),-.150+dy*1.3,.185-l)) for dx,dy,l in FD]
B={'cadera':((0,.02,.30),(0,.02,.48),None),'torso':((0,.02,.48),(0,0,.74),'cadera'),'cabeza':((0,0,.76),(0,0,1.22),'torso'),'cola1':((0,.16,.26),(0,.46,.15),'cadera'),'cola2':((0,.46,.15),(0,.85,.10),'cola1')}
ZD={}
for s,n in((1,'L'),(-1,'R')):
    B['brazo'+n]=((s*.24,0,.65),(s*.37,-.02,.48),'torso'); B['ante'+n]=((s*.37,-.02,.48),(s*.45,-.10,.31),'brazo'+n); B['mano'+n]=((s*.45,-.10,.31),(s*.48,-.14,.17),'ante'+n); ZD['mano'+n]=(0,1,0)
    for k,(q0,q1) in enumerate(FI(s)): m_=tuple((a+b)/2 for a,b in zip(q0,q1)); B[f'dedo{k}{n}']=(q0,m_,'mano'+n); B[f'fal{k}{n}']=(m_,q1,f'dedo{k}{n}'); ZD[f'dedo{k}{n}']=ZD[f'fal{k}{n}']=(0,1,0)
    B['pierna'+n]=((s*.13,0,.30),(s*.17,-.03,.10),'cadera'); B['pie'+n]=((s*.17,-.03,.10),(s*.18,-.24,.05),'pierna'+n)
HC=A(0,-.03,1.03); HR=(.60,.42,.315); G=[(.50,.10,1.17,R(38)),(.55,.09,1.04,R(8)),(.52,.09,.92,R(-22))]
for s,n in((1,'L'),(-1,'R')):
    for i,(x,y,z,a) in enumerate(G):
        l=(.50,.50,.38)[i]; p=A(s*x,y,z); d=A(s*math.cos(a),.30,math.sin(a)); m=p+d*l*.45; e=p+d*l+A(-s*.03,.03,.07); B[f'br{n}{i}a']=(tuple(p),tuple(m),'cabeza'); B[f'br{n}{i}b']=(tuple(m),tuple(e),f'br{n}{i}a')
E0=Esqueleto(B,ZD); H=E0.i; NB=len(E0.N)
def pesos(p):
    rad={'cadera':.23,'torso':.21,'cabeza':.30,'cola1':.10,'cola2':.06}; N=[n for n in B if not n.startswith('br') or n.startswith('brazo')]; D=[]
    for n in N:
        k=n.rstrip('LR').rstrip('0123'); r=rad.get(n) or {'brazo':.075,'ante':.06,'mano':.06,'pierna':.12,'pie':.08,'dedo':.022,'fal':.022}[k]; D.append(np.maximum(segd(p,B[n][0],B[n][1])/r,.05))
    D=np.array(D); D[N.index('cabeza'),p[:,2]>.80]=.01; fin=lambda k:k[:4] in('mano','dedo') or k[:3]=='fal'
    for i,k in enumerate(N):
        if k[-1] in 'LR': D[i,p[:,0]*(1 if k[-1]=='L' else -1)<.02]=99
        if fin(k): D[i,np.abs(p[:,0])<.315]=99
    w=1/D**5; w/=w.sum(0); w[w<.02]=0; W=np.zeros((len(p),NB)); W[:,[H[k] for k in N]]=w.T; return cuatro(W/W.sum(1,keepdims=True))
def cuerpo(vox=.010):
    L=[(*HC,*HR),(0,-.10,.94,.50,.33,.20),(0,0,.74,.20,.18,.14),(0,0,.60,.235,.19,.20),(0,-.015,.40,.262,.235,.20),(0,.02,.29,.23,.20,.13)]+limb([(0,.14,.27),(0,.40,.16),(0,.66,.10),(0,.90,.085)],[.13,.085,.052,.02],12)
    for s in(1,-1):
        L+=limb([(s*.19,0,.665),(s*.29,-.005,.60),(s*.37,-.02,.48),(s*.42,-.07,.38),(s*.455,-.11,.28)],[.075,.066,.057,.056,.045],9)+[(s*.475,-.135,.215,.064,.042,.062)]
        for a,b in FI(s): a,b=A(*a),A(*b); L+=limb([a,a*.45+b*.55+A(s*.004,.004,0),b],[.027,.0225,.0245],11)
        L+=limb([(s*.12,.01,.30),(s*.17,-.02,.12)],[.135,.095],8)+limb([(s*.17,-.02,.10),(s*.18,-.14,.062)],[.088,.070],8)
        for k in(-1.5,-.5,.5,1.5): L+=limb([(s*.18+k*.040,-.14,.055),(s*.18+k*.058,-.255+abs(k)*.018,.040)],[.036,.040],7)
    c=Campo(L,vox,.030,max(.7,.011/vox)); p,f=c.piel(); n=c.grad(p,.018); x,y,z=p.T
    mz=.925+.10*(np.abs(x)/.5)**2.6; fr=(y<.10)&(np.abs(x)<.52)&(z>.80); d=z-mz; w=max(.013,vox); q=np.exp(-(d/w)**2)*fr*np.clip((.52-np.abs(x))/.05,0,1); lip=np.exp(-((d+.030)/.022)**2)*fr*np.clip((.50-np.abs(x))/.08,0,1)
    ao=c.ao(p,n)*(1-.5*q); p=p-n*(q*.028)[:,None]+n*(lip*.010)[:,None]; p=suaviza(p,f,np.clip((q+lip)*2.5,0,1)*.6,int(26*(.0085/vox)**2)+1)
    gu=np.exp(-((np.abs(p[:,0])-.50)/.05)**2)*np.exp(-((z-1.04)/.16)**2)*(y>0); ba=np.clip((-n[:,1]-.25)*1.4,0,1)*np.exp(-((z-.42)/.2)**2)*(np.abs(x)<.25)+.75*np.clip((.93-z)*9,0,1)*fr; tip=np.clip((.20-z)*8,0,1)*(np.abs(x)>.36)+np.clip((-.16-y)*9,0,1)*(z<.12)
    bi,bw=pesos(p); return malla(p,f,PIEL,np.stack([np.clip(ba+.3*tip,0,1),np.clip(gu*.55+tip*.18,0,1),np.clip(q*.85,0,1)],1),ao,bi=bi,bw=bw)
def branquias(seed=1,dens=1.,lados=5,nb=6,gordo=1.,nt=17):
    rn=np.random.default_rng(seed); O=[]
    for s,n in((1,'L'),(-1,'R')):
        for i in range(3):
            a,m=map(np.array,B[f'br{n}{i}a'][:2]); e=np.array(B[f'br{n}{i}b'][1]); a=a-(m-a)*.35; pt=lambda t:a*(1-t)**2+m*2*t*(1-t)+e*t*t
            def pon(P,r,ls,t0,t1,tt):
                K,k,_=P.shape; p,f=tubos(P,r,ls); u=np.broadcast_to(np.linspace(0,1,k),(K,k)); f1=np.clip((np.broadcast_to(tt,(K,k))-.35)/.3,0,1); rep=lambda q:np.repeat(q.reshape(-1),ls); bi=np.zeros((len(p),4),'i4'); bi[:,0]=H[f'br{n}{i}a']; bi[:,1]=H[f'br{n}{i}b']; bw=np.zeros((len(p),4)); bw[:,1]=rep(f1); bw[:,0]=1-bw[:,1]; O.append(malla(p,f,BRAN,np.stack([rep(t0+(t1-t0)*u)]+[0*rep(u)]*2,1),bi=bi,bw=bw))
            k=np.linspace(0,1,nt); pon(pt(k[:,None])[None],.046*(1-k)**.8+.007,max(5,lados),0,.45,k[None])
            N=int(150*dens); t=.24+.76*np.arange(N)/N; c=pt(t[:,None]); d=norm(pt(np.minimum(t+.02,1)[:,None])-pt(t[:,None]-.02)); j=np.arange(N); side=np.zeros((N,3)); side[:,1]=np.where(j%4<2,-.55,.55); v=norm(np.cross(d,A(0,1,0)))*np.where(j%2,1,-1)[:,None]
            dr=norm(v*.95+side*rn.uniform(.1,.9,(N,1))+d*rn.uniform(.45,.75,(N,1))); l=((.155*np.sin(np.pi*np.minimum(1,.16+.80*t))**.7+.02)*rn.uniform(.8,1.15,N))[:,None,None]; u=np.linspace(0,1,nb)[None,:,None]
            P=c[:,None]+dr[:,None]*l*u+d[:,None]*l*.35*u*u+A(0,0,-.030)*u*u+rn.uniform(-.004,.004,(N,nb,3))*u; pon(P,np.interp(np.linspace(0,1,nb),np.linspace(0,1,6),[.0068,.0066,.0060,.0050,.0038,.0016])*gordo,lados,.4,1.,t[:,None])
    return une(O)
def tubo1(P,r,mat,ls=8,**k): p,f=tubos(np.array(P)[None],np.array(r)[None],ls); return malla(p,f,mat,**k)
kz=lambda z:math.sqrt(max(.05,1-((z-HC[2])/HR[2])**2))
def visor(q=1.):
    O=[]; zc=1.115; h=.088; A_=R(98); k=kz(zc); hb=H['cabeza']
    def up(rows,mat,a=A_,tapa=False):
        n=int(110*q); w=np.linspace(-a,a,n+1)[:,None]; z=np.array([r[0] for r in rows]); of=np.array([r[1] for r in rows]); V=np.stack([np.sin(w)*(HR[0]*k+of),HC[1]-np.cos(w)*(HR[1]*k+of),np.broadcast_to(z,(n+1,len(z)))],-1).reshape(-1,3); O.append(malla(V,rejilla(n+1,len(z)),mat,hueso=hb))
    up([(zc-h,-.03),(zc-h,.030),(zc-h+.010,.040),(zc-.036,.046),(zc-.030,.044),(zc-.028,.020),(zc+.028,.020),(zc+.030,.044),(zc+.036,.046),(zc+h-.010,.036),(zc+h,.026),(zc+h,-.03)],NEGRO)
    for z,of in((zc-h,.034),(zc+h,.030)): up([(z+.012*math.sin(w),of+.012*math.cos(w)) for w in np.linspace(0,TAU,max(5,int(11*q)))],ORO)
    up([(zc-.029,.021),(zc-.012,.026),(zc+.012,.026),(zc+.029,.021)],LUZ,R(94)); up([(zc-.0095,.0275),(zc+.0095,.0275)],NUCLEO,R(93))
    for s in(1,-1):
        x=s*(HR[0]*k+.030); y=HC[1]+.075
        for r,d,mm in((.098,.050,NEGRO),(.066,.066,ORO),(.044,.078,NEGRO)):
            b=.008; V,f=torno([(0,-d/2),(r-b,-d/2),(r-b*.3,-d/2+b*.3),(r,-d/2+b),(r*.88,d/2-b),(r*.86-b*.3,d/2-b*.3),(r*.86-b,d/2),(r*.5,d/2),(0,d/2)],max(10,int(40*q))); V=np.stack([V[:,2]*s+x+s*(d/2-.03),V[:,1]*s+y,V[:,0]+zc],1); O.append(malla(V,f,mm,hueso=hb))
    return une(O)
def armadura(q=1.):
    O=[]; ht=H['torso']; n=int(64*q); rows=int(18*q); r=lambda z:.262-.10*((z-.50)/.24)**2*np.where(z<.50,.55,1); w=TAU*np.arange(n)/n; c=np.maximum(0,np.cos(w)); top=.700-.045*c**6; bot=.455-.055*c**3; z=bot[:,None]+(top-bot)[:,None]*np.linspace(0,1,rows+1); rr=r(z)+(.018 if q==1 else .030)
    V=np.stack([np.sin(w)[:,None]*rr,-np.cos(w)[:,None]*rr*.90-.004,z],-1).reshape(-1,3); O.append(malla(V,rejilla(n,rows+1,True),PETO,hueso=ht))
    on=lambda w,z,e=.026:A(math.sin(w)*(r(z)+e),-math.cos(w)*(r(z)+e)*.90-.004,z); m=max(4,int(14*q)); t_=np.linspace(0,1,m)
    for s in(1,-1): O.append(tubo1([on(s*(.95-.62*t),.672-.115*t) for t in t_],[.0045]+[.0105]*(m-2)+[.0045],ORO,hueso=ht)); O.append(tubo1([on(s*(.80-.50*t),.625-.115*t) for t in t_],[.003]+[.0065]*(m-2)+[.003],ORO,hueso=ht))
    m=int(64*q)+1
    for T in(0,1): O.append(tubo1([on(w,(.700-.045*max(0,math.cos(w))**6) if T else (.455-.055*max(0,math.cos(w))**3),.018) for w in np.linspace(0,TAU,m)],[.0085]*m,ORO,max(4,int(8*q)),hueso=ht))
    c=on(0,.535,.022); V,f=bola(1,max(10,int(32*q)),max(6,int(16*q)))
    for rr,mm,d in((.047,ORO,0),(.034,LUZ,-.012)): O.append(malla(V*A(rr,.018,rr)+c+A(0,d,0),f,mm,hueso=ht))
    for s,nm in((1,'L'),(-1,'R')):
        for a,b,mm in((0.02,1.75,PETO),(1.72,1.83,ORO)):
            rr=.108+(.006 if mm==ORO else 0); g=np.linspace(a,b,max(5,int(13*q))); V,f=torno([(rr*math.sin(x),rr*math.cos(x)) for x in g],max(10,int(40*q))); M=np.eye(4); M[:3,:3]=euler(0,s*R(42),0)[0]; M[:3,3]=(s*.262,-.002,.640); bi=np.zeros((len(V),4),'i4'); bi[:,0]=ht; bi[:,1]=H['brazo'+nm]; bw=np.zeros((len(V),4)); bw[:,:2]=.5; o=malla(V,f,mm,bi=bi,bw=bw); O.append(mueve(o,M))
    return une(O)
def ojos():
    V,f=bola(.066,40,24); return une([malla(V+A(s*.455,-.27,1.10),f,OJO,hueso=H['cabeza']) for s in(1,-1)])
def lagrimas():
    O=[]
    for s in(1,-1):
        w=s*R(36); pt=lambda z:A(math.sin(w)*(HR[0]*kz(z)+.004),HC[1]-math.cos(w)*(HR[1]*kz(z)+.004),z); O.append(tubo1([pt(z) for z in np.linspace(1.03,.87,14)],[.004+.0165*t**3+.004*(1-t) if t<.93 else .010 for t in np.linspace(0,1,14)],LAGR,12,hueso=H['cabeza']))
    return une(O)
def guarda(nom,fn):
    """meshes are built once and kept in cache/ (the key is the code itself)"""
    d=os.path.dirname(os.path.abspath(__file__)); k=hashlib.md5(open(d+'/ajolote.py','rb').read()+open(d+'/malla.py','rb').read()+open(d+'/rana.py','rb').read()).hexdigest()[:8]; f=f'{d}/cache/{nom}_{k}.npz'
    if not os.path.exists(f): np.savez(f,**fn())
    z=np.load(f); return {k:z[k] for k in z.files}
def soldado(nivel=0,con_visor=True,lloro=True):
    q=(dict(vox=.0085,dens=1.,lados=5,nb=6,q=1.,g=1.),dict(vox=.017,dens=.6,lados=3,nb=4,q=.45,g=1.25),dict(vox=.034,dens=.26,lados=3,nb=3,q=.22,g=2.),dict(vox=.060,dens=.10,lados=3,nb=2,q=.11,g=4.))[nivel]
    def f():
        O=[cuerpo(q['vox']),branquias(1,q['dens'],q['lados'],q['nb'],q['g'],17 if nivel<2 else 5),armadura(q['q'])]+[visor(q['q']) if con_visor else ojos()]
        if lloro and nivel<2: O.append(lagrimas())
        return une(O)
    return guarda(f'soldado{nivel}{int(con_visor)}{int(lloro)}',f)
class Pose:
    """one animal: arms go to targets, everything else breathes by itself. All values can be numbers or arrays (T,)"""
    def __init__(s,seed=0): s.k=seed*1.7; s.E=Esqueleto(B,ZD); s.nuevo()
    def nuevo(s): s.g={n:[A(q*.455,-.11,.30)[None],A(q*.49,-.17,.10)[None]] for n,q in(('L',1),('R',-1))}; s.ag={'L':None,'R':None}; s.dd=[1.]*8; s.mano=1.; s.pies={}; return s
    def brazo(s,n,wr,di,t=1.):
        t=np.asarray(t,'f8').reshape(-1,1); wr=np.atleast_2d(wr); di=np.atleast_2d(di); a,b=s.g[n]; s.g[n]=[a+(wr-a)*t,b+(wr+di*.3-b)*t]
    def agarra(s,n,palma,cierra=1.,pulgar=1.,t=1.): s.ag[n]=(A(*palma),cierra,pulgar,np.asarray(t,'f8'))
    def pon(s,t,pitch=0,yaw=0,roll=0,lean=0,side=0,shake=0,amp=1.,anda=0.,paso=0.):
        """anda 0..1 = how much it walks, paso = phase in radians (one full step = 2 pi)"""
        t=np.atleast_1d(np.asarray(t,'f8')); k=s.k; E=s.E.empieza(len(t)); sn=np.sin; br=sn(t*2.6+k)*amp; J=lambda a:shake*sn(t*a+k); r=E.rot
        r['cadera']=(0,anda*.07*sn(paso),.012*sn(t*1.3+k)+anda*.10*sn(paso)); r['torso']=(lean+.018*br,0,side*.5-anda*.12*sn(paso)); E.esc['torso']=(1+.012*br,1,1+.02*br)
        r['cabeza']=(pitch+.030*sn(t*2.6+k-.6)*amp+J(71)*.012+anda*.03*np.cos(2*paso),yaw+.045*sn(t*1.1+k*2)*amp+J(63)*.010,roll+side*.5+.03*sn(t*1.5+k)*amp-anda*.05*sn(paso))
        for n in 'LR':
            for i in range(3):
                h=t*2.3+k+i*.8+(n=='R')*.5; w,w2=sn(h-.5),sn(h-1.3); q=-pitch*.55; r[f'br{n}{i}a']=(.07*w*amp+q+J(80+i*7)*.07+anda*.10*np.cos(2*paso-.8),0,.06*w2*amp); r[f'br{n}{i}b']=(.12*w2*amp+q*.8+J(90+i*9)*.13+anda*.18*np.cos(2*paso-1.5),0,.10*w*amp+J(77+i*5)*.08)
            G=s.ag[n]
            for i in range(4):
                a=(.16+.05*i,.22)
                if G: a=(.16+(G[2]*1.25-.16)*G[3],.22+(G[2]*.55-.22)*G[3]) if i==0 else (.16+(G[1]*.95-.16)*G[3],.22+(G[1]*1.05-.22)*G[3])
                r[f'dedo{i}{n}']=(a[0],0,0); r[f'fal{i}{n}']=(a[1],0,0); e=np.maximum(.02,s.dd[i+4*(n=='R')]); E.esc[f'dedo{i}{n}']=(e,)*3; E.esc[f'fal{i}{n}']=(e,)*3
            if np.any(np.asarray(anda)):
                f=paso+(0 if n=='L' else np.pi); up=np.maximum(0,np.cos(f)); r['pierna'+n]=(-anda*.55*sn(f),0,0); E.esc['pierna'+n]=(1,1-.38*anda*up,1); r['pie'+n]=(anda*(.55*sn(f)-.35*up*(sn(f)<0)),0,0)
        r['cola1']=(0,0,.16*sn(t*1.7+k)+anda*.22*sn(paso-1)); r['cola2']=(0,0,.22*sn(t*1.7+k-.7)+anda*.30*sn(paso-1.9)); E.esc['manoL']=(s.mano,)*3; T=len(t); el={}
        def arms(n,M):
            q=n[:-1]; l=n[-1]
            if q=='brazo':
                wr=np.broadcast_to(s.g[l][0],(T,3)); si=1 if l=='L' else -1; f=paso+(np.pi if l=='L' else 0); wr=wr+np.stack(np.broadcast_arrays(0*t,-anda*.20*sn(f),anda*.05*np.abs(sn(f))),-1); el[l+'w']=wr; sh=np.broadcast_to(A(si*.24,0,.65),(T,3)); el[l]=codo(sh,wr,.215,.205,np.broadcast_to(A(si*.9,.25,-.75),(T,3))); return apunta(M,el[l],E.len[n])
            if q=='ante': return apunta(M,el[l+'w'],E.len[n])
            if q=='mano':
                M=apunta(M,np.broadcast_to(s.g[l][1],(T,3))); M[:,:3,3]=el[l+'w']; G=s.ag[l]
                if G:                         # the palm looks where it is told
                    y=M[:,:3,1]; z=M[:,:3,2]; p=np.broadcast_to(G[0],(T,3)); p=norm(p-y*(p*y).sum(1,keepdims=True)); an=np.arctan2((np.cross(z,p)*y).sum(1),(z*p).sum(1))*G[3]; c,q_=np.cos(an)[:,None],np.sin(an)[:,None]
                    for e in(0,2): v=M[:,:3,e]; M[:,:3,e]=v*c+np.cross(y,v)*q_+y*(y*v).sum(1,keepdims=True)*(1-c)
                return M
            if q[:4]=='dedo' or q[:3]=='fal': return limpia(M)
        return E.resuelve(arms)
    def cab(s): return s.E.P[:,H['cabeza']]@E0.Ri[H['cabeza']]
def corazon():
    """two halves of a broken heart: a flat outline with thickness and round edges"""
    from scipy.ndimage import distance_transform_edt as edt; import cv2
    hp=[(.0125*16*math.sin(q)**3,.0125*(13*math.cos(q)-5*math.cos(2*q)-2*math.cos(3*q)-math.cos(4*q))) for q in np.linspace(0,TAU,121)[:-1]]; zz=[(0,.0625),(.030,.035),(-.022,.002),(.026,-.038),(-.020,-.080),(.012,-.125),(.002,-.186)]; out=[]; v=.0035
    for s in(1,-1):
        half=sorted([p for p in hp if p[0]*s>1e-4 and p[1]>-.190],key=lambda p:math.atan2(p[0]*s,p[1]+.02)); P=np.array(half+zz[::-1]); o=A(-.26,-.26); N=150; I=np.zeros((N*4,N*4),'u1'); cv2.fillPoly(I,[np.round((P-o)/v*4).astype('i4')],1); d2=(edt(1-I)-edt(I))[::4,::4].T*v/4
        z=(np.arange(40)-20)*v; r=.030; a=d2[:,:,None]-.016+r; b=np.abs(z)[None,None]+r-.046; D=np.sqrt(np.maximum(a,0)**2+np.maximum(b,0)**2)+np.minimum(np.maximum(a,b),0)-r; c=Campo.__new__(Campo); c.v=v; c.o=A(*o,z[0]); c.D=gaussian_filter(D.astype('f4'),1.0); p,f=c.piel(); out.append(malla(p,f,COR))
    return out
if __name__=='__main__':
    import time
    for n in range(4): t=time.time(); m=soldado(n); print(n,len(m['p']),'puntos',len(m['f']),'triángulos',round(time.time()-t,1),'s')
    t=time.time(); P=Pose(); M=P.pon(np.linspace(0,1,16)); print('pose x16',round((time.time()-t)*1e3,1),'ms',np.isfinite(M).all(),np.abs(M[0]-np.eye(4)).max(axis=(1,2)).round(2))
