#!/usr/bin/env python3
"""Summarize held outputs; no new model choices or gates."""
import argparse,collections,csv,gzip,json,pathlib,numpy as np
p=argparse.ArgumentParser();p.add_argument("dev");p.add_argument("held");p.add_argument("out");a=p.parse_args();D=pathlib.Path(a.dev);H=pathlib.Path(a.held);O=pathlib.Path(a.out);O.mkdir(parents=True,exist_ok=True)
def r(p):
 with (gzip.open(p,"rt") if p.suffix==".gz" else p.open()) as f:return json.load(f)
s=r(H/"scores.json.gz");fit=r(D/"fit.json.gz");gr=r(H/"held_groups.json.gz");startup=r(H/"startup_control.json");t=s["model_scores"]
def f(x):return "NA" if x is None else f"{x:.6f}"
M="meso/meso/";A="micro/macro/"
rows=[]
for k,z in sorted(t.items()):
 for q,d in z.items():rows.append({"model":k,"stratum":q,**d})
keys=["model","stratum"]+sorted(set().union(*(r.keys() for r in rows))-{"model","stratum"})
with (O/"scores_all.csv").open("w") as ff:w=csv.DictWriter(ff,keys);w.writeheader();w.writerows(rows)
relations=[]
for k in sorted(t):
 if "/relation/" in k and k.endswith("/products"):
    add=k.removesuffix("/products")+"/additive";relations.append({"relation":k,"Brier_additive":t[add]["all"]["Brier"],"Brier_product":t[k]["all"]["Brier"],"gain":t[add]["all"]["Brier"]-t[k]["all"]["Brier"],"number_products":len(fit["models"][k]["products"])})
with (O/"relations.csv").open("w") as ff:w=csv.DictWriter(ff,relations[0]);w.writeheader();w.writerows(relations)
abl=[]
for v in ("full","triple"):
 for f0 in fit["mapping"]["fields"]:
    field=f0[2:];simple=t[M+v+"/simple"]["all"]["Brier"];full=t[M+v+"/29"]["all"]["Brier"];ad=t[M+v+"/add/"+field]["all"]["Brier"];drop=t[M+v+"/drop/"+field]["all"]["Brier"]
    abl.append({"view":v,"field":field,"gain_add":simple-ad,"gain_keep":drop-full})
with (O/"ablation_individual.csv").open("w") as ff:w=csv.DictWriter(ff,abl[0]);w.writeheader();w.writerows(abl)
family=[]
for v in ("full","triple"):
 for fam,cl in ((x,fit["mapping"][x]) for x in ("H4","H8","typed")):
    for field in cl:
       pa=M+v+"/"+fam+"/";b0=t[M+v+"/simple"]["all"]["Brier"];b1=t[M+v+("/H8" if fam=="H8" else "/29")]["all"]["Brier"]
       ad=t[pa+"add/"+field]["all"]["Brier"];drop=t[pa+"drop/"+field]["all"]["Brier"]
       family.append({"view":v,"family_type":fam,"family":field,"gain_add":b0-ad,"gain_keep":drop-b1})
with (O/"ablation_families.csv").open("w") as ff:w=csv.DictWriter(ff,family[0]);w.writeheader();w.writerows(family)
inventory=collections.Counter();flips={}
for g in gr:
 for h,row in g["views"].items():
  for view in ("full","raw","trend","residual"):
   for c in ("x","y"):
    for k,d in row[view][c]["fields"].items():inventory[(h,view,c,k,d["status"])]+=1
  for c in ("x","y"):
   for k in ("LevinaBickel","TwoNN"):
    raw=row["raw"][c]["fields"][k]["value"]
    for rep in ("trend","residual"):
      z=row[rep][c]["fields"][k]["value"]
      q=flips.setdefault((h,c,k,rep),[0,0])
      if isinstance(raw,(int,float)) and isinstance(z,(int,float)):q[0]+=1;q[1]+=int(np.sign(raw-4)!=np.sign(z-4))
with (O/"field_availability.csv").open("w") as ff:
 w=csv.writer(ff);w.writerow(["horizon","view","channel","field","status","count"]);w.writerows([(*k,v) for k,v in sorted(inventory.items())])
