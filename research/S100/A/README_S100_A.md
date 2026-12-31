# S100-A — Réplication Ising critique, géométrie et couplage indépendant de TLog
**Physique d'un modèle simulé, non expérience réelle.** Le monolithe V3.4.2 et la théorie originale restent intactes. S99-E avait qualifié le simulateur sur petites grilles par énumération exacte. S100 reprend ce noyau byte-identique, à tailles strictement nouvelles, avec graines distinctes et protocole R0 gelé. Les βc sont définis avant les calculs (2D exact, 3–5D estimés par littérature). Le couplage n'est pas construit à partir de TLog ; D connu topologiquement, mais intervient algébriquement dans sa convention de normalisation. Les corrections logarithmiques ne sont pas présumées dans la mesure ni dans l'ajustement physique.

## Plan et limites de portée
Grilles périodiques sans champ, D2 L24,32,40,48 ; D3 L14,16,20,24 ; D4 L12,14,16,18 ; D5 L8,9,10,11. DEV/DEV/CAL/HELD. Six chaînes à graines indépendantes par cellule, chacune 4000 clusters burn-in et 1536 mesures. Cadence fixe par dimension (D2:8 ; D3:16 ; D4/D5:32 clusters par mesure), sans lien temporel physique ; elle améliore le support de moments, pas la preuve de mélange ni le ralentissement critique physique. Un volet prospectif séparé, D4 L20 à six nouvelles chaînes, a été gelé après démarrage DEV mais avant sortie CAL/HELD et avant consultation des agrégats DEV, sans changement du protocole de base. Ce second HELD ne sert jamais à entraîner ou sélectionner des modèles. Un seul état β/βc=1 est testé dans ce volet: pas de prétention sur d'autres régimes ou d'état apparié de ξ/L entre dimensions. Voir les deux protocoles préfixés.
 
## Observables distinctes et couplage
U=1−⟨m⁴⟩/(3⟨m²⟩²) (Binder) ; χ₀=N⟨m²⟩, ξ_L=√(χ₀/⟨S_kmin⟩−1)/(2sin π/L), q=ξ/L ; u=g4=3 U / q^D. TLog=(D−4)ln(L/L0) n'est pas u. La définition physique de g4 est mesurée sur moments réels du modèle, mais g4, U, q et D ne sont ni indépendants algébriquement ni quatre sources indépendantes. La variation de g4 en tailles s'écrit exactement Δln g4=Δln U−D Δln q, si les termes sont positifs et D fixé. Cette identité est auditée ; le logarithme d'un ratio positif n'établit pas une loi logarithmique de la taille.
 
Les six chaînes sont unités indépendantes de rééchantillonnage ; bootstrap PCG64 2048 tirages entiers de chaînes, IC95 exploratoires. Les lignes de temps Wolff ne sont pas indépendantes. Garde ESS≥30 pour chaque E,m²,S de chaque chaîne, split Rhat des 12 demi-chaînes ≤1,10, ξ/g4 positifs, ≥95% bootstrap positifs et borne IC95 g4>0. Toutes les chaînes restent archivées. Ne jamais confondre support numérique et preuve d'asymptote.

## Résultats
Primaire R0 : **96 chaînes, 147456 mesures synthétiques**, 96/96 chaînes et 16/16 cellules qualifiées. Supplement séparé : 6 chaînes, 9216 mesures et 0/1 cellule qualifiée.
 
