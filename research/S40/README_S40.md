# TLog / UNIVERSAL_LOG — S40
## Voie 3 candidate : réparation logicielle et falsification du complément d'information
**Recherche exploratoire, 23 décembre 2026, TagPrint / Zackary Drasse-Ménard.**

### 1. Les trois fichiers logiciels restent séparés
- Monolithe universel V2.5.4 : inchangé, SHA-256 `631850f0cb1fb7dc9686b13415a3ae63ba1b11ae8d11d889e30fdf44dcb0ab67`, 29 champs, C1–C4, F1/F2, axes et outil universel. Vérification et tests rapides 11/11 rejoués.
- Blackbox fourni par l'auteur : inchangé, SHA-256 `3cca2d52173c244017ac0bb65870425620dcff3f282f838f641bd24d8e69ccb1`.
- Blackbox R2 3.1.1 : candidat de recherche séparé, SHA-256 `852b271394b57191249e70166bbdaed1e9ea328d55e16ab5b4d462a3bb6a9bb1`. La R1 défectueuse `16b9e11ebe13bae2b159c54b5c717908f255a16b2e62c882c1ac8f6bddcd626d` reste conservée. Ne pas la déployer. Aucun changement à la théorie ni à la formule T_log. Les résultats de R2 constituent un rejeu après correction logicielle déclarée pour les réserves déjà utilisées par R1, pas une validation confirmatoire aveugle.

### 2. Contrats logiciels
15/15 nouveaux tests intégrés réussis, 12/13 critères historiques (le treizième exigeait une cartographie avec empreinte incomplète ; R2 refuse désormais de remplir artificiellement les champs manquants). Contrôles CSV, JSON et HTML et exécution multivariée réussis. R1 échouait sur deux colonnes suite au placement erroné d'un masque de redondance ; R2 déplace le masque sans changement de seuil. La limite historique des estimands hétérogènes reste explicitement reconnue. L'alerte indique sa date de confirmation et la date du premier dépassement, sans promesse d'avance sur une vérité physique. Les preuves détaillées et les échecs sont dans la branche blackbox.

### 3. Audit indépendant causal et prédictif
24 trajectoires avec deux extensions : violations de préfixe de 16/24 et 18/24 (géométrie et surface, original) à 0/24 pour R2. Sur 12 témoins stationnaires ou périodiques sans événement, 8/12 → 6/12 quelconque alerte. Les premières prévisions réagissaient à une modification exclusive du futur (max 1,718 et 1,854 unités normalisées) ; R2 0 exactement. Contrôle sur 24 paires d'observations identiques avec vérités opposées : le moteur ne peut connaître l'origine physique vs instrumentale par cible seule ; une référence complémentaire correctement calibrée distingue 48/48 cas construits avec un score simple.

2 880 prévisions causales à un pas (24 trajectoires) : sur Hénon bruité, MAE linéaire 0,76001, géométrie R2 0,12495, quadratique 0,06460 ; sur logistique bruitée, 0,66569, 0,08091, 0,06173 respectivement. Sur AR1 et AR2, la géométrie est moins précise que le linéaire. Le géométrique peut mettre en évidence une non-linéarité, mais n'apporte pas de gain prédictif sur le meilleur comparateur simple et connu.

### 4. Qualification scientifique
Le scanner R2 accepte mieux les gardes numériques et nuls lisses. Sur huit sigmoïdes lisses : huit faux changements originaux, zéro R2 ; sur les huit vrais sauts R2 s'abstient (spectre nul au-delà de 10 % de tolérance). Une absence d'alerte non qualifiée n'est pas un vrai négatif. Les alertes stationnaires restent trop fréquentes. La correction temporelle ne prouve ni la causalité latente ni la fiabilité de la décision. Le mode rapide avec 60 substituts a une granularité insuffisante dans certaines familles multiplicité (deux statistiques × m cibles ; minimum ajusté 2m/61). Les tests et seuils n'ont pas été modifiés après réception des résultats réservés.

