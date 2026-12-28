# search straight dolly moves that stay clear and keep a full view of a room. args: O name x0 x1 y0 y1 z0 z1 tx ty tz len
import region;import sys,numpy as np
O=sys.argv[1];g=np.load(O+'/g.npy');A=np.load(O+'/airids.npy')[g];X0,Z0,Y0=region.load(O)
c=A.copy()
for ax in range(3):c=c&np.roll(c,1,ax)&np.roll(c,-1,ax)
def ok(p):
    r=True
    for o in [(0,0,0),(.35,0,.35),(-.35,0,.35),(.35,0,-.35),(-.35,0,-.35),(0,.35,0),(0,-.35,0)]:
        q=np.floor(p+np.array(o)).astype(int);r=r&A[q[...,1]-Y0,q[...,2]-Z0,q[...,0]-X0].all(-1)
    return r
name=sys.argv[2];x0,x1,y0,y1,z0,z1=map(int,sys.argv[3:9]);T=np.array(list(map(float,sys.argv[9:12])));Ln=float(sys.argv[12]);rng=np.random.default_rng(3)
s=np.stack([rng.uniform(x0,x1,60000),rng.uniform(y0,y1,60000),rng.uniform(z0,z1,60000)],1);s=s[ok(s[:,None,:])]
an=rng.uniform(0,2*np.pi,len(s));d=np.stack([np.cos(an),rng.uniform(-.12,.12,len(s)),np.sin(an)],1)
line=s[:,None,:]+d[:,None,:]*np.linspace(0,Ln,20)[None,:,None]
k=ok(line);s,d,line=s[k],d[k],line[k];e=line[:,-1]
def los(p):
    n=40;L=p[:,None,:]+(T-p)[:,None,:]*np.linspace(0,.85,n)[None,:,None];q=np.floor(L).astype(int);return A[q[...,1]-Y0,q[...,2]-Z0,q[...,0]-X0].mean(1)
v=np.minimum(los(s),los(e));dist=np.linalg.norm(T-s,axis=1);tow=((T-s)*d).sum(1)/dist
sc=v*2+np.clip(dist,0,18)/18+tow*.3;o=np.argsort(-sc)[:3]
for i in o:
    def yp(p):w=T-p;return np.degrees(np.arctan2(-w[0],w[2])),np.degrees(-np.arctan2(w[1],np.hypot(w[0],w[2])))
    a,b=yp(s[i]),yp(e[i]);dy=(b[0]-a[0]+180)%360-180
    print(f'{name} score={sc[i]:.2f} vis={v[i]:.2f} | 0 {s[i][0]:.2f} {s[i][1]:.2f} {s[i][2]:.2f} {a[0]:.1f} {a[1]:.1f} | 5 {e[i][0]:.2f} {e[i][1]:.2f} {e[i][2]:.2f} {a[0]+dy:.1f} {b[1]:.1f}')
