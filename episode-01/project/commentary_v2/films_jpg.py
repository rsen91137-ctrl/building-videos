# films_jpg.py [F_R2] [F_H2] : ../shots/<film>/*.png -> <film>/*.jpg, as comp.py wants them.
# F_H2: a lamp chain right in front of the lens crosses the right edge (frames 130-140); that strip is filled from the clean pictures before and after it.
import sys,os,glob,cv2,numpy as np;from multiprocessing import Pool
os.chdir(os.path.dirname(os.path.abspath(__file__)));L=lambda n,i:cv2.imread(f'../shots/{n}/{i:05d}.png')
A,B=129,142;W,H=1920,1080
def fit(src,dst):
    """src laid over dst, measured on what is left of the chain (the camera glides, the room stands still)"""
    g=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in(src,dst)];m=np.zeros((H,W),'u1');m[:620,1380:1620]=255;m[620:,1420:1560]=255;m[:300,900:]=255;m[:,1700:]=0
    p=cv2.goodFeaturesToTrack(g[0],600,.004,8,mask=m);q,ok,_=cv2.calcOpticalFlowPyrLK(g[0],g[1],p,None,winSize=(25,25),maxLevel=3);ok=ok.ravel()==1
    M,_=cv2.findHomography(p[ok],q[ok],cv2.RANSAC,1.2);return cv2.warpPerspective(src,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def one(a):
    n,p=a;i=int(os.path.basename(p)[:-4]);I=cv2.imread(p)
    if n=='F_H2' and A<i<B:
        u=(i-A)/(B-A);F=cv2.addWeighted(fit(L(n,A),I),1-u,fit(L(n,B),I),u,0);y,x=np.mgrid[0:H,0:W].astype('f4');m=np.clip((x-(1790-215*y/H))/24,0,1)[...,None];I=np.uint8(I*(1-m)+F*m+.5)
    cv2.imwrite(f'{n}/{i:05d}.jpg',I,[cv2.IMWRITE_JPEG_QUALITY,95])
if __name__=='__main__':
    for n in sys.argv[1:] or('F_R2','F_H2'):
        os.makedirs(n,exist_ok=True);P=sorted(glob.glob(f'../shots/{n}/*.png'))
        with Pool(2) as Q:Q.map(one,[(n,p) for p in P])
        print(n,len(P))
