# S40 — Comparaison native F1/F2/Blackbox sur observations synthétiques appariées

## Périmètre et protocole gelé

Le monolithe V2.5.4, SHA-256 `631850f0cb1fb7dc9686b13415a3ae63ba1b11ae8d11d889e30fdf44dcb0ab67`, est exécuté sans modification. Blackbox original SHA-256 `3cca2d52173c244017ac0bb65870425620dcff3f282f838f641bd24d8e69ccb1`. Blackbox S40 R1 SHA-256 `16b9e11ebe13bae2b159c54b5c717908f255a16b2e62c882c1ac8f6bddcd626d` a été évalué puis invalidé par un défaut logiciel détecté sur le banc DEV multivarié (masque de redondance appliqué incorrectement aux dimensions du nuage, pouvant fausser aussi les résultats univariés). Ses quatre fichiers bruts sont conservés dans `results_R1_compromised/`. R2 SHA-256 `852b271394b57191249e70166bbdaed1e9ea328d55e16ab5b4d462a3bb6a9bb1` corrige cet emplacement et est rejoué sur **exactement les mêmes trajectoires, seuils, budget et cartes de caractéristiques**. Le rejeu R2 est post-hoc pour une correction logicielle ; il n'est pas une validation aveugle indépendante d'une nouvelle théorie.

Les 12 graines ont été séparées par famille : DEV 6 groupes (AR2 et rétroaction non linéaire bruitée), HELD 6 groupes (oscillateur bruité et autorégression forcée). Six mondes appariés par groupe :
- nominal stochastique sans transition programmée ;
- dynamique chaotique déterministe stationnaire (logistique en DEV, Hénon en HELD), sans transition programmée ;
- changement physique affine, transmis aux deux mesures ;
- perturbation instrumentale affine, **cible exactement identique au changement physique affine**, référence inchangée ;
- changement physique de la dynamique de récurrence ;
- bruit instrumental après seuil.

