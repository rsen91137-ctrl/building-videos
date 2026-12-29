import sys;sys.path.insert(0,__import__('os').path.abspath(__file__+'/../../commentary'))
from comp import *
from multiprocessing import Pool
def one(i):cv2.setNumThreads(1);f=cv2.resize(frame(i),(384,216),interpolation=cv2.INTER_AREA);cv2.putText(f,str(i),(4,16),0,.5,(0,0,255),1);return f
if __name__=='__main__':
    L=[]
    for a in sys.argv[2:]:
        x,y,s=(list(map(int,a.split(':')))+[1])[:3];L+=list(range(x,y,s))
    with Pool(2) as P:a=P.map(one,L,chunksize=6)
    while len(a)%6:a.append(a[0]*0)
    cv2.imwrite(S+'commentary/'+sys.argv[1]+'.jpg',np.vstack([np.hstack(a[k:k+6]) for k in range(0,len(a),6)]))
