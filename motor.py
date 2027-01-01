"""VIVO: our real-time film engine. One picture = the mean of several fast passes (moving a little the lens, the lamps, the pixel and the time),
so soft shadows, depth of field, motion blur and clean edges come for free. python only sends numbers; the graphics card does the rest."""
import os,math,time,subprocess as sp,numpy as np,moderngl as gl
os.makedirs(os.path.dirname(os.path.abspath(__file__))+'/cache',exist_ok=True)
import sombras as S
D=os.path.dirname(os.path.abspath(__file__))
def _ruido():
    f=D+'/cache/ruido.npz'
    if not os.path.exists(f):
        from scipy.spatial import cKDTree
        n=128; r=np.random.default_rng(1); k=np.fft.fftfreq(n,1/16.); K=np.sqrt(k[:,None,None]**2+k[None,:,None]**2+k[None,None,:]**2)*n/n; q=K/16*16
        W=np.fft.fftn(r.normal(size=(n,)*3)); fr=np.sqrt((np.fft.fftfreq(n)[:,None,None]*8)**2+(np.fft.fftfreq(n)[None,:,None]*8)**2+(np.fft.fftfreq(n)[None,None,:]*8)**2); W*=np.exp(-((fr-.62)/.26)**2); v=np.fft.ifftn(W).real; v/=v.std(); v=np.tanh(v*.42)*.78
        g=[(np.roll(v,-1,a)-np.roll(v,1,a))*4 for a in range(3)]; N=np.stack([v]+g,-1).astype('f2').transpose(2,1,0,3)
        P=(np.stack(np.meshgrid(*[np.arange(16)]*3,indexing='ij'),-1).reshape(-1,3)+r.random((4096,3))); x=(np.arange(n)+.5)/8; X=np.stack(np.meshgrid(x,x,x,indexing='ij'),-1).reshape(-1,3); d,_=cKDTree(P,boxsize=16).query(X,workers=-1); np.savez(f,n=N,v=d.reshape(n,n,n).astype('f2').transpose(2,1,0))
    z=np.load(f); return z['n'],z['v']
def mira(e,to,roll=0.):
    e,to=np.array(e,'f8'),np.array(to,'f8'); f=to-e; f/=np.linalg.norm(f); u0=(0,0,1.) if abs(f[2])<.999 else (0,1.,0); r=np.cross(f,u0); r/=np.linalg.norm(r); u=np.cross(r,f); c,s=math.cos(roll),math.sin(roll); r,u=r*c+u*s,u*c-r*s; return r,u,f
