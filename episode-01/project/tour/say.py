"""spoken lines for a finished cut: trim, shorten to the room there is, equal loudness, music and effects step back under them"""
import numpy as np,subprocess,os
R=48000;V=os.path.join(os.path.dirname(os.path.abspath(__file__)),'voice/')
def dec(p,*f):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,*f,'-f','f32le','-ar',str(R),'-ac','1','-'],capture_output=True,check=True).stdout,'<f4').copy()
def env(x,w=.02):n=int(w*R);p=np.convolve(x**2,np.ones(n)/n,'same');return np.sqrt(np.maximum(p,0))
def load(p):
    x=dec(p,'-af','highpass=f=70');e=env(x);w=np.where(e>max(.004,.03*e.max()))[0];a,b=max(0,w[0]-int(.02*R)),min(len(x),w[-1]+int(.06*R));x=x[a:b];k=int(.008*R);x[:k]*=np.linspace(0,1,k);k=int(.04*R);x[-k:]*=np.linspace(1,0,k);return x
def level(x,db=-17.5):
    """same loudness for every line: the mean over the parts in which something is said, peaks rounded off"""
    e=env(x,.05);a=e>.15*e.max();r=np.sqrt((x[a]**2).mean());x=x*(10**(db/20)/r);p=env(x,.01);g=np.minimum(1,(.42/np.maximum(p,1e-6))**.5);k=int(.01*R);g=np.convolve(g,np.ones(k)/k,'same');y=x*g;return np.where(np.abs(y)>.6,np.sign(y)*(.6+.3*np.tanh((np.abs(y)-.6)/.3)),y).astype('f4')
def gaps(x,least=.10):
    """silences inside the line: (from, to) in samples"""
    e=env(x,.015);q=e<max(.005,.06*np.percentile(e,95));d=np.diff(np.r_[0,q.astype(int),0]);return [(a,b) for a,b in zip(np.where(d==1)[0],np.where(d==-1)[0]) if b-a>least*R and a>.05*R and b<len(x)-.05*R]
def tight(x,keep=.12):
    """long breaths between the words shortened to `keep` seconds"""
    o=[];i=0;k=int(.006*R);f=np.linspace(0,1,k)
    for a,b in gaps(x,keep+.03):
        h=int(keep*R/2);p=x[i:a+h].copy();p[-k:]*=f[::-1]
        if i:p[:k]*=f
        o.append(p);i=b-h
    p=x[i:].copy()
    if i:p[:k]*=f
    return np.concatenate(o+[p])
def faster(x,s):
    if s<1.01:return x
    p=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(R),'-ac','1','-i','-','-af',f'rubberband=tempo={s:.4f}:formant=preserved','-f','f32le','-'],input=x.astype('<f4').tobytes(),capture_output=True,check=True).stdout;return np.frombuffer(p,'<f4').copy()
def fit(x,room,most=1.3):
    """(sound, factor, seconds too long): first the pauses, then the pace"""
    for k in(.3,.16,.08):
        if len(x)/R>room:x=tight(x,k)
    s=min(most,max(1.,len(x)/R/max(room,.2)));y=faster(x,s);return y,s,max(0.,len(y)/R-room)
def bus(L,n):
    """L = (second, sound, pan -1..1) -> stereo"""
    o=np.zeros((n,2),'f4')
    for t,x,p in L:
        i=int(t*R);m=min(len(x),n-i)
        if m>0:a=(p+1)*np.pi/4;o[i:i+m]+=x[:m,None]*np.array([np.cos(a),np.sin(a)],'f4')*1.2
    return o
def duck(v,db=-9,pre=.08,rel=.35):
    """gain for everything else: down before the word starts, slowly up after it"""
    q=480;n=len(v)//q+1;e=np.array([np.abs(v[i*q:i*q+q]).max() if len(v[i*q:i*q+q]) else 0 for i in range(n)])>.02;t=np.where(e)[0];d=np.zeros(n)
    for i in t:d[max(0,i-int(pre*100)):i+12]=1
    g=np.zeros(n);c=0.
    for i in range(n):c=min(1,c+1/(pre*100)) if d[i] else max(0,c-1/(rel*100));g[i]=c
    g=g*g*(3-2*g);return (10**(db*np.interp(np.arange(len(v)),np.arange(n)*q,g)/20)).astype('f4')
