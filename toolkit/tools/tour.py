# one continuous camera move through a list of places: geodesic -> smoothed inside free space -> timed -> look direction
# usage: tour.py WORK plan.json out.key   plan: {"nodes":[[x,y,z,speed],...],"look":[[node_a,node_b,x,y,z,weight],...],"fps_key":0.25}
import region;import sys,json,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import gaussian_filter1d as gf,map_coordinates as mc
O,plan,out=sys.argv[1:4];pl=json.load(open(plan));X0,Z0,Y0=region.load(O)
OC=np.load(O+'/occ2.npy');nd=np.array([n[:3] for n in pl['nodes']],float);sp=[n[3] for n in pl['nodes']]
from scipy.ndimage import distance_transform_edt as edt
BO=np.array([X0,Y0,Z0],float)
lo=np.floor(nd.min(0)-22).astype(int);hi=np.ceil(nd.max(0)+22).astype(int)
sl=tuple(slice(max(0,2*(a-o)),2*(b-o)) for a,b,o in zip((lo[1],lo[2],lo[0]),(hi[1],hi[2],hi[0]),(Y0,Z0,X0)));P=~OC[sl];of=np.array([sl[2].start,sl[0].start,sl[1].start]) # half cells, x y z
dist=edt(P)/2.
def h(p):return (np.asarray(p,float)-BO)*2-of   # world -> half-cell coords x y z
def wayp(a,b):
    ca,cb=h(a),h(b)
    for m in(10,24,44,90):
        l=np.maximum(0,np.floor(np.minimum(ca,cb)-m)).astype(int);u=np.minimum(np.array(P.shape)[[2,0,1]],np.ceil(np.maximum(ca,cb)+m).astype(int));s3=(slice(l[1],u[1]),slice(l[2],u[2]),slice(l[0],u[0]));Q=P[s3];d=dist[s3]
        idx=-np.ones(Q.shape,int);idx[Q]=np.arange(Q.sum());co=np.argwhere(Q);R=[];C=[];W=[];node=1+pl.get('hug',1.1)/np.maximum(d,.25)**1.8
        for e in((1,0,0),(0,1,0),(0,0,1),(1,1,0),(1,-1,0),(1,0,1),(1,0,-1),(0,1,1),(0,1,-1)):
            s=tuple(slice(max(0,-k),n-max(0,k)) for k,n in zip(e,Q.shape));t=tuple(slice(max(0,k),n-max(0,-k)) for k,n in zip(e,Q.shape));A,B=idx[s],idx[t];ok=(A>=0)&(B>=0)
            nz=[k for k in range(3) if e[k]]
            if len(nz)==2:
                for w in nz:
                    f=[0,0,0];f[w]=e[w];ok&=idx[tuple(slice(max(0,-k)+q,n-max(0,k)+q) for k,n,q in zip(e,Q.shape,f))]>=0
            R.append(A[ok]);C.append(B[ok]);W.append(((node[s]+node[t])/2*sum(map(abs,e))**.5)[ok])
        G=coo_matrix((np.concatenate(W),(np.concatenate(R),np.concatenate(C))),shape=(len(co),)*2).tocsr()
        def nr(c):q=c[[1,2,0]]-l[[1,2,0]]-.5;return int((np.abs(co-q).sum(1)-np.minimum(d[Q],1)*pl.get('snap',1.5)).argmin())
        i,j=nr(ca),nr(cb);D,pr=dijkstra(G,directed=False,indices=i,return_predecessors=True)
        if np.isfinite(D[j]):
            r=[j]
            while r[-1]!=i:r.append(pr[r[-1]])
            q=co[r[::-1]][:,[2,0,1]]+l+.5;return (q+of)/2+BO
    return None
cells=[];tag=[];S=nd;prev=nd[0]
for i in range(len(nd)-1):
    r=wayp(prev,nd[i+1])
    if r is None:sys.exit('no way from node %d to %d'%(i,i+1))
    print('  leg %d-%d: %.0f blocks (straight %.0f)'%(i,i+1,np.linalg.norm(np.diff(r,axis=0),axis=1).sum(),np.linalg.norm(nd[i+1]-nd[i])));cells+=list(r[:-1]);tag+=list(np.linspace(i,i+1,len(r))[:-1]);prev=r[-1]
cells.append(prev);tag.append(len(nd)-1);p=np.array(cells);tag=np.array(tag,float)
nearby=pl.get('near',.8);anc=np.array([p[np.abs(tag-i).argmin()] for i in range(len(nd))])
def samp(p,tag,hh):
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];s=np.linspace(0,L[-1],max(2,int(round(L[-1]/hh))+1));return np.c_[[np.interp(s,L,p[:,k]) for k in range(3)]].T,np.interp(s,L,tag)
def clr(p):c=h(p)-.5;return mc(dist,[c[:,1],c[:,2],c[:,0]],order=1)
def solid(p):c=np.floor(h(p)).astype(int);return ~P[c[...,1],c[...,2],c[...,0]]
def free(p,r=.2):
    ok=np.ones(len(p),bool)
    for a in(-r,r):
        for b in(-r,r):
            for c in(-r,r):ok&=~solid(p+[a,b,c])
    return ok
