import sys,os,glob,pickle,collections;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import nbt;np=nbt.np
W,OUT=sys.argv[1:3]
pal={};names=[]
forms=collections.Counter()
def pid(e):
    if isinstance(e,str): e={'Name':e}
    elif '' in e: e={'Name':e['']} if isinstance(e[''],str) else e['']
    forms[tuple(sorted(e.keys()))]+=1
    if 'Name' not in e:
        n=[k for k in e if k.lower() in('name','id','block')]; q=[k for k in e if k.lower() in('properties','state','props')]
        if not n: raise SystemExit(repr(e))
        e={'Name':e[n[0]],**({'Properties':e[q[0]]} if q else {})}
    k=e['Name']+('['+','.join(f'{a}={b}' for a,b in sorted(e['Properties'].items()))+']' if 'Properties' in e else '')
    if k not in pal: pal[k]=len(names);names.append(k)
    return pal[k]
pid({'Name':'minecraft:air'})
secs={};bes=[];biomes=collections.Counter();nch=0;status=collections.Counter();lights={}
for f in sorted(glob.glob(os.path.join(W,'dimensions/minecraft/overworld/region/r.*.mca'))):
    if ' (1)' in f: continue
    for c in nbt.region(f):
        nch+=1;status[c.get('Status')]+=1;cx,cz=c['xPos'],c['zPos']
        bes+=c.get('block_entities',[])
        for s in c['sections']:
            y=s['Y']
            if 'biomes' in s:
                for b in s['biomes']['palette']: biomes[b]+=1
            bs=s.get('block_states')
            if not bs: continue
            p=np.array([pid(e) for e in bs['palette']],np.uint16)
            if 'data' not in bs or len(p)==1: a=np.full(4096,p[0],np.uint16)
            else:
                bits=max(4,int(len(p)-1).bit_length());d=bs['data'].astype(np.uint64);n=64//bits
                sh=(np.arange(n,dtype=np.uint64)*np.uint64(bits))
                idx=((d[:,None]>>sh)&np.uint64((1<<bits)-1)).reshape(-1)[:4096].astype(np.int64);a=p[idx]
            secs[(cx,y,cz)]=a.reshape(16,16,16)
pickle.dump((secs,names,bes),open(OUT,'wb'),4)
print(forms);print('chunks',nch,status,'palette',len(names),'sections',len(secs),'BE',len(bes));print(biomes.most_common(20))
def flat(y):
    return 'minecraft:bedrock[]' if 0 else ('minecraft:bedrock' if y==-64 else 'minecraft:deepslate' if y<=0 else 'minecraft:stone' if y<=5 else 'minecraft:dirt' if y<=10 else 'minecraft:gravel' if y<=15 else 'minecraft:water' if y<=62 else 'minecraft:air')
fl={y:pal.get(flat(y),-1) for y in range(-64,320)}
print({y:fl[y] for y in(-64,-5,3,8,13,40,70)})
diff={};cnt=collections.Counter()
for (cx,sy,cz),a in secs.items():
    ref=np.array([fl[sy*16+i] for i in range(16)])[:,None,None]
    m=a!=ref;n=int(m.sum())
    if n:
        diff[(cx,sy,cz)]=n
        u,k=np.unique(a[m],return_counts=True)
        for i,j in zip(u,k):cnt[names[i].split('[')[0]]+=int(j)
cs=collections.Counter()
for (cx,sy,cz),n in diff.items(): cs[(cx,cz)]+=n
xs=[k[0] for k in cs];zs=[k[1] for k in cs];ys=[k[1] for k in diff]
print('modified chunks',len(cs),'X',min(xs)*16,max(xs)*16+15,'Z',min(zs)*16,max(zs)*16+15,'Ysec',min(ys)*16,max(ys)*16+15)
print('total changed',sum(cs.values()),'distinct blocks',len(cnt));print(cnt.most_common(400))
print(collections.Counter(b['id'] for b in bes))
