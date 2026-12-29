import sys;S=__import__('os').path.abspath(__file__+'/../..')+'/';sys.path[:0]=[S+'replay',S+'opening']
from look import *
from pup import row,SK
import math
wr=lambda a:(a+180)%360-180;sm=lambda u:max(0,min(1,u))**2*(3-2*max(0,min(1,u)))
class C:
    def __init__(s,n):s.n=n;s.A,s.d=act.load(n);s.P=acc(s.A,s.d)
    def me(s,t):
        k=int(math.floor(t));k=min(max(k,min(s.P)),max(s.P))
        while k not in s.P:k-=1
        a=s.P[k];q=(t-k)*len(a);i=int(min(q,len(a)-1));u=min(q-i,1);b=a[i+1] if i+1<len(a) else s.P.get(k+1,a[-1:])[0];return [a[i][j]+(b[j]-a[i][j] if j<3 else wr(b[j]-a[i][j]))*u for j in range(5)]
    def ent(s,k,t):
        T=s.A['T'][k];a=max([x for x in T if x<=t] or [min(T)]);b=min([x for x in T if x>t] or [a]);u=(t-a)/(b-a) if b>a else 0
        A,B=T[a],T[b];return [A[j]+(B[j]-A[j] if j<3 else wr(B[j]-A[j]))*u for j in range(6)]
def shot(c,name,t0,t1,cam,item,swing,off='minecraft:torch',mobs=(),hide=0,look=None,extra=(),near=24,fps=30):
    R=[];F=int(round((t1-t0)/20*fps));p0=c.me(t0);S3=set(l.strip() for l in open(S+'replay/data/v263/states.txt'))
    seen={}
    for t,q,s in c.A['upd']:
        if 0<=t<t0 and math.dist(q,p0[:3])<near:seen[q]=s
    R+=[f'0 s {q[0]} {q[1]} {q[2]} {s}' for q,s in seen.items() if s in S3]
    f=lambda t:max(0,int(round((t-t0)/20*fps)))
    B={P for t,ty,P,_ in c.A['levent'] if ty==2001 and t0<=t<t1}
    for t,ty,P,_ in c.A['levent']:
        if ty==2001 and t0<=t<t1 and math.dist(P,p0[:3])<near:R.append(f'{f(t)} b {P[0]} {P[1]} {P[2]}')
    for t,k,P,st in c.A['crack']:
        if t0<=t<t1 and st<10:R.append(f'{f(t)} c {P[0]} {P[1]} {P[2]} {st}')
    body=p0[3];K=[]
    for i in range(F):
        t=t0+i/fps*20;x,y,z,yaw,pit=c.me(t);q=c.me(t+.5);o=c.me(t-.5);sp=math.hypot(q[0]-o[0],q[2]-o[2])
        dv=wr(yaw-body);body+=dv*.25;dv=wr(yaw-body);body+=dv-max(-45,min(45,dv))
        hy,pi=yaw,pit
        if look:hy,pi=look(t,yaw,pit)
        hu=0
        for (ht,k,_) in c.A['hurt']:
            if k==25 and 0<=t-ht<10:hu=1-(t-ht)/10
        if i>=hide:R.append(row(i,0,(x,y,z),body,hy,pi,swing=swing(t),hurt=hu,walk=min(1,sp*4),skin=5,item=item)+' '+off)
        for k,ty in mobs:
            e=c.ent(k,t);hu=0
            for (ht,j,_,_) in c.A['dmg']:
                if j==k and 0<=t-ht<10:hu=1-(t-ht)/10
            R.append(f'{i} m {k-4000} {ty} {e[0]:.4f} {e[1]:.4f} {e[2]:.4f} {e[3]:.2f} {e[5]:.2f} {e[4]:.2f} {hu:.2f}')
        K.append((i/fps,*cam(t,(t-t0)/(t1-t0),c)))
    for t,k,e in c.A['event']:
        if t0<=t<t1 and k in [m for m,_ in mobs]:R.append(f'{f(t)+1} e {k-4000} {e}')
    R+=[f'{f(t)} '+x for t,x in extra]
    open(S+f'shots/{name}.pup','w').write('\n'.join(SK+R));open(S+f'shots/{name}.key','w').write('\n'.join(' '.join(f'{v:.4f}' for v in k) for k in K));return F,K
def aim(p,q):
    d=[q[i]-p[i] for i in range(3)];return math.degrees(math.atan2(-d[0],d[2])),math.degrees(-math.atan2(d[1],math.hypot(d[0],d[2])))
def mix(a,b,u):return [a[i]+(b[i]-a[i])*u for i in range(3)]
mine=lambda T0:(lambda t:((t-T0)%6)/6)
def once(hits):
    def g(t):
        for h in hits:
            if 0<=t-h+1<6:return (t-h+1)/6
        return -1
    return g
