# The man whose house it was: three cutaways, filmed in a plains village (world TV, a copy of a plain world with `place structure minecraft:village_plains`)
#   python3 inserts/owner.py [name ...]   -> shots/O1.pup O1.key ... + shots/cmd_TV_o.txt ;  ../film.sh 1920 1080 _o TV
# O1 the corner is gone, he looks at us · O2 the house comes down behind him · O3 at night the bed goes too
import sys,os,numpy as np;P_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,P_+'/../opening')
from pup import *
X0,Z0,X1,Z1=-4375,-3992,-4371,-3988;Y=111;sm=lambda a:float(np.clip(a,0,1)**2*(3-2*np.clip(a,0,1)))
def yaw(a,b):return float(np.degrees(np.arctan2(-(b[0]-a[0]),b[2]-a[2])))
def house(stub=False):
    """the same house as in the recording: white walls, stone foot, stripped corners. The corner next to the camera is already gone"""
    R=[]
    for y in(112,113,114):
        for x in range(X0,X1+1):
            for z in range(Z0,Z1+1):
                c=x in(X0,X1) and z in(Z0,Z1);e=x in(X0,X1) or z in(Z0,Z1)
                if not e or c or (x==X0 and z==-3990) or (y==113 and (x==-4373 or (x==X1 and z==-3990))):continue
                R.append(f's {x} {y} {z} white_terracotta')
    for x in range(X0,X1+1):
        for z in range(Z0,Z1+1):
            if (x in(X0,X1))!=(z in(Z0,Z1)):R.append(f's {x} {Y} {z} {"mossy_cobblestone" if (x*3+z*5)%4 else "cobblestone"}')
    R+=[f's {X1} {y} {Z1} air' for y in range(Y+(1 if stub else 0),Y+4)]                    # the last log of the corner is only taken later
    for x in range(-4377,-4361):                                                        # nothing tall between him and the camera
        for z in range(-3990,-3977):
            if not(X0<=x<=X1 and Z0<=z<=Z1):R+=[f's {x} {Y+1} {z} air']+([f's {x} {Y} {z} air'] if (x*7+z*3)%3 or (x>-4372 and z<-3981) else [])
    return R
def vil(f,i,p,b,h,pt=0,hurt=0,sleep=False):return f'{f} m {i} villager:none:plains{":sleep" if sleep else ""} {p[0]:.4f} {p[1]:.4f} {p[2]:.4f} {b:.2f} {h:.2f} {pt:.2f} {hurt:.2f}'
def cam(n,K):open(S+f'shots/{n}.key','w').write('\n'.join(f'{f/30:.4f} '+' '.join(f'{v:.4f}' for v in k) for f,k in enumerate(K))+'\n')
def pup(n,R):open(S+f'shots/{n}.pup','w').write('\n'.join(SK+R)+'\n')
def turn(t,K):
    for (a,u),(b,v) in zip(K,K[1:]):
        if t<=b:return u+(v-u)*sm((t-a)/(b-a)) if t>a else u
    return K[-1][1]
C=(-4363.6,112.75,-3983.2);V=(-4369.8,111.,-3985.3);AT=yaw(V,C)
# --- 1: he looks at the hole, then at us; the camera jumps at his face
def o1(N=135):
    R=['0 '+r for r in house(True)];K=[]
    for f in range(N):
        t=f/30;h=turn(t,[(0,162),(1.15,162),(1.55,AT)]);b=turn(t,[(0,150),(1.2,150),(1.75,AT-8)]);R.append(vil(f,1,V,b,h,turn(t,[(0,-14),(.5,-14),(.9,12),(1.1,12),(1.5,2)])))
        z=turn(t,[(0,0),(2.05,0),(2.24,1)]);K.append((*C,(yaw(C,V)+7.5)*(1-z)+yaw(C,V)*z,-4*(1-z)+.6*z,56*(1-z)+17*z))
    pup('O1',R);cam('O1',K)
