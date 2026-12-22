# TikTok cover 1080x1920; everything important stays inside the centre 3:4 area (y 240-1680) shown on the profile grid
import sys; sys.path.insert(0,'video')
import numpy as np, silhouette2
from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
W,H=1080,1920
s=silhouette2.person_panel("m",True,"red").convert("RGB"); s=s.crop((12,12,588,588)).resize((W,W),Image.LANCZOS); s=ImageEnhance.Brightness(s).enhance(1.35)
Y0=300
top=s.crop((0,0,W,6)).resize((W,Y0+6)); bg=Image.new('RGB',(W,H),(5,5,6)); bg.paste(top,(0,0)); bg.paste(s,(0,Y0))
g=np.zeros((H,W),np.float32); y=np.arange(H)[:,None]
g+=np.clip((y-900)/330,0,1)*.97; g+=np.clip((260-y)/260,0,1)*.75
bg=Image.composite(Image.new('RGB',(W,H),(5,5,6)),bg,Image.fromarray((np.clip(g,0,1)*255).astype('uint8')))
d=ImageDraw.Draw(bg); A=lambda z:ImageFont.truetype('video/fonts/Anton.ttf',z)
def t(cy,x,z,c):
    f=A(z); sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).text((W//2+5,cy+8),x,font=f,fill=230,anchor='mm'); bg.paste((0,0,0),(0,0),sh.filter(ImageFilter.GaussianBlur(9))); d.text((W//2,cy),x,font=f,fill=c,anchor='mm')
d.rectangle((W//2-260,270,W//2+260,370),fill=(200,40,30)); d.text((W//2,320),"FAIL ARKIB  EP. 1",font=A(62),fill='white',anchor='mm')
t(1180,"SIAPA",250,(245,240,226)); t(1470,"EPSTEIN?",270,(255,205,60))
bg.save('/tmp/fail-arkib-ep1-tiktok-cover.jpg',quality=93)
sh=Image.new('RGB',(540+30+360,960),'white'); sh.paste(bg.resize((540,960)),(0,0)); c=bg.crop((0,240,1080,1680)); sh.paste(c.resize((330,440)),(570,20)); sh.paste(c.resize((120,160)),(570,500)); sh.save('/tmp/ths.jpg')
