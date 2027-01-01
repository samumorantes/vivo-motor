"""python -X utf8 film.py hoja out.jpg | video out.mp4 [W N]"""
import sys,os,json,math,time,cv2,importlib.util,subprocess; Q=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,Q+'/../..')
from motor import *; from rana import franja; from bosque import *; from ejercito import Ejercito; from flamenco import *; from PIL import Image,ImageDraw,ImageFont
spec=importlib.util.spec_from_file_location('ranafilm',Q+'/../rana/film.py'); RF=importlib.util.module_from_spec(spec); spec.loader.exec_module(RF)
TI=json.load(open(Q+'/tiempo.json')); W_=TI['W']; TC=TI['T']; FIN=TI['FIN']; NF=round(FIN*30); ss=RF.ss; lp=RF.lp
en=lambda k,f:W_[k][0]+(W_[k][1]-W_[k][0])*f
CORTE=[0,en('h',.50),W_['a'][0]-.05,W_['b'][0]-.05,W_['c'][0]-.05,W_['d'][0]-.05,TC,TC+1.1,TC+3.3,TC+6.5,FIN+1]; CTA=TI['CTA']
SUB={'h':['SI UN FLAMENCO','COMIERA SOLO','ARÁNDANOS','¿SE VOLVERÍA AZUL?'],'a':['MIRA','LOS FLAMENCOS','NO SON ROSADOS'],'b':['NACEN GRISES'],'c':['Y LOS CAMARONES','QUE COMEN','LES DAN','ESE COLOR'],'d':['Y TÚ...'],'e':['PERDISTE TU COLOR','CUANDO ELLA','TE DEJÓ EN VISTO','Y SUBIÓ','UNA HISTORIA','CON OTRO']}
def subtitles():
    S=[]
    for k,C in SUB.items():
        n=np.cumsum([0]+[len(c)+1 for c in C]); a,b=W_[k]; S+=[(a+(b-a)*z/n[-1],c) for c,z in zip(C,n)]+([] if k in('d','e') else [(b+.05,'')])
    return sorted(S+[(TC,'(SE PROYECTA FLAMENCAMENTE)'),(TC+3.2,'')])
def look(f,roll=0.):
    f=norm(np.asarray(f,'f8')); y=-f; z=A(0,0,1); z=norm(z-y*(z@y)); x=np.cross(y,z); c,s_=math.cos(roll),math.sin(roll); x,z=x*c+z*s_,z*c-x*s_; return np.stack([x,y,z],1)
def M4(R,t): M=np.eye(4); M[:3,:3]=R; M[:3,3]=t; return M
def T4(*t): return M4(np.eye(3),t)
def align(a,b):
    a,b=norm(a),norm(b); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c+1e-9)
REST=curve(H0,n=NK); DREST=np.gradient(REST,axis=0)
def pose(head,face=(0,-1,-.12),roll=0.,lid=0.,sad=0.,drop=0.,kneel=0.,G=None,c1=None,c2=None,t=0.):
    """NB+1 matrices. head = world position before G; kneel 0 standing, 1 down on folded legs"""
    B=np.tile(np.eye(4),(NB+1,1,1)); br=.006*math.sin(t*3.1); d=A(0,0,-.62*kneel-drop); B[BODY]=T4(*(d+A(0,0,br)))
    base=NB0+d; head=np.asarray(head,'f8'); P=curve(head,base,None if c1 is None else c1,c2,n=NK); D=np.gradient(P,axis=0)
    for k in range(NK): B[NECK+k]=M4(align(DREST[k],D[k]),P[k])@T4(*(-REST[k]))
    H=look(face,roll); B[HEAD]=M4(H,head)
    for i,s in((0,1),(1,-1)):
        e=A(s*EYE[0],EYE[1],EYE[2]); a=math.radians(-62+150*lid); c,q=math.cos(a),math.sin(a); Rx=np.array([[1,0,0],[0,c,-q],[0,q,c]]); b=s*sad*.45; c,q=math.cos(b),math.sin(b); Ry=np.array([[c,0,q],[0,1,0],[-q,0,c]]); B[LID+i]=B[HEAD]@T4(*e)@M4(Ry@Rx,(0,0,0))@T4(*(-e))
        hip=A(s*.10,.02,.90)+d; foot=lp((s*.12,0,.03),(s*.25,-.16,.03),kneel); knee=lp((s*.11,.10,.47),(s*.24,.46,.05),kneel)
        for j,(a_,b_) in enumerate(((hip,knee),(knee,foot))):
            v=b_-a_; l=np.linalg.norm(v); z=v/l; x=norm(np.cross(A(0,1,0),z)); y=np.cross(z,x); B[LEG+3*i+j]=M4(np.stack([x,y,z*l],1),a_)
        B[LEG+3*i+2]=T4(*foot)
    if G is not None: B[1:]=np.asarray(G)@B[1:]
    B[0]=np.eye(4); return B
