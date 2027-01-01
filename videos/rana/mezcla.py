"""python mezcla.py [ase] -> mezcla.wav: voice + one song from second 0 (muffled, then open) + few whole effects"""
import sys; from tiempo import *; from scipy.signal import butter,sosfilt
rg=np.random.default_rng(3); LIB='../../../sonido/SFX_LIBRARY/'; ase='ase' in sys.argv; SONG,CH=(load('../../../sonido/musica/grieg_ase.mp3',2),112.7) if ase else (load('../../../externos/ajolote/ejercito/audio/california.mp3',2),37.868)
SONG/=np.sqrt(np.mean(SONG[int(CH*R):int((CH+6)*R)]**2))/.16
n=int(FIN*R); tt=np.arange(n)/R; v=np.zeros(n+R*2)
for k in W: i=int(W[k][0]*R); v[i:i+len(VO[k])]+=VO[k]
v=v[:n]; i0=int((CH-T)*R); so=SONG[i0:i0+n]; kT=int(T*R); mu=so.copy(); mu[:kT]=sosfilt(butter(3,650,'low',fs=R,output='sos'),so,axis=0)[:kT]; z=W['z']
g=np.interp(tt,[0,.4,W['f'][0],W['f'][1]+.1,W['g'][0]-.1,W['g'][0]+.2,W['i'][0],W['i'][1],T-.14,T-.03,T,z[0]-.35,z[0]-.05,z[1]-.05,z[1]+.15,FIN-.15,FIN],[.22,.34,.34,.12,.12,.34,.34,.44,.30,0,1.2,1.2,.24,.24,.80,.80,0]); mu*=g[:,None]
fx=np.zeros((n+R*12,2)); en=lambda k,f:W[k][0]+(W[k][1]-W[k][0])*f
def put(x,at,a): x=x if x.ndim==2 else np.stack([x,x],1); i=int(max(0,at)*R); fx[i:i+len(x)]+=x*a
def lib(f): x=load(LIB+f,2); return x/np.abs(x).max()
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=R,output='sos'),x); nz=lambda d:rg.normal(0,1,int(d*R))
def sw(f0,f1,d,p=1.): q=np.arange(int(d*R))/R; return np.sin(2*np.pi*np.cumsum(f0*(f1/f0)**((q/d)**p))/R),q
def hielo(at,d,a):   # frost: dense tiny cracks, closer and closer
    for u in np.sort(rg.random(int(75*d)))**.7: x=bp(nz(.04),rg.uniform(1800,4200),11000); put(x*np.exp(-np.arange(len(x))/R*rg.uniform(90,200)),at+u*d,a*rg.uniform(.3,1))
def latido(at,a=.42):
    for dt,k in((0,1),(.155,.7)): x,q=sw(88,42,.24); put(x*np.exp(-q*15),at+dt,a*k)
vi=bp(nz(FIN+1),180,900)[:len(fx)]; vi=vi*(1+.5*np.sin(np.arange(len(vi))/R*.9)); pr=np.interp(np.arange(len(vi))/R,[W['e'][0],W['e'][1],W['g'][0]-.4,W['g'][0]-.3],[1,0,0,1]); put(vi*pr,0,.012)
hielo(.05,1.9,.17); at=W['h'][1]+.30                                   # the hit: it bursts
x,q=sw(160,34,.75,.6); put(x*np.exp(-q*5.5),at,.95); x=bp(nz(.35),700,10000); put(x*np.exp(-np.arange(len(x))/R*15),at,.55); put(lib('01_impacts/explosion.mp3')[:int(1.2*R)]*np.linspace(1,0,int(1.2*R))[:,None],at,.28)
for u in rg.random(150)**1.8: x=bp(nz(.05),rg.uniform(2500,6000),12000); put(x*np.exp(-np.arange(len(x))/R*rg.uniform(70,160)),at+.02+u*1.35,rg.uniform(.05,.30)*(1-u*.6))
for _ in range(26): x,q=sw(rg.uniform(2400,5200),rg.uniform(2000,4000),.09); put(x*np.exp(-q*60),at+rg.uniform(.15,1.5),rg.uniform(.03,.09))
mu[int((at-.12)*R):int((at+.05)*R)]*=.35
at=W['a'][0]-.04
for i in range(2): x=bp(nz(.16),500,3500); put(x*np.exp(-np.arange(len(x))/R*28),at+i*.62+.50,.16); x,q=sw(260,520,.12); put(x*np.sin(np.pi*q/.12)**2,at+i*.62+.13,.09)
hielo(en('a',.50),1.2,.17); c0=W['c'][0]-.04; latido(c0+.08); latido(c0+.88,.30); hielo(c0+.75,.6,.15)
for i in range(16): x,q=sw(1900 if i%2 else 1500,1400,.02); put(x*np.exp(-q*220),W['d'][0]-.1+i*.13,.09)
x=bp(nz(1.6),1200,7000); q=np.linspace(0,1,len(x)); put(x*np.sin(np.pi*q)**2,W['e'][0]+.2,.05); f0=W['f'][0]-.04; hielo(f0+.1,.9,.10); latido(W['g'][0]-.36,.26)      # a hint, never the answer
gg=W['g'][1]-W['g'][0]+.46; x=bp(nz(.30),900,5000); put(x*np.sin(np.pi*np.linspace(0,1,len(x)))**2,W['g'][0]+gg*.26,.09); x,q=sw(330,980,.10); put(x*np.exp(-q*26),W['g'][0]+gg*.48,.22)      # hand in the pocket, pop
x=bp(nz(.22),600,4000); put(x*np.sin(np.pi*np.linspace(0,1,len(x)))**2,en('i',.38),.10)      # the photo turns
x,q=sw(1100,170,.09); put(x*np.exp(-q*38),T-.02,.55); x=bp(nz(.09),900,7000); put(x*np.exp(-np.arange(len(x))/R*60),T-.02,.30); x,q=sw(700,520,.16); put(x*np.exp(-q*30),T+.52,.18)      # the visor pops off like a cork and lands
k0=en('i',.80); x,q=sw(130,42,.34); put(x*np.exp(-q*13),k0+.40,.60); x=bp(nz(.20),400,2600); put(x*np.exp(-np.arange(len(x))/R*22),k0+.46,.20)      # knees, hands
x,q=sw(147,27,1.38,.5); put(x*np.exp(-q*2.6),T,.55); x=bp(nz(3.),1500,9000); put(x*np.exp(-np.arange(len(x))/R*1.7),T,.09); hielo(z[0]+.2,1.7,.15)
for q in(T+2.75,): x,_=sw(420,1500,.16); put(x*np.sin(np.pi*np.linspace(0,1,len(x)))**2,q-.14,.12); x,_=sw(120,46,.35); put(x*np.exp(-_*12),q,.34)      # the memory on the moon changes
mix=np.stack([v,v],1)+mu*.62+fx[:n]; mix[-int(.08*R):]*=np.linspace(1,0,int(.08*R))[:,None]; out='mezcla_ase.wav' if ase else 'mezcla.wav'
subprocess.run(['ffmpeg','-v','error','-y','-f','f64le','-ar',str(R),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar',str(R),out],input=mix.tobytes(),check=True); print(out,FIN)
