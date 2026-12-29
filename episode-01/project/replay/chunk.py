import struct,numpy as np
ST=[l.strip() for l in open(__import__('os').path.abspath(__file__+'/../../replay/data/v263/states.txt'))]
def packets(f):
    d=open(f,'rb').read();p=0
    while p<len(d):
        l=struct.unpack_from('>I',d,p)[0];yield d[p+4:p+4+l];p+=4+l
def decode(b,extra=2,direct=16,bn=64):
    p=1
    def vi():
        nonlocal p;r=s=0
        while 1:
            c=b[p];p+=1;r|=(c&127)<<s;s+=7
            if c<128:return r
    x,z=struct.unpack_from('>ii',b,p);p+=8
    for _ in range(vi()):
        vi();n=vi();p+=8*n
    size=vi();end=p+size;secs=[]
    def cont(n,mx,mn,dr):
        nonlocal p;bits=b[p];p+=1
        if bits==0:return np.full(n,vi(),np.int32)
        if bits<=mx:
            bits=max(bits,mn);pal=np.array([vi() for _ in range(vi())],np.int32)
        else:pal=None;bits=dr
        per=64//bits;nl=-(-n//per);a=np.frombuffer(b,'>u8',nl,p).astype(np.uint64);p+=8*nl;i=np.arange(n);v=((a[i//per]>>(i%per*bits).astype(np.uint64))&np.uint64((1<<bits)-1)).astype(np.int32)
        return pal[v] if pal is not None else v
    while p<end:
        c=struct.unpack_from('>h',b,p)[0];p+=2+extra;s=cont(4096,8,4,direct);bi=cont(bn,3,1,7);secs.append((c,s,bi))
    assert p==end,(p,end);return x,z,secs,b[end:]
