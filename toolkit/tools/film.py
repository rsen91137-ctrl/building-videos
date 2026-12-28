import glob,sys
from PIL import Image,ImageDraw
d,out,fps,step=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]);f=sorted(glob.glob(d+'/*.png'));k=f[::step];n=8;w,h=240,135;T=Image.new('RGB',(n*w,-(-len(k)//n)*h))
for i,x in enumerate(k):I=Image.open(x).convert('RGB').resize((w,h));ImageDraw.Draw(I).text((4,2),'%.0fs'%(int(x[-9:-4])/fps),fill=(255,255,0));T.paste(I,(i%n*w,i//n*h))
T.save(out,quality=88);print(len(f))
