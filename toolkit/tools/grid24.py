import glob,sys
from PIL import Image,ImageDraw
d,out=sys.argv[1:3];f=sorted(glob.glob(d+'/*.png'));f=f[:-1] if len(f)>1 else f;n=24
k=[f[round(i*(len(f)-1)/(n-1))] for i in range(n)];w,h=240,270;T=Image.new('RGB',(8*w,3*h))
for i,x in enumerate(k):I=Image.open(x).convert('RGB').resize((w,h));ImageDraw.Draw(I).text((4,2),x[-9:-4],fill=(255,255,0));T.paste(I,(i%8*w,i//8*h))
T.save(out,quality=88)
