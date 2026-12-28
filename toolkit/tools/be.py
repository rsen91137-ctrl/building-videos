import sys,os,pickle,glob,collections;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import nbt
secs,names,bes=pickle.load(open(sys.argv[1],'rb'))
def tx(m):
    if isinstance(m,str):return m
    if isinstance(m,dict):return tx(m.get('text',m.get('',''))) + ''.join(tx(e) for e in m.get('extra',[]))
    return str(m)
print('## signs')
for b in sorted(bes,key=lambda b:(b['x']//24,b['z']//24)):
    if 'sign' in b['id']:
        t=[' / '.join(filter(None,(tx(m).strip() for m in b.get(k,{}).get('messages',[])))) for k in('front_text','back_text')]
        if any(t):print((b['x'],b['y'],b['z']),' || '.join(filter(None,t)))
print('## others')
for i in ['minecraft:beacon','minecraft:enchanting_table','minecraft:jukebox','minecraft:lectern','minecraft:bell','minecraft:brewing_stand','minecraft:mob_spawner','minecraft:trial_spawner','minecraft:vault','minecraft:structure_block','minecraft:copper_golem_statue','minecraft:skull','minecraft:campfire','minecraft:smoker']:
    print(i,[(b['x'],b['y'],b['z']) for b in bes if b['id']==i][:16])
print('custom names',[(b['id'],b['x'],b['y'],b['z'],tx(b['CustomName'])) for b in bes if 'CustomName' in b][:30])
c=collections.defaultdict(list)
for f in glob.glob(sys.argv[2]+'/dimensions/minecraft/overworld/entities/*.mca'):
    if ' (1)' in f:continue
    for ch in nbt.region(f):
        for e in ch.get('Entities',ch.get('entities',[])):
            c[e['id']].append((tuple(round(float(v)) for v in e['Pos']),tx(e.get('CustomName','')),(e.get('Item') or e.get('item') or {}).get('id','') if isinstance(e.get('Item',e.get('item',{})),dict) else '',e.get('variant','')))
print('## entities',{k:len(v) for k,v in c.items()})
for k,v in c.items():print(k,v[:14] if k!='minecraft:item_frame' else v[:40])