class Film(RF.Film):
    def __init__(s,W=1080,N=8):
        m=s.m=Motor(W,W*16//9); m.ajuste['sat']=1.22; m.ajuste['exp']=1.; s.N=N
        H=s.H={k:m.carga(v) for k,v in dict(grey=flamingo(2),chick=chick(),bb=blueberry(),blue=flamingo(3),pail=bucket(),pink=flamingo(),pale=flamingo(True),ella=flamingo(False,True),sh=shrimp(),fe=feather(),sue=suelo(),h1=hierba(1),luna=cuadro_plano(15,15,41,1.),p1=pino(1),p2=pino(7)).items()}
        V,F=bola(1,20,14); H['lag']=m.carga(malla(V,F,14))
        rn=np.random.default_rng(5); q=rn.uniform(-30,30,(260,2)); q=q[(np.hypot(*q.T)>9)&~((abs(q[:,0])<4)&(q[:,1]<4))]; s.AR=[[x,y,0,rn.uniform(.5,1.),rn.uniform(0,6),0,0,0] for x,y in q]
        q=rn.uniform(-9,9,(2600,2)); q=q[np.hypot(*q.T)>1.6]; s.HI=np.array([[x,y,0,rn.uniform(.7,1.2),rn.uniform(0,6),0,0,0] for x,y in q]); s.S=subtitles(); s.st=None; s.portrait()
    def portrait(s):
        """her two memories, made by the engine -> pictures on the moon"""
        m=s.m; pics=[]
        for back in(False,True):
            m.luces=[]; s.dia(1.); G=T4(0,0,0) if not back else M4(look((0,1,0)),(0,0,0))
            B=pose(H0+A(0,0,0),face=(.35,-1,-.05) if not back else (0,-1,-.05),roll=.18 if not back else 0.,lid=.12,G=G); h=(G[:3,:3]@H0)
            if back: m.cam((0,-6.4,1.45),(0,0,1.22),62,6.4,4.)
            else: m.cam((h[0]+.25,h[1]-1.55,h[2]+.02),(h[0],h[1],h[2]-.06),62,1.55,2.8)
            m.huesos(B); m.t=1.; m.dibuja([(s.H['ella'],[[0,0,0,1,0,0,.5,0]],True),(s.H['sue'],[[0,0,0,1,0,0,0,0]],False),(s.H['p1'],[a for a in s.AR if a[1]>0],False),(s.H['h1'],s.HI[s.HI[:,1]>.3],False)],None,16,suelo=False)
            im=m.foto(); hh,w=im.shape[:2]; im=cv2.resize(im[(hh-w)//2-int(.02*w):][:w],(1024,1024)); pics.append(np.clip(cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_RGB2GRAY),(0,0),2).astype('f4')/255*1.05+.05,0,1))
        rn=np.random.default_rng(8); y,x=np.mgrid[0:1024,0:1024]; c=np.zeros((1024,1024),'f4')
        for _ in range(60): a,b,r=rn.uniform(0,1024),rn.uniform(0,1024),rn.uniform(12,70); q=np.hypot(x-a,y-b)/r; c+=np.exp(-((q-1)/.16)**2)*.10-.08*(q<1)
        s.crat=np.clip(.80+c,0,1); s.caras=pics; s.luna(0.)
    def frame(s,f):
        m=s.m; t=f/30; n=max(i for i,c in enumerate(CORTE) if c<=t+1e-6); a,b=CORTE[n],CORTE[n+1]; u=(t-a)/(min(b,FIN)-a); v=t-a; H=s.H; m.luces=[]; m.flash=0.
        head=H0.copy(); kw={}; night=False; pale=0.; grey=0.; luna=0.; rec=0; rays=0.; blue=0.; pail=False; shr=[]; bbs=[]; baby=False; tears=False; sh=0.
        def shrimp_at(p,sc=1.,rz=0.,ry=0.): shr.append(M4(look((math.sin(rz),-math.cos(rz),0),ry),p)@np.diag([sc,sc,sc,1.]))
        def berry(p,sc=1.,r=0.): bbs.append(M4(look((math.sin(r),-math.cos(r),0),r*.7),p)@np.diag([sc,sc,sc,1.]))
        if n==0:      # head in a bucket full of blueberries, gobbling
            pail=True; dip=abs(math.sin(t*10)); head=A(.05*math.sin(t*4.3),-.80,.56+.12*dip); kw=dict(face=(.25*math.sin(t*4.3),-.50,-1.),lid=.35,c2=head+A(0,.06,.55))
            for i in range(6):      # berries jumping out
                k=(t*1.7+i*.173)%1.; g=1 if i%2 else -1; berry(A(g*(.10+.34*k),-.82-.05*(i%3),.44+.42*math.sin(math.pi*k)-.36*k*k),.75,t*4+i)
            c=(lp((1.55,-2.55,1.20),(1.05,-2.10,.95),u),lp((0,-.50,.70),(0,-.66,.55),u),44,2.6,3.)
        elif n==1:    # lifts its head with one in the beak... and turns blue
            pail=True; q=float(ss(0,.22,u)); az=en('h',.76); blue=float(ss(az-.05,az+.22,t)); head=lp((0,-.80,.62),(.04,-.42,1.66),q); fc=lp((0,-.5,-1.),(.16,-1,-.10),q); kw=dict(face=fc,lid=.02,roll=.12*blue)
            berry(head+norm(fc)*.315+A(0,0,-.085),.85,.6); e=(t-az); m.flash=.45*math.exp(-((e-.06)/.07)**2); m.flashc=(.35,.55,1.)
            c=(lp((.55,-3.55,1.10),(.30,-3.05,1.20),float(ss(0,1,u))),lp((0,-.45,.92),(0,-.45,1.00),u),40,2.9,3.2)
        elif n==2:    # they are not pink
            head=H0+A(.02*math.sin(t*2.2),0,.03*math.sin(t*3.1)); kw=dict(face=(.45*math.sin(t*2.4),-1,0),lid=.30,roll=.12*math.sin(t*2.6)); c=(lp((-1.9,-3.3,.55),(-.9,-3.0,1.25),float(ss(0,1,u))),lp((0,0,.90),(0,-.05,1.18),u),40,3.4,3.2)
        elif n==3:    # born grey: the baby
            baby=True; c=(lp((.62,-1.45,.72),(.28,-1.12,.66),float(ss(0,1,u))),(0,-.06,.50),50,1.15,2.8)
        elif n==4:    # grey and eating shrimp: the colour comes in
            grey=1-float(ss(.30,.95,u)); q=float(ss(0,.22,u))-float(ss(.55,.80,u)); bob=.05*abs(math.sin(t*9))*q; head=lp(H0,(0,-.74,.42),q)+A(0,0,bob); kw=dict(face=lp((0,-1,-.05),(0,-.45,-1.),q),lid=.40-.15*(1-q),c2=head+lp((0,.34,-.06),(0,.04,.52),q))
            for i,(x,y) in enumerate(((-.22,-.92),(.20,-.86),(-.06,-1.08),(.34,-1.05),(-.36,-.66))):
                k=(v*1.5+i*.37)%1.; shrimp_at(A(x,y,.05+.34*math.sin(math.pi*k)),.85,i*1.3,k*6.3)
            c=(lp((2.1,-2.7,.95),(1.35,-2.6,1.15),u),lp((0,-.38,.80),(0,-.30,1.05),u),42,3.1,3.)
        elif n==5:    # "and you... lost your colour": looks straight at the viewer and drains
            pale=float(ss(W_['e'][0],W_['e'][0]+1.8,t)); head=H0+A(0,0,-.07*pale); kw=dict(face=(0,-1,-.30+.14*u),lid=.10+.28*pale,sad=.9*pale); c=(lp((.34,-1.75,1.80),(.06,-1.12,1.80),float(ss(0,1,u))),H0+A(0,-.08,-.10),52,1.15,2.8)
        else:         # the hit: down on folded legs, eyes to the sky, rays. It never stops
            night=True; pale=1.; kn=float(np.clip(v/.28,0,1))**1.6 if n==6 else 1.; kw=dict(kneel=kn,lid=.02,sad=.7); head=lp(H0,(0,-.34,1.26),kn); v0=t-TC; rays=float(ss(0,.10,v0))
            if n==6: kw['face']=lp((0,-1,-.2),(0,-1,.95),float(ss(0,.14,v))); sh=.016*math.exp(-max(0,v-.28)*7)*(v>.28); c=(lp((.55,-3.0,.55),(.95,-3.8,.45),u),lp((0,0,.95),(0,-.2,1.35),u),32,3.2,4.)
            elif n==7: kw['G']=M4(look((0,1,0)),(0,0,0)); luna=float(ss(0,.7,v)); c=(lp((.95,-4.3,1.35),(.55,-5.3,1.6),u),lp((0,2,2.1),(0,2,2.6),u),34,5.,6.)
            elif n==8: kw['G']=M4(look((0,1,0)),(0,0,0)); rec=1; luna=1-.9*math.exp(-(v/.10)**2); c=(lp((.55,-4.6,1.55),(.20,-5.0,1.8),u),lp((0,58,24.5),(0,58,25.5),u),lp((62,),(84,),float(ss(0,1,u)))[0],60,11.)
            else: kw['G']=M4(look((0,1,0)),(0,0,0)); luna=1.; rec=0; c=(lp((.75,-4.2,1.25),(.35,-5.6,1.6),float(ss(0,1,u))),lp((0,2,2.0),(0,2,2.5),u),34,5.,6.)
        if night:
            s.noche(1+.25*rays)
        else: s.dia(1.)
        if n in(7,8,9):      # the head really aims at the moon
            hw=kw['G'][:3,:3]@head; kw['face']=kw['G'][:3,:3].T@norm(A(0,58,27.)-hw)
        B=pose(head,t=t,**kw); Bn=list(B); Z=[]
        def bone(M): Bn.append(M); return len(Bn)-1
        L=[]
        if baby:
            hop=.07*abs(math.sin(v*7.5))*math.exp(-v*1.2); L.append((H['chick'],[[0,0,hop,1,.22*math.sin(v*3.3),0,.5,0]],True))
        else:
            other,k=(H['blue'],blue) if blue>0 else (H['grey'],grey) if grey>0 else (H['pale'],pale)
            if k>0: L.append((other,[[0,0,0,1,0,0,.5,0]],True,None,k))
            if k<1: L.append((H['pink'],[[0,0,0,1,0,0,.5,0]],True))
        L+=[(H['sue'],[[0,0,0,1,0,0,0,0]],False),(H['p1'],s.AR[::2],False),(H['p2'],s.AR[1::2],False),(H['h1'],s.HI,False)]
        for M in shr: L.append((H['sh'],[[0,0,0,1,0,bone(M),.5,0]],True))
        if pail: L.append((H['pail'],[[0,-.82,0,1,0,0,.5,0]],True))
        for M in bbs: L.append((H['bb'],[[0,0,0,1,0,bone(M),.5,0]],True))
        if tears:
            for g in(1,-1):
                k=(v*.9+(.45 if g<0 else 0))%1.5; p=lp((g*.10,-.115,.0),(g*.12,-.13,-.11),float(ss(0,.7,k))); r_=.022*float(ss(0,.12,k)); z=max(0,k-.7); p=B[HEAD][:3,:3]@p+B[HEAD][:3,3]; p[2]-=2.6*z*z
                if p[2]>.02: L.append((H['lag'],[[0,0,0,1,0,bone(M4(np.diag([r_,r_,r_*1.45]),p)),0,0]],False))
        e,to,le,fo,fs=c; e=A(*e); to=A(*to); j=A(math.sin(t*1.9)*.008+sh*math.sin(f*2.9),0,math.sin(t*2.7+1)*.006+sh*math.sin(f*3.7+1)); m.cam(e+j,to+j*.5,le,fo,fs); m.t=t
        ad=[]
        if night: s.luna(luna,rec); lu=A(0,58,27.) if True else A(-9,58,22.); q=norm(lu-m.C[0]); L.append((H['luna'],[[0,0,0,1,0,bone(T4(*lu)@M4(look(-q),(0,0,0))),0,0]],False)) if n in(7,8,9) else None
        if rays>0:
            M=B[HEAD]; p=M[:3,3]; d=norm(M[:3,:3]@A(0,-1.,0)); k=rays*(1+.10*math.sin(f*2.7)); LL=2+58*rays; col=A(1,.012,.006)*2.4; o=dict(rx=.14,ry=.13,yc=0.,zc=EYE[2],abre=.30); ad+=[franja(M,LL,col*k,1.,False,1.,cx=g*.09,ancho=.050,alto=.042*k,**o) for g in(1,-1)]+[franja(M,LL,A(1,.008,.004)*.9*k,0.,True,1.,cx=g*.09,ancho=.072,alto=.085*k,**o) for g in(1,-1)]
            rn=np.random.default_rng(f*7); q=rn.uniform(.1,2.6,50); vv=rn.normal(size=(50,3))*(.03+.08*q)[:,None]; ad.append(Ejercito.chispas(None,[(p+d*a_+b_,b_*.25+d*.05,r_) for a_,b_,r_ in zip(q,vv,rn.uniform(.002,.005,50))],A(1,.14,.08)*14)); m.luz((0,-1.6 if n==6 else 1.6,2.4),(0,0,1.0),1.2,55*k,(1,.07,.05),False,False); m.flash=.55*math.exp(-((t-TC-.05)/.05)**2); m.flashc=(1.,.22,.15)
        tx=[x for q,x in s.S if q<=t+1e-6]; tx=tx[-1] if tx else ''
        if tx!=s.st: s.st=tx; m.texto(RF.tarjeta(tx,m.w) if tx else None,0,round(1370*m.w/1080))
        Bn=np.stack(Bn); m.huesos(Bn); m.dibuja(L,np.concatenate(ad) if ad else None,s.N,suelo=False)
def cta(video,w):
    """the projection keeps going, blurred, with the call to action in the middle"""
    im=Image.new('RGBA',(1080,1920)); d=ImageDraw.Draw(im); d.rectangle([0,0,1080,1920],fill=(0,0,0,60))
    for i,(txt,sz,col) in enumerate((('ENVÍALE ESTO',120,(255,255,255)),('A TU AMIGO',120,(255,255,255)),('QUE ANDA',120,(255,255,255)),('SIN COLOR',160,(255,218,52)))):
        f=ImageFont.truetype(RF.FONT,sz); d.text((540,720+i*150+(30 if i==3 else 0)),txt,font=f,fill=col,anchor='mm',stroke_width=10,stroke_fill=(8,8,17))
    png=Q+'/cta.png'; im.resize((w,w*16//9),Image.LANCZOS).save(png); tmp=video+'.tmp.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-i',video,'-i',png,'-filter_complex',f"[0:v]gblur=sigma={w/60}:enable='gte(t,{CTA})'[b];[b][1:v]overlay=enable='gte(t,{CTA})',format=yuv420p",'-c:v','h264_nvenc','-cq','20','-c:a','copy','-movflags','+faststart',tmp],check=True); os.replace(tmp,video)
if __name__=='__main__':
    O=sys.argv[1:]
    if O[0]=='hoja':
        X=Film(360,6); r=[]
        for i in range(len(CORTE)-1):
            a,b=CORTE[i],min(CORTE[i+1],FIN)
            for k in(.3,.85): X.frame(min(NF-1,math.ceil(a*30)+int((b-a)*30*k))); r.append(cv2.resize(X.m.foto()[...,::-1],(270,480)))
        r+=[r[0]*0]*(-len(r)%8); cv2.imwrite(O[1],np.vstack([np.hstack(r[i:i+8]) for i in range(0,len(r),8)]))
    if O[0]=='video':
        X=Film(int(O[2]) if len(O)>2 else 1080,int(O[3]) if len(O)>3 else 8); X.frame(0); v=Video(X.m,O[1],audio=Q+'/mezcla.wav'); t=time.time()
        for f in range(NF): X.frame(f); v.pon()
        v.fin(); print(NF,'fotos',round(time.time()-t,1),'s'); cta(O[1],X.m.w)
