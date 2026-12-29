"""Sound loops of the west canyon, made from noise and tones (no recordings): waterfall, hot spring, frogs, cub. python3 tools/props/wild_sounds.py"""
import numpy as np,os,subprocess
from scipy.signal import butter,sosfilt
H=os.path.dirname(os.path.abspath(__file__)); O=f'{H}/../../game/assets/snd'; SR=32000; r=np.random.default_rng(5)
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def slow(n,hz,lo,hi): k=max(4,int(n/SR*hz)); v=r.random(k); v=np.append(v,v[0]); t=np.linspace(0,k,n,endpoint=False); i=t.astype(int); f=t-i; f=f*f*(3-2*f); return lo+(hi-lo)*(v[i]*(1-f)+v[i+1]*f)
def loop(x,fade=1.5): f=int(fade*SR); t=np.linspace(0,1,f); y=x[:-f].copy(); y[:f]=x[:f]*np.sqrt(t)+x[-f:]*np.sqrt(1-t); return y
def save(n,x,db=-3): x=x/np.abs(x).max()*10**(db/20); p=subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-c:a','libvorbis','-q:a','4',f'{O}/{n}.ogg'],input=x.astype(np.float32).tobytes(),check=True); print(n,round(len(x)/SR,1),'s',os.path.getsize(f'{O}/{n}.ogg')>>10,'KB')
def fall():
    n=SR*13; w=r.normal(size=n); x=bp(w,45,170)*1.5*slow(n,2.2,.7,1.2)+bp(r.normal(size=n),250,900)*1.0*slow(n,3,.75,1.15)+bp(r.normal(size=n),1200,4200)*.62*slow(n,5,.6,1.1)+bp(r.normal(size=n),5000,11000)*.22*slow(n,7,.5,1.)
    for _ in range(420):                                                  # single gulps in the pool
        a=r.integers(0,n-9000); l=r.integers(1500,6000); t=np.arange(l)/SR; f=r.uniform(170,620); x[a:a+l]+=np.sin(2*np.pi*(f*t+f*1.6*t*t))*np.exp(-t*r.uniform(18,45))*r.uniform(.05,.28)
    save('wild_fall',loop(x))
def spring():
    n=SR*12; x=bp(r.normal(size=n),300,1500)*.10*slow(n,2,.5,1)+bp(r.normal(size=n),40,120)*.35*slow(n,1.2,.4,1)+bp(r.normal(size=n),2500,6000)*.05
    for _ in range(330):
        a=r.integers(0,n-9000); l=r.integers(900,4200); t=np.arange(l)/SR; f=r.uniform(240,1000); x[a:a+l]+=np.sin(2*np.pi*(f*t+f*2.8*t*t))*np.exp(-t*r.uniform(25,70))*np.minimum(t*400,1)*r.uniform(.05,.5)
    save('wild_spring',loop(x))
def frogs():
    n=SR*24; x=np.zeros(n)
    for f0,rate,amp,every,puls in((520,24,.6,5.2,14),(610,27,.45,6.7,12),(240,15,.8,8.3,7),(455,22,.35,4.1,16)):
        t0=r.uniform(0,3)
        while t0<22:
            l=int(SR*puls/rate); a=int(t0*SR); 
            if a+l>=n: break
            t=np.arange(l)/SR; ph=(t*rate)%1; e=np.exp(-ph*5.5)*np.minimum(ph*18,1)*np.sin(np.pi*np.arange(l)/l)**.4; g=f0*(1+.10*np.sin(np.pi*np.arange(l)/l)); c=2*np.pi*np.cumsum(g)/SR; x[a:a+l]+=amp*r.uniform(.5,1)*e*(np.sin(c)+.55*np.sin(2.02*c+.4)+.30*np.sin(3.1*c)+.12*np.sin(5.2*c)); t0+=every*r.uniform(.5,1.6)
    for d,g in((.047,.25),(.091,.16),(.16,.1)): k=int(d*SR); x[k:]+=x[:-k]*g
    save('wild_frogs',loop(bp(x,150,5000)+r.normal(size=n)*1e-4,.5),-4)
def cubs():
    for i in range(3):
        l=int(SR*r.uniform(.35,.8)); t=np.arange(l)/SR; u=t/t[-1]; f=r.uniform(620,860)*(1+.28*np.sin(np.pi*u**.7)-.25*u); c=2*np.pi*np.cumsum(f*(1+.012*np.sin(2*np.pi*31*t)))/SR; e=np.sin(np.pi*u)**.6*(1-.3*np.sin(2*np.pi*9*t)**2); x=e*(np.sin(c)+.5*np.sin(2*c)+.35*np.sin(3*c)+.12*np.sin(4*c))+e*bp(r.normal(size=l),900,4000)*.12; save(f'wild_cub{i+1}',np.concatenate([bp(x,400,5000),np.zeros(4000)]),-6)
fall(); spring(); frogs(); cubs()
