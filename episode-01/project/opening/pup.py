import numpy as np
from PIL import Image
S=__import__('os').path.abspath(__file__+'/../..')+'/';K=.9375/16
def ry(a):c,s=np.cos(a),np.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rx(a):c,s=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def rz(a):c,s=np.cos(a),np.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def skins():
    a=np.array(Image.open(S+'opening/tex/steve.png').convert('RGBA'));base=a.copy()
    def put(f,x):Image.fromarray(x).save(S+'shots/'+f)
    dk=[44,26,14,255];lip=[95,38,30,255];bd=[112,70,48,255];sk=a[11,11].tolist();w=[255,255,255,255];p=[82,61,137,255]
    def brow(f,mode):
        f=f.copy()
        if mode=='think':
            f[11,9]=f[11,10]=dk;f[10,13]=f[10,14]=dk
            f[12,9]=w;f[12,10]=p;f[12,13]=w;f[12,14]=p
            for x in range(10,14):f[14,x]=bd
            f[14,11]=f[14,12]=lip;f[13,13]=lip
        if mode=='idea':
            f[10,9]=f[10,10]=f[10,13]=f[10,14]=dk
            for x in(9,10,13,14):f[11,x]=w
            f[12,9]=w;f[12,10]=p;f[12,13]=p;f[12,14]=w;f[11,10]=p;f[11,13]=p
            for x in range(10,14):f[14,x]=[250,245,240,255]
            f[13,10]=f[13,13]=lip
        return f
    def cut(f,keep):
        f=f.copy()
        for x0,y0 in((40,16),(32,48),(40,32),(48,48)):
            if keep=='up':f[y0+4+7:y0+16,x0:x0+16]=0;f[y0:y0+4,x0+8:x0+12]=0
            else:
                f[y0+4:y0+4+5,x0:x0+16]=0;f[y0:y0+4,x0+4:x0+8]=0
        if keep=='fore':
            m=np.zeros((64,64),bool)
            for x0,y0 in((40,16),(32,48)):m[y0:y0+16,x0:x0+16]=1
            f[~m]=0
        return f
    put('st_think_up.png',cut(brow(a,'think'),'up'));put('st_fore.png',cut(a,'fore'));put('st_idea.png',brow(a,'idea'));put('st_think.png',brow(a,'think'));put('st.png',base)
SK=['skin 0 st.png wide','skin 1 st_think_up.png wide','skin 2 st_fore.png wide','skin 3 st_idea.png wide','skin 4 st_think.png wide','skin 5 ../../../toolkit/skin/me.png wide','skin 6 ../../../toolkit/skin/friend.png wide']
def world(pos,yaw,c):
    f=np.radians(yaw);c=np.asarray(c,float)*K
    return np.array([pos[0]+c[0]*np.cos(f)-c[2]*np.sin(f),pos[1]+c[1],pos[2]+c[0]*np.sin(f)+c[2]*np.cos(f)])
def ang(d):
    d=np.asarray(d,float)/np.linalg.norm(d);m=(d[0],-d[1],-d[2]);return -np.arccos(np.clip(m[1],-1,1)),np.arctan2(-m[0],-m[2])
def ik(s,t,l1,l2,pole):
    d=t-s;L=min(np.linalg.norm(d),l1+l2-.01);u=d/np.linalg.norm(d);a=(l1*l1-l2*l2+L*L)/(2*L);h=np.sqrt(max(0,l1*l1-a*a));p=pole-u*np.dot(pole,u);p/=np.linalg.norm(p);return s+u*a+p*h
def row(f,i,pos,body,head,pitch,crouch=0,swing=-1,hurt=0,walk=0,arms=None,roll=0,skin=0,parts='a',item='-'):
    a=arms if arms is not None else [0]*6
    return f'{f} {i} {pos[0]:.4f} {pos[1]:.4f} {pos[2]:.4f} {body:.2f} {head:.2f} {pitch:.2f} {crouch} {swing:.3f} {hurt:.2f} {walk:.2f} {int(arms is not None)} '+' '.join(f'{x:.4f}' for x in a)+f' {roll:.4f} {skin} {parts} {item}'
def think(f,pos,body,head,pitch,roll=.07,base=0):
    """chin on the right hand, left forearm under the elbow: three figures"""
    R=ry(-np.radians(head-body))@rx(np.radians(pitch))@rz(-roll);chin=np.array([0,24.,0])
    hand=chin+R@np.array([-1.5,-1.3,5.0]);sR=np.array([-6,22,0.]);e=ik(sR,hand,4.6,6.2,np.array([-.45,-1,.35]))
    sL=np.array([6,22,0.]);t=e+np.array([1.0,-1.4,1.2]);e2=ik(sL,t,4.6,6.2,np.array([.5,-1,.35]))
    a1,a2=ang(e-np.array([-5,22,0.])),ang(e2-np.array([5,22,0.]));out=[row(f,base,pos,body,head,pitch,arms=[*a1,0,*a2,0],roll=roll,skin=1)]
    for i,h,el,sg in((1,hand,e,-1),(2,t,e2,1)):
        d=(h-el)/np.linalg.norm(h-el);x,y=ang(d);off=sg*np.array([np.cos(y),0,np.sin(y)]);piv=h-10*d-off
        p=world(pos,body,piv)-world([0,0,0],body,[sg*5,22,0]);out.append(row(f,base+i,p,body,body,0,arms=[x,y,0,x,y,0],skin=2,parts='r' if sg<0 else 'l'))
    return out
def van(f,pos,body,head,pitch,raise_=1.,roll=.07,base=0,item='-',tgt=(-.6,22.6,7.6)):
    """unmodified Steve: one-piece arm, the hand comes up under the chin (raise_ 0..1)"""
    a=np.array(tgt)-np.array([-6,22,0.]);b=np.array([-.3,-10,.4]);d=b/np.linalg.norm(b)*(1-raise_)+a/np.linalg.norm(a)*raise_
    if raise_*(1-raise_)>0:d=d+np.array([-.25,0,.55])*raise_*(1-raise_)*2
    x,y=ang(d);return [row(f,base,pos,body,head,pitch,arms=[x,y,0,.05,0,-.05],roll=roll,skin=0,item=item)]
if __name__=='__main__':skins()
