# Cutaways in the friend's world: python3 inserts/me.py -> shots/G1 N1 C1 .pup .key + shots/cmd_NW_i.txt ;  ../film.sh 1920 1080 _i NW
# G1 in front of a green screen, "That's quite big." · N1 three times no, the last one from above · C1 the man whose house it was, on the friend's sofa · bath: one picture of the bathroom window
import sys,os,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from owner import *
U=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def mixv(K,t):
    for (a,u),(b,v) in zip(K,K[1:]):
        if t<=b:k=sm((t-a)/(b-a)) if t>a else 0;return np.asarray(u,float)*(1-k)+np.asarray(v,float)*k
    return np.asarray(K[-1][1],float)
R0,L0=U((-.08,-1,.06)),U((.08,-1,.06));SOFA=(83.33,47.5,-52.68)
def g1(N=100):
    P=(60.5,200.,-60.5);R=[f'0 s {x} {y} {int(P[2]+5.5)} lime_concrete' for x in range(50,72) for y in range(196,206)];K=[];me=(P[0]-.16,P[1],P[2]+2.6)
    for f in range(N):
        t=f/30;up=1-sm((t-1.0)/.22);r=U(mixv([(0,(.42,.42,1)),(1.0,(.42,.42,1)),(1.22,(-.25,-.55,.8)),(1.5,R0)],t)+1e-6);l=U(mixv([(0,(.55,-.35,.9)),(1.0,(.55,-.35,.9)),(1.3,L0)],t)+1e-6)
        h=turn(t,[(0,38),(.45,38),(.8,30),(1.1,30),(1.36,0)]);pt=turn(t,[(0,-15),(.45,-15),(.8,-20),(1.1,-20),(1.36,1),(1.75,1),(1.95,7),(2.2,1)]);x,y=ang(r);x2,y2=ang(l)
        R.append(row(f,0,me,180+turn(t,[(0,24),(1.1,24),(1.4,6)]),180+h,pt,arms=[x,y,0,x2,y2,0],skin=5,item='minecraft:spyglass'));K.append((P[0],P[1]+1.42,P[2],0,0,33))
    pup('G1',R);cam('G1',K)
def n1(N=125):
    R=[];K=[];C1=(83.95,49.35,-50.55);B=yaw(SOFA,C1)
    for f in range(N):
        t=f/30;q=2*np.pi*t
        if t<1.0:hd,pt,r,l=B+13*np.sin(q*1.1)*sm(t/.3),2,R0,L0;k=(*C1,yaw(C1,SOFA),5.5,40)
        elif t<1.9:u=t-1;hd,pt,r,l=B+20*np.sin(q*2.3),-2,U((-.02,.55,.62)),U((.02,.55,.62));c=(83.72,49.2,-51.35);k=(*c,yaw(c,SOFA),2.5,40)
        else:
            u=min(1,(t-1.9)/1.5);e=1-(1-u)**2.2;hd,pt=B,-52;s=.10*np.sin(q*4)*(1-u);r,l=U((-.75+s,.9,.55)),U((.75+s,.9,.55));c=np.array((83.62,51.0,-51.15))*(1-e)+np.array((83.85,53.1,-50.0))*e;d=np.hypot(c[0]-SOFA[0],c[2]-SOFA[2]);k=(*c,yaw(c,SOFA),float(np.degrees(np.arctan2(c[1]-48.75,d))),50)
        x,y=ang(r);x2,y2=ang(l);R.append(row(f,0,SOFA,B,hd,pt,crouch=1 if t>=1.9 else 0,arms=[x,y,0,x2,y2,0],skin=5));K.append(k)
    pup('N1',R);cam('N1',K)
def c1(N=165):
    R=[];K=[];A_,B_=(84.15,49.25,-49.7),(83.75,48.95,-50.6);T=(83.12,0,-52.3)
    for f in range(N):
        u=sm(f/30/5.4);c=tuple(np.array(A_)*(1-u)+np.array(B_)*u);R.append(vil(f,1,(82.0,47.52,-52.15),180,180,0,0,True));K.append((*c,yaw(c,T),27+3*u,50))
    pup('C1',R);cam('C1',K)
if __name__=='__main__':
    g1();n1();c1();c='rd\t12\npack\tComplementaryUnbound_r5.10.1.zip\n'
    for q,n,tm in(('N1',125,6000),('C1',165,6000)):
        k=open(S+f'shots/{q}.key').readline().split()[1:];c+=f'pup\t{q}\t0\nshot\tpre_{q}\t'+'\t'.join(k[:5])+f'\t{int(float(k[5]))}\t40\t{tm}\npup\t{q}\npath\t{q}\t30\t{n}\t4\t{int(float(k[5]))}\t{tm}\n'
    c+='pup\toff\nshot\tbath\t51.9\t40.9\t50.6\t-128\t8\t60\t60\t6000\npack\toff\nrd\t4\npup\tG1\t0\nshot\tpre_G1\t60.5\t201.42\t-60.5\t0\t0\t33\t10\t6000\npup\tG1\npath\tG1\t30\t100\t2\t33\t6000\n'
    open(S+'shots/cmd_NW_i.txt','w').write(c+'quit\n')
