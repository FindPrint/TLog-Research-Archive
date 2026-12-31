# S44 réel — réplication indépendante C4 brute : développement terminé, réserve bloquée

## Question et source
S43 avait montré une réduction exploratoire de MAE de cadence de contacts de 28,7 % par ajout de C4 brute à Ridge, mais seulement de 2,7 % avec l'autre modèle, sur dix personnes indépendantes. La campagne S44 vise à falsifier ce signal sur une source différente, pas à le déclarer déjà confirmé.

La source Camargo, Ramanathan, Flanagan et Young (2021), *J Biomech* 119, 110320, [DOI 10.1016/j.jbiomech.2021.110320](https://doi.org/10.1016/j.jbiomech.2021.110320), comprend une acquisition IMU et forces de réaction sur tapis roulant. La [description officielle du laboratoire EPIC](https://www.epic.gatech.edu/opensource-biomechanics-camargo-et-al/) confirme les instruments, et le [dépôt primaire DOI 10.17632/fcgm3chfff.2](https://doi.org/10.17632/fcgm3chfff.2) est référencé. Les données utilisées proviennent de la dérivation Parquet documentée, révision fixe 28cd14a6e123c8eb8bfb47c5ef01ba29e55bd402 de [aicognition/mrsd-exo-ankle](https://huggingface.co/datasets/aicognition/mrsd-exo-ankle/tree/28cd14a6e123c8eb8bfb47c5ef01ba29e55bd402), sous CC BY 4.0. Les empreintes des fichiers sont celles du serveur LFS. Cette source a été préférée à GEDS (archives volumineuses dont le stockage R2 n'était pas accessible) et MAREA (accès nominatif requis, non contourné). La dérivation Parquet n'a pas été vérifiée octet à octet contre les archives primaires.

Le protocole fixe des fenêtres de 12,8 s, de 128 points après agrégation de 20 observations IMU à 200 Hz. La référence indépendante est le compte de contacts de la jambe droite par forceplate, à partir des seuils physiques 30/50 N et des durées minimales; ces mesures ne servent jamais d'entrée aux modèles. Cette référence est quantifiée par pas de 4,6875 contacts/min. Les conditions diffèrent de S43 (tapis, population et instrumentation). Il s'agit d'une réplication analogue et indépendante, non d'une identité de mesure.

## État exact

| Élément | Statut |
|---|---|
| Protocole et amendements pré-réserve | Gelés |
| DEV : 11 participants, 22 fenêtres, 66 profils | 22/22 fenêtres qualifiées |
| Les 29 champs natifs V2.5.5 | Calculés sur les 66 profils DEV |
| Comparateurs simples, C4 brute, C4 statut et valeurs, C4 mal appariée, 16 combinaisons de classes et 29 ajouts/retraits | 162 modèles DEV ajustés et scellés |
| Rejeu DEV d'une fenêtre indépendante du choix de pilote | Exact |
| Oracle médiane accélérée | 134 cas exacts, fonction source identique V2.5.5/V2.6 |
| Trois batteries pilotes avec V2.5.5 native/accélérée | Exactes, observées avant interruption de la série de parité complète |
| Réserve HELD (11 nouveaux participants) | 8/11 groupes, 16/22 fichiers transférés et empreintes LFS conformes |
| Réserve HELD calculée | **0 fenêtre; aucun score, aucune prédiction, aucune étiquette de référence lue** |
| Réplication C4 | **Indéterminée; aucun critère d'adoption évalué** |

SHA256 des 162 modèles scellés : 374292306e17dc14abd8d5a5bb2834198a2c99b24d0835ab3356d6e3435b9db1. Les modèles et le prétraitement ont été gelés avant le premier téléchargement HELD. Les modèles sont privés, ainsi que les profils individuels dérivés et les empreintes par groupe. Aucun signal source individuel n'est redistribué.

## Contrôles DEV descriptifs
F1 rapporte saturation pour 66/66 profils, ce qui ne valide aucune interprétation de régime physique de la marche. Sur les six profils du premier groupe défini par le split, les comparaisons V2.5.5/V2.6 et celles avec un changement affine de l'IMU (2x+1, force de référence inchangée) ne révèlent pas de changement numérique au seuil rtol=10⁻⁸/atol=10⁻¹⁰ pour les 161 paires numériques simultanément estimables dans chacune des deux comparaisons. Des différences d'arrondi existent à l'égalité exacte; ne pas annoncer une parité globale bit à bit entre versions. Aucun changement de disponibilité numérique V2.5.5/V2.6 sur ce sous-banc. Ces contrôles ne démontrent ni efficacité, ni invariance universelle, ni avantage de la candidate.

Le petit complément descriptif DEV a calculé 36 batteries de substituts (3 permutations et 3 IAAFT pour chacun des six profils), six séries de quatre diagnostics de bruit évaluables et 3 870 différences orientées numériques qualifiées (1 944 permutation, 1 926 IAAFT). Le seul F2 allégé (B=3, non inférentiel) répond « pas de plateau ». Aucune de ces informations n'a servi à modifier un modèle scellé. Il manque le complément HELD. Le protocole complet de nuls/contradictions sur 44 fenêtres n'est pas exécuté; ce complément B3 sur six profils DEV n'en constitue pas un remplacement.

## Blocage et reprise
La chaîne HELD a été interrompue par le contrôle d'exécution qui a jugé la route de téléchargement incompatible avec la consigne de réaliser les travaux dans Dot sans Codex/Work. Le refus n'a pas été contourné. Le dossier de résultats HELD et le manifeste de téléchargement complet n'existent pas; la reprise doit préserver la séparation DEV/HELD. Les six fichiers manquants peuvent être obtenus uniquement après résolution explicite du blocage. La commande de téléchargement prévue est idempotente: elle vérifie les empreintes et ne récupère que les fichiers absents ou non conformes. Voir README_REPRO_FR.md pour les étapes. Les modèles scellés restent valides, aucun nouvel ajustement ou sélection de données n'est justifié.

**Conclusion :** le développement est complet pour le primaire, et le corpus alternatif est vérifié, mais la validation externe n'est pas terminée. Le résultat S43 demeure une hypothèse secondaire à répliquer; aucun argument positif ni négatif sur cette hypothèse ne peut être tiré de S44 réel à ce stade.
