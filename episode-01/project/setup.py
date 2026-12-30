#!/usr/bin/env python3
"""Get everything ready to edit. Safe to run again: finished steps are skipped.
   setup.py            all of it          (about 3 GB of work files, none of them go into git)
   setup.py assets     Minecraft's own font, textures and sounds, straight from Mojang (they are not in this repository)
   setup.py footage    my recordings from recordings/ (Git LFS) and the sound of the long one
   setup.py frames [names]   media/ -> single pictures; without names: all clips"""
import os,sys,json,re,subprocess,urllib.request,zipfile,pickle,concurrent.futures as cf
D=os.path.dirname(os.path.abspath(__file__))+'/';REPO=os.path.abspath(D+'../..')+'/';FF=['ffmpeg','-v','error','-y']
VERSION='26.3'
SOUNDS='''block/wooden_door/open1 damage/fallbig damage/hit1 damage/hit2 damage/hit3 dig/cloth1 dig/cloth2 dig/cloth3 dig/stone1 dig/stone2 dig/stone3 dig/wood1 dig/wood2 dig/wood3 dig/wood4
entity/player/attack/knockback1 entity/player/attack/strong1 entity/player/attack/strong2 entity/player/attack/sweep1 entity/player/attack/sweep2 entity/player/attack/sweep3 fire/fire fire/ignite item/book/open_flip1 item/book/open_flip2 item/book/open_flip3 item/spear/hit1 item/spear/lunge1 mob/horse/angry1
mob/irongolem/damage1 mob/irongolem/damage2 mob/irongolem/death mob/irongolem/hit1 mob/irongolem/hit2 mob/irongolem/hit3 mob/irongolem/hit4 mob/irongolem/repair mob/irongolem/throw
mob/irongolem/walk1 mob/irongolem/walk2 mob/irongolem/walk3 mob/irongolem/walk4 mob/sheep/say1 mob/sheep/say2 mob/villager/hit1 mob/villager/hit2 mob/villager/no1
note/banjo note/bass note/bd note/bell note/bit note/didgeridoo note/flute note/harp note/harp2 note/hat note/icechime note/iron_xylophone note/pling note/snare note/xylobone
random/bow random/break random/burp random/click random/click_stereo random/door_open random/eat1 random/eat2 random/eat3 random/glass1 random/glass2 random/glass3 random/levelup random/orb random/pop random/wood_click
ambient/cave/cave13 block/lantern/break1 item/spyglass/stop item/spyglass/use mob/spider/say1 mob/spider/say3 mob/villager/idle1 mob/villager/idle2 mob/villager/idle3 mob/villager/no2 mob/villager/no3 mob/villager/haggle1 ui/cartography_table/drawmap1 ui/toast/challenge_complete ui/toast/in ui/toast/out
step/cloth1 step/cloth2 step/stone1 step/stone2 step/stone3 step/stone4 step/wood1 step/grass1 step/grass2 step/grass3 step/grass4'''.split()
def get(u,p):
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p),exist_ok=True);b=urllib.request.urlopen(u,timeout=60).read();open(p+'.part','wb').write(b);os.replace(p+'.part',p)
    return p
