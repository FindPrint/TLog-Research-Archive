# S71-D-R1 — Géométrie contrôlée : résultats et verdict

**Nouvelle campagne de remplacement, distincte de S71-D initial perdu lors d'une réinitialisation.** Ce rapport ne revendique pas la récupération de ses résultats. Protocole et code gelés avant DEV, calibrateur DEV gelé avant HELD. Source V3.2.5 SHA e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc inchangée. 48 DEV et 48 HELD, graines identités strictement disjointes, 2 géométries exactes (cube uniforme, tore uniforme plongé cos/sin), d=2/4/8, 8 répétitions par cellule. 288 vues de nuage, 1 152 estimations native/F3 TwoNN/LB sur métrique standardisée partagée, 576 diagnostics supplémentaires métrique native brute. Vues n=96/192/384 imbriquées, 96 groupes indépendants et non 288. Coverage 100% sur les 48 HELD, n192. Les deux méthodes ont un estimand de dimension intrinsèque locale conditionnelle commun, mais calculs différents. F3 Theiler=0 (nuage IID, pas de série ordonnée), cap 420 non atteint, k10 pour LB. Les mêmes données standardisées sont fournies aux deux backends; F3 conserve sa standardisation interne.

## 1. Équivalence locale, pas qualification universelle
Les 10 portes préfixées comprennent 4 précision calibrée, 4 gains de calibration, 2 équivalences native/F3. **2/10 passent**, les seules équivalences descriptives de méthodes dans ce périmètre :

| Paire | (d_native−d_F3)/d moyenne | IC95% bootstrap stratifié | Médiane de l'écart absolu relatif | Porte |
|---|---:|---:|---:|---|
| TwoNN | −0,004227 | [−0,004361;−0,004101] | 0,004099 | PASS |
| Levina–Bickel | +0,040040 | [0,034229;0,045913] | 0,037247 | PASS |

Critère fixé : intervalle entièrement dans ±0,10, médiane absolue ≤0,15 et couverture commune ≥90%. Il s'agit d'une équivalence pratique selon la marge choisie, **pas égalité de l'algorithme ni de chaque estimation individuelle**. Pas de généralisation aux séries, aux m/tau divergents, aux projections, aux métriques brutes anisotropes, ou aux plafonds d'échantillonnage. Les deux C2/C3 de la théorie peuvent ainsi être comparés ici après un contrat commun explicite ; sur les batteries courantes ils ne mesurent pas nécessairement le même nuage.

## 2. Calibration affine : échec indépendant
Erreur moyenne absolue relative à la dimension exacte (MAE/d), n192 :

| Méthode | Brute | Calibration DEV sur HELD | Gain brut−calibré | IC95% gain |
|---|---:|---:|---:|---|
| TwoNN natif | 0,13119 | 0,16092 | −0,02973 | [−0,04747;−0,00838] |
| TwoNN F3 | 0,13104 | 0,16092 | −0,02988 | [−0,04817;−0,00887] |
| LB natif | 0,14780 | 0,18064 | −0,03283 | [−0,03715;−0,02799] |
| LB F3 | 0,13885 | 0,17597 | −0,03711 | [−0,04371;−0,03025] |

0/4 précision calibrée (MAE/d≤0,15, borne sup≤0,20, chaque famille≤0,20, couverture≥90%), 0/4 gain calibré (gain≥0,02, borne inf>0, couverture≥90%). Les estimateurs bruts obtiennent ici des erreurs relatives moyennes inférieures à 0,15, mais le protocole ne prévoyait pas leur adoption comme porte séparée : constat descriptif. Une calibration choisie sur DEV ne garantit pas d'améliorer une métrique relative sur HELD, notamment car OLS minimisait l'erreur quadratique absolue de d, pas l'erreur relative. Cette distinction fait partie du choix pré-gelé; ne pas la corriger en post-hoc. Aucun calibrateur adopté.

## 3. Références 2/4/8 et libre seuil DEV
Balanced accuracy de la cible géométrique indépendante d=8 vs d=2/4 (les valeurs du calibrateur sont utilisées, sans redéfinir la vérité) :

