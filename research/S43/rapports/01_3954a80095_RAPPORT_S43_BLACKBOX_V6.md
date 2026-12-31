# S43 – Réévaluation du nouveau monolithe Blackbox V6

## Décision

**Ne pas substituer V6 au prototype R2 ni l'intégrer au monolithe universel.** V6 constitue une réelle tentative d'élargissement à 29 champs et à la carte multi-échelles, mais ces nouveautés ne sont pas reliées au chemin normal d'exécution, elles introduisent des défauts de continuité, de définition des champs et de qualification statistique, et la branche temporelle réintroduit une fuite de référence déjà réparée dans R2. L'original fourni est conservé sans modification.

Version effectivement auditée : `6.0.0-calibrated-matrix`. SHA-256 original : `083d7e329cb5dac6f09e6be0151a9f608e7d814f2eb861023cf3522ff3ae9203`. Les observations concernant V5.1 transmises par l'auteur ont été traitées comme des hypothèses de vérification. L'auto-test V6 réussit **23/23**, non 20/20. L'auto-test ne prédit pas le taux d'erreurs hors fixtures.

## Banc indépendant de rupture et de régimes déclarés

657 séries de 2 000 points indépendamment construites : 84 FIT (12×7 familles), 273 CAL (39×7 familles), 300 HELD (30×10 familles). Les 7 familles négatives pour une **rupture** sont bruit blanc, AR(1), marche aléatoire, sinus, Hénon, Lorenz et dérive progressive. Les 3 changements positifs au point 1000 sont niveau, variance, et apparition d'AR(1). Les réalisations Hénon et Lorenz partent d'états initiaux variés; les témoins ne sont pas 30 copies de la même trajectoire. Leur loi génératrice reste inchangée; les dynamiques déterministes ne sont pas pour autant des témoins de linéarité.

Le banc gelé calcule sur chaque série les 29 champs V6, la triangulation, le cisaillement natif (6 fenêtres) et la branche temporelle (fenêtre de 80, pas de 12). Il ne prétend pas mesurer tous les moteurs annexes de la V6.

### Résultats HELD, 30 séries par famille

| Famille | Tension contradictoire | PRE_RUPTURE_SHEAR | HOLOGRAPHIC_LEAD_CONFIRMED | Toute alerte temporelle |
|---|---:|---:|---:|---:|
| Blanc | 30 | 0 | 9 | 26 |
| AR(1) | 30 | 11 | 3 | 24 |
| Marche | 12 | 13 | 5 | 27 |
| Sinus | 0 | 3 | 0 | 0 |
| Hénon | 0 | 0 | 2 | 14 |
| Lorenz | 0 | 27 | 0 | 19 |
| Dérive continue | 30 | 1 | 12 | 30 |
| Rupture de niveau | 30 | 1 | 11 | 30 |
| Rupture de variance | 30 | 0 | 11 | 30 |
| Rupture de dynamique | 30 | 11 | 20 | 30 |

La tension est un état descriptif fourni par le code, et ne constitue pas à elle seule une annonce de rupture. Les états de la marche restants sont 18 « CRITICALITY »; Hénon et Lorenz donnent chacun 30 « SATURATION ». Le sinus donne 29 « SATURATION » et 1 « CRITICALITY ». La calibration récente du cisaillement élimine cette alerte particulière sur le bruit blanc de ce banc, mais échoue surtout sur Lorenz sans changement de paramètres (27/30) et reste trop fréquente sur AR et marche. Les « avances » sont encore détectées sans rupture sur 31 trajectoires au total parmi 210. Il ne s'agit donc pas d'un détecteur prospectif démontré.

### Contrôle de calibration familiale, six scores (nouvelle expérience, pas déploiement)

