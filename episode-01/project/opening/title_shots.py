# two halves for the title card: ME in the hole he dug (world VC), the friend in his living room (world NW). args: stills|film
from sofa_shots import *
N=72
def put_cam(pos,look,frac,fov):
    y,p=aim(pos,look);return y+np.degrees(np.arctan((0.5-frac)*2*np.tan(np.radians(fov/2))*16/9)),p     # subject at frac of the width
def wave(i,a,b):return ((i-a)%7)/7 if a<=i<b else -1
base=[l.strip() for l in open(S+'shots/c3.pup') if l.startswith('0 s ')]
R,K=list(base),[]
for i in range(N):
    p=(452.75,64.,346.55);y=4;R.append(row(i,0,p,y+10,y+4*np.sin(i*.12),-3+2*np.sin(i*.09),swing=wave(i,14,35),skin=5,item='minecraft:iron_pickaxe')+' minecraft:torch')
    c=mix((453.55,65.15,349.35),(453.45,65.2,349.0),i/(N-1));yw,pi=put_cam(c,(p[0],p[1]+1.25,p[2]),.27,52);K.append((i/30,*c,yw,pi,52))
open(S+'shots/tL.pup','w').write('\n'.join(SK+R));open(S+'shots/tL.key','w').write('\n'.join(' '.join(f'{v:.4f}' for v in k) for k in K));KL=K
R,K=[],[]
for i in range(N):
    p=(82.9,47.5,-52.3);c=mix((84.6,48.75,-49.85),(84.45,48.8,-50.1),i/(N-1));yw,pi=put_cam(c,(p[0],p[1]+1.25,p[2]),.73,52)
    f=aim((p[0],0,p[2]),(c[0],0,c[2]))[0]+180;cr=1 if 24<=i<28 or 32<=i<36 else 0
    R.append(row(i,0,p,f-8,f+4*np.sin(i*.12+1),4,crouch=cr,swing=wave(i,18,32),skin=6));K.append((i/30,*c,yw,pi,52))
open(S+'shots/tR.pup','w').write('\n'.join(SK+R));open(S+'shots/tR.key','w').write('\n'.join(' '.join(f'{v:.4f}' for v in k) for k in K))
st=sys.argv[1]=='stills'
for n,k,w,t in(('tL',KL,'VC',4149),('tR',K,'NW',6000)):
    c=f'pup\t{n}\t20\nshot\tq_{n}\t'+'\t'.join(f'{v:.3f}' for v in k[20][1:6])+f'\t52\t14\t{t}\n' if st else f'pup\t{n}\npath\t{n}\t30\t{N}\t40\t52\t{t}\n';f=S+f'shots/cmd_{w}'+('_t' if st else '')+'.txt'
    if w=='NW':old=open(f).read().replace('quit\n','');open(f,'w').write(old+c+'quit\n')
    else:open(f,'w').write('rd\t12\n'+c+'quit\n')