### 5. Données expérimentales indépendantes : MHEALTH
Source UCI 319, DOI [10.24432/C5TW22](https://doi.org/10.24432/C5TW22), 10 participants, 5 DEV et 5 réservés, marche/jogging, deux flux normés d'accélération cheville/bras, 128 points par flux, évaluation rétrospective autour du repère d'activité. 120 fenêtres, 240 batteries natives, 6 444/6 960 champs numériques, 720 axes orientés, 3 840 masques de classes. F2 sur 80 fenêtres univariées autour : 58 indéterminés, 19 sans plateau, 3 saturation ; gate C4 5 PASS, 8 DEGRADED, 67 NON_APPLICABLE. B=3 : simple faisabilité et non inférence calibrée. Aucun participant réservé n'est utilisé pour l'apprentissage.

| Modèle | Brier, plus faible = mieux | Erreurs /20 |
|---|---:|---:|
| Simple | 0,231195 | 5 |
| F1 | 0,260664 | 11 |
| F2 | 0,243590 | 10 |
| F3 original | 0,339781 | 11 |
| F3 R2 | 0,309143 | 11 |
| Simple + F1 + F2 | 0,231273 | 7 |
| Simple + F1 + F2 + F3 original | 0,304172 | 9 |
| Simple + F1 + F2 + F3 R2 | 0,269092 | 8 |

R2 est moins dégradante que F3 original, mais ne bat pas le comparateur simple ni simple + F1 + F2. Le test chronologique de préfixe est distinct du test de classification : sur 40 comparaisons flux/fenêtres, R2 conserve exactement les trajectoires évaluables sur leur support commun 192→256 ; ses trois dates déjà confirmées restent identiques, contre seulement cinq des 25 dates de début d'alerte de l'original. Aucun cas R2 et deux placebos ont une confirmation avant l'étiquette ; cela ne démontre pas d'avance physique (19/20 débuts annotés alignés sur multiples de 512, pas de certification du décalage vidéo). En multivarié à 128 points, R2 signale explicitement insuffisance temporelle et projection SVD rétrospective non qualifiée ; pas d'imputation de ces fonctions comme succès. Les mesures brutes et fenêtres dérivées ne sont pas redistribuées sur le dépôt public. Les résultats agrégés et scripts gelés sont distingués du dossier privé.

### 6. Banc synthétique intégré : toutes les voies, flux et contradictions
12 groupes indépendants (6 DEV et 6 réservés, familles disjointes), six mondes par groupe, douze graines, deux capteurs appariés. 432 références univariées avant/autour/après, 264 batteries natives uniques ; 6 961/7 656 champs numériques. 336 orientations uniques entre capteurs, 432 références ; F3 original et R2 exécutés sur les mêmes fenêtres, et 72 paires conjointes autour. F2 native : 108 profils autour (85 sans plateau, 17 indéterminés, 1 indéterminé gate C4, 5 saturation ; 22 plateaux), plus 52 profils uniques du panneau avant/après (35 sans plateau, 12 indéterminés, 5 saturation ; 17 plateaux), B=3 et stress désactivé. Les nuls ne permettent pas une inférence au seuil 5 %. 456 192 emplacements de contradictions orientées entre 29 champs et quatre ancres, 30/33 nœuds qualifiés sur DEV-pre, oppositions ancre–estimateur réservées : nominal 74/1872, physique affine 98/1872, instrument affine 102/1872, physique forme 180/1878, bruit 138/1878, chaos stationnaire 0/1932. Aucune classe physique nouvelle. Les contrastes ne distinguent pas l'origine affine avec certitude ; une tension peut être due au bruit et son absence n'exclut pas le chaos. Le treillis de 4 classes : 8 448 ajouts et 8 448 retraits ; 7 656 ajouts individuels depuis le vide, 7 656 retraits et 7 656 réintroductions. L'ajout direct de C4 ne modifie pas les autres ancres sur 3 168 comparaisons numériques puisqu'elles sont séparées par définition. Les contrastes C4 restent suivis séparément.

| Classification rétrospective HELD, 36 cas | Erreurs | Perte logarithmique | Fausses alertes sur témoins |
|---|---:|---:|---:|
| Simple + F1 + F2 | 7 | 2,03510 | 6 |
| + F3 original | 13 | 1,68823 | 8 |
| + F3 R2 | 13 | 1,76185 | 8 |

R2 apporte une diminution de perte log de −0,27324 par rapport à simple+F1+F2, mais IC groupé [−0,539 ; +0,117], six erreurs et deux fausses alertes supplémentaires : échec des critères préétablis. Pour les 24 seuls cas de changement physique ou instrumental, simple 0 erreur (perte .03278), simple+F1+F2 0 (.07183), +R2 4 (.25873) ; écart perte +.1869, IC [.0302 ; .3769]. Aucun gain propre à F3. Les 12 cas de distinction du chaos stationnaire et du nominal sont tous classés correctement par les comparateurs, donc pas d'avantage établi. Même budget : F3 R2 joint perd trois décisions par rapport aux flux séparés (15/36 contre 12/36 erreurs) malgré une meilleure perte log ; incertitude groupée et fausses alertes ne permettent pas de décider.

Sur 144 couples canal-côté d'alerte réservés (six groupes indépendants), w48 pas8 seuil3 fixé : dates anciennes rétractées/modifiées original 123/144 contre R2 0/144. Témoins stationnaires alertés 44/48→21/48, cibles changées confirmées après seuil sans préconfirmation 0/48→12/48. Les 336 axes entre flux R2 sont explicitement INCONCLUSIVE, contrôle trié à pas non uniforme, sans prétendre à absence de relation. Sur axe temporel monotone, original 9/36 événements alertés et 3/36 faux, R2 0/36 et 0/36 : perte de puissance. Aucun résultat ne valide la Voie 3 opérationnelle.

### 7. Verdict et prochaine recherche proposée
R2 constitue une amélioration de sécurité, de support et de traçabilité sur les bancs exécutés. Il ne démontre pas un gain scientifique universel. Conserver V2.5.4, l'original et R2 en fichiers indépendants, les données et tests dans le dossier de recherche. Ne pas fusionner ni adopter une nouvelle classe.

Priorité S41 : traiter la qualification et la puissance des nuls sans déplacer les seuils sur S40. Dispositif préquentiel de risque/abstention calibré sur des trajectoires indépendantes, contrôle de multiplicité joint, nombres de substituts suffisants par famille, réévaluation des nuls lisses et irréguliers, limites des supports et retards physiques. Définir une information conditionnelle supplémentaire à partir du résidu géométrique par rapport à des comparateurs quadratiques, non linéaires et physiques crédibles, plutôt qu'une simple amélioration contre un AR. Tester l'utilité de la contradiction avec mesures réellement indépendantes et labels externes, et comparer à des baselines parcimonieuses. Toute correction future dans une nouvelle révision, jamais sur les originaux ou réserves déjà consultées.
