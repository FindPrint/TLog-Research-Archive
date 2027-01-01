# S104-A — Réponses conjointes signées : système ou instrument ?

**Statut : banc synthétique de falsification, hors monolithe.** Les 29 champs historiques et leur rattachement H8 restent inchangés ; C1 et C4 sont ici des proxys descriptifs (étendue et autocorrélation lag-1), C7 est un rang externe expérimental de contrôle simultané, C8 conserve les refus, l'échelle, la dispersion et les statuts. Aucun champ catégoriel n'est traité comme dimension. Aucun TLog moyen n'est fabriqué, aucune relation de cause n'est déduite d'une association ou d'un signe. La référence 4 n'est ni ajustée ni validée par ce volet.

## Protocole

- 48 mondes DEV, 59 CAL, 64 HELD, graines distinctes ; trois mécanismes (amplitude AR1, amortissement AR2, relaxation non linéaire tanh). Pour chaque monde, mêmes réalisations d'innovations et de bruit instrumentées selon trois bras : N (inchangé), P (perturbation du processus latent), I (perturbation de l'acquisition primaire seule).
- Deux canaux : primaire et complément. L'analyse principale compare les variantes de modèle au **même budget de deux canaux**. La comparaison secondaire primaire seul / deux canaux implique une mesure supplémentaire ; elle ne démontre pas un bénéfice à coût d'acquisition égal.
- Horloge déclarée de 240 unités ; intervention à l'indice 144. Baseline au cutoff 144 puis trois échéances post-intervention 32/64/96. Fenêtres causales 32/64/96, préfixes non extrapolés. Tous les champs sont conservés avec unités, statuts et catégories. Les fenêtres longues proches de l'événement mélangent délibérément pré- et post-événement.
- F3 via la fonction qualifiée du monolithe V3.4.5. Calculs des 29 champs, pas une classification physique automatique. Les C1 et C4 décrits ne prétendent ni prouver la confinement ni le ralentissement critique. Cache exact de fenêtres identiques, pas un nouvel estimateur.
- SIMPLE : moyenne, log écart-type, étendue C1, lag-1 C4 et lag-2, log variation absolue par rôle, fenêtre et échéance. Ces résumés temporels sont des comparateurs de signaux, **pas** des moyennes entre ancres.
- PLUS29 : SIMPLE + les 29 variables, catégories et statuts ; PLUS_SIGN : PLUS29 + différences individuelles signées, transitions de catégorie/statut, paires opposées avec orientation, premier franchissement du rang calibré. Régressions logistiques L2 (LR) et ExtraTrees (ET) ; hyperparamètres figés. Les modèles utilisent des combinaisons prédictives, pas une dimension commune.
- Nuls C7 : DEV uniquement pour médiane/IQR des différences de chaque champ, refus de dispersion trop faible et support <80 % ; CAL pour un maximum par monde sur bras N/I et tous les slots numériques qualifiés. Rang discret conservateur à 59 mondes, alpha=.05. C8 qualification conditionnelle, pas métrologie de l'instrument physique. Les paires de signes et délais sont descriptifs, pas tests indépendants. Les analyses n'établissent pas un signal pré-événement puisqu'elles utilisent l'information post-intervention.
- Les critères sont gelés dans protocol.json ; l'empreinte initiale est conservée dans PROTOCOL.sha256. Les empreintes des modèles entraînés ont été enregistrées avant génération HELD. Le supplément strict des premiers franchissements a son propre protocole gelé avant HELD, sans nouveaux critères de réussite.

## Résultats

Les résultats chiffrés et limites sont précisés ci-dessous. Tous les fichiers de données sont générés dans le simulateur, aucune donnée individuelle ou privée.

### Banc réservé

171 mondes au total ; 12 312 batteries sollicitées, 8 298 réellement calculées après réutilisation des fenêtres strictement identiques. 357 048 entrées sollicitées du registre (12 312 × 29), dont les statuts non estimables conservés. Réserve : 17 AR1 amplitude, 25 AR2 amortissement, 22 tanh. Dix-sept alias primaires P/I identiques à l'octet représenté ; tous les modèles primaires conservent exactement la même prédiction entre les deux bras appariés. La borne Brier 1/6 sur les trois bras AR1 est vérifiée pour les six modèles primaires (voir note mathématique).

| Modèle | Primaire LR | Primaire ET | Joint LR | Joint ET |
|---|---:|---:|---:|---:|
| SIMPLE | 0,094313 | 0,080399 | 0,031442 | 0,028707 |
| PLUS29 | 0,085285 | 0,088388 | 0,028703 | 0,047867 |
| PLUS_SIGN | 0,093920 | 0,115314 | 0,058531 | 0,104661 |

