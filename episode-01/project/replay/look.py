import sys;S=__import__('os').path.abspath(__file__+'/../..')+'/';sys.path[:0]=[S+'replay'];import act,struct,pickle,math,numpy as np
def acc(A,d):
    o={}
    for t,p,l in A['acc']:
        q=p+1
        if d[p]!=25:continue
        n=d[q];q+=1;o[t]=[struct.unpack_from('>dddff',d,q+32*i) for i in range(n)]
    return o
class W:
    def __init__(s,n):s.G=pickle.load(open(S+f'replay/data/{n}/grid.pkl','rb'))
    def g(s,x,y,z):
        c=s.G.get((x>>4,z>>4));return act.S4[c[(y+64)>>4,y&15,z&15,x&15]].split('[')[0].split(':')[1] if c is not None else '?'
    def set(s,x,y,z,st):
        c=s.G.get((x>>4,z>>4))
        if c is not None:c[(y+64)>>4,y&15,z&15,x&15]=IDX[st]
IDX={s:i for i,s in enumerate(act.S4)}
def ch(b):return {'air':'.','cave_air':'.','water':'~','stone':'#','grass_block':'G','dirt':'d','cobblestone':'c','jungle_log':'T','jungle_leaves':'%','vine':'v','sand':'s','sandstone':'S','torch':'i','wall_torch':'i','bush':'b','short_grass':',','tall_grass':';','fern':'f'}.get(b,b[0].upper() if b!='?' else '?')
