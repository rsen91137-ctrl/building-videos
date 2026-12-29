# the two little people in the corners: one long performance, timed to the lines. Vanilla models only; writes shots/AV.pup + key
import sys;sys.path.insert(0,__import__('os').path.abspath(__file__+'/../../commentary'))
from tm import *;from pup import *
U=lambda v:np.asarray(v,float)/np.linalg.norm(v);sm=lambda a:np.clip(a,0,1)**2*(3-2*np.clip(a,0,1));TT=lambda f:f/FPS
P=(60.5,200.,-60.5);DZ=2.55;ME0=(P[0]+.62,P[1],P[2]+DZ);FR0=(P[0]-.62,P[1],P[2]+DZ)
rng=np.random.default_rng(7);N1=np.interp(np.arange(END),np.arange(0,END+40,17),rng.uniform(-1,1,len(np.arange(0,END+40,17))));N2=np.interp(np.arange(END),np.arange(0,END+60,23),rng.uniform(-1,1,len(np.arange(0,END+60,23))))
REST=(-.06,-1,.06)
# gestures of the right / left arm, in the model's own space (-x = its right hand, +z = forward). (start, end, right, left)
G={'me':[(.4,2.9,(-.35,-.2,1),None),(4.0,5.0,(-.8,.1,.6),(.8,.1,.6)),(5.2,6.2,(-.1,-.1,1),None),(7.8,8.8,(-.3,.9,.6),None),(8.9,10.4,(-.25,1.,.35),None),
(11.2,12.2,(-.9,.7,.3),(.9,.7,.3)),(14.9,16.1,(-.5,.2,1),None),(16.95,18.2,(-.35,.9,.4),None),(19.0,21.0,(-.15,.05,1),None),(22.9,23.9,(-.8,-.35,.6),(.8,-.35,.6)),
(26.85,28.5,(-.35,1.,.1),(.35,1.,.1)),(29.5,31.95,(-.7,.9,.1),(.7,.9,.1)),(33.9,36.3,(-.1,.05,1),None),(36.6,37.9,(-.8,-.1,.7),None),(40.2,41.4,(-.6,-.1,.9),(.6,-.1,.9)),
(41.7,43.3,(-.2,.7,.9),None),(49.2,50.6,(-.8,-.3,.6),(.8,-.3,.6)),(54.8,56.5,(-.6,-.1,.9),None),(58.1,59.3,(-.1,.15,1),None),(60.7,61.6,(-.8,.1,.7),None),(61.75,62.85,(-.8,.2,.7),(.8,.2,.7)),
(65.8,67.1,(-.7,-.3,.8),(.7,-.3,.8)),(68.7,70.0,(-.2,.9,.4),None),(72.9,73.9,(-.3,.9,.5),None),(75.1,76.1,(-.2,.1,1),None),(78.7,80.6,(-.12,.35,1),None),(82.4,83.8,(-.9,.05,.5),(.9,.05,.5)),
(84.1,85.4,(-.7,.1,.8),None),(85.7,87.4,(-.1,.1,1),None),(87.6,89.7,(-.9,.35,.3),(.9,.35,.3)),(92.3,93.8,(-.2,.85,.7),None)],
'fr':[(2.3,3.7,(-.1,.1,1),None),(12.4,14.5,(-.7,-.3,.7),(.7,-.3,.7)),(21.2,22.8,None,None),(24.0,25.1,(-.5,0,.9),None),(28.5,29.5,(-.8,-.35,.5),(.8,-.35,.5)),(31.0,32.2,(-.3,.95,.3),None),
(38.4,40.0,(-.1,-.1,1),None),(43.3,44.9,(-.35,.9,.4),None),(50.7,52.0,(-.9,.1,.4),(.9,.1,.4)),(56.65,57.85,(-.7,-.3,.7),(.7,-.3,.7)),(63.0,64.2,(-.1,.0,1),None),(64.5,65.7,(-.9,.3,.4),(.9,.3,.4)),
(67.1,68.3,(-.75,-.35,.6),(.75,-.35,.6)),(73.9,75.1,(-.35,.75,.5),None),(76.5,78.1,(-.6,0,.9),None),(80.7,82.3,(-.1,-.35,1),None),(90.0,91.0,(-.6,-.1,.8),None),(94.0,96.2,(-.9,.35,.35),None)]}
ITEM={'me':[(5.9,11.0,'iron_sword'),(14.7,17.9,'iron_sword'),(41.6,44.9,'torch'),(45.0,53.0,'iron_pickaxe'),(53.0,54.6,'cobblestone'),(54.6,57.9,'oak_door'),(58.0,60.4,'jungle_planks'),(60.5,64.8,'furnace'),(68.5,73.8,'iron_sword'),(75.0,78.4,'mutton'),(78.5,83.9,'cooked_mutton'),(84.0,85.5,'orange_bed')],
'fr':[(11.2,14.6,'iron_spear'),(43.0,45.9,'cut_sandstone'),(46.0,53.0,'oak_stairs'),(64.4,68.4,'candle'),(76.0,80.4,'white_wool'),(90.0,92.0,'lantern')]}
SW={'me':[45.2+.5*k for k in range(3)]+[46.75+.5*k for k in range(5)]+[49.0+.5*k for k in range(1)]+[50.75+.25*k for k in range(7)]+[8.25+.5*k for k in range(1)]+[53.0+.25*k for k in range(4)]+[54.95,58.4,59.4,60.6,61.8,72.2,72.5],'fr':[46.8,47.35,47.9,48.5,49.1,49.7,52.2,52.6,65.9,66.4,78.4,79.0]}
def env(t,a,b,r=.14):return float(sm((t-a+.05)/r)*sm((b-t)/(r*1.3)))
def person(w,i):
    t=TT(i);talk=0;last=None;other=False
    for L in LINES:
        if L[1]<=t<L[2]:
            if L[0]==w:talk=env(t,L[1],L[2],.1);last=L
            else:other=True
    sg=1 if w=='me' else -1
    q=t*2*np.pi;nod=talk*(5.5*np.sin(q*2.6+N1[i])+3*np.sin(q*4.1))                                      # chatter
    yaw=sg*13+N1[i]*5+ (sg*20 if other and not talk else 0)+talk*(-sg*8+5*np.sin(q*1.2));pitch=N2[i]*3+nod+(2 if other else 0)
    roll=talk*.05*np.sin(q*1.3)+N2[i]*.015;by=sg*16+N2[i]*4;hop=0;walk=0
    A={'r':np.array(U(REST)),'l':np.array(U((.06,-1,.06)))};amp=0
    for a,b,r,l in G[w]:
        e=env(t,a,b,.16)
        if e<=0:continue
        for k,v in(('r',r),('l',l)):
            if v is not None:A[k]=U(A[k]*(1-e)+U(np.array(v)+talk*.12*np.array([np.sin(q*2.3),np.cos(q*2.9),0]))*e+1e-6)
    sw=-1
    for s in SW[w]:
        if s-.05<=t<s+.2:sw=(t-s+.05)/.25
    if w=='me':
        if 26.8<t<32:                                                                                     # in the air: everything flails
            z=.8 if t<28.5 else 1.;A['r']=U((-.55-.35*np.sin(q*3.1),.8+.3*np.sin(q*2.7),.25+.5*np.sin(q*3.7)));A['l']=U((.55+.35*np.sin(q*2.8+1),.8+.3*np.sin(q*3.3),.25+.5*np.sin(q*3.0+2)));yaw=sg*8+25*np.sin(q*1.7)*z;pitch=-14+12*np.sin(q*2.1);walk=t*2.2
        if 62.9<t<64.3:yaw,pitch=sg*24,4                                                                  # looks at the friend's side
        if 64.6<t<67.1:yaw,pitch=sg*30,-10
        if 78.6<t<80.3:pitch+=9*abs(np.sin(q*2.))                                                         # chews
        if 91.0<t<94.0:yaw,pitch=sg*22,-24
        if 94.0<t:yaw,pitch=sg*26,-8+10*sm((t-95.2)/.5)
    else:
        if 21.1<t<23.0:                                                                                   # shows the head: a full turn on the spot
            u=sm((t-21.25)/.55)*180+sm((t-22.3)/.5)*180;by+=u;yaw+=u
        if 31.0<t<32.2:pass
        if 46.6<t<48.6:hop=.10*abs(np.sin(np.pi*(t-46.75)/.55))                                          # table, table, table
    # screen: me faces the camera (180), the friend's face sits on the back of his head, so his body looks away (0)
    base=180 if w=='me' else 0
    return dict(pos=(0,hop,0),body=base+(-by if w=='me' else -by),head=base+(-yaw),pitch=pitch if w=='me' else -pitch,arms=A,roll=roll,sw=sw,walk=walk)
