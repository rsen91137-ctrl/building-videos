# Check camera paths before rendering: walls, speed, turning, and how high the eye is above the floor.
# pathcheck.py world.pkl WORKDIR file.key...     A player's eye is 1.62 blocks up; higher than about 2 looks like a giant or a security camera.
import region;import sys,os,pickle,numpy as np
W,O=sys.argv[1:3];secs,names,_=pickle.load(open(W,'rb'));g=np.load(O+'/g.npy');X0,Z0,Y0=region.load(O);NY,NZ,NX=g.shape
b=[n.split('[')[0][10:] for n in names];thin=('_carpet','_button','_pressure_plate','torch','rail','_sign','_banner','coral_fan','_door')     # doors stand open in the shots
wet=np.array([n in('water','kelp','kelp_plant','seagrass','tall_seagrass','bubble_column') for n in b]);air=np.array([n in('air','cave_air','void_air','light','structure_void') for n in b])
soft=wet|air|np.array([n.endswith(thin) for n in b]);slab=np.array(['type=bottom' in n for n in names])
def at(x,y,z):
    i=(int(np.floor(y))-Y0,int(np.floor(z))-Z0,int(np.floor(x))-X0);return g[i] if 0<=i[0]<NY and 0<=i[1]<NZ and 0<=i[2]<NX else None
def floor(p):
    y=np.floor(p[1])
    for q in range(40):
        v=at(p[0],y-q,p[2])
        if v is None:return None
        if not soft[v]:return y-q+(.5 if slab[v] else 1)
def interp(K,t):
    n=len(K);i=0
    while i<n-2 and t>K[i+1][0]:i+=1
    a=(t-K[i][0])/(K[i+1][0]-K[i][0]);p0,p1,p2,p3=K[max(0,i-1)],K[i],K[i+1],K[min(n-1,i+2)]
    m1=(p2-p0)*.5 if i else p2-p1;m2=(p3-p1)*.5 if i<n-2 else p2-p1;a2=a*a;a3=a2*a
    return (2*a3-3*a2+1)*p1+(a3-2*a2+a)*m1+(-2*a3+3*a2)*p2+(a3-a2)*m2
for f in sys.argv[3:]:
    K=[np.array(list(map(float,l.split()))) for l in open(f) if l.strip()];nm=os.path.basename(f)
    if len(K)==1:K.append(K[0]+np.eye(len(K[0]))[0])
    T=K[-1][0];ts=np.linspace(0,T,int(T*24)+1);bad=[];under=0
    e=(lambda u:(u*u*u*(u*(u*6-15)+10))*.6+u*.4) if len(K)<=4 else (lambda u:u)      # same easing as the recorder
    P=np.array([interp(K,e(t/T)*T) for t in ts]);H=[]
    for t,p in zip(ts,P):
        v=at(*p[1:4]);under+=v is not None and bool(wet[v]);h=floor(p[1:4])
        if h is not None:H.append(p[2]-h)
        for d in [(0,0,0),(.3,0,0),(-.3,0,0),(0,.3,0),(0,-.3,0),(0,0,.3),(0,0,-.3)]:
            q=p[1:4]+d;v=at(*q)
            if v is not None and not(air[v] or wet[v] or b[v].endswith('_door') or slab[v] and q[1]%1>.5):bad.append((round(float(t),1),tuple(np.floor(q).astype(int).tolist()),b[v]));break
    v=np.linalg.norm(np.diff(P[:,1:4],axis=0),axis=1)*len(ts)/T;w=np.abs(np.diff(P[:,4]))*len(ts)/T
    print(nm,f'{T:.1f}s  speed <={v.max():.1f} blocks/s  turn <={w.max():.0f} deg/s ',f'eye {min(H):.1f} to {max(H):.1f} above the floor' if H else 'no floor below','UNDER WATER' if under>len(P)/2 else '','OK' if not bad else f'HITS {len(bad)}/{len(P)}: '+', '.join(f'{t}s {q} {n}' for t,q,n in bad[::max(1,len(bad)//4)][:4]))
    if H and not under and np.median(H)>2.2 and max(H)<9:print('   high camera: 1.2-1.7 is a standing person; go there, or up to 8+ for a real overview')
