# TLog V2.5 — F25-S13 : validation prospective interne et limites d'observation
**Statut : expérimentation interne, pas audit externe ni preuve d'une théorie générale.** 22 décembre 2026.
Le monolithe précédent S12 est reconstituable octet par octet. Les deux textes théoriques déjà embarqués, le noyau et les campagnes précédentes sont inchangés. Le fichier original TLog.txt externe n'a pas pu être vérifié à S12; l'écart d'empreinte historique reste ouvert.
## A. Test principal prospectif (protocole S12 gelé)
Seed OS 945136598. 320 apprentissage, 320 calibration et 640 réservés, répartis en 4 familles de 160 jamais vues à l'apprentissage. La collecte parallèle ordonnée utilise strictement generate/feature du programme gelé. Un deuxième rejeu complet avec un nombre de workers différent réutilise volontairement la même graine à seule fin de reproductibilité. La cible est un canal A simulé à forte erreur RMS (>0,65). Le tableau ne mesure pas la détection du chaos ou la criticité.
Les réserves comprennent 425 erreurs de mesure fortes. Seuils gelés sur les médianes des probabilités des scores de calibration (pas de classement à 50% effectué a posteriori pour le critère opérationnel).
| Modèle | Brier | Couverture | Risque parmi acceptés | Acceptés | Erreurs fortes acceptées |
|---|---:|---:|---:|---:|---:|
| C1 | 0.084157 | 49.22 % | 33.33 % | 315 | 105 |
| C2 | 0.085525 | 49.53 % | 33.75 % | 317 | 107 |
| C3 | 0.083973 | 49.06 % | 32.80 % | 314 | 103 |
| C4 | 0.097978 | 46.88 % | 33.33 % | 300 | 100 |
| all | 0.094797 | 48.28 % | 35.28 % | 309 | 109 |
| base | 0.084930 | 49.22 % | 33.65 % | 315 | 106 |
| base_Tlog | 0.085210 | 48.59 % | 32.48 % | 311 | 101 |
| base_d | 0.085198 | 48.75 % | 32.69 % | 312 | 102 |
| no_C1 | 0.095944 | 47.66 % | 34.43 % | 305 | 105 |
| no_C2 | 0.098687 | 46.56 % | 33.22 % | 298 | 99 |
| no_C3 | 0.094503 | 47.97 % | 34.85 % | 307 | 107 |
| no_C4 | 0.084250 | 50.00 % | 34.69 % | 320 | 111 |

Contraste principal toutes classes − référence : **+0.009867** (IC95% bootstrap stratifié [+0.002864, +0.017749]), verdict **NON VALIDÉ**. Les conditions étaient amélioration ≥0,020, borne supérieure <0, gain dans chacune des familles, couverture ≥40% et à ±5 points de la référence, risque ≤référence+2 points. Aucun nouveau seuil n'est proposé sur ce test.
| Famille réservée | Brier référence | Brier toutes classes | Delta | Couverture réf. | Couverture toutes | Risque réf. | Risque toutes |
|---|---:|---:|---:|---:|---:|---:|---:|
| chirp | 0.071281 | 0.079147 | +0.007866 | 48.12 % | 46.88 % | 33.77 % | 34.67 % |
| logistic | 0.106741 | 0.114701 | +0.007960 | 53.12 % | 53.75 % | 38.82 % | 41.86 % |
| randomwalk | 0.082826 | 0.092610 | +0.009784 | 49.38 % | 51.25 % | 27.85 % | 32.93 % |
| switching | 0.078873 | 0.092732 | +0.013858 | 46.25 % | 41.25 % | 33.78 % | 30.30 % |

### Disponibilité de la batterie
391/640 cas n’ont aucune batterie disponible; 24 un seul canal disponible et 225 les deux. Même sur ces 225 cas le Brier enrichi se dégrade de 0,02238. Le risque parmi acceptés baisse sur ces cas mais à couverture moindre; résultat descriptif non confirmé.
Les séries comportant des trous ne passent pas en batterie; aucun trou n'est comprimé. Le tableau de disponibilité ne compte pas les données manquantes comme erreurs/mesures zéro.
| Nombre de capteurs dont au moins un champ de batterie est disponible | Cas réservés | Delta Brier toutes − référence (descriptif) |
|---:|---:|---:|
| 0 | 391 | 0.000892 |
| 1 | 24 | 0.038785 |
| 2 | 225 | 0.022380 |