Brier inférieur préférable ; baseline constante correspondant à la prévalence 1/3 : 2/9. PLUS29 joint apporte une réduction locale LR de 8,71 %, mais son IC bootstrap simultané 98,75 % sur le gain absolu [−0,01222 ; 0,01777] inclut zéro, tandis qu'ET se dégrade de 66,75 % (gain IC [−0,02813 ; −0,01128]). PLUS_SIGN se dégrade pour les deux méthodes jointes, avec gain absolu LR [−0,06198 ; −0,00098] et ET [−0,07680 ; −0,03748]. Pas de supériorité des 29 ou des contrastes au sens du protocole.

### Qualification et alertes physiques expérimentales

| Scope | Mondes faux N ou I | Mondes vrais P détectés | Slots C7 qualifiés |
|---|---:|---:|---:|
| Primaire | 2/64 (3,125 %) | 9/64 (14,063 %) | 29 724/48 384 (61,43 %) |
| Joint | 5/64 (7,813 %) | 14/64 (21,875 %) | 59 077/96 768 (61,05 %) |

Joint : borne supérieure exacte unilatérale à 95 % de FPR = 15,73 % ; borne inférieure exacte unilatérale à 95 % de puissance = 13,74 %. Les trois portes C7/C8 échouent dans le scope principal. La calibration DEV refuse 188 slots sur 504 pour manque de support et 8 pour dispersion non résolue ; seuls 308 sont calibrables. La faible puissance ne justifie pas un relâchement postérieur du seuil. Le rang groupé a une propriété marginale sous échangeabilité dans le simulateur, mais une réalisation HELD n'est pas garantie d'être exactement sous 5 %. Aucune garantie sur des mécanismes non représentés.

Toutes les cinq portes primaires échouent ; la seule comparaison descriptive complémentaire passe (SIMPLE LR et ET améliorés avec deux capteurs plutôt qu'un ; coût non égal). Les critères négatifs ne sont pas modifiés.

### Atlas de relations

- Atlas par champ : 1 566 lignes (bras, rôle, étape, fenêtre, champ, catégories) ; 40 824 paires numériques orientées et leurs opposés vérifiés. Aucune p-valeur individuelle assignée à ces paires.
- Atlas strict des premiers franchissements : 84 168 paires orientées entre 168 slots rôle/fenêtre/champ pour les trois bras. À chaque bras sur 10 752 slots monde × rôle × fenêtre × champ : N comprend 6 premiers franchissements strictement qualifiés, I 8 et P 23. P comprend également 4 306 indéterminés et 6 423 non-franchissements qualifiés. Le premier point observé au seuil 32/64/96 ne mesure ni un délai causal entre instruments ni une prédiction avant la perturbation. Les directions des champs et relations entre familles sont conservées, sans seuil inventé.

**Verdict :** les capteurs contenant une observation indépendante peuvent lever un alias exact, mais ni les 29 champs ni l'expansion signée ne démontrent un meilleur détecteur dans ce banc. Aucun changement du monolithe n'est recommandé sur cette base.

## Reproduction

Une copie intacte du monolithe V3.4.5 est attendue dans le dossier `../frozen/TLog_V3_4_5_Universel_Candidate.py`, SHA-256 `45a3bcef40910374855a9bab8c056e0fe4353e393354a05bf5f39878288d8880`. Téléchargement public officiel : [release S103](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s103-visual-multiscale-evidence/TLog_V3_4_5_Universel_Candidate.py).

Dépendances observées dans environment.txt. Les commandes dans le dossier de cette archive sont :

```sh
sha256sum -c SHA256SUMS.txt
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python study.py
OPENBLAS_NUM_THREADS=1 python atlas_supplement.py
OPENBLAS_NUM_THREADS=1 python audit.py
python metrics_audit.py
```

study.py réutilise les fichiers synthétiques existants dans worlds et régénère les manquants ; une reproduction complète hors cache exige un dossier de travail neuf, sans destruction de l'archive. Tous les fichiers binaires gzip sont encodés avec mtime=0. Les 48/59/64 mondes et leurs observations sont joints intégralement. Dans results.json, l'ancien champ nommé balanced_accuracy_at_.5 contient en réalité l'exactitude ordinaire : la correction distincte et ses vérifications figurent dans independent_metrics.json. Cette erreur de nom ne concerne ni le Brier ni les critères principaux.

L'audit indépendant passe 1 603 819 assertions : 357 048 entrées vérifiées avec métadonnées, 1 044 valeurs/statuts directes H8 (18 fenêtres), trois mondes fixés DEV0/CAL0/HELD0 rejoués exactement et rangs réextraits indépendamment. Le refus initial des noms H8 arbitraires était une erreur du harnais avant HELD, documentée et corrigée sans changer de monolithe. La portabilité inter-architectures et une réplication physique restent non vérifiées.

Une réanalyse indépendante sur les batteries gelées a réentraîné les 12 modèles et recalculé les rangs et atlas : calibration, empreintes des modèles pré-HELD, résultats, atlas par champ et atlas d'oppositions concordent à l'octet près (5/5). La recette est replay_models.py, exécutable depuis une copie de travail ; elle crée un répertoire neuf. Elle ne remplace pas la régénération des 171 mondes, dont trois ont été directement recalculés à l'identique.
