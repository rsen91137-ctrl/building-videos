# sheet.py OUT.jpg [W] glob..   stills of ../shots side by side with their names
import sys,glob,cv2,numpy as np,os
W=int(sys.argv[2]);F=sorted(sum([glob.glob(os.path.dirname(os.path.abspath(__file__))+'/../shots/'+g+'.png') for g in sys.argv[3:]],[]),key=os.path.getmtime);n=2000//W;I=[]
for f in F:I.append(cv2.putText(cv2.resize(cv2.imread(f),(W,W*9//16),interpolation=cv2.INTER_AREA),os.path.basename(f)[2:-4],(5,18),0,.55,(90,255,255),1))
while len(I)%n:I.append(I[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]));print(len(F))
