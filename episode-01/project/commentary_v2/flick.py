# flashes per second of single clips before anything is rendered: flick.py wood1 log tree-tree2 ...   (limit: 3 in any second)
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.path.insert(1,os.path.abspath(__file__+'/../../../../.claude/skills/video-effects/scripts'))
import check_video as CV;from comp import *
cv2.setNumThreads(1)
for q in sys.argv[1:]:
    a,b=(q.split('-')*2)[:2];f0,f1=T_(A(a)),T_(Z(b));V_=np.array([cv2.resize(picture(i),(64,36),interpolation=cv2.INTER_AREA) for i in range(f0,f1)])
    print(q,f0,f1,' '.join(f'{k/30:.1f}:{CV.flashes(V_[k:k+30],30)[0]:g}' for k in range(0,max(1,len(V_)-29),6)),flush=True)
