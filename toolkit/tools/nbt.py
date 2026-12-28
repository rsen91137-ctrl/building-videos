import struct,gzip,zlib,io
import numpy as np
def load(b):
    if b[:2]==b'\x1f\x8b': b=gzip.decompress(b)
    p=[0]
    def u(f,n):
        v=struct.unpack_from('>'+f,b,p[0])[0];p[0]+=n;return v
    def s():
        n=u('H',2);v=b[p[0]:p[0]+n].decode('utf8','replace');p[0]+=n;return v
    def rd(t):
        if t==1:return u('b',1)
        if t==2:return u('h',2)
        if t==3:return u('i',4)
        if t==4:return u('q',8)
        if t==5:return u('f',4)
        if t==6:return u('d',8)
        if t in(7,11,12):
            n=u('i',4);d={7:('>i1',1),11:('>i4',4),12:('>i8',8)}[t]
            v=np.frombuffer(b,d[0],n,p[0]);p[0]+=n*d[1];return v
        if t==8:return s()
        if t==9:
            tt=u('b',1);n=u('i',4);return [rd(tt) for _ in range(n)]
        if t==10:
            o={}
            while True:
                tt=u('b',1)
                if tt==0:return o
                k=s();o[k]=rd(tt)
        raise ValueError(t)
    t=u('b',1);s();return rd(t)
def region(path):
    d=open(path,'rb').read()
    for i in range(1024):
        off=int.from_bytes(d[i*4:i*4+3],'big')
        if not off:continue
        o=off*4096;n=int.from_bytes(d[o:o+4],'big');c=d[o+4]
        raw=d[o+5:o+4+n]
        if c==2:raw=zlib.decompress(raw)
        elif c==1:raw=gzip.decompress(raw)
        elif c!=3:raise ValueError('comp %d'%c)
        yield load(raw)
