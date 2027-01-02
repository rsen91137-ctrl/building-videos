"""what I heard: a Flashback export has no sound, but the replay knows every one - which, where, how loud, how high, in which twentieth of a second. They are played again from the game's own files, as far away and on the side on which they were.
python3 ears.py PACKETS.pkl SOUNDS.txt INDEX.json ME   once: packets {'ev':[(tick,id,bytes)],'T':{entity:[(tick,x,y,z,yaw,..)]}}, the numbered names of that version (BuiltInRegistries.SOUND_EVENT), the game's list of files, my entity number -> ../replay/data/ears.pkl, and the missing files into snd/ (never commit them)
import ears ; ears.heard(a, seconds) -> stereo, 48000 a second"""
import sys,os,pickle,json,struct,subprocess,hashlib,urllib.request,numpy as np
_d=os.path.dirname(os.path.abspath(__file__));DATA=_d+'/../replay/data/ears.pkl';SND=_d+'/snd/';R=48000;WEB='https://resources.download.minecraft.net/';SOUND,ENT=120,119       # the two packets in 26.4
def vi(b,q):
    r=s=0
    while 1:
        c=b[q];q+=1;r|=(c&127)<<s;s+=7
        if c<128:return r,q
def build(pk,names,index,who):
    P=pickle.load(open(pk,'rb'));N=dict((int(a),b.split(':')[1]) for a,b in (l.split() for l in open(names)));T={k:np.array([r[:5] for r in v],float) for k,v in P['T'].items()};me=T[int(who)];E=[]
    for t,i,d in P['ev']:
        if i not in(SOUND,ENT):continue
        h,q=vi(d,0)
        if not h:continue
        c,q=vi(d,q)
        if i==SOUND:p=np.array(struct.unpack_from('>iii',d,q))/8;q+=12
        else:
            e,q=vi(d,q)
            if e not in T:continue
            p=np.array([np.interp(t,T[e][:,0],T[e][:,j]) for j in(1,2,3)])
        v,r=struct.unpack_from('>ff',d,q);E.append((t/20,N[h-1],*p.tolist(),v,r,int.from_bytes(d[q+8:q+16],'big')))
    o=json.load(open(index))['objects'];get=lambda k:urllib.request.urlopen(WEB+o[k]['hash'][:2]+'/'+o[k]['hash']).read();J=json.loads(get('minecraft/sounds.json'));V={}
    def files(n,v=1.,p=1.,w=1,deep=0):
        L=[]
        for s in J.get(n,{}).get('sounds',[]):
            s={'name':s} if isinstance(s,str) else s;a=s['name'].split(':')[-1];v2,p2,w2=v*s.get('volume',1.),p*s.get('pitch',1.),w*s.get('weight',1)
            L+=files(a,v2,p2,w2,deep+1) if s.get('type')=='event' and deep<4 else [(a,v2,p2,w2,s.get('attenuation_distance',16))]
        return L
    for n in {e[1] for e in E}:V[n]=files(n)
    os.makedirs(SND,exist_ok=True);c=0
    for a in sorted({x[0] for l in V.values() for x in l}):
        f=SND+a.replace('/','_')+'.ogg';k=f'minecraft/sounds/{a}.ogg'
        if os.path.exists(f) or k not in o:continue
        b=get(k);assert hashlib.sha1(b).hexdigest()==o[k]['hash'];open(f,'wb').write(b);c+=1
    pickle.dump(dict(E=E,V=V,me=me),open(DATA,'wb'));print(len(E),'sounds,',len(V),'kinds,',c,'files fetched ; no file:',[n for n,l in V.items() if not l])
_D=None;_C={}
def ogg(a):
    if a not in _C:
        f=SND+a.replace('/','_')+'.ogg';_C[a]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ar','48000','-ac','1','-'],capture_output=True).stdout,'<f4') if os.path.exists(f) else np.zeros(1,'f4')
    return _C[a]
SOFT={'block.piston.extend':.45,'block.piston.contract':.45,'entity.player.attack.nodamage':.7}                       # the lift: three hundred pistons in half a minute
def heard(a,d,pre=2.5):
    global _D
    if _D is None:_D=pickle.load(open(DATA,'rb'));_D['t']=np.array([e[0] for e in _D['E']])
    n=int(d*R);O=np.zeros((n,2),'f4');M=_D['me'];last={}
    for j in range(np.searchsorted(_D['t'],a-pre),np.searchsorted(_D['t'],a+d)):
        t,name,x,y,z,v,r,seed=_D['E'][j];L=_D['V'].get(name)
        if not L:continue
        w=np.array([l[3] for l in L],float);f,fv,fp,_,far=L[int(np.random.default_rng(seed&0xffffffff).choice(len(L),p=w/w.sum()))];k=t*20;ex,ey,ez,yaw=[np.interp(k,M[:,0],M[:,c]) for c in(1,2,3,4)];D=np.array([x-ex,y-ey-1.62,z-ez]);l=np.sqrt((D**2).sum())
        g=max(0.,1-l/(far*max(1.,v)))*min(1.,v)**.75*fv*SOFT.get(name,1.)*.6
        if t-last.get(name,-9)<.06:g*=.35                                                    # the same one twice in a moment
        last[name]=t
        if g<.004:continue
        h=np.radians(yaw);side=(-np.cos(h)*D[0]-np.sin(h)*D[2])/max(1.5,l)*.7;X=ogg(f);q=max(.5,min(2.,r*fp));m=int(len(X)/q);i=int((t-a)*R)
        X=np.interp(np.arange(m)*q,np.arange(len(X)),X).astype('f4')*g;s=max(0,-i);X=X[s:s+max(0,n-max(0,i))];i=max(0,i);O[i:i+len(X)]+=X[:,None]*np.array([np.sqrt(.5*(1-side)),np.sqrt(.5*(1+side))],'f4')*1.2
    return O
if __name__=='__main__':build(*sys.argv[1:5])
