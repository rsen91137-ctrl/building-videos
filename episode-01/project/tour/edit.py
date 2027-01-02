"""act 4, the cut with the recorded voices: which picture is seen when, and what each line falls on. The words decide how long a close-up stays.
V(from, to, speed, gamma)  the recording ; I(name, seconds, from)  a close-up of inserts.py ; F(moment, seconds)  one picture of the recording, held ; B(seconds)  black ; X(from, seconds)  a piece of act 2
seconds None = as long as somebody talks over it ; what inserts.py does at its time t is seen t+.5 s after the start of the take. tr = how the picture comes in (None: a plain cut)
at: beginning of a line -> its second in the recording | '#k' start of clip k | ('#k', s) s seconds into it | ('+', s) s seconds of silence before it | None = right after the line before
off: lines that wait for a shot that is not filmed yet"""
LIGHT={23:1.22,3:1.3,4:1.25,12:1.12,14:1.1,17:1.2,18:1.15,24:1.2,25:1.15,(0,2):1.2,(5,2):1.15,(9,5):1.15,(15,2):1.4,(16,3):1.4,(17,4):1.38,(19,2):1.15,(22,1):1.2,(22,3):1.2}       # rooms that are too dark for a telephone: how much lighter (part, or part and clip)
def V(a,b,speed=1,gamma=1,tr=None):return dict(k='v',a=a,b=b,len=(b-a)/speed,speed=speed,gamma=gamma,tr=tr)
def I(name,len=None,a=0,tr=None,tail=.35,least=1.6,gamma=1,speed=1):return dict(k='i',name=name,a=a,len=len,tr=tr,tail=tail,least=least,speed=speed,gamma=gamma)
def F(t,len=None,tr=None,tail=.35,least=1.2,gamma=1):return dict(k='f',a=t,b=t,len=len,tr=tr,tail=tail,least=least,gamma=gamma)
def B(len,tr=None):return dict(k='b',len=len,tr=tr)
def X(a,len,tr=None):return dict(k='x',a=a,len=len,tr=tr)
EDIT={
0:dict(clips=[I('dawn3',None,4.9,tail=.5),V(1357.6,1359.5,tr='tvoff'),V(1899.9,1901.6),V(1836.9,1838.1),V(2142.2,2143.4),V(534.2,537.2),V(1975.6,1979.8)],lead=.5,at={"Here's what":('#1',.15),'By the end':'#2','...Fifty':('#6',.1)}),
1:dict(clips=[V(9,27.4),V(37.5,40.3)],lead=1.2,at={'Hey, mine':None}),
2:dict(clips=[V(204.2,216.0)],lead=.6),
3:dict(clips=[V(242.6,253.4)],lead=.5,off=['This is worse','Two bedrooms','Hrrm',"I'll throw"]),
4:dict(clips=[V(275.6,281.2),V(283.2,288.9),I('golem'),V(291.4,295.8),V(305,307.6)],at={'With waiters':279.0,'OW! Ow! Your':284.6,'Hey, buddy':('#2',.25),'...Buddy':('+',.5),'So where are':('#3',-.2),'...Not yet':('+',.8)}),
5:dict(clips=[V(417.5,426.6),V(430.4,440.1),V(464.8,474.4),V(491.2,499.6)],lead=.8,at={'Ooh, nice':'#1','Is this a fish':('#2',1.2),'OW! Ow! You got':493.0}),
6:dict(clips=[V(500.8,506.4),I('lava',None,tail=.15),V(530.8,544.7)],lead=.6,at={"Buddy, that's":505.0,'Things go':('#1',.12),'Just trash. Got':530.95,'Heheheheh':534.3,'...Whose':('+',.2)}),      # 'just trash' - and his bag shows 64 heads
7:dict(clips=[V(567.4,569.4,1,1.5),V(571.4,577.0,1,1.5)]),
8:dict(clips=[V(599.4,602.7),I('rail')],at={"It's piston":'#1'}),
9:dict(clips=[V(617.6,624.4),I('win',None),V(624.4,645.4),V(670.4,679.2),V(695.4,705.6),V(711.9,716.9)],lead=.3,over=1,at={'I got a view':('#1',.2),'Lemme':'#2','What about now':633.2,'...Whoa':637.8,'How come':('#3',.4),'Okay, you guys':695.6,'...Looks better':712.9}),
10:dict(clips=[V(729.6,732.4),I('egg',None,.2),V(737.0,740.2),I('wc'),V(741.2,747.6)],at={'Ooh, an egg':('#1',.1),"...You're just":('#3',.5),'...Ooh':'#4','Don\'t listen':745.2}),
11:dict(clips=[V(850.6,853.9,1,1.35),B(1.5,'sleep'),V(874.3,876.4,1,1.35),F(876.2,gamma=1.7),V(876.3,879.6,1,1.35)],at={"Mornin'":('#2',.2),"That's Doug":('#3',.25),"C'mon, kids":('#4',.3)}),
12:dict(clips=[V(935,946.9),V(950,960.2)],at={'What are you doing':953.0}),
13:dict(clips=[V(1022,1032.2)],lead=.6,at={'...He blinked':('+',1)}),
14:dict(clips=[V(1070,1074.4),I('sign',None,.3),V(1074.4,1075.6),I('steal',None,.5),X(None,1.9,'rewind'),V(1075.7,1088.5,tr='rewind')],at={'"Welcome':'#1','WHAT ARE':('#3',.9),"That's Michael's sign":('#5',.1),'He\'s not here':None}),
15:dict(clips=[V(1190.4,1197.2),V(1219.6,1220.5,.35),V(1197.6,1205.6)],at={'...Was that':('#1',.4)}),
16:dict(clips=[V(1206.6,1214.2,1,1.15),I('rod',None),V(1213.4,1217.6,1,1.15),V(1217.8,1226)],lead=.3,at={'They turn':('#1',.15),'You stopped':('#2',.9),'You guys want':('+',.5)}),
17:dict(clips=[V(1249.9,1259.4),V(1264.4,1268),I('bamw',None,0,tail=1.0),V(1259.4,1265.4),V(1269.4,1281.8)],at={'...Oh':('+',4),'...I hate':('+',1.5),'The bamboo':('#2',.9),'This is my bed':('#3',.2),'Is that a hot':('#4',1.5)}),
18:dict(clips=[V(1303.6,1312.2)]),
19:dict(clips=[V(1344.4,1373.3),V(1373.3,1374.0,.35),V(1374.0,1379.0)],lead=.5,over=1,at={'What does that':1354.6,"It's not a bar":1360.8,'Time out':1367.7,'How about a little':1369.6,'What are you typing':1371.0,"Nothin'. I'm textin'":1372.0,'SAY HI':('#1',.75),'...I dropped':('+',.3)}),
20:dict(clips=[V(1689.6,1700.6,1,1.25,tr='page'),V(1749.2,1756.6,1,2),V(1762.6,1773,1,2),V(1773.9,1776.8,1,1.2)],lead=1,over=1,at={'What is this':('+',.8),'Okay, truce':('#1',.2),'OW! That':1754,"We're here":('#3',.3)},off=['This is worse','...So. Which'],add=[('me','Road House!',1765.0,'19_05_me'),('me','Road House!',1765.7,'19_04_me'),('me','ROAD HOUSE!',1766.4,'19_09_me'),('me','Road House!',1767.0,'19_07_me')]),
21:dict(clips=[V(1826.6,1830.2,tr='doors'),I('farm'),V(1830.2,1836),F(1835.9),V(1836.2,1837.45,.4),V(1837.45,1842.6),I('wake'),V(1846.4,1851.4)],at={'The golems':('#1',.2),'Iron, iron':1831.2,'"Sharpness':1834.2,'...Heh-heh-heh-heh. Okay':('+',2),'Did you just':('#6',1.2),"Where's the axe":1847.6,'OW! Okay':('#4',.5)}),
22:dict(clips=[V(1851.4,1853.4),V(1854.3,1857.6),I('btn'),V(1853.3,1855.5)],at={'What do':1854.4,"...They're all":('#2',.3),'OW':('#3',.9)}),
23:dict(clips=[V(1892.6,1902.2),B(1.1),I('bedup',None,0)],at={'I could build this in':1898.4,'...You':('#2',.2)}),
24:dict(clips=[V(1946,1960.8),V(1970.3,1982.8)],at={'OW! Ow! It got':1947.4,'Is he still':1954.3,'Enjoy':1971.9,'Table for':('+',.25)}),
25:dict(clips=[V(2102.6,2142.3),V(2142.3,2142.9,.3),V(2142.9,2147.6)],lead=1.2,at={'OW! I won':2120.3,'Who won':2124.0,'Me! OW':2125.6,'Heh-heh':2132.2,'Mosquito':2133.8,'Okay! Okay!':2137.4,'Road House':('#1',.5),'...I won':('+',1.2)}),
26:dict(clips=[V(2147.6,2150.6,1,1.4),V(2231.6,2237.2,1,1.5),V(2166.4,2170.3,1,1.5),V(2174,2184.2,1,1.5),V(2189,2206.2,1,1.5),V(2213.4,2219.6,1,1.35),V(2241.2,2245.6,1,1.15),V(2247.8,2250.1,1,1.4),V(2255.2,2265,1,1.3),B(3.2),B(7.5),B(2.6)],at={'See, from':'#1','...Oh my God':2167.2,"That's the rest":2176,'And the pyramid':2190,'We walked':2195.2,'You done':2201.5,'...Can I':('+',1.5),'Road House':('#9',.9)}),
}
