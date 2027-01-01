"""python -X utf8 film.py foto 10,50 [N] | hoja out.jpg | video out.mp4 [W N]      the film of the frozen frog, driven by tiempo.json"""
import sys,os,json,math,time,cv2; Q=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,Q+'/../..')
from motor import *; from rana import *; from bosque import *; from ajolote import corazon; from ejercito import Ejercito; from ajolote import guarda; from PIL import Image,ImageDraw,ImageFont
TI=json.load(open(Q+'/tiempo.json')); W_=TI['W']; TC=TI['T']; FIN=TI['FIN']; NF=round(FIN*30); FONT=Q+'/../../kit/Anton.ttf'
TI_=W_['h'][1]+.30; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,'f8')-a)/(b-a),0,1)); lp=lambda a,b,t:A(*a)*(1-t)+A(*b)*t; en=lambda k,f:W_[k][0]+(W_[k][1]-W_[k][0])*f
CORTE=[0,W_['h'][1]-.02,W_['a'][0]-.04,en('a',.50),W_['b'][0]-.04,W_['c'][0]-.04,W_['d'][0]-.10,W_['e'][0]-.04,W_['f'][0]-.04,en('f',.80),W_['g'][0]-.04,W_['i'][0]-.06,en('i',.80),TC,TC,TC+1.45,TC+2.75,TC+2.75,TC+4.75,TC+4.75,W_['z'][0]-.08,FIN+1]
SUB={'h':['SI UNA RANA','SE CONGELA VIVA','¿SE MUERE?'],'a':['MIRA','LA RANA DE BOSQUE','PASA EL INVIERNO','CONGELADA'],'b':['NO RESPIRA'],'c':['Y SU CORAZÓN','SE PARA'],'d':['ASÍ PASA MESES','DURA COMO','UNA PIEDRA'],'e':['LLEGA','LA PRIMAVERA','LA RANA','SE DESCONGELA'],'f':['PERO SU','CORAZÓN...'],'g':['COMO','EL TUYO'],'i':['SIGUE CONGELADO','DESDE QUE','ELLA SE FUE'],'z':['ENVÍALE ESTO','A TU AMIGO','QUE SIGUE CONGELADO','POR ELLA']}
def subtitulos():
    S=[]
    for k,C in SUB.items():
        n=np.cumsum([0]+[len(c)+1 for c in C]); a,b=W_[k]; S+=[(a+(b-a)*z/n[-1],c) for c,z in zip(C,n)]+([(b+.12,'')] if not any(b-.01<=q<b+.30 for q,_ in W_.values()) else [])
    return sorted(S+[(TC+.05,'(SE PROYECTA SAPAMENTE)'),(TC+3.4,'')])
def tarjeta(t,w):
    im=Image.new('RGBA',(1080,220)); 
    if t:
        z=81
        while ImageFont.truetype(FONT,z).getlength(t)>826: z-=1
        f=ImageFont.truetype(FONT,z); L=f.getlength(t); a,_,b=t.rpartition(' '); a=a+' ' if a else ''; x=540-L/2; y=30; d=ImageDraw.Draw(im); d.text((x,y+9),t,font=f,fill=(7,9,23,255),stroke_width=14,stroke_fill=(7,9,23,255)); d.text((x,y),t,font=f,fill=(8,8,17,255),stroke_width=9,stroke_fill=(8,8,17,255)); d.text((x,y),a,font=f,fill=(255,250,250,255)); d.text((x+f.getlength(a),y),b,font=f,fill=(255,218,52,255))
    return np.array(im.resize((w,round(220*w/1080)),Image.LANCZOS))
