# S78-B — Politique d'acquisition active, perturbation et lecture conjointes

Statut : **simulation contrôlée indépendante**, et non mesure de laboratoire. L'outil universel V3.2.5 et le texte H8 sont inchangés. La seule vérité binaire de ce banc est le rayon spectral de la matrice discrète 2×2 : stable si ρ(A)<1, instable si ρ(A)>1. Une expansion transitoire, un rejet du nul ou un score de dimension ne sont pas utilisés comme preuve de cette vérité. Il n'existe aucune prétention de chaos, ni de validation physique de la référence 4 sur ce banc.

## Protocole

Chaque système est réinitialisé avant chaque expérience. Une impulsion unitaire e_u est produite, et une seule réponse scalaire e_s^T A^t e_u est enregistrée pour t=0..95. Les quatre choix 00,01,10,11 sont les quatre couples entrée-sortie. Bruit iid gaussien σ=.12, connu pour le contrôle spécifique C7; pour l'apprentissage on utilise une largeur empirique fixe .18. Tous les épisodes dépensent exactement 4 impulsions, 384 mesures scalaires, même durée, même premier couple 00. Le bruit potentiel est commun par groupe, position d'expérience et action; choisir une action à une autre position change donc le bruit réalisé. Ce n'est pas une comparaison avec une mesure future cachée.

96 systèmes REF (trois mesures bruitées par action pour les prototypes), 96 DEV, 72 CAL, 144 HELD indépendants. Dans HELD, trois familles déjà connues (diagonale, symétrique, triangulaire supérieure) changent de plage de rayon spectral; trois familles non utilisées auparavant (triangulaire inférieure, spirale, base propre oblique) testent le transfert. Les réalisations propres et avec alias de capteur sont appariées au même système, non 288 systèmes indépendants. Dans l'alias, le canal déclaré y lit x sans déclaration; le premier couple 00 reste identique. C'est un contre-exemple instrumenté de calibration, non un nouveau régime.

Sept plans : répétition fixe, factoriel fixe complet, factoriel d'ordre aléatoire, adaptation capteur seul, excitation seule, adaptation conjointe empirique, et adaptation classique avec banque nominale analytique. Les méthodes adaptatives choisissent parmi les actions autorisées avec une séparation de prédictions pondérée par la probabilité courante, utilisant uniquement l'historique acquis. Le plan classique ne connaît pas la vraie matrice réservée; ses modèles analytiques nominaux sont figés. Les modèles prédictifs sont des logistiques régularisées sur DEV, avec chaque action, huit moyennes de 12 valeurs (même grandeur mesurée; jamais une moyenne entre ancres), et log-cote empirique; pour CLASSICAL, également la log-cote des modèles nominaux. Les sorties à 1, 2 et 4 acquisitions sont archivées. Il ne s'agit pas d'une méthode d'optimisation exhaustive de l'expérience.

JOINT+29 utilise exactement les mêmes observations que JOINT; aucun canal supplémentaire. Les sorties de `f3_compute_29_estimators` brutes sont conservées séparément, y compris catégorie spectrale, non-estimabilité et masques. Ces valeurs ne constituent pas des dimensions physiques certifiées ni un registre métrologique qualifié H8. Les préfixes de 48,64,96 points sont audités descriptivement sur les mêmes historiques de HELD; le modèle primaire utilise les estimations de 96 points exclusivement. Les décisions d'acquisition voient les 96 points acquis avant de choisir le prochain couple, et ne sont pas censées être des décisions à 48 points.

C7 : hypothèse nulle statistique nommée « transfert croisé nul » (hors diagonale) sous calibration et bruit iid connu. Contrôle Bonferroni sur 4 expériences × 8 blocs, p-valeur conservée non disponible si aucun crochet croisé observé. Les systèmes diagonaux sont témoins du nul, stables ou instables; l'alias contredit la calibration nécessaire. C8 : rang du dessin des entrées de transfert en R⁴, nombre de couples distincts; rang 4 nécessaire pour reconstruire sans restriction les entrées de transfert, ni suffisant pour une mesure calibrée ni nécessaire pour distinguer le rayon spectral. Le rang déclaré peut dépasser le rang réel lors d'un mauvais étiquetage. Des règles de confiance fixées sur CAL et un tri des réserves à couverture commune 50% (sans consulter les étiquettes pour sélectionner) sont rapportés séparément.

