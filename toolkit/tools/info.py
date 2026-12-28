import sys,os,pprint,glob;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import nbt
W=sys.argv[1]
np=nbt.np;np.set_printoptions(threshold=20)
for f in ['level.dat','data/minecraft/world_gen_settings.dat','data/minecraft/weather.dat','data/minecraft/world_clocks.dat','data/fabric/registry_entries.dat']+[os.path.relpath(p,W) for p in glob.glob(os.path.join(W,'players/data/*.dat'))]:
    print('==',f);pprint.pprint(nbt.load(open(os.path.join(W,f),'rb').read()),width=150,compact=True)
