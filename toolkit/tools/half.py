# half-block occupancy grid that respects slabs, stairs, trapdoors, doors ...  -> WORK/occ2.npy (True = solid), axes y,z,x
import sys,numpy as np,pickle
O=sys.argv[1];secs,names,_=pickle.load(open(O+'/world.pkl','rb'));g=np.load(O+'/g.npy')
S={'north':(1,0),'south':(1,1),'west':(2,0),'east':(2,1)};OP={'north':'south','south':'north','west':'east','east':'west'}
thin=('torch','button','carpet','coral_fan','candle','sign','tripwire','potted','bush','pressure','banner','lever','glow_lichen','redstone_wire','ladder','vine','flower','fern','grass','rail','structure_void','light','end_rod','tulip','orchid','allium','bluet','daisy','poppy','dandelion','sapling','mushroom','sprouts','roots','repeater','comparator','string','petals','litter','item_frame','turtle_egg','sea_pickle','dead_','_coral','seagrass')
def shape(n):
    n=n[10:];b,_,pr=n.partition('[');pr=dict(q.split('=') for q in pr.rstrip(']').split(',') if '=' in q);a=np.ones((2,2,2),bool)
    if b in('air','cave_air','void_air'):return ~a
    if pr.get('waterlogged')=='true' or 'water' in b or b in('kelp','kelp_plant','seagrass','tall_seagrass','bubble_column','lava'):return a
    if '_slab' in b:
        t=pr.get('type','bottom')
        if t=='bottom':a[1]=0
        if t=='top':a[0]=0
        return a
    if b.endswith('stairs'):
        lo=pr.get('half','bottom')=='bottom';k=1 if lo else 0
        if 'inner' in pr.get('shape',''):return a
        ax,s=S[pr.get('facing','north')];q=np.moveaxis(a,ax,0);q=a.copy();idx=[k,slice(None),slice(None)];idx[ax]=1-s;q[tuple(idx)]=0;return q
    if b.endswith('trapdoor'):
        if pr.get('open')=='true':ax,s=S[OP[pr.get('facing','north')]];q=~a;i=[slice(None)]*3;i[ax]=s;q[tuple(i)]=1;return q
        q=~a;q[0 if pr.get('half','bottom')=='bottom' else 1]=1;return q
    if b.endswith('_door'):return ~a # opened for the camera
    if b.endswith('_bed'):a[1]=0;return a
    if 'coral_block' in b:return a
    if b=='fire' or any(t in b for t in thin):return ~a
    return a
T=np.array([shape(n) for n in names]);Y,Z,X=g.shape;o=T[g];occ=o.transpose(0,3,1,4,2,5).reshape(Y*2,Z*2,X*2);np.save(O+'/occ2.npy',occ);print(occ.shape,occ.mean())
