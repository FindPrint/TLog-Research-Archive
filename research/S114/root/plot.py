"""Two independent source panels; no pooled units. Exact data labels."""
from pathlib import Path
import json,html
H=Path(__file__).resolve().parent;A=json.loads((H/'results.json').read_text());B=json.loads((H/'../oxford/results.json').read_text());C=json.loads((H/'../slowing/results.json').read_text())
a=['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="720" viewBox="0 0 960 720">','<rect width="960" height="720" fill="#fafcfd"/>','<g font-family="Arial,sans-serif" fill="#192d40">','<text x="35" y="35" font-size="23" font-weight="bold">S114 — Comparateurs à huit variables</text>','<text x="35" y="60" font-size="15">MAE par outil/cellule, moyenne de trois menus. Échelles indépendantes ; plus petit = meilleur.</text>']
labels=['Contexte seul','CLASSIC','EST29','CSD spectrale','CSD ralentissement','SIGN','MIX'];cols=['#566b82','#2a9180','#4169ac','#ba8250','#ad545c','#8876ae','#708a4a']
for k,(r,src,unit,maxv) in enumerate([(A,'NASA (réanalyse)','mm',.055),(B,'Oxford (pilote externe)','mAh',1.9)]):
 yy=90+300*k;a.append(f'<text x="35" y="{yy}" font-size="20" font-weight="bold">{src} — {unit}</text>')
 for j,mod in enumerate(['Ridge','ExtraTrees']):
  x0=180+j*390;scale=215/maxv;a.append(f'<text x="{x0}" y="{yy+23}" font-size="16" font-weight="bold">{mod}</text>')
  for i,(lab,col) in enumerate(zip(labels,cols)):
   if i==0:v=r['scores'][f'CONTEXT/{mod}']['mae_tool' if k==0 else 'mae_cell']
   elif i==4:v=C['NASA' if k==0 else 'Oxford']['summary'][f'K8/{mod}']['mae_group']
   else:
    f=['','CLASSIC','EST29','CSD','','SIGN','MIX'][i];z=r['matched_budget_summary' if k==0 else 'summary'][f'{f}/K8/{mod}'];v=z['mean_mae_tool' if k==0 else 'mae']
   y=yy+32+i*32
   if j==0:a.append(f'<text x="{x0-8}" y="{y+17}" text-anchor="end" font-size="13">{html.escape(lab)}</text>')
   a.append(f'<rect x="{x0}" y="{y}" width="{v*scale:.3f}" height="19" rx="2" fill="{col}"/>')
   a.append(f'<text x="{x0+v*scale+5:.3f}" y="{y+15}" font-size="13">{v:.5f}</text>')
a+=['<text x="35" y="698" font-size="14">CSD ralentissement : supplément post-réserve ; aucune validation d’un mécanisme critique physique.</text>','</g></svg>']
(H/'comparison_K8.svg').write_text('\n'.join(a)+'\n')
