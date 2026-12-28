import sys,re,subprocess
from PIL import Image,ImageDraw
V,L,O=sys.argv[1:4];from concurrent.futures import ThreadPoolExecutor
T=[]
for l in open(L,encoding='utf-8'):
    m=re.match(r'(\d+):([\d.]+) - (\d+):([\d.]+)',l);a=int(m[1])*60+float(m[2]);b=int(m[3])*60+float(m[4]);T.append((a+min(.35,(b-a)/4),l));T.append((b-min(.3,(b-a)/4),l))
w,h,n=320,180,6
def g(t):return Image.frombytes('RGB',(w,h),subprocess.run(['ffmpeg','-v','error','-ss','%.2f'%t[0],'-i',V,'-frames:v','1','-vf','scale=%d:%d'%(w,h),'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout)
with ThreadPoolExecutor(3) as e:I=list(e.map(g,T))
half=-(-len(I)//2//n)*n
for k in(0,1):
    J=I[k*half:(k+1)*half];Q=Image.new('RGB',(n*w,-(-len(J)//n)*h))
    for i,x in enumerate(J):t=T[k*half+i][0];ImageDraw.Draw(x).text((90,4),'%d:%04.1f'%(t//60,t%60),fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0));Q.paste(x,(i%n*w,i//n*h))
    Q.save(O%k,quality=88)
