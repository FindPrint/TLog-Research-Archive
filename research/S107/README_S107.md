# S107 — Réplication géométrique et observations réelles

1er janvier 2027 · Campagne exploratoire distincte du moteur · TagPrint / FindPrint.

**V3.4.6 gelée**, SHA-256 `1d2e15c6c97559083a6dd50e5cf5cfb5cedd947bbaafd8905038df4a4f4f9cbb` ([monolithe autonome](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s104-physical-identifiability-evidence/TLog_V3_4_6_Universel_Candidate.py)). Les 29 estimateurs et les théories originales, y compris la carte C1–C8 et la référence 4 comme hypothèse, demeurent inchangés. Le résultat local de S106-B est confronté à des modèles plus exigeants, puis à des observations de trois domaines distincts. Les protocoles sont scellés localement, pas chez un tiers; les sources réelles sont des benchmarks publics et les résultats demeurent exploratoires hors des cadres de mesure déclarés. Aucune donnée individuelle humaine ni modèle sérialisé redistribué.

## A — Ablations des apports géométriques, contrôle non linéaire renforcé

Banc synthétique indépendant : 180 mondes (36 DEV, 72 CAL, 60 HELD, 12 NOVEL), 3 240 batteries demandées (2 328 distinctes), 93 960 entrées des 29 historiques et 111 840 contrastes orientés. Trois mécanismes dont CUBIC/RING non linéaires à marges appariées et LAG à nuages exactement égaux. Base non linéaire avec mesures de dépendance (Spearman, distance correlation, HSIC et corrélations polynomiales/trigonométriques). Ablations individuelles des cinq groupes d'estimands directs, covariance, distances, quantiles, puis des 29 estimateurs et de leurs familles/signatures. Comparaison à budget constant, fenêtres imbriquées, pas de pseudo-temps. 196 tests de signes prédéfinis, correction globale de Holm (comparaisons multiples) et intervalles appariés descriptifs.

Le comparateur non linéaire réduit le Brier LR de 0,245559 à 0,096612 (−60,66 %) et ET de 0,230568 à 0,059705 (−74,11 %) par rapport au linéaire. Géométrie complète supplémentaire : LR 0,096612→0,083704 (−13,36 %), ET 0,059705→0,059430 (−0,46 %), aucun passage Holm. Cela ne reproduit pas le gain conjoint de S106 face à une base plus forte. Aucun ajout/retrait individuel d'estimateur ou famille ne franchit les deux modèles. Seul le ratio de covariance passe Holm en LR, pas en ET. En conjoint, les 29 dégradent LR 0,061752→0,069647 et ET 0,048493→0,071835; les contrastes signés supplémentaires dégradent encore les deux (0,089318/0,165842).

LAG : 20 nuages réservés identiques, l'orientation temporelle améliore Brier LR 0,281555→0,007834, ET 0,262484→0,014431, tous 20/20 mondes gagnants, Holm 0,000182. C7 FP 4/60 (6,67 %) et puissance 20/60, ne passe pas; C8 91,68 % des créneaux qualifiés. NOVEL exploratoire sans nul qualifié. 2/7 portes (chronologie et C8). Audit indépendant : 220 852 assertions, 196 tests corrigés, huit mondes rejoués, 168 alias de nuage par fenêtre, 196 refits et résultat exact. Aucune promotion de modèle.

[Rapport A](A/README_FR.md).

## B — Banc hydraulique réel, étiquettes de réglage contrôlé

