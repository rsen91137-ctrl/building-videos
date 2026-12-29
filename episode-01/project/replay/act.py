import sys,struct,pickle,collections
S=__import__('os').path.abspath(__file__+'/../..')+'/';ENT=dict((int(a),b) for a,b in(l.split() for l in open(S+'replay/data/v264/states.txt.ent')));ITM=dict((int(a),b) for a,b in(l.split() for l in open(S+'replay/data/v264/states.txt.item')));S4=[l.strip() for l in open(S+'replay/data/v264/states.txt')]
def load(n):
    R=S+'replay/data/'+n+'/';d=open(R+'x/c0.flashback','rb').read();ev=pickle.load(open(R+'ev.pkl','rb'));T=pickle.load(open(R+'T.pkl','rb'))
    def rd(p):
        r=s=0
        while 1:
            b=d[p];p+=1;r|=(b&127)<<s;s+=7
            if b<128:return r,p
    def pos(p):
        v=struct.unpack_from('>q',d,p)[0];x=v>>38;y=(v<<52&(2**64-1));y=(y-2**64 if y>>63 else y)>>52;z=(v<<26&(2**64-1));z=(z-2**64 if z>>63 else z)>>38;return x,y,z
    A=dict(T=T,type={},upd=[],crack=[],swing=[],hurt=[],dmg=[],event=[],gone=[],levent=[],acc=[],time=[],me=None,snap=collections.Counter(),equip=[],raw=collections.Counter())
    for ins,t,a,p,l in ev:
        e=p+l
        if a=='create_local_player':A['me']=(d[p:p+16].hex(),)+struct.unpack_from('>ddd',d,p+16);continue
        if a.startswith('accurate'):A['acc'].append((t,p,l));continue
        if a!='game_packet':continue
        i,q=rd(p);tt=-1 if ins else t;A['raw'][i]+=1
        if i==1:
            k,q=rd(q);u=d[q:q+16].hex();q+=16;ty,q=rd(q);A['type'][k]=(ENT.get(ty),struct.unpack_from('>ddd',d,q),tt)
        elif i==9:
            P=pos(q);s,q=rd(q+8);A['upd'].append((tt,P,S4[s]))
        elif i==87:
            v=struct.unpack_from('>q',d,q)[0];q+=8;sx=v>>42;sz=(v>>20)&0x3fffff;sz-=(sz>>21)<<22;sy=v&0xfffff;sy-=(sy>>19)<<20;c,q=rd(q)
            for _ in range(c):
                w,q=rd(q);s=w>>12;o=w&4095;A['upd'].append((tt,(sx*16+(o>>8),sy*16+(o&15),sz*16+(o>>4&15)),S4[s]))
        elif i==6:
            k,q=rd(q);A['crack'].append((tt,k,pos(q),d[q+8]))
        elif i==3:
            k,q=rd(q);A['swing'].append((tt,k,d[q:e].hex()))
        elif i==44:
            k,q=rd(q);A['hurt'].append((tt,k,struct.unpack_from('>f',d,q)[0]))
        elif i==26:
            k,q=rd(q);y,q=rd(q);A['dmg'].append((tt,k,y,d[q:e].hex()))
        elif i==35:
            k=struct.unpack_from('>i',d,q)[0];A['event'].append((tt,k,d[q+4]))
        elif i==79:
            c,q=rd(q)
            for _ in range(c):k,q=rd(q);A['gone'].append((tt,k))
        elif i==48:
            ty=struct.unpack_from('>i',d,q)[0];A['levent'].append((tt,ty,pos(q+4),struct.unpack_from('>i',d,q+12)[0]))
        elif i==116 and len(A['time'])<3:A['time'].append((tt,d[q:e].hex()))
        elif i==105:
            k,q=rd(q);A['equip'].append((tt,k,d[q:e][:12].hex()))
    return A,d
if __name__=='__main__':
    for n in sys.argv[1:]:
        A,d=load(n);print('==',n,A['me']);tk=sorted(A['T'])
        t,p,l=A['acc'][0];print('acc',len(A['acc']),A['acc'][0][0],A['acc'][-1][0],l,d[p:p+min(l,70)].hex())
        C=collections.Counter(k for _,k,_ in A['swing']);print('swingers',C.most_common(4));print('updates',len(A['upd']),[(t,P,s.split(':')[1][:26]) for t,P,s in A['upd'] if t>=0 and 'air' in s][:24])
        print('cracks',len(A['crack']),collections.Counter(k for _,k,_,_ in A['crack']).most_common(3));print('hurt',[(t,k,A['type'].get(k,('?',))[0]) for t,k,_ in A['hurt']][:30]);print('events',[(t,k,A['type'].get(k,('?',))[0],e) for t,k,e in A['event'] if t>=0][:20]);print('2001s',[(t,P) for t,ty,P,_ in A['levent'] if ty==2001][:20]);print('time',A['time'][:2])
        x0=A['me'][1:4]
        for k,v in A['T'].items():
            a=v[min(v)]
            if k not in A['type']:print('no-type entity',k,len(v),[round(q,2) for q in a[:6]])