IDE=3*NR
class Film:
    def __init__(s,W=1080,N=8):
        m=s.m=Motor(W,W*16//9); m.ajuste['sat']=1.22; m.ajuste['exp']=1.; s.N=N; H=s.H={k:m.carga(v) for k,v in dict(r=rana(),ella=rana(True),car=carambanos(),vis=visor_rana(),ellac=rana(True,True),bol=bolsillo(),rt=rana(False,False,True),bolt=bolsillo(True),sue=suelo(),p1=pino(1),p2=pino(7),t1=tronco(2),t2=tronco(5),h1=hierba(1),h2=hierba(2),fa=flor(),fb=flor((.95,.35,.55)),foto=cuadro_plano(.40,.40,40),luna=cuadro_plano(15,15,41,1.),marco=une([caja(.47,.030,.035,33,(.123,0,0))|{},*[mueve(caja(*d,33,(.123,0,0)),M) for d,M in s.palos()]])).items()}
        H['cor'],H['cor_h']=m.carga(corazon_real()),m.carga(corazon_real(True)); V,F=bola(1,20,14); H['lag']=m.carga(malla(V,F,14))
        s.R,s.E,s.O=Rana(0),Rana(1.1),Rana(2.); rn=np.random.default_rng(5); q=rn.uniform(-30,30,(260,2)); q=q[(np.hypot(*q.T)>6.8)&~((abs(q[:,0])<3.4)&(q[:,1]<3))]; s.AR=[[x,y,0,rn.uniform(.8,1.5),rn.uniform(0,6),IDE,0,0] for x,y in q]
        q=rn.uniform(-9,9,(5200,2)); d=np.hypot(*q.T); q=q[(d>.55)]; s.HI=np.array([[x,y,0,rn.uniform(.7,1.2),rn.uniform(0,6),IDE,0,0] for x,y in q]); q=rn.uniform(-7,7,(330,2)); q=q[np.hypot(*q.T)>.75]; s.FL=np.array([[x,y,0,rn.uniform(.8,1.3),rn.uniform(0,6),IDE,rn.random(),0] for x,y in q]); s.S=subtitulos(); s.st=None; s.retrato()
        s.TZ=guarda('trozos',trozos); H['trozos']=m.carga(s.TZ); s.rompe()
    def palos(s):
        O=[]
        for d,p in(((.47,.030,.035),(0,0,.435)),((.035,.030,.40),(-.2175,0,.2175)),((.035,.030,.40),(.2175,0,.2175)),((.47,.012,.47),(0,.02,.2175))): M=np.eye(4); M[:3,3]=p; O.append((d,M))
        return O
    def dia(s,w=0.):
        s.m.cielo=dict(uHor=tuple(lp((.30,.46,.72),(.55,.74,.88),w)),uCen=tuple(lp((.05,.16,.42),(.06,.28,.75),w)),uNub=tuple(lp((.62,.68,.76),(.95,.95,.95),w)),uModo=(1,.8,0,float(w))); s.m.fog=s.m.cielo['uHor']; s.m.fogd=70; m=s.m; m.luz((-3,-2.5,3.5),(0,0,.5),2.2,170,(1,.82,.66),True); m.luz((3,3,3.5),(0,0,.5),2.5,380*(1-.55*w),tuple(lp((.55,.75,1),(1,.85,.6),w)),True); m.luz((0,0,16),(0,0,0),22,1500+700*w,tuple(lp((.62,.78,1),(1,.93,.8),w)))
    def noche(s,k=1.):
        s.m.cielo=dict(uHor=(.035,.085,.22),uCen=(.006,.016,.06),uNub=(.10,.17,.34),uModo=(1,.55,1.6,0.)); s.m.fog=(.035,.085,.22); s.m.fogd=60; m=s.m; m.luz((-2.6,-3.,2.7),(0,0,.5),2.2,105*k,(1,.80,.66),True); m.luz((3,3.4,3.6),(0,0,.5),2.4,470,(.40,.62,1),True); m.luz((0,4,18),(0,6,0),24,2400,(.36,.56,1))
    def retrato(s):
        """her portrait, made by the engine itself -> photo of the frame and picture on the moon"""
        m=s.m; E=s.E.nuevo(); m.luces=[]; s.dia(1.); m.cam((.10,-3.0,.90),(0,-.05,.74),62,2.75,2.2); M=E.pon(1.,boca=-1.3,roll=.12,parp=.05); m.huesos(np.concatenate([M]*3+[np.broadcast_to(np.eye(4),(1,6,4,4))],1)[0]); m.t=1.; m.dibuja([(s.H['ella'],[[0,0,0,1,0,0,.5,0]],True),(s.H['sue'],[[0,0,0,1,0,IDE,0,0]],False),(s.H['p1'],[a for a in s.AR if a[1]>0],False),(s.H['h1'],s.HI[s.HI[:,1]>.3],False)],None,16,suelo=False)
        im=m.foto(); h,w=im.shape[:2]; im=im[(h-w)//2-int(.02*w):][:w]; im=cv2.resize(im,(1024,1024),interpolation=3 if w>1024 else 2); p=Image.fromarray(im); d=ImageDraw.Draw(p); f=ImageFont.truetype(FONT,76); d.text((40,900),'@Lambsurd',font=f,fill=(255,255,255),stroke_width=6,stroke_fill=(20,20,30)); m.imagen(0,np.clip(np.array(p)*1.35,0,255).astype('u1'))
        g=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_RGB2GRAY),(0,0),2).astype('f4')/255; rn=np.random.default_rng(8); y,x=np.mgrid[0:1024,0:1024]; c=np.zeros((1024,1024),'f4')
        for _ in range(60): a,b,r=rn.uniform(0,1024),rn.uniform(0,1024),rn.uniform(12,70); q=np.hypot(x-a,y-b)/r; c+=np.exp(-((q-1)/.16)**2)*.10-.08*(q<1)
        s.cara=np.clip(g*1.05+.05,0,1); s.crat=np.clip(.80+c,0,1); s.caras=[s.cara,s.pareja(False),s.pareja(True)]; s.luna(0.)
    def pareja(s,se_va):
        """second and third memory: the two together / her walking away, back turned"""
        m=s.m; m.luces=[]; s.dia(1.); m.cam((0,-6.3,.95),(0,-.05,.55 if se_va else .66),84 if se_va else 62,6.2,3.6); I=np.broadcast_to(np.eye(4),(1,1,4,4)); k=dict(boca=-1.4,parp=.05); X=[s.R.nuevo().pon(1.,roll=.20,yaw=.12,**k),s.E.nuevo().pon(1.,roll=0. if se_va else -.24,yaw=0. if se_va else -.12,**k),s.O.nuevo().pon(1.)]; m.huesos(np.concatenate(X+[I],1)[0]); m.t=1.
        L=[(s.H['ellac'],[[.04,0,0,1.,math.pi,NR,.5,0]],True)] if se_va else [(s.H['r'],[[-.40,0,0,1,0,0,.5,0]],True),(s.H['bol'],[[-.40,0,0,1,0,0,.5,0]],True),(s.H['ella'],[[.40,0,0,1,0,NR,.5,0]],True)]
        m.dibuja(L+[(s.H['sue'],[[0,0,0,1,0,IDE,0,0]],False),(s.H['p1'],[a for a in s.AR if a[1]>0],False),(s.H['h1'],s.HI[s.HI[:,1]>.3],False)],None,16,suelo=False)
        im=m.foto(); h,w=im.shape[:2]; im=cv2.resize(im[(h-w)//2-int(.02*w):][:w],(1024,1024),interpolation=3 if w>1024 else 2); return np.clip(cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_RGB2GRAY),(0,0),2).astype('f4')/255*1.05+.05,0,1)
    def luna(s,k,j=0):
        """k = how strong the picture is on the moon, j = which memory"""
        if getattr(s,'_lu',None)==(round(k,2),j): return
        s._lu=(round(k,2),j); v=s.crat*(1-k)+(.16+.84*np.clip((s.caras[j]-.12)*1.45,0,1))*(.86+.14*s.crat)*k; s.m.imagen(1,(np.stack([v*(.97+.03*k),v*(.95-.12*k),v*(.90-.35*k)],-1)*255).clip(0,255).astype('u1'))
    def cuadro(s,f):
        m=s.m; t=f/30; n=max(i for i,c in enumerate(CORTE) if c<=t+1e-6); a,b=CORTE[n],CORTE[n+1]; u=(t-a)/(b-a); v=t-a; T=np.array([t,t+.5/30]); R_=s.R.nuevo(); s.E.nuevo(); s.O.nuevo(); m.luces=[]; m.flash=0.; H=s.H; hie=0.; kw={}; G=None; sh=0.; L=[]; ad=[]; al=1.; cor=None; w=0.; car=0.; amb='dia'; ell=False; foto=False; roto=False; gira=0.; sal=1.; tirada=False; cae=1.; vis=None; luna=0; rec=0; quita=None; rayo=0.; nieve=1.; lag=[]; alt=0.
        TR=lambda x=0,y=0,z=0,rx=0.,ry=0.,rz=0.:(lambda M:M)(np.array([np.block([[euler(*[np.asarray(q)[i] if np.ndim(q) else q for q in(rx,ry,rz)])[0],np.array([[np.asarray(q)[i] if np.ndim(q) else q] for q in(x,y,z)])],[0,0,0,1]]) for i in(0,1)],'f8'))
        late=lambda x:sum(math.exp(-((x%.8-d)/.055)**2)*k for d,k in((.10,1.),(.26,.65)))
        def abraza():
            nonlocal foto
            foto=True; [R_.brazo(q,A(g*.262,-.405,.35),A(-g*.35,-1.,.25)) for q,g in(('L',1),('R',-1))]
        def triste(k=1.): return dict(ceja=1.*k,parp=.28*k,boca=1.*k)
        if n==0:   # 1 huge face, the ice climbs to the eyes
            q=float(ss(.12,.45,u)); hie=float(ss(.06,.88,u)); kw=dict(ceja=.9*q,boca=-1.3+2.3*q,parp=.02,resp=1-u,roll=.06*(1-q)+.02*np.sin(T*60)*q*(1-u)); c=(lp((.30,-1.95,.86),(.10,-1.42,.83),float(ss(0,1,u))),(0,-.05,.76),44,1.45,3.4); sh=.005*(1-u); car=float(ss(.55,.95,u))
        elif n==1: # 2 topples on its face towards us and bursts into a thousand frozen pieces
            hie=1.; car=1.; kw=dict(resp=0.,ceja=.7,boca=.9)
            if t<TI_: G=np.array([s.cae(x-a) for x in T]); vis=None
            else: roto=True
            tau=t-TI_; q=float(ss(.25,.8,u)); c=(lp((2.75,-2.05,.62),(2.45,-2.35,1.30),q),lp((0,.68,.46),(0,.55,.24),q),41,3.3,3.5); sh=.075*math.exp(-tau*5)*(tau>=0); m.flash=.75*math.exp(-(tau/.06)**2); m.flashc=(.75,.86,1.)
        elif n==2: # 3 hops in, straight at us
            d=.62; k=np.minimum((T-a)/d,1.999); i=np.floor(k); q=k-i; air=np.clip((q-.22)/.56,0,1); z=.52*4*air*(1-air); pre=np.where(q<.22,np.sin(np.pi*q/.22),0)+np.where(q>.78,np.sin(np.pi*(q-.78)/.22),0); ex=np.sin(np.pi*np.clip(air*1.25,0,1)); G=TR(0*T,2.3-(i+ss(0,1,air))*1.15,z); s.salto(R_,ex); kw=dict(lean=-.20*ex+.16*pre,pitch=.16*ex,boca=-.8); c=(lp((.55,-4.3,.75),(.30,-3.7,.70),u),(0,.15,.62),38,3.8,3.2)
        elif n==3: # 4 freezes from the feet up
            hie=.02+.98*float(ss(.0,.92,u)); tr=np.sin(T*70)*.030*(1-ss(.5,.9,u)); kw=dict(yaw=tr,roll=tr*.6,ceja=.8*float(ss(0,.4,u)),boca=float(ss(0,.4,u)),resp=1-u); c=(lp((-.9,-3.0,.45),(-.45,-2.5,.80),float(ss(0,1,u))),lp((0,0,.30),(0,0,.66),float(ss(0,1,u))),42,2.7,3.); car=float(ss(.55,.95,u)); sh=.003
        elif n==4: # 5 not breathing
            hie=1.; car=1.; kw=dict(ceja=.8,boca=1.,resp=0.); c=(lp((.62,-1.25,.98),(.48,-1.18,.94),u),(.06,-.10,.80),44,1.2,5.5)
        elif n==5: # 6 the heart inside: beats, freezes, stops
            hie=1.; car=1.; al=.46; kw=dict(ceja=.8,boca=1.,resp=0.); p=float(ss(.45,.78,u)); cor=(1+.13*late(v+.02)*(1-p),p); c=(lp((.18,-2.15,.62),(.02,-1.62,.52),float(ss(0,1,u))),lp((0,0,.55),(0,0,.45),u),46,1.6,3.4)
        elif n==6: # 7 days and nights fly
            hie=1.; car=1.; kw=dict(ceja=.8,boca=1.,resp=0.); w_=u*math.pi*.42-.5; c=(A(math.sin(w_)*3.7,-math.cos(w_)*3.7,.75+.25*u),(0,0,.55),42,3.6,3.); amb='rapido'
        elif n==7: # 8 spring
            w=float(ss(.05,.85,u)); hie=1.-float(ss(.25,1.0,u)); car=1-float(ss(.1,.4,u)); ab=float(ss(.74,.88,u)); kw=dict(ceja=.2*(1-ab),boca=.5-1.6*ab,resp=0.,parp=1.-.98*ab); c=(lp((.20,-4.3,.50),(-.15,-3.6,.66),float(ss(0,1,u))),(0,0,.62),36,3.8,4.); ell=True; nieve=1-w
        elif n==8: # 9a he looks down: what is wrong with my heart? hand on the chest
            w=1.; q=float(ss(.18,.55,u)); R_.brazo('R',lp(A(-.26,-.27,.085),A(-.19,-.31,.40),q),norm(lp(A(-.2,-.8,-.37),A(.9,.10,.22),q))); kw=dict(pitch=.50*q,yaw=.14*np.sin((T-a)*7)*q,lean=.06*q,boca=-1.1+1.7*q,ceja=.7*q,parp=.02); c=(lp((-.50,-2.95,.62),(-.32,-2.45,.60),float(ss(0,1,u))),(0,-.05,.60),40,2.6,3.6); ell=True; nieve=0
        elif n==9: # 9b inside: the heart is still ice
            w=1.; al=.42; p=1.; cor=(1+.014*math.sin(f*2.6)*float(ss(.4,1,u)),p); R_.brazo('R',A(-.24,-.33,.40),norm(A(.55,-.1,.6))); kw=dict(pitch=.46,yaw=.10*np.sin((T-a)*5),lean=.06,boca=.8,ceja=.8,parp=.02); c=(lp((-.10,-1.95,.55),(.04,-1.55,.48),float(ss(0,1,u))),(0,0,.47),46,1.6,3.4); nieve=0
        elif n==10: # 10a like yours: looks at us, takes something out of the pocket (we only see the back)
            w=1.; foto=True; gira=1.; pone=float(ss(0,.26,u)); apar=float(ss(.14,.40,u)); sal=float(ss(.28,.74,u)); CF,ek,_=s.sacar(sal)
            for q,g,k_,ini,d0 in(('L',1,pone,A(.26,-.27,.085),A(.2,-.8,-.37)),('R',-1,float(ss(.62,.86,u)),lp((-.19,-.31,.40),(-.46,-.42,.36),apar),norm(lp((.9,.10,.22),(-.25,-1.,.35),apar)))): mano=CF+A(g*(.262*ek+.02*(1-sal)),-.075+.145*sal,.115-.1475*sal); R_.brazo(q,lp(ini,mano,k_),norm(lp(d0,lp(A(-g*.25,.15,-1.),A(-g*.35,-1.,.25),sal),k_)))
            q=float(ss(.05,.35,u)); kw=dict(pitch=.50*(1-q)+.04,lean=.06*(1-q),boca=.8,ceja=.9,parp=.10); c=(lp((-.42,-2.75,.66),(-.16,-2.15,.66),float(ss(0,1,u))),(0,-.12,.58),42,2.3,3.4); ell=True; nieve=0
        elif n==11: # 10b still winter for him: turns the photo on "since she left"
            amb='noche'; abraza(); gira=1-float(ss(en('i',.36),en('i',.56),t)); kw=dict(pitch=.26-.10*(1-gira),**triste()); c=(lp((.34,-2.35,.80),(.08,-1.55,.64),float(ss(0,1,u))),lp((0,-.2,.62),(0,-.35,.55),u),44,1.6,3.6); lag=[v*.9]
        elif n==12:   # drops to his knees while one hand grabs the visor
            amb='noche'; k0=CORTE[12]; ca=lambda x:float(np.clip((x-k0-.04)/.36,0,1))**1.8; ma=float(np.clip((t-k0-.12)/.36,0,1))**2; zz=[R_.rodillas(ca(x)) for x in T]; k=ca(t); zk=R_.rodillas(k); G=TR(z=np.array(zz)); tirada=True; cae=float(np.clip((v+.02)/.34,0,1))**1.7
            for q,g in(('L',1),('R',-1)): R_.brazo(q,lp((g*.56,-.22,.62),(g*.43,-.31,.085-zk),ma),norm(lp((g*.7,-.3,.6),(g*.6,-.8,-.25),ma)))
            kw=dict(pitch=.10+.22*k,lean=.22*k,boca=1.,ceja=1.,parp=1.,resp=0.); c=(lp((-.55,-3.15,.50),(-.34,-2.55,.60),float(ss(0,1,u))),lp((0,0,.74),(0,-.08,.66),k),40,2.8,3.4); sh=.018*math.exp(-max(0,t-k0-.40)*9)*(t-k0>.40)
            if n==13:     # off with the visor: both hands up, pull, throw it on the snow
                q1,q2,q3=float(ss(.02,.28,u)),float(ss(.30,.55,u)),float(ss(.55,.88,u)); vp=lp((0,-.06,1.005),(0,-.52,.90),q2)*(1-q3)+A(-.66,-.42,.075)*q3; quita=vp; kw=dict(pitch=-.10*q2,lean=.22*(1-q2)+.04,boca=1.,ceja=.6,parp=1.,resp=0.); c=(lp((-.30,-2.65,.62),(-.12,-2.15,.70),float(ss(0,1,u))),(0,-.15,.66),42,2.3,3.4)
                suelta=float(ss(.66,.90,u))
                for q,g in(('L',1),('R',-1)): R_.brazo(q,lp(lp((g*.43,-.31,.085-zk),vp+A(g*.36,0,-zk),q1),(g*.43,-.31,.085-zk),suelta),norm(lp(lp((g*.6,-.8,-.25),(-g*.35,-.3,.9),q1),(g*.6,-.8,-.25),suelta)))
        elif n in(14,15,16,17,18,19): # the madness: on his knees, hands on the ground, beams out of his own eyes, her face on the moon
            amb='noche'; v0=t-TC; rayo=float(ss(0,.10,v0)); zk=R_.rodillas(1.); G=TR(z=zk); tirada=True; [R_.brazo(q,A(g*.43,-.31,.085-zk),norm(A(g*.6,-.8,-.25))) for q,g in(('L',1),('R',-1))]; kw=dict(pitch=-.62+.2*math.exp(-v0*14),lean=.22,yaw=0*T,boca=1.,resp=.4,ceja=.6); sh=.013*rayo*(1-.5*u); quita=True; luna=float(ss(.9,1.9,v0)); q=CORTE[17]; rec=2*int(t>=q-1e-6); luna*=1-.9*math.exp(-((t-q)/.10)**2)      # her face, then her walking away (the part that matters)
            # the light goes where he looks: from the front we see the light and never the moon; for the moon we stand behind him
            if n==14: c=(lp((.45,-2.7,.62),(.80,-3.9,.50),float(ss(-.1,1,u))),lp((0,0,.72),(0,-.2,1.22),float(ss(.15,.9,u))),32,3.2,4.)
            elif n==15: G=TR(z=zk,rz=math.pi); c=(lp((.75,-3.9,1.25),(.35,-5.4,1.45),float(ss(0,1,u))),lp((0,2,1.75),(0,2,2.25),u),34,4.8,6.)
            elif n==17: G=TR(z=zk,rz=math.pi); c=(lp((.55,-4.2,1.3),(.25,-4.6,1.5),u),lp((0,58,24.5),(0,58,25.5),u),lp((62,),(80,),float(ss(0,1,u)))[0],60,11.)      # the memory itself: now it is the two of them
            elif n==18: lag=[v*.9,v*.9+.8]; sh=.012; c=(lp((-.62,-2.25,.34),(-.30,-1.70,.36),float(ss(0,1,u))),lp((0,-.1,.78),(0,-.15,.92),u),46,1.9,3.4)      # what it costs him: face, tears, hands in the snow
            elif n==19: G=TR(z=zk,rz=math.pi); c=(lp((1.0,-4.2,.55),(-.6,-7.6,2.5),float(ss(0,1,u))),lp((0,2,1.65),(0,3,2.7),float(ss(0,1,u))),36,5.,6.)      # alone in the forest while she is with the other one
            else: G=TR(z=zk,rz=math.pi); w_=2.05-1.95*float(ss(0,.95,u)); c=(A(math.sin(w_)*3.5,-math.cos(w_)*3.5,.45),(0,0,1.15+.28*u),26,3.4,5.)
        else:      # 13 ice again, with the photo and the moon
            amb='noche'; abraza(); luna=1.; rec=2; q=float(ss(.05,.75,u)); hie=.02+.98*q; car=float(ss(.6,.95,u)); kw=dict(pitch=.06,resp=1-q,**triste()); c=(lp((.9,-4.4,.62),(.32,-2.55,.78),float(ss(0,1,u))),lp((0,0,1.05),(0,-.1,.74),float(ss(0,1,u))),38,3.0,4.); lag=[v*.5+.1]
        if amb=='dia': s.dia(w)
        elif amb=='noche': s.noche(1+.25*rayo)
        else:
            x=(v*2.6)%1; dn=.5+.5*math.cos(x*TAU); s.dia(0.); cd=m.cielo; k=.16+.84*dn; m.cielo=dict(uHor=tuple(A(*cd['uHor'])*k+A(.35,.12,.02)*max(0,1-abs(dn-.45)*4)),uCen=tuple(A(*cd['uCen'])*k),uNub=tuple(A(*cd['uNub'])*k),uModo=(1,.9,1.2*(1-dn),0.)); m.fog=m.cielo['uHor']; m.luces=[]; w_=x*TAU; m.luz((4*math.sin(w_),-2.6,1.0+3.2*dn),(0,0,.5),1.6,60+190*dn,tuple(lp((1,.45,.2),(1,.88,.72),dn)),True); m.luz((3,3,3.5),(0,0,.5),2.5,330,(.45,.65,1),True); m.luz((0,0,16),(0,0,0),22,350+1200*dn,(.62,.78,1))
        e,to,le,fo,fs=c; e=A(*e); to=A(*to); j=A(math.sin(t*1.9)*.008+sh*math.sin(f*2.9),0,math.sin(t*2.7+1)*.006+sh*math.sin(f*3.7+1)); m.cam(e+j,to+j*.5,le,fo,fs); m.t=t if amb!='rapido' else t*9
        MR=R_.pon(T,G=G,**kw); CB=R_.cab()
        if n in(15,16,17,19):                # the head really aims at the moon
            for _ in range(2): d=CB[0][:3,:3]@A(0,-1.,0); kw['pitch']-=math.atan2(26.05,58.)-math.asin(d[2]); MR=R_.pon(T,G=G,**kw); CB=R_.cab()
        if n==12 or (quita and t-TC<.62):      # one hand on the visor; at TC he yanks it off like a cork
            Mh=CB[0]; Rh=Mh[:3,:3]; cv_=A(0,-.06,.945); cara=Rh@cv_+Mh[:3,3]; lado=Rh@A(-1.,0,0); bajo=R_.rodillas(1.) if n>12 else zk; bajo=float(np.ravel(bajo)[0])
            if n==12: mano=cara+lado*.34-A(0,0,bajo); kk=float(ss(.0,.34,v)); R_.brazo('R',lp(A(-.56,-.22,.62),mano,kk),norm(lp(A(-.7,-.3,.6),A(.35,-.5,.8),kk)))
            else:
                v0=t-TC; tira=float(ss(0,.16,v0)); cae_v=float(ss(.18,.55,v0)); sale=cara+Rh@A(0,-1.,0)*.30*tira+lado*.34*tira; cen=lp(sale,A(-.66,-.48,.075),cae_v)+A(0,0,.16*math.sin(math.pi*cae_v)); U,_,Vt=np.linalg.svd((1-cae_v)*Rh+cae_v*np.eye(3)); vuelo=TR(*cen); vuelo[:,:3,:3]=U@Vt; vuelo=vuelo@TR(*(-cv_))
                suelta=float(ss(.24,.60,v0)); R_.brazo('R',lp(cen+lado*.34*(1-cae_v)-A(0,0,bajo),A(-.43,-.31,.085-bajo),suelta),norm(lp(A(.35,-.5,.8),A(-.6,-.8,-.25),suelta)))
            MR=R_.pon(T,G=G,**kw); CB=R_.cab()
        ge=TR(-1.05,3.0,0,rz=.35); go=TR(-1.95,3.0,0,rz=-.35)
        ME=s.E.pon(T,roll=-.16,boca=-1.3,yaw=-.35); MO=s.O.pon(T,roll=.16,boca=-1.3,yaw=.35); I=np.broadcast_to(np.eye(4),(2,1,4,4)); X=[]
        def pieza(M): X.append(np.broadcast_to(M,(2,4,4)) if np.ndim(M)==2 else M); return IDE+len(X)
        cuerpo,bolsa=(H['rt'],H['bolt']) if n>=12 else (H['r'],H['bol'])      # the suit comes on with the visor
        L=[(cuerpo,[[0,0,0,1,0,0,.5,10+hie*1.0 if hie>0 else 0]],True,None,al),(H['sue'],[[0,0,0,1,0,IDE,0,0]],False)]; P_=s.AR; L+=[(H[k],P_[i::7]+(P_[i+4::7] if i<3 else []),False) for i,k in enumerate(('p1','p2','t1','t2'))]
        if amb=='noche': L[-2:]=[(h,[q for q in i if q[1]<0] or [[0,-90,0,1,0,IDE,0,0]],cs) for h,i,cs in L[-2:]]   # no trunk in front of the moon
        if car>.02: L.append((H['car'],[[0,0,0,1,0,0,0,0]],True,None,al))
        if cor:
            z,p=cor
            M=np.eye(4); M[:3,:3]=euler(R(90)-.05,0,0)[0]*.66*z; M[:3,:3]=euler(0,0,.12*math.sin(t*1.3))[0]@np.eye(3)*.66*z; M[:3,3]=(0,-.10,.40); b_=pieza(M)
            if p<.98: L.append((H['cor'],[[0,0,0,1,0,b_,.5,0]],False,None,1-p*.999))
            if p>.02: M2=M.copy(); M2[:3,:3]*=1.012; L.append((H['cor_h'],[[0,0,0,1,0,pieza(M2),.5,0]],False,None,p))
            m.luz((0,-1.5,.55),(0,0,.42),.5,9*z*(1-p)+4,(1,.35,.30) if p<.5 else (.4,.75,1),False,False,1.)
        if w>.02:
            g=s.HI.copy(); q=np.clip(w*1.7-np.hypot(g[:,0],g[:,1])*.06,0,1); g[:,3]*=q; g=g[q>.03]; o=len(g)//2; L+=[(H['h1'],g[:o],False),(H['h2'],g[o:],False)]; g=s.FL.copy(); q=np.clip(w*3-1.4-g[:,6]*.6,0,1); g[:,3]*=q*(1+.25*np.sin(q*np.pi)); g=g[q>.03]; o=len(g)//2
            if o: L+=[(H['fa'],g[:o],False),(H['fb'],g[o:],False)]
        if foto or tirada: CF,ek,ix=s.sacar(sal); ej=math.sin(math.pi*gira); M=(TR(rz=math.pi if n in(15,16,17,19) else 0.)@TR(.03*cae,-.52-.34*cae,.52-.485*cae,rx=(-math.pi/2+.03)*cae,rz=.12*cae) if tirada and not foto else TR(*(CF-A(0,.085*ej,0)),rx=ix+math.pi*gira))@np.diag([ek,ek,ek,1.])@TR(0,0,-.2175); b_=pieza(M); L+=[(H['marco'],[[0,0,0,1,0,b_,.4,0]],True),(H['foto'],[[0,0,0,1,0,pieza(M@TR(0,-.020,.2175)),0,0]],False)]
        if roto:
            L=[x for x in L if x[0] not in(H['r'],H['car'],H['bol'])]; b_=None
            K=[s.roto(x-TI_) for x in T]
            for j in range(len(s.TZ['cen'])): i_=pieza(np.stack([K[0][j],K[1][j]])); b_=i_ if b_ is None else b_
            L.append((H['trozos'],[[0,0,0,1,0,b_,.5,11]],True))
        if not roto and n==12: L.append((H['vis'],[[0,0,0,1,0,0,0,0]],True,None,al))
        if quita is not None:
            vz=vuelo if t-TC<.55 else TR(-.66,-.48,.075)@TR(0,.06,-.945)
            if n in(15,16,17,19) and t-TC>=.55: vz=TR(rz=math.pi)@vz
            L.append((H['vis'],[[0,0,0,1,0,pieza(vz)-HI['cabeza'],0,0]],True))
        if not roto: L.append((bolsa,[[0,0,0,1,0,0,.5,10+hie if hie>0 else 0]],False,None,al))
        for q in lag:
            for g in(1,-1):
                k=(q+(.35 if g<0 else 0))%1.6; p=lp((g*.225,-.262,.852),(g*.245,-.335,.735),float(ss(0,.8,k))); r_=.019*float(ss(0,.12,k)); z=max(0,k-.8)
                p=CB[0][:3,:3]@p+CB[0][:3,3]; p[2]-=4.0*z*z
                if p[2]>.02: M=np.eye(4); M[:3,:3]=np.diag([r_,r_,r_*1.45]); M[:3,3]=p; L.append((H['lag'],[[0,0,0,1,0,pieza(M),0,0]],False))
        if amb=='noche': s.luna(luna,rec); lu=A(0,58,27.) if n<20 else A(-9,58,21.5); q=norm(lu-m.C[0]); M=TR(*lu,rx=math.asin(q[2]),rz=-math.atan2(q[0],q[1])); L.append((H['luna'],[[0,0,0,1,0,pieza(M),0,0]],False)) if n not in(10,11,12,13,14,18) else None
        Bn=np.concatenate([MR,ge@I[:,0] if False else ME,MO,I]+[x[:,None] for x in X],1) if True else None; m.huesos(Bn[0],Bn[1])
        if nieve>.05: ad.append(copos(m.C,f*(7 if amb=='rapido' else 1),int(1500*nieve)))
        if rayo>0:
            M=CB[0]; p=M[:3,:3]@A(0,-.28,.93)+M[:3,3]; d=norm(M[:3,:3]@A(0,-1.,0)); k=rayo*(1+.10*math.sin(f*2.7)); LL=2+58*rayo; col=A(1,.012,.006)*2.4; oj=dict(rx=.14,ry=.127,yc=-.135,zc=.93,abre=.30); ad+=[franja(M,LL,col*k,1.,False,1.,cx=g*.222,ancho=.098,alto=.070*k,**oj) for g in(1,-1)]+[franja(M,LL,A(1,.008,.004)*.9*k,0.,True,1.,cx=g*.222,ancho=.128,alto=.125*k,**oj) for g in(1,-1)]; rn=np.random.default_rng(f*7); q=rn.uniform(.1,2.6,60); vv=rn.normal(size=(60,3))*(.04+.09*q)[:,None]; ad.append(Ejercito.chispas(None,[(p+d*a_+b_,b_*.25+d*.05,r_) for a_,b_,r_ in zip(q,vv,rn.uniform(.002,.005,60))],A(1,.14,.08)*14)); m.luz((0,-1.6 if n in(14,18) else 1.6,2.2),(0,0,.8),1.2,55*k,(1,.07,.05),False,False); m.flash=.55*math.exp(-((t-TC-.05)/.05)**2); m.flashc=(1.,.22,.15)
        tx=[x for q,x in s.S if q<=t+1e-6]; tx=tx[-1] if tx else ''
        if tx!=s.st: s.st=tx; m.texto(tarjeta(tx,m.w) if tx else None,0,round(1370*m.w/1080))
        m.dibuja(L,np.concatenate(ad) if ad else None,s.N,suelo=False)
    def sacar(s,k):
        """the photo out of the pocket: centre, scale, tilt. 0 = hidden in the pocket, 1 = held in front of the chest"""
        z=np.interp(k,[0,.45,1],[.255,.475,.3825]); y=np.interp(k,[0,.35,1],[-.214,-.235,-.475]); return A(0,float(y),float(z)),.30+.70*float(ss(.25,1,k)),-.14*k
    def cae(s,tau):
        """stiff, it tips over backwards"""
        q=float(np.clip(tau/(TI_-CORTE[1]),0,1))**2.0; ang=-q*math.radians(80); C,S_=math.cos(ang),math.sin(ang); R_=np.eye(4); R_[1:3,1:3]=[[C,-S_],[S_,C]]; P=np.eye(4); P[:3,3]=(0,.325,.03); Q=np.eye(4); Q[:3,3]=(0,-.325,-.03); return P@R_@Q
    def rompe(s):
        """fly and bounce, worked out once. Slow motion right at the hit"""
        G=s.cae(TI_-CORTE[1]); c=s.TZ['cen']; r=np.maximum(s.TZ['rad'],.006); K=len(c); rn=np.random.default_rng(3); p=c@G[:3,:3].T+G[:3,3]; o=A(-.25,.95,.05); d=norm(p-o); v=d*rn.uniform(.9,3.8,(K,1))+rn.normal(0,.55,(K,3)); v[:,2]=np.abs(v[:,2])*.9+rn.uniform(.3,2.2,K); v[:,1]=np.maximum(v[:,1],-2.2); p[:,2]=np.maximum(p[:,2],r)
        eje=norm(rn.normal(size=(K,3))); w=rn.uniform(4,19,K); ang=np.zeros(K); h=1/240; s.SIM=[]
        for i in range(int(2.6/h)):
            tau=i*h
            if i%4==0: s.SIM.append((p.copy(),ang.copy()))
            dt=h*(.22 if tau<.40 else 1.); v[:,2]-=9.8*dt; p=p+v*dt; ang=ang+w*dt; g=p[:,2]<r; p[g,2]=r[g]; v[g,2]=np.where(v[g,2]<-.7,-v[g,2]*.30,0); v[g,:2]*=1-7*dt; w[g]*=1-9*dt
        s.G0=G; s.EJE=eje
    def roto(s,tau):
        """(pieces,4,4) at tau seconds after the hit"""
        k=min(len(s.SIM)-1.001,max(0,tau)*60); i=int(k); f=k-i; p=s.SIM[i][0]*(1-f)+s.SIM[i+1][0]*f; an=s.SIM[i][1]*(1-f)+s.SIM[i+1][1]*f; x,y,z=s.EJE.T; C,S_=np.cos(an),np.sin(an); u=1-C
        R_=np.stack([C+x*x*u,x*y*u-z*S_,x*z*u+y*S_,y*x*u+z*S_,C+y*y*u,y*z*u-x*S_,z*x*u-y*S_,z*y*u+x*S_,C+z*z*u],1).reshape(-1,3,3)@s.G0[:3,:3]; M=np.tile(np.eye(4),(len(p),1,1)); R_[-702:-700]=np.eye(3); M[:,:3,:3]=R_; M[:,:3,3]=p-(R_@s.TZ['cen'][...,None])[...,0]; return M
    def salto(s,P,ex,alto=False):
        """legs stretch back in the air, arms open; on the ground nothing moves, so nothing slides"""
        ex=np.asarray(ex)[:,None]
        for q,g in(('L',1),('R',-1)): a0,d0=A(g*.33,.27,.055),A(g*.33,-.88,-.09); P.pata(q,a0+(A(g*.30,.50,-.22)-a0)*ex,norm(d0+(A(g*.25,.55,-1.)-d0)*ex)); b0,e0=A(g*.26,-.27,.085),A(g*.2,-.8,-.37); P.brazo(q,b0+((A(g*.46,-.22,.80) if alto else A(g*.36,-.42,.42))-b0)*ex,norm(e0+((A(g*.4,-.5,1.) if alto else A(g*.3,-1.,-.1))-e0)*ex))
if __name__=='__main__':
    O=sys.argv[1:]; S_='out'
    if O[0]=='foto':
        X=Film(1080,int(O[2]) if len(O)>2 else 8); r=[]
        for f in map(int,O[1].split(',')): X.cuadro(f); r.append(cv2.resize(X.m.foto()[...,::-1],(480,853),interpolation=3))
        cv2.imwrite(S_+'/film.jpg',np.hstack(r))
    if O[0]=='hoja':
        X=Film(540,8); r=[]; n=int(O[2]) if len(O)>2 else 2
        for i in range(len(CORTE)-1):
            a,b=CORTE[i],min(CORTE[i+1],FIN)
            for k in range(n): X.cuadro(min(NF-1,math.ceil(a*30)+int((b-a)*30*(k+.35)/n))); r.append(cv2.resize(X.m.foto()[...,::-1],(270,480),interpolation=3))
        c=8; r+=[r[0]*0]*(-len(r)%c); cv2.imwrite(O[1],np.vstack([np.hstack(r[i:i+c]) for i in range(0,len(r),c)]))
    if O[0]=='video':
        X=Film(int(O[2]) if len(O)>2 else 1080,int(O[3]) if len(O)>3 else 8); X.cuadro(0); v=Video(X.m,O[1],audio=Q+'/mezcla.wav' if os.path.exists(Q+'/mezcla.wav') else None); t=time.time()
        for f in range(NF): X.cuadro(f); v.pon()
        v.fin(); t=time.time()-t; print(NF,'fotos',round(t,1),'s')