def assets():
    C=D+'work/mojang/';v=[v['url'] for v in json.load(open(get('https://piston-meta.mojang.com/mc/game/version_manifest_v2.json',C+'manifest.json')))['versions'] if v['id']==VERSION][0]
    V=json.load(open(get(v,C+VERSION+'.json')));J=json.load(open(get(V['assetIndex']['url'],C+'index.json')))['objects'];url=lambda k:f"https://resources.download.minecraft.net/{J[k]['hash'][:2]}/{J[k]['hash']}"
    with cf.ThreadPoolExecutor(6) as P:list(P.map(lambda k:get(url(f'minecraft/sounds/{k}.ogg'),D+'opening/snd/'+k.replace('/','_')+'.ogg'),SOUNDS))
    z=zipfile.ZipFile(get(V['downloads']['client']['url'],C+'client.jar'));T='assets/minecraft/textures/';os.makedirs(D+'opening/tex',exist_ok=True)
    for a,b in [('font/ascii','ascii'),('entity/player/wide/steve','steve')]+[(f'block/destroy_stage_{i}',f'crack{i}') for i in range(10)]:open(D+f'opening/tex/{b}.png','wb').write(z.read(T+a+'.png'))
    os.makedirs(D+'commentary_v2/tex',exist_ok=True)                                     # the cards of the commentary film: map, clock, loading screen, pop-up
    for a in ['map/map_background','map/decorations/plains_village','gui/sprites/toast/advancement','block/dirt','item/saddle']+[f'item/clock_{i:02d}' for i in range(64)]:open(D+f'commentary_v2/tex/{a.split("/")[-1]}.png','wb').write(z.read(T+a+'.png'))
    u=zipfile.ZipFile(get(url('minecraft/font/unifont.zip'),C+'unifont.zip'));U={}
    for l in u.read([n for n in u.namelist() if n.endswith('.hex')][0]).decode().split():
        a,b=l.split(':');a=int(a,16)
        if 0x2010<=a<=0xffff:U[chr(a)]=b
    pickle.dump(U,open(D+'opening/data/uni.pkl','wb'))
    subprocess.run([sys.executable,D+'opening/pup.py'],check=True);print('assets ok:',len(SOUNDS),'sounds,',len(U),'letters')      # Steve with other faces, for the thinking scene
def lfs(p):
    """a file kept in Git LFS: fetch it when only its pointer is here"""
    if os.path.getsize(p)<1000:subprocess.run(['git','lfs','pull','--include',os.path.relpath(p,REPO),'--exclude',''],cwd=REPO,check=True)
    if os.path.getsize(p)<1000:sys.exit('still only a pointer: '+p+'\nis git-lfs installed?')
    return p
def link(p,q):
    os.makedirs(os.path.dirname(q),exist_ok=True)
    if not os.path.exists(q):os.symlink(lfs(p),q)
def footage():
    link(REPO+'recordings/minecraft-2026-12-28-22-22-05.mp4',D+'rec/raw.mp4')
    for n in('cave','jungle','village'):
        d=[REPO+'recordings/Video/'+x for x in os.listdir(REPO+'recordings/Video') if x.startswith(n)][0];link(d+'/'+[x for x in os.listdir(d) if x.endswith('.mp4')][0],D+f'clip/{n}.mp4')
    if not os.path.exists(D+'commentary/raw.wav'):subprocess.run(FF+['-i',D+'rec/raw.mp4','-vn','-ar','48000','-ac','2','-c:a','pcm_s16le',D+'commentary/raw.wav'],check=True)
    print('footage ok')
def one(n):
    import cv2,numpy as np;cv2.setNumThreads(1);png=n in('AM','AF');src=lfs(D+f'media/{n}.'+('mkv' if png else 'mp4'))
    out=D+('opening/o1c/' if n=='opening_part1' else f'commentary/{n}/' if n in('F_R','F_L','F_H','AM','AF') else f'shots/{n}/');os.makedirs(out,exist_ok=True)
    w,h,k=map(int,subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=width,height,nb_read_packets','-of','csv=p=0',src],capture_output=True,text=True,check=True).stdout.strip().strip(',').split(','))
    if len(os.listdir(out))>=k:return f'{n} have'
    p=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-i',src]+([] if png else ['-vf','scale=in_color_matrix=bt709:in_range=tv'])+['-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    for i in range(k):
        I=np.frombuffer(p.stdout.read(w*h*3),'u1').reshape(h,w,3);cv2.imwrite(out+f'{i:05d}.'+('png' if png else 'jpg'),I,[] if png else [cv2.IMWRITE_JPEG_QUALITY,96])
    p.wait();return f'{n} {k}'
def frames(names=()):
    N=list(names) or sorted(f.split('.')[0] for f in os.listdir(D+'media') if f.endswith(('.mp4','.mkv')))
    with cf.ProcessPoolExecutor(3) as P:
        for r in P.map(one,N):print(r,end=' | ',flush=True)
    print('frames ok')
if __name__=='__main__':
    for d in('work','res'):os.makedirs(D+d,exist_ok=True)
    a=sys.argv[1:]
    if not a:assets();footage();frames()
    elif a[0]=='frames':frames(a[1:])
    else:{'assets':assets,'footage':footage}[a[0]]()