with (O/"ref4_descriptive.csv").open("w") as ff:
 w=csv.writer(ff);w.writerow(["horizon","channel","field","transform","comparable","sign_changes"]);w.writerows([(*k,*v) for k,v in sorted(flips.items())])
rel_gain=np.asarray([x["gain"] for x in relations]);rel_n=sum(x["number_products"]>0 for x in relations)
part=[t[M+f"partition/{j:02d}/products"]["all"]["Brier"] for j in range(13)]
summary={"gates":s["gates"],"models":len(fit["models"]),"predictions":len(gr)*len(fit["models"]),"n_held":len(gr),"primary":{k.removeprefix(M):t[k]["all"] for k in [M+v+"/"+f for v in ("full","raw","trend","residual","pair","triple") for f in ("simple","29","H8")]},
"relation_product_cells":len(relations),"relation_nonempty":rel_n,"positive_relation_gains":int((rel_gain>0).sum()),"mean_relation_gain":float(rel_gain.mean()),"median_relation_gain":float(np.median(rel_gain)),
"placebo_actual_brier":part[0],"placebo_brier":part[1:],"placebos_equal_or_better":sum(x<=part[0] for x in part[1:]),"startup_control":{k:v for k,v in startup.items() if k!="rows"},"ref4_sign_flips":sum(v[1] for v in flips.values()),"ref4_sign_comparable":sum(v[0] for v in flips.values())}
(O/"SUMMARY.json").write_text(json.dumps(summary,indent=2,sort_keys=True,allow_nan=False)+"\n")
lines=["# S84-A : falsification synthétique sur deux flux", "",
"V3.3.0 candidate gelée. Protocole avant DEV, modèles et calibration gelés avant HELD, groupe indépendant comme unité statistique. **Aucun gain local ne certifie une cause ni une loi universelle.**",
"",f"96 groupes DEV, 96 HELD ; {len(fit['models'])} modèles, {len(gr)*len(fit['models'])} prédictions HELD. Réserves nulles : 64 groupes ; 48 CAL-négatifs distincts, 12 alias témoins hors scores. Deux canaux × 3 horizons, 4 représentations, 29 valeurs et statuts F3. Toutes les acquisitions incluent l'amorçage (32 points par canal) ; le comparateur fort brut utilise toute l'acquisition. Les vues communes partagent exactement les mêmes emplacements.",
"", "## Portes gelées", "", "| Porte | Gain Brier ou résultat | IC95 groupé | p Holm | Passe |","|---|---:|---:|---:|---|"]
for i,g in enumerate(s["gates"],1):
 if i<=5:lines.append(f"| G{i}: {g['candidate']} vs {g['comparator']} | {f(g['gain'])} | [{f(g['ci95'][0])}, {f(g['ci95'][1])}] | {f(g['holm'])} | {g['passed']} |")
 elif i==6:lines.append(f"| G6 : nul global | {g['false_alerts']}/{g['n']} ; sup Wilson {f(g['wilson_upper'])} | — | — | {g['passed']} |")
 else:lines.append(f"| G7 : opérationnel | TPR {f(g['triple_TPR'])} vs {f(g['raw_TPR'])} ; sup Wilson FP {f(g['triple_FPR_wilson_upper'])} | — | — | {g['passed']} |")