## B. Ablations dans les deux sens (pilote séparé S13-B)
Seed OS 1253804876, 120 apprentissage, 120 calibration, 240 réservés. 112 modèles, 15 sous-ensembles non vides, 29 additions depuis la référence, 29 suppressions depuis toutes les classes, 29 ajouts cumulés en ordre gelé, 32 transitions et 24 ordres de classes. Deux orientations présentes A→B/B→A, les dix slots supplémentaires du registre pilote absents structurellement; les douze axes historiques entre trajectoires de classes ne sont pas rejoués dans ce protocole à deux capteurs. Axe temporel OLS sur grille non comprimée, pas le détecteur de seuil historique. Aucune adoption ni recherche de seuil post hoc.
| Modèle | Brier | Couverture | Risque | Erreurs sur 120 acceptations par rang (descriptif) |
|---|---:|---:|---:|---:|
| base | 0.113337 | 58.75 % | 46.10 % | 45 |
| class:C1 | 0.120992 | 52.92 % | 41.73 % | 47 |
| class:C2 | 0.119909 | 57.50 % | 45.65 % | 46 |
| class:C3 | 0.118115 | 57.50 % | 45.65 % | 46 |
| class:C4 | 0.125591 | 59.58 % | 46.85 % | 46 |
| class:C1_C2 | 0.124535 | 55.83 % | 44.03 % | 47 |
| class:C1_C3 | 0.123968 | 52.92 % | 41.73 % | 47 |
| class:C1_C4 | 0.118457 | 53.33 % | 40.62 % | 46 |
| class:C2_C3 | 0.124984 | 58.33 % | 46.43 % | 47 |
| class:C2_C4 | 0.126855 | 60.42 % | 47.59 % | 46 |
| class:C3_C4 | 0.125627 | 60.00 % | 47.22 % | 46 |
| class:C1_C2_C3 | 0.128098 | 55.83 % | 44.78 % | 47 |
| class:C1_C2_C4 | 0.118909 | 52.92 % | 40.16 % | 45 |
| class:C1_C3_C4 | 0.119412 | 54.17 % | 41.54 % | 45 |
| class:C2_C3_C4 | 0.127934 | 60.83 % | 47.26 % | 46 |
| class:C1_C2_C3_C4 | 0.120170 | 55.00 % | 42.42 % | 45 |
| base_d | 0.116981 | 57.92 % | 45.32 % | 46 |
| base_T | 0.117791 | 58.75 % | 46.10 % | 46 |
| base_d_interaction | 0.116801 | 57.50 % | 44.93 % | 46 |
| base_axis:A->B | 0.110783 | 57.08 % | 44.53 % | 45 |
| base_axis:B->A | 0.118981 | 60.00 % | 47.22 % | 46 |
| base_axes | 0.115056 | 58.33 % | 45.71 % | 46 |
| all_axes | 0.128436 | 55.42 % | 44.36 % | 46 |

