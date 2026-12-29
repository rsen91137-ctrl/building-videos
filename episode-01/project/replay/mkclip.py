# replay scenery (26.4 numbers) -> loadable 26.3 world: mkclip.py cave VC
import sys,struct,zlib,gzip,shutil,os,collections,numpy as np
S=__import__('os').path.abspath(__file__+'/../..')+'/';sys.path[:0]=[S+'replay',S+'../../toolkit/tools']
import reg;from chunk import packets,decode
n,W=sys.argv[1],sys.argv[2];sv=S+'mc/game/saves/'
S4=[l.strip() for l in open(S+'replay/data/v264/states.txt')];S3=set(l.strip() for l in open(S+'replay/data/v263/states.txt'));B3={s.split('[')[0] for s in S3}
AIR={i for i,s in enumerate(S4) if s in('minecraft:air','minecraft:cave_air','minecraft:void_air')}
def skip(d,p,t):
    F={1:1,2:2,3:4,4:8,5:4,6:8}
    if t in F:return p+F[t]
    if t==8:return p+2+struct.unpack_from('>H',d,p)[0]
    if t in(7,11,12):return p+4+struct.unpack_from('>i',d,p)[0]*{7:1,11:4,12:8}[t]
    if t==9:
        tt,c=struct.unpack_from('>bi',d,p);p+=5
        for _ in range(c):p=skip(d,p,tt)
        return p
    while 1:
        tt=d[p];p+=1
        if not tt:return p
        p=skip(d,p+2+struct.unpack_from('>H',d,p)[0],tt)
d,o=reg.biomes(n);q,e,c=o['minecraft:worldgen/biome'];BIO=[]
for _ in range(c):
    k,q=reg.vi(d,q);BIO.append(d[q:q+k].decode());q+=k;f=d[q];q+=1
    if f:t=d[q];q=skip(d,q+1,t)
assert q==e;print('biomes',len(BIO))
ws=lambda s:struct.pack('>H',len(s.encode()))+s.encode()
def T(v):
    if isinstance(v,bool):return 1,struct.pack('>b',v)
    if isinstance(v,np.int8):return 1,struct.pack('>b',int(v))
    if isinstance(v,np.int64):return 4,struct.pack('>q',int(v))
    if isinstance(v,int):return 3,struct.pack('>i',v)
    if isinstance(v,str):return 8,ws(v)
    if isinstance(v,np.ndarray):return 12,struct.pack('>i',len(v))+v.astype('>i8').tobytes()
    if isinstance(v,list):
        L=[T(x) for x in v];return 9,struct.pack('>bi',L[0][0] if L else 0,len(L))+b''.join(x[1] for x in L)
    return 10,b''.join(struct.pack('>b',t)+ws(k)+b for k,(t,b) in((k,T(x)) for k,x in v.items()))+b'\0'
def pack(a,mn):
    u,inv=np.unique(a,return_inverse=True)
    if len(u)==1:return u,None
    b=max(mn,int(np.ceil(np.log2(len(u)))));per=64//b;m=-(-len(a)//per);x=np.zeros(m*per,np.uint64);x[:len(a)]=inv
    r=np.zeros(m,np.uint64)
    for i in range(per):r|=x[i::per]<<np.uint64(i*b)
    return u,r.view(np.int64)
def st(i):
    s=S4[i]
    if s not in S3:
        SUB[s]+=1;s=s.split('[')[0]
        if s not in B3:s='minecraft:calcite'
    if '[' not in s:return {'':s}
    a,b=s[:-1].split('[');return {'id':a,'properties':dict(kv.split('=') for kv in b.split(','))}
SUB=collections.Counter();CNT=collections.Counter();reg_=collections.defaultdict(dict);G={}
P=list(packets(S+f'replay/data/{n}/x/level_chunk_caches/0'))
for b in P:
    x,z,secs,_=decode(b,2,16,4096);se=[];G[(x,z)]=np.stack([s[1] for s in secs]).astype(np.int32).reshape(24,16,16,16)
    for y,(c,a,bi) in enumerate(secs):
        u,D=pack(a,4);bs={'palette':[st(i) for i in u]}
        if D is not None:bs['data']=D
        bi=bi[:64] if len(bi)==64 else bi.reshape(16,16,16)[2::4,2::4,2::4].ravel()
        u,D=pack(bi,1);bb={'palette':[BIO[i] for i in u]}
        if D is not None:bb['data']=D
        se.append({'Y':np.int8(y-4),'block_states':bs,'biomes':bb})
    root={'DataVersion':5023,'xPos':x,'zPos':z,'yPos':-4,'Status':'minecraft:full','LastUpdate':np.int64(0),'InhabitedTime':np.int64(0),'isLightOn':False,'sections':se,'block_entities':[],'Heightmaps':{},'structures':{},'block_ticks':[],'fluid_ticks':[],'PostProcessing':[]}
    reg_[(x>>5,z>>5)][(x&31)+(z&31)*32]=zlib.compress(b'\x0a\0\0'+T(root)[1],3)
if not os.path.exists(sv+W):shutil.copytree(sv+'TR',sv+W,ignore=lambda p,f:[x for x in f if x in('region','entities','poi','session.lock')])
R=sv+W+'/dimensions/minecraft/overworld/region/';shutil.rmtree(R,ignore_errors=True);os.makedirs(R)
for (rx,rz),C in reg_.items():
    H=bytearray(8192);out=b'';sec=2
    for i,c in C.items():
        r=struct.pack('>IB',len(c)+1,2)+c;k=-(-len(r)//4096);H[i*4:i*4+4]=sec.to_bytes(3,'big')+bytes([k]);out+=r.ljust(k*4096,b'\0');sec+=k
    open(R+f'r.{rx}.{rz}.mca','wb').write(bytes(H)+out)
import pickle;pickle.dump(G,open(S+f'replay/data/{n}/grid.pkl','wb'));k=list(G);print(n,len(k),'chunks x',min(a for a,_ in k),max(a for a,_ in k),'z',min(b for _,b in k),max(b for _,b in k),'substituted',dict(SUB))