lines+=["",f"**{sum(x['passed'] for x in s['gates'])}/7 portes**. Marge, IC et Holm tous nécessaires sur G1–G5.",
"", "## Détection au méso", "", "| Vue | Simple | +29 | H8 |","|---|---:|---:|---:|"]
for v in ("full","raw","trend","residual","pair","triple"):lines.append("| "+v+" | "+" | ".join(f(t[M+v+"/"+k]["all"]["Brier"]) for k in ("simple","29","H8"))+" |")
lines+=["","H8 : confinement, rugosité, transition, ralentissement, complexité, croissance Lyapunov locale, nul, qualification. Plusieurs observables simples sont dans la baseline, pas de gain fictif par changement de budget. C8 continuité constante dans le banc principal (pas de dispersion). Les familles typées proviennent des shared_source effectives F3, sans moyenne de grandeurs incompatibles.",
"", "## Neuf orientations (Brier)", "", "| Source→cible | Full simple | Full +29 | Raw +29 | Pair +29 | Triple H8 | n à risque | Full simple (risque) | Triple H8 (risque) |","|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
for h in ("micro","meso","macro"):
 for q in ("micro","meso","macro"):
    pre=f"{h}/{q}/";arr=[f(t[pre+k]["all"]["Brier"]) for k in ("full/simple","full/29","raw/29","pair/29","triple/H8")];d=t[pre+"full/simple"].get("at_risk");e=t[pre+"triple/H8"].get("at_risk")
    lines.append("| "+h+"→"+q+" | "+" | ".join(arr)+f" | {d['n'] if d else '—'} | {f(d['Brier']) if d else '—'} | {f(e['Brier']) if e else '—'} |")
lines+=["","Seules les orientations vers le futur sont des prédictions prospectives d'état ; les cibles déjà survenues sont conservées. Le sous-groupe à risque, fondé sur la vérité simulée, ne devient pas un oracle de production.",
"", "## Interactions, familles et placebos", "",
f"{len(relations)} cellules orientées (8×8×2), dont {rel_n} produits numériques estimables. {int((rel_gain>0).sum())} gains positifs descriptifs, gain médian {f(float(np.median(rel_gain)))} et moyen {f(float(rel_gain.mean()))}. Les inversions x↔y assignent les familles aux canaux ; il ne s'agit pas d'un test causal. Les 12 partitions placebos de cardinalité H4 identique donnent {sum(x<=part[0] for x in part[1:])}/12 scores meilleurs ou égaux à la partition réelle. Brier réel {f(part[0])}, plage placebo [{f(min(part[1:]))}, {f(max(part[1:]))}]. Aucun p-value de choix de partition après coup.",
"Chaque champ (29×2 vues) et famille H4/H8/typed a des ablations ajout et retrait en meso→meso. CSV complets ; aucune moyenne entre estimands, aucune sélection a posteriori de meilleur sous-ensemble.",
"", "## C7, C8 et alias", "",
f"Sur 256 groupes IID nouveaux pour le contrôle causal croissant 16→64, variances empiriques {f(startup['variance_unbiased'][0])}, {f(startup['variance_unbiased'][1])}. Variances attendues analytiques {f(startup['expected_variance'][0])}, {f(startup['expected_variance'][1])}, ratio {f(startup['expected_ratio'])}. L'amorçage peut créer une différence de variance sans changement physique. Témoin indépendant des scores d'efficacité, non extrapolable aux axes irréguliers ou modèles robustes.",
"Les 12 paires alias ont observations identiques, vérités méso opposées et toutes prédictions identiques. Aucune fonction déterministe de ces observations ne peut résoudre le mécanisme pour les deux mondes ; erreur équilibrée minimax 50 %. Les diagnostics gap/suffixe sont structurels, pas groupes HELD. Une sensibilité observée à une dérivée n'est pas un capteur indépendant.",
"", f"Inventaire descriptif : {summary['ref4_sign_flips']}/{summary['ref4_sign_comparable']} inversions du signe d−4 entre brut commun et tendance/résidu pour TwoNN et LevinaBickel, à n fixe. Ni validation de 4, ni observation d'un régime physique.",
"", "## Reprise et limites", "",
"Le monolithe n'est pas inclus dans les données de campagne : [V3.3.0 candidate](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s83-controlled-detrending-v33-evidence/TLog_V3_3_0_Universel_Candidate.py). Vérifier PRE_DEV.sha256 et PREHELD.sha256 ; exécuter python run.py dev --mono /chemin/TLog_V3_3_0_Universel_Candidate.py --out dev_replay --jobs 2 ; puis python run.py held --mono /chemin/... --fit-dir dev_replay --out held_replay --jobs 2. Comparer JSON gzip. Audit : python audit.py dev held --out audit_replay.json. Versions environnement dans dev/environment.json. Groupe synthétique, support déclaré sans résolution physique, estimands F3 non certifiés, un modèle linéaire régularisé et produits standardisés, familles négatives explicitement construites. Nul global valable pour mélange calibration, pas toutes les dynamiques.",
"Aucune donnée tierce et aucune conclusion de calibration physique D. Résultats et contre-exemples négatifs conservés."]
(O/"REPORT.md").write_text("\n".join(lines)+"\n")
print(json.dumps(summary,indent=2))
