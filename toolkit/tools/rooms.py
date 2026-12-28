import sys,pickle,collections,numpy as np
secs,names,bes=pickle.load(open(sys.argv[1],'rb'));P=np.load(sys.argv[2]+'/man.npy')
base=np.array([n.split('[')[0][10:] for n in names])
u=collections.defaultdict(collections.Counter)
for x,y,z,b in P.tolist():u[(x//24*24,y//16*16,z//24*24)][base[b]]+=1
for k,c in sorted(u.items(),key=lambda t:-sum(t[1].values())):
    n=sum(c.values())
    if n<150:continue
    print(k,n,', '.join(f'{a}:{b}' for a,b in c.most_common(11)))
def where(*w):
    for n in w:
        q=[tuple(p[:3]) for p in P.tolist() if base[p[3]]==n]
        q=sorted({(x//8*8,y//8*8,z//8*8) for x,y,z in q});print(n,q[:20])
where('smoker','campfire','white_bed','conduit','beacon','bookshelf','slime_block','chiseled_tuff_bricks','light_blue_stained_glass','jungle_door','scaffolding','netherite_block','loom','brain_coral_block','black_stained_glass','bamboo','decorated_pot')
