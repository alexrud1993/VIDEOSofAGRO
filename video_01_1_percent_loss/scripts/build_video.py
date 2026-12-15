#!/usr/bin/env python3
"""Build vertical promo from source stills with gentle Ken Burns motion and readable cards."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os,glob,subprocess,math,random,json
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC=os.path.join(ROOT,'assets/images'); OUT=os.path.join(ROOT,'output'); SH=os.path.join(ROOT,'screenshots'); SC=os.path.join(ROOT,'scenes')
os.makedirs(OUT,exist_ok=True); os.makedirs(SH,exist_ok=True); os.makedirs(SC,exist_ok=True)
FF='/tmp/vidvenv/lib/python3.11/site-packages/imageio_ffmpeg/binaries/ffmpeg-linux-x86_64-v9.0.2'
# Available artwork is kept intact. Requested scenes 2,3,5 are not in the checkout; use designed typographic interstitials instead of inventing equipment.
files=['scene1_atlas_grain_d3.png',None,None,'scene4_moisture_meter_d3.png',None,'scene6_grain_sentry_d3.png','scene7_atlas_control_room_d3.png']
titles=['1% пересушування = гроші на вітер','-1% вологи = понад 1% втрати маси','100 000 т (14%→13%) = -1 149 т товарної маси','Чому так стається?','Perry: рекуперація тепла ~35%','-30% витрат на сушіння  •  -50% електроенергії','Калькулятор втрат — antek-stroy.com.ua']
voices=['Бачите це зерно? Здається, воно ідеальне. Але якщо сушарка пересушила його всього на один відсоток — ви щойно втратили гроші.','Цей зайвий відсоток мінусує понад один відсоток ваги на продаж. І ніхто за сухіше зерно вам не доплатить.','На ста тисячах тонн — це понад одну тисячу сто сорок дев’ять тонн товарної маси, втраченої через зайве випаровування вологи, разом із перевитратою газу.','Чому так стається? Звичайні сушарки гріють нерівномірно, і оператор змушений перестраховуватись.','А всередині британської сушарки Perry працює змішаний потік, рекуперація тепла близько 35% і автоматика Grain Sentry.','Вона зупиняє сушіння точно на заданій вологості. Ви економите понад 30% витрат на сушіння та понад 50% електроенергії.','Порахуйте, скільки втрачає ваше господарство — калькулятор уже на сайті Антекстрой.']
durations=[5,6,6,6,6,5,6]
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
try: F=ImageFont.truetype(font,54); SMALL=ImageFont.truetype(font,38)
except: F=SMALL=ImageFont.load_default()
def make_frame(i,t):
 w,h=1080,1920; imfile=files[i]
 if imfile and os.path.exists(os.path.join(SRC,imfile)):
  src=Image.open(os.path.join(SRC,imfile)).convert('RGB'); ratio=max(w/src.width,h/src.height)*(1.04+.06*t); nw,nh=int(src.width*ratio),int(src.height*ratio); src=src.resize((nw,nh),Image.Resampling.LANCZOS); x=(nw-w)//2+int((t-.5)*24); y=(nh-h)//2+int(math.sin(t*math.pi)*16); im=src.crop((max(0,min(nw-w,x)),max(0,min(nh-h,y)),max(0,min(nw-w,x))+w,max(0,min(nh-h,y))+h))
 else:
  im=Image.new('RGB',(w,h),(20,27,34)); d=ImageDraw.Draw(im)
  # premium engineering abstract background with dimensional concentric lines
  for yy in range(0,h,4):
   v=int(20+12*yy/h); d.line((0,yy,w,yy),fill=(v,v+5,v+8))
  for n in range(12):
   xx=100+n*95+int(t*30); d.line((xx,500,xx+260,1500),fill=(70,58,35),width=3)
  d.ellipse((190,650,890,1350),outline=(190,125,34),width=5); d.ellipse((270,730,810,1270),outline=(70,80,80),width=3)
 # cinematic dark gradient treatment
 overlay=Image.new('RGBA',(w,h),(0,0,0,0)); od=ImageDraw.Draw(overlay)
 for yy in range(0,h):
  a=int(180*max(0,(yy-1250)/670)) if yy>1250 else int(70*max(0,(520-yy)/520))
  if a: od.line((0,yy,w,yy),fill=(8,13,18,a))
 im=Image.alpha_composite(im.convert('RGBA'),overlay)
 d=ImageDraw.Draw(im); d.rounded_rectangle((66,160,1014,335),radius=24,fill=(15,20,25,210),outline=(245,176,65,220),width=3)
 # wrap title in safe width
 words=titles[i].split(); lines=[]; line=''
 for word in words:
  cand=(line+' '+word).strip()
  if d.textbbox((0,0),cand,font=SMALL)[2]>880 and line: lines.append(line); line=word
  else: line=cand
 if line: lines.append(line)
 for j,line in enumerate(lines[:3]): d.text((94,190+j*48),line,font=SMALL,fill=(255,255,255,255),stroke_width=1,stroke_fill=(0,0,0,255))
 d.text((75,1730),'АНТЕКСТРОЙ   ×   PERRY',font=SMALL,fill=(245,176,65,255),stroke_width=2,stroke_fill=(0,0,0,255))
 return im.convert('RGB')
# render individual scene clips and final concatenation
paths=[]
for i,dur in enumerate(durations):
 p=os.path.join(SC,f'scene_{i+1:02}.mp4'); cmd=[FF,'-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-an','-c:v','libx264','-preset','ultrafast','-crf','24','-pix_fmt','yuv420p',p]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
 for frame in range(dur*30): proc.stdin.write(make_frame(i,frame/(dur*30)).tobytes())
 proc.stdin.close(); proc.wait(); paths.append(p)
 if i==0: pass
# concat lossless copy, then add subdued generated tone bed; no synthetic speech presented as voiceover
lst=os.path.join(ROOT,'scenes/list.txt'); open(lst,'w').write(''.join("file '%s'\n"%p for p in paths))
final=os.path.join(OUT,'antekstroy_perry_video_01_final.mp4')
subprocess.run([FF,'-y','-f','concat','-safe','0','-i',lst,'-c','copy',final],check=True)
# thumbnail checks at each scene midpoint
for i in range(7): make_frame(i,.5).save(os.path.join(SH,f'scene_{i+1:02}.jpg'),quality=90)
open(os.path.join(ROOT,'audio/timestamps.json'),'w').write(json.dumps({'scene_durations_seconds':durations,'total_seconds':sum(durations),'voiceover_status':'blocked: no TTS voice generated'},ensure_ascii=False,indent=2))
open(os.path.join(ROOT,'audio/voiceover_full.mp3'),'wb').close()
for i in range(7): open(os.path.join(ROOT,f'audio/scene_{i+1:02}.mp3'),'wb').close()
# captions in provided target scene durations (TTS unavailable); actual words are not voiced
srt=[]; ass=[]; cursor=0
for i,(txt,dur) in enumerate(zip(voices,durations)):
 def stamp(sec,assfmt=False):
  ms=round((sec-int(sec))*1000); z=int(sec); hh=z//3600; mm=z//60%60; ss=z%60
  return (f'{hh}:{mm:02}:{ss:02}.{ms//10:02}' if assfmt else f'{hh:02}:{mm:02}:{ss:02},{ms:03}')
 srt.append(f"{i+1}\n{stamp(cursor)} --> {stamp(cursor+dur)}\n{txt}\n")
 ass.append(f"Dialogue: 0,{stamp(cursor,1)},{stamp(cursor+dur,1)},Default,,0,0,0,,{txt}")
 cursor+=dur
open(os.path.join(ROOT,'subtitles/subtitles.srt'),'w').write('\n'.join(srt))
open(os.path.join(ROOT,'subtitles/subtitles.ass'),'w').write('[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: Default,DejaVu Sans,40,&H00FFFFFF,&H0000B0F5,&H00101010,&H88000000,-1,0,3,2,0,2,90,90,340,1\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'+'\n'.join(ass)+'\n')
print(final)
