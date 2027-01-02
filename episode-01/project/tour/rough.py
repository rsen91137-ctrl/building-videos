"""python3 rough.py WORKING_COPY.mp4 OUT.mp4 [parts, e.g. 9,19] : the rough cut to record the voices on. 960x720: the whole picture on top, the lines on a strip below it, nothing on the picture but a small note where a close-up is still to come"""
import sys,os,subprocess,numpy as np,cv2
from functools import lru_cache
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont
from plan import plan
W,H,S,F=960,540,180,30;INTRO=10.0
LAT=next(p for p in('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf') if os.path.exists(p));CJK='/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
font=lru_cache(None)(lambda n,cjk=1:ImageFont.truetype(CJK if cjk else LAT,n))
COL={'me':(120,220,110),'fr':(95,190,255),'vi':(215,180,130),'both':(255,210,90)};TAG={'me':'皮特','fr':'史蒂夫','vi':'村民','both':'两人'}
mmss=lambda t,d=0:f'{int(t//60)}:{t%60:0{4 if d else 2}.{d}f}' if d else f'{int(t//60)}:{int(t%60):02d}'
def wrap(D,t,f,w):
    L=[''];
    cj='【' in t
    for x in(t if cj else t.split(' ')):
        y=L[-1]+x if cj else(L[-1]+' '+x).strip()
        if D.textlength(y,f)>w and L[-1]:L.append(x)
        else:L[-1]=y
    return L
@lru_cache(64)
def strip(head,what,now,nxt):
    """the words below the picture"""
    I=Image.new('RGB',(W,S),(16,17,20));D=ImageDraw.Draw(I);D.text((16,10),head,(135,140,150),font(15))
    if what:D.text((W-16-D.textlength(what,font(16)),9),what,(240,190,80),font(16))
    if now:
        w,en,zh=now;f=font(30,'一'<=en[:1]<='鿿' or '【' in en);L=wrap(D,en,f,W-136)
        if len(L)>2:f=font(23,0);L=wrap(D,en,f,W-136)
        n=max(2,len(TAG[w]));D.rounded_rectangle((16,40,16+26*n,40+34),7,COL[w]);D.text((16+(26*n-20*len(TAG[w]))/2,46),TAG[w],(10,12,14),font(20));y=38
        for l in L[:3]:D.text((106,y),l,COL[w],f);y+=f.size+6
        D.text((106,y+1),zh,(200,203,210),font(17))
    if nxt:
        w,en,zh=nxt;D.line((16,142,W-16,142),(45,47,54));D.text((16,151),'接着',(110,114,124),font(15));D.text((56,150),TAG[w],COL[w],font(17));t=en
        while D.textlength(t,font(17,0))>W-130-17*len(TAG[w]):t=t[:-5].rstrip('. ')+'...'
        D.text((66+17*len(TAG[w]),150),t,(150,154,164),font(17,'【' in en))
    return np.asarray(I)[:,:,::-1].copy()
@lru_cache(32)
def card(text):
    I=Image.new('RGB',(W,H),(10,10,12));D=ImageDraw.Draw(I);L=text.split('\n');y=H/2-len(L)*19
    for k,l in enumerate(L):f=font(28 if k==0 else 20);D.text(((W-D.textlength(l,f))/2,y),l,(235,235,235) if k==0 else (165,168,176),f);y+=42 if k==0 else 32
    return np.asarray(I)[:,:,::-1].copy()
@lru_cache(32)
def tag(text):
    f=font(16);D=ImageDraw.Draw(Image.new('RGB',(4,4)));w=int(D.textlength(text,f))+20;I=Image.new('RGB',(w,28),(200,70,50));ImageDraw.Draw(I).text((10,5),text,(255,255,255),f);return np.asarray(I)[:,:,::-1].copy()
def cover(a):                                                                      # the chat box names the players
    b=a[284:470,0:668];a[284:470,0:668]=cv2.resize(cv2.resize(b,(14,4),interpolation=cv2.INTER_AREA),(668,186),interpolation=cv2.INTER_LINEAR)
