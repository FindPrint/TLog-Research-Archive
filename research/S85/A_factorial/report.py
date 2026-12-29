import json,gzip,pathlib
P=pathlib.Path(__file__).resolve().parent
def rd(n):return json.loads(gzip.decompress((P/n).read_bytes()) if n.endswith(".gz") else (P/n).read_bytes())
r=rd("results.json.gz");alias=rd("alias.json")
jname=["Dynamique D","Réponse P","Capteur S"]
lines=["# S85-A — Trois non-linéarités, trois questions distinctes","",
"## Périmètre et méthode","",
"Factoriel 2×2×2, 96 groupes DEV, 128 CAL et 128 HELD indépendants, équilibrés. Les familles HELD 2–3 sont nouvelles par rapport à DEV/CAL 0–1. Intervention aléatoire commune connue; deux capteurs par horloge, redondants ou complémentaires, même coût de 128/256/384 valeurs selon le support. Les neuf orientations sont des transferts du diagnostic statique entre préfixes, pas des prévisions de transition future. Les 29 champs du vrai F3 via s57 V3.3.0 sont calculés; le backend natif n'est pas calculé dans ce banc. Base: résidus AR+commande et gain polynomial. Les classes/familles sont utilisées en ajout/retrait de champs, sans moyenne inter-ancres. C7 calibre les négatifs propres au facteur, autres facteurs mélangés; C8 représente disponibilité/masques, pas une observabilité garantie.",
"",
"## Résultats primaires, méso→méso","",
"| Acquisition | Cible | Brier simple | Brier +29/C8 | Gain | Erreurs simple/+29 (128) | FPR +29 | TPR +29 | Couverture +29 | Risque +29 |",
"|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
gates=[]
for mode in ["red","comp"]:
 for j in range(3):
  a=r[f"{mode}/meso/meso/simple/{j}"];b=r[f"{mode}/meso/meso/all29+C8/{j}"];gain=1-b["brier"]/a["brier"]
  risk="NA" if b["risk"] is None else f'{b["risk"]:.2%}'
  lines.append(f'| {mode} | {jname[j]} | {a["brier"]:.5f} | {b["brier"]:.5f} | {gain:.2%} | {a["errors"]}/{b["errors"]} | {b["fpr"]:.2%} | {b["tpr"]:.2%} | {b["coverage"]:.2%} | {risk} |')
  for key,ok in [("gain",gain>=.1),("FPR",b["fpr"]<=.05),("TPR",b["tpr"]>=.5),("couverture",b["coverage"]>=.6),("risque",b["risk"] is not None and b["risk"]<=.15)]:gates.append({"mode":mode,"target":jname[j],"criterion":key,"pass":bool(ok)})
lines.extend(["","### Acquisition à coût égal","","| Cible | Gain complément/redondant simple | Gain complément/redondant +29 |","|---|---:|---:|"])
for j in range(3):
 vals=[]
 for model in ["simple","all29+C8"]:
  a=r[f"red/meso/meso/{model}/{j}"];b=r[f"comp/meso/meso/{model}/{j}"];vals.append(1-b["brier"]/a["brier"])
 gates.append({"mode":"comp/red","target":jname[j],"criterion":"gain +29","pass":bool(vals[1]>=.1)})
 lines.append(f"| {jname[j]} | {vals[0]:.2%} | {vals[1]:.2%} |")
ng=sum(x["pass"] for x in gates)
lines.extend(["",f"**{ng}/{len(gates)} portes primaires** (5 par facteur et acquisition, plus trois duels +29). Aucune adoption générale si un seul critère échoue. La comparaison simple est descriptive complémentaire.","",
"## Neuf orientations (gain Brier +29 contre simple)","","| Apprentissage → test | Red D/P/S | Comp D/P/S |","|---|---|---|"])
for source in ("micro","meso","macro"):
 for target in ("micro","meso","macro"):
  vals=[]
  for mode in ["red","comp"]:
   vv=[1-r[f"{mode}/{source}/{target}/all29+C8/{j}"]["brier"]/r[f"{mode}/{source}/{target}/simple/{j}"]["brier"] for j in range(3)]
   vals.append(" / ".join(f"{g:.1%}" for g in vv))
  lines.append(f"| {source} → {target} | {vals[0]} | {vals[1]} |")
lines.extend(["","## Familles et ablations, observations exploratoires","","Ajouts donnant un Brier strictement inférieur à la base et retraits donnant un Brier inférieur à tous les champs, à méso→méso. Aucun choix de famille n'est recommandé en fonction de la réserve.","","| Mode | Facteur | Famille | Ajouts meilleurs/base | Retraits meilleurs/+29 |","|---|---|---|---:|---:|"])
for mode in ["red","comp"]:
 for j in range(3):
  pref=f"{mode}/meso/meso/";a=r[pref+f"simple/{j}"]["brier"];b=r[pref+f"all29+C8/{j}"]["brier"]
  for fam in ["H4","H8","typed","individual"]:
   counts=[]
   for typ,ref in [("add",a),("drop",b)]:
    ss=[v for k,v in r.items() if k.startswith(pref+f"{fam}/{typ}/") and k.endswith(f"/{j}")]
    counts.append(f"{sum(v['brier']<ref-1e-12 for v in ss)}/{len(ss)}")
   lines.append(f"| {mode} | {jname[j]} | {fam} | {counts[0]} | {counts[1]} |")
lines.extend(["","## Alias exact et identifiabilité","",f"Une même série y=h(x)=x+x³ est observée dans deux mondes à dynamique latente et capteur différents. Les données redondantes et leurs 29 champs sont identiques aux trois supports. La seconde mesure directe de l'état physiquement défini diffère, RMS **{alias['direct_state_rms_difference']:.8f}**, avec **{alias['budget_per_world']}** mesures par monde. La réponse peut changer en même temps sous changement de coordonnée; cet alias ne démontre donc pas qu'un facteur change seul. L'observation directe doit correspondre à une définition indépendante de l'état. Aucun algorithme sur y et sa copie bruitée ne peut lever l'alias exact; des capteurs réellement complémentaires peuvent le faire.",
"",
"## Limites et interprétation","","Les étiquettes D/P/S sont les mécanismes générateurs, non des classes physiques universelles. Un capteur non linéaire peut produire une signature apparente de non-linéarité sans dynamique non linéaire; un régime critique ou chaotique exige des observables dynamiques indépendantes. Aucune validation de H8 ou de la référence 4. Les nouvelles fonctions, taille d'échantillon, bruit et choix du modèle limitent le transfert. Les seuils C7 transportés ne garantissent pas leur niveau d'erreur, notamment sous nouvelle famille. L'abstention comporte deux seuils (.2 et seuil positif CAL), non un intervalle de confiance physique. Tous résultats de familles exploratoires, aucun réajustement HELD.",
"",
"## Rejouabilité","","Monolithe V3.3.0 SHA-256 84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3 inchangé. La commande python run.py held vérifie le pré-gel et calcule la réserve; python run.py replay reproduit les scores et l'alias; python audit.py vérifie indépendamment les scores, seuils et huit groupes recalculés. Le moteur exact doit être placé dans ../shared/ selon le nom indiqué dans run.py. Python/NumPy/scikit-learn requis. Données entièrement synthétiques. Les 29 valeurs, statuts et masques sources sont conservés."])
(P/"README_S85_A.md").write_text("\n".join(lines)+"\n")
(P/"gates.json").write_text(json.dumps({"passed":ng,"total":len(gates),"criteria":gates},sort_keys=True,indent=2)+"\n")
print("\n".join(lines[:25]))
