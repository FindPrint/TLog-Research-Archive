from pathlib import Path
import json,html
H=Path(__file__).resolve().parent;x=json.loads((H/'results.json').read_text())
E=['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="650" viewBox="0 0 1120 650" role="img" aria-label="S117 — réplication des combinaisons et couverture multiquestion"><rect width="1120" height="650" fill="#f3f6fa"/>']
def t(a,b,z,f=14,w='normal',c='#203047'):E.append(f'<text x="{a}" y="{b}" font-family="DejaVu Sans,sans-serif" font-size="{f}" font-weight="{w}" fill="{c}">{html.escape(str(z))}</text>')
def r(a,b,w,h,c,rr=0):E.append(f'<rect x="{a}" y="{b}" width="{w}" height="{h}" rx="{rr}" fill="{c}"/>')
t(35,46,'S117 — Combinaisons utiles sous conditions, pas universelles',25,'bold')
t(35,73,'32 groupes réservés nominaux et 32 de transfert · V3.5.1 · 512 observations/canal',14)
for i,(label,side) in enumerate([('Vrai ralentissement / filtre','PHYS_FILTER'),('Transport / témoin','TRANSPORT_SHAM')]):
 bx=35+535*i;r(bx,103,515,260,'white',10);t(bx+15,133,label,20,'bold');t(bx+15,157,'Gain Brier de K8 vs BASE (%)',13)
 for j,m in enumerate(('LR','ET')):
  t(bx+16,190+j*79,m,14,'bold')
  for k,ct in enumerate(('Nominal','Transfert')):
   v=x['tasks'][side+':512']['K8'][m][k]['gain']*100;yy=197+j*79+23*k
   t(bx+16,yy+13,ct,12)
   origin=bx+310;E.append(f'<line x1="{origin}" y1="{yy-2}" x2="{origin}" y2="{yy+15}" stroke="#8392a4"/>')
   width=abs(v)*1.55;r(origin-width if v<0 else origin,yy,width,14,'#b94c55' if v<0 else '#128d76',2);t(bx+101,yy+13,f'{v:+.1f}%',12)
r(35,382,1050,222,'white',10);t(50,413,'Couverture simultanée des groupes — 3 niveaux et 4 bras',20,'bold')
for j,(k,label) in enumerate([('AB:BASE29:LR','A/B seuls, alias'),('ABCW:BASE29:LR','4 flux +29'),('ABCW:K8:LR','4 flux +K8')]):
 yy=430+j*48;t(50,yy+15,label,13,'bold')
 for i,ct in enumerate(('nominal','shift')):
  v=x['inverse_questions'][k]['holdouts'][ct]['intersection']['group_simultaneous_coverage'];xx=275+i*390;r(xx,yy,330,17,'#e1e7ed',3);r(xx,yy,330*v,17,'#149487' if i==0 else '#d66d50',3);t(xx,yy+35,f'{ct}: {round(v*32)}/32 groupes',12)
t(35,633,'La couverture nominale ne certifie ni le transport vers un autre instrument ni la causalité.',13,c='#57697b')
E.append('</svg>');(H/'comparison.svg').write_text(''.join(E)+'\n')
