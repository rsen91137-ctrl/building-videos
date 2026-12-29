import sys;sys.path.insert(0,__import__('os').path.abspath(__file__+'/../../opening'))
from pup import *
FPS=30;sm=lambda a:np.clip(a,0,1)**2*(3-2*np.clip(a,0,1));L=lambda a,b,t:a+(b-a)*t
U=lambda v:np.asarray(v,float)/np.linalg.norm(v)
REST,CHIN,AHA,SHOW=U((-.03,-1,.05)),U((6.5,-.5,8)),U((-.45,1,.3)),U((-.5,.12,1))
def curve(K,t):
    if t<=K[0][0]:return np.asarray(K[0][1],float)
    for (a,u),(b,v) in zip(K,K[1:]):
        if t<=b:return L(np.asarray(u,float),np.asarray(v,float),sm((t-a)/(b-a)))
    return np.asarray(K[-1][1],float)
BLK=(-4516,73,-3965);P0=np.array([-4515.5,71.,-3964.5]);YW=60;a=np.radians(YW);D=np.array([-np.sin(a),np.cos(a)]);R_=np.array([-np.cos(a),-np.sin(a)]);F0=YW+180
HA,HB,HC=4.1,.95,1.25;IDEA,TOOL=2.72,3.28
def rowat(f,t,part):
    e=0
    if part=='A':
        q=np.clip(t/.5,0,1);e=1+2.2*(q-1)**3+1.2*(q-1)**2 if q<1 else 1
        arm=curve([(0,REST),(.32,REST),(.62,CHIN),(IDEA-.05,CHIN),(IDEA+.12,AHA),(TOOL-.02,AHA),(TOOL+.16,SHOW),(TOOL+.42,SHOW),(TOOL+.62,(-.1,1,-.45)),(TOOL+.75,(.12,-.45,1))],t)
        hy=curve([(0,(10,)),(.6,(-4,)),(1.2,(-12,)),(1.9,(14,)),(2.55,(10,)),(IDEA+.1,(0,)),(TOOL,(0,))],t)[0]
        pt=curve([(0,(0,)),(.6,(9,)),(1.3,(7,)),(2.0,(8,)),(IDEA-.05,(10,)),(IDEA+.12,(-24,)),(TOOL-.05,(-20,)),(TOOL+.15,(2,)),(TOOL+.6,(-6,)),(TOOL+.75,(12,))],t)[0]
        ro=curve([(0,(.12,)),(.6,(.10,)),(1.3,(.13,)),(2.1,(-.08,)),(IDEA-.05,(-.06,)),(IDEA+.1,(0,)),(9,(0,))],t)[0]
        by=curve([(0,(12,)),(TOOL+.3,(12,)),(TOOL+.6,(30,)),(TOOL+.75,(-14,))],t)[0]
        lunge=curve([(0,(0,)),(TOOL+.55,(0,)),(TOOL+.78,(.45,))],t)[0];item='minecraft:iron_pickaxe' if t>=TOOL else '-';hop=.16*np.sin(np.pi*np.clip((t-IDEA)/.26,0,1))
    else:
        T=HB if part=='B' else HC;h=T-.12
        w,s=((-.15,1,-.45),(.1,-.5,1)) if part=='B' else ((-.95,.75,.05),(1.0,-.45,.75))
        arm=curve([(0,(-.12,-.25,1)),(.14,SHOW),(h-.32,SHOW),(h-.14,w),(h,s),(T,s)],t)
        hy=curve([(0,(0,)),(h-.3,(6 if part=='B' else -8,)),(h,(0,))],t)[0];pt=curve([(0,(6,)),(.15,(0,)),(h-.14,(-6,)),(h,(10,))],t)[0]
        ro=curve([(0,(0,)),(.2,(-.1 if part=='B' else .1,)),(h-.2,(-.06,)),(h,(0,))],t)[0];by=curve([(0,(12,)),(h-.32,(12,)),(h-.14,(34,)),(h,(-18,))],t)[0]
        lunge=curve([(0,(0,)),(h-.18,(0,)),(h+.04,(.45,))],t)[0];e=1;item='minecraft:iron_'+('axe' if part=='B' else 'sword');hop=.05*np.sin(np.pi*np.clip(t/.2,0,1))
    p=P0.copy();p[1]+=hop-(1-e)*1.55;off=-R_*(1-e)*.35-D*lunge;p[0]+=off[0];p[2]+=off[1]
    x,y=ang(arm);return row(f,0,p,F0+by,F0+14+hy,pt,arms=[x,y,0,.05,0,-.06],roll=ro,skin=0,item=item),p
rows,keys,head=[],[],[]
def cam(z,dx=0):return (P0[0]-D[0]*z+R_[0]*(.75+dx),P0[1]+1.75,P0[2]-D[1]*z+R_[1]*(.75+dx))
f=0
for part,T in(('A',HA),('B',HB),('C',HC)):
    for k in range(int(round(T*FPS))):
        t=k/FPS;r,p=rowat(f,t,part);rows.append(r);u=t/T
        z,dx,pi=(L(2.95,2.65,u),0,-8) if part=='A' else (L(2.35,2.25,sm(u)),-.12,-5) if part=='B' else (L(2.1,1.95,sm(u)),-.2,-4)
        c=cam(z,dx);keys.append((f/FPS,*c,YW,pi,55));head.append((f,part,t,*p));f+=1
rows.append(f'{int(IDEA*FPS)} s {BLK[0]} {BLK[1]} {BLK[2]} redstone_lamp[lit=true]');rows.append(f'{int(TOOL*FPS)} s {BLK[0]} {BLK[1]} {BLK[2]} air')
open(S+'shots/host.pup','w').write('\n'.join(SK+rows));open(S+'shots/host.key','w').write('\n'.join(' '.join(f'{v:.4f}' for v in k) for k in keys))
import pickle;pickle.dump((head,keys,(HA,HB,HC,IDEA,TOOL)),open(S+'opening/data/host.pkl','wb'));print(f,'frames')
C='rd\t12\n'
for n,fr in enumerate((6,40,int(IDEA*30)+6,int(TOOL*30)+9,int(TOOL*30)+20,123+12,123+28,151+14,151+36)):k=keys[min(fr,len(keys)-1)];C+=f'pup\thost\t{fr}\nshot\tho{n}\t'+'\t'.join(f'{v:.3f}' for v in k[1:6])+'\t55\t14\t2300\n'
open(S+'shots/cmd_host.txt','w').write(C)
