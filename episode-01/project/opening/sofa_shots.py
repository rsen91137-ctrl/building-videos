# cameras for the sofa part. python3 sofa_shots.py stills | film
from act import *
import sys
mix=lambda a,b,u:tuple(np.asarray(a,float)*(1-u)+np.asarray(b,float)*u)
sm=lambda u:min(1,max(0,u))**2*(3-2*min(1,max(0,u)))
def aim(p,q):
    d=np.subtract(q,p);return float(np.degrees(np.arctan2(-d[0],d[2]))),float(-np.degrees(np.arctan2(d[1],np.hypot(d[0],d[2]))))
# name: (start s, end s in the recording, cam from, cam to, look from, look to, fov, ease)
SH={
's1':(5.2,8.05,(85.75,49.35,-49.0),(85.45,49.3,-49.45),(82.95,48.75,-52.4),(82.95,48.8,-52.4),52),
's2':(7.9,9.45,(83.15,49.35,-50.2),(83.0,49.3,-50.4),(82.3,48.95,-52.1),(82.32,48.95,-52.1),52),
's3':(9.3,12.05,(84.3,49.0,-48.7),(83.95,49.05,-49.5),(82.95,48.75,-52.4),(82.95,48.85,-52.4),54),
's4':(12.0,13.55,(84.35,49.35,-50.75),(84.2,49.3,-50.95),(83.2,49.0,-52.7),(83.25,49.0,-52.7),50),
's5':(13.4,15.3,(86.1,49.15,-49.3),(85.9,49.1,-49.5),(82.75,48.95,-51.9),(83.1,49.0,-52.2),58),
's6':(15.2,16.35,(85.55,49.5,-51.3),(85.35,49.55,-51.6),(84.3,49.45,-53.7),(84.3,49.5,-53.7),50),
's7':(16.1,16.7,(84.41,49.68,-53.70),(84.41,49.68,-53.70),None,None,54),
's8':(16.3,17.6,(88.0,49.7,-50.6),(87.9,49.6,-50.9),(83.9,48.9,-52.9),(84.6,48.4,-53.6),60),
's9':(17.3,19.7,(86.2,49.6,-49.2),(87.3,50.9,-45.1),(83.9,48.5,-52.8),(84.6,49.35,-53.0),62)}
def cam(n,u):
    if n=='s7':
        t=16.1+.6*u;k=sm((t-16.2)/.17);h=max(0,(t-16.58)/.12);return (84.41+.25*h,49.68+.1*h,-53.70-.3*h,-30+(38+30)*k-14*h,6*(1-k)+15*k-26*h)
    a,b,p,q,l,m,f=SH[n][:7];e=sm(u) if n in('s9',) else u;P=mix(p,q,e);return (*P,*aim(P,mix(l,m,e)))
def bro(film=True):
    # after punch one: over the friend's shoulder. his head is on backwards, so the face that looks at us never changes
    N=52;R=[];K=[];me,fr=np.array([84.41,48.06,-53.7]),np.array([81.71,48.06,-50.31])
    for i in range(N):
        t=i/30;y=38.5+(15*np.sin(i*.75) if 14<=i<40 else 4*np.sin(i*.2));sw_=((i*20/30)%6)/6 if i>=3 else -1;hop=.16*abs(np.sin(np.pi*(i-14)/8)) if 14<=i<38 else 0
        R.append(row(i,0,me+np.array([0,hop,0]),38,y,-6+5*np.sin(i*.4),swing=sw_,skin=5))
        tilt=18*sm((i-34)/5);R.append(row(i,1,fr,-141,-141+tilt,4,skin=6))
        u=i/(N-1);c=mix(BC[0],BC[1],u);K.append((i/30,*c,*aim(c,mix(BC[2],BC[3],u))))
    return N,R,K
BC=[(80.772,49.750,-47.286),(81.161,49.720,-47.615),(82.356,49.443,-50.946),(82.643,49.448,-51.320)];SH['bro']=(0,52/30,0,0,0,0,35)
if __name__=='__main__':
    names=sys.argv[2:] or list(SH)
    C='rd\t12\n'
    for n in names:
        a,b=SH[n][:2];N=int(round((b-a)*30));R=[];K=[]
        for i in range(N if n!='bro' else 0):R+=rows(i,(a+i/30)*20,('ME',) if n=='s7' else ());K.append((i/30,*cam(n,i/(N-1))))
        if n=='bro':N,R,K=bro()
        open(S+f'shots/{n}.pup','w').write('\n'.join(SK+R));open(S+f'shots/{n}.key','w').write('\n'.join(' '.join(f'{v:.4f}' for v in k) for k in K))
        if sys.argv[1]=='stills':
            for j,i in enumerate(((int(N*.35),N-3) if n not in('s5','s7','s8','s9','bro') else {'s9':(33,70),'bro':(20,45),'s5':(20,38),'s7':(8,12),'s8':(9,20)}[n])):C+=f'pup\t{n}\t{i}\nshot\tq_{n}{j}\t'+'\t'.join(f'{v:.3f}' for v in K[i][1:])+f'\t{SH[n][6]}\t14\t6000\n'
        else:C+=f'pup\t{n}\npath\t{n}\t30\t{N}\t40\t{SH[n][6]}\t6000\n'
    open(S+('shots/cmd_NW_t.txt' if sys.argv[1]=='stills' else 'shots/cmd_NW.txt'),'w').write(C+'quit\n')
