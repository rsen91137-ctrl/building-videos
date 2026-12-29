# registry order (biomes, entity types) from the configuration packets of a replay
import pickle,sys
R=__import__('os').path.abspath(__file__+'/../../fb')+'/'
def vi(d,p):
    r=s=0
    while 1:
        b=d[p];p+=1;r|=(b&127)<<s;s+=7
        if b<128:return r,p
def biomes(n):
    d=open(R+n+'/x/c0.flashback','rb').read();out={}
    for ins,t,a,p,l in pickle.load(open(R+n+'/ev.pkl','rb')):
        if a!='configuration_packet':continue
        i,q=vi(d,p)
        if i!=7:continue
        k,q=vi(d,q);name=d[q:q+k].decode();q+=k;c,q=vi(d,q);out[name]=(q,p+l,c)
    return d,out
if __name__=='__main__':
    for n in('cave','jungle','village'):
        d,o=biomes(n);print(n,{k:v[2] for k,v in o.items()})
        q,e,c=o['minecraft:worldgen/biome'];L=[]
        try:
            for _ in range(c):
                k,q=vi(d,q);L.append(d[q:q+k].decode());q+=k;f=d[q];q+=1
                if f:raise ValueError('inline nbt')
            print(q==e,L[:5],len(L))
        except Exception as x:print('ERR',x,L[:3])
