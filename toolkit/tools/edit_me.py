# The user's own recording -> story cut.  edit_me.py VIDEO cuts.tsv lines.tsv OUT.mp4 W H [music.ogg]
import sys,os,subprocess,wave,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
V,C,L,OUT=sys.argv[1:5];W,H=int(sys.argv[5]),int(sys.argv[6]);MUS=sys.argv[7] if len(sys.argv)>7 else None;R=30;SR=48000
MUSIC_FROM,MUSIC_TO=67.1,661.7
def sec(s):
    r=0.
    for q in s.split(':'):r=r*60+float(q)
    return r
rows=lambda f:[l.rstrip('\n').split('\t') for l in open(f,encoding='utf-8') if l.strip() and l[0]!='#']
cut=[(sec(a),sec(b),float(s),float(g),n) for a,b,s,g,n in rows(C)];D=OUT+'.parts';os.makedirs(D,exist_ok=True);BURN=os.environ.get('SUBS')=='1';T0=[];nf=[];t=0
for a,b,s,g,n in cut:k=round((b-a)/s*R);T0.append(t);nf.append(k);t+=k/R
def run(c):
    r=subprocess.run(c)
    if r.returncode:sys.exit('failed: '+' '.join(c)[:300])
def part(i):
    a,b,s,g,n=cut[i];return '%s/%.2f_%.2f_%g_%g'%(D,a,b,s,g)
def one(i):
    if os.path.exists(part(i)+'.wav'):return
    a,b,s,g,n=cut[i];d=nf[i]/R;o=part(i);vf='setpts=(PTS-STARTPTS)/%g'%s
    if 2<=s<=5:vf+=',tmix=frames=%d'%min(3,round(s/2)+1)
    vf+=',fps=%d,crop=iw:iw*9/16:0:ih-iw*9/16,scale=%d:%d:flags=lanczos'%(R,W,H)+(',eq=gamma=%g:saturation=1.04'%g if g!=1 else '')+',tpad=stop_mode=clone:stop_duration=1,setsar=1,format=yuv420p'
    run(['ffmpeg','-v','error','-y','-threads','2','-ss','%.3f'%a,'-t','%.3f'%(b-a+.05),'-i',V,'-an','-vf',vf,'-frames:v',str(nf[i]),'-c:v','libx264','-crf','14','-preset','veryfast',o+'.tmp.mkv']);os.rename(o+'.tmp.mkv',o+'.mkv')
    af='aresample=%d,aformat=channel_layouts=stereo,'%SR
    if s>8:af+='volume=0,'
    elif s!=1:af+='rubberband=tempo=%g,volume=%g,'%(s,.45 if s>2 else .8)
    run(['ffmpeg','-v','error','-y','-ss','%.3f'%a,'-t','%.3f'%(b-a),'-i',V,'-vn','-af',af+'apad','-t','%.5f'%d,'-c:a','pcm_s16le',o+'.tmp.wav']);os.rename(o+'.tmp.wav',o+'.wav')
with ThreadPoolExecutor(3) as ex:list(ex.map(one,range(len(cut))))
total=sum(nf)/R;mix=np.zeros((round(total*SR)+SR,2),np.float32);f=int(.012*SR)
for i in range(len(cut)):
    w=wave.open(part(i)+'.wav');x=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32768;m=min(f,len(x)//3);r=np.linspace(0,1,m)[:,None];x=x.copy();x[:m]*=r;x[-m:]*=r[::-1];p=round(T0[i]*SR);mix[p:p+len(x)]+=x
mix=mix[:round(total*SR)]
def out(ts): # source time -> place in the cut
    for i,(a,b,s,g,n) in enumerate(cut):
        if a-1e-6<=ts<b:return T0[i]+(ts-a)/s
    sys.exit('line at %.1fs falls in a part that was cut'%ts)
def save(x,p):
    w=wave.open(p,'w');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-.98,.98)*32767).astype(np.int16).tobytes());w.close()