| Méthode | r2 | r4 | r8 | seuil DEV libre | BA HELD libre |
|---|---:|---:|---:|---:|---:|
| TwoNN natif | .500 | .875 | .750 | 5.5 | .96875 |
| TwoNN F3 | .500 | .875 | .750 | 5.5 | .96875 |
| LB natif | .500 | .875 | .750 | 5.5 | 1.000 |
| LB F3 | .500 | .875 | .750 | 5.625 | 1.000 |

Le seuil libre est appris avec les seules 48 géométries DEV, sur grille préfixée et sans regarder HELD. Le seuil logique pour distinguer d=8 contre d≤4 est entre 4 et 8 : ce résultat illustre une calibration spécifique à la cible, non un nouveau seuil critique universel. La référence 4 est bonne dans la classification ternaire autour de 4 (macro rappel .8125–.9375 suivant méthode) parce que le design contient d2/4/8 et une bande ±10% fixée; ne pas comparer directement ses scores ternaires aux références 2/8 qui possèdent seulement 2 catégories de vérité présentes. Tables complètes et comptes dans RESULTS.json. Pas de sélection de seuil sur réserve.

## 4. T_log : multiplier n réellement ou seulement dans la formule
Pour chaque couple d mesuré au n192 et n'=96/384 et référence r2/4/8, la valeur d fixe donne identité
(T(n',d)−T(n,d))=(d−r)ln(n'/n),
sans changement de signe puisque n,n'>1. Sur les 3×384 comparaisons, zéro changement de signe en changeant uniquement n dans la formule. Après véritable ré-estimation de la dimension sur les préfixes plus courts/longs, 37/384 changements de signe à r2, 4/384 à r4, 0/384 à r8. Les identités de décomposition sont vérifiées : 
ΔT=(d'−d)ln(n')+(d−r)ln(n'/n).
Il faut donc mesurer séparément taille, support et estimation. Cela ne démontre pas que r8 est robuste à toute dynamique ou toute résolution; il s'agit d'un seul banc de géométrie sans prétention physique.

## 5. Contre-exemple multifractal exact
Mesure produit de 8 Cantors ternaires à poids (4/5,1/5), avec séparation stricte, dimensions généralisées analytiques : D0=8ln2/ln3=5,047438; D1=8H(p)/ln3=3,643887; D2=−8ln(p²+(1−p)²)/ln3=2,808361. Les trois dimensions concernent **la même mesure et le même support**. D0>4>D1>D2 : même objet, signes T_log différents selon estimand. Ce n'est ni modification du régime physique, ni erreur de calcul. Les moments de niveaux 1..12 sont contrôlés exactement avec fractions rationnelles, et le produit de masses au carré est élevé à la puissance 8. Il ne s'agit pas d'une validation empirique de D1/D2 du monolithe sur fractales.

## 6. Reproductibilité et limites
Rejeu complet à partir des graines avec le script gelé : les 6 fichiers DEV, CALIBRATION, MULTIFRACTAL, DEV_SEAL, HELD, RESULTS concordent **octet pour octet**. Les nuages sont régénérables par SeedSequence; leurs empreintes brutes et standardisées sont incluses, pas nécessaire de conserver chaque coordonnée dans un fichier volumineux. Le code vérifie le sceau protocole et source, puis le sceau DEV avant HELD. Tous les 6 fichiers conservés, y compris refus. Exécution : placer le monolithe exact au chemin relatif attendu ou adapter uniquement ce chemin de lecture, puis `python run.py DEV`, `python run.py HELD`; pour rejeu isolé `python run.py REPLAY --out replay`. Environnement Python 3.12, versions numériques dans ENVIRONMENT.json. Ne pas substituer les métriques natives brutes au contrat principal.

**Verdict :** deux estimands locaux suffisamment proches dans des conditions communes et très contrôlées, mais pas d'équivalence globale ni de justification universelle de d=4. La calibration affine échoue, le seuil libre est lié à la cible géométrique, le multifractal oppose des estimands légitimement différents. Aucun changement au monolithe ni réorganisation de classe ad hoc. Maintenir la séparation des catégories de grandeur, du support et de la référence nulle avant un nouveau test.
