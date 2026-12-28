import region;import sys,numpy as np
from PIL import Image,ImageDraw
O=sys.argv[1];g=np.load(O+'/g.npy');C=np.load(O+'/C.npy');R=np.load(O+'/roofed.npy');P=np.load(O+'/man.npy')
X0,Z0,Y0=region.load(O);NY,NZ,NX=g.shape
bands=[tuple(map(int,b.split(':'))) for b in sys.argv[3].split(',')]
ims=[]
for lo,hi in bands:
    im=np.zeros((NZ,NX,3),float)+18
    # look down from hi: first solid below, only where air present at some level in band
    a=R[lo-Y0:hi-Y0]; has=a.any(0)
    # topmost air idx in band
    k=(hi-lo-1)-np.argmax(a[::-1],0)
    zz,xx=np.mgrid[:NZ,:NX]
    y=k+lo-Y0
    for _ in range(40):
        m=has&(R[y,zz,xx])&(y>0); y=np.where(m,y-1,y)
    c=C[g[y,zz,xx]].astype(float); dep=(hi-(y+Y0)); c*=np.clip(1.15-dep*0.02,.45,1.15)[...,None]
    im[has]=c[has]
    s=2;I=Image.fromarray(im.clip(0,255).astype(np.uint8)).resize((NX*s,NZ*s),0);d=ImageDraw.Draw(I)
    for x in range(-150,176,50): d.line([((x-X0)*s,0),((x-X0)*s,NZ*s)],fill=(70,70,90));d.text(((x-X0)*s+2,2),str(x),fill=(255,255,0))
    for z in range(-200,160,50): d.line([(0,(z-Z0)*s),(NX*s,(z-Z0)*s)],fill=(70,70,90));d.text((2,(z-Z0)*s+2),str(z),fill=(255,255,0))
    d.text((300,NZ*s-14),f'Y {lo}..{hi}',fill=(255,255,255));ims.append(I)
W=ims[0].width;H=ims[0].height;n=int(sys.argv[4]);r=-(-len(ims)//n)
S=Image.new('RGB',(W*n,H*r))
for i,I in enumerate(ims):S.paste(I,(i%n*W,i//n*H))
S.save(O+'/'+sys.argv[2])