Le protocole principal, les valeurs effectives des prototypes REF, coefficients, normalisateurs, seuils de confiance CAL et empreintes des données DEV/CAL ont été gelés avant toute ouverture HELD et sauvegardés à distance, relecture exacte effectuée par le responsable de campagne. Aucun réajustement sur HELD. Les gains primaires exigent Brier apparié ≥0,01, IC bootstrap de groupe inférieur >0, test randomisé unilatéral (symétrie de signes, hypothèse explicitée) et Holm ≤0,05 sur cinq critères. Les IC sont des intervalles empiriques de bootstrap, non des bornes exactes universelles. Toutes les décisions sont vérifiées à budget égal. Les familles non vues sont distinguées du transfert de plage de paramètres.

## Sensibilité de représentation pré-HELD, séparée du primaire

La lecture DEV/CAL a montré que les stratégies JOINT et CLASSICAL prennent souvent les quatre couples; les différences sont donc principalement d'ordre, et l'architecture principale est sensible à la position de l'action (le factoriel aléatoire peut être pénalisé). Avant HELD, le protocole supplémentaire et ses coefficients ont été gelés et sauvegardés séparément, sans modifier les critères primaires. Il utilise une logistique commune entraînée sur les sept historiques DEV, poids total 1 par groupe, caractéristiques rangées par action (comptes, huit moyennes par action et log-cote commutative). La moyenne des répétitions identiques concerne la mesure scalaire, jamais une dimension moyenne des classes. Le renversement de la liste des mesures ne change pas cette représentation à l'arrondi près. Les résultats sur 2 et 4 acquisitions sont **descriptifs**, et n'ajoutent pas de porte d'adoption.

## Rejeu

Les données de ce banc sont synthétiques, générées par le code archivé, sans données individuelles ni tiers. Python, NumPy, SciPy, scikit-learn et le monolithe V3.2.5 exact sont requis pour le recalcul des batteries. Obtenir le monolithe gelé : https://github.com/FindPrint/TLog-Research-Archive/releases/download/v3.2.5-candidate/TLog_V3_2_5_Universel_Candidate.py et le copier sous le nom `monolith.py` dans une copie de travail du banc. Son SHA-256 est enregistré dans `protocol.json` (e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc). Ne pas écraser les originaux pour rejouer.

* `python audit_dev.py` : vérification des coefficients DEV (stationnarité de la logistique régularisée) et CAL sans réentraînement.
* `python audit.py` : audit indépendant de l'équation d'impulsion, des historiques, des sélections, des rangs, p-valeurs, probabilités et cinq portes primaires, sans exécution du monolithe.
* `python s78b.py replay` : recalcul complet des douze lignes témoins, batteries comprises, à partir du fit intact.
* Pour recalcul intégral, dans une nouvelle copie ne contenant pas les résultats DEV/CAL/HELD existants : `python s78b.py dev`, puis `python order_sensitivity.py fit`, puis `python s78b.py held`, `python order_sensitivity.py held`. Les empreintes du fit et des données sont validées avant l'exécution réservée. Comparer les sorties après nouveau calcul, ne pas substituer un nouvel artefact à l'original; la portabilité flottante n'est pas présumée.

## Résultats HELD

Sur les 144 systèmes réservés propres, avec 4 acquisitions :

| Politique | Brier ↓ | Erreurs /144 | Rang déclaré 4 |
|---|---:|---:|---:|
| Répétition | 0,15738 | 35 | 0 |
| Factoriel fixe | 0,09186 | 14 | 144 |
| Factoriel ordre aléatoire | 0,11900 | 20 | 144 |
| Capteur seul | 0,11687 | 23 | 0 |
| Excitation seule | 0,11496 | 23 | 0 |
| JOINT | 0,08254 | 12 | 143 |
| CLASSICAL | 0,08329 | 12 | 139 |
| JOINT + 29 champs | 0,02116 | 4 | 143 |

