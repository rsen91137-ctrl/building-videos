# does everybody stand on the floor? feet.py : for each figure of each shot, the height of the feet above the block under them
import numpy as np
from shots import *
from base import state
AIR=('air','cave_air','light','water','bubble_column','structure_void','kelp','kelp_plant','seagrass','tall_seagrass')
def top(x,y,z):
    for k in range(int(np.floor(y+.55)),int(y)-12,-1):
        s=state(int(np.floor(x)),k,int(np.floor(z)));n=s.split('[')[0].replace('minecraft:','')
        if n in AIR or n.endswith(('candle','candles','chain','torch','_fan','sapling','fern','grass','button','_sign','fence_gate','banner')) or 'pressure' in n or n in('lantern','soul_lantern'):continue
        h=.5 if ('slab' in n and 'type=bottom' in s) else .0625 if n.endswith('carpet') else .5 if 'stairs' in n and 'half=bottom' in s else 1.
        if k+h<=y+.55:return k+h
    return None
for n,s in SH.items():
    L=(s['b1']-s['b0'])*T
    for g in s['fig']:
        if g.pose not in(0,1) and not callable(g.pos):continue
        r=[]
        for t in np.linspace(0,L,13):
            p=g.pos(t) if callable(g.pos) else g.pos;h=top(*p);r.append(None if h is None else round(float(p[1]-h),2))
        if any(v is None or abs(v)>.12 for v in r):print(n,'FR' if g.who==FR else 'ME','pose',g.pose,r)