# --- the fall: every block of the house drops from where it is, the lowest first, and lies where it lands
def blocks():
    L=[]
    for x in range(X0-1,X1+2):
        for z in range(Z0-1,Z1+2):
            for y in range(Y,Y+7):
                e=x in(X0,X1) or z in(Z0,Z1) if X0<=x<=X1 and Z0<=z<=Z1 else False
                if y<Y+4 and not e:continue
                if y<Y+4 and x==X1 and z==Z1:continue
                r=max(abs(x+4373),abs(z+3990))                                              # the roof is a pyramid: stairs outside, planks on their inside
                if y>=Y+4 and r not in((3,2) if y==Y+4 else (2,1) if y==Y+5 else (1,0)):continue
                if y==Y and not e:continue
                L.append((x,y,z))
    return L
def fall(seed=3):
    """per block: start, delay, horizontal way, landing height, landing time. A third of them bursts instead of lying around"""
    rg=np.random.default_rng(seed);H={};out=[]
    for x,y,z in sorted(blocks(),key=lambda b:b[1]+rg.random()*.6):
        c=(x+4372.5+.0,z+3989.5);d=np.array(c)/max(1,np.hypot(*c));k=(y-Y)/6;v=d*rg.uniform(.1,1.5)*(.3+k)+rg.normal(0,.35,2)
        ex,ez=x+.5+v[0],z+.5+v[1]
        if ez>-3986.6 and ex<-4368.2:ez=-3986.7-rg.random()*.5                               # not on top of him
        gone=rg.random()<(.42 if y>Y else .1) or (-4374.2<ex<-4370.6 and -3992.<ez<-3989.2);q=(round(ex),round(ez));g=(Y+1 if X0<ex<X1+1 and Z0<ez<Z1+1 else Y)
        h=H.get(q,0);lh=g+h*.86
        if y==Y:ex,ez,lh=x+.5,z+.5,Y;gone=rg.random()<.35                                     # the foot of the wall mostly stays
        if not gone:H[q]=h+1
        lh=min(lh,y);dl=.02+.42*k**.7+rg.random()*.10;T=np.sqrt(2*max(0,y-lh)/21)
        out.append(dict(p=(x,y,z),d=dl,e=(ex,lh,ez),T=T,gone=gone))
    return out
def loose(f,t,F):
    R=[]
    for i,b in enumerate(F):
        u=t-b['d'];x,y,z=b['p']
        if u<=0:q=(x+.5,y,z+.5)
        else:
            w=1. if b['T']<.02 else min(1,u/b['T']);bo=max(0,u-b['T']);hop=.10*abs(np.sin(np.pi*bo/.16))*np.exp(-bo/.07) if b['T']>.1 else 0
            if b['gone'] and w>=1:continue
            q=(x+.5+(b['e'][0]-x-.5)*w,max(b['e'][1],y-.5*21*min(u,b['T'])**2)+hop,z+.5+(b['e'][2]-z-.5)*w)
        R.append(f'{f} k {i} {q[0]:.4f} {q[1]:.4f} {q[2]:.4f} @{x},{y},{z}')
    return R
def clear(f):
    R=[f'{f} s {x} {y} {z} air' for x in range(X0-1,X1+2) for z in range(Z0-1,Z1+2) for y in range(Y+6,Y-1,-1) if not(X0<x<X1 and Z0<z<Z1 and y==Y) and not(y==Y+1 and z==-3991 and x in(-4373,-4372))]
    return R
def bed(f,on=True):
    a,b=('orange_bed[facing=west,part=head]','orange_bed[facing=west,part=foot]') if on else ('air','air');return [f'{f} s -4373 {Y+1} -3991 {a}',f'{f} s -4372 {Y+1} -3991 {b}']
def o2(N=165,T0=27):
    F=fall();R=['0 '+r for r in house()]+bed(0);K=[];c=(-4362.6,112.9,-3982.8);v=(-4369.6,111.,-3985.2);a=yaw(v,c)
    for f in range(N):
        t=f/30;d=(f-T0)/30
        if f>=T0:R+=loose(f,d-1/30,F)
        if f==T0+1:R+=clear(f)
        if f>T0:
            for i,b in enumerate(F):                                                         # dust where something lands
                if (f-T0-1)==int((b['d']+b['T'])*30)+1 and i%2==0:R.append(f'{f} p {"campfire_cosy_smoke" if i%8==0 else "poof"} {b["e"][0]:.2f} {b["e"][1]+.5:.2f} {b["e"][2]:.2f} 2 .35 .03')
        h=turn(t,[(0,a),(2.45,a),(2.8,a+118),(3.45,a+118),(3.85,a)]);R.append(vil(f,1,v,turn(t,[(0,a-6),(2.5,a-6),(2.95,a+40),(3.45,a+40),(3.9,a-6)]),h,turn(t,[(0,1),(2.5,1),(2.9,14),(3.4,14),(3.8,3)])))
        K.append((*c,yaw(c,v)+8.5,-3.6,58))
    pup('O2',R);cam('O2',K)
