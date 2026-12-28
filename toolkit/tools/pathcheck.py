# verify a camera path: clearance to solid blocks, linear and angular speed. pathcheck.py O file.key...
import sys,numpy as np
O=sys.argv[1];g=np.load(O+'/g.npy');A=np.load(O+'/airids.npy');X0,Z0,Y0=-176,-208,-64
def interp(K,t):
    n=len(K);i=0
    while i<n-2 and t>K[i+1][0]:i+=1
    a=(t-K[i][0])/(K[i+1][0]-K[i][0]);p0,p1,p2,p3=K[max(0,i-1)],K[i],K[i+1],K[min(n-1,i+2)]
    m1=(p2-p0)*.5 if i else p2-p1;m2=(p3-p1)*.5 if i<n-2 else p2-p1;a2=a*a;a3=a2*a
    return (2*a3-3*a2+1)*p1+(a3-2*a2+a)*m1+(-2*a3+3*a2)*p2+(a3-a2)*m2
for f in sys.argv[2:]:
    K=[np.array(list(map(float,l.split()))) for l in open(f) if l.strip()];T=K[-1][0];ts=np.linspace(0,T,int(T*24)+1);bad=[]
    e=lambda a:a*a*a*(a*(a*6-15)+10)
    P=np.array([interp(K,(e(t/T)*.6+t/T*.4)*T) for t in ts])
    for t,p in zip(ts,P):
        for d in [(0,0,0),(.3,0,0),(-.3,0,0),(0,.3,0),(0,-.3,0),(0,0,.3),(0,0,-.3)]:
            q=np.floor(p[1:4]+d).astype(int);b=g[q[1]-Y0,q[2]-Z0,q[0]-X0]
            if not A[b]:bad.append((round(float(t),1),tuple(q.tolist())));break
    v=np.linalg.norm(np.diff(P[:,1:4],axis=0),axis=1)*24;w=np.abs(np.diff(P[:,4]))*24
    print(f.split('/')[-1],f'{T:.0f}s  max speed {v.max():.1f} blk/s  max turn {w.max():.0f} deg/s ','OK' if not bad else f'HITS {len(bad)} {sorted(set(bad))[:6]}')