def it(w,t):
    for a,b,n in ITEM[w]:
        if a<=t<b:return 'minecraft:'+n
    return '-'
def rows(i,k):
    o=[]
    for n,(w,p0,sk) in enumerate((('me',ME0,5),('fr',FR0,6))):
        d=person(w,i);x,y=ang(d['arms']['r']);x2,y2=ang(d['arms']['l'])
        if w=='fr' and 1:                                                                                # his body looks away from us: gestures forward would be hidden, so mirror them to our side
            r=np.array(d['arms']['r']);l=np.array(d['arms']['l']);back=not(21.35<TT(i)<22.6)
            if back:r[2]*=-1;l[2]*=-1
            x,y=ang(r);x2,y2=ang(l)
        o.append(row(k,n,(p0[0],p0[1]+d['pos'][1],p0[2]),d['body'],d['head'],d['pitch'],arms=[x,y,0,x2,y2,0] if d['sw']<0 else [x,y,0,x2,y2,0],swing=d['sw'],roll=d['roll'],walk=d['walk'],skin=sk,item=it(w,TT(i))))
    return o
if __name__=='__main__':
    wall=[f'0 s {x} {y} {int(P[2]+8.5)} lime_concrete' for x in range(50,72) for y in range(194,209)]
    C=f'{P[0]} {P[1]+1.17} {P[2]} 0 0';c='rd\t4\npack\toff\n'
    for n,sk in(('AM',' 5 '),('AF',' 6 ')):
        R=[]
        for i in range(END):
            r=rows(i,i)[0 if n=='AM' else 1].split();r[1]='0';r[2]=f'{P[0]:.4f}';R.append(' '.join(r))
        open(S+f'shots/{n}.pup','w').write('\n'.join(SK+wall+R));open(S+f'shots/{n}.key','w').write(f'0 {C}\n{END/30+1:.2f} {C}\n')
        c+=f'pup\t{n}\t0\nshot\tpre_{n}\t{P[0]}\t{P[1]+1.17}\t{P[2]}\t0\t0\t45\t8\t6000\npup\t{n}\npath\t{n}\t30\t{END}\t2\t45\t6000\n'
    open(S+'shots/cmd_NW_w.txt','w').write(c+'quit\n')
