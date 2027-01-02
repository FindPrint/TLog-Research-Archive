import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--summary',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
j=json.loads(a.summary.read_text())['summary']
# Deterministic vector illustration; no random rendering metadata.
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="940" height="550" viewBox="0 0 940 550">','<rect width="940" height="550" fill="#ffffff"/>','<style>text{font-family:Arial,sans-serif;fill:#25334a;font-size:14px}.title{font-size:21px;font-weight:bold}.sub{font-size:15px}</style>',
'<text x="40" y="34" class="title">S120-C • Identification conditionnelle et coût</text>','<text x="40" y="58" class="sub">Réserve 40 groupes/condition — interventions simulées autorisées</text>']
colors=['#1e7891','#ed9c54','#668d62','#854da0']
names=['fixe','aléatoire','contextuelle','minimax'];policies=['fixed','random','contextual','minimax']
for panel,(sc,b,title) in enumerate([('nominal',480,'Nominal, plafond 480'),('hidden_sensor',960,'Biais caché, plafond 960')]):
 x0=40+460*panel; y0=104
 svg.append(f'<text x="{x0}" y="{y0-12}" font-weight="bold">{title}</text>')
 for k,p in enumerate(policies):
  z=j[f'{b}|True|{sc}|{p}'];y=y0+42+k*73
  svg.append(f'<text x="{x0}" y="{y}">{names[k]}</text>')
  correct=z['dynamics']['correct'];false=z['dynamics']['false'];ab=z['dynamics']['abstain']
  x=x0+104
  for nn,cc in [(correct,'#389878'),(false,'#ca5152'),(40-correct-false,'#bdc6d2')]:
   w=nn*6.9;svg.append(f'<rect x="{x}" y="{y-14}" width="{w}" height="18" fill="{cc}"/>');x+=w
  svg.append(f'<text x="{x0+104}" y="{y+24}">{correct} corrects · {false} faux · coût {z["mean_cost"]:.1f}</text>')
svg += ['<rect x="42" y="448" width="24" height="15" fill="#389878"/><text x="72" y="460">Label vrai</text>','<rect x="190" y="448" width="24" height="15" fill="#ca5152"/><text x="220" y="460">Faux label</text>','<rect x="340" y="448" width="24" height="15" fill="#bdc6d2"/><text x="370" y="460">Abstention / ensemble vide</text>','<text x="40" y="505">Le budget de calcul est exprimé en charges de travail déclarées, non en coût physique.</text>','<text x="40" y="526">Un singleton conditionnel n’est jamais une preuve causale; le biais caché invalide l’enveloppe.</text>','</svg>']
a.output.write_text('\n'.join(svg)+'\n')
