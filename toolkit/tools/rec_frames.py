# rec_frames.py VIDEO START END STEP OUT.jpg [cols] [width] : close look at one stretch
import sys,subprocess,numpy as np
from PIL import Image,ImageDraw
V,a,b,st,O=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5];n=int(sys.argv[6]) if len(sys.argv)>6 else 6;w=int(sys.argv[7]) if len(sys.argv)>7 else 320;h=w*5//8
r=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',V,'-vf','fps=%g,scale=%d:%d'%(1/st,w,h),'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout;k=len(r)//(w*h*3)
T=Image.new('RGB',(n*w,-(-k//n)*h))
for i in range(k):
    I=Image.frombytes('RGB',(w,h),r[i*w*h*3:(i+1)*w*h*3]);t=a+i*st;ImageDraw.Draw(I).text((4,2),'%d:%05.2f'%(t//60,t%60),fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0));T.paste(I,(i%n*w,i//n*h))
T.save(O,quality=88);print(k)
