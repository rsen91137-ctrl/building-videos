import glob,sys
from PIL import Image,ImageDraw
d,out,n=sys.argv[1],sys.argv[2],int(sys.argv[3]);f=sorted(glob.glob(d+'/*.png'))[:-1];s=int(sys.argv[4]) if len(sys.argv)>4 else 0;f=f[s:]
k=[f[round(i*(len(f)-1)/(n-1))] for i in range(n)];w=1920//n;h=int(w*1080/960);T=Image.new('RGB',(n*w,h))
for i,x in enumerate(k):I=Image.open(x).convert('RGB').resize((w,h));ImageDraw.Draw(I).text((4,2),x[-9:-4],fill=(255,255,0));T.paste(I,(i*w,0))
T.save(out,quality=88);print(len(f))
