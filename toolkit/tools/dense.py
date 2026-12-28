import sys,os,pickle
import numpy as np
from PIL import Image
secs,names,bes=pickle.load(open(sys.argv[1],'rb'));O=sys.argv[2]
X0,Z0,Y0=-176,-208,-64;NX,NZ,NY=352,368,192
g=np.zeros((NY,NZ,NX),np.uint16)
for (cx,sy,cz),a in secs.items():
    x,y,z=cx*16-X0,sy*16-Y0,cz*16-Z0
    if 0<=x<NX and 0<=z<NZ and 0<=y<NY: g[y:y+16,z:z+16,x:x+16]=a
np.save(O+'/g.npy',g)
base=[n.split('[')[0][10:] for n in names]
import hashlib
fix=dict(air=(0,0,0),cave_air=(0,0,0),stone=(125,125,125),deepslate=(75,75,80),sandstone=(216,203,155),sand=(219,207,163),dirt=(134,96,67),gravel=(131,127,126),water=(40,70,190),bedrock=(30,30,30),tuff=(108,109,102),diorite=(188,188,188),andesite=(136,136,136),granite=(149,103,85),lava=(230,100,20),obsidian=(25,15,40),calcite=(223,224,220),smooth_basalt=(72,72,78),amethyst_block=(133,97,191),tinted_glass=(60,50,70))
def col(n):
    if n in fix:return fix[n]
    for k,c in [('oak_',(162,130,78)),('spruce',(114,84,48)),('birch',(192,175,121)),('jungle',(160,115,80)),('sandstone',(216,203,155)),('oxidized',(82,162,132)),('copper',(192,107,79)),('prismarine',(99,171,158)),('tuff',(98,102,95)),('glass',(150,200,230)),('wool',(160,160,160)),('ore',(140,130,110)),('torch',(255,220,80)),('light',(255,240,160)),('lantern',(255,220,120)),('end_rod',(255,255,240)),('leaves',(50,120,40)),('grass',(60,140,60)),('kelp',(50,110,50))]:
        if k in n:return c
    h=hashlib.md5(n.encode()).digest();return (90+h[0]%140,90+h[1]%140,90+h[2]%140)
C=np.array([col(n) for n in base],np.uint8)
air=np.array([b in('air','cave_air','light','structure_void','void_air') for b in base]);wat=np.array([b in('water','kelp','kelp_plant','seagrass','tall_seagrass','bubble_column') for b in base])
np.save(O+'/C.npy',C)
A=air[g];T=A|wat[g]
# top surface
def top(mask):
    idx=(NY-1)-np.argmax(~mask[::-1],0);return idx
t=top(T);zz,xx=np.mgrid[:NZ,:NX];im=C[g[t,zz,xx]].astype(float)
h=t+Y0;sh=np.clip(1+(np.roll(h,1,0)-h)*-0.12,.55,1.4);im*=sh[...,None]*np.clip((h+64)/127*.7+.4,.4,1.1)[...,None]
d=np.where(wat[g[62-Y0]],0.45,0)[...,None]*(np.clip(62-h,0,40)/40+.3)[...,None].clip(0,1);im=im*(1-d)+np.array([30,60,150])*d
Image.fromarray(im.clip(0,255).astype(np.uint8)).resize((NX*3,NZ*3),0).save(O+'/top.png')
# interior air map: per-column count of air under a roof below y=62
under=A.copy();roof=np.maximum.accumulate((~T)[::-1],0)[::-1];roofed=roof&A
print('roofed air voxels',roofed.sum())
for lo in range(-64,96,8):print(lo,int(roofed[lo-Y0:lo-Y0+8].sum()),end=' | ')
np.save(O+'/roofed.npy',roofed)
