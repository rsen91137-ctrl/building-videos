import region;import sys,numpy as np,pickle
W,O=sys.argv[1:3];secs,names,bes=pickle.load(open(W,'rb'));g=np.load(O+'/g.npy');X0,Z0,Y0=region.load(O)
b=[n.split('[')[0][10:] for n in names]
air=np.array([x in("water","kelp","kelp_plant","seagrass","tall_seagrass","bubble_column") for x in b])
glass=np.array([('glass' in x and x!='tinted_glass') or x in('water','kelp','kelp_plant','seagrass','torch','wall_torch','end_rod') or 'candle' in x or 'button' in x for x in b])
P=np.load(O+'/man.npy');man=np.zeros(len(names),bool);man[np.unique(P[:,3])]=True
bi={n:i for i,n in enumerate(sorted(set(b)))};bid=np.array([bi[x] for x in b])
A=air[g];T=A|glass[g];rng=np.random.default_rng(1)
# clearance: 3x3x3 air
c=A.copy()
for ax in range(3):c=c&np.roll(c,1,ax)&np.roll(c,-1,ax)
def rays(yaw,pitch,nx=16,ny=9,fov=70):
    t=np.tan(np.radians(fov/2));v,u=np.meshgrid(np.linspace(t,-t,ny),np.linspace(-t*16/9,t*16/9,nx),indexing='ij')
    f=np.stack([-u.ravel(),v.ravel(),np.ones(u.size)],1) # local: x right-> -x at yaw0 (facing +z)
    p=np.radians(pitch);y=np.radians(yaw)
    fy=f[:,1]*np.cos(p)-f[:,2]*np.sin(p);fz=f[:,1]*np.sin(p)+f[:,2]*np.cos(p);x=f[:,0]
    d=np.stack([x*np.cos(y)-fz*np.sin(y),fy,x*np.sin(y)+fz*np.cos(y)],1);return d/np.linalg.norm(d,axis=1,keepdims=True)
D=[(y,p,rays(y,p)) for y in range(0,360,30) for p in(0,18)]
def score(pos,maxd=48):
    best=[]
    for yaw,pi,d in D:
        o=pos[:,None,:]+0.5;hit=np.zeros((len(pos),len(d)),int)-1;dist=np.full(hit.shape,float(maxd));al=np.ones(hit.shape,bool)
        for t in np.arange(.5,maxd,.5):
            q=np.floor(o+d[None]*t).astype(int);x=np.clip(q[...,0]-X0,0,g.shape[2]-1);y=np.clip(q[...,1]-Y0,0,g.shape[0]-1);z=np.clip(q[...,2]-Z0,0,g.shape[1]-1)
            s=al&~T[y,z,x]
            if s.any():hit[s]=g[y,z,x][s];dist[s]=t;al&=~s
            if not al.any():break
        h=hit>=0;m=np.where(h,man[np.where(h,hit,0)],False);div=np.array([len(set(bid[r[k]].tolist())) for r,k in zip(hit,m)])
        md=np.median(dist,1);near=(dist<2).mean(1)
        sc=(m.mean(1)*1.0+.15)*np.sqrt(div+1)*np.clip(md,1,14)**.6*(1-near)**2
        best.append(np.stack([sc,np.full(len(pos),yaw),np.full(len(pos),pi),div,md],1))
    B=np.stack(best,1);k=B[:,:,0].argmax(1);return B[np.arange(len(pos)),k]
areas=[l.split() for l in open(sys.argv[3]) if l.strip() and l[0]!='#']
for a in areas:
    n=a[0];x0,x1,y0,y1,z0,z1=map(int,a[1:7]);k=int(a[7])
    ys,zs,xs=np.nonzero(c[y0-Y0:y1-Y0,z0-Z0:z1-Z0,x0-X0:x1-X0]);pos=np.stack([xs+x0,ys+y0,zs+z0],1)
    if not len(pos):print('#none',n);continue
    if len(pos)>400:pos=pos[rng.choice(len(pos),400,False)]
    r=score(pos.astype(float));o=np.argsort(-r[:,0]);ch=[]
    for i in o:
        if all(np.linalg.norm(pos[i]-pos[j])>7 or abs((r[i,1]-r[j,1]+180)%360-180)>80 for j in ch):ch.append(i)
        if len(ch)==k:break
    for j,i in enumerate(ch):
        p=pos[i]+.5;print('shot',f'{n}_{j}',p[0],p[1],p[2],int((r[i,1]+180)%360-180),int(r[i,2]),70,30,6000,sep='\t')
        print(f'{n}_{j} score={r[i,0]:.1f} div={int(r[i,3])} depth={r[i,4]:.0f}',file=sys.stderr)
