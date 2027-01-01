# An own score for the showcase, as a spare for when Haggstrom may not be used: same tempo, same first beat, same sections, its own chords and its own tune. Every sound is made here.
#   score.py OUT.wav          112 BPM, 86 bars of 4, first beat at 0.0744 s, G major
import sys,wave,numpy as np
R=48000;T=60/112;PH=.0744;BARS=86;N=int((PH+(BARS+2)*4*T)*R);rng=np.random.default_rng(11);DRY=np.zeros((N,2),'f4');WET=np.zeros((N,2),'f4')
hz=lambda m:440*2**((m-69)/12);at=lambda bar,beat=0:PH+(bar*4+beat)*T
def put(x,t,g,pan=0,wet=.3):
    i=int(t*R);x=x[:max(0,N-i)];s=np.stack([x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)],1)*g*1.41;DRY[i:i+len(x)]+=s;WET[i:i+len(x)]+=s*wet
_p={}
def piano(m,v):
    """felt piano: a few strings, upper partials shorter and quieter the softer it is played"""
    k=(m,round(v,1))
    if k not in _p:
        f=hz(m);L=min(6.,2.2+2.6*2**((60-m)/18));t=np.arange(int(L*R))/R;y=np.zeros(len(t));B=.00035
        for n in range(1,12):
            fn=f*n*np.sqrt(1+B*n*n)
            if fn>9000:break
            a=np.exp(-.62*(n-1)*(1.45-v))/n**.35*(1 if n>1 else 1.1);d=L/(1.1+.42*n)
            for c in(-.35,.3):y+=a*np.sin(2*np.pi*(fn+c*.5*n**.3)*t+n)*(.72*np.exp(-t/d*2.)+.28*np.exp(-t/d*.7))
        h=rng.normal(size=len(t))*np.exp(-t*160);h=np.convolve(h,np.ones(40)/40,'same');y=y/np.abs(y).max()+h*.25*v;y*=np.minimum(1,t/.004)*np.minimum(1,(L-t)/.25);_p[k]=y.astype('f4')
    return _p[k]
def pluck(m,bright=.5):
    """wooden bar with a little metal: the running eighths"""
    f=hz(m);t=np.arange(int(1.3*R))/R;return ((np.sin(2*np.pi*f*t)*np.exp(-t*4.2)+.32*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*13)*bright*2+.10*np.sin(2*np.pi*f*9.2*t)*np.exp(-t*32)*bright)*np.minimum(1,t/.002)).astype('f4')
def pad(ms,L,a=1.2,r=1.6,bright=900):
    """slow chord: detuned saws made of partials, dark at first, open in the middle"""
    n=int((L+r)*R);t=np.arange(n)/R;o=np.zeros((n,2));e=np.minimum(1,t/a)*np.clip((L+r-t)/r,0,1);e=e*e*(3-2*e)
    for m in ms:
        for c,p in((-.07,-.6),(.0,.0),(.08,.6)):
            f=hz(m+c);y=np.zeros(n);k=1
            while k*f<5000 and k<14:y+=np.sin(2*np.pi*k*f*t+rng.uniform(0,6.28))/k/(1+(k*f/bright)**2);k+=1
            o[:,0]+=y*(1-p)/2;o[:,1]+=y*(1+p)/2
    return (o*e[:,None]/len(ms)).astype('f4')
def padput(ms,bar,bars,g,**k):x=pad(ms,bars*4*T,**k);i=int(at(bar)*R);x=x[:N-i];DRY[i:i+len(x)]+=x*g*.7;WET[i:i+len(x)]+=x*g*.5
def bass(m,L):t=np.arange(int((L+.3)*R))/R;f=hz(m);return ((np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t)+.08*np.sin(6*np.pi*f*t))*np.minimum(1,t/.03)*np.clip((L+.3-t)/.3,0,1)*np.exp(-t*.35)).astype('f4')
G=55
# chords: bass, pad voices, notes of the running figure
CH=dict(G=(43,(55,59,62,66),(67,71,74,78)),Bm=(47,(54,59,62,69),(66,69,74,76)),C=(48,(55,59,64,67),(67,71,76,79)),D=(50,(54,57,62,64),(66,69,74,76)),Em=(40,(55,59,62,66),(67,71,74,79)),Am=(45,(55,60,64,67),(64,67,72,76)),F=(41,(53,57,60,64),(65,69,72,76)),Cm=(48,(55,60,63,67),(67,72,75,79)))
A='C D Em Em C D G Bm'.split();B='Am Bm C D Am Bm F D'.split();Q='Em C G D Am C Em Bm'.split()
def chord(b):
    if b<8:return ['G','G','C','C','Em','Em','C','D'][b]
    if b<28:return (A+A+A)[b-8] if b<24 else B[b-24]
    if b<32:return B[b-24]
    if b<42:return (A+['C','D'])[b-32]
    if b<54:return Q[(b-42)%8] if b<51 else 'Em'
    if b<64:return ['C','C','G','G','Am','Am','C','Cm','G','D'][b-54]
    if b<74:return (A+['C','D'])[b-64]
    return ['G','C','G','C','Em','C','G','G','C','G','G','G'][min(b-74,11)]
