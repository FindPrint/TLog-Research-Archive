# S19 — Acquisition physique publique UCI v341, pilote d'activité
Source officielle : https://archive.ics.uci.edu/dataset/341/smartphone+based+recognition+of+human+activities+and+postural+transitions ; archive SHA-256 4ac4ae064227c07045a99551876b54d204837e995e298b6488559e209b3deb09. README original conservé. Les acquisitions smartphone fournissent accélération (g), vitesse angulaire (rad/s), cadence nominale 50 Hz, identifiants d'expérience et de sujet, labels et indices vidéo/activité. Les fichiers paire ont même nombre de lignes ; aucune horloge individuelle ni mesure indépendante de skew, pas de preuve de synchronisation matérielle au-delà du support documenté. Aucun étalon d'erreur instrumentale. Le label est l'activité (monter/descendre escalier), non la stabilité ni la qualité instrumentale.

Sélection gelée : une fenêtre brute 64 points centrée dans le plus long intervalle étiqueté de chaque expérience/classe, à l'intérieur des deux conventions raisonnables d'indexage grâce à la marge du centre. 120 fenêtres, aucune non-finie, deux classes absentes exp20 utilisateur10 retenues au registre rejets. Les utilisateurs 1–16,17–22,23–30 constituent train/cal/test avec 64/24/32 fenêtres et 16/6/8 sujets, deux expériences disponibles par sujet dans les observations retenues. Les unités indépendantes réservées sont les huit sujets, pas les 32 fenêtres. Ce n'est pas une localisation aveugle : les labels ont fixé l'échantillonnage.

| Méthode | NLL test | Erreurs /32 | Erreurs /16 retenues |
|---|---:|---:|---:|
| acc x seule | .425846 | 4 | 3 |
| acc x+gyro x | .227427 | 3 | 0 |
| acc x+acc y | .278341 | 4 | 0 |
| acc x recopiée | .450645 | 4 | 3 |
| acc x+gyro x + C1–C4 | .320876 | 3 | 1 |
| d ou T_log + complément | .227939 | 3 | 0 |

Contrastes gelés : complément vs deuxième accélération, différence moyenne d'unité sujet de NLL −.050914, IC97,5 % [−.107765;−.002949], passe le critère pilote. Enrichissement natif vs complément +.093449, IC [+.012040;+.208955], échoue. Seules deux modalités et capteurs spécifiques sont comparés ; aucune garantie de transfert hors population ou d'erreur de mesure. Couverture opérationnelle complément 11/32 et zéro erreur, enrichissement 16/32 et une erreur, non comparable sans tenir compte de couverture. 360 batteries natives (trois canaux), 15 combinaisons, 29 ajouts/retraits et six axes orientés lag-OLS chronologiques, non causaux. D2 disponible69/360, dimension spectrale physique171/360, MFA/MaxLyapunov231/360, autres 360/360. F1/F2 deux fenêtres de développement, MC réduit à cinq, preuve de compatibilité seulement.

**Anomalie préservée :** le comparateur initial non physique « random » par rotation déterministe dans les lignes triées contamine l'activité : 100 % des associations ont le même label dans les trois lots. NLL .157386 invalide comme contrôle négatif. Aucun ajustement des contrastes principaux. Sensibilité corrective explicitement post-résultat, graine fixée 190719 avant calcul, tirage uniforme d'un autre sujet dans le même lot sans consulter les labels ; concordance 30/64 train, 13/24 cal, 12/32 test. NLL .412973, cinq erreurs sur32 et deux sur16. Cette sensibilité n'est ni confirmatoire ni un remplacement du résultat original. Le contrôle corrigé ne représente pas un capteur physiquement acquis.

Rejeu cache exact des 120 empreintes des fenêtres, 720 axes, ajustements, scores et résultats ; pas de deuxième exécution de la batterie. Les fenêtres brutes sélectionnées, identifiants, bornes et empreintes des fichiers sources sont conservés, ainsi que protocole et résultats. Le ZIP UCI complet n'est pas redistribué dans l'annexe (source officielle disponible). Aucun nouveau régime, remède ni détecteur de fiabilité démontré.
