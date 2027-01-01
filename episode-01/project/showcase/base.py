# Shared by the showcase: the beats of the music, camera moves, the two figures, lamps. Times in seconds, places in blocks, yaw/pitch in degrees as in the game.
import numpy as np,os,sys,pickle
D=os.path.abspath(__file__+'/../..')+'/';sys.path[:0]=[D+'opening']
from pup import row,SK
T=60/112;PH=.0744;BT=lambda b:PH+b*T            # Haggstrom: 112 beats a minute, first beat at 0.074 s ; bar k starts at beat 4k
H=.5                                            # seconds of film more than needed at both ends of every take
ease=lambda u:u*u*(3-2*u)
def ahead(y,p=0):y,p=np.radians(y),np.radians(p);return np.array([-np.sin(y)*np.cos(p),-np.sin(p),np.cos(y)*np.cos(p)])
def right(y):y=np.radians(y);return np.array([-np.cos(y),0,-np.sin(y)])
def look(a,b):
    d=np.array(b,float)-np.array(a,float);return float(np.degrees(np.arctan2(-d[0],d[2]))),float(-np.degrees(np.arctan2(d[1],np.hypot(d[0],d[2]))))
class V:
    """a view: x y z yaw pitch fov ; .go(forward,right,up,turn,tilt) is the same view moved"""
    def __init__(s,x,y,z,yaw,pitch,fov=50):s.p=np.array([x,y,z],float);s.yaw,s.pitch,s.fov=yaw,pitch,fov
    def go(s,f=0,r=0,u=0,turn=0,tilt=0,fov=0):
        q=s.p+ahead(s.yaw)*f+right(s.yaw)*r+np.array([0,u,0]);return V(*q,s.yaw+turn,s.pitch+tilt,s.fov+fov)
    def to(s,x,y,z):s.yaw,s.pitch=look(s.p,(x,y,z));return s
    def a(s):return np.array([*s.p,s.yaw,s.pitch,s.fov])
def keys(vs,L,fps=30,mode='even'):
    """dense keys through the views: even speed (the cut comes in the middle of the move), 'stop' ends softly, 'start' begins softly"""
    A=np.array([v.a() for v in vs]);n=max(9,int(L*6));u=np.linspace(0,1,n)
    w={'even':u,'stop':1-(1-u)**2,'start':u**2,'both':ease(u)}[mode];s=w*(len(A)-1);i=np.minimum(s.astype(int),len(A)-2);a=(s-i)[:,None]
    P=np.vstack([2*A[:1]-A[1:2],A,2*A[-1:]-A[-2:-1]]);p0,p1,p2,p3=P[i],P[i+1],P[i+2],P[i+3]
    X=.5*(2*p1+(p2-p0)*a+(2*p0-5*p1+4*p2-p3)*a*a+(3*p1-p0-3*p2+p3)*a**3) if len(A)>2 else A[i]*(1-a)+A[i+1]*a
    return [f'{t:.4f}\t'+'\t'.join(f'{c:.4f}' for c in x) for t,x in zip(u*L,X)]
ME,FR=5,6
class Fig:
    """one player ; give functions of the time t (seconds from the cut, may be negative in the handle)"""
    def __init__(s,who,pos,yaw,head=None,pitch=0,pose=0,item='-',swing=None,arms=None,walk=None,roll=0,hurt=0):s.__dict__.update(locals())
    def row(s,f,i,t,dt):
        g=lambda v,d=0:d if v is None else v(t) if callable(v) else v
        p=np.array(g(s.pos),float);q=np.array(s.pos(t-dt),float) if callable(s.pos) else p;y=g(s.yaw);h=g(s.head,y);v=np.hypot(*(p-q)[[0,2]])/dt
        w=g(s.walk) if s.walk is not None else min(1,v/20*4);sw=g(s.swing,-1)
        return row(f,i,p,y,h,g(s.pitch),crouch=g(s.pose),swing=sw,walk=w,arms=g(s.arms,None) if s.arms is not None else None,roll=g(s.roll),skin=s.who,item=g(s.item,'-'),hurt=g(s.hurt))
def path(pts,speed,t0=0):
    """walk along the points at that speed (4.3 is a player's pace, 1.3 crouched), at the first one when t = t0 ; gives pos(t), yaw(t)"""
    P=np.array(pts,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    def pos(t):d=np.clip((t-t0)*speed,0,L[-1]);return np.array([np.interp(d,L,P[:,c]) for c in range(3)])
    def yaw(t):
        o=np.zeros(3)
        for k in np.linspace(-.25,.25,7):
            d=np.clip((t+k-t0)*speed,.001,L[-1]-.001);i=min(np.searchsorted(L,d)-1,len(P)-2);o+=(P[i+1]-P[i])/np.linalg.norm(P[i+1]-P[i])
        return float(np.degrees(np.arctan2(-o[0],o[2])))
    return pos,yaw
def sway(y,a=4,w=.5,ph=0):return lambda t:y+a*np.sin(2*np.pi*w*t+ph)
def turn(*ks):
    """(t,angle),(t,angle).. with soft turns in between"""
    def f(t):
        if t<=ks[0][0]:return ks[0][1]
        for(a,x),(b,y) in zip(ks,ks[1:]):
            if t<b:return x+(y-x)*ease((t-a)/(b-a))
        return ks[-1][1]
    return f
def swings(*ts):
    def f(t):
        for q in ts:
            if 0<=t-q<.3:return (t-q)/.3
        return -1
    return f
# ---- the friend's world, read only: what stands where (for lamps that go out and for reflections)
_w=None
def world():
    global _w
    if _w is None:
        S=os.environ.get('CAVE_WORK',D+'work/');_w=pickle.load(open(S+'names.pkl','rb')),np.load(S+'g.npy',mmap_mode='r')
    return _w
def state(x,y,z):n,g=world();return n[int(g[int(y)+64,int(z)+208,int(x)+176])].replace('minecraft:','')
OFF={'sea_lantern':'dark_prismarine','lantern':'iron_chain','soul_lantern':'iron_chain','fire':'air','light':'air','torch':'air','wall_torch':'air','shroomlight':'brown_mushroom_block','glowstone':'sandstone','end_rod':'air','ochre_froglight':'sandstone','verdant_froglight':'prismarine','pearlescent_froglight':'sandstone','beacon':'glass'}
def lamps(x0,x1,y0,y1,z0,z1,keep=()):
    """every lamp in the box: (x,y,z,as it is,the same switched off)"""
    n,g=world();a=np.asarray(g[y0+64:y1+65,z0+208:z1+209,x0+176:x1+177]);o=[]
    for i in np.unique(a):
        q=n[i].replace('minecraft:','');k=q.split('[')[0]
        if k in keep:continue
        off=q.replace('lit=true','lit=false') if 'lit=true' in q and k not in('light',) else k.replace('_lantern','_chain')+'[axis=y]' if k.endswith('copper_lantern') else OFF.get(k)
        if off is None:continue
        for y,z,x in np.argwhere(a==i):o.append((x+x0,y+y0,z+z0,q,off))
    return o
