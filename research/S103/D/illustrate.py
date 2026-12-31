"""Human-readable illustration, never fed to model."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from generate import F
P=Path(__file__).resolve().parent
# deterministic, first HELD world/state by fixed index; no outcome selection.
files=[P/'images'/'HELD'/('00_0_'+k+'.png') for k in ('CLEAN','DECLARED','HIDDEN')]
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';f=ImageFont.truetype(font,18);small=ImageFont.truetype(font,14);title=ImageFont.truetype(font,22)
w,h=1500,900
canvas=Image.new('RGB',(w,h),'white');d=ImageDraw.Draw(canvas)
d.text((24,20),'S103-D | mêmes mesures, trois vues instrumentales (exemple synthétique)',font=title,fill='#183248')
left=250;top=98;panelw=408;panelh=58*10
for j,(name,p) in enumerate(zip(('Propre','Lacune déclarée','Désordre caché'),files)):
 x=left+j*panelw
 d.text((x,54),name,font=f,fill='#183248')
 a=Image.open(p).resize((panelw-22,panelh),Image.Resampling.NEAREST)
 canvas.paste(a,(x,top))
 cw=(panelw-22)/9
 for k,txt in enumerate(('Cible','Contrôle','Flux')):d.text((int(x+k*3*cw+3),76),txt,font=small,fill='black')
 for z in (3,6):d.line((int(x+z*cw),top,int(x+z*cw),top+panelh),fill='white',width=2)
for k,field in enumerate(F):
 d.text((24,top+k*20+2),field,font=small,fill='#253e50')
colors=[('#32b450','point résolu'),('#f5f5f5','zéro'),('#ffae14','dispersion DEV non résolue'),('#505050','indisponible'),('#b43cdc','hors support'),('#288cf0','catégorie fBm'),('#0fdcd2','catégorie fGn'),('#dcb414','spectre non qualifié'),('#aa6e50','autre catégorie'),('#000000','catégorie indisponible')]
d.text((24,695),'Chaque rôle : micro / méso / macro (96 / 192 / 384 points). Barre orange : relative négative; bleu : relative positive.',font=f,fill='#183248')
for j,(color,name) in enumerate(colors):
 x=25+(j%3)*485;y=740+(j//3)*30
 d.rectangle((x,y,x+20,y+20),fill=color,outline='black');d.text((x+28,y+1),name,font=small,fill='black')
d.text((24,865),'Illustration humaine seulement. Les labels et annotations ne sont jamais fournis aux modèles.',font=small,fill='#253e50')
canvas.save(P/'FIGURE_HUMAINE.png',optimize=False,compress_level=9)
