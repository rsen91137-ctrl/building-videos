import json,os,sys,hashlib,urllib.request,concurrent.futures as cf
R=sys.argv[1];os.chdir(R)
def get(u,p,sha=None,ua='generic-downloader/1.0'):
    if os.path.exists(p) and (not sha or hashlib.sha1(open(p,'rb').read()).hexdigest()==sha):return p
    os.makedirs(os.path.dirname(p) or '.',exist_ok=True)
    for t in range(4):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':ua}),timeout=60).read()
            if sha and hashlib.sha1(b).hexdigest()!=sha:raise IOError('sha')
            open(p,'wb').write(b);return p
        except Exception as e:err=e
    print('FAIL',u,err);return None
v=json.load(open('26.3.json'));cp=[]
def ok(l):
    a=True
    if 'rules' in l:
        a=False
        for r in l['rules']:
            o=r.get('os',{});m=(not o) or o.get('name')=='linux'
            if m:a=r['action']=='allow'
    n=l['name']
    if 'natives-' in n and not n.endswith('natives-linux'):a=False
    return a
jobs=[(v['downloads']['client']['url'],'client.jar',v['downloads']['client']['sha1'])]
for l in v['libraries']:
    if ok(l):
        a=l['downloads']['artifact'];jobs.append((a['url'],'libraries/'+a['path'],a['sha1']));cp.append('libraries/'+a['path'])
fab=json.load(open('fabric.json'));fl=fab['launcherMeta']['libraries'];ex=[(l['name'],l['url']) for l in fl['common']+fl['client']]
ex+=[(fab['loader']['maven'],'https://maven.fabricmc.net/')]
fcp=[]
for n,u in ex:
    g,a,ver=n.split(':')[:3];p=f"{g.replace('.','/')}/{a}/{ver}/{a}-{ver}.jar";jobs.append((u+p,'libraries/'+p,None));fcp.append('libraries/'+p)
ai=v['assetIndex'];get(ai['url'],f"assets/indexes/{ai['id']}.json",ai['sha1'])
for k,o in json.load(open(f"assets/indexes/{ai['id']}.json"))['objects'].items():
    if k.startswith('minecraft/sounds/') : continue
    h=o['hash'];jobs.append((f'https://resources.download.minecraft.net/{h[:2]}/{h}',f'assets/objects/{h[:2]}/{h}',h))
import glob
for n,d in [('iris','mods'),('sodium','mods'),('fabric-api','mods'),('complementary-reimagined','shaderpacks'),('complementary-unbound','shaderpacks'),('photon-shader','shaderpacks'),('bsl-shaders','shaderpacks'),('solas-shader','shaderpacks')]:
    vs=json.load(open(f'../work/v_{n}.json'));vs=[x for x in vs if d!='mods' or 'fabric' in x['loaders']]
    x=[y for y in vs if y['version_type']=='release'][0];f=[q for q in x['files'] if q['primary']][0] if any(q['primary'] for q in x['files']) else x['files'][0]
    jobs.append((f['url'],f"game/{d}/{f['filename']}",f['hashes']['sha1']));print(n,x['version_number'],f['filename'],f['size'],[ (q.get('project_id'),q['dependency_type']) for q in x['dependencies']])
print(len(jobs))
with cf.ThreadPoolExecutor(16) as e:r=list(e.map(lambda j:get(*j),jobs))
print('failed',sum(x is None for x in r));open('cp.txt','w').write(':'.join(os.path.join(R,p) for p in fcp+cp))
