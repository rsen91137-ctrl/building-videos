"""puts the lines of the script on the pictures of cut.py: every line gets its second in the film, and what does not fit is named"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lines import read,speak
from cut import CUT
GAP=.25
def where(C,t,after=0):
    """second in the part at which the recording's moment t is seen, the first one not before `after`"""
    p=0;best=None
    for c in C:
        if c['k']=='v' and c['a']-1e-6<=t<=c['b']+1e-6:
            q=p+(t-c['a'])/c['speed']
            if q>=after-.05:return q
            best=q
        p+=c['len']
    return best
def plan():
    O=[];T=0
    for p in read():
        K=CUT[p['n']];C=K['clips'];at=dict(K.get('at',{}));S=[sum(c['len'] for c in C[:i]) for i in range(len(C)+1)];cur=K.get('lead',.3);L=[];W=[]
        for w,en,zh,t in p['rows']:
            k=next((k for k in at if en.startswith(k)),0);q=None
            if k:
                a=at.pop(k);t=None
                if isinstance(a,str):q=S[int(a[1:])]+(.3 if w else 0)
                elif isinstance(a,tuple):cur+=a[1]
                elif a is not None:t=a
            if t is not None:
                q=where(C,t,cur-1.5)
                if q is None:W.append(f'"{en[:24]}": {t} is in no clip')
            if q is not None:
                if K.get('over') and q>cur-2.2:cur=q                                    # in a fight they shout over each other
                if cur-q>.5:W.append(f'"{en[:30]}" {cur-q:.1f} s late')
                cur=max(cur,q)
            if w:
                d=speak(en);L.append((w,en,zh,T+cur,T+cur+d));cur+=d+GAP
            else:L.append(('',en,zh,T+cur,T+cur))
        if cur-GAP>S[-1]+.05:W.append(f'talk runs {cur-GAP-S[-1]:.1f} s past the picture')
        W+=[f'no line begins with "{k}"' for k in at]
        O.append(dict(n=p['n'],name=p['name'],clips=C,at=T,len=S[-1],talk=cur-GAP,lines=L,warn=W));T+=S[-1]
    return O
if __name__=='__main__':
    O=plan()
    for p in O:print(f"{p['n']:>2} {p['name']}  {int(p['at']//60)}:{p['at']%60:04.1f}  picture {p['len']:.1f}  talk ends {p['talk']:.1f}",*(['\n      ! '+w for w in p['warn']]))
    print('all',round(sum(p['len'] for p in O),1),'s')
