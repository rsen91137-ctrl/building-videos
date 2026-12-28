# ASCII floor plan at given heights: where is the floor, what stands where, where can a person walk.
# plan2d.py world.pkl WORKDIR x0 x1 z0 z1 y [y ...]     . air   ~ water   # natural stone   letters = blocks (legend at the end)
import region;import pickle,sys,numpy as np,string
W,O=sys.argv[1:3];secs,names,bes=pickle.load(open(W,'rb'));g=np.load(O+'/g.npy');X0,Z0,Y0=region.load(O);base=[n.split('[')[0][10:] for n in names]
x0,x1,z0,z1,*ys=map(int,sys.argv[3:]);solid={'stone','deepslate','diorite','andesite','granite','sandstone','sand','dirt','gravel','tuff','grass_block','netherrack'};key={};A=iter(string.ascii_letters+string.digits+'!@$%&*+=<>?/')
def ch(b):
    if b in('air','cave_air','structure_void'):return '.'
    if b=='light':return ','
    if b in solid:return '#'
    if b in('water','kelp','kelp_plant','seagrass','tall_seagrass','bubble_column'):return '~'
    if b not in key:key[b]=next(A,'^')
    return key[b]
for y in ys:
    print(f'-- y={y}  x {x0}..{x1}')
    for z in range(z0,z1+1):print(f'{z:4d} '+''.join(ch(base[g[y-Y0,z-Z0,x-X0]]) for x in range(x0,x1+1)))
print('  '.join(f'{v}={k}' for k,v in key.items()))
