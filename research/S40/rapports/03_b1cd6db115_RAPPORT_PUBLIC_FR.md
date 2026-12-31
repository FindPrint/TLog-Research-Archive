# S40 — MHEALTH : comparaison sur sujets réservés et qualification temporelle
**Statut : expérience exploratoire, aucune validation d’une troisième voie universelle, ni règle clinique, ni causalité physique.**

Source indépendante du banc S39 : Baños, O., Garcia, R., Saez, A. (2014), MHEALTH, UCI 319, DOI [10.24432/C5TW22](https://doi.org/10.24432/C5TW22), [description officielle](https://archive.ics.uci.edu/dataset/319/mhealth+dataset), licence CC BY 4.0. Capteurs inertiels à 50 Hz nominal; chaque session enregistrée en vidéo. Les étiquettes d’activité constituent une référence distincte de nos estimateurs. Elles ne certifient ni l’instant du changement physique latent ni le décalage entre capteurs. Le label 0 désigne une activité non annotée et n’est pas C4 de la théorie.
Citations complémentaires : Baños et al., *mHealthDroid: a novel framework for agile development of mobile health applications* (IWAAL 2014) ; Baños et al., *Design, implementation and validation of a novel open framework for agile development of mobile health applications*, BioMedical Engineering OnLine 14, Suppl 2:S6 (2015).

## 1. Protocole et intégrité
- 20 cas/témoins DEV, sujets 1–5 ; 20 cas/témoins réservés, sujets 6–10, deux activités (marche et jogging). 10 sujets distincts, non 40 sujets ; appariement par participant et activité. Tous les cas et témoins planifiés retenus (premier bloc éligible par activité).
- Comparaison principale à l’extrémité de la fenêtre [t−96,t+32[ (128 points par flux; deux normes d’accélération, cheville et avant-bras). Tous les modèles ont accès aux mêmes 256 valeurs scalaires, calculées à partir de six axes d’accélération, et aucun label n’est transmis aux moteurs. Cet échantillonnage cas-témoins ne mesure pas un taux de fausses alertes en flux continu.
- Les débuts annotés sont presque tous sur la grille de 512 échantillons : 19/20. Ce fait réduit encore la précision possible de toute assertion d’avance physique. On ne postule pas que chaque changement a lieu à cet indice exact.
- Modèles logistiques régularisés C=0,1, médiane et dispersion DEV uniquement, masques de disponibilité, z borné; aucune sélection ni réestimation sur HELD. Seuil de décision 0,5. Ce ne sont pas des verdicts natifs de classification. Le protocole est gelé avant lecture des étiquettes, le code de comparaison avant inspection des résultats; les calculs de la réserve originale étaient déjà lancés lors du gel du code de comparaison, sans consultation des valeurs. Le contrôle logiciel par préfixe est un protocole distinct, sans utilisation pour ajuster les modèles.
- Nuls F2 B=3 : illustration de faisabilité, résolution des rangs trop grossière pour une preuve d’efficacité ou de significativité. Voies originales préservées.

## 2. Couverture du pipeline et de la loupe
- 120 fenêtres (3 par cas/témoin), 240 batteries natives de 29 champs, 6444/6960 champs numériques. 720 scans orientés sur temps/cheville/bras dans les deux directions; 3840 évaluations des 16 sous-ensembles de classes recalculant ancres et 12 contradictions signées. Aucun témoin ou résultat NA supprimé.
- F1 tous : {"saturation": 240} ; F2 autour : {"indéterminé": 58, "pas de plateau": 19, "saturation": 3} ; qualification C4 : {"DEGRADED": 8, "NON_APPLICABLE_NON_POWERLAW": 67, "PASS": 5}. Les régimes TLog ne sont pas les labels d’activité.
- Réserve : 120 batteries, 3230/3480 champs numériques. 0 exceptions de scan explicites sur 720 ; 240/240 diagnostics bruit intégralement calculables.
- Les scans en contrôle trié et les profils avant/autour/après sont des signatures descriptives, et leur orientation ne produit pas une relation causale.

## 3. Comparaison à budget égal, réserve
| Référence ou combinaison | Brier (plus bas = mieux) | Erreurs /20 | Perte log | Champs DEV variables |
|---|---:|---:|---:|---:|
| simple | 0.231195 | 5/20 | 0.656703 | 20 |
| original:F1 | 0.260664 | 11/20 | 0.714698 | 2 |
| original:F2 | 0.243590 | 10/20 | 0.678463 | 19 |
| original:F3 | 0.339781 | 11/20 | 0.910838 | 16 |
| candidate:F3 | 0.309143 | 11/20 | 0.822195 | 11 |
| original:simple+F1+F2 | 0.231273 | 7/20 | 0.655937 | 41 |
| original:simple+F1+F2+F3 | 0.304172 | 9/20 | 0.837544 | 57 |
| candidate:simple+F1+F2+F3 | 0.269092 | 8/20 | 0.745431 | 52 |
| original:simple+C_RAWmask15 | 0.309713 | 11/20 | 0.838671 | 75 |
| candidate:simple+C_RAWmask15+F3 | 0.338439 | 12/20 | 0.918292 | 86 |
| simple+C_anchor_mask15 | 0.238654 | 6/20 | 0.671033 | 27 |
Les 16 masques de classes et les 7 combinaisons non vides de voies, chacune avec/sans comparateur simple et pour les deux versions de F3, sont conservés au complet dans metrics.json. Ce tableau montre les comparaisons principales prédésignées seulement; aucun choix rétrospectif du meilleur masque.

### Comparaison appariée agrégée
Cinq participants réservés : effectif insuffisant pour démontrer un gain général. Les différences individuelles et prédictions restent dans l’archive privée. L’ajout de F3 R2 au comparateur simple+F1+F2 augmente le Brier de +0,037819 et les erreurs de 7 à 8/20.

## 4. Disponibilité et préfixes
- R1 gelée (16b9…626d) : erreur IndexError sur DEV 2 colonnes, conservée dans CANDIDATE_DEV_FAILURE.json. R2 distincte, gelée SHA-256 852b271394b57191249e70166bbdaed1e9ea328d55e16ab5b4d462a3bb6a9bb1, a été testée sur la totalité DEV sans exception avant tout lancement réserve. Aucun réglage de seuil sur les résultats.
- F3 original sur 120 fenêtres : disponibilité temporelle {"OK": 120} ; disponibilité fantôme {"OK": 120}.
- F3 candidate sur 120 fenêtres : disponibilité temporelle {"INSUFFICIENT_LENGTH": 120} ; disponibilité fantôme {"UNQUALIFIED_RETROSPECTIVE_SVD": 120}.
- Le test préfixe distinct ne change que les observations futures, avec même fenêtre 48, pas 8, départ local monotone, 192→256 points. Les alertes de l’original sont des sorties internes, pas des événements physiques validés.
| Version | Comparaisons univariées | Dates non nulles à 192 | Dates identiques après prolongement | Trajectoires communes exactes |
|---|---:|---:|---:|---:|
| original | 40 | 25 | 5 | Non disponible |
| R2 | 40 | 3 | 3 | 40/40 |
Une invariance de dates ou trajectoires est une propriété logicielle sur ce test, non un taux de détection ni preuve d’anticipation. Les sorties internes originales horodatent l’apparition avant confirmation; R2 confirme et distingue les deux moments. La comparaison principale à 128 points est au dernier point disponible, pas un signal précoce prospectif.

## 5. Conclusion
Brier référence simple = 0.231195, fusion simple+F1+F2+F3 R2 = 0.269092 (écart +0.037896). Le résultat ne justifie pas l’adoption sur ce banc.
Conserver les corrections logicielles et les limites d’applicabilité; aucune inférence physique supplémentaire. Il faut des sessions indépendantes plus nombreuses, des annotations chronologiques à résolution documentée, et un banc prospectif où toutes les fenêtres possibles sont scorées, non une sélection autour d’événements annotés.
Le fichier brut tiers n’est pas inclus. Les dumps complets de descripteurs individuels sont des preuves privées; la publication peut privilégier le protocole, scripts et agrégats seulement.

Environnement : Python 3.12.16, NumPy 2.3.5, scikit-learn 1.8.0, OPENBLAS_NUM_THREADS=1 / PYTHONHASHSEED=0. SHA moteurs et source consignés; vérification de rejeu dans les fichiers replay_*.json si exécutée.

## 6. Reproductibilité exécutée
Rejeu natif indépendant de trois fenêtres pré/autour/après réservées, exact sur tous les champs et scans (dont deux appels F2 sur les deux flux de la fenêtre autour). Rejeu exact de trois fenêtres par Blackbox original et R2; agrégats et modèles 109/109 rejoués avec fichiers métriques et agrégats identiques à l’octet. Le rejeu exhaustif optionnel de la réserve native a été interrompu après le dernier jalon 20/60 sans toucher au calcul primaire complet 60/60. Aucune prétention de rejeu exhaustif de tous les calculs natifs.
