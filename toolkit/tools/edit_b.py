# Part B: restaurant -> (dissolve) -> one continuous shot through the cave; only place names on screen
# usage: edit_b.py RESTAURANT_FRAMES TOUR_FRAMES OUT.mp4 W H [music.ogg start_seconds]     24 fps
import sys,subprocess,os,tempfile
from PIL import Image,ImageDraw,ImageFont
A,B,OUT=sys.argv[1:4];W,H=int(sys.argv[4]),int(sys.argv[5]);M=sys.argv[6:8];R=24;X=1.0
n=lambda d:len([f for f in os.listdir(d) if f.endswith('.png')]);ta,tb=n(A)/R,n(B)/R;off=ta-X;T=off+tb
SUB=[l.rstrip('\n').split('\t') for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'subs_b.tsv'),encoding='utf-8') if l.strip()]
# exposure follows the light of each place: (second of the tour, gamma)
G=[(0,1.30),(9,1.26),(12,1.42),(16,1.34),(23,1.42),(32,1.42),(34.5,1.16),(45,1.16),(49,1.2),(59,1.2),(62,1.42),(65.5,1.42),(68,1.16),(99,1.16)]
gam="'"+'+'.join('between(t,%g,%g-0.0001)*(%g+(%g)*(t-%g)/%g)'%(a,c,b,d-b,a,c-a) for (a,b),(c,d) in zip(G,G[1:]))+"'"
eq='scale=%d:%d:flags=lanczos,eq=gamma=%%s:contrast=1.09:saturation=1.08:eval=frame,format=yuv420p,settb=1/%d'%(W,H,R)
fc=['[0]%s[a]'%(eq%'1.28'),'[1]%s[b]'%(eq%gam),'[a][b]xfade=transition=fade:duration=%g:offset=%.4f,fade=in:st=0:d=1,fade=out:st=%.2f:d=2[v0]'%(X,off,T-2)]
tmp=tempfile.mkdtemp();F=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',round(H*.062));inp=[]
for i,(a,b,s) in enumerate(SUB):
    a,b=float(a),min(float(b),T-.2);I=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(I);x,y=round(W*.065),round(H*.86);d.rectangle([x,y-H*.036,x+max(3,W*.0028),y+H*.036],fill='white',outline=(0,0,0,160));d.text((x+W*.016,y),s,font=F,fill='white',stroke_width=max(2,round(H*.0035)),stroke_fill=(0,0,0,215),anchor='lm');p='%s/%d.png'%(tmp,i);I.save(p)
    inp+=['-loop','1','-framerate',str(R),'-t','%.2f'%(b-a),'-i',p];fc+=['[%d]fade=in:st=0:d=0.5:alpha=1,fade=out:st=%.2f:d=0.5:alpha=1,setpts=PTS+%.2f/TB[s%d]'%(i+2,b-a-.5,a,i),'[v%d][s%d]overlay=eof_action=pass[v%d]'%(i,i,i+1)]
k=len(SUB);cmd=['ffmpeg','-v','error','-y','-framerate',str(R),'-i',A+'/%05d.png','-framerate',str(R),'-i',B+'/%05d.png']+inp;mp=['-map','[v%d]'%k]
if M:cmd+=['-ss',M[1],'-t','%.2f'%T,'-i',M[0]];fc.append('[%d]loudnorm=I=-17:TP=-1.5:LRA=14,aresample=48000,afade=in:st=0:d=1.5,afade=out:st=%.2f:d=2.5[a]'%(k+2,T-2.5));fc[-1]=fc[-1].replace('[a]','[au]');mp+=['-map','[au]','-c:a','aac','-b:a','256k']
r=subprocess.run(cmd+['-filter_complex',';'.join(fc)]+mp+['-t','%.4f'%T,'-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',OUT]);r.returncode and sys.exit('ffmpeg failed');print('%.1fs'%T)
if M:subprocess.run(['ffmpeg','-v','error','-y','-i',OUT,'-c','copy','-an',OUT.replace('.mp4','_no_music.mp4')],check=True)
