"""which seconds of the recording every part shows, and which line falls on which second.
clips: V(from, to, speed, gamma, chat) from the recording; H(moment, seconds, note) a still that stands in for a close-up still to be filmed; C(seconds, text) a card.
at: the beginning of a line -> its second in the recording, '#k' = start of the k-th clip, ('+', s) = s seconds of silence before it, None = right after the line before"""
def V(a,b,speed=1,gamma=1,chat=0):return dict(k='v',a=a,b=b,len=(b-a)/speed,speed=speed,gamma=gamma,chat=chat)
def H(t,d,note,gamma=1,chat=0):return dict(k='h',a=t,b=t,len=d,note=note,gamma=gamma,chat=chat)
def C(d,text):return dict(k='c',a=-1,b=-1,len=d,note=text)
CUT={
0:dict(clips=[V(1351,1354.2),V(1357.6,1360),V(534.2,537.4),V(1836.5,1839.3),V(1899.6,1902.2),V(2120,2123.5),V(1975.6,1978.6)]),
1:dict(clips=[V(9,29.6),V(37.5,41.6)],at={'Hey, mine':None}),
2:dict(clips=[V(204.2,218.2)],lead=.6),
3:dict(clips=[V(242.6,257.6),C(7.4,'切走：土坑，插着 FOR SALE，对面站着村民\n（这段先不拍，这里只放台词）'),V(259.5,262.6)],lead=.5,at={'Two bedrooms':'#1'}),
4:dict(clips=[V(274.6,292.4),H(290.2,11,'换成铜傀儡的脸部近景'),V(290.9,292.4),V(293,295.8),V(305,308)],at={'Hey, buddy':288.6,'...Buddy':('+',.5),'So where are':'#3','...Not yet':('+',.8)}),
5:dict(clips=[V(417.5,427.6),V(430.4,441.6),V(464.8,478.6),V(489.4,499.6)],lead=.8,at={'切到水里':'#2'}),
6:dict(clips=[V(499.6,507.9),H(507.4,5.4,'换成铁栏杆后面岩浆的近景'),V(533.5,546)],lead=.6,at={'Heheheheh':534.3,'...Whose':('+',.3)}),
7:dict(clips=[V(567.4,569.4,1,1.5),V(571.4,578.6,1,1.5)]),
8:dict(clips=[V(597.2,603.4),H(601.3,5.6,'换成活塞头栏杆的近景')]),
9:dict(clips=[V(617.6,624.4),H(628.2,4.8,'换成那面水窗的近景'),V(624.4,647.2),V(669.4,682.2),V(695.4,715.2)],lead=.3,over=1,at={'10:29':None,'What about now':633.2,'(on the floor)':637.6,'11:40 ':None,'Okay, you guys':695.6,'...Looks better':706}),
10:dict(clips=[V(729.6,732.4),H(746.2,11.8,'换成海龟蛋的近景'),V(735.4,740.2),H(739.9,4.8,'换成旁观镜头：他坐在马桶上，你站在正对面盯着'),V(740.2,747.6)],at={'Ooh, an egg':'#1','(whispering':745.2}),
11:dict(clips=[V(850.6,853.9,1,1.35),C(1.4,''),V(874.3,876.4,1,1.35),H(876.1,7.2,'换成三个头的近景',1.35),V(876.3,879.6,1,1.35)],at={'黑屏':'#1',"Mornin'":'#2',"C'mon, kids":876.7}),
12:dict(clips=[V(935,960.2)],at={'安静两秒':951.6,'What are you doing':952.5}),
13:dict(clips=[V(1022,1034.6)],lead=.6,at={'...He blinked':('+',1)}),
14:dict(clips=[V(1070,1074.4),H(1075,7.4,'换成牌子的近景：WELCOME BACK MICHAEL!!!'),V(1074.4,1077.3),H(1076.6,8.6,'换成旁观镜头：他抱着拆下来的牌子，你站在对面'),V(1077.3,1087)],at={'"Welcome':'#1','咚、咚':'#2','你打开礼物箱':'#4'}),
15:dict(clips=[V(1190.4,1197.2),V(1219.6,1220.5,.35),V(1197.6,1205.6)],at={'他走过来':1195.4,'...Was that':'#1'}),
16:dict(clips=[V(1206.6,1216.2,1,1.15),H(1214,10.1,'换成动画：闪电劈中橙色避雷针，变白'),C(1.8,'POWERED = TRUE'),V(1210.4,1217.6,1,1.15),V(1217.8,1226)],lead=.3,at={'They turn':'#1','音乐停':'#2','You stopped':'#3','You guys want':('+',.5)}),
17:dict(clips=[V(1248.4,1259.4),V(1264.4,1268),H(1288.2,9,'换成竹林楼梯的全景，镜头慢慢往上抬'),V(1259.4,1265.4),V(1269.4,1285)],at={'停住':None,'...Oh':('+',4),'...I hate':('+',1.5),'The bamboo':'#2','This is my bed':'#3','下楼':'#4','Is that a hot':('+',1.5)}),
18:dict(clips=[V(1303.6,1312.2)]),
19:dict(clips=[V(1344.4,1382,1,1,(1367.3,1372.1))],lead=.5,over=1,at={'What does that':1354.6,"It's not a bar":1360.8,'Time out':1367.3,'钻石斧':1372.6,'SAY HI':1373.9,'...I dropped':('+',.3)}),
20:dict(clips=[V(1689.6,1704.6,1,1.25),V(1749.2,1756.6,1,2),V(1762.6,1774.6,1,2),C(7.6,'切走：小电梯里，你和一匹马并排站着，安静三秒\n（这段先不拍，这里只放台词）'),V(1773.4,1777,1,1.2)],lead=1,over=1,at={'What is this':('+',.8),'进电梯':'#1','OW! That':1754,'...So.':'#3','马打了':None,"We're here":'#4'}),
21:dict(clips=[V(1826.6,1830.2),H(1829.2,7.4,'换成刷铁机里面：铁傀儡往下掉'),V(1830.2,1836),H(1836,8.6,'斧子的说明停在画面上'),V(1836.2,1837.45,.4),V(1837.45,1842.6),C(4.6,'旁观镜头：楼上卧室，他在自己床上睁眼'),V(1846.4,1851.4)],at={'你翻箱子':1831.2,'"Sharpness':1834.2,'...Heh-heh-heh-heh. Okay':('+',2),'(far away)':'#6',"Where's the axe":1847.6}),
22:dict(clips=[V(1851.4,1853.4),V(1854.3,1857.6),H(1855,10.4,'换成按钮的近景，一路拉开，满地都是'),V(1853.3,1855.5)],at={'What do':1854.4,'30:54':'#3','OW':('+',.5)}),
23:dict(clips=[V(1889.6,1902.2),C(1,''),H(1904.8,5.8,'换成旁观镜头：你在竹林房间的床上坐起来',1,1)],at={'I could build this in':1898.4,'黑屏':'#1','(far away)':'#2'}),
24:dict(clips=[V(1946,1960.8),V(1968,1982.6)],at={'Is he still':1954.3,'他往地上':1970.8,'Enjoy':1971.4,'Table for':1977.4}),
25:dict(clips=[V(2099.4,2147.6)],lead=1.2,at={'35:42，':None,'Okay! Okay!':2137.4,'Road House':2143.4,'...I won':2145.6}),
26:dict(clips=[V(2147.6,2151.6),V(2230.6,2238.6),V(2166.6,2183.6),V(2185.4,2207.4,.85),V(2214.4,2219.4),V(2240.8,2257.6,.8),V(2258.6,2265),C(3,''),C(8,'最后一镜：Michael 的房间，牌子插回去了\n（先不拍）\n\nHEADS BURNED 51 · SIGNS BURNED 1\nCUSTOMERS 9 · SALAD BITES 10 · LANDLORDS 2')],
   at={'See, from':'#1','...Oh my God':2169.5,"That's the rest":2177,'And the pyramid':2189,'We walked':2199,'(far away) You done':2204.5,'...Can I':('+',1.5),'一拳':'#7','Road House':('+',.8)}),
}