def vista(r,u,f,e): M=np.eye(4); M[0,:3],M[1,:3],M[2,:3]=r,u,-f; M[:3,3]=-M[:3,:3]@e; return M
def proy(fx,fy,n,f): P=np.zeros((4,4)); P[0,0],P[1,1]=fx,fy; P[2,2]=(f+n)/(n-f); P[2,3]=2*f*n/(n-f); P[3,2]=-1; return P
class Motor:
    def __init__(s,w=1080,h=1920,sombra=1536):
        c=s.c=gl.create_standalone_context(require=430); s.w,s.h=w,h; s.P={}; s.V={}; s.obj=[]; n,v=_ruido()
        s.tn=c.texture3d((128,)*3,4,n.tobytes(),dtype='f2'); s.tv=c.texture3d((128,)*3,1,v.tobytes(),dtype='f2')
        for t in(s.tn,s.tv): t.filter=(gl.LINEAR,gl.LINEAR)
        l=np.load(D+'/color_agx.npy'); s.lut=c.texture3d((64,)*3,3,l.tobytes(),dtype='f2',alignment=2); s.lut.filter=(gl.LINEAR,gl.LINEAR); s.lut.repeat_x=s.lut.repeat_y=s.lut.repeat_z=False; s.tn.build_mipmaps(); s.tn.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        for k,a,b in(('geo',S.GEO_V,S.GEO_F),('som',S.GEO_V,S.VACIO),('luz',S.PLENO,S.LUZ_F),('adi',S.ADI_V,S.ADI_F),('tono',S.PLENO,S.TONO_F),('cal',S.PLENO,S.CAL_F),('blur',S.PLENO,S.BLUR_F),('fin',S.PLENO,S.FIN_F),('y',S.PLENO,S.Y_F),('uvc',S.PLENO,S.C_F),('sky',S.PLENO,S.COMUN+'in vec2 uv;out vec4 o;uniform mat4 uI;void main(){vec4 a=uI*vec4(uv*2.-1.,1,1);o=vec4(min(cielo(normalize(a.xyz/a.w)),vec3(8)),1);}'),('env',S.PLENO,S.COMUN+'in vec2 uv;out vec4 o;void main(){float a=(uv.x-.5)*2.*PI,t=uv.y*PI;vec3 d=vec3(sin(t)*cos(a),sin(t)*sin(a),cos(t));o=vec4(d.z<0.?(uModo.x>.5?uHor*.5:vec3(.012,.016,.026)):cielo(d),1);}')): s.P[k]=c.program(vertex_shader=a,fragment_shader=b); s.V[k]=c.vertex_array(s.P[k],[]) if a==S.PLENO else None
        t4=lambda w,h,d='f2',n=4:c.texture((w,h),n,dtype=d); 
        def gb(w,h):
            T=[t4(w,h) for _ in range(5)]; z=c.depth_texture((w,h)); z.compare_func=''; z.filter=(gl.NEAREST,gl.NEAREST)
            for t in T: t.filter=(gl.NEAREST,gl.NEAREST)
            z.repeat_x=z.repeat_y=False; return dict(T=T,z=z,f=c.framebuffer(T,z),w=w,h=h)
        s.G=gb(w,h); s.M=gb(w//2,h//2); s.tr=t4(w//2,h//2); s.tr.repeat_x=s.tr.repeat_y=False; s.tr.build_mipmaps(); s.tr.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR); s.fr=c.framebuffer([s.tr],s.M['z']); s.tl=t4(w,h); s.fl=c.framebuffer([s.tl],s.G['z']); s.ta=t4(w,h,'f4'); s.fa=c.framebuffer([s.ta]); s.te=t4(768,384); s.ts=t4(w//2,h//2); s.ts.repeat_x=s.ts.repeat_y=False; s.fs=c.framebuffer([s.ts]); s.fe=c.framebuffer([s.te]); s.te.repeat_y=False
        s.Z=[]; s.ZN=sombra
        for _ in range(4): z=c.depth_texture((sombra,)*2); z.compare_func='<='; z.repeat_x=z.repeat_y=False; s.Z.append((z,c.framebuffer(depth_attachment=z)))
        fb=lambda t:(t,c.framebuffer([t])); s.tt=fb(t4(w,h)); s.bl=[(fb(t4(w//k,h//k)),fb(t4(w//k,h//k))) for k in(4,16,48)]; s.ff=fb(c.texture((w,h),4)); s.fy=fb(c.texture((w,h),1)); s.fu=fb(c.texture((w//2,h//2),2))
        for t in [s.tt[0]]+[x[0] for p in s.bl for x in p]: t.repeat_x=t.repeat_y=False
        s.copia=c.program(vertex_shader=S.PLENO,fragment_shader='#version 430\nin vec2 uv;out vec4 o;uniform sampler2D uX;void main(){o=texture(uX,uv);}'); s.vc=c.vertex_array(s.copia,[]); s.tx=None; s.ba=c.buffer(reserve=48*20000,dynamic=True); s.bb=c.buffer(reserve=48*20000,dynamic=True); s.inst=c.buffer(reserve=32*20000,dynamic=True); s.adb=c.buffer(reserve=40*400000,dynamic=True); s.va=c.vertex_array(s.P['adi'],[(s.adb,'3f 4f 3f','p','c','n')]); s.pbo=[c.buffer(reserve=w*h*3//2) for _ in range(3)]; s.tj=0
        s.ajuste=dict(exp=1.,sat=1.,amb=.6); s.cam(); s.luces=[]; s.fog=(.030,.080,.165); s.cielo=dict(uHor=(0,0,0),uCen=(0,0,0),uNub=(0,0,0),uModo=(0,0,0,0)); s.fo=c.texture_array((1024,1024,2),3,bytes(1024*1024*6)); s.fo.build_mipmaps(); s.fo.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR); s.fogd=48.; s.fire=0.; s.power=1.; s.t=0.
    def u(s,p,**k):
        for a,v in k.items():
            if a in s.P[p]:
                q=s.P[p][a]
                if isinstance(v,(int,float)): q.value=v
                elif isinstance(v,np.ndarray): q.write(v.astype('f4').tobytes())
                else: q.value=v
    def carga(s,m):
        """mesh -> graphics card; returns a handle for `dibuja`"""
        n=len(m['p']); a=np.zeros((n,19),'f4'); a[:,:3]=m['p']; a[:,3:6]=m['n']; a[:,6:9]=m['tint']; a[:,9]=m['mat']; a[:,10]=m['ao']; o=np.argsort(-m['bw'],1); a[:,11:15]=np.take_along_axis(m['bi'],o,1); a[:,15:]=np.take_along_axis(m['bw'],o,1); vb=s.c.buffer(a.tobytes()); ib=s.c.buffer(m['f'].astype('i4').tobytes()); E=[(vb,'3f 3f 3f 2f 4f 4f','p','n','tint','mao','bi','bw'),(s.inst,'4f 4f/i','ip','iq')]
        g=s.c.vertex_array(s.P['geo'],E,ib,skip_errors=True); o=s.c.vertex_array(s.P['som'],E,ib,skip_errors=True); return dict(g=g,s=o,n=len(m['f']))
    def cam(s,e=(0,-4,1),to=(0,0,.8),lens=50,foco=4.,f=2.4,roll=0.): s.C=(np.array(e,'f8'),np.array(to,'f8'),lens,foco,f,roll)
    def luz(s,pos,to,size,power,col,sombra=False,brillo=True,radio=2.2): s.luces.append((np.array(pos,'f8'),np.array(to,'f8'),size,power,np.array(col),sombra,brillo,radio))
    def huesos(s,A_,B_=None):
        """all bones of the picture: (N,4,4) when the shutter opens and closes"""
        f=lambda M:np.ascontiguousarray(M[:,:3].astype('f4')).tobytes(); s.ba.write(f(A_)); s.bb.write(f(A_ if B_ is None else B_))
    def mide(s,n):
        # n = name of the part that starts now (only when s.reloj is a dict)
        if getattr(s,'reloj',None) is None: return
        s.c.finish(); t=time.perf_counter(); 
        if getattr(s,'_r',None): s.reloj[s._r[0]]=s.reloj.get(s._r[0],0)+t-s._r[1]
        s._r=(n,t) if n else None
    def dibuja(s,L,adi=None,N=16,suelo=True):
        """L=[(handle, instances (k,8), casts shadow)]. instances = x,y,z,scale,yaw,first bone,random,crowd. adi=(vertices (n,10)) lights and rain"""
        c=s.c; W,H=s.w,s.h; e,to,lens,foco,fs,roll=s.C; r,u,f=mira(e,to,roll); fy=lens/18.; fx=fy*H/W; ap=lens/1000/(2*fs); P0=proy(fx,fy,.05,600.); D2=[]; k=0; I=[]
        for h,i,cs,*mi in L: i=np.asarray(i,'f4').reshape(-1,8); D2.append((h,k,len(i),cs,mi[0] if mi else h,mi[1] if len(mi)>1 else 1.)); k+=len(i); I.append(i)
        s.inst.write(np.concatenate(I).tobytes()); na=0
        if adi is not None and len(adi): na=len(adi); s.adb.write(adi.astype('f4').tobytes())
        for t,q in((s.tn,0),(s.tv,1)): t.use(q)
        com=dict(uNoise=0,uVoro=1,uT=s.t,uFire=s.fire,uFog=tuple(s.fog),**s.cielo); s.u('env',**com); s.te.filter=(gl.LINEAR,gl.LINEAR); s.fe.use(); c.disable(gl.DEPTH_TEST|gl.BLEND|gl.CULL_FACE); s.V['env'].render(vertices=3); s.te.build_mipmaps(); V0=vista(r,u,f,np.zeros(3)); SV=proy(fx/1.12,fy/1.12,.05,600.)@V0; s.u('sky',**com,uI=np.linalg.inv(SV).T); s.fs.use(); s.V['sky'].render(vertices=3); s.ba.bind_to_storage_buffer(0); s.bb.bind_to_storage_buffer(1)
        NL=len(s.luces); s.fa.clear(0,0,0,0); s.u('geo',**com,uK=s.power,uFoto=15); s.fo.use(15); s.u('luz',**com,gN=2,gA=3,gE=4,gP=5,gG=6,gD=7,uEnv=8,uRef=9,uS0=10,uS1=11,uS2=12,uS3=13,uFogD=s.fogd,uAmb=s.ajuste['amb'],uNL=NL); hal=lambda i,b:(lambda q:q)(sum(((i//b**j)%b)/b**(j+1) for j in range(12)))
        lp=np.zeros((8,4)); lc=np.zeros((8,4)); ld=np.zeros((8,4)); lu=np.zeros((8,4)); sl=[]
        for j,(p,q,z,pw,co,so,br,ra) in enumerate(s.luces): d=(q-p)/np.linalg.norm(q-p); lp[j]=*p,z; lu[j,:3]=mira(p,q)[0]; ld[j]=*d,float(br); lc[j]=*(co*pw/4),(len(sl) if so else -1); sl+= [j] if so else []
        s.u('luz',uLP=lp,uLC=lc,uLD=ld,uLU=lu,uSky=14,uSVP=SV.T); T=lambda M:M.T.astype('f4').tobytes(); pr=s.P; 
        def pinta(key,solo=False,mir=0):
            for h,a,n,cs,h2,al in D2:
                if al<1 and ((s._i*7)%N+.5)/N>=al: continue        # transparency without noise: drawn only in some passes
                if mir: h=h2
                if n and h and (cs or not solo): h[key].render(instances=n) if a==0 else s._desde(h,key,a,n)
        for i in range(N):
            s._i=i; j=i+.5; px,py=hal(i+1,2),hal(i+1,3); tm=((i*7)%N+.5)/N if N>1 else 0.; q,w_=hal(i+1,5),hal(i+1,7); rr=ap*math.sqrt(q); lx,ly=rr*math.cos(w_*6.2832),rr*math.sin(w_*6.2832); 
            if N==1: lx=ly=0
            ee=e+r*lx+u*ly; tri=lambda x:(1-math.sqrt(2-2*x)) if x>.5 else math.sqrt(2*x)-1; ox,oy=tri(px)*.85*2/W,tri(py)*.85*2/H
            if N==1: ox=oy=0
            P=P0.copy(); P[0,2]=-lx*fx/foco-ox; P[1,2]=-ly*fy/foco-oy; VP=P@vista(r,u,f,ee); IV=np.linalg.inv(VP); c.enable(gl.DEPTH_TEST); c.disable(gl.BLEND); pr['som']['uS']=pr['geo']['uS']=tm
            if 'uMir' in pr['som']: pr['som']['uMir']=0.
            LM=np.zeros((4,4,4)); s.mide('sombras')
            for m,k_ in enumerate(sl[:4]):                                      # lamps: one random point of each
                p,q_,z,*_x=s.luces[k_]; ra=_x[4]; r1,u1,f1=mira(p,q_); a_,b_=(hal(i+1,11+2*m) if N>1 else .5),(hal(i+1,3 if m else 2) if N>1 else .5); a_=(a_+.37*m)%1; pp=p+(r1*(a_-.5)+u1*(b_-.5))*z*.9; dd=np.linalg.norm(q_-pp); r1,u1,f1=mira(pp,q_); g=dd/ra; M=proy(g,g,max(.05,dd-ra*2.2),dd+ra*2.6)@vista(r1,u1,f1,pp); LM[m]=M; zt,zf=s.Z[m]; zf.use(); zf.clear(depth=1.); pr['som']['uVP'].write(T(M)); pinta('s',True)
            s.u('luz',uL=np.stack([M.T for M in LM])); sd=float(i)+s.t*31%97
            for mir in((1,0) if suelo and (i%2==0) else (0,)):
                g=s.M if mir else s.G; s.mide(f'geo{mir}'); g['f'].use(); g['f'].clear(depth=1.); s.u('geo',uVP=VP.T,uMir=float(mir),uEye=tuple(ee)); pinta('g',mir=mir); out=s.fr if mir else s.fl
                for k_,t in enumerate(g['T']): t.use(2+k_)
                g['z'].use(7); s.te.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR); s.te.use(8); s.tr.use(9); s.ts.use(14)
                for m in range(4): s.Z[m][0].use(10+m)
                s.mide(f'luz{mir}'); (s.sinz_r if mir else s.sinz_l).use(); c.disable(gl.DEPTH_TEST); s.u('luz',uIVP=IV.T,uVPm=VP.T,uMir=float(mir),uEye=tuple(ee),uSeed=sd); s.V['luz'].render(vertices=3); c.enable(gl.DEPTH_TEST)
                s.mide('adi')
                if na: out.use(); out.depth_mask=False; c.enable(gl.BLEND); c.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA; s.u('adi',uVP=VP.T,uMir=float(mir),uEye=tuple(ee)); s.va.render(vertices=na); c.disable(gl.BLEND); out.depth_mask=True
                if mir: s.tr.build_mipmaps()
            s.fa.use(); c.disable(gl.DEPTH_TEST); c.enable(gl.BLEND); c.blend_func=gl.ONE,gl.ONE; s.tl.use(0); s.copia['uX']=0; s.vc.render(vertices=3); c.disable(gl.BLEND); s.tn.use(0)
        s.mide('post'); s._post(N); s.mide(None)
    @property
    def sinz_l(s):
        if not hasattr(s,'_sl'): s._sl=s.c.framebuffer([s.tl]); s._sr=s.c.framebuffer([s.tr])
        return s._sl
    @property
    def sinz_r(s): s.sinz_l; return s._sr
    def _desde(s,h,key,a,n):
        # instances that start at a: indirect draw keeps one single instance buffer
        k=(a,n,h['n']); b=s.__dict__.setdefault('_ind',{}).get(k)
        if b is None:
            if len(s._ind)>400: [x.release() for x in s._ind.values()]; s._ind.clear()
            b=s._ind[k]=s.c.buffer(np.array([h['n']*3,n,0,0,a],'u4').tobytes())
        h[key].render_indirect(b,count=1)
    def _post(s,N):
        c=s.c; c.disable(gl.DEPTH_TEST|gl.BLEND); a=s.ajuste; t,fb=s.tt; fb.use(); s.ta.use(0); s.lut.use(1); s.u('tono',uX=0,uLut=1,uN=float(N),uExp=a['exp'],uSat=a['sat']); s.V['tono'].render(vertices=3); src=t; sc=s.w/1080
        for i,((t0,f0),(t1,f1)) in enumerate(s.bl):
            f0.use(); src.use(0)
            if i==0: s.u('cal',uX=0); s.V['cal'].render(vertices=3)
            else: s.copia['uX']=0; s.vc.render(vertices=3)
            sg=(10,34,110)[i]*sc/(4,16,48)[i]; src=t0
            for a_,b_,d in((t0,f1,(1.,0.)),(t1,f0,(0.,1.))): b_.use(); a_.use(0); s.u('blur',uX=0,uD=d,uSg=sg); s.V['blur'].render(vertices=3)
        s.ff[1].use(); t.use(0); [s.bl[i][0][0].use(1+i) for i in range(3)]; tr=(0.,0.,0.,0.)
        if s.tx: s.tx[0].use(4); tr=s.tx[1]
        s.u('fin',uX=0,uB0=1,uB1=2,uB2=3,uTx=4,uTr=tr,uSeed=(s.t*7.13)%1,uFlash=getattr(s,'flash',0.),uTint=getattr(s,'flashc',(1.,.5,.05))); s.V['fin'].render(vertices=3)
    def texto(s,im,x=0,y=0):
        """RGBA picture (numpy) over the film at pixel x,y; None = nothing"""
        if s.tx: s.tx[0].release(); s.tx=None
        if im is not None: h,w=im.shape[:2]; t=s.c.texture((w,h),4,np.ascontiguousarray(im).tobytes()); s.tx=(t,(x/s.w,y/s.h,w/s.w,h/s.h))
    def imagen(s,k,im):
        """im = 1024x1024 RGB picture -> material 40+k (photo on an object, picture on the moon)"""
        l=(np.clip(im.astype('f4')/255,0,1)**2.2*255).astype('u1'); s.fo.write(np.ascontiguousarray(l[::-1]).tobytes(),viewport=(0,0,k,1024,1024,1)); s.fo.build_mipmaps()
    def foto(s): return np.frombuffer(s.ff[0].read(),'u1').reshape(s.h,s.w,4)[::-1,:,:3]
    def nv12(s):
        """the picture ready for the video encoder; arrives 2 calls later (the card never waits). Call with fin=True at the end"""
        s.ff[0].use(0); s.fy[1].use(); s.u('y',uX=0); s.V['y'].render(vertices=3); s.fu[1].use(); s.u('uvc',uX=0); s.V['uvc'].render(vertices=3); b=s.pbo[s.tj%3]; s.fy[0].read_into(b,alignment=1); s.fu[0].read_into(b,alignment=1,write_offset=s.w*s.h); s.tj+=1; return s.pbo[(s.tj-3)%3].read() if s.tj>=3 else None
    def cola(s):
        n=min(2,s.tj); out=[s.pbo[(s.tj-k)%3].read() for k in range(n,0,-1)]; s.tj=0; return out
class Video:
    def __init__(s,m,f,fps=30,audio=None,q=19): s.m=m; s.p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','nv12','-s',f'{m.w}x{m.h}','-r',str(fps),'-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-i','-']+(['-i',audio,'-map','0:v','-map','1:a','-c:a','aac','-b:a','192k','-shortest'] if audio else [])+['-c:v','h264_nvenc','-preset','p5','-tune','hq','-rc','vbr','-cq',str(q),'-b:v','0','-maxrate','30M','-bufsize','60M','-vf','setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709','-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-map_metadata','-1','-movflags','+faststart',f],stdin=sp.PIPE)
    def pon(s):
        b=s.m.nv12()
        if b: s.p.stdin.write(b)
    def fin(s): [s.p.stdin.write(b) for b in s.m.cola()]; s.p.stdin.close(); assert s.p.wait()==0
