import sys; sys.path.insert(0,'video')
import numpy as np, silhouette2
from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
W,H=1280,720
sil=silhouette2.person_panel("m",True,"red").convert("RGB"); print(sil.size)
# background: the island, very dark
bg=Image.open('episodes/longform-epstein/ep1/photos/keep_island.jpg').convert('RGB')
s=max(W/bg.width,H/bg.height); bg=bg.resize((int(bg.width*s)+1,int(bg.height*s)+1)); x=(bg.width-W)//2;y=(bg.height-H)//2
bg=bg.crop((x,y,x+W,y+H)); bg=ImageEnhance.Color(bg).enhance(.15); bg=ImageEnhance.Brightness(bg).enhance(.42)
# silhouette panel, inner border cropped, feathered into the left
m=int(sil.width*.02); sil=sil.crop((m,m,sil.width-m,sil.height-m)).resize((760,int(760*sil.height/sil.width)),Image.LANCZOS)
sil=ImageEnhance.Brightness(sil).enhance(1.35); sil=sil.crop((0,0,760,min(sil.height,H))) if sil.height>=H else sil.resize((760,H))
a=np.ones((H,760),np.float32); r=np.linspace(0,1,230); a[:,:230]=r*r*(3-2*r)
bg.paste(sil,(W-760,0),Image.fromarray((a*255).astype('uint8')))
# darken left for the text
g=np.zeros((H,W),np.float32); g[:]=np.clip(1-np.arange(W)/820,0,1)*.6
bg=Image.composite(Image.new('RGB',(W,H),(6,8,8)),bg,Image.fromarray((g*255).astype('uint8')))
d=ImageDraw.Draw(bg); A=lambda z:ImageFont.truetype('video/fonts/Anton.ttf',z)
def t(xy,s,f,c):
    sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).text((xy[0]+5,xy[1]+7),s,font=f,fill=220); sh=sh.filter(ImageFilter.GaussianBlur(8))
    bg.paste((0,0,0),(0,0),sh); d.text(xy,s,font=f,fill=c)
d.rectangle((56,60,56+400,60+76),fill=(200,40,30)); d.text((56+200,60+38),"FAIL ARKIB  EP. 1",font=A(46),fill=(255,255,255),anchor='mm')
t((52,170),"SIAPA",A(200),(245,240,226)); t((52,390),"EPSTEIN?",A(200),(255,205,60))
bg.save('/tmp/fail-arkib-ep1-thumbnail.jpg',quality=93)
sheet=Image.new('RGB',(1280+340,720),(255,255,255)); sheet.paste(bg,(0,0)); sheet.paste(bg.resize((320,180)),(1290,20)); sheet.paste(bg.resize((168,94)),(1290,220)); sheet.save('/tmp/ths.jpg')
