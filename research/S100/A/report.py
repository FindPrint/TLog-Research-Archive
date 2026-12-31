import pathlib,csv,json,math
p=pathlib.Path(__file__).parent
def read(x):
 with open(x,newline='') as f:return list(csv.DictReader(f))
r=read(p/'aggregate.csv');s=read(p/'summary.csv')
ext=read(p/'extension_D4_L20'/'aggregate_HELD.csv')
es=read(p/'extension_D4_L20'/'summary_HELD.csv')
decomp=json.loads((p/'ENDPOINT_DECOMPOSITION.json').read_text())
audit=json.loads((p/'AUDIT.json').read_text()); extaudit=json.loads((p/'extension_D4_L20'/'AUDIT.json').read_text())
out=[]
out.append("""# S100-A — Réplication Ising critique, géométrie et couplage indépendant de TLog
**Physique d'un modèle simulé, non expérience réelle.** Le monolithe V3.4.2 et la théorie originale restent intactes. S99-E avait qualifié le simulateur sur petites grilles par énumération exacte. S100 reprend ce noyau byte-identique, à tailles strictement nouvelles, avec graines distinctes et protocole R0 gelé. Les βc sont définis avant les calculs (2D exact, 3–5D estimés par littérature). Le couplage n'est pas construit à partir de TLog ; D connu topologiquement, mais intervient algébriquement dans sa convention de normalisation. Les corrections logarithmiques ne sont pas présumées dans la mesure ni dans l'ajustement physique.

## Plan et limites de portée
Grilles périodiques sans champ, D2 L24,32,40,48 ; D3 L14,16,20,24 ; D4 L12,14,16,18 ; D5 L8,9,10,11. DEV/DEV/CAL/HELD. Six chaînes à graines indépendantes par cellule, chacune 4000 clusters burn-in et 1536 mesures. Cadence fixe par dimension (D2:8 ; D3:16 ; D4/D5:32 clusters par mesure), sans lien temporel physique ; elle améliore le support de moments, pas la preuve de mélange ni le ralentissement critique physique. Un volet prospectif séparé, D4 L20 à six nouvelles chaînes, a été gelé après démarrage DEV mais avant sortie CAL/HELD et avant consultation des agrégats DEV, sans changement du protocole de base. Ce second HELD ne sert jamais à entraîner ou sélectionner des modèles. Un seul état β/βc=1 est testé dans ce volet: pas de prétention sur d'autres régimes ou d'état apparié de ξ/L entre dimensions. Voir les deux protocoles préfixés.
 
## Observables distinctes et couplage
U=1−⟨m⁴⟩/(3⟨m²⟩²) (Binder) ; χ₀=N⟨m²⟩, ξ_L=√(χ₀/⟨S_kmin⟩−1)/(2sin π/L), q=ξ/L ; u=g4=3 U / q^D. TLog=(D−4)ln(L/L0) n'est pas u. La définition physique de g4 est mesurée sur moments réels du modèle, mais g4, U, q et D ne sont ni indépendants algébriquement ni quatre sources indépendantes. La variation de g4 en tailles s'écrit exactement Δln g4=Δln U−D Δln q, si les termes sont positifs et D fixé. Cette identité est auditée ; le logarithme d'un ratio positif n'établit pas une loi logarithmique de la taille.
 
Les six chaînes sont unités indépendantes de rééchantillonnage ; bootstrap PCG64 2048 tirages entiers de chaînes, IC95 exploratoires. Les lignes de temps Wolff ne sont pas indépendantes. Garde ESS≥30 pour chaque E,m²,S de chaque chaîne, split Rhat des 12 demi-chaînes ≤1,10, ξ/g4 positifs, ≥95% bootstrap positifs et borne IC95 g4>0. Toutes les chaînes restent archivées. Ne jamais confondre support numérique et preuve d'asymptote.

""")
out.append(f"""## Résultats
Primaire R0 : **{len(s)} chaînes, {sum(int(x['n']) for x in s)} mesures synthétiques**, {sum(int(x['qualified']) for x in s)}/{len(s)} chaînes et {sum(int(x['qualified']) for x in r)}/{len(r)} cellules qualifiées. Supplement séparé : {len(es)} chaînes, {sum(int(x['n']) for x in es)} mesures et {sum(int(x['qualified']) for x in ext)}/{len(ext)} cellule qualifiée.
 
|D|L (split)|g4 [IC95]|Binder U|ξ/L|χ₀|ESS min|Porte|
|---:|---|---|---:|---:|---:|---:|---|
""")
for d in [2,3,4,5]:
 for x in sorted([z for z in r+ext if int(z['D'])==d],key=lambda q:int(q['L'])):
  split=x['split'] if x not in ext else 'HELD-SUPPL'
  out.append(f"|{d}|{x['L']} ({split})|{float(x['g4']):.4f} [{float(x['g4_ci_lo']):.4f};{float(x['g4_ci_hi']):.4f}]|{float(x['binder']):.5f}|{float(x['xi_over_L']):.5f}|{float(x['chi']):.3f}|{min(float(x[k]) for k in ['ess_E','ess_m2','ess_S']):.1f}|{'OUI' if x['qualified']=='1' else 'REFUS'}|\n")
