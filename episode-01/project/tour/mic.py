"""who is speaking, in a first-person film: a small microphone in the free strip on each side of the hotbar, mine on the left, the friend's on the right. It lights up and fills with the loudness of the voice; the words stand beside it. Nothing else covers the picture: hearts, hotbar, chat, map and the game's own sound captions stay free.
python3 mic.py OUT.jpg [PICTURE.png] : a sheet of its states"""
import sys,os;sys.path[:0]=[os.path.abspath(__file__+'/../../opening')]
import numpy as np,cv2,ov
from functools import lru_cache
W,H=1920,1080;COL={'me':(255,178,84),'fr':(110,235,225)};PX=4                                # amber and teal, as in the live commentary of act 2
ART=['....####....','...#oooo#...','...#oooo#...','...#oooo#...','...#oooo#...','.#.#oooo#.#.','.#.#oooo#.#.','.#.#oooo#.#.','.#..####..#.','..#......#..','...######...','.....##.....','.....##.....','...######...']
A=np.array([list(r) for r in ART]);ROWS=np.where((A=='o').any(1))[0]
@lru_cache(64)
def icon(who,lev,on):
    """lev 0..7 rows of the capsule filled ; on = speaking"""
    c=np.array(COL[who][::-1],'f4');h,w=A.shape;I=np.zeros((h+2,w+2,4),'f4');m=np.pad(A!='.',1);o=cv2.dilate(m.astype('u1'),np.ones((3,3),'u1'))>0;I[o]=(18,15,14,255)
    line=np.pad(A=='#',1);cap=np.pad(A=='o',1);I[line,:3]=c if on else (150,150,150);I[cap,:3]=(62,58,56)
    if on:
        for r in ROWS[len(ROWS)-lev:] if lev else []:k=np.zeros_like(cap);k[r+1]=cap[r+1];I[k,:3]=np.clip(c*.55+255*.45,0,255)
    return np.repeat(np.repeat(I,PX,0),PX,1)
glyph=lru_cache(None)(lambda c:ov.bits(c) if c!=' ' else np.zeros((8,3),bool))
def words(t,s,col,n):
    """one row of text, the first n letters of it: face, shadow, no plate behind it"""
    b=np.repeat(np.repeat(ov.bits(t),s,0),s,1);k=np.repeat(np.repeat(ov.bits(t[:n]),s,0),s,1).shape[1] if n<len(t) and t[:n].strip() else b.shape[1] if n>=len(t) else 0
    b=b.copy();b[:,k:]=0;h,w=b.shape;I=np.zeros((h+6,w+6,4),'f4');p=np.pad(b,3);e=cv2.dilate(np.roll(np.roll(p,1,0),1,1).astype('u1'),np.ones((5,5),'u1'))>0;I[e]=(14,12,12,225);I[p]=(*col[::-1],255);return I
def width(t,s):return ov.bits(t).shape[1]*s
def rows(t,s,most):
    R=[''];t=t.replace('\u2014','-').replace('\u2019',"'").replace('\u201c','"').replace('\u201d','"')                       # the game's font has no long dash, no curly quotes
    for x in t.split(' '):
        y=(R[-1]+' '+x).strip()
        if width(y,s)>most and R[-1]:R.append(x)
        else:R[-1]=y
    return R
XM,YM,MOST=52,dict(me=1022,fr=1022),466                                                                       # middle of my icon ; the hotbar begins at 596
def draw(I,i,who,level=0.,text='',done=1.,buzz=0.,since=99,s=2):
    """level 0..1 loudness now ; done 0..1 share of the text already said, whole words at a time ; buzz = the laugh: it trembles ; since = pictures since he began: a small hop"""
    on=level>.02 or bool(text);x=XM if who=='me' else W-XM;dx=buzz*6*np.sin(i*2.6);dy=-8*max(0,np.sin(np.pi*min(1,since/5)));hh=7
    I=ov.put(I,icon(who,int(round(min(1,level)*hh)),on),x+dx,YM[who]+dy,1,buzz*7*np.sin(i*2.1),1. if on else .42)
    if text:
        R=rows(text,s,MOST)
        if len(R)>3:s=2;R=rows(text,s,MOST)                                              # long sentences: smaller, so that they stay under the sounds
        n=int(np.ceil(len(text)*done));n=len(text) if ' ' not in text[n:] else n+text[n:].index(' ');LH=10*s+6;y=YM[who]-LH*(len(R)-1)/2
        for r in R:
            a=words(r,s,(255,255,255),max(0,n));n-=len(r)+1;w=a.shape[1];I=ov.put(I,a,x+(40+w/2 if who=='me' else -40-w/2),y,1);y+=LH
    return I
def loud(x,rate=48000,fps=30):
    """a voice -> 0..1 per picture, quick up, slower down"""
    n=rate//fps;x=x[:len(x)//n*n].reshape(-1,n);e=20*np.log10(np.sqrt((x.astype('f8')**2).mean(1))+1e-6);v=np.clip((e+46)/34,0,1);o=[];q=0.
    for k in v:q=k if k>q else q*.72+k*.28;o.append(q)
    return np.array(o)
if __name__=='__main__':
    B=cv2.imread(sys.argv[2]) if len(sys.argv)>2 else np.full((H,W,3),90,'u1');S=[]
    for a in([('me',.9,'You\'re on the table!',1.,0),('fr',0,'',1,0)],[('me',0,'',1,0),('fr',.6,'Get off the table.',.7,0)],[('me',1,'Heh-heh-heh-heh-heh!',1.,1),('fr',0,'',1,0)],[('me',.5,"Another restaurant? What's wrong with the first one?",1.,0),('fr',.8,'This one has a view.',1,0)]):
        J=B
        for w,l,t,d,b in a:J=draw(J,3,w,l,t,d,b)
        S.append(J[860:])
    cv2.imwrite(sys.argv[1],np.vstack(S))
