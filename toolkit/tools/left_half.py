# Left half of the split screen, 25 s, from the user's recording.  left_half.py VIDEO OUT.mp4
import sys,os,subprocess,tempfile,shutil
from concurrent.futures import ThreadPoolExecutor
V,OUT=sys.argv[1:3]
P=[('2:34.4','3:44.2',3.0),('3:47','4:57',3.0),('4:57','5:13.2',2.5),('5:15.6','5:25',1.0),('5:48.6','5:52.7',1.8),('6:41','6:43.6',1.3),('6:48.9','6:51',1.1),('6:54.9','6:56.4',.9),('7:47.7','7:49',.8),('7:49.7','7:50.9',.6),('8:17','8:20.5',1.5),('8:29.4','8:32.8',1.3),('10:39.2','10:43.2',1.6),('10:50.3','10:51.85',1.2),('10:53.2','10:56.3',1.0),('11:01.5','11:03.85',2.4)]
sec=lambda s:int(s.split(':')[0])*60+float(s.split(':')[1]);D=tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(OUT)));n=[round(p[2]*24) for p in P];n[-1]+=600-sum(n)
def one(i):
    a,b=sec(P[i][0]),sec(P[i][1]);s=(b-a)/(n[i]/24);g=1.4 if '8:' in P[i][0][:2] else 1.14
    r=subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-ss','%.3f'%a,'-t','%.3f'%(b-a+.05),'-i',V,'-an','-vf','setpts=(PTS-STARTPTS)/%g%s,fps=24,crop=ih*.8:ih*.9:(iw-ow)/2:ih*.1,scale=960:1080:flags=lanczos,eq=gamma=%g:saturation=1.04,tpad=stop_mode=clone:stop_duration=1,setsar=1,format=yuv420p'%(s,',tmix=frames=%d'%min(3,round(s/2)+1) if 2<=s<5 else '',g),'-frames:v',str(n[i]),'-c:v','libx264','-crf','15','-preset','veryfast','%s/%02d.mp4'%(D,i)])
    if r.returncode:sys.exit('part %d failed'%i)
with ThreadPoolExecutor(2) as e:list(e.map(one,range(len(P))))
open(D+'/l.txt','w').write(''.join("file '%s/%02d.mp4'\n"%(D,i) for i in range(len(P))));r=subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',D+'/l.txt','-c','copy',OUT]);shutil.rmtree(D);print(sum(n)/24,'s');sys.exit(r.returncode)