Deux mesures, durée 384, seuil 192. Fenêtres de 96 points : avant [96,192[, autour [144,240[, après [192,288[. Le modèle de décision utilise exactement la fenêtre autour de 96×2 observations. Il connaît son milieu, mais ni le monde ni ses paramètres. C'est une **classification rétrospective à seuil connu**, pas une prédiction prospective ni une preuve de causalité. La perturbation affine appariée fait apparaître une impossibilité exacte de discrimination avec la cible seule ; la référence est informative par construction, sous l'hypothèse d'indépendance instrumentale. Douze familles/graines ne constituent pas un grand échantillon indépendant ; ici exactement six groupes indépendants sont réservés, et toutes les fenêtres corrélées d'un groupe restent ensemble.

Le protocole décrit les comparaisons et critères d'adoption avant exécution (GEL.sha256) ; les caractéristiques et le code exact de régression sont scellés séparément (GEL_ANALYSE.sha256). Les ajouts de contrôles temporels et flux sont identifiés par des gels séparés avant leur calcul, sans modification des comparaisons principales. Les classes C1–C4 sont **classes d'estimateurs**, ni étiquettes physiques ni classes nouvelles.

## Cartographie F1 et F3

432 références univariées (12×6×3×2) ; 264 fenêtres distinctes par empreinte. Les 12×6 trajectoires à deux flux sont conservées dans data.npz. Toutes les batteries V2.5.4 passent par son API publique, avec diagnostics de bruit et 16 masques des familles de champs (regroupement numérique C1 7, C2 5, C3 6, C4 11, conformément au registre historique utilisé par les bancs natifs S38/S39, **distinct du regroupement théorique 7+7+7+8 et des sous-ancres exactes**). La recomposition utilise `_anchor_from_battery`, avec 29 retraits et 29 ajouts individuels. Ne pas inférer un changement physique d'une simple corrélation ou d'une ancre dimensionnelle hétérogène. F1 produit saturation sur 264/264 fenêtres y compris les dynamiques chaotiques stationnaires. C4 donne une ancre numérique sur 24/264 ; l'existence d'un nombre n'implique pas une qualification statistique.

F3 original et R2 : 264/264 fenêtres univariées et 72 matrices autour 96×2. Le verdict holographique descriptif des fenêtres univariées est identique en effectifs original et R2 : 183 CONTRADICTORY_TENSION, 74 SATURATION, 7 CRITICALITY. La vue jointe à deux flux affiche SATURATION sur 72/72 dans les deux moteurs. C'est un effet de représentation et d'échelle, non une nouvelle phase. Les 336 axes orientés distincts V2.5.4 et Blackbox, 432 références orientées, exploitent chaque paire de capteurs dans les deux directions ; le tri de contrôle n'est pas le temps physique. Blackbox original : 77 REGIME_CHANGE, 259 NO_EVIDENCE ; R2 : 336 INCONCLUSIVE (axe trié non monotone et nul non qualifié). Cela n'est ni une preuve de l'absence de relation ni une amélioration de puissance ; c'est une meilleure qualification explicite des limites.

## Audit de causalité prospective, séparé

Chaque moteur observait trois préfixes finissant à 192,240,288. Paramètres par défaut (conservés) et contrôles à paramètres identiques w48, st8, z=3. L'original étiquetait la première des deux fenêtres significatives consécutives ; la confirmation réelle intervient une fenêtre plus tard. R2 rapporte le temps de confirmation et l'onset séparément. Un test de persistance d'une date ancienne après ajout exclusif du futur ne doit jamais lire les données futures. Résultats réservés, **144 couples trajectoire-canal-côté d'alerte**, non indépendants, six groupes indépendants.
| Mesure, paramètres identiques | Blackbox original | R2 |
|---|---:|---:|
| Anciennes confirmations rétractées ou datées différemment | 123/144 | 0/144 |
| Au moins une confirmation sur témoins stationnaires (nominal/chaos) | 44/48 | 21/48 |
| Cible réellement modifiée, aucune confirmation pré-seuil puis confirmation post-seuil d'ici 288 | 0/48 | 12/48 |

Avec paramètres par défaut, les anciennes confirmations mutent 138/144 en original contre 0/144 en R2 ; sur 48 témoins canal-côté, 44/48 contre 31/48 ont au moins une confirmation. Le progrès logiciel est clair, mais **les fausses alertes demeurent trop nombreuses** pour une adoption opérationnelle. Les dénominateurs de 48 sont des canaux-côtés au sein de groupes, pas 48 systèmes indépendants. Le rôle de la confirmation sémantique a changé ; la comparaison de dates de l'original a été corrigée de +step.

## Modèles prédictifs : lectures provisoires F1/F3 hors F2

Aucun réajustement des seuils sur HELD. Régression logistique multinomiale pénalisée L2 C=1, médiane et écarts-types appris sur DEV uniquement, champs non disponibles conservés par indicateur. F1 assemble 29 champs numériques et quatre ancres ; F3 utilise une carte de clés commune aux moteurs (34 champs potentiels). Le simple compare moyenne/écart-type, delta des deux moitiés, lag1, amplitude, énergie etc. Les deux canaux sont observés à budget identique de 192 mesures. Performances sur 36 cas HELD pour les trois classes d'origine :
| Modèle | Erreurs | Perte log (nats) | Alertes à tort sur absence de rupture |
|---|---:|---:|---:|
| simple | 9 | 3,6158 | 8 |
| F1 | 20 | 2,3373 | 8 |
| F3 original | 14 | 1,2997 | 5 |
| F3 R2 | 12 | 1,6005 | 4 |
| simple + F1 | 11 | 2,7174 | 8 |
| simple + F1 + F3 R2 | 15 | 2,1570 | 8 |

Le dernier gagne en perte log contre simple+F1 (diff −0,5604, IC bootstrap par groupe [−0,9578 ; −0,0856]), mais commet **quatre erreurs supplémentaires**. Le critère d'adoption préétabli échoue. Le résultat ne saurait être redéfini sur la seule métrique favorable. Origine physique vs instrumentale seulement (24 cas HELD) : simple 0 erreur, perte 0,0328 ; simple+F1 0, 0,0956 ; simple+F1+F3 R2 5 erreurs, perte 0,3165 (delta vs simple+F1 +0,2209, IC [0,0214 ; 0,4737]). Le comparateur élémentaire exploite efficacement l'appariement sur ce banc, et l'enrichissement le pénalise. Chaos déterministe stationnaire vs nominal (12 cas HELD) : tous ces modèles ont zéro erreur ; distinction facile dans ce banc, aucun avantage démontré.

Les tableaux complets et prédictions par groupe sont dans interim_F1_F3.json. Les modèles F2 et toutes les combinaisons pré-établies suivent dans la synthèse finale.

## Atlas direct des contradictions entre 29 champs et quatre ancres

Complément exploratoire pré-spécifié avant calcul de ses propres statistiques : matrice des 33 nœuds, 1 056 paires ordonnées par fenêtre, 456 192 emplacements (432 références). À chaque nœud son propre support DEV avant seuil, médiane et MAD ; au moins 8 fenêtres distinctes sur au moins 4 graines DEV, dispersion positive. Trente nœuds sur 33 satisfont ce contrat ; les autres restent indisponibles. Zéros de MAD ne reçoivent pas de plancher qui inventerait une immense tension. Les valeurs hors intervalle DEV sont signalées. L'opposition descriptive exige deux déviations de signes contraires, toutes deux d'amplitude ≥1 unité robuste ; ce ne sont pas des différences physiques entre estimands hétérogènes.

| Monde HELD autour | Paires ancre-estimateur opposées / comparables | Champs hors support |
|---|---:|---:|
| nominal | 74 / 1872 | 52 |
| physique affine | 98 / 1872 | 55 |
| instrumental affine | 102 / 1872 | 53 |
| changement physique de forme | 180 / 1878 | 94 |
| bruit instrumental | 138 / 1878 | 47 |
| chaos stationnaire déterministe | 0 / 1932 | 39 |

Les déviations signées apportent un **profil** sur les conditions d'observation. Les deux origines du changement affine restent très proches, le bruit seul peut accroître les oppositions, et le chaos stationnaire sans opposition sur ce contrat confirme que ce score n'est pas un détecteur général. Les effectifs sont des emplacements descriptifs dépendants, pas des observations indépendantes. Les résultats ne sont pas utilisés pour régler les modèles.

## Scan temporel monotone rétrospectif

Le contrôle temporel monotone est un cas distinct du contrôle-trié entre flux, sur les mêmes fenêtres autour et 60 substituts. Événement vrai pour les 36 références HELD dont le capteur voit effectivement le changement programmé, référence stable pour les 36 autres (y compris chaos stationnaire). Localisation à ±12 points du milieu à 48, fixé avant calcul. Original : 9/36 alertes événement, 4/36 localisées, 3/36 fausses alertes. R2 : **0/36 alertes événement, 0/36 fausses alertes**. La correction est plus conservatrice mais perd aussi toute puissance de détection sur cette réserve. Aucune adoption. Ce sont des détections rétrospectives, pas des prévisions sur des futurs inconnus.

## Rejeu logiciel

Sur le même témoin DEV, CLI native V2.5.4 (d_rapide, T_log_ref4, régime et estimateurs) et CLI Blackbox original et R2 (verdict et six composantes majeures) reproduisent les sorties API. Quatre témoins indépendamment recalculés par moteur donnent les mêmes résultats numériques JSON hors chronométrage, quatre axes natifs identiques. Les 72 matrices synthétiques sont régénérées exactement. L'audit est distinct de la validation d'efficacité.

## Ablation additive et soustractive explicite

La projection native des quatre ancres est recalculée sur les 16 sous-ensembles de classes pour chaque fenêtre unique. Les 32 arêtes non orientées du treillis des 4 classes, chacune dans ses deux sens, couvrent les 24 ordres d'ajout possibles : 8 448 arêtes d'ajout et autant de retrait (16 896 directions). Pour chacun des 29 champs : 7 656 ajouts depuis le vide, 7 656 retraits depuis le modèle complet et 7 656 réintroductions depuis le modèle sans ce champ ; différences numériques et non-qualifications conservées. Ajouter C4 ne modifie directement aucune autre ancre sur 3 168 comparaisons disponibles (6 336 emplacements) : le code définit des ancres séparées. C4 est néanmoins comparé aux autres ancres en 288 contrastes disponibles dans le treillis, sans prétendre qu'une différence d'estimand est une preuve de causalité. Toutes les projections et le graphe sont fournis, en plus des ablations prédictives de la section finale.

## F2 séparé avant/après, panneau fixé

Sur la première graine de chacune des quatre familles, six mondes, deux flux et deux fenêtres pre/post, 96 références /52 fenêtres uniques. Voie2 native directe, bootstrap/IAAFT/permutation B=3, stress désactivé : 35 « pas de plateau », 12 « indéterminé », 5 « saturation » (17 plateaux numériques). C4 : 50 NON_APPLICABLE_NON_POWERLAW, 1 PASS, 1 DEGRADED. Les valeurs numériques et tous les cas non qualifiés sont conservés. Avec B=3, la résolution des p-valeurs empiriques est insuffisante au niveau 5 %, donc ces tests sont exploratoires, et ne prétendent pas constituer l'intégralité d'une validation par Monte-Carlo à haute puissance.

## Résultats complets F1, F2 et F3 (réserve intacte)

Les 108 fenêtres autour distinctes sont exécutées avec l'API F2 native ; 85 « pas de plateau », 17 indéterminés, 1 indéterminé par porte C4, 5 saturation et 22 plateaux numériques. La porte C4 renvoie 94 NON_APPLICABLE_NON_POWERLAW, 9 PASS, 4 DEGRADED, 1 FAIL. B=3 entraîne une granularité incompatible avec une conclusion inférentielle de niveau 5 %. Tous les chiffres doivent rester des caractéristiques descriptives exploratoires. F2 n'est donc pas déclaré « totalement validé » par ce faible budget et l'option stress est désactivée. Pour les 264 batteries F1, 6 961 champs numériques sur 7 656 emplacements ; C1/C2/C3 numériques 264/264 chacun, C4 24/264. Sur les 816 ancres numériques, à n=96 fixé, le signe de `(d-4)ln(n)` est identique au signe de d−4 sur 816/816 : le logarithme ne fournit pas d'information de classement indépendante à cette longueur.

### Origine du changement à trois catégories

36 cas réservés, six groupes indépendants ; perte log nats par cas, fausses alertes parmi 12 cas sans changement programmé. Les comparateurs, les masques des voies et les ablations sont calculés sur les mêmes cas et séparés des préfixes prospectifs.

| Modèle | Erreurs/36 | Perte log | Faux positifs « none »/12 |
|---|---:|---:|---:|
| simple | 9 | 3,61576 | 8 |
| F1 | 20 | 2,33733 | 8 |
| F2 | 17 | 1,72356 | 5 |
| F3 original | 14 | 1,29967 | 5 |
| F3 R2 | 12 | 1,60054 | 4 |
| simple+F1 | 11 | 2,71739 | 8 |
| simple+F2 | 9 | 2,33487 | 8 |
| **simple+F1+F2** | **7** | **2,03510** | **6** |
| F1+F2+F3 original | 13 | 1,68089 | 2 |
| F1+F2+F3 R2 | 13 | 1,94490 | 3 |
| simple+F1+F2+F3 original | 13 | 1,68823 | 8 |
| simple+F1+F2+F3 R2 | 13 | 1,76185 | 8 |

Le meilleur classement en erreurs parmi les comparateurs principaux est simple+F1+F2 (7 erreurs) ; le meilleur score log dans le tableau est F3 original seul, mais avec 14 erreurs. **F3 R2 ajouté à simple+F1+F2 échoue au critère d'adoption** : Δ perte −0,27324 nats, IC bootstrap groupé 95 % [−0,53911 ; +0,11722], six erreurs supplémentaires, deux fausses alertes de plus. F3 original ajouté échoue aussi, malgré −0,34687 [−0,53085 ; −0,11343] sur la perte log. Une métrique favorable ne compense pas la dégradation des autres métriques. R2 vs original, même configuration enrichie : Δ +0,07363 [−0,05495 ; +0,23672], erreurs identiques. Pas de supériorité généralisée de R2 ; l'amélioration prouvée concerne surtout ses contrats logiciels.

### Origine physique versus instrumentale à rupture connue

| Modèle | Erreurs/24 | Perte log |
|---|---:|---:|
| simple | 0 | 0,03278 |
| F1 | 7 | 1,50815 |
| F2 | 11 | 1,26236 |
| F3 original | 7 | 0,76544 |
| F3 R2 | 8 | 1,05888 |
| simple+F1+F2 | 0 | 0,07183 |
| simple+F1+F2+F3 original | 2 | 0,18382 |
| simple+F1+F2+F3 R2 | 4 | 0,25873 |

Le comparateur des effets bruts sur les deux capteurs est efficace par construction. Ajouter F3 R2 dégrade de +0,18689 nats [0,03019 ; 0,37694] et 4 erreurs face au comparateur enrichi F1+F2 ; même à origine connue cette approche échoue. L'appariement de la cible seule est une preuve d'ambiguïté mathématique, pas une preuve qu'un capteur complémentaire quelconque la lève en pratique.

### Chaos stationnaire vs nominal stationnaire

12 réserves (6 par groupe de classe), tous les principaux modèles du tableau précédent font zéro erreur. Perte log simple 0,00947 ; simple+F1+F2 0,01060 ; +F3 R2 0,00770. Δ vs simple+F1+F2 −0,00290 [−0,00642 ; +0,00033], bien moins du gain préétabli 0,02, aucune réduction d'erreur. Ce banc facile ne valide ni une décision de chaos universelle, ni l'avantage d'une voie.

### Ablations prédictives, budget et jointure

97 configurations par tâche ×3 =291 modèles : 23 configurations voie(s) ± simple (deux versions F3, combinaisons communes dédupliquées), 16 sous-ensembles de classes et 29 ajouts isolés +29 retraits individuels. Par exemple, F1 complet à trois classes : 20 erreurs, perte 2,33733 ; C1 seul (masque 1) : 13 erreurs, 0,9280. Dans la collection de retraits, retirer CorrelationD2 atteint 17 erreurs/1,9955 ; retirer SpectralDimension conserve 20 erreurs mais donne 1,9710 ; LevinaBickel seul donne 13 erreurs, 0,8663. Ces écarts démontrent la non-monotonie de l'apport des champs et l'importance du recouvrement ; ils sont constatés **après** consultation de la réserve parmi de multiples ablations, donc aucun sous-ensemble nouveau n'est adopté ni testé comme nouvelle règle confirmatoire dans ce banc.

La jointure F3 sur 96×2 (192 observations au total) est également comparée à la concaténation des signatures F3 sur les deux séries séparées, à budget identique. R2 : joint 15/36 erreurs, perte 0,9639, 5 faux positifs ; séparé 12/36, 1,6005, 4 faux positifs. Différence −0,63668 [−1,51914 ; +0,19828], +3 erreurs et +1 fausse alerte : aucun gain adopté. Pour l'original joint vs séparé : 16 vs 14 erreurs, NLL 1,1790 vs 1,2997. Les modèles avec retrait d'un capteur utilisent 96 observations, pas 192 ; déclarer ce changement de budget (tableau complet `flux_joint_model.json`) empêche de confondre une ablation et un avantage intrinsèque. La concaténation et le modèle joint ont la même observation brute mais des nombres de caractéristiques différents, donc les différences ne sont pas des mesures d'information conditionnelle au sens mathématique.

## Verdict final

L'information propre au Blackbox reste une hypothèse à falsifier. S40 apporte une vraie correction de la cohérence causale logicielle (0 rétraction contre 123) ; il ne fournit aucun critère scientifique d'adoption de F3. Les faux positifs prospectifs sont encore élevés et le scan temporel R2 devient insensible sur cette réserve. Les désaccords qualifiés entre ancres et estimateurs et les ablations restent descriptivement utiles pour examiner la dépendance à la mesure, mais ne sont ni des preuves de causalité ni des classes physiques. Les deux moteurs doivent rester distincts, V2.5.4 et Blackbox original intacts, R2 candidat expérimental. La version R1 compromise est conservée comme preuve historique. Pour la suite, qualification du risque de fausse alerte par trajectoire entière, budgets Monte-Carlo suffisants et profils causaux sans anticipation, comparaison aux modèles physiques simples sur de nouvelles familles et groupes, et réplication indépendante avant adoption.

Les sorties des 33 modèles communs à l'analyse F1/F3 préliminaire et à l'analyse complète sont exactement identiques. Les deux témoins F2 recalculés sont numériquement identiques. Les manifests et scripts de rejeu rendent les expériences auditables ; **aucun rejeu intégral des 160 évaluations F2 coûteuses n'a été effectué**, seulement ces deux témoins prédéfinis. Les résultats bruts et les échecs sont conservés.

Rejeu de la synthèse complète des 291 modèles, de la comparaison jointure/flux et de la qualification descriptive : cinq fichiers résultats correspondent à l'octet près après nouvelle exécution (voir `replay_models_verification.txt`).
