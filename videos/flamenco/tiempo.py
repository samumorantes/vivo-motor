import os,json,subprocess,numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); R=48000
def load(p,ch=1): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac',str(ch),'-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,ch).astype('f8')
def trim(x):
    e=np.sqrt(np.convolve(x**2,np.ones(480)/480,'same')); i=np.nonzero(e>e.max()*.02)[0]; return x[max(0,i[0]-600):i[-1]+1500]
VO={}
for k in 'habcdez': x=trim(load(f'voz/{k}.mp3')[:,0]); VO[k]=x/np.sqrt(np.mean(x[np.abs(x)>.02]**2))*.15
W={}; t=.06
for k,g in zip('habcde',(.65,.10,.15,.45,.25,0)): W[k]=(round(t,3),round(t+len(VO[k])/R,3)); t=W[k][1]+g
T=round((W['e'][1]+.05)*30)/30; CTA=T+6.5; W['z']=(round(CTA+.1,3),round(CTA+.1+len(VO['z'])/R,3)); FIN=round((W['z'][1]+1.0)*30)/30
json.dump(dict(W=W,T=T,CTA=CTA,FIN=FIN),open('tiempo.json','w'))
if __name__=='__main__': print(W,'climax',T,'fin',FIN)
