"""voice + one song from second 0 (muffled, open at the hit) + a few effects"""
from tiempo import *; from scipy.signal import butter,sosfilt
rg=np.random.default_rng(3); SONG,CH=load('../../../externos/ajolote/ejercito/audio/california.mp3',2),37.868
SONG/=np.sqrt(np.mean(SONG[int(CH*R):int((CH+6)*R)]**2))/.16
n=int(FIN*R); tt=np.arange(n)/R; v=np.zeros(n+R*2)
for k in W: i=int(W[k][0]*R); v[i:i+len(VO[k])]+=VO[k]
v=v[:n]; mu=np.zeros((n,2)); kT=int(T*R); mu[kT:]=SONG[int(CH*R):][:n-kT]      # no music at all before the hit: it has to surprise
z=W['z']; g=np.interp(tt,[0,T,z[0]-.3,z[0],z[1],z[1]+.25,FIN-.25,FIN],[0,1.25,1.25,.34,.34,1.0,1.0,0]); g[:kT]=0; mu*=g[:,None]
fx=np.zeros(n+R*4)
def put(x,at,a): i=int(max(0,at)*R); fx[i:i+len(x)]+=x*a
nz=lambda d:rg.normal(0,1,int(d*R)); bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=R,output='sos'),x)
def sw(f0,f1,d): q=np.arange(int(d*R))/R; return np.sin(2*np.pi*np.cumsum(f0*(f1/f0)**(q/d))/R),q
def pop(at,a=.22,f=330): x,q=sw(f,f*3,.10); put(x*np.exp(-q*26),at,a)
def aire(at,d,a): x=bp(nz(d),600,4000); put(x*np.sin(np.pi*np.linspace(0,1,len(x)))**2,at,a)
for i in range(7): pop(.05+i*.19,.14,260+(i%3)*70)
az=W['h'][0]+(W['h'][1]-W['h'][0])*.76
for i,f in enumerate((660,880,1100,1320)): x,q=sw(f,f,.5); put(x*np.exp(-q*9),az+i*.06,.09)
aire(az-.15,.35,.10)
aire(W['a'][0],.5,.05); pop(W['b'][0]+.05,.16,700); pop(W['b'][0]+.22,.12,900)
for i in range(4): pop(W['c'][0]+.35+i*.45,.12,420)
x,q=sw(147,27,1.38); put(x*np.exp(-q*2.6),T,.55); x=bp(nz(2.5),1500,9000); put(x*np.exp(-np.arange(len(x))/R*1.7),T,.09)
x,q=sw(130,42,.34); put(x*np.exp(-q*13),T+.22,.55); aire(T+3.1,.4,.12); x,q=sw(120,46,.35); put(x*np.exp(-q*12),T+3.25,.34)
aire(T+6.3,.4,.12)
mix=v+0; mix=np.stack([mix,mix],1)+mu*.62+fx[:n,None]; mix[-int(.08*R):]*=np.linspace(1,0,int(.08*R))[:,None]
subprocess.run(['ffmpeg','-v','error','-y','-f','f64le','-ar',str(R),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.72:level=false','-ar',str(R),'mezcla.wav'],input=mix.tobytes(),check=True); print('mezcla.wav',FIN)
