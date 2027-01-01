"""Flamingo rigged by hand: one matrix per bone, computed by the film. Looks to -y.
bones: 0 still · 1 body · 2..13 neck · 14 head · 15,16 lids · 17..22 legs (thigh, shin, foot x2) · 23 shrimp slot"""
from malla import *; from ajolote import guarda,tubo1
import math
NK=12; BODY=1; NECK=2; HEAD=14; LID=15; LEG=17; NB=23
CB=A(0,.02,1.08); NB0=A(0,-.24,1.14); H0=A(0,-.30,1.86); EYE=(.092,-.062,.035)
def bez(a,b,c,d,n):
    t=np.linspace(0,1,n)[:,None]; return (1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t**2*c+t**3*d
def curve(head,base=NB0,c1=None,c2=None,n=49):
    head=np.asarray(head,'f8'); c1=base+A(0,-.34,.20) if c1 is None else np.asarray(c1); c2=head+A(0,.34,-.06) if c2 is None else np.asarray(c2); return bez(base,c1,c2,head,n)
def colours(pale):
    if pale==3: return dict(main=A(.035,.13,.80),deep=A(.012,.045,.45),light=A(.14,.36,.95),leg=A(.03,.09,.55))
    if pale==2: return dict(main=A(.34,.33,.34),deep=A(.20,.19,.21),light=A(.55,.54,.54),leg=A(.16,.14,.15))
    return dict(main=A(.80,.62,.60) if pale else A(.93,.16,.27),deep=A(.66,.46,.45) if pale else A(.72,.04,.13),light=A(.88,.76,.73) if pale else A(.97,.38,.42),leg=A(.62,.40,.40) if pale else A(.85,.14,.22))
def body(pale,ella):
    C=colours(pale)
    if ella and not pale: C['main']=A(.96,.22,.42)
    L=[(0,.04,1.08,.235,.34,.245),(0,-.13,1.10,.175,.20,.19),(0,.20,1.12,.18,.24,.17)]+limb([(0,.30,1.14),(0,.50,1.09),(0,.66,.98)],[.13,.075,.012],10)
    for s in(1,-1): L+=[(s*.17,.06,1.13,.11,.27,.16),(s*.15,.28,1.12,.085,.21,.095)]+limb([(s*.10,.02,.95),(s*.10,.02,.86)],[.085,.045],7)
    c=Campo(L,.0085,.045,.9); p,f=c.piel(); n=c.grad(p); x,y,z=p.T; col=np.zeros((len(p),3))+C['main']
    wing=np.clip((np.abs(x)-.13)*14,0,1)*np.exp(-((y-.12)/.30)**2)*np.clip((z-1.0)*9,0,1); scal=.5+.5*np.sin(y*62+np.abs(x)*30+(z*55))
    col+= (C['deep']-col)*(wing*(.45+.55*scal))[:,None]; bel=np.clip((-n[:,2]-.1)*1.4,0,1)[:,None]; col+=(C['light']-col)*bel
    tip=np.clip((y-.50)*9,0,1)[:,None]; col+=(A(.02,.008,.012)-col)*tip
    return malla(p,f,10,col,c.ao(p,n),hueso=BODY)
def neck(pale):
    C=colours(pale); P=curve(H0,n=97); r=np.interp(np.linspace(0,1,97),[0,.12,.45,.85,1],[.105,.066,.047,.052,.064]); V,F=tubos(P[None],r[None],18)
    col=np.zeros((len(V),3))+C['main']; m=malla(V,F,10,col); u=np.repeat(np.linspace(0,1,97),18)*(NK-1); i=np.minimum(u.astype(int),NK-2); w=u-i
    m['bi'][:,0]=NECK+i; m['bi'][:,1]=NECK+i+1; m['bw'][:,0]=1-w; m['bw'][:,1]=w; return m
def head(pale,ella):
    C=colours(pale); O=[]
    c=Campo([(0,.01,0,.118,.132,.112),(0,-.075,-.012,.080,.085,.070)],.0040,.03,.8); p,f=c.piel(); n=c.grad(p); col=np.zeros((len(p),3))+C['main']
    if ella: ch=np.exp(-((np.abs(p[:,0])-.085)/.035)**2-((p[:,2]+.035)/.03)**2)*(p[:,1]<0); col+=(A(.98,.05,.20)-col)*(ch*.8)[:,None]
    O.append(malla(p,f,10,col,c.ao(p,n),hueso=HEAD))
    L=limb([(0,-.11,-.012),(0,-.21,-.022),(0,-.275,-.062),(0,-.295,-.135)],[.062,.050,.040,.014],14); c=Campo(L,.0035,.02,.6); p,f=c.piel(); d=(-p[:,1]-.11)+np.clip(-p[:,2]-.03,0,.2)*1.4
    col=np.where((d>.205)[:,None],A(.008,.006,.008),A(.93,.74,.60)); mouth=np.exp(-((p[:,2]-np.interp(p[:,1],[-.30,-.27,-.21,-.11],[-.10,-.072,-.040,-.030]))/.0045)**2); col=col*(1-.8*mouth[:,None]); O.append(malla(p,f,11,col,hueso=HEAD))
    V,F=bola(1,40,24)
    for s,k in((1,0),(-1,1)):
        e=A(s*EYE[0],EYE[1],EYE[2]); d=norm(A(s*.62,-.78,0)); ax=norm(np.cross(d,A(0,0,1))); up=np.cross(ax,d)
        O.append(malla(V*.056+e,F,11,(.97,.90,.62),hueso=HEAD))
        for r,col,off in((.040,(.004,.003,.004),.026),(.014,(1.,1.,1.),.062)): O.append(malla(V*r+e+d*off+(A(0,0,.018)+ax*.012*s if r<.02 else 0),F,11,col,hueso=HEAD))
        q=np.linspace(0,np.pi/2,12); P,G=torno([(np.sin(t)*.063,np.cos(t)*.063) for t in q][::-1],36); O.append(malla(P+e,G,10,C['deep']*.6+C['main']*.4,hueso=LID+k))
        if ella:
            for w in np.linspace(-.8,.8,6): v=norm(d+ax*w*.8+A(0,0,.75)); P_=np.array([[e+v*.060,e+v*.086+A(0,0,.006),e+v*.104+A(0,0,.020)]]); p,f=tubos(P_,np.array([[.0042,.0035,.001]]),6); O.append(malla(p,f,11,(.004,.004,.005),hueso=LID+k))
    if ella:
        for s in(1,-1): O.append(malla(V*A(.062,.028,.045)+A(s*.060,.02,.135),F,10,(.98,.72,.04),hueso=HEAD))
        O.append(malla(V*.028+A(0,.02,.135),F,10,(.99,.85,.10),hueso=HEAD))
    return une(O)
def legs(pale):
    C=colours(pale); O=[]; V,F=bola(1,20,14)
    for i in range(2):
        b=LEG+3*i
        for j,r in((0,(.030,.022)),(1,(.022,.019))): p,f=tubos(np.array([[(0,0,0),(0,0,.5),(0,0,1)]]),np.array([[r[0],r[1]*.9,r[1]]]),10); O.append(malla(p,f,10,C['leg'],hueso=b+j))
        p,f=tubos(np.array([[(0,0,-.03),(0,0,.0),(0,0,.04)]]),np.array([[.018,.034,.016]]),10); O.append(malla(p,f,10,C['deep'],hueso=b+1))
        O.append(malla(V*A(.028,.035,.020),F,10,C['deep'],hueso=b+2))
        for a in(-.55,0,.55): p,f=tubos(np.array([[(0,0,0),(math.sin(a)*.07,-math.cos(a)*.07,-.004),(math.sin(a)*.14,-math.cos(a)*.14,-.014)]]),np.array([[.016,.012,.006]]),8); O.append(malla(p,f,10,C['deep'],hueso=b+2))
    return une(O)
def flamingo(pale=False,ella=False): return guarda('flam'+str(int(pale))+str(int(ella)),lambda:une([body(pale,ella),neck(pale),head(pale,ella),legs(pale)])|{})
def chick():
    """a grey fluffy baby: big head, round body, short legs"""
    V,F=bola(1,24,16); C=colours(2); rn=np.random.default_rng(6); L=[(0,.02,.34,.19,.22,.18),(0,-.07,.46,.13,.13,.14),(0,.18,.37,.10,.12,.09)]
    for _ in range(150): d=norm(rn.normal(size=3)); L.append((*(A(0,.02,.34)+d*A(.18,.21,.17)),.034,.034,.034))
    c=Campo(L,.0065,.02,.7); p,f=c.piel(); O=[malla(p,f,10,C['light']*.6+C['main']*.4,c.ao(p,c.grad(p)))]
    h=head(2,False); keep=(h['bi'][h['f']][:,:,0]==HEAD).all(1); u,inv=np.unique(h['f'][keep],return_inverse=True); h={k:(inv.reshape(-1,3) if k=='f' else v[u]) for k,v in h.items()}; h=mueve(h,np.array([[1.18,0,0,0],[0,1.18,0,-.11],[0,0,1.18,.66],[0,0,0,1]])); h['bi']=h['bi']*0; O.append(h)
    for s in(1,-1):
        p,f=tubos(np.array([[(s*.07,0,.20),(s*.08,-.01,.10),(s*.085,-.02,.02)]]),np.array([[.026,.021,.019]]),10); O.append(malla(p,f,10,C['leg']))
        for a in(-.55,0,.55): p,f=tubos(np.array([[(s*.085,-.02,.02),(s*.085+math.sin(a)*.09,-.02-math.cos(a)*.09,.008)]]),np.array([[.017,.008]]),8); O.append(malla(p,f,10,C['leg']))
    return une(O)
def blueberry():
    V,F=bola(1,26,18); O=[malla(V*.060,F,11,(.035,.055,.33))]
    for w in np.linspace(0,TAU,6)[:-1]: O.append(tubo1([(0,0,.056),(math.cos(w)*.012,math.sin(w)*.012,.066),(math.cos(w)*.022,math.sin(w)*.022,.064)],[.006,.005,.002],11,6,tint=(.008,.008,.05)))
    return une(O)
def bucket():
    """a tin bucket heaped with blueberries, standing on z=0"""
    O=[]; V,F=torno([(0,.015),(.17,.012),(.18,0),(.245,.36),(.262,.365),(.262,.382),(.232,.38),(.172,.03),(0,.035)],48); O.append(malla(V,F,10,(.34,.37,.42)))
    for z,r in((.09,.199),(.27,.232)): w=np.linspace(0,TAU,49); O.append(tubo1(np.stack([np.cos(w)*r,np.sin(w)*r,0*w+z],1),np.full(49,.008),10,8,tint=(.20,.22,.26)))
    w=np.linspace(0,np.pi,25); O.append(tubo1(np.stack([np.cos(w)*.258,np.sin(w)*.13,.37-np.sin(w)*.14],1),np.full(25,.008),10,8,tint=(.12,.13,.15)))
    B=blueberry(); rn=np.random.default_rng(9)
    for i in range(170):
        r=.215*math.sqrt(rn.random()); a=rn.uniform(0,TAU); z=.33+.12*(1-(r/.215)**2)*rn.uniform(.5,1.); k=rn.uniform(.62,.82); M=np.eye(4); M[:3,:3]*=k; M[:3,3]=(r*math.cos(a),r*math.sin(a),z); O.append(mueve(B,M))
    return une(O)
def shrimp():
    P=[(math.cos(a)*.075,0,math.sin(a)*.075) for a in np.linspace(-.5,3.6,16)]; r=np.interp(np.linspace(0,1,16),[0,.3,1],[.034,.036,.008]); O=[tubo1(P,r,10,14,tint=(.95,.24,.05))]; V,F=bola(1,14,10); head_=A(*P[0])
    for s in(1,-1):
        O.append(malla(V*.011+head_+A(.005,s*.026,.018),F,11,(.004,.003,.004))); O.append(tubo1([head_,head_+A(.07,s*.02,.02),head_+A(.13,s*.04,-.01)],[.004,.003,.0015],10,6,tint=(.90,.20,.05)))
    for a in np.linspace(.2,2.6,5): q=A(math.cos(a),0,math.sin(a))*.052; O.append(tubo1([q,q*.62+A(0,0,-.012),q*.40+A(.012,0,-.03)],[.005,.004,.002],10,6,tint=(.85,.16,.04)))
    return une(O)
def feather():
    u=np.linspace(0,1,12); w=np.sin(np.pi*u)**.7*.028; V=np.concatenate([np.stack([s*w,0*u,u*.17-.085],1) for s in(-1,0,1)]); F=rejilla(3,12); return malla(V,F,10,(.95,.25,.35),n=np.tile(A(0,-1,0),(len(V),1)))