LEV=lambda b:float(np.interp(b,[0,4,8,27,28,31,32,41,42,50,51,53,54,60,61,64,73,76,82,85],[.25,.45,.85,.9,.55,.6,1,1,.34,.3,.0,.0,.3,.55,.8,1.05,1,.55,.3,.12]))
for b in range(BARS):
    if b in(51,52,53):continue
    n=chord(b);l=LEV(b);bs,pv,ar=CH[n];same=b>0 and chord(b-1)==n
    padput(pv,b,1,.16+.30*l,a=.7 if not same else .9,r=1.2,bright=500+1300*l*l)
    if l>.45 and b>=6:
        put(bass(bs-0,2.0*T*1.7),at(b),.42*l,0,.05);put(bass(bs+(7 if bs<46 else 0),1.2*T),at(b,2.5),.26*l,0,.05)
    # running eighths: 3+3+2, a turn every other bar
    if b<42 or b>=56:
        pat=[0,1,2,3,1,2,3,2] if b%2==0 else [0,2,3,1,2,3,2,1]
        for k,i in enumerate(pat):
            a=.5+.5*(k in(0,3,6));g=.16*l*a*(1 if b>=4 or k%2==0 else .0)
            if g>.004:put(pluck(ar[i]+(0 if b<32 or b>=42 else 12*(k==6)),.25+.5*l),at(b,k/2)+rng.normal()*.004,g,.55*np.sin(k*.8+b),.45)
    if 8<=b<42 and b not in(28,29) or 61<=b<76:                        # left hand
        for bt,m in((0,bs+12),(1.5,pv[1]),(3,pv[2])):put(piano(m,.35+.2*l),at(b,bt),.20*l,-.15,.35)
# the tune (beats from the start of its phrase, note, length is the piano's own)
TA=[(0,74),(1.5,71),(2,69),(3,71),(4,74),(5.5,76),(6,74),(7,69),(8,71),(9.5,67),(10,66),(11,67),(12,71),(14,74),(16,79),(17.5,76),(18,74),(19,76),(20,78),(21.5,76),(22,74),(23,69),(24,71),(26,74),(28,74),(30,71)]
TB=[(0,72),(1,76),(2.5,74),(4,74),(5,78),(6.5,76),(8,76),(9,79),(10.5,78),(12,76),(13,74),(14,69),(16,72),(17,76),(18.5,79),(20,78),(21,81),(22.5,78),(24,77),(25.5,76),(26.5,72),(28,74),(30,69)]
TQ=[(0,71),(2,79),(4,76),(7,74),(8,71),(10,74),(12,69),(16,72),(18,76),(20,79),(23,76),(24,74),(26,71),(28,66),(30,69)]
def tune(ph,b0,v,g,up=0,harm=False,last=99):
    for bt,m in ph:
        if bt>=last:break
        t=at(b0,bt)+rng.normal()*.006;put(piano(m+up,v),t,g,.12,.5)
        if harm and bt%4==0:put(piano(m+up-12,v*.9),t+.012,g*.55,-.1,.5)
tune(TA[:9],8,.45,.34,last=14);tune(TA,16,.5,.40);tune(TB,24,.45,.34)
tune(TA,32,.65,.44,12,True);tune([(0,86),(2,83),(4,81),(6,78)],40,.6,.36,0,True)
tune(TQ,42,.3,.36);put(piano(64,.3),at(50),.30,0,.7);put(piano(71,.25),at(50,2),.22,.1,.8);put(piano(76,.2),at(51),.14,.2,.9)
tune([(0,79),(3,78),(4,74),(8,71),(11,74),(12,78),(16,76),(19,74),(20,72),(24,76),(27,79),(28,80),(30,79)],54,.35,.32);tune([(0,83),(2,81),(4,78),(6,81)],62,.55,.38)
tune(TA,64,.7,.46,12,True);tune([(0,79),(2,76),(4,78),(6,81)],72,.6,.42,0,True)
tune([(0,83),(4,79),(8,78),(12,74),(16,71),(20,67),(24,71),(28,74),(32,67),(36,62),(40,55)],74,.35,.34)
for b,l in((60,1.0),(31,.7),(7,.5),(41,.0)):                          # a breath of air into the next section
    n=int(4*T*R);x=rng.normal(size=(n,2));X=np.fft.rfft(x,axis=0);q=np.fft.rfftfreq(n,1/R);x=np.fft.irfft(X*np.exp(-((np.log2(np.maximum(q,1)/2600))/.9)**2)[:,None],n,axis=0);x*=(np.linspace(0,1,n)**3)[:,None]*l*.35/np.abs(x).max();i=int(at(b)*R);WET[i:i+n]+=x;DRY[i:i+n]+=x*.3
for b in list(range(12,28))+list(range(32,42))+list(range(64,74)):    # soft pulse, more felt than heard
    for bt in(0,2.5):t=np.arange(int(.25*R))/R;put((np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*30))/3))*np.exp(-t*16)).astype('f4'),at(b,bt),.30*LEV(b),0,.0)
    for bt in(1,3):n=int(.09*R);x=rng.normal(size=n)*np.exp(-np.arange(n)/R*55);x=np.diff(x,prepend=0);put(x.astype('f4'),at(b,bt),.018*LEV(b),.25,.5)
# the room: dark tail of 2.8 s
n=int(3.2*R);t=np.arange(n)/R;ir=rng.normal(size=(n,2))*np.exp(-t*2.3)[:,None];X=np.fft.rfft(ir,axis=0);q=np.fft.rfftfreq(n,1/R);ir=np.fft.irfft(X/(1+(q/2600)**2)[:,None]*(q>120)[:,None],n,axis=0);ir/=np.sqrt((ir**2).sum(0));M=N+n
Y=DRY+np.fft.irfft(np.fft.rfft(WET,M,axis=0)*np.fft.rfft(ir,M,axis=0),M,axis=0)[:N]*.55
Y=np.tanh(Y/np.abs(Y).max()*1.15);Y*=.55;w=wave.open(sys.argv[1],'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((Y*32767).astype('<i2').tobytes())
print(' '.join(f"{b}:{20*np.log10(np.sqrt((Y[int(at(b)*R):int(at(b+1)*R)]**2).mean())+1e-9):.0f}" for b in range(0,BARS)))
