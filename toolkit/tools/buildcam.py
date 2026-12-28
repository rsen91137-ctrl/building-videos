# camera spots for the build scene: lots of unobstructed walkable floor close by, furniture in view, portrait frame
import region;import sys,numpy as np,pickle
O=sys.argv[1];x0,x1,y0,y1,z0,z1=map(int,sys.argv[2:8]);fov=float(sys.argv[8]);pitch=float(sys.argv[9]);fl=int(sys.argv[10])
OC=np.load(O+'/occ2.npy',mmap_mode='r');secs,names,_=pickle.load(open(O+'/world.pkl','rb'));g=np.load(O+'/g.npy');b=np.array([n[10:].split('[')[0] for n in names]);RX,RZ,RY=region.load(O);X0,Y0,Z0=RX,RY,RZ
nat=set("stone sandstone tuff diorite andesite granite sand bedrock deepslate water gravel dirt smooth_basalt calcite coal_ore iron_ore copper_ore gold_ore air cave_air light structure_void kelp kelp_plant seagrass".split())
def sol(p):c=np.floor((p-np.array([X0,Y0,Z0]))*2).astype(int);return OC[c[...,1],c[...,2],c[...,0]]
OC=np.array(OC[2*(y0-6-Y0):2*(y1+6-Y0),2*(z0-8-Z0):2*(z1+8-Z0),2*(x0-8-X0):2*(x1+8-X0)]);X0,Y0,Z0=x0-8,y0-6,z0-8
gg=np.load(O+'/g.npy')
cells=[]
for z in range(z0,z1+1):
    for x in range(x0,x1+1):
        s=lambda y:b[gg[y-RY,z-RZ,x-RX]]
        q=np.array([[x+.25+.5*i,fl+.25+.5*k,z+.25+.5*j] for i in(0,1) for j in(0,1) for k in range(1,4)])
        if s(fl-1) in nat-{'air','water','light','structure_void','cave_air'} and not sol(q).any():cells.append((x+.5,fl,z+.5))
C=np.array(cells,float);
F=np.array([(x+.5,y+.5,z+.5) for y in range(y0,y1) for z in range(z0,z1+1) for x in range(x0,x1+1) if b[gg[y-RY,z-RZ,x-RX]] not in nat],float)
def vis(c,T):
    d=T-c;n=32;f=np.linspace(.03,.95,n)[None,:,None];return ~sol(c+d[:,None]*f).any(1)
res=[];hv=np.degrees(np.arctan(np.tan(np.radians(fov/2))*960/1080))
for cy in np.arange(fl+2.2,fl+4.3,.5):
    for cz in np.arange(z0+.5,z1,1.):
        for cx in np.arange(x0+.5,x1,1.):
            c=np.array([cx,cy,cz]);bub=np.array([[i,j,k] for i in(-.4,.4) for j in(-.4,.4) for k in(-.4,.4)])
            if sol(c+bub).any():continue
            d=C-c;h=np.hypot(d[:,0],d[:,2]);m=(h>3.8)&(h<10.5);K=C[m]
            if len(K)<12:continue
            v=vis(c,K+[0,1.5,0])&vis(c,K+[0,.8,0]);K=K[v]
            if len(K)<10:continue
            e=F-c;fh=np.hypot(e[:,0],e[:,2]);fm=(fh>2)&(fh<14);yF=np.degrees(np.arctan2(-e[fm,0],e[fm,2]));yK=np.degrees(np.arctan2(-(K-c)[:,0],(K-c)[:,2]));dk=np.hypot(*(K-c)[:,[0,2]].T)
            for yw in range(-180,180,15):
                a=np.abs((yK-yw+180)%360-180);s=a<hv-7
                if s.sum()<10:continue
                nf=(np.abs((yF-yw+180)%360-180)<hv).sum();ang=((yK[s]-yw+180)%360-180);res.append((s.sum()+.05*nf+.5*ang.std()+1.5*dk[s].std(),cx,cy,cz,yw,int(s.sum()),int(nf),ang.std(),dk[s].mean()))
res.sort(reverse=True);out=[]
for r in res:
    if all(np.hypot(r[1]-o[1],r[3]-o[3])>2.5 or abs((r[4]-o[4]+180)%360-180)>40 for o in out):out.append(r)
    if len(out)==8:break
print(len(C),'floor cells')
for r in out:print('score %.0f cam (%.1f,%.1f,%.1f) yaw %d  floor %d furniture %d spread %.0f dist %.1f'%r)
