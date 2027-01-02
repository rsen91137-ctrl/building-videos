"""act 4 on its time line: every clip and every line gets its place, the lines at their real length. python3 scene.py [parts] prints it and names what does not fit"""
import sys,os,re,json,hashlib;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import say
from lines import read,speak
import edit;from edit import EDIT
F=30;Z=os.path.dirname(os.path.abspath(__file__))+'/';VO=Z+'voice/';PRE=Z+'voice/ready/'
plain=lambda t:re.sub(r'\(.*?\)\s*','',t).replace('\u2014','-').replace('\u2019',"'").replace('\u201c','"').replace('\u201d','"').strip()
# lines that must not be longer than this (they are hit by a fist, or the next one interrupts them)
ROOM={'09_09_fr':.34,'09_10_fr':.5,'09_11_fr':.68,'19_04_me':1.15,'19_05_me':.85,'19_06_fr':1.0,'19_07_me':2.0,'19_08_me':1.25,'19_10_fr':2.4,'19_12_me':1.2,'19_13_me':1.9,'19_14_me':1.6,'19_15_fr':1.0,'20_06_me':1.7,'20_09_fr':1.5}
SHARE={}
def sound(i):
    """the line, trimmed, at its loudness; kept as a file so that every process hears the same"""
    p=VO+i+'.wav'
    if not os.path.exists(p):return None
    q=PRE+i+f'_{int(os.path.getmtime(p))}_{int(100*ROOM.get(i,0))}.npy'
    if os.path.exists(q):return np.load(q)
    os.makedirs(PRE,exist_ok=True);[os.remove(PRE+f) for f in os.listdir(PRE) if f.startswith(i+'_')]
    x=say.level(say.tight(say.load(p),.34));x=say.fit(x,ROOM[i],1.45)[0] if i in ROOM else x;np.save(q,x.astype('f4'));return x
def words(x):
    """share of the sound that has been spoken, per picture: silences do not count"""
    n=1600;e=np.array([np.abs(x[i:i+n]).max() for i in range(0,len(x),n)]);c=np.cumsum(e>.06*e.max());return c/max(1,c[-1])
def where(C,S,t,after):
    best=None
    for c,s in zip(C,S):
        if c['k']=='v' and s is not None and c['a']-1e-6<=t<=c['b']+1e-6:
            q=s+(t-c['a'])/c['speed'];best=q
            if q>=after-.05:return q
    return best
def holds(C,S,t,cur):
    """the first clip that shows the moment t and is not over yet"""
    H=[j for j,c in enumerate(C) if c['k']=='v' and c['a']-1e-6<=t<=c['b']+1e-6];return next((j for j in H if S[j] is None or S[j]+(t-C[j]['a'])/C[j]['speed']>cur-1.5),H[-1] if H else None)
