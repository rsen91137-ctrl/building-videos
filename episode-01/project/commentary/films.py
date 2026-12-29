import sys;sys.path.insert(0,__import__('os').path.abspath(__file__+'/../../opening'))
from pup import *
U=lambda v:np.asarray(v,float)/np.linalg.norm(v)
sm=lambda a:np.clip(a,0,1)**2*(3-2*np.clip(a,0,1))
def curve(K,t):
    if t<=K[0][0]:return np.asarray(K[0][1],float)
    for (a,u),(b,v) in zip(K,K[1:]):
        if t<=b:return np.asarray(u,float)*(1-sm((t-a)/(b-a)))+np.asarray(v,float)*sm((t-a)/(b-a))
    return np.asarray(K[-1][1],float)
w=lambda n,s:open(S+'shots/'+n+'.key','w').write(s)
w('F_R','0 11.6 51.95 -29.3 57 9\n24 9.8 51.9 -28.4 57 9\n')
w('F_L','0 77.6 50.7 -57.6 -48 10\n15 78.3 50.4 -56.9 -43 10\n')
w('F_H','0 79.7 51.45 -55.5 -43 12\n6.5 80.75 51.55 -54.45 -41.5 10\n')
# hero: the friend in the finished living room, shows it with one arm; face = back of the head, so the body looks away
P=(81.71,48.06,-50.31);B=-14;rest=U((-.05,-1,.05));R=[]
for f in range(195):
    t=f/30                               # 0 = 93.0 s of the film
    arm=U(curve([(0,rest),(1.9,rest),(2.25,U((-1,.25,-.35))),(3.7,U((-1,.12,-.2))),(4.1,rest)],t));x,y=ang(arm)
    hy=curve([(0,(0,)),(.5,(6,)),(1.7,(4,)),(2.1,(-16,)),(3.3,(-12,)),(3.9,(3,))],t)[0];pt=curve([(0,(2,)),(1.6,(0,)),(2.0,(-8,)),(2.4,(2,)),(3.8,(4,))],t)[0]
    R.append(row(f,0,P,B,B+hy,pt,arms=[x,y,0,.05,0,-.05],skin=6))
open(S+'shots/F_H.pup','w').write('\n'.join(SK+R))
C='rd\t12\npack\tComplementaryUnbound_r5.10.1.zip\nshot\tpre_a1\t11.6\t51.95\t-29.3\t57\t9\t60\t20\t6000\nactor\t-17\t16\t47\t62\t-38\t-4\t4.5\t21.5\t../../../toolkit/skin/friend.png\twide\tF_R\npath\tF_R\t30\t705\t30\t60\t6000\n'
C+='shot\tpre_a2\t77.6\t50.7\t-57.6\t-48\t10\t66\t20\t6000\nactor\t73\t97\t46\t60\t-61\t-42\t0.3\t14\t../../../toolkit/skin/friend.png\twide\tF_L\npath\tF_L\t30\t450\t30\t66\t6000\n'
open(S+'shots/cmd_NW_f.txt','w').write(C+'pup\tF_H\t80\nshot\tpre_h\t80.4\t51.5\t-54.8\t-42\t10.8\t66\t20\t6000\npup\tF_H\npath\tF_H\t30\t195\t30\t66\t6000\nquit\n')
