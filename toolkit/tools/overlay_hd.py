import sys;from PIL import Image,ImageDraw,ImageFont
E,W,H=sys.argv[1],1280*3//2,720*3//2
import subprocess
B=subprocess.run(['fc-match','-f','%{file}','sans:bold'],capture_output=True,text=True).stdout
Z='/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
def ft(p,s):return ImageFont.truetype(p,s)
def tag(d,x,y,t,s,fill,bg,anchor='mm'):
    f=ft(B,s);b=d.textbbox((x,y),t,font=f,anchor=anchor);p=s//2;d.rectangle((b[0]-p,b[1]-p*.7,b[2]+p,b[3]+p*.7),fill=bg);d.text((x,y),t,font=f,fill=fill,anchor=anchor)
def sub(d,t,y=H-66):d.text((W/2,y),t,font=ft(Z,51),fill='white',stroke_width=5,stroke_fill='black',anchor='mm')
# split frame
I=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(I);d.rectangle((W//2-4,0,W//2+3,H),fill=(255,255,255,255))
tag(d,W//4,60,'ME',45,(255,255,255),(190,60,40,235));tag(d,W*3//4,60,'MY FRIEND',45,(255,255,255),(30,120,90,235));I.save(E+'/split.png')
# placeholder for the player's own timelapse
P=Image.new('RGB',(W//2,H),(46,42,38));d=ImageDraw.Draw(P)
for i in range(-H,W,69):d.line((i,0,i+H,H),fill=(54,50,45),width=21)
d.text((W//4,H//2-30),'YOUR TIMELAPSE',font=ft(B,57),fill=(230,220,200),anchor='mm');d.text((W//4,H//2+42),'placeholder',font=ft(B,30),fill=(160,150,135),anchor='mm');P.save(E+'/left.png')
def subs(n,t):
    I=Image.new('RGBA',(W,H),(0,0,0,0));sub(ImageDraw.Draw(I),t);I.save(E+f'/{n}.png')
subs('s1','（我）就这？你肯定比不过我。')
def lower(n,t):
    I=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(I);f=ft(B,34);b=d.textbbox((60,64),t,font=f,anchor='lm');d.rectangle((44,b[1]-4,50,b[3]+4),fill=(240,170,70,255));d.text((64,64),t,font=f,fill='white',stroke_width=2,stroke_fill=(0,0,0,200),anchor='lm');I.save(E+f'/{n}.png')
lower('l_rest','THE RESTAURANT');lower('l_liv','THE LIVING ROOM');lower('l_mic',"MICHAEL'S HOME")