# --- 3: night. No house, but he still has a bed: it stands on the grass now. I come by.
def o3(N=165):
    F=fall();R=['0 '+r for r in house()]+loose(0,9,F)+clear(1);K=[];by=-3984;c=(-4363.9,112.75,-3980.9)
    R+=[f'1 s -4373 {Y+1} -3991 air',f'1 s -4372 {Y+1} -3991 air']+[f'2 s {x} {Y} {z} air' for x in range(-4370,-4363) for z in range(-3988,-3981)]
    R+=[f'3 s -4368 {Y} {by} orange_bed[facing=east,part=foot]',f'3 s -4367 {Y} {by} orange_bed[facing=east,part=head]',f'3 s -4370 {Y} -3985 torch',f'3 s -4365 {Y} -3983 lantern']
    me=(-4367.15,-3985.45);C0=yaw((me[0],0,me[1]),c)
    for f in range(N):
        t=(f-12)/30;R+=loose(f,9,F) if f else []
        taken=t>=1.75;y=Y+.5625 if not taken else max(Y+0.,Y+.5625-.5*22*(t-1.75)**2);R.append(vil(f,1,(-4368.0,y,by+.5),180,180,0,.6*(1-(t-1.95)/.35) if 1.95<t<2.3 else 0,True))
        if f==12+53:R+=[f'{f} s -4368 {Y} {by} air',f'{f} s -4367 {Y} {by} air',f'{f} p poof -4367.0 {Y+.5} {by+.5} 8 .45 .02']
        # me: crouching in from the right, a look around, the bed, a look at us, and off at a run
        x=turn(t,[(-.4,-4364.1),(1.2,me[0]),(2.65,me[0]),(3.35,-4363.2)]);z=turn(t,[(-.4,-3988.3),(1.2,me[1]),(2.65,me[1]),(3.35,-3989.6)]);mv=t<1.15 or t>2.7
        b=turn(t,[(-.4,48),(.95,48),(1.3,4),(2.45,4),(2.75,-135)]);hd=turn(t,[(-.4,40),(.6,40),(.8,70),(1.05,70),(1.3,8),(1.9,8),(2.06,C0),(2.45,C0),(2.7,-135)]);pt=turn(t,[(0,8),(1.0,8),(1.3,32),(1.9,32),(2.06,2)])
        sw=(t-1.6)/.27 if 1.6<=t<1.87 else -1;R.append(row(f,0,(x,Y+0.,z),b,hd,pt,crouch=1 if t<2.6 else 0,swing=sw,walk=(.45 if t<2 else 1.) if mv else 0,skin=5,item='minecraft:orange_bed' if taken else '-'))
        K.append((*c,yaw(c,(-4367.6,0,-3985.1)),9.5,50))
    pup('O3',R);cam('O3',K)
if __name__=='__main__':
    n=sys.argv[1:] or ['O1','O2','O3'];TM={'O1':3200,'O2':3200,'O3':15200};L={'O1':135,'O2':165,'O3':165};c='rd\t10\npack\tComplementaryUnbound_r5.10.1.zip\n'
    for q in n:
        {'O1':o1,'O2':o2,'O3':o3}[q]();k=open(S+f'shots/{q}.key').readline().split()[1:];c+=f'cmd\tkill @e[type=!player]\npup\t{q}\t0\nshot\tpre_{q}\t'+'\t'.join(k[:5])+f'\t{int(float(k[5]))}\t30\t{TM[q]}\npup\t{q}\npath\t{q}\t30\t{L[q]}\t2\t{int(float(k[5]))}\t{TM[q]}\n'
    open(S+'shots/cmd_TV_o.txt','w').write(c+'quit\n');print(len(blocks()),'blocks,',sum(not b['gone'] for b in fall()),'stay')
