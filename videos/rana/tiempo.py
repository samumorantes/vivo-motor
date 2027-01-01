"""voice files -> tiempo.json (when each line starts and ends). The film follows the audio."""
import os,json,subprocess,numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); R=48000
def load(p,ch=1): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac',str(ch),'-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,ch).astype('f8')
def trim(x):
    e=np.sqrt(np.convolve(x**2,np.ones(480)/480,'same')); i=np.nonzero(e>e.max()*.02)[0]; return x[max(0,i[0]-600):i[-1]+1500]
VO={}
for k in 'habcdefgiz':
    p=next(p for p in(f'voz/{k}.wav',f'voz/{k}.mp3') if os.path.exists(p)); x=trim(load(p)[:,0]); VO[k]=x/np.sqrt(np.mean(x[np.abs(x)>.02]**2))*.15
GAP=dict(h=1.7,a=.10,b=.10,c=.34,d=.12,e=.06,f=.62,g=.50,i=0.); CANTA=6.5; PRE=.55; W={}; t=.06
for k in 'habcdefgi': W[k]=(round(t,3),round(t+len(VO[k])/R,3)); t=W[k][1]+GAP[k]
T=round((t+PRE)*30)/30; t=T+CANTA; W['z']=(round(t,3),round(t+len(VO['z'])/R,3)); FIN=round((W['z'][1]+.45)*30)/30
json.dump(dict(W=W,T=T,FIN=FIN),open('tiempo.json','w'))
if __name__=='__main__': print(W,'clímax',T,'fin',FIN,'clímax al',round(T/FIN*100),'%')
