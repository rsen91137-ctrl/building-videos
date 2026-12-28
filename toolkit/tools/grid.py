import sys,os,pickle;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
secs,names,bes=pickle.load(open(sys.argv[1],'rb'))
xs=[k[0] for k in secs];zs=[k[2] for k in secs]
# natural
nat=set('minecraft:'+x for x in 'air cave_air void_air stone sandstone tuff diorite andesite granite sand bedrock deepslate water gravel dirt lava smooth_basalt calcite kelp kelp_plant seagrass tall_seagrass amethyst_block budding_amethyst amethyst_cluster large_amethyst_bud medium_amethyst_bud small_amethyst_bud glow_lichen obsidian bubble_column magma_block clay grass_block coal_ore iron_ore copper_ore gold_ore lapis_ore redstone_ore diamond_ore emerald_ore deepslate_coal_ore deepslate_iron_ore deepslate_copper_ore deepslate_gold_ore deepslate_lapis_ore deepslate_redstone_ore deepslate_diamond_ore deepslate_emerald_ore light bone_block dead_bush cactus sea_pickle cobweb short_grass short_dry_grass tall_dry_grass infested_stone infested_deepslate raw_iron_block raw_copper_block pointed_dripstone dripstone_block structure_void'.split())
man=np.array([n.split('[')[0] not in nat for n in names])
import collections
cc=collections.Counter()
pts=[]
for (cx,sy,cz),a in secs.items():
    m=man[a]
    if m.any():
        y,z,x=np.nonzero(m);pts.append(np.stack([x+cx*16,y+sy*16,z+cz*16,a[m]],1))
P=np.concatenate(pts);print(len(P),P[:,:3].min(0),P[:,:3].max(0))
np.save(sys.argv[2]+'/man.npy',P)
print('y hist');h=np.histogram(P[:,1],bins=range(-64,136,8));print([(int(b),int(c)) for b,c in zip(h[1],h[0])])
# cluster at 32 blocks
u=collections.Counter(map(tuple,(P[:,[0,2]]//32*32).tolist()))
X=sorted({k[0] for k in u});Z=sorted({k[1] for k in u})
print('      '+''.join('%6d'%x for x in X))
for z in Z: print('%6d'%z+''.join('%6s'%(u.get((x,z)) or '.') for x in X))
