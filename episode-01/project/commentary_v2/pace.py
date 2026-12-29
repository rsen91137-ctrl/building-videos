# which frame of the recording is shown when. The picture itself is never moved, turned or enlarged, and never played at an odd speed: 1.25x, 1.4x or 3.5x drop pictures
# in an uneven beat, and that looks like shaking. Everything runs as it was played; time is saved by leaving it out, with a transition where it goes (comp.CUT, SKIP below).
from src import *
import tm
# clip: what is left out. n jumps inside the clip, how they look, shortest stretch in frames, s/e = the clip must keep its start / end, look = seconds that have to be seen
SKIP={'wood2':dict(n=1,kind='soft',s=1,e=1),'wood3':dict(e=1),'wood4':dict(e=1),'back2':dict(n=1,kind='soft',s=1,e=1),'log':dict(n=1,kind='soft',s=1,e=1),
'trav1':{},'trav2':{},'trav4':{},'trav5':dict(e=1),'mouth':dict(n=1,kind='chop3',s=1,long=45),'dark':dict(n=1,kind='soft',s=1),'dig1':{},'dig2':{},'dig3':{},'dig4':{},'dig5':{},
'door':dict(e=1),'recess':dict(n=1,kind='chop2',s=1,e=1,long=28),'copper':dict(s=1),'coal1':dict(n=1,kind='page',s=1,long=50),
'dusk':{},'out':dict(n=1,kind='soft',s=1,e=1),'vill':dict(e=1),'steal':dict(n=1,kind='soft',s=1)}
# picked by hand: stretches (first frame, how many), and the cut between them
HAND={'wall':('build',[(8967,78),(9195,0)]),'coal2':('chop',[(12905,78),(13180,50),(13279,0)])}
def plan(f0,f1,N,n=0,kind='soft',s=0,e=0,long=16):
    """N pictures out of f0..f1 at 1x with at most n jumps, where I look about least -> source frames, [(film frame, frame the old stretch would go on with)]"""
    F=f1-f0+1;O=F-N+1;P=PATH[f0:f1+2,:2];v=np.minimum(np.hypot(*(P[1:]-P[:-1]).T),260);v=np.pad(v,(0,max(0,F-len(v))),'edge')*.06;assert O>=1,(f0,f1,N)
    c=np.array([v[o:o+N] for o in range(O)]);C=np.concatenate([np.zeros((O,1)),np.cumsum(c,1)],1)                 # offset x film frame
    inf=1e12;best=np.full((n+1,N+1,O),inf);bk=np.zeros((n+1,N+1,O,2),int);o0=np.arange(O);best[0]=C.T+(1e6*(o0>0) if s else 0);soft=kind=='soft'
    for j in range(1,n+1):
        for m in range(long,N-long+1):
            a=best[j-1][m]
            D=np.hypot(*(P[np.minimum(o0+m,F)][:,None]-P[np.minimum(o0+m,F)][None]).transpose(2,0,1));g=o0[None]-o0[:,None];q=a[:,None]+np.where(g>=9,(70+.8*D) if soft else 0,inf)
            i=q.argmin(0);z=q.min(0)
            for m2 in range(m+long,N+1):
                t=z+C[:,m2]-C[:,m];w=t<best[j][m2];best[j][m2][w]=t[w];bk[j][m2][w]=np.stack([np.full(w.sum(),m),i[w]],1)
    E=best[:,N]+(1e6*(o0<O-1) if e else 0);j,o=np.unravel_index(np.argmin(E+1e-3*np.arange(n+1)[:,None]*0),E.shape);R=np.zeros(N,int);J=[];m2=N
    while j:
        m,i=bk[j][m2][o];R[m:m2]=f0+o+np.arange(m,m2);J.append((int(m),int(f0+i+m)));m2,o,j=m,i,j-1
    R[:m2]=f0+o+np.arange(m2);return R,J[::-1],float(E.min())
def make():
    PK=np.zeros(END+1,int);JP=[];tm.PICK=None
    for n,a,b,K in ME:
        for (p,u),(q,v) in zip(K,K[1:]):
            r=(v-u)/(q-p) if q>p else 0
            if r==0 or r<.9:continue
            i0,i1=first(p),first(q);x0,x1=(int(round(np.interp(t,PTS,np.arange(len(PTS))))) for t in(u,v));N=i1-i0
            if r<1.02:PK[i0:i1]=x0+np.arange(N);continue
            if n in HAND:
                kind,L=HAND[n];O=np.concatenate([f+np.arange(c or N-sum(q for _,q in L)) for f,c in L]);m=0;J=[];c=0
                for (f,q) in L[:-1]:m+=q;J.append((m,f+q))
            else:kind=SKIP[n].get('kind','soft');O,J,c=plan(x0,max(x1-1,x0+N-1),N,**SKIP[n])
            PK[i0:i1]=O;JP+=[(i0+m,g,kind) for m,g in J]
            print(f'{n:6s} {N/30:.2f} s of {(x1-x0)/30:.2f}: frames {O[0]}..{O[-1]} (of {x0}..{x1})',[(m,g,'->',int(O[m])) for m,g in J],f'{c:.0f}',flush=True)
    np.save(V+'data/pick.npy',PK);json.dump(JP,open(V+'data/jump.json','w'));tm.PICK=PK
import json
if __name__=='__main__':make()
JUMP=[tuple(j) for j in json.load(open(V+'data/jump.json'))] if os.path.exists(V+'data/jump.json') else []