save(mix,D+'/game.wav')
if MUS:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',MUS,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2);on=np.where(np.abs(x).max(1)>.01)[0][0];x=x[on:];a,b=out(MUSIC_FROM),out(MUSIC_TO)-.05;n=round((b-a)*SR);x=np.tile(x,(n//len(x)+1,1))[:n]
    x=x/np.sqrt((x**2).mean())*.075;g=np.zeros(len(mix)//480+1)
    for i,c in enumerate(cut):g[int(T0[i]*100):int((T0[i]+nf[i]/R)*100)+1]=1. if c[2]>=2 else .5
    k=np.hanning(61);g=np.convolve(np.pad(g,30,'edge'),k/k.sum(),'valid');p=round(a*SR);e=np.interp(np.arange(p,p+n)/480,np.arange(len(g)),g);x=x*e[:,None];q=int(.5*SR);x[:q]*=np.linspace(0,1,q)[:,None];q=int(.12*SR);x[-q:]*=np.linspace(1,0,q)[:,None];m2=mix.copy();m2[p:p+n]+=x;pk=np.abs(m2).max();save(m2/max(1,pk/.97),D+'/mix.wav')
F=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',round(H*.060));FB=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',round(H*.034));lay=[];sub=[]
for q in rows(L):
    a=out(sec(q[0]));sub.append([a,a+float(q[1]),q[2]])
for x,y in zip(sub,sub[1:]):
    if x[1]>y[0]-.06:print('  shortened %.2fs: %s'%(x[1]-y[0]+.06,x[2]));x[1]=y[0]-.06
for i,(a,b,s) in enumerate(sub):
    b=sub[i][1]=min(b,total-.05);I=Image.new('RGBA',(W,H),(0,0,0,0));ImageDraw.Draw(I).text((W/2,H*.815),s,font=F,fill='white',stroke_width=max(2,round(H*.0055)),stroke_fill='black',anchor='mm');p='%s/s%02d.png'%(D,i);I.save(p);lay.append((a,b,p))
    if len(s)/(b-a)>8.5 or b-a<1.1:print('  too quick to read: %.1fs %s'%(b-a,s))
if not BURN:lay=[]
i=0 if BURN else len(cut)
while i<len(cut): # speed badge, English
    j=i
    while j+1<len(cut) and cut[j+1][2]>=3 and cut[i][2]>=3 and cut[j+1][2]==cut[i][2]:j+=1
    if cut[i][2]>=3 and sum(nf[i:j+1])/R>.6:
        I=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(I);tx='%gx'%cut[i][2];x0,y0=round(H*.045),round(H*.05);h=H*.034
        for k in(0,1):d.polygon([(x0+k*h*.75,y0),(x0+k*h*.75,y0+h),(x0+k*h*.75+h*.7,y0+h/2)],fill=(255,255,255,235),outline=(0,0,0,255))
        d.text((x0+h*1.8,y0+h/2),tx,font=FB,fill=(255,255,255,235),stroke_width=max(1,H//400),stroke_fill='black',anchor='lm');p='%s/b%02d.png'%(D,i);I.save(p);lay.append((T0[i],T0[j]+nf[j]/R,p))
    i=j+1
open(D+'/l.txt','w').write(''.join("file '%s.mkv'\n"%os.path.abspath(part(i)) for i in range(len(cut))))
c=['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',D+'/l.txt'];fc=['[0]null[v0]']
for i,(a,b,p) in enumerate(lay):c+=['-i',p];fc.append("[v%d][%d]overlay=enable='between(t,%.3f,%.3f)'[v%d]"%(i,i+1,a,b-.001,i+1))
run(c+['-filter_complex',';'.join(fc)+';[v%d]fade=in:st=0:d=0.25,fade=out:st=%.2f:d=0.5[v]'%(len(lay),total-.5),'-map','[v]','-c:v','libx264','-crf','18','-preset','fast','-pix_fmt','yuv420p',D+'/v.mp4'])
for a,o in([('mix',OUT),('game',OUT.replace('.mp4','_no_music.mp4'))] if MUS else [('game',OUT)]):run(['ffmpeg','-v','error','-y','-i',D+'/v.mp4','-i','%s/%s.wav'%(D,a),'-c:v','copy','-af','volume=7.5dB,alimiter=limit=0.89:attack=3:release=80:level=false','-c:a','aac','-b:a','256k','-movflags','+faststart',o])
fm=lambda t:'%d:%04.1f'%(t//60,t%60)
with open(OUT.replace('.mp4','_lines.txt'),'w',encoding='utf-8') as h:
    for a,b,s in sub:h.write('%s - %s  %s\n'%(fm(a),fm(b),s))
with open(OUT.replace('.mp4','.srt'),'w',encoding='utf-8') as h:
    q=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t//60%60,t%60,t%1*1000)
    for i,(a,b,s) in enumerate(sub):h.write('%d\n%s --> %s\n%s\n\n'%(i+1,q(a),q(b),s))
for i,c in enumerate(cut):print('%s %5.1fs x%-4g %s'%(fm(T0[i]),nf[i]/R,c[2],c[4]))
print('total',fm(total),'peak %.2f'%np.abs(mix).max())