|D|L (split)|g4 [IC95]|Binder U|ξ/L|χ₀|ESS min|Porte|
|---:|---|---|---:|---:|---:|---:|---|
|2|24 (DEV)|2.2101 [2.1416;2.2797]|0.61179|0.91130|284.755|1168.5|OUI|
|2|32 (DEV)|2.1746 [2.0937;2.2741]|0.61184|0.91873|470.420|959.3|OUI|
|2|40 (CAL)|2.1811 [2.1621;2.1974]|0.61152|0.91713|697.316|780.1|OUI|
|2|48 (HELD)|2.2432 [2.1612;2.3272]|0.60941|0.90278|952.445|858.1|OUI|
|3|14 (DEV)|5.3444 [5.2832;5.4200]|0.47398|0.64317|270.526|693.0|OUI|
|3|16 (DEV)|5.5728 [5.4157;5.7614]|0.47185|0.63331|347.857|593.7|OUI|
|3|20 (CAL)|5.3100 [5.1214;5.5268]|0.47354|0.64436|550.281|488.9|OUI|
|3|24 (HELD)|5.3604 [5.2240;5.5187]|0.47532|0.64313|786.596|358.1|OUI|
|4|12 (DEV)|5.3852 [5.1230;5.6631]|0.36542|0.67171|394.608|495.7|OUI|
|4|14 (DEV)|5.4733 [5.1818;5.8073]|0.35569|0.66449|531.058|395.5|OUI|
|4|16 (CAL)|5.0454 [4.7175;5.3880]|0.36521|0.68264|732.981|321.9|OUI|
|4|18 (HELD)|4.9146 [4.5102;5.3009]|0.34528|0.67757|914.901|202.2|OUI|
|4|20 (HELD-SUPPL)|4.3142 [4.0479;4.6496]|0.34839|0.70157|1193.040|24.9|REFUS|
|5|8 (DEV)|3.1564 [3.0170;3.2907]|0.31928|0.78781|333.728|424.3|OUI|
|5|9 (DEV)|2.5645 [2.4031;2.7458]|0.31251|0.81770|455.886|305.9|OUI|
|5|10 (CAL)|2.1731 [2.0458;2.3065]|0.31610|0.84718|606.564|231.1|OUI|
|5|11 (HELD)|1.9352 [1.7437;2.1097]|0.30226|0.85932|748.070|47.5|OUI|

### Changements d'échelle DEV1 → HELD, mesures et décomposition
Quantiles du ratio g4 à partir de deux bootstrap de chaînes complètes indépendamment initialisés, mêmes graines déjà déclarées dans chaque cellule (aucune réutilisation de lignes). Décomposition exacte des variations observées ; les deux composantes peuvent se compenser. Ce sont comparaisons descriptives, pas des tests ajustés de la multiplicité entre D.

|D|L0→L|g4 relatif [IC95]|variation g4|Δln U|−D Δln q|Δln g4|TLog|Porte|
|---:|---|---|---:|---:|---:|---:|---:|---|
|2|24→48|1.0150 [0.9643;1.0640]|+1.50%|-0.00391|+0.01877|+0.01486|-1.38629|OUI|
|3|14→24|1.0030 [0.9740;1.0363]|+0.30%|+0.00281|+0.00019|+0.00300|-0.53900|OUI|
|4|12→18|0.9126 [0.8254;1.0033]|-8.74%|-0.05669|-0.03475|-0.09144|+0.00000|OUI|
|4|12→20|0.8011 [0.7347;0.8803]|-19.89%|-0.04772|-0.17400|-0.22173|+0.00000|REFUS, descriptif|
|5|8→11|0.6131 [0.5468;0.6750]|-38.69%|-0.05476|-0.43444|-0.48920|+0.31845|OUI|

**Interprétation prudente.** Le ratio D4 L12→20 est descriptif seulement : L20 échoue à la porte ESS_E même si l’IC bootstrap du ratio exclut 1. À D=4, TLog reste exactement zéro et le couplage de taille finie peut varier. La composante géométrique de g4 peut expliquer une grande partie de la variation ; on ne peut utiliser le même facteur D et le même q comme preuve indépendante d'une spécificité logarithmique. Un modèle marginal, une puissance ou une évolution affine en log du couplage peuvent être proches sur cette plage étroite de taille. Il faut confronter g4, U et ξ/L séparément ; le volet S100-B utilise les comparateurs prédéclarés. La tendance éventuelle en D5 est une comparaison de taille finie sous PBC, pas une mesure du flot nu. Les résultats S99 sur tailles plus petites sont contextuels, non réintégrés comme confirmation neuve. L'état β/βc=1 ne garantit pas même ξ/L entre dimensions. Au-dessus de la dimension critique, les effets de taille finie et variables dangereusement non pertinentes rendent extrapolation et schéma RG non interchangeables.

### Refus du protocole
- D4 L20 (HELD) : ess_E=24.902545183215366, ess_m2=148.26153536498023, ess_S=681.509597299888; Rhat E/m2/S=1.0366423241387706/1.0049476534384076/1.0021634677231923; bootstrap valides=2048/2048; g4=4.314235689251142, IC [4.047874516972212,4.649646463897474].
 
## Vérification de reproduction
- R0, audit indépendant des données brutes, SHA et congruences : 96 chaînes, 147456 observations, 784 moments, 784 observables physiques, 288 ESS (dot-product direct, pas FFT), 48 Rhat, 32768 rééchantillonnages. Les portes ont été reproduites.
- Supplément : 6 chaînes, 9216 observations, 2048 bootstrap vérifiés.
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