Deux des cinq portes principales réussissent :

| Comparateur → candidat | Gain Brier | IC apparié 95 % | p Holm | Verdict |
|---|---:|---:|---:|---|
| Répétition → JOINT | 0,07484 | [0,03819 ; 0,10892] | 0,0005 | PASS |
| Factoriel fixe → JOINT | 0,00932 | [−0,00951 ; 0,02849] | 0,3529 | FAIL |
| CLASSICAL → JOINT | 0,00076 | [−0,01713 ; 0,01998] | 0,4733 | FAIL |
| Factoriel fixe → JOINT, 72 familles non vues | 0,02499 | [−0,00391 ; 0,05981] | 0,2478 | FAIL |
| JOINT → JOINT + 29 champs | 0,06137 | [0,02217 ; 0,10401] | 0,0060 | PASS |

Le dernier gain est **local, mais substantiel** dans ce banc : sur les 72 réalisations propres des trois familles non vues, le Brier de JOINT passe de 0,14277 à 0,01842 (10 à 2 erreurs, comparaison secondaire descriptive). La règle de confiance fixée sur CAL retient 89/144 sans erreur de JOINT+29 (couverture 61,8 %); la couverture et le risque ne sont pas universels, et ils se détériorent avec alias. Ce gain concerne la **représentation de la réponse acquise** et non la politique de choix elle-même : les 29 champs n'ont pas choisi les excitations. Aucune comparaison primaire n'a enrichi de manière identique les plans CLASSICAL et FACTORIAL avec les mêmes 29 champs, ni comparé les 29 à un modèle temporel plus riche. Il ne permet donc pas d'attribuer une supériorité générale à TLog ou aux quatre/huit classes. La répétition est l'unique politique d'acquisition que JOINT dépasse avec une porte confirmée. Les cinq conditions cumulatives d'adoption ne passent pas.

Le complément R1 utilise une représentation commune, invariante à l'ordre de stockage. Sur les 138 groupes propres où JOINT, CLASSICAL, RANDOM_BALANCED et FIXED_FACTORIAL ont tous choisi le factoriel complet, les Brier après 4 acquisitions sont respectivement 0,07398, 0,07413, 0,07416, 0,07417 (10 erreurs chacun). Après 2 acquisitions, sur ces mêmes groupes, 0,06467, 0,07332, 0,10332 et 0,12992 (10, 10, 18, 24 erreurs). Ce résultat **descriptif** distingue l'ordre précoce des lectures de la collecte totale d'information. À quatre acquisitions, JOINT complète le factoriel dans 287/288 épisodes propres/alias (dont 143/144 propres). Les variations résiduelles viennent notamment du bruit réalisé propre à la position de l'expérience et de la sélection. Sur les groupes non vus, le modèle commun R1 JOINT à deux acquisitions a un Brier 0,14479, contre 0,13682 pour le factoriel fixe; aucun avantage de l'ordre adaptatif général au transfert n'est établi.

Le R0 du complément a échoué à une assertion de renversement avant de produire ses sorties complètes. Trois log-cotes ont un écart numérique de 1,75 à 3,73×10⁻⁹. R1 est **post-HELD**, correction arithmétique séparée, sans modifier le fit : tri canonique des mesures déjà existantes. 6 384 vérifications de renversement exactement égales sur DEV/CAL/HELD, modification maximale d'une caractéristique 3,73×10⁻⁹ et d'une probabilité 6,75×10⁻¹¹ par rapport à l'ordre naturel. Aucun seuil ou coefficient n'a été modifié. Le résultat R1 ne remplace pas une confirmation indépendante future.

### C7 et C8 : le cas du capteur mal déclaré

