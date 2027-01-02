# dub.py [fr-voices ready or not]: takes the spoken lines (tour/voices.py makes them), fits each into the room before the next one and writes data/voice.json: line -> length. script.py and snd.py use it when DUB=1.
import sys,os,json,re
os.environ['DUB']='0';sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.dirname(os.path.abspath(__file__))+'/../tour']
import script as s,say,numpy as np
def main():
    L=s.LINES;O={}
    for k,(w,a,b,t,g) in enumerate(L):
        p=say.V+f'act2_{k:03d}_{w}.wav'
        if not os.path.exists(p):print('--',k,w,t);continue
        x=say.load(p);nxt=L[k+1][1] if k+1<len(L) else a+3
        same=k+1<len(L) and L[k+1][0]==w
        room=min(nxt-a+(0 if same else .10),3.2);y,f,over=say.fit(x,room);O[k]=dict(file=os.path.basename(p),room=round(room,3),speed=round(f,3),len=round(len(y)/say.R,3),t=a)
        if f>1.12 or over>.02:print(f'{k:3d} {w} {t[:44]:44s} said {len(x)/say.R:.2f} room {room:.2f} speed {f:.2f}'+(f' OVER {over:.2f}' if over>.02 else ''))
    json.dump(O,open(os.path.dirname(os.path.abspath(__file__))+'/data/voice.json','w'),indent=0);print(len(O),'of',len(L),'lines')
if __name__=='__main__':main()