def frames(src,c,n):
    """n pictures of one clip"""
    if c['k']=='c':
        for _ in range(n):yield card(c['note']).copy()
        return
    sp=c.get('speed',1);g=c['gamma'];lut=(255*(np.arange(256)/255)**(1/g)+.5).astype('u1');hold=c['k']=='h';ch=c['chat']
    q=subprocess.Popen(['ffmpeg','-v','error','-ss',f"{c['a']:.3f}",'-i',src,'-an','-vf',f'setpts=(PTS-STARTPTS)/{sp},fps={F}','-frames:v',str(1 if hold else n),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE);last=None
    for i in range(n):
        if not hold or last is None:
            b=q.stdout.read(W*H*3)
            if len(b)==W*H*3:
                last=np.frombuffer(b,'u1').reshape(H,W,3).copy();t=c['a']+i/F*sp
                if g!=1:last=cv2.LUT(last,lut)
                if ch==1 or(ch and ch[0]<=t<=ch[1]):cover(last)
        a=last.copy()
        if hold:t=tag(c['note']);a[12:40,12:12+t.shape[1]]=t
        yield a
    q.stdout.close();q.wait()
def enc(out,audio=None):return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H+S}','-r',str(F),'-i','-','-c:v','libx264','-preset','veryfast','-crf','28','-threads','2','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
def part(a):
    src,out,p,after=a;e=enc(out);T=p['at'];L=[l for l in p['lines'] if l[0]];X=[l for l in p['lines'] if not l[0]];edge=0;N0=round(T*F);t0=T
    for c in p['clips']:
        t1=t0+c['len'];n=round(t1*F)-round(t0*F)
        for i,a in enumerate(frames(src,c,n)):
            t=(round(t0*F)+i)/F;k=max([j for j,l in enumerate(L) if l[3]<=t],default=-1);now=L[k] if k>=0 and t<L[k][4]+.15 else None;nx=L[k+1] if k+1<len(L) else after
            what=next((x[1] for x in reversed(X) if x[3]-.05<=t<x[3]+3.2),'');raw=c['a']+(t-t0)*c.get('speed',1) if c['k']=='v' else None
            s=strip(f"{p['n']} · {p['name']}　　片子 {mmss(t+INTRO)}"+(f'　　回放 {mmss(raw)}' if raw else ''),what,now[:3] if now else None,nx[:3] if nx else None).copy()
            if now:x=int(W*min(1,(t-now[3])/(now[4]-now[3])));s[:4,:x]=COL[now[0]][::-1]
            elif nx and 0<nx[3]-t<1.5:                                              # get ready: three dots, then it is your turn
                for d in range(int((nx[3]-t)/.5)+1):cv2.circle(s,(114+d*26,58),8,COL[nx[0]][::-1],-1,cv2.LINE_AA)
            e.stdin.write(np.vstack([a,s]).tobytes())
        t0=t1
    e.stdin.close();return e.wait()
def intro(out):
    e=enc(out);I=card('第四幕 · 粗剪（配音用）\n\n绿色是皮特的台词，蓝色是史蒂夫的。圆点数完就开口\n从头录到尾，不用停。念错了停一秒，再念一遍就行\n想改词随便改，想加话随便加\n\n听到“嘀”的那一下，拍一下手')
    for i in range(round(INTRO*F)):
        a=np.vstack([I,np.full((S,W,3),(20,17,16),'u1')]);r=INTRO-i/F
        if r<=3:cv2.putText(a,str(int(np.ceil(r))),(W//2-24,H+115),0,2.6,(230,230,230),6,cv2.LINE_AA)
        if 3<r<=3.15:a[H:]=(110,220,120)
        e.stdin.write(a.tobytes())
    e.stdin.close();return e.wait()
if __name__=='__main__':
    src,out=sys.argv[1:3];P=plan();Q=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else [p['n'] for p in P];D=out+'.parts';os.makedirs(D,exist_ok=True);cv2.setNumThreads(1)
    J=[(src,f"{D}/{p['n']:02d}.mp4",p,next((l for q in P[i+1:i+2] for l in q['lines'] if l[0]),None)) for i,p in enumerate(P) if p['n'] in Q]
    with Pool(3) as o:
        r=o.apply_async(intro,(f'{D}/intro.mp4',))
        for x in o.imap(part,J):assert x==0
        r.get()
    if len(sys.argv)>3:sys.exit()
    open(f'{D}/l.txt','w').write("file 'intro.mp4'\n"+''.join(f"file '{p['n']:02d}.mp4'\n" for p in P));tot=INTRO+sum(p['len'] for p in P)
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i',f'{D}/l.txt','-f','lavfi','-t',f'{tot:.2f}','-i',f"aevalsrc='.35*sin(2*PI*1000*t)*between(t,{INTRO-3},{INTRO-2.85})':s=48000",'-c:v','copy','-c:a','aac','-b:a','64k','-movflags','+faststart',out],check=True)
