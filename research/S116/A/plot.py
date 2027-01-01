from pathlib import Path
import json,math,html
H=Path(__file__).resolve().parent
x=json.loads((H/'results_R1.json').read_text())
# deterministic SVG, no rasterized data or external dependencies; log Brier axis labeled
els=['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="660" viewBox="0 0 1120 660" role="img" aria-label="S116 — acquisition complémentaire et dimension conditionnelle"><rect width="1120" height="660" fill="#f3f6fa"/>']
def text(x,y,z,size=15,weight='normal',fill='#19283b',anchor='start'):
 els.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans,sans-serif" font-weight="{weight}" font-size="{size}" fill="{fill}" text-anchor="{anchor}">{html.escape(str(z))}</text>')
def rect(x,y,w,h,fill,r=0):els.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>')
text(40,48,'S116 — Mesurer davantage, pas moyenner davantage',27,'bold')
text(40,77,'Synthèse du banc contrôlé R1 · 32 groupes réservés · 512 observations par canal · comparaison exploratoire',14)
colors=['#315e93','#149485','#e0a043','#c35559']
for i,(key,title) in enumerate([('PHYS_FILTER','Ralentissement réel ou filtrage ?'),('TRANSPORT_SHAM','Transport modifié ou témoin ?')]):
 bx=40+530*i;rect(bx,105,510,320,'white',12);text(bx+18,134,title,19,'bold')
 text(bx+18,157,'Brier (plus bas = meilleur, axe log)',13)
 a=x['models'][f'512:{key}:ABCW']
 for j,(mod,label) in enumerate([('LR','Logistique'),('ET','ExtraTrees')]):
  y=188+j*105;text(bx+18,y,label,14,'bold')
  for k,method in enumerate(['CLASSICAL','BASE','BASE29']):
   value=a[method][mod]['brier'];v=math.log10(max(value,1e-5));length=(v+5)*63
   yy=y+9+22*k;rect(bx+118,yy,length,15,colors[k],3);text(bx+18,yy+13,method,12);text(bx+123+length,yy+13,f'{value:.5f}',12)
 text(bx+18,400,'A/B seuls : 0,25 pour toute configuration (alias exact).',12,fill='#58687c')
rect(40,445,1040,167,'white',12);text(58,474,'Dimension D — erreur absolue moyenne du retour local, n = 512',18,'bold')
for i,(label,value,col) in enumerate([('A−B + largeur W',x['dimensions']['512']['FILTER']['Dhat']['mae'],colors[1]),('Correction λ indépendante, filtre caché',x['dimensions']['512']['FILTER']['independent_lambda']['mae'],colors[3]),('Biais différentiel local invisible',x['dimensions']['512']['FILTER']['differential_bias']['mae'],colors[2])]):
 yy=494+i*33;text(58,yy+15,label,13);rect(405,yy,650*value,20,col,4);text(413+650*value,yy+15,f'{value:.4f}',13)
text(40,642,'Modèle synthétique déclaré : pas de validation universelle, pas de calibration sur les groupes réservés.',12,fill='#58687c')
els.append('</svg>');(H/'comparison.svg').write_text(''.join(els)+'\n')