Les 24 systèmes diagonaux propres satisfont exactement le nul de transfert croisé (quel que soit leur rayon spectral) : JOINT rejette dans 1/24 (soit 4,17 %, échantillon limité); sous alias, JOINT rejette 24/24. La qualification instrumentale est donc essentielle à l'interprétation du nul. Pour JOINT, 144/144 alias ont rang déclaré 4, mais tous ont réellement rang 2. Une qualification fondée uniquement sur la déclaration serait trompée; un rang4 ne certifie pas une calibration par lui-même. JOINT+29 Brier propre 0,02116, alias 0,16193 (4→29 erreurs). JOINT simple Brier 0,08254→0,21964. La règle CAL de confiance JOINT+29 passe de 61,8% retenus, aucune erreur, à 35,4% retenus, 9,8% d'erreurs; au tri à moitié de couverture, risque 0%→13,9%. Le rang déclaré ne corrige pas ce défaut. Il s'agit de deux contre-exemples appariés, pas d'une seconde réserve indépendante.

Les 29 champs bruts et masques restent enregistrés pour toutes les 576 mesures JOINT par condition et préfixe. À 96 points propres, SpectralDimension est disponible seulement sur 1/576; les deux valeurs DFA_Dim/Hurst associées manquent sur 1/576. SpectralRegime est catégoriel et non une coordonnée de dimension. Ces nombres ne justifient pas une moyenne inter-ancres.

## Contrôle de reproductibilité et caveats numériques

Le rejeu complet des douze lignes choisies est exact, prédictions comprises. 2 016 épisodes de politique sont exécutés sur les données réservées propres et alias (288 lignes appariées ×7). 8 064 enregistrements d'expériences comptés (les épisodes utilisent des potentiels bruités appariés, ce ne sont pas 8 064 systèmes indépendants); 6 048 contrôles d'invariance préfixe avec remplacement des futurs enregistrements. Les prédictions principales de 1,2,4 acquisitions et JOINT+29 totalisent 6 336 valeurs. Les 3 préfixes ×4 enregistrements ×288 lignes donnent 3 456 batteries F3 réservées. Tous les contrôles n'impliquent pas de systèmes physiques supplémentaires.

Notre audit local strict R0 a échoué sur un argmax quasi ex æquo, et R1 sur la tolérance de score indépendante. Ces traces sont conservées (chemins d'exécution locaux omis dans la copie publique). R2 est **un audit après résultat**, ne modifiant ni l'évaluation ni les décisions originales : l'argmax est vérifié strictement sur les scores archivés, tandis qu'une formule mathématiquement équivalente vérifie les scores avec tolérance 1e-9, log-cotes 1e-6 et probabilités 1e-7, explicitement supérieures aux écarts numériques observés. Il recalcule les 5 portes principales exactement et 51 999 assertions. Avec son implémentation de normalisation mathématiquement équivalente, on trouve 200 choix d'argmax alternatifs (plusieurs sont des égalités exactes), écart d'utilité maximal du choix enregistré 1,34×10⁻¹². Écarts maximaux des utilités 7,70×10⁻¹¹, log-cotes 4,01×10⁻⁷, probabilités 6,08×10⁻⁹. Le contrôle indépendant de la campagne (calcul différent, 62 318 assertions) identifie 17 choix alternatifs en quasi-égalité, écart maximal 2,40×10⁻¹¹, et 444 utilités légèrement négatives (la probabilité postérieure calculée dépasse marginalement 1 par arrondi). L'argmax archivé correspond à chaque action effectivement choisie dans tous les cas. Une normalisation/clamp explicite plus stable et une tolérance de quasi-égalité expliquée seraient prospectivement souhaitables; ces changements ne sont **pas adoptés** ni appliqués aux résultats.

Avant HELD, 1 584 probabilités CAL sont reproduites exactement, avec gradient maximal de stationnarité DEV 2,66×10⁻⁶. Les fichiers `fit.json`, `order_fit.json`, le protocole et scripts primaires sont inchangés. Le contrôle indépendant séparé de la campagne vérifie l'intégrité et les résultats sans réentraînement. Les erreurs et limites numériques sont conservées.