def build(only=None):
    O=[];T=0.
    for p in read():
        K=EDIT[p['n']];C=[dict(c) for c in K['clips']];at=dict(K.get('at',{}));S=[0.]+[None]*len(C);W=[];L=[];cur=K.get('lead',.3);last=None;now=0
        def close(j,end):                                                            # fixes the lengths of all clips before clip j
            nonlocal now
            while now<j:
                c=C[now]
                if c['len'] is None:c['len']=max(c['least'],end-S[now]+c['tail'])
                S[now+1]=S[now]+c['len'];now+=1
        def reach(j,end):                                                            # those of fixed length do not wait
            while now<len(C) and C[now]['len'] is not None:close(now+1,end)
            if now<j:close(j,end);reach(j,end)
        reach(0,0);R=[];k=0
        for w,en,zh,t in p['rows']:
            if w:R.append((w,en,t,f"{p['n']:02d}_{k:02d}_{w}"));k+=1
        for w,en,t,i in K.get('add',[]):R.append((w,en,t,i))
        if 'add' in K:
            a=[r for r in R if r[0]=='both'][0];b=R.index(a);N=R[-len(K['add']):];R=R[:b]+N+R[b+1:-len(K['add'])]
        for w,en,t,i in R:
            s=plain(en)
            if w not in('me','fr') or not s.strip('. ') or any(s.startswith(o) for o in K.get('off',[])):continue
            x=sound(i);d=len(x)/say.R if x is not None else speak(en);q=None;key=next((a for a in at if s.startswith(a)),0);gap=.5 if s.startswith('...') else .16 if last!=w else .24
            if key:
                a=at.pop(key);t=None
                if isinstance(a,str):a=(a,0.)
                if isinstance(a,tuple) and a[0]=='+':cur+=a[1]
                elif isinstance(a,tuple):j=int(a[0][1:]);reach(j,cur);q=S[j]+a[1]
                elif a is not None:t=a
            if t is not None:
                j=holds(C,S,t,cur)
                if j is None:W.append(f'"{s[:24]}": {t} is in no clip')
                else:reach(j,cur);q=where(C,S,t,cur-1.5)
            b=cur+(gap if last else 0)
            if q is not None:
                if K.get('over') and q>b-2.2:b=q
                else:
                    if b-gap-q>.5:W.append(f'"{s[:30]}" {b-q:.1f} s late')
                    b=max(b-gap+.05,q)
            L.append(dict(id=i,who=w,text=s,raw=en,at=b,len=d,real=x is not None));cur=b+d;last=w
        reach(len(C),cur)
        if cur>S[-1]+.02:W.append(f'talk runs {cur-S[-1]:.1f} s past the picture')
        W+=[f'no line begins with "{a}"' for a in at]
        for c,s in zip(C,S):c['at']=T+s
        for l in L:l['at']+=T
        g=[(round(b['at']-T-(a['at']-T+a['len']),1),b['text'][:22]) for a,b in zip(L,L[1:]) if b['at']-a['at']-a['len']>3.2]
        if L and S[-1]-(L[-1]['at']-T+L[-1]['len'])>2.5:g.append((round(S[-1]-(L[-1]['at']-T+L[-1]['len']),1),'end'))
        O.append(dict(n=p['n'],name=p['name'],at=T,len=S[-1],clips=C,lines=L,warn=W,quiet=g));T+=S[-1]
    return O
_B=None
def film():
    global _B
    if _B is None:_B=build()
    return _B
def clips():
    """all clips of the film one after the other, with their first and last picture"""
    C=[dict(c,part=p['n'],no=j) for p in film() for j,c in enumerate(p['clips'])]
    for c in C:
        c['i0']=round(c['at']*F);c['i1']=round((c['at']+c['len'])*F);g=edit.LIGHT.get((c['part'],c['no']),edit.LIGHT.get(c['part']))
        if g and c['k'] in 'vf' and c['gamma']==1:c['gamma']=g
    return C
def lines():return [l for p in film() for l in p['lines']]
def clip(n,j):return [p for p in film() if p['n']==n][0]['clips'][j]
def say_at(n,s,k=0):
    """second at which the (k-th) line of part n that begins with s starts"""
    X=[l for p in film() if p['n']==n for l in p['lines'] if l['text'].startswith(s)]
    if len(X)<=k:raise SystemExit(f'part {n}: no line begins with "{s}"')
    return X[k]['at']
def rec(n,t,after=0.):
    """film second of the recording's moment t in part n"""
    p=[p for p in film() if p['n']==n][0];return where(p['clips'],[c['at'] for c in p['clips']],t,after)
def takes():
    """close-ups that are shorter than what is talked over them"""
    import subprocess
    for c in clips():
        if c['k']=='i':
            f=Z+'../showcase/takes_1080/'+c['name']+'.mp4'
            d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout or 0) if os.path.exists(f) else 0
            print(f"{c['part']:>3} {c['name']:7s} needs {c['a']+c['len']:.1f} has {d:.1f}",'' if d>=c['a']+c['len']+.02 else '   <- too short' if d else '   (not filmed yet)')
if __name__=='__main__' and sys.argv[1:]==['takes']:takes();sys.exit()
if __name__=='__main__':
    N=[int(a) for a in sys.argv[1:]]
    for p in film():
        if N and p['n'] not in N:continue
        print(f"{p['n']:>2} {p['name']}  {int(p['at']//60)}:{p['at']%60:04.1f}  {p['len']:.1f} s  {sum(l['real'] for l in p['lines'])}/{len(p['lines'])} voices",*(['\n      ! '+w for w in p['warn']]),*([f'\n      . quiet {a} s before "{b}"' for a,b in p['quiet']]))
        if N:
            for c in p['clips']:print('      ',c['k'],c.get('name',''),c.get('a'),f"{c['at']-p['at']:.1f}+{c['len']:.1f}")
            for l in p['lines']:print(f"        {l['at']-p['at']:6.2f} {l['len']:.2f} {l['id']} {l['text'][:70]}")
    print('all',round(sum(p['len'] for p in film())/60,2),'min')