out.append("\n### Changements d'échelle DEV1 → HELD, mesures et décomposition\n")
out.append("Quantiles du ratio g4 à partir de deux bootstrap de chaînes complètes indépendamment initialisés, mêmes graines déjà déclarées dans chaque cellule (aucune réutilisation de lignes). Décomposition exacte des variations observées ; les deux composantes peuvent se compenser. Ce sont comparaisons descriptives, pas des tests ajustés de la multiplicité entre D.\n\n")
out.append("|D|L0→L|g4 relatif [IC95]|variation g4|Δln U|−D Δln q|Δln g4|TLog|Porte|\n|---:|---|---|---:|---:|---:|---:|---:|---|\n")
for x in decomp:
 out.append(f"|{x['D']}|{x['L0']}→{x['L']}|{x['u_end']/x['u0']:.4f} [{x['ratio_ci95'][0]:.4f};{x['ratio_ci95'][1]:.4f}]|{x['relative_change_percent']:+.2f}%|{x['delta_ln_binder']:+.5f}|{x['minus_D_delta_ln_xi_over_L']:+.5f}|{x['delta_ln_g4']:+.5f}|{x['Tlog_D4']:+.5f}|{'OUI' if x['q_0'] and x['q_end'] else 'REFUS, descriptif'}|\n")
out.append("\n**Interprétation prudente.** Le ratio D4 L12→20 est descriptif seulement : L20 échoue à la porte ESS_E même si l’IC bootstrap du ratio exclut 1. À D=4, TLog reste exactement zéro et le couplage de taille finie peut varier. La composante géométrique de g4 peut expliquer une grande partie de la variation ; on ne peut utiliser le même facteur D et le même q comme preuve indépendante d'une spécificité logarithmique. Un modèle marginal, une puissance ou une évolution affine en log du couplage peuvent être proches sur cette plage étroite de taille. Il faut confronter g4, U et ξ/L séparément ; le volet S100-B utilise les comparateurs prédéclarés. La tendance éventuelle en D5 est une comparaison de taille finie sous PBC, pas une mesure du flot nu. Les résultats S99 sur tailles plus petites sont contextuels, non réintégrés comme confirmation neuve. L'état β/βc=1 ne garantit pas même ξ/L entre dimensions. Au-dessus de la dimension critique, les effets de taille finie et variables dangereusement non pertinentes rendent extrapolation et schéma RG non interchangeables.\n")
bad=[x for x in r+ext if x['qualified']=='0']
if bad:
 out.append("\n### Refus du protocole\n")
 for x in bad:out.append(f"- D{x['D']} L{x['L']} ({x['split']}) : ess_E={x['ess_E']}, ess_m2={x['ess_m2']}, ess_S={x['ess_S']}; Rhat E/m2/S={x['rhat_E']}/{x['rhat_m2']}/{x['rhat_S']}; bootstrap valides={x['boot_g4_valid']}/{x['boot_n']}; g4={x['g4']}, IC [{x['g4_ci_lo']},{x['g4_ci_hi']}].\n")
else:
 out.append("\nAucun refus de cellule sous les portes déclarées ; ce résultat n'est pas une garantie d'équilibration ni de couverture des IC.\n")
out.append(f""" 
## Vérification de reproduction
- R0, audit indépendant des données brutes, SHA et congruences : {audit['chains_verified']} chaînes, {audit['observations_verified']} observations, {audit['moments_checked']} moments, {audit['physical_checked']} observables physiques, {audit['ess_checked']} ESS (dot-product direct, pas FFT), {audit['rhat_checked']} Rhat, {audit['bootstrap_replicates_verified']} rééchantillonnages. Les portes ont été reproduites.
- Supplément : {extaudit['chains_verified']} chaînes, {extaudit['observations_verified']} observations, {extaudit['bootstrap_replicates_verified']} bootstrap vérifiés.
- Les graines principales et supplémentaires sont disjointes des 192 graines S99 et entre elles (audit `SEED_AUDIT.json`). Les quatre chaînes sentinelles du protocole R0 et la sentinelle supplémentaire sont rejouées byte-identiques. Ce contrôle ne remplace pas une réplication indépendante, déjà assurée par les nouvelles graines du plan.
- Les fichiers exacts et toutes les séries synthétiques sont dans ce ZIP. Aucun fichier individuel ou externe privé. Aucun exécutable binaire redistribué.

Reproduction sur machine compatible :
```sh
g++ -O3 -std=c++17 -Wall -Wextra ising.cpp -o ising
python run.py --plan
sha256sum -c PRE_EXECUTION.sha256
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run.py --split DEV --workers 4
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run.py --split CAL --workers 4
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run.py --split HELD --workers 4
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run.py --combine --replay
OPENBLAS_NUM_THREADS=1 python audit.py
(cd extension_D4_L20 && g++ -O3 -std=c++17 -Wall -Wextra ising.cpp -o ising && python run.py --plan && sha256sum -c PRE_EXECUTION.sha256 && OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run.py --split HELD --workers 1 --replay)
OPENBLAS_NUM_THREADS=1 python audit.py extension_D4_L20
python decomp.py
sha256sum -c MANIFEST.sha256
```
Le driver reprend les fichiers bruts complètement présents ; pour une régénération réellement nouvelle utiliser un dossier vierge avec uniquement le code et protocoles, et comparer les hashes. Voir `RUNTIME.txt` pour versions, `COMBINE.log` et `extension_D4_L20/EXTENSION.log` pour replays. Les séries Wolff synthétiques ne sont pas des signaux physiques d'un organisme ni des mesures temporelles de relaxation.

Sources primaires et références de βc ainsi que convention de couplage : voir `PROTOCOL_A.md`. 
""")
(p/'README_S100_A.md').write_text(''.join(out))
