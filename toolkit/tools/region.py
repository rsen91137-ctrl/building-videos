# Which part of the world the block grid (g.npy) covers. dense.py writes it, every other tool reads it.
import os,numpy as np
def load(O):
    f=O+'/region.npy';return tuple(np.load(f).tolist()) if os.path.exists(f) else (-176,-208,-64)
