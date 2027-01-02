"""python3 trs.py OUT.jpg : the steps of the cuts that are more than a cut"""
import sys,cv2,numpy as np
from film import *
K=[j for j in CUTS if C[j-1]['k']!='x' and C[j]['k']!='x' and os.path.exists(src(C[j])[0] if C[j]['k']!='b' else RAW) and os.path.exists(src(C[j-1])[0])]
R=[]
for j in K:
    g,a,b=CUTS[j];A,B=still(j-1,-1),still(j,0);R.append(np.hstack([cv2.resize(g(A,B,(i+1)/(a+b+1)),(384,216),interpolation=cv2.INTER_AREA) for i in np.linspace(0,a+b-1,7).round().astype(int)]));print(C[j]['part'],C[j]['no'],C[j]['tr'])
cv2.imwrite(sys.argv[1],np.vstack(R),[1,88])