Le protocole utilise seulement FIT pour les centres et échelles robustes, puis CAL pour le maximum de la famille des six scores (écart d'ancre, amplitude et pente du cisaillement, amplitude de surface, maxima z profond/surface). Chaque groupe CAL a 39 séries; le rang possible 1/40 permet de définir le seuil maximal. Le seuil choisi est le plus conservateur des sept familles et n'est pas modifié après ouverture HELD. Le comparateur est le score de surface seul, calibré de la même manière.

| Variante | Alertes sur 210 témoins (7×30) | Alertes sur 90 changements construits (3×30) |
|---|---:|---:|
| Six scores conjoints | 1 (Hénon) | **0** |
| Surface seule | 0 | 5 (niveau 3, variance 1, dynamique 1) |

Il s'agit d'alertes au niveau de la trajectoire, non de détections correctement localisées ni de prédictions. Résultat négatif : le contrôle par maximum global bloque presque tout, y compris les changements. Son seuil extrême (74,3175) provient d'un z profond de 567,598 sur un bruit blanc CAL; sur Hénon CAL un z profond atteint aussi 420,215. Le seuil de surface seul est 4,27585 (marche CAL). Ces valeurs illustrent la sensibilité aux échelles proches de zéro avec un plancher arbitraire. La correction d'une multiplicité ne suffit pas si la statistique de départ est instable. Aucun réglage supplémentaire à partir de HELD n'est pratiqué.

Même un résultat de 0/30 par famille ne donne qu'une borne de Clopper–Pearson unilatérale 95% de 9,503 %. Avec 1/30 elle vaut 14,86 %. Les proportions globales mélangent des mécanismes; elles ne sont pas une garantie d'un taux universel ≤5 %. Les bornes individuelles exactes sont enregistrées par scénario dans stress_audit.json. Les 10 relectures indépendantes (une graine HELD définie=0 par famille) reproduisent les dictionnaires complets exactement.

## Diagnostics majeurs de code, tests appariés

Voir AUDIT_STATIC.md pour inventaire détaillé et preuves. Principaux témoins :

- Sur un bruit blanc identique, m=3 donne d_div=3,027 et « SATURATION », m=12 donne d_div=10,651 et « CONTRADICTORY_TENSION ». Higuchi reste à 2. Les classes de régime historiques n'éliminent donc pas la dépendance instrumentale.
- 35 fenêtres univariées appellent Levina–Bickel **zéro fois**, contre 35 fois en multivarié. Le tuple de Takens est mal déballé. Avec même fenêtre et même pas, étendre uniquement la fin de 30 séries AR de 400 à 640 modifie ou rétracte 17/18 alertes profondes déjà déclarées et 18/20 alertes surface; R2 : 0/16 et 0/26.
- Batterie V6 : le résultat DFA est inversé avec alpha. Le traitement des NaN dans la nouvelle batterie supprime les lacunes (gapped=compacted exactement). Les fonctions de carte/matrice font aussi cette compaction.
- Levina–Bickel d'un simplexe équidistant renvoie le plafond arbitraire 26,32,47 selon l'espace ambiant, alors que les distances sont constantes à la précision flottante; TwoNN donne non estimable. Le cap masque le log-ratio artificiel plutôt que signaler la dégénérescence.
- Les trois nouvelles fonctions V6 ne sont pas exposées dans la sortie de l'exécution normale `--demo --fast --json`; elles ne sont actuellement testées qu'explicitement par l'auto-test ou des appels Python directs.
- 30 petits tests indépendants de la matrice (5/famille, n=256, 20 substituts) : non-convergence ou structure calibrée sur 4/5 marches et 5/5 sinus; aucun pour 5 blancs et 5 AR. Le nul IAAFT peut être inadéquat (notamment non-stationnarité), donc rejeter ce nul ne prouve pas une structure non-linéaire nouvelle. 177 p IAAFT, 473 p permutation, 88 p-cellules de la carte en deçà de 1/21=0,047619 par extrapolation paramétrique de queue non validée. Les comparaisons de classe sont séparées et parfois désappariées à cause de l'omission des valeurs manquantes.

## Suite recommandée

1. Corriger explicitement les contrats de continuité, déballage Takens, ordre du couple DFA, dégénérescence géométrique et métadonnées de support; conserver R2 gelé comme référence pour les dates causales.
2. Calibrer les 29 observable(s) individuellement sur des nuls **adaptés à l'hypothèse**, nuls alignés par ligne, masques de validité, dispersion qualifiée et correction jointe des familles. Éviter l'extrapolation sous la résolution Monte-Carlo et les planchers/arrondis servant de données.
3. Ne pas traiter automatiquement l'absence de plateau comme saturation, ni le rejet d'une distribution nulle comme chaos ou causalité. Employer des propriétés dynamiques indépendantes (Lyapunov, mesure de retour, susceptibilité) sur chaque domaine.
4. Ne pas introduire une pondération ou ajuster une bande critique dans une même révision qu'une correction de sécurité numérique. Distinguer corrigé, investigué, et non testé.
5. L'outil universel V2.5.4 et ses éventuels candidats de sécurité numérique doivent rester autonomes, le prototype V6 séparé, les recherches à côté. Les résultats négatifs (y compris la calibration qui ne détecte aucun changement) doivent rester dans l'archive.

Limites : aucune réplication externe expérimentale de la V6, aucun test exhaustif des moteurs multivariés/contagion, pas de revendication de phase ou loi physique nouvelle. Le résultat est un audit indépendant ciblé du nouveau code fourni et une expérience de falsification, pas une validation générale.
