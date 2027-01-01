"""Deterministic SVG comparison (read aggregate JSON; no scientific recomputation)."""
import json,html
from pathlib import Path
H=Path(__file__).resolve().parent;r=json.loads((H/'results.json').read_text())['models']
colors=['#526b8b','#6c8e8a','#18827b','#ad7048','#ae4e5f']
labels=['Persistance','Contexte','Résumés','+29 estimateurs','+ signatures']
a=['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="460" viewBox="0 0 900 460">','<rect width="900" height="460" fill="#fff"/>','<g font-family="Arial,sans-serif" fill="#223143">','<text x="30" y="36" font-size="23" font-weight="bold">S113 — Erreur de prévision, outils réservés</text>','<text x="30" y="60" font-size="14">MAE moyenne par cas (mm), plus petit = meilleur. 8 cas HELD.</text>']
scale=520/.12
for i,model in enumerate(['Ridge','ExtraTrees']):
 a.append(f'<text x="30" y="{92+170*i}" font-weight="bold" font-size="17">{model}</text>')
 for j,(k,lab,col) in enumerate(zip(['PERSIST','CONTEXT','BASE','FULL','SIGN'],labels,colors)):
  v=r[k if j==0 else model+'_'+k]['mae'];y=100+170*i+25*j
  a.extend([f'<text x="190" y="{y+14}" text-anchor="end" font-size="14">{html.escape(lab)}</text>',f'<rect x="205" y="{y}" width="{v*scale:.4f}" height="17" fill="{col}"/>',f'<text x="{215+v*scale:.4f}" y="{y+14}" font-size="14">{v:.5f}</text>'])
a+=['<text x="30" y="436" font-size="14">Pilotage local ; aucune validation externe. V3.5.0 inchangée.</text>','</g></svg>']
(H/'comparison_mae.svg').write_text('\n'.join(a)+'\n')
