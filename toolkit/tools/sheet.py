import sys;from PIL import Image,ImageDraw
out,n,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);fs=sys.argv[4:];h=w*9//16
T=Image.new('RGB',(n*w,-(-len(fs)//n)*h))
for i,f in enumerate(fs):
    I=Image.open(f).convert('RGB').resize((w,h),3);ImageDraw.Draw(I).text((4,2),f.split('/')[-1][:-4],fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0));T.paste(I,(i%n*w,i//n*h))
T.save(out,quality=88)
