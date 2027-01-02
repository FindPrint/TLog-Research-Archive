import json,argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--audit',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();j=json.loads(a.audit.read_text())
s=['<svg xmlns="http://www.w3.org/2000/svg" width="850" height="450" viewBox="0 0 850 450">','<rect width="850" height="450" fill="#fff"/>','<style>text{font-family:Arial,sans-serif;fill:#233248;font-size:14px}.title{font-size:21px;font-weight:bold}</style>',
'<text class="title" x="25" y="32">S122-C · Stationnarité conditionnelle, coût et incertitude</text>','<text x="25" y="58">80 groupes nominaux, budget 3600 avec intervention simulée accessible</text>']
for n,(name,label) in enumerate((('fixed','Fixe'),('simple','Simple'),('random','Aléatoire'),('mc','MC adaptatif'))):
 z=j['nominal_high_budget'][name];y=104+n*59
 s.append(f'<text x="25" y="{y}">{label}</text>');s.append(f'<rect x="145" y="{y-15}" width="{z["correct"]*5}" height="16" fill="#45a27d"/>')
 s.append(f'<rect x="{145+z["correct"]*5}" y="{y-15}" width="{(80-z["correct"])*5}" height="16" fill="#bcc7d2"/>')
 s.append(f'<text x="560" y="{y}">{z["correct"]}/80 · coût {z["mean_cost"]:.1f}</text>')
s+=['<text x="25" y="365">w = πX/πY : intervalle transformé, aucune information indépendante ajoutée.</text>','<text x="25" y="392">Le transfert caché peut masquer une non-stationnarité et produire des labels faux.</text>','<text x="25" y="419">La réponse au modèle d’action ne constitue pas une preuve de causalité.</text>','</svg>']
a.output.write_text('\n'.join(s)+'\n')
