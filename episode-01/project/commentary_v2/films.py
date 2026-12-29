# the friend's films for the long cut -> shots/F_R2 F_H2 .key .pup + the command lists. Living room: F_L of the first cut is used again.
#   ../film.sh 1920 1080 _f2 NW     45 s of building the restaurant
#   ../film.sh 1920 1080 _h2 NW     the finished living room, 12 s
import sys,os;P_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,P_+'/../opening')
from pup import *
U=lambda v:np.asarray(v,float)/np.linalg.norm(v);sm=lambda a:np.clip(a,0,1)**2*(3-2*np.clip(a,0,1))
def curve(K,t):
    for (a,u),(b,v) in zip(K,K[1:]):
        if t<=b:k=sm((t-a)/(b-a));return np.asarray(u,float)*(1-k)+np.asarray(v,float)*k
    return np.asarray(K[-1][1],float)
w=lambda n,s:open(S+'shots/'+n,'w').write(s)
w('F_H2.key','0 79.7 51.45 -55.5 -43 12\n12.2 80.75 51.55 -54.45 -41.5 10\n')
# he stands with his front to us (hair: his face is on the back of his head): arm out on "living room" (4.3 s), a plain "No." at 9.6 s
P=(81.71,48.06,-50.31);B=166;rest=U((-.05,-1,.05));R=[]
for f in range(360):
    t=f/30;arm=U(curve([(0,rest),(4.2,rest),(4.6,U((-1,.25,.35))),(6.0,U((-1,.12,.2))),(6.5,rest)],t)+1e-6);x,y=ang(arm);no=sm((t-9.5)/.15)*sm((10.9-t)/.3)
    hy=curve([(0,(0,)),(2.4,(5,)),(3.4,(8,)),(4.1,(4,)),(4.5,(-16,)),(5.8,(-12,)),(6.5,(3,)),(8.6,(-3,)),(9.4,(0,))],t)[0]+18*no*np.sin(2*np.pi*1.7*(t-9.5));pt=curve([(0,(2,)),(4.0,(0,)),(4.4,(-8,)),(4.9,(2,)),(6.5,(4,)),(8.4,(4,)),(9.0,(-5,)),(9.4,(0,))],t)[0]
    R.append(row(f,0,P,B,B+hy,pt,arms=[x,y,0,.05,0,-.05],skin=6))
w('F_H2.pup','\n'.join(SK+R));C='rd\t12\npack\tComplementaryUnbound_r5.10.1.zip\n'
w('cmd_NW_f2.txt',C+'shot\tpre_a1\t11.6\t51.95\t-29.3\t57\t9\t60\t20\t6000\nactor\t-17\t16\t47\t62\t-38\t-4\t3\t42\t../../../toolkit/skin/friend.png\twide\tF_R2\npath\tF_R2\t30\t1350\t30\t60\t6000\nquit\n')
w('cmd_NW_h2.txt',C+'pup\tF_H2\t150\nshot\tpre_h2\t80.4\t51.5\t-54.8\t-42\t10.8\t66\t20\t6000\npup\tF_H2\npath\tF_H2\t30\t360\t30\t66\t6000\nquit\n')
