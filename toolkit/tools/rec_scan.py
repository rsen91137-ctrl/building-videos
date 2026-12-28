# Look through a long recording: timestamped contact sheets, motion and loudness per second, stretches where little happens
# usage: rec_scan.py VIDEO OUTDIR [seconds_per_thumbnail=2]
import sys,os,subprocess,json,numpy as np
from PIL import Image,ImageDraw
V,O=sys.argv[1:3];step=float(sys.argv[3]) if len(sys.argv)>3 else 2;os.makedirs(O,exist_ok=True);W,H,F=240,150,4
info=json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',V],capture_output=True,check=True).stdout)
for s in info['streams']:print(s['codec_type'],s.get('codec_name'),s.get('width',''),s.get('height',''),s.get('avg_frame_rate',''),s.get('channels',''))
print('duration %.1fs'%float(info['format']['duration']))
p=subprocess.Popen(['ffmpeg','-v','error','-i',V,'-an','-vf','fps=%d,scale=%d:%d:force_original_aspect_ratio=decrease,pad=%d:%d:-1:-1'%(F,W,H,W,H),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
fmt=lambda t:'%d:%02d'%(t//60,t%60);n=0;prev=None;mot=[];page=[];pages=0;every=max(1,round(step*F))
def flush():
    global page,pages
    if not page:return
    T=Image.new('RGB',(8*W,-(-len(page)//8)*H))
    for i,(t,a) in enumerate(page):I=Image.fromarray(a);ImageDraw.Draw(I).text((4,2),fmt(t),fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0));T.paste(I,(i%8*W,i//8*H))
    T.save('%s/page_%02d.jpg'%(O,pages),quality=86);pages+=1;page=[]
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3:break
    a=np.frombuffer(b,np.uint8).reshape(H,W,3);g=a[:112:3,::3].astype(np.float32).mean(2) # leave the hotbar out
    if prev is not None:mot.append(np.abs(g-prev).mean())
    prev=g
    if n%every==0:
        page.append((n/F,a.copy()))
        if len(page)==48:flush()
    n+=1
flush();sec=n//F;m=np.array([np.mean(mot[i*F:(i+1)*F] or [0]) for i in range(sec)]);lo=np.full(sec,-90.)
if any(s['codec_type']=='audio' for s in info['streams']):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',V,'-vn','-ac','1','-ar','8000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    for i in range(min(sec,len(a)//8000)):lo[i]=20*np.log10(np.sqrt((a[i*8000:(i+1)*8000]**2).mean())+1e-5)
np.savetxt(O+'/seconds.tsv',np.c_[np.arange(sec),m,lo],fmt=['%d','%.2f','%.1f'],delimiter='\t',header='second motion loudness_dB')
def runs(ok,least):
    r=[];i=0
    while i<sec:
        if ok[i]:
            j=i
            while j<sec and ok[j]:j+=1
            if j-i>=least:r.append((i,j))
            i=j
        else:i+=1
    return r
print('still, 2s or more:',' '.join('%s-%s'%(fmt(a),fmt(b)) for a,b in runs(m<max(.6,np.median(m)*.18),2)))
if lo.max()>-80:
    k=[i for i in np.argsort(-lo)[:60]];pk=[]
    for i in k:
        if all(abs(i-q)>5 for q in pk):pk.append(int(i))
    print('loudest moments:',' '.join(fmt(i) for i in sorted(pk[:20])))
print('%d pages in %s'%(pages,O))