Source [UCI Condition Monitoring of Hydraulic Systems](https://archive.ics.uci.edu/dataset/447/condition+monitoring+of+hydraulic+systems), DOI 10.24432/C5CW21. Capteurs PS1/PS2, pression bar 100 Hz d'origine, rééchantillonnage anti-alias à 5 Hz, préfixes hors ligne 15/30/60 s. Le filtre anti-repliement du cycle complet peut utiliser des valeurs après les préfixes; ce ne sont pas des alertes causales. Réglage de vanne 73/100, autres réglages utilisés comme groupes et non comme caractéristiques du modèle, cycles stables, exclusion des variables virtuelles. 36 configurations de nuisance disjointes (18 TRAIN, 7 CAL, 11 HELD), quatre cycles par configuration, 144 cycles au total. Une seule installation; pas de validation sur autre rig ni anticipation de panne. Le fournisseur indique déjà que la cible vanne est facile. Pas d'horodatage matériel indépendant des canaux; la synchronisation est nominale.

Les 22 combinaisons modèle/representation classent correctement 44/44 cycles HELD, donc le contraste informatif se situe dans les marges de probabilité, pas l'exactitude. U_NONLIN→U_GEOM, Brier LR 0,015565→0,012705 (−18,4 %, IC99 inclut zéro), ET 0,013826→0,015037 (+8,8 %). T_RAW→T_29 : LR 0,000708→0,000418 (−41 %, IC99 positif), ET 0,000041→0,000088 (+117 %). J_SIMPLE→J_FULL : LR 0,000642→0,000366 (−43,1 %, IC99 positif), ET 0,000136→0,000246 (+80,8 %). 0/3 portes. Les 25 056 entrées historiques incluent 365 non estimables. C7 non qualifié : échangeabilité des cycles non garantie. C8, stress d'alignement ±0,2 s à 5 Hz : changement LB/TwoNN sur 88/88 paires. 5 255 assertions, 23 contrôles synthétiques CSV, rejeu. Résultat utile sur un banc contrôlé, mais aucun gain géométrique général, aucun diagnostic physique automatique.

[Rapport B](B/README_FR.md).

## C — Vrais objets statiques, aucune chronologie inventée

Source [UCI Optical Recognition of Handwritten Digits](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits), DOI 10.24432/C50P49, CC BY4. 3 823 images TRAIN de 30 auteurs et 1 797 images TEST de 13 autres auteurs, séparation attestée par notice officielle; identifiants individuels absents, pas de bootstrap i.i.d. ou par auteur. Grille 8×8 à intensités 0–16 (comptes de blocs), un point unique par bloc non nul; masse et géométrie d'occupation séparées. Les 29 estimateurs temporels ne sont pas appliqués à un axe artificiel. Aucune étiquette physique, temporelle, clinique ou de criticité. 32 modèles gelés avant téléchargement du TEST.

Pixels seuls LR 94,99 % exactitude, Brier multiclasse 0,072424; +forme 95,88 %, 0,065586 (−9,44 %). ET 97,44 %→97,33 %, Brier 0,112019→0,113442. Ajouter les cinq groupes de géométrie à pixels+forme donne LR 95,60 %/0,066575, ET 97,22 %/0,116547; pas d'avantage commun. SVM RBF pixels seuls 97,11 %, enrichi 97,00 %. TwoNN natif indisponible 0/1797 (et 0/3823 TRAIN) en raison du réseau discret et des égalités de rayons; F3 à métrique différente 1137/1797, LB natif 1796/1797, les autres 1797. Un changement de résultat ET avec des colonnes d'imputation/masque constantes peut provenir du sous-échantillonnage aléatoire des colonnes, non d'une information apportée par un champ absent. C7 non qualifié; pas de permutation de pixels arbitraire proposée comme nul. C8 et invariances synthétiques contrôlées. 1/5 portes; 877 assertions indépendantes, huit tests CSV synthétiques, refit des 32 modèles et rejeux exacts. Pas de nouvelle justification de TLog universel.

[Rapport C](C/README_FR.md).
## D — Activité physique sur deux vues PPG, cohorte réservée par personne

Source primaire [Pulse Transit Time PPG Dataset v1.1.0](https://physionet.org/content/pulse-transit-time-ppg/1.1.0/), DOI 10.13026/jpan-6n92 (ODbL v1.0). 22 volontaires, tâches assignées en ordre randomisé assis/marche stationnaire/course. Le protocole R0 supposait 19 signaux au format 16; la lecture des en-têtes a révélé 18 signaux stockés en WFDB212, le 19e correspond aux annotations ECG dans le CSV. R1 corrigé et gelé avant tout décodage : 66/66 en-têtes qualifiés à 500 Hz, gains et durée admissibles. Le canal ECG n'entre pas dans les caractéristiques; deux sites PPG (pleth_1/pleth_4) de même index, unité instrumentale NU, longueur d'onde non arbitrairement spécifiée. Deux axes IMU séparés en témoin du mouvement, jamais utilisés pour le modèle PPG. Pas de certitude sur l'indépendance des sites, les délais sub-échantillon ou la séparation du mouvement et de la physiologie. Le contrôle HTTP 206/Content-Range garantit les plages sélectionnées et leurs hashes sont enregistrés; il ne valide pas le checksum du fichier intégral. Pas d'analyse d'événement ponctuel ou de date de transition.

10 DEV / 4 CAL / 8 HELD par sujet, tous 22/22 complets. 198 plages de 768 trames à 500 Hz par débuts prédéclarés 20/60/100 s, 4 105 728 octets, trois préfixes emboîtés 256/512/768, 594 fenêtres (et non acquisitions indépendantes), 1 188 batteries temporelles et 34 452 champs. La réserve de 24 enregistrements correspond à huit personnes, les décisions sont agrégées au niveau tâche. Brier multiclasse [0,2], uniforme =2/3 dans ce plan équilibré. Aucun ajustement sur la réserve.

| Modèle | Brier LR | Brier ET |
|---|---:|---:|
| RAW_U (nuage simple non linéaire) | .652390 | .659167 |
| U_GEO | .661750 | .620968 |
| RAW_T (ordre temporel) | .636549 | .584512 |
| T_29 | .619107 | .524106 |
| T_29_GEO | .603314 | .514704 |
| MOTION_T (comparateur IMU indépendant des PPG) | .056459 | .069463 |

Le gain relatif ET U_GEO est 5,795 %, IC99 apparié de gain absolu [+0,00342 ; +0,07705]; LR se dégrade. Les autres gains ne franchissent pas la règle de confirmation appariée. 1/8 contrastes individuels numériques réussis, 0/2 portes conjointes (sur les deux modèles). Le comparateur mouvement identifie 23/24 enregistrements avec chacun des deux modèles. Ce contraste illustre qu'un signal PPG lié à la tâche n'est pas une mesure de physiologie pure. Les contrôles C7 de régime ne sont pas qualifiés, C8 documente les supports, refus, dépendances et unités. Aucune prétention médicale, nouvelle loi dimensionnelle ou validation d'une cohorte externe de tilt. La recette CSV locale et les tests du décodeur 212 (36 946 assertions synthétiques) sont inclus; les signaux et résultats individuels ne sont pas redistribués. Audit indépendant : 2 743 146 comparaisons et assertions (la majorité élémentaires, non autant de tests statistiquement indépendants), 198 décodages et 27 fenêtres rejoués exactement; 14 modèles intégralement réajustés avec JSON agrégé identique.

[Rapport D](D/README_FR.md).

## Synthèse et décision

1. Le gain prédictif géométrique observé dans S106-B était local à un mécanisme/modèle/comparateur. Il diminue en S107-A face à des mesures de dépendance fortes et ne se confirme conjointement dans aucun des trois bancs réels étudiés. Certains gains locaux persistent et sont conservés; ne pas sélectionner rétrospectivement les gagnants.
2. La géométrie transversale demeure une lecture légitime de la structure non ordonnée. Sur les alias exacts LAG, elle ne peut pas retrouver l'orientation qui n'est pas contenue dans la mesure; sur la grille de l'image, des égalités de distances rendent certains estimateurs indisponibles. Le contrat d'observation, non la classe physique, tranche les estimands admissibles.
3. Les labels de réglage, de digit et d'activité sont des cibles **différentes**, jamais une unique variable universelle de régime. La seule installation hydraulique, les identifiants auteurs non fournis et la petite réserve de huit sujets PPG limitent l'inférence. Les comparateurs sont parfois très forts; aucun gain de tâche ne suffit à valider un mécanisme causal, une criticité ou la référence 4.
4. L'abstention, la qualification des nuls et la résolution des mesures restent nécessaires. Les contrôles logiciels, audits, rejeux et archives ne sont pas une validation physique. **Aucune modification du monolithe V3.4.6**, des 29 champs, des familles, de C1–C8 ou des textes originaux. Ne pas généraliser depuis les seuls gains locaux.

[Archives et empreintes](ASSETS.md). Sources officielles et conversions CSV locales documentées ; aucune donnée individuelle ni modèle sérialisé exécutable dans les archives publiques/privées.
