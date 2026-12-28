# S81-B — Référence conditionnelle, interaction et dispersion
**Statut : banc indépendant de simulation physique contrôlée ; aucun nouvel essai expérimental.** Le code V3.2.6 n'a pas été modifié ni employé comme preuve de ces lois. Les 29 estimateurs restent à qualifier sur des observables dont l'axe physique est déclaré ; ils ne sont pas assimilés à l'exposant de dispersion ici.

Voir [méthodes, sources et conditions](README_methods.md), [protocole gelé](protocol.json), [résultats par groupe](held_groups.json) et [figure SVG](dispersion.svg).

## Gel et validation
- DEV : 128 configurations, quatre régimes, quatre nombres d'onde normalisés par groupe. Ajustement de la sélection du rival fixe et des enveloppes de résidus maximaux à 90 %.
- HELD : 256 nouvelles configurations générées indépendamment, six nombres d'ondes normalisés distincts de ceux de DEV; 1 536 réponses avec une mesure d'ancre indépendante par configuration. Même ancre pour les cinq modèles. La réserve a été calculée seulement après confirmation parentale de la sauvegarde privée et lecture exacte du ZIP de gel.
- Le ZIP de gel imbriqué a pour SHA-256 `c2488c655aac84f9fe1fee03647ff4b96191b8850a8f5263909c3d4891f16763`. Protocole, code, résultats DEV et calibration conservés.
- Aucun réajustement de puissance ni de coefficient libre de ln(k/k0). Les valeurs de puissance 2, 4, 5, 8 représentent des hypothèses physiques explicites sur ω². Le modèle de croisement utilise une métrologie indépendante simulée, perturbée de 3 % en échelle log, **et non les réponses réservées**. Ce comparateur a un budget d'information physique plus grand ; la comparaison ne démontre pas un gain d'acquisition à coût égal.
- Erreurs mesurées en log-rapport de fréquence². Les moyennes des erreurs servent uniquement à évaluer le score de groupes indépendants ; aucune moyenne des ancres de dimension.

## Résultats
Erreur absolue moyenne du log-rapport (plus petit = meilleur) :

| Régime | R2 | R4 | R5 | R8 | Croisement | Admissibles selon la métrologie |
|---|---:|---:|---:|---:|---:|---:|
| Flexion sèche | 1,26913 | **0,01164** | 0,63446 | 2,53805 | 0,01164 | 64/64 |
| Flexion flottante profonde | 1,90409 | 0,63503 | **0,01122** | 1,90309 | 0,01124 | 64/64 |
| Sec, tension et flexion | 0,79632 | 0,47274 | 1,10727 | 3,01086 | **0,01485** | 0/64 |
| Flottant, gravité, tension, flexion et inertie | 0,99012 | 0,30497 | 0,91347 | 2,81706 | **0,01837** | 0/64 |

Les quatre critères conjonctifs passent. Le gain apparié du plus proche rival fixe sèche R5 − R4 est 0,62282 (IC95 % bootstrap par groupes [0,62103 ; 0,62446]). Le gain du rival R4 − R5 en flexion flottante est 0,62381 [0,62179 ; 0,62560]. Les deux croissements améliorent R4, sélection DEV : gain 0,45789 [0,43381 ; 0,48213] à sec et 0,28660 [0,26503 ; 0,30895] flottant. Les huit contrastes sont détaillés dans le JSON, avec les différences individuelles et 20 000 réplications bootstrap par contraste.

**Cependant, les enveloppes de calibration à 90 % ne se transfèrent pas uniformément.** Sur les nouvelles échelles, couverture des groupes entiers : 75,0 % pour R4 sèche, 82,8 % pour R5 flottante, 84,4 % pour le croisement sec et 92,2 % pour le croisement flottant. Cette sous-couverture est conservée : une bonne loi moyenne ne suffit pas à garantir l'incertitude quand le support change.

## Lecture théorique et limites
La référence 4 est pertinente pour l'axe inverse de longueur k/k0, l'observable ω² et une flexion de plaque dominante sans charge inertielle fluide significative. Le passage de 4 à 5 se produit par ajout d'un mécanisme physique (inertie du fluide), sans changer le nombre de dimensions de l'espace ou le nombre de points. Dans les régimes de croisement, aucune puissance fixe ne suffit. Ce résultat reproduit numériquement les conséquences d'une loi de dispersion connue **utilisée explicitement pour générer les données** ; il ne constitue donc pas une découverte physique ni une validation expérimentale indépendante de son mécanisme, ni un test de la dimension fractale estimée.

L'éligibilité fondée sur les coefficients externes et le support d'échelle, non sur le signe de TLog, permet ici de distinguer les cas de flexion pure et les croisements. La théorie doit distinguer la dimension spatiale, l'ordre d'opérateur mécanique, la géométrie d'une mesure et les exposants de croissance. Elle peut conserver sa référence 4 comme hypothèse testable, sans déplacer 4 en douce. Ni l'exposant ni le signe de l'écart logarithmique relatif ne démontrent un régime SAT/CRIT/DIV, un chaos ou un confinement.

Une généralisation à instrument universel reste à valider sur des mesures physiques effectives multi-échelles, avec configuration indépendante et mesure de dispersion qualifiée, ou une autre observable dont la loi et les unités sont déclarées. Les jeux de données explorés n'ont pas établi ici cette disponibilité; rien d'humain ou de tiers n'a été redistribué.

## Reproductibilité
Requis : Python standard, aucune bibliothèque tierce. Commandes : `python run.py selftest`, `python run.py dev --out <dossier>`, puis `python run.py held --permit REMOTE_PREHELD_EXACT_READBACK_GO --out <dossier>` pour le rejeu des réserves désormais ouvertes. `python audit.py` vérifie séparément l'équation par une forme algébrique transformée, les identifiants, les axes disjoints, les scores, couvertures et contrastes. `python plot.py` rend la figure SVG avec la première configuration réservée de chaque régime, sans choix de témoin favorable.

**Contrôles exécutés :** 7/7 contrôles logiciels, 12 364 assertions indépendantes, quatre comparaisons de rejeu exactes (DEV, calibration, HELD, résumé HELD) ; figure SVG XML valide.
