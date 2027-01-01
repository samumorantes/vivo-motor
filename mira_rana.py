import sys,cv2; from motor import *; from rana import *; from bosque import *
S_='out'
m=Motor(1080,1920); H_=[m.carga(x) for x in(rana(),rana(True),carambanos(),visor_rana(),suelo(),pino(1),tronco(2),hierba(1),flor())]; P=Rana(); rn=np.random.default_rng(5); I4_=np.broadcast_to(np.eye(4),(1,1,4,4)); out=[]
AR=[(x,y) for x,y in rn.uniform(-26,26,(170,2)) if math.hypot(x,y)>6.5 and not(abs(x)<3 and y<3)]
for k in range(5):
    P.nuevo(); t=1.; kw={}
    if k==2: kw=dict(ceja=1.,parp=.30,boca=1.,pitch=.12); [P.brazo(n,A(s*.24,-.40,.42),A(-s*.2,-.3,1.)) for n,s in(('L',1),('R',-1))]
    if k==3: kw=dict(pitch=-.15,lean=-.35,boca=-1); [P.pata(n,A(s*.24,.45,-.18),A(s*.2,.6,-1.)) for n,s in(('L',1),('R',-1))]; [P.brazo(n,A(s*.40,-.30,.50),A(s*.4,-1.,.2)) for n,s in(('L',1),('R',-1))]
    M=P.pon(t,**kw); m.huesos(np.concatenate([M,I4_],1)[0]); pr=float(k==1); hi=10.+(.0,0,.75,0,1.)[k]*1. if k!=0 else 0; z=.5 if k==3 else 0
    m.cielo=dict(uHor=(.30,.46,.72) if not pr else (.62,.74,.80),uCen=(.05,.16,.42) if not pr else (.10,.30,.72),uNub=(.62,.68,.76) if not pr else (.95,.95,.95),uModo=(1,.8,0,pr)); m.fog=m.cielo['uHor']; m.fogd=70
    m.cam((.75,-3.1,.85),(0,0,.52),50,3.05,2.6); m.luces=[]; m.luz((-3,-2.5,3.5),(0,0,.5),2.2,170,(1,.80,.62) if pr else (1,.84,.72),True); m.luz((3,3,3.5),(0,0,.5),2.5,380,(.55,.75,1),True); m.luz((0,0,16),(0,0,0),22,1500,(.62,.78,1) if not pr else (1,.93,.8))
    L=[(H_[int(k==1)],[[0,0,z,1,0,0,.5,hi]],True),(H_[4],[[0,0,0,1,0,NR,0,0]],False,None)]
    if k==4: L.append((H_[2],[[0,0,0,1,0,0,0,0]],True))
    if k==3: L.append((H_[3],[[0,0,z,1,0,0,0,0]],True))
    L+=[(H_[5],[[x,y,0,1+.35*math.sin(x*9),x*3,NR,0,0] for i,(x,y) in enumerate(AR) if i%3],False),(H_[6],[[x,y,0,1,x*3,NR,0,0] for i,(x,y) in enumerate(AR) if i%3==0],False)]
    if pr: q=rn.uniform(-7,7,(2600,2)); q=q[np.hypot(*q.T)>.45]; L+=[(H_[7],[[x,y,0,1,x*7,NR,0,0] for x,y in q],False),(H_[8],[[x,y,0,1,x*7,NR,0,0] for x,y in q[:160]],False)]
    m.t=t; m.dibuja(L,None if pr else copos(m.C,30),16,suelo=False); out.append(cv2.resize(m.foto()[...,::-1],(480,853),interpolation=3))
cv2.imwrite(S_+'/rana.jpg',np.hstack(out))
