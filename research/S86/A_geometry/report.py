import pathlib,json,gzip
import numpy as np
P=pathlib.Path(__file__).resolve().parent
def rd(k):
 p=P/k;return json.loads(gzip.decompress(p.read_bytes()) if p.suffix==".gz" else p.read_bytes())
s=rd("summary.json");pr=rd("pred.json.gz");gs=rd("held.json.gz");y=np.array([g["D"] for g in gs]);audit=rd("audit.json")
def fmt(x):return "NA" if x is None else f"{x:.4f}"
def pc(x):return "NA" if x is None else f"{x:.2%}"
def aa(a):return np.asarray([np.nan if x is None else x for x in a])
lines=["# S86-A — Atlas des dimensions intrinsèques et métrologie", "",
"## Méthode","",
"112 DEV et 112 HELD indépendants, 14 valeurs de D, 8 répétitions par valeur, 2 familles DEV contre 2 familles HELD nouvelles. Les deux ambiances et les trois budgets sont appariés au sein de chaque groupe; 672 vues par partition. Les points proviennent de supports continus et de produits avec un Cantor binaire de profondeur 32, sans chronologie ni régime dynamique imposé. Les dimensions 3.5/3.75/4.25/4.5 sont des dimensions théoriques asymptotiques du support, pas des dimensions exactes du nuage fini. Le cas D=4 est commun à l'atlas entier et à la zone ciblée. Les transformations orthonormales et le graphe injectif lisse préservent la dimension intrinsèque, mais pas nécessairement le rang linéaire. Les estimands géométriques directs sont distincts des descripteurs de projection (29 champs F3 s57 avec order=unordered). Il n'existe pas ici de propriété de criticité, saturation ou chaos à inférer de 4.","",
"## Estimation directe, calibration DEV et transfert HELD","",
"| Vue | Estimand | Couverture brute | MAE brute | MAE calibrée | Gain apparié | IC95 delta MAE | Exactitude autour de 4 brute |","|---|---|---:|---:|---:|---:|---:|---:|"]
names=["native_TwoNN","native_LB","F3_TwoNN","F3_LB","F3_D1_slope","F3_D2_slope"]
for v,mm in s["metrics"].items():
 for name in names:
  a=mm["raw/"+name];b=mm.get("cal/"+name,{});c=mm["paired"].get(name,{})
  ci=c.get("ci95");cis="NA" if ci is None else f"[{ci[0]:.4f}; {ci[1]:.4f}]"
  lines.append(f"| {v} | {name} | {pc(a['coverage'])} | {fmt(a['mae'])} | {fmt(b.get('mae'))} | {pc(c.get('gain'))} | {cis} | {pc(a['near4_accuracy'])} |")
lines.extend(["","## Comparateurs supervisés","",
"| Vue | Simple rang/PCA | Simple+géométrie | Simple+projection29 | Tous | Gain géométrie | Gain projection29 |","|---|---:|---:|---:|---:|---:|---:|"])
for v,m in s["metrics"].items():
 lines.append(f"| {v} | {fmt(m['simple']['mae'])} | {fmt(m['simple+geometry']['mae'])} | {fmt(m['simple+projection29']['mae'])} | {fmt(m['all']['mae'])} | {pc(m['paired']['simple+geometry']['gain'])} | {pc(m['paired']['simple+projection29']['gain'])} |")
lines.extend(["",f"**{s['passed']}/{s['total']} portes primaires**, définies avant HELD; toutes les gates sont détaillées dans summary.json. Ne pas confondre une régression empirique sur labels de support avec une mesure autonome ou une loi générale.",
"","## Atlas numérique autour de 4 et jusqu'à 10","",
"Médiane [Q25;Q75], valeurs F3 géométriques brutes macro. Les nombres ne constituent pas des intervalles de confiance de dimension physique.","",
"| D vrai | Low TwoNN | Low LB | High TwoNN | High LB |","|---:|---:|---:|---:|---:|"])
for d in sorted(set(y)):
 cells=[]
 for v in ("low/macro","high/macro"):
  for name in ("F3_TwoNN","F3_LB"):
   a=aa(pr[v]["raw/"+name])[y==d];q=np.nanquantile(a,[.25,.5,.75])
   cells.append(f"{q[1]:.3f} [{q[0]:.3f};{q[2]:.3f}]")
 lines.append(f"| {d:g} | "+" | ".join(cells)+" |")
lines.extend(["","## Classes, familles et ablations exploratoires","","Nombre d'ajouts meilleurs que la base et de retraits améliorant le modèle complet, sans optimisation sur HELD.","","| Vue | Famille | Ajouts | Retraits |","|---|---|---:|---:|"])
for v,m in s["metrics"].items():
 for fam in ("H4","H8","typed","individual"):
  vv=[]
  for typ,baseline in (("add","simple"),("drop","all")):
   q=[a["mae"] for k,a in m.items() if k.startswith(f"{fam}/{typ}/")];vv.append(f"{sum(x<m[baseline]['mae']-1e-12 for x in q)}/{len(q)}")
  lines.append(f"| {v} | {fam} | {vv[0]} | {vv[1]} |")
lines.extend(["","## Qualification et limites","","Les 29 champs projetés, leurs masques/statuts, dispersions interquartiles et sources partagées sont conservés dans les données et dans summary.json. Ils ne sont pas 29 dimensions fractales comparables, et une grandeur temporelle (Lyapunov, ralentissement) ne reçoit pas de signification dynamique en l'absence d'ordre. La qualification de C7 ici se limite à une permutation inverse de l'ordre du même nuage et ne prétend pas fournir un modèle nul universel. La dimension physique D, la dimension ambiante, le rang, PCA95 et les estimations locales ne sont jamais assimilés. Le cap canonique S80 pour TwoNN/LB est testé; F3-D2 utilise son cap historique et une pente unique, pas un plateau, et n'est pas garanti invariant à l'ordre. F3-D1 est également une pente de portée finie sur sous-échantillon canonique; les comparaisons natives/F3 ont des métriques distinctes (Euclidienne vs standardisation par colonne). Les seuils d'acceptation autour de 4 ne sont pas des classes physiques. Les répliques imbriquées de tailles et ambiances ne sont pas indépendantes; l'IC apparié 2000 bootstrap utilise un seul couple de scores par groupe et par vue. Les six comparaisons de vue restent distinctes.","",
"## Figures","","- atlas_1_10D.png : médianes et IQR de 1 à 10, six vues, diagonale idéale.",
"- reference_4.png : résidus bruts et calibrés autour de 4.",
"- ambient_rank.png : D, dimensions ambiantes, rang et témoins de covariance, sans dessin trompeur en 10 dimensions.","",
"## Rejouabilité","",f"V3.3.0 gel exact SHA-256 84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3. Le kit préheld est inclus. Monolithe exact à placer au chemin attendu par run.py, s85/shared depuis la racine projet. Python, NumPy, scikit-learn, matplotlib. python run.py held vérifie le pré-gel avant calcul. python run.py replay reproduit exactement les prédictions. python analyze.py produit summary.json et les figures. python audit.py : {audit['assertions']} assertions, {audit['regenerated_groups']} groupes régénérés exactement. Les données publiques sont toutes synthétiques."])
(P/"README_S86_A.md").write_text("\n".join(lines)+"\n")
