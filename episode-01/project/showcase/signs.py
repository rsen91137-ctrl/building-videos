# which signs can be read in which shot ; run it before filming: a sign is small on the plan and large in full HD.   needs CAVE_WORK (world.pkl, g.npy of the save) and the .key files of shots.py
import numpy as np,pickle,os
import shots
W=os.environ['CAVE_WORK'];secs,names,bes=pickle.load(open(W+'/world.pkl','rb'));g=np.load(W+'/g.npy');base=[n.split('[')[0][10:] for n in names]
thin=np.array([b in('air','cave_air','void_air','water','structure_void','light','bubble_column','kelp','kelp_plant','seagrass','tall_seagrass') or any(k in b for k in('glass','sign','torch','candle','chain','lantern','pane','vine','carpet','trapdoor','fence','bars','rod','flower','bush')) for b in base])
def tx(m):return m if isinstance(m,str) else tx(m.get('text',m.get('','')))+''.join(tx(e) for e in m.get('extra',[])) if isinstance(m,dict) else str(m)
S={}
for b in bes:
    if 'sign' in b['id']:
        t=' || '.join(filter(None,(' '.join(filter(None,(tx(m).strip() for m in b.get(k,{}).get('messages',[])))) for k in('front_text','back_text'))))
        if t:S[b['x'],b['y'],b['z']]=t
print(len(S),'signs with text')
for n,s in shots.SH.items():
    K=np.array([[float(c) for c in l.split()] for l in open(shots.D+f'shots/{n}.key')])
    for q0,t in S.items():
        hit=[]
        for k in K[::max(1,len(K)//24)]:
            d=np.array(q0)+.5-k[1:4];r=np.linalg.norm(d)
            if r>40:continue
            y,p=np.radians(k[4:6]);f=np.array([-np.sin(y)*np.cos(p),-np.sin(p),np.cos(y)*np.cos(p)]);rt=np.array([-np.cos(y),0,-np.sin(y)]);up=np.cross(rt,f);up*=np.sign(up[1]);w=d@f;v=np.tan(np.radians(k[6])/2)
            if w<=0 or abs(d@rt/w/v)>1.87 or abs(d@up/w/v)>1.1:continue
            L=[tuple(np.floor(k[1:4]+d*u).astype(int)) for u in np.linspace(0,1,int(r*6))[:-5]]
            if all(c==q0 or thin[g[c[1]+64,c[2]+208,c[0]+176]] for c in L):hit.append(round(float(r),1))
        if hit:print(f'{n:7s} {t}   nearest {min(hit)} blocks')