p,tag=samp(p,tag,.5)
for it in range(700):
    q=p.copy();q[1:-1]+=.45*((p[2:]+p[:-2])/2-p[1:-1])
    if it%2==0:
        g=np.stack([clr(p+e)-clr(p-e) for e in np.eye(3)*.5],1);c=clr(p);q+=.10*g*(c<2.6)[:,None]*[1,.6,1]
    for i in range(1,len(S)-1): # keep passing close to every place
        k=int(np.abs(tag-i).argmin());e=q[k]-anc[i];n=np.linalg.norm(e)
        if n>nearby:
            j=np.arange(max(1,k-8),min(len(q)-1,k+9));q[j]-=(e*(1-nearby/n))[None]*np.exp(-((j-k)/4.)**2)[:,None]
    q[0],q[-1]=p[0],p[-1];ok=free(q)|~free(p);p=np.where(ok[:,None],q,p)
    if it%60==59:p,tag=samp(p,tag,.5)
p,tag=samp(p,tag,.25);bad=~free(p,.2);print('length %.0f, unfree %d, clearance min %.2f'%(len(p)*.25,bad.sum(),clr(p).min()))
v=np.interp(tag,range(len(sp)),sp);v=gf(v,14);ramp=np.arange(len(p))*.25;v=np.minimum(v,np.sqrt(.16+1.6*ramp));v=np.minimum(v,np.sqrt(.04+1.0*ramp[::-1]));T=np.r_[0,np.cumsum(.25/((v[1:]+v[:-1])/2))]
if 'seconds' in pl:k=pl['seconds']/T[-1];print('natural %.1fs -> %.1fs (speed x%.2f)'%(T[-1],pl['seconds'],1/k));T*=k
t=np.arange(0,T[-1],1/12);pp=np.c_[[np.interp(t,T,p[:,k]) for k in range(3)]].T;tt=np.interp(t,T,tag);pp=gf(pp,3,axis=0,mode='nearest')
L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pp,axis=0),axis=1))];ahead=pl.get('ahead',5)
def at(s):return np.c_[[np.interp(s,L,pp[:,k]) for k in range(3)]].T
def seen(a,b): # is there a clear line between the points?
    n=np.linalg.norm(b-a,axis=1).max();w=np.linspace(0,1,max(2,int(n*4)))[None,:,None];return ~solid(a[:,None]*(1-w)+b[:,None]*w).any(1)
def farthest(d): # the farthest point of the path, up to d ahead, that the camera can really see
    s=np.minimum(L+d,L[-1]);todo=np.ones(len(L),bool)
    while todo.any():
        todo&=~seen(pp,at(s));todo&=s-L>1.;s=np.where(todo,s-.25,s)
    return s
D=np.zeros_like(pp)
for a in(.5,1,1.4):
    e=at(farthest(ahead*a) if pl.get('see') else np.minimum(L+ahead*a,L[-1]))-pp;n=np.linalg.norm(e,axis=1,keepdims=True);D+=e/np.maximum(n,1e-3)*(n>.6)
bad=np.linalg.norm(D,axis=1)<.5
if bad.any():D[bad]=D[np.where(~bad)[0][-1]]
D[:,1]*=.55;D/=np.linalg.norm(D,axis=1,keepdims=True)
for a,b,x,y,z,w in pl.get('look',[]):
    m=np.clip(np.minimum((tt-a),(b-tt))/max(1e-6,min(.35,(b-a)/3)),0,1);m=m*m*(3-2*m)*w;q=np.tile(np.array([x,y,z],float),(len(pp),1));m=m*gf(seen(pp,pp+(q-pp)*.8).astype(float),4) if pl.get('see') else m;e=q-pp;e/=np.maximum(np.linalg.norm(e,axis=1,keepdims=True),.1);D=D*(1-m[:,None])+e*m[:,None]
yaw=np.unwrap(np.arctan2(-D[:,0],D[:,2]));pit=-np.arctan2(D[:,1],np.hypot(D[:,0],D[:,2]));sg=12*pl.get('soft',.9);yaw=np.degrees(gf(yaw,sg,mode='nearest'));pit=np.degrees(gf(pit,sg,mode='nearest'))+pl.get('tilt',3)
sv=np.linalg.norm(np.diff(pp,axis=0),axis=1)*12;yr=np.abs(np.diff(yaw))*12
print('%.1fs  speed mean %.1f max %.1f  turn max %.0f deg/s, over 35: %.1fs'%(t[-1],sv.mean(),sv.max(),yr.max(),(yr>35).sum()/12))
for i in range(len(S)):
    k=int(np.abs(tt-i).argmin());print('  node %d t=%.1f (%.0f,%.0f,%.0f) yaw %.0f'%(i,t[k],*pp[k],yaw[k]))
K=pp[:,None]+np.array([[a,b,c] for a in(-.1,.1) for b in(-.1,.1) for c in(-.1,.1)])[None];hh=solid(K);hit=hh.any(1)
def depth(yw):
    o=np.zeros(len(pp));d=np.c_[-np.sin(np.radians(yw)),-np.tan(np.radians(pit))*.5,np.cos(np.radians(yw))];go=np.ones(len(pp),bool)
    for s in np.arange(.25,14,.25):go&=~solid(pp+d*s);o[go]=s
    return o
dm=np.mean([depth(yaw+k) for k in(-24,-12,0,12,24)],0);w=dm<2.6;i=0
while i<len(w):
    if w[i]:
        j=i
        while j<len(w) and w[j]:j+=1
        if j-i>5:print('  facing a wall %.1f-%.1fs (mean view depth %.1f)'%(t[i],t[j-1],dm[i:j].mean()))
        i=j
    i+=1
print('clipping frames %d'%hit.sum(),[('%.1fs'%t[i],tuple(float(v) for v in np.round(pp[i],1))) for i in np.where(hit)[0][::2]][:12])
with open(out,'w') as f:
    for i in list(range(0,len(t),3))+[len(t)-1]:f.write('%.3f %.3f %.3f %.3f %.2f %.2f\n'%(t[i],*pp[i],yaw[i],pit[i]))
