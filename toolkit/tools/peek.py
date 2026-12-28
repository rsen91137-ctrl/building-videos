import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import nbt
seen=0
for c in nbt.region(sys.argv[1]):
    for s in c['sections']:
        p=s.get('block_states',{}).get('palette',[])
        if len(p)>6: print(list(c.keys()));print(s.keys(),s['biomes']);print(p[:12]);seen+=1;break
    if seen>2:break
