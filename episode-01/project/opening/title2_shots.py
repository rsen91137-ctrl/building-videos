# the friend's half of the title card, second version: he stands with his front to us, so there is only hair ; after the VS his head goes round and there is the face. python3 opening/title2_shots.py ; ../film.sh 1920 1080 _t2 NW
from sofa_shots import *
def put_cam(pos,look,frac,fov):
    y,p=aim(pos,look);return y+np.degrees(np.arctan((0.5-frac)*2*np.tan(np.radians(fov/2))*16/9)),p     # subject at frac of the width
def wave(i,a,b):return ((i-a)%7)/7 if a<=i<b else -1
N=100;R,K=[],[];p=(82.9,47.5,-52.3);e=lambda u:float(np.clip(u,0,1)**2*(3-2*np.clip(u,0,1)))
for i in range(N):
    c=mix((84.6,48.75,-49.85),(84.42,48.81,-50.15),i/(N-1));yw,pi=put_cam(c,(p[0],p[1]+1.25,p[2]),.73,52);f=aim((p[0],0,p[2]),(c[0],0,c[2]))[0]
    t=180*e((i-42)/9)+14*np.exp(-max(0,i-51)/4)*np.sin(max(0,i-51)*.9)                            # past the face, and back
    R.append(row(i,0,p,f+8,f+4*np.sin(i*.12+1)+t,3 if i<42 else 3-7*e((i-42)/9),swing=wave(i,18,32),skin=6));K.append((i/30,*c,yw,pi,52))
open(S+'shots/tR2.pup','w').write('\n'.join(SK+R)+'\n');open(S+'shots/tR2.key','w').write('\n'.join(' '.join(f'{v:.4f}' for v in k) for k in K)+'\n')
open(S+'shots/cmd_NW_t2.txt','w').write(f'rd\t12\npack\tComplementaryUnbound_r5.10.1.zip\npup\ttR2\t0\nshot\tpre_tR2\t'+'\t'.join(f'{v:.3f}' for v in K[0][1:6])+f'\t52\t40\t6000\npup\ttR2\npath\ttR2\t30\t{N}\t4\t52\t6000\nquit\n')
