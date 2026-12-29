from clip3 import *
def pull(end,tgt,T,u0=.12,u1=.55,fov=(70,62)):
    # leaves the player's eyes, glides back to a third-person spot
    def g(t,u,c):
        m=c.me(t);eye=[m[0],m[1]+1.62,m[2]];k=sm((u-u0)/(u1-u0));e=[end[i]+.15*(u-.5)*(i!=1) for i in range(3)];p=mix(eye,e,k);yw,pi=aim(p,tgt) if k>.02 else (m[3],m[4])
        a,b=aim(e,tgt);yw=m[3]+wr(a-m[3])*k;pi=m[4]+(b-m[4])*k;return (*p,yw,pi,fov[0]+(fov[1]-fov[0])*k)
    return g
def glide(a,b,ta,tb,fov=55):
    def g(t,u,c):
        k=u*.6+.4*sm(u);p=mix(a,b,k);q=mix(ta,tb,k);y,pi=aim(p,q);return (*p,y,pi,fov)
    return g
SH={}
def mow(t0):
    w=W('jungle');o=[]
    for x in range(558,566):
        for z in range(678,690):
            for y in range(72,76):
                if w.g(x,y,z) in('short_grass','tall_grass','fern','large_fern','bush'):o.append((t0,f's {x} {y} {z} minecraft:air'))
    return o
def go(n):
    c=C(n)
    if n=='cave':
        SH['c3']=(4149,*shot(c,'c3',150,174,pull((452.45,65.95,351.0),(453.05,65.2,346.6),0),'minecraft:iron_pickaxe',mine(150),hide=9))
    if n=='jungle':
        SH['j3']=(7464,*shot(c,'j3',42,62,glide((560.2,72.85,681.6),(560.7,72.95,680.3),(564.3,73.55,682.1),(564.4,73.6,681.9),64),'minecraft:iron_axe',mine(42),extra=mow(42)))
        SH['j4']=(7464,*shot(c,'j4',188,208,glide((561.9,72.95,682.6),(560.0,73.05,682.5),(565.7,73.7,681.2),(565.4,75.2,681.2),68),'minecraft:iron_axe',mine(188),look=lambda t,y,p:(y+wr(70-y)*sm((t-195)/4),p+(-50-p)*sm((t-195)/4)),extra=mow(188)))
    if n=='village':
        V='villager:none:desert';m=[(4369,V)]
        SH['v3']=(10234,*shot(c,'v3',112,132,glide((-899.6,70.9,1404.7),(-896.9,71.0,1403.9),(-898.7,70.7,1409.2),(-895.6,70.9,1408.6),60),'minecraft:iron_sword',once((114,126)),mobs=m,extra=[(t,f'p minecraft:damage_indicator {x} 71.6 {z} 4 .25 .12') for t,x,z in((115,-897.4,1408.8),(127,-894.9,1408.2))]))
        g=[(4334,'iron_golem'),(4335,V),(4341,V),(4338,V)]
        SH['v4']=(10234,*shot(c,'v4',261,283,glide((-886.75,70.75,1416.9),(-886.95,70.6,1416.2),(-886.5,71.35,1410.0),(-885.0,73.3,1410.0),64),'minecraft:iron_sword',once((250,261)),mobs=g))
import pickle
for n in('cave','jungle','village'):go(n)
pickle.dump({k:(v[0],v[1]) for k,v in SH.items()},open(S+'opening/data/clip3.pkl','wb'))
def cmd(names,still):
    o='rd\t12\n'
    for n in names:
        tm,F,K=SH[n]
        if still:
            for j,u in enumerate(still):
                i=int(u*(F-1));k=K[i];o+=f'pup\t{n}\t{i}\nshot\tq_{n}{j}\t'+'\t'.join(f'{v:.3f}' for v in k[1:6])+f'\t{k[6]:.0f}\t14\t{tm}\n'
        else:o+=f'pup\t{n}\npath\t{n}\t30\t{F}\t40\t60\t{tm}\n'
    return o+'quit\n'
for w,ns in(('VC',['c3']),('VJ',['j3','j4']),('VV',['v3','v4'])):
    open(S+f'shots/cmd_{w}_t.txt','w').write(cmd(ns,(.3,.6,.97)));open(S+f'shots/cmd_{w}.txt','w').write(cmd(ns,None))
print({k:v[1] for k,v in SH.items()})
