# floor plan close-ups at a fixed y (cut-away): usage slice.py O out x0 x1 z0 z1 y1,y2.. scale
import region;import sys,numpy as np,pickle
from PIL import Image,ImageDraw
O,out=sys.argv[1:3];x0,x1,z0,z1=map(int,sys.argv[3:7]);ys=list(map(int,sys.argv[7].split(',')));s=int(sys.argv[8]);n=int(sys.argv[9])
g=np.load(O+'/g.npy');C=np.load(O+'/C.npy');R=np.load(O+'/roofed.npy');X0,Z0,Y0=region.load(O)
sub=g[:,z0-Z0:z1-Z0,x0-X0:x1-X0];A=np.load(O+'/airids.npy')[sub]
ims=[]
for y in ys:
    k=np.full(sub.shape[1:],y-Y0);op=A[y-Y0]
    zz,xx=np.mgrid[:sub.shape[1],:sub.shape[2]]
    for _ in range(12): k=np.where(A[k,zz,xx],k-1,k)
    im=C[sub[k,zz,xx]].astype(float)*np.clip(1.1-(y-Y0-k)*.05,.4,1.1)[...,None]
    im[~op]=im[~op]*.22
    I=Image.fromarray(im.clip(0,255).astype(np.uint8)).resize(((x1-x0)*s,(z1-z0)*s),0);d=ImageDraw.Draw(I)
    for x in range(-(-x0//10)*10,x1,10):d.line([((x-x0)*s,0),((x-x0)*s,I.height)],fill=(80,80,110));d.text(((x-x0)*s+1,0),str(x),fill=(255,255,0))
    for z in range(-(-z0//10)*10,z1,10):d.line([(0,(z-z0)*s),(I.width,(z-z0)*s)],fill=(80,80,110));d.text((0,(z-z0)*s),str(z),fill=(255,255,0))
    d.text((I.width//2,I.height-12),f'y={y}',fill=(255,255,255));ims.append(I)
W,H=ims[0].size;r=-(-len(ims)//n);T=Image.new('RGB',(W*n+4*n,H*r+4*r))
for i,I in enumerate(ims):T.paste(I,(i%n*(W+4),i//n*(H+4)))
T.save(O+'/'+out);print(T.size)
