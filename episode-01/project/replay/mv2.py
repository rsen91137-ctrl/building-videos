import sys;R=sys.argv[1]
import struct,pickle,collections,re
d=open(R+'x/c0.flashback','rb').read();ev=pickle.load(open(R+'ev.pkl','rb'))
def rd(p):
    r=s=0
    while 1:
        b=d[p];p+=1;r|=(b&127)<<s;s+=7
        if b<128:return r,p
for ins,t,a,p,ln in ev:
    if a=='create_local_player':
        x=struct.unpack_from('>dddfff',d,p+16);print('local player',[round(v,2) for v in x]);
        break
T=collections.defaultdict(dict)
bad=0
for ins,t,a,p,ln in ev:
    if a!='move_entities':continue
    e=p+ln
    try:
        n,q=rd(p)
        for _ in range(n):
            m,q=rd(q);dim=d[q:q+m].decode();q+=m;c,q=rd(q)
            for _ in range(c):
                i,q=rd(q);x,y,z,yaw,pit,hd=struct.unpack_from('>dddfff',d,q);q+=36;g=d[q];q+=1
                T[i][t]=(x,y,z,yaw,pit,hd,g)
        if q!=e:bad+=1
    except Exception as ex: bad+=1
print('entities',len(T),'bad',bad)
pickle.dump(dict(T),open(R+'T.pkl','wb'))
for i,v in sorted(T.items(),key=lambda k:-len(k[1]))[:14]:
    k=sorted(v);a=v[k[0]];b=v[k[-1]];mv=sum(abs(v[k[j+1]][m]-v[k[j]][m]) for j in range(len(k)-1) for m in (0,1,2))
    print(i,'ticks',len(k),k[0],k[-1],'start',[round(q,1) for q in a[:6]],'end',[round(q,1) for q in b[:6]],'moved',round(mv,1))
