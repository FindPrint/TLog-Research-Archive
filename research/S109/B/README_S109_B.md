# S109-B — Particules actives : dépendance aux échelles et à la mesure

**Statut : réanalyse descriptive de données physiques publiées, sans validation indépendante.** Aucun changement de monolithe. Aucun résultat n'établit une référence dimensionnelle universelle, ni une classification physique par le signe de TLog.

## 1. Provenance et qualification

Kurzthaler, C. ; Devailly, C. ; Arlt, J. ; Franosch, T. ; Poon, W. C. K. ; Martinez, V. A. ; Brown, A. T. (2018), *Probing the Spatiotemporal Dynamics of Catalytic Janus Particles with Single-Particle Tracking and Differential Dynamic Microscopy*, Phys. Rev. Lett. 121, 078001, [DOI 10.1103/PhysRevLett.121.078001](https://doi.org/10.1103/PhysRevLett.121.078001). Données : [Part 1, University of Edinburgh, DOI 10.7488/ds/2373](https://doi.org/10.7488/ds/2373), [page source](https://datashare.ed.ac.uk/items/6619cdd6-765f-45fa-8ee9-2f98bf634214). La licence du dépôt est [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), vérifiée sur le [fichier de licence](https://datashare.ed.ac.uk/bitstreams/03c588d1-31f4-4931-bacc-b885890a277e/download). Les tableaux et figures numériques produits ici sont **des transformations agrégées des données sous CC BY 4.0**, non des valeurs originales redistribuées, avec attribution explicite ; aucune approbation des auteurs impliquée. Aucun point individuel de trajectoire ne figure dans le ZIP public.

Les cinq fichiers compacts téléchargés (deux ZIP de figures, trajectoire, notice, licence) sont conformes **5/5** aux tailles et MD5 enregistrés par Edinburgh. SHA-256 et URI directes dans `results/summary.json`, vérification dans `SOURCE_QUALIFICATION.json`. CRC **26/26** entrées des deux ZIP. Les courbes théoriques ABP/RTP sont dans les archives du fournisseur mais ne sont **pas** utilisées comme nouvelles données. Le monolithe V3.4.6 n'est pas exécuté ni modifié sur ce volet ; la réanalyse utilise des observables physiques explicites.

| Source | Mesure et support | Unité de réplication |
|---|---|---|
| Fig. 1a | DDM (microscopie dynamique), 8 nombres d'onde, 172 retards | Séquence entière d'une préparation. |
| Fig. 1d | DDM + suivi de particules, chacun 8 nombres d'onde | Appariement du même sous-film vers 25 min ; **pas** deux acquisitions indépendantes. |
| Fig. 2 | ISF de suivi d'une particule, 12 nombres d'onde, 43 retards | Une seule trajectoire sélectionnée ; recalcul d'MSD sur le même trajet. |
| Part 2, DOI 10.7488/ds/2374 | Complément de films, pas d'autre table compacte publiée | Non téléchargé ; aucune cohorte indépendante admissible. |

Le nombre d'onde k est en µm⁻¹, l'échelle spatiale utilisée ici est L=1/k en µm, le retard tau est en secondes et l'ISF est sans dimension. Le trajet possède une cadence de 0,02 s et des coordonnées en µm. Le support spatial déclaré est 2D projeté ; le mouvement peut être affecté par la focalisation, le sous-film et le temps d'exposition. Calibration instrumentale et covariance des erreurs non indépendamment certifiées. La publication identifie notamment un effet des particules hors foyer sur les écarts DDM/suivi. Le protocole et ses limites ont été figés **avant lecture des données numériques** (`PROTOCOL_S109_B_SHA256.txt`), avec connaissance préalable de la publication. Cela ne transforme pas cette réanalyse de données historiques en confirmation prospective.

### Candidat refusé : Granik et al. 2019

[Article, DOI 10.1016/j.bpj.2019.06.015](https://doi.org/10.1016/j.bpj.2019.06.015), [page de données](https://anomdiffdb.github.io/DB/), [dépôt de code et données](https://github.com/AnomDiffDB/DB). Trois conditions expérimentales sont décrites (billes dans un réseau d'actine, mélange eau-glycérol et protéines membranaires). Le format annoncé est une matrice de positions x/y en pixels et numéro de trajectoire ; il ne contient pas de colonne de temps, de champ d'acquisition ou de groupe biologique indépendant. La documentation de code confirme que la conversion en coefficient de diffusion dépend de la taille du pixel et de l'intervalle entre pas. Aucun lien démontré entre ces étalonnages et les fichiers individuels. La page et le README demandent citation sans licence explicite de redistribution ; l'API GitHub indique `license:null` et aucun LICENSE à la racine. Les trois segments ZIP totalisent 139 127 774 octets ; deux MAT d'exemple plus petits existent, mais sans lever ces verrous. Il ne s'agit pas d'une impossibilité d'accès : les trois métadonnées HTTP répondent 200. Nous n'avons téléchargé aucun signal de ce candidat. **REFUSED_SOURCE_QUALIFICATION** : ni vérification de groupes indépendants ni qualification de licence suffisante. Aucun substitut synthétique, aucun contact sollicité.

## 2. Observables dérivées

Pour chaque courbe d'ISF échantillonnée, on rapproche la première traversée de f=0,5 par deux retards consécutifs, sans interpolation. Un représentant descriptif positif est la moyenne géométrique des retards formant le bracket. On examine les rapports entre ces temps caractéristiques, sans prendre le logarithme de l'ISF qui peut être négative. Pour deux échelles voisines L₁<L₂ :

```text
z = ln(tau_half(L₂)/tau_half(L₁)) / ln(L₂/L₁)
T_r = ln(tau_half(L₂)/tau_half(L₁)) - r ln(L₂/L₁)
```

Le second terme est exactement une tension relative de **cette observable** par rapport à la loi puissance de référence r. L'exposant z n'est ni une dimension géométrique ni une preuve de chaos. En présence des erreurs publiées, l'enveloppe conditionnelle correspond aux possibilités échantillonnées si ces erreurs sont réellement des bornes simultanées. Leur statut statistique et leur covariance ne sont pas qualifiés. Les brackets ne garantissent pas une première traversée continue entre deux observations. Un manque d'erreur donne un refus de la qualification par enveloppe, sans suppressions arbitraires.

Le fichier tracking de Fig. 1d contient 119 lignes numériques puis sept lignes explicitement NaN sans temps ; elles restent comptées comme manquantes de fin. Aucune compaction, aucune interpolation, aucun passage au travers d'un trou interne. Tous les retards positifs numériques valides sont conservés.

| Mesure | Résultat |
|---|---:|
| Valeurs expérimentales ISF analysées | 3 852 |
| Brackets de traversée échantillonnée | 36/36 |
| Brackets conditionnels avec erreur publiée | 20/36 |
| Intervalles spatiaux adjacents exploitables | 32/32 |
| Intervalles avec enveloppes conditionnelles | 18/32 |
| Replication physique indépendante qualifiée | 0 |

### Exposant local et référence

| Mesure | z min–max | Médiane descriptive z | MAE log-ratio r=1 | r=2 | r=4 |
|---|---:|---:|---:|---:|---:|
| Fig. 1a DDM | 1,093–1,632 | 1,235 | 0,10551 | 0,22103 | 0,87411 |
| Fig. 1d DDM | 1,107–1,704 | 1,314 | 0,11573 | 0,21081 | 0,86389 |
| Fig. 1d tracking | 1,093–1,548 | 1,314 | 0,09249 | 0,23405 | 0,88713 |
| Fig. 2 tracking | 0,961–1,473 | 1,320 | 0,13135 | 0,35155 | 1,30555 |

Ces résumés concernent le **même observable** et ne moyennent jamais des estimateurs hétérogènes. Pour les 32 intervalles descriptifs, le haut du bracket z est inférieur à 4. Idem pour les 18 avec enveloppes conditionnelles, dont 17 sous 2 et un ambigu vis-à-vis de 2. En revanche, pour la référence 1, 13 enveloppes sur 18 sont indéterminées (5 strictement au-dessus). Les références r=1,2,3,4,5,6 sont toutes conservées dans les CSV. La comparaison d'erreur sur tous les intervalles adjacents préfère r=1 aux autres valeurs pour chaque courbe, mais les petits k de la Fig. 1d DDM préfèrent r=2, sur deux intervalles seulement. Cela ne signifie pas qu'un nouveau seuil dimensionnel serait 1 : aucune dimension physique variable n'a été acquise ; ni les valeurs de k ni le nombre de positions ne représentent le D de votre formule originale.

Des ISF négatives sont observées pour 35/36 colonnes k ; les enveloppes autorisent des valeurs strictement négatives pour 18/20 colonnes avec erreur. Cette observation est compatible avec les oscillations des mesures publiées, mais ne prouve pas que chaque point négatif provient d'une oscillation physique plutôt que du bruit tardif. Le signe original est conservé ; le log(ISF) serait inadmissible.

### Deux voies d'observation, pas deux vérités indépendantes

Sur 8 k appariés Fig. 1d et 119 retards exactement communs, MAE directe d'ISF 0,00704–0,01966. Les représentants de temps de demi-décroissance coïncident pour 4/8 k (brackets identiques ne signifient pas courbes identiques), écart maximal en log de rapport absolu 0,09116. Il y a convergence partielle entre modalités, mais le même sous-film et les mêmes mécanismes d'acquisition excluent une validation indépendante.

### Une trajectoire et trois échelles temporelles

Le trajet Fig. 2 contient **27 156 positions, 543,10 s**, cadence régulière 0,02 s. Le retard demandé 0,05 s ne correspond pas à la grille et est explicitement refusé ; neuf retards sont calculables. L'MSD à chaque retard est la moyenne des carrés de déplacement de ce **même instrument** (définition de l'observable, et non moyennage d'ancres). Les déplacements se recouvrent, donc aucun intervalle de confiance iid.

| Bande de retards | Exposants locaux alpha de l'MSD |
|---|---|
| 0,05–0,4 s | 1,485 ; 1,576 (première paire refusée) |
| 0,8–3,2 s | 1,735 ; 1,741 |
| 6,4–25,6 s | 1,563 ; 1,384 |

L'exposant local monte puis redescend, non linéairement. Il décrit une réponse spatiotemporelle de la particule, pas une transition de criticité. L'ISF de la Fig. 2 est également calculée à partir de ce même trajet ; la confrontation des deux observables est descriptive, pas une réplication. Le temps, L, le k et la quantité de données n ne sont pas interchangeables.

## 3. Conclusion scientifique et conséquence pour C1–C8

La même préparation donne des observables complémentaires mais non indépendantes ; l'échelle de temps et la longueur sondée changent la réponse. Une carte avec métadonnées de mesure (C8) et comparateurs explicites (C7) est préférable à l'attribution d'une étiquette de régime à partir d'un seul signe. C1–C6 ne sont pas tous qualifiables par cette expérience, ni la référence 4 identifiable. Le résultat intéressant est de montrer la coexistence d'une variation non monotone de l'exposant de déplacement et d'une dépendance locale du temps caractéristique aux échelles spatiales ; il faut des réplications indépendantes de préparation, une calibration instrumentale et un plan avec géométrie variable pour éprouver la référence théorique.

**Décision : aucun changement du monolithe, aucun nouveau seuil adopté.** Notre formule originale reste distincte des tensions relatives appliquées ici aux observables physiques.

## 4. Reproduction

Récupérer auprès d'Edinburgh les cinq sources identifiées (pas les films) à l'aide des liens complets dans `results/summary.json` et contrôler SHA256. Depuis ce dossier, Python 3.12.16 et numpy 2.3.5 ont été utilisés (voir `REPLAY.json` pour les versions exactes).

```sh
python fetch_sources.py --out source
python analysis_s109_b.py --source source --out results_new
python audit_s109_b.py --source source --results results_new
diff -r results results_new
sha256sum -c SHA256SUMS.txt
```

Le contre-calcul indépendant en Decimal (sans numpy) vérifie les traversées, les possibilités conditionnelles, toutes références, les mailles temporelles et les MSD par boucles séparées : **28 979 assertions**. Les sept fichiers numériques ont été recalculés et comparés exactement à l'octet près. Les résultats agrégés sont des dérivés, les originaux sont intacts chez le fournisseur et sauvegardés séparément. 

Visualisation optionnelle : `diagnostic_echelles.png` (dérivée des CSV), reproduite par `python plot_s109_b.py --results results --out diagnostic_echelles.png` avec matplotlib. Les traits verticaux ne sont pas des IC statistiques : ce sont les enveloppes conditionnelles ci-dessus.