Comparaisons descriptives sur les 29 champs (un champ peut être catégoriel). Le classement ci-dessous ne constitue pas un choix confirmé; toutes les lignes sont conservées dans les JSON.
Additions améliorant strictement le Brier contre référence : 3/29. Suppressions améliorant strictement le Brier contre toutes classes : 12/29.
Les trois additions améliorant légèrement le Brier sont LevinaBickel, MFA_Dim et HurstRS_Raw; chacune accepte 46 erreurs fortes parmi 120 au rang égal contre 45 pour la référence. A→B améliore faiblement le Brier mais conserve 45/120 à rang égal; B→A dégrade. Aucun de ces classements ne franchit un critère prospectif distinct.
C4 indirecte conditionnelle non exécutée ici. Les 4 classes originales ne sont pas remplacées. La comparaison d+interaction utilise la même taille et n'attribue pas de nouvelle information déterministe à T_log.
Les deux campagnes concordent sur la non-validation du score enrichi intégral. Les apports marginaux ne sont pas uniformes entre familles, classes et graines. C4 n’est pas à supprimer de la théorie : elle n’est pas validée comme amélioration de ce modèle de décision.
## C. Cartographie exacte
6 mécanismes, 6 tailles de répétition, 36 lignes calculées en fractions exactes. Les contrôles de normalisation, catégorie et monotonicité passent. Bayes : risque (1−TV)/2 à a priori égaux. XOR : A et B seuls au hasard (50%), combinaison 0% d'erreur; défaut commun identique : 50% même avec 32 paires; B partiel : A 50%, AB 25% sur une paire, 0,13016% sur 32 paires IID. Lorsque B répète exactement A, observer 2n A autorisés IID peut être plus utile que n duplications (coût en bits théorique). Ces statuts décrivent identifiabilité conditionnelle à une loi et à l'instrument, pas de nouvelles classes dynamiques.
## D. Sources physiques classiques
Sept candidats récents examinés : aucun n'offre une vérité d'erreur indépendante synchronisée qualifiée. Hurben (imagerie MFM, CC0, DOI 10.5061/dryad.3ffbg79vh) est prioritaire pour la reconstruction spatiale à budget égal, référence de même modalité. Saccone (https://zenodo.org/records/8250892) : données traitées temporelles, pas référence de l'erreur de lecture. Téléchargements officiels ont renvoyé HTTP 401/403, aucun faux résultat n'a été produit. Dossier classique, licences, métadonnées, journaux et protocole candidat inclus.
## E. Sources physiques quantiques
Kim et al. (Nature 2023, DOI 10.1038/s41586-023-06096-3, dépôt des auteurs CC BY-SA 4.0 commit 5a79fd569231283acc64584d21581c4ebf940730). 27 angles expérimentaux appariés exactement à la référence numérique du même circuit, pas de tirs bruts. Fig3b MAE nominale 0,1460; extrapolation linéaire 0,06968 (13 points); exponentielle 849,907 (12, une absence conservée). Fig3c nominale 0,27965; linéaire 0,21121; exponentielle 1,62127 (14 points). Les fits exponentiels contiennent des valeurs extrêmes; ce ne sont pas nécessairement les fits retenus pour les figures ni une mesure de l'erreur matérielle isolée. Toutes les valeurs, sous-ensembles communs, code, attribution et licence sont conservés. Un premier contrôle de finitude a échoué avant calcul des résidus, amendement tracé pour conserver les manquants.
Meson (DOI 10.1038/s41467-024-50206-2) : les dites raw_counts vérifiées contiennent en fait des marginales normalisées par qubit (22 800 L12, 3 800 L20), pas des tirs joints. Aucune licence de redistribution des pickle n'a été vérifiée; seules empreintes, schéma et code d'inspection sont conservés. Plusieurs autres candidats documentés. Aucune validation TLog sur erreur matérielle réelle.
## F. Audit et reproductibilité
Deux exécutions complètes par collecte parallèle ordonnée (5 et 6 workers) : 11/11 fichiers scientifiques octet à octet, verdict True. Rejeu à partir des caractéristiques primaires sauvegardées : paramètres, seuils, scores, métriques et 1280 empreintes de vérité/observation exacts. Secondaire : 112 modèles, 480 signaux et 960 orientations régénérées, mutation des labels retenus sans changement du modèle ou scores. Batteries secondaires non recalculées dans ce rejeu sur cache. Cartographie et pilote quantique rejeux exacts. Voir README_AUDIT et preuves intégrées.
L'appel CLI séquentiel original a produit les sept fichiers de préparation
(protocole, graine, données d'apprentissage et de calibration, LOCK) tous
bit-à-bit égaux à l'exécution complète parallèle. Sa collecte réservée
redondante a été interrompue proprement après validation des deux exécutions
parallèles complètes identiques (code retour 130). Aucun fichier séquentiel
de résultat réservé n'était encore écrit. Les preuves et le journal de
l'interruption sont conservés; il ne s'agit pas d'une troisième exécution
complète ni d'un échec scientifique. Le protocole S12 d'origine reste
exécutable sans changement.

Rejeu complet secondaire par collecte ordonnée à 4 workers : True. Tous les JSON comparés.
## G. Limites et décision
Cette campagne teste la représentation de la fiabilité de deux canaux simulés, ne démontre pas de nouveau régime physique. La batterie partiellement indisponible, l'instrumentation et la généralisation à des systèmes physiques indépendants restent des questions ouvertes. Ni publication ni partage externe. Résoudre la provenance du TLog.txt original lorsque l'auteur fournit la copie exacte. Conserver les quatre classes et tous les négatifs; ne pas sélectionner de règle ou classe après résultats réservés. Une réplication par un auditeur externe avec une nouvelle graine reste nécessaire.
