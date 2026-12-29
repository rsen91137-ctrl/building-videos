import sys,struct,collections
d=open(sys.argv[1],'rb').read();p=0
def u32():
    global p;v=struct.unpack_from('>I',d,p)[0];p+=4;return v
def vi():
    global p;r=s=0
    while 1:
        b=d[p];p+=1;r|=(b&127)<<s;s+=7
        if b<128:return r
def st():
    global p;n=vi();v=d[p:p+n].decode('utf8','replace');p+=n;return v
print('magic',hex(u32()));n=vi();A=[st() for _ in range(n)];print(A)
snap=u32();print('snapshot bytes',snap);end=p+snap
C=collections.Counter();S=collections.Counter()
tick=0;ev=[]
while p<len(d):
    i=vi();ln=u32();a=A[i] if i<len(A) else '?%d'%i
    ins=p<end
    (S if ins else C)[a.split('/')[-1]]+=1
    ev.append((ins,tick,a.split('/')[-1],p,ln))
    if not ins and 'next_tick' in a: tick+=1
    p+=ln
print('snapshot',dict(S));print('stream',dict(C),'ticks',tick,'end ok',p==len(d))
import pickle;pickle.dump(ev,open(sys.argv[2],'wb'))
